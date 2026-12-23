import argparse
from contextlib import nullcontext
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
from statistics import fmean, pstdev
import xml.etree.ElementTree as ET

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

WHEELS = ("left_wheel", "right_wheel")
FREQUENCIES = (60, 120, 240, 480)
INTEGRATORS = ("Euler", "implicitfast", "RK4")
DURATION = 12
STEADY_S = 5
VIDEO_S = 4
GAIN = 1.0
ARMATURE = 0.1
SIZE = (768, 432)
FPS = 60
TOLERANCE = 1e-10


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


def step_rates(before, after, start, end, sensor_at_return, sensor_end, dt):
    return {
        "finite_difference": [(b - a) / dt for a, b in zip(before, after)],
        "qvel_start": list(start),
        "qvel_end": list(end),
        "sensor_at_return": list(sensor_at_return),
        "sensor_end": list(sensor_end),
    }


def build_model(path, integrator, hz, grounded):
    import mujoco

    xml = ET.parse(path).getroot()
    compiler = xml.find("compiler")
    compiler.set("meshdir", str(path.parent.resolve() / compiler.get("meshdir", "")))
    options = xml.find("option")
    options.attrib.update(timestep=str(1 / hz), solver="Newton", integrator=integrator,
                          iterations="100", tolerance="1e-10")
    plane = xml.find("./worldbody/geom[@type='plane']")
    plane.set("friction", "1 .005 .0001")
    if not grounded:
        plane.set("conaffinity", "0")
        options.set("gravity", "0 0 0")
    actuators = xml.find("actuator")
    actuators.clear()
    sensors = xml.find("sensor")
    if sensors is None:
        sensors = ET.SubElement(xml, "sensor")
    for wheel in WHEELS:
        xml.find(f".//joint[@name='{wheel}']").set("armature", str(ARMATURE))
        ET.SubElement(actuators, "velocity", name=wheel, joint=wheel, kv=str(GAIN))
        ET.SubElement(sensors, "jointvel", name=f"{wheel}_rate", joint=wheel)
    return mujoco.MjModel.from_xml_string(ET.tostring(xml, encoding="unicode"))


def capture_frame(mujoco, model, data, renderer, camera, emit, sample, tick, hz, command):
    from PIL import Image
    from tools.record_law_videos import hud

    mujoco.mj_kinematics(model, data)
    camera.lookat[:] = data.qpos[:3]
    renderer.update_scene(data, camera=camera)
    renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0
    pixels = renderer.render()
    readings = []
    for label, key in (("Sensor at return", "sensor_at_return"), ("Sensor refreshed", "sensor_end"),
                       ("Angle difference", "finite_difference")):
        left, right = sample[key]
        readings.append(f"{label}: left {left:9.5f}   right {right:9.5f} rad/s")
    detail = f"Simulation {tick / hz:.3f} s | target {command:g} rad/s | {hz} Hz physics"
    emit(hud(Image.fromarray(pixels), "Jetbot", "implicitfast | Newton | Ground",
             detail, "\n".join(readings)).tobytes())
    return {"tick": tick, "time_s": tick / hz, "wheel_angle_rad": sample["qpos_end_rad"],
            "sha256": hashlib.sha256(pixels.tobytes()).hexdigest()}


def summarize(trace, duration):
    steady = [row for row in trace if row["time_s"] > duration - min(duration / 2, STEADY_S)]
    rate_keys = ("finite_difference", "qvel_start", "qvel_end", "sensor_at_return", "sensor_end")
    differences = {key: (key, "finite_difference") for key in rate_keys[1:]}
    differences.update(sensor_end_minus_qvel_end=("sensor_end", "qvel_end"),
                       sensor_return_minus_qvel_start=("sensor_at_return", "qvel_start"))
    errors = {
        key: [[row[a][wheel] - row[b][wheel] for row in trace] for wheel in range(len(WHEELS))]
        for key, (a, b) in differences.items()
    }
    steady_errors = {key: [values[-len(steady):] for values in pair] for key, pair in errors.items()}
    return {
        "steady_samples": len(steady),
        "steady_mean_rad_s": {
            key: [fmean(row[key][wheel] for row in steady) for wheel in range(len(WHEELS))]
            for key in rate_keys
        },
        "bias_rad_s": {key: [fmean(values) for values in pair] for key, pair in steady_errors.items()},
        "std_rad_s": {key: [pstdev(values) for values in pair] for key, pair in steady_errors.items()},
        "full_bias_rad_s": {key: [fmean(values) for values in pair] for key, pair in errors.items()},
        "full_std_rad_s": {key: [pstdev(values) for values in pair] for key, pair in errors.items()},
        "max_abs_rad_s": {
            key: [max(map(abs, values)) for values in pair] for key, pair in errors.items()
        },
        "contacts": {"min": min(row["contacts"] for row in steady),
                     "max": max(row["contacts"] for row in trace)},
    }


def trial(path, integrator, hz, command, grounded=True, duration=DURATION, emit=None):
    import mujoco

    model = build_model(path, integrator, hz, grounded)
    data = mujoco.MjData(model)
    positions = [model.joint(wheel).qposadr[0] for wheel in WHEELS]
    velocities = [model.joint(wheel).dofadr[0] for wheel in WHEELS]
    sensors = [model.sensor(f"{wheel}_rate").adr[0] for wheel in WHEELS]
    mujoco.mj_step(model, data, nstep=hz)
    data.time = 0
    data.ctrl[:] = command
    setup_contacts = data.ncon
    trace, frames = [], []
    context = mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]) if emit else nullcontext()
    camera = mujoco.MjvCamera()
    camera.distance, camera.azimuth, camera.elevation = .50, 120, -22
    dt = model.opt.timestep
    with context as renderer:
        for tick in range(1, round(duration * hz) + 1):
            before, start = data.qpos[positions].tolist(), data.qvel[velocities].tolist()
            mujoco.mj_step(model, data)
            if any(warning.number for warning in data.warning) or not math.isclose(
                    data.time, tick * dt, rel_tol=0, abs_tol=1e-9):
                raise RuntimeError(f"Jetbot step failed at {integrator} {hz} Hz, tick {tick}")
            after, end = data.qpos[positions].tolist(), data.qvel[velocities].tolist()
            raw_sensor = data.sensordata[sensors].tolist()
            mujoco.mj_sensorVel(model, data)
            sample = step_rates(before, after, start, end, raw_sensor,
                                data.sensordata[sensors].tolist(), dt)
            sample.update(time_s=tick * dt, qpos_start_rad=before, qpos_end_rad=after,
                          contacts=data.ncon)
            trace.append(sample)
            if renderer and tick <= VIDEO_S * hz and tick % (hz // FPS) == 0:
                frames.append(capture_frame(mujoco, model, data, renderer, camera, emit,
                                            sample, tick, hz, command))
    return {"trace": trace, "frames": frames, "setup_contacts": setup_contacts,
            **summarize(trace, duration)}


def plot(path, runs):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(2, 2, figsize=(12, 7), layout="constrained")
    series = {"qvel_end": "End qvel", "qvel_start": "Start qvel", "sensor_at_return": "Sensor at return",
              "sensor_end": "Refreshed sensor", "finite_difference": "Angle difference"}
    styles = ("-", "--", ":", "-.", (0, (5, 4)))
    for axis, integrator in zip(axes.flat, INTEGRATORS):
        trace = runs[(integrator, 60, 10, True)]["trace"]
        startup = [row for row in trace if row["time_s"] <= 0.4]
        for (key, label), style in zip(list(series.items())[:4], styles):
            axis.plot([row["time_s"] for row in startup],
                      [row[key][0] - row["finite_difference"][0] for row in startup],
                      label=label, linestyle=style)
        axis.set(title=f"{integrator} at 60 Hz · left wheel, startup",
                 xlabel="Simulation time (s)", ylabel="Rate minus angle difference (rad/s)")
        axis.legend(fontsize=8)
    axis = axes[1, 1]
    for (key, label), style in zip(series.items(), styles):
        trace = runs[("implicitfast", 60, 10, True)]["trace"]
        axis.plot([row["time_s"] for row in trace if row["time_s"] <= 1],
                  [row[key][0] for row in trace if row["time_s"] <= 1],
                  label=label, linestyle=style)
    axis.set(title="implicitfast at 60 Hz · left wheel, first second",
             xlabel="Simulation time (s)", ylabel="Wheel rate (rad/s)")
    axis.legend(fontsize=8)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("test/results/146.json"))
    parser.add_argument("--chart", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--trace", type=Path, help="Optional gzip JSON with every sample")
    args = parser.parse_args()
    path = model_path()
    if not path.is_file():
        parser.error("needs local models: staged NVIDIA Jetbot conversion")

    cases = [(integrator, hz, 10, True) for integrator in INTEGRATORS for hz in FREQUENCIES]
    cases += [("implicitfast", 60, 3, True), ("implicitfast", 60, 10, False)]
    runs = {}
    for case in cases:
        context = nullcontext()
        if args.video and case == ("implicitfast", 60, 10, True):
            from tools.record_law_videos import encoder

            context = encoder(args.video, SIZE)
        with context as emit:
            runs[case] = trial(path, *case, emit=emit)

    if args.chart:
        plot(args.chart, runs)
    if args.trace:
        with gzip.open(args.trace, "wt") as stream:
            json.dump([{"case": case, "samples": run["trace"]} for case, run in runs.items()],
                      stream, separators=(",", ":"), allow_nan=False)

    laws, checks, summaries = [], [], []
    for (integrator, hz, command, grounded), run in runs.items():
        peak = run["max_abs_rad_s"]
        case_id = f"{integrator}-{hz}Hz-{command}rad_s-{'ground' if grounded else 'air'}"
        if integrator != "RK4":
            laws.append({"id": f"{case_id}-end-qvel-is-angle-step-rate",
                         "pass": max(peak["qvel_end"]) < TOLERANCE})
            checks.append({"id": f"{case_id}-raw-sensor-is-start-qvel",
                           "pass": max(peak["sensor_return_minus_qvel_start"]) < TOLERANCE})
        checks.append({"id": f"{case_id}-refreshed-sensor-is-end-qvel",
                       "pass": max(peak["sensor_end_minus_qvel_end"]) < TOLERANCE})
        checks.append({"id": f"{case_id}-contact-condition",
                       "pass": (run["contacts"]["max"] > 0 if grounded else run["contacts"]["max"] == 0)})
        summaries.append({"integrator": integrator, "hz": hz, "command_rad_s": command,
                          "grounded": grounded, "first_samples": run["trace"][:3],
                          **{key: value for key, value in run.items() if key not in ("trace", "frames")}})
    frames = runs[("implicitfast", 60, 10, True)]["frames"]
    write(args.out, result(
        "146", "mujoco", engine_version(), "native joint velocity servo",
        {"wheels": WHEELS, "model": path.name, "model_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
         "solver": "Newton", "settle_s": 1, "drive_s": DURATION, "steady_window_s": [7, 12],
         "gain_nm_s_per_rad": GAIN, "armature_kg_m2": ARMATURE},
        {"cases": summaries, "video_source_frames": frames}, laws, checks,
        ("Converted contact and inertia model, native MuJoCo solver and velocity servo.",),
        rendered=bool(args.video),
        artifacts={"mp4": args.video.name if args.video else None,
                   "png": [args.chart.name] if args.chart else [],
                   "trace": args.trace.name if args.trace else None},
    ))
    return 0 if all(entry["pass"] for entry in laws + checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
