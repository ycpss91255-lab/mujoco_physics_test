import argparse
from contextlib import nullcontext
from dataclasses import asdict, dataclass
import hashlib
import math
import os
from pathlib import Path
from statistics import fmean, pstdev
import xml.etree.ElementTree as ET

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

DT = 1 / 600
COMMAND = 10
DURATION = 40
SETTLE_S = 1
VIDEO_S = 4
GROUND_WINDOWS = ((7, 12), (35, 40))
WHEELS = ("left_wheel", "right_wheel")
CASTERS = ("caster_ball_front_collision", "caster_ball_back_collision")
SOLVERS = ("Newton", "CG", "PGS")
USD_DAMPING_PER_DEGREE = 174.53292846679688
TRACE_COLUMNS = ("time_s", "left_rad_s", "right_rad_s", "left_rad",
                 "right_rad", "left_nm", "right_nm", "contacts",
                 "chassis_z_m", "chassis_up_z", "wheels_touching_plane")
PLOT_COLUMNS = (0, 1, 2, 8, 9, 10)


@dataclass(frozen=True)
class Drive:
    stiffness: float
    damping: float
    limit: float | None

    def attributes(self, kind):
        attributes = ({"kv": str(self.damping)} if kind == "velocity" else {
            "gaintype": "fixed", "gainprm": str(self.damping),
            "biastype": "affine", "biasprm": f"0 {-self.stiffness} {-self.damping}",
        })
        if self.limit is not None:
            attributes |= {"forcelimited": "true", "forcerange": f"{-self.limit} {self.limit}"}
        return attributes


DRIVES = {
    "usd": Drive(0, USD_DAMPING_PER_DEGREE / math.radians(1), None),
    "drivepid": Drive(0, 0.02, 0.3),
    "drivepid_uncapped": Drive(0, 0.02, None),
}


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


def metrics(samples, window):
    times, *wheels = zip(*samples)
    tail_start = times[-1] - window
    tails = [[speed for time, speed in zip(times, wheel) if time > tail_start] for wheel in wheels]
    means = [fmean(tail) for tail in tails]
    rises, target_crossings = [], []
    for wheel, mean in zip(wheels, means):
        def first_crossing(threshold):
            return next((time for time, speed in zip(times, wheel) if speed >= threshold), None)

        low, high = first_crossing(0.1 * mean), first_crossing(0.9 * mean)
        rises.append(high - low if mean > 0 and low is not None and high is not None else None)
        target_crossings.append(first_crossing(0.9 * COMMAND))
    return {"tail_mean_rad_s": means, "tail_std_rad_s": [pstdev(tail) for tail in tails],
            "rise_10_to_90_s": rises, "first_at_90_percent_command_s": target_crossings}


def build_model(path, drive, kind, solver, load, armature, mu=1.0):
    import mujoco

    xml = ET.parse(path).getroot()
    compiler = xml.find("compiler")
    compiler.set("meshdir", str(path.parent.resolve() / compiler.get("meshdir", "")))
    options = xml.find("option")
    options.attrib.update(timestep=str(DT), solver=solver, integrator="implicitfast",
                          iterations="100", tolerance="1e-10")
    plane = xml.find("./worldbody/geom[@type='plane']")
    friction = f"{mu} .005 .0001"
    plane.set("friction", friction)
    if load == "air":
        plane.set("conaffinity", "0")
        options.set("gravity", "0 0 0")
    if load == "ground":
        for name in CASTERS:
            caster = xml.find(f".//geom[@name='{name}']")
            caster.attrib.update(condim="3", friction=friction)
    actuators = xml.find("actuator")
    actuators.clear()
    for wheel in WHEELS:
        xml.find(f".//joint[@name='{wheel}']").set("armature", str(armature))
        ET.SubElement(actuators, kind, name=wheel, joint=wheel, **drive.attributes(kind))
    return mujoco.MjModel.from_xml_string(ET.tostring(xml, encoding="unicode"))


def capture_frame(mujoco, model, data, renderer, camera, emit, frames, tick, positions, speeds):
    from PIL import Image
    from tools.record_law_videos import hud

    camera.lookat[:] = data.qpos[:3]
    renderer.update_scene(data, camera=camera)
    renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = 0
    pixels = renderer.render()
    frames.append({"tick": tick, "time_s": tick * DT, "wheel_angle_rad": positions,
                   "sha256": hashlib.sha256(pixels.tobytes()).hexdigest()})
    detail = f"Simulation {tick * DT:.3f} s | target {COMMAND} rad/s"
    actual = f"Measured left {speeds[0]:.3f} | right {speeds[1]:.3f} rad/s"
    emit(hud(Image.fromarray(pixels), "Jetbot", "DrivePID | Newton | Ground",
             detail, actual).tobytes())


def chassis_sample(data, plane, wheel_geoms):
    contacts = set()
    for contact in data.contact:
        if contact.geom1 == plane:
            contacts.add(contact.geom2)
        elif contact.geom2 == plane:
            contacts.add(contact.geom1)
    x, y = data.qpos[4:6]
    return float(data.qpos[2]), float(1 - 2 * (x * x + y * y)), len(contacts & wheel_geoms)


def wheel_contact_windows(trace):
    windows = []
    for start, end in GROUND_WINDOWS:
        first_tick, last_tick = round(start / DT) + 1, round(end / DT)
        counts = [row[10] for row in trace[first_tick:last_tick + 1]]
        windows.append({
            "start_s": start, "end_s": end, "observed_steps": len(counts),
            "expected_steps": round((end - start) / DT),
            "any_wheel_steps": sum(count > 0 for count in counts),
            "both_wheels_steps": counts.count(len(WHEELS)),
        })
    return windows


def trial(path, drive, kind, solver, load, armature, duration=DURATION, emit=None, mu=1.0):
    import mujoco

    model = build_model(path, drive, kind, solver, load, armature, mu)
    data = mujoco.MjData(model)
    velocity_ids = [model.joint(wheel).dofadr[0] for wheel in WHEELS]
    position_ids = [model.joint(wheel).qposadr[0] for wheel in WHEELS]
    plane = next(i for i in range(model.ngeom) if model.geom_type[i] == mujoco.mjtGeom.mjGEOM_PLANE)
    wheel_geoms = {model.geom(f"{wheel}_collision").id for wheel in WHEELS}
    initial_flags = model.opt.disableflags
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    mujoco.mj_step(model, data, nstep=round(SETTLE_S / DT))
    model.opt.disableflags = initial_flags
    data.time = 0
    data.ctrl[:] = COMMAND
    initial_contacts = data.ncon
    camera = mujoco.MjvCamera()
    camera.distance, camera.azimuth, camera.elevation = .46, 120, -22
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    steps = round(duration / DT)
    trace = [[0.0, *data.qvel[velocity_ids].tolist(), *data.qpos[position_ids].tolist(),
              0.0, 0.0, initial_contacts, *chassis_sample(data, plane, wheel_geoms)]]
    frames = []
    saturation = [0, 0]
    peak_torque = [0.0, 0.0]
    peak_contacts = 0
    failure = None
    with context as renderer:
        for tick in range(1, steps + 1):
            mujoco.mj_step(model, data)
            if any(w.number for w in data.warning) or not math.isclose(data.time, tick * DT, abs_tol=1e-8):
                failure = {"time_s": tick * DT, "warnings": [w.number for w in data.warning]}
                break
            speeds = data.qvel[velocity_ids].tolist()
            positions = data.qpos[position_ids].tolist()
            torque = data.actuator_force.tolist()
            peak_contacts = max(peak_contacts, data.ncon)
            peak_torque = [max(peak, abs(value)) for peak, value in zip(peak_torque, torque)]
            if drive.limit is not None:
                for wheel, effort in enumerate(torque):
                    saturation[wheel] += math.isclose(abs(effort), drive.limit, abs_tol=1e-10)
            trace.append([tick * DT, *speeds, *positions, *torque, data.ncon,
                          *chassis_sample(data, plane, wheel_geoms)])
            if renderer and tick <= round(VIDEO_S / DT) and tick % 10 == 0:
                mujoco.mj_kinematics(model, data)
                capture_frame(mujoco, model, data, renderer, camera, emit, frames, tick, positions, speeds)
    early_start, early_end = GROUND_WINDOWS[0]
    early = trace[round(early_start / DT) + 1:round(early_end / DT) + 1]
    tail = [row for row in trace if row[0] > duration - min(5, duration)]
    row = {
        "trace": trace, "frames": frames, "failure": failure,
        "peak_chassis_z_m": max(sample[8] for sample in trace),
        "min_chassis_up_z": min(sample[9] for sample in trace),
        "final_chassis_up_z": trace[-1][9],
        "last_wheel_contact_s": next((sample[0] for sample in reversed(trace) if sample[10]), None),
        "wheel_contact_windows": wheel_contact_windows(trace),
        "initial_contacts": initial_contacts, "peak_contacts": peak_contacts,
        "peak_abs_torque_nm": peak_torque,
        "tail_mean_torque_nm": [fmean(row[index] for row in tail) for index in (5, 6)]
        if not failure else None,
        "saturation_fraction": [count / max(1, len(trace) - 1) for count in saturation],
        "isaac_window_mean_rad_s": [fmean(row[index] for row in early) for index in (1, 2)]
        if trace[-1][0] >= 12 else None,
        "summary": metrics([row[:3] for row in trace], min(5, duration)) if not failure else None,
    }
    row["contact_controls_pass"] = contact_controls({**row, "load": load})
    return row


def contact_controls(row):
    if row["load"] == "air":
        return row["initial_contacts"] == row["peak_contacts"] == 0
    return (row["initial_contacts"] > 0 and row["min_chassis_up_z"] > 0
            and all(window["observed_steps"] == window["both_wheels_steps"] == window["expected_steps"]
                    for window in row["wheel_contact_windows"]))


def expected_contact_outcome(row):
    if row["failure"] is not None:
        return False
    if row["load"] != "ground" or row["armature"] == 0 or row.get("ground_mu", 1) < 1:
        return row["contact_controls_pass"]
    windows = row["wheel_contact_windows"]
    if not row["initial_contacts"] or not all(w["observed_steps"] == w["expected_steps"] for w in windows):
        return False
    if row["profile"] == "usd":
        return (row["peak_chassis_z_m"] > 1 and row["min_chassis_up_z"] < 0
                and all(w["any_wheel_steps"] == 0 for w in windows))
    return row["min_chassis_up_z"] > 0 and all(w["both_wheels_steps"] > 0 for w in windows)


def cases():
    for profile in ("usd", "drivepid"):
        for solver in SOLVERS:
            for load in ("air", "ground"):
                for kind in ("velocity", "general"):
                    yield profile, solver, load, kind, 0.1, 1.0
    yield "drivepid", "Newton", "air", "velocity", 0, 1.0
    for mu in (1.0, 0.5, 0.25, 0.1, 0.05, 0.01):
        yield "drivepid", "Newton", "ground", "velocity", 0, mu
    yield "drivepid", "Newton", "ground", "velocity", 0.1, 0.5
    yield "drivepid", "Newton", "frictionless_casters", "velocity", 0.1, 1.0
    yield "drivepid_uncapped", "Newton", "ground", "velocity", 0.1, 1.0


def plot(path, runs):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(4, 2, figsize=(12, 13), sharex=False, layout="constrained")
    styles = {"Newton": "-", "CG": "--", "PGS": ":"}
    for index, profile in enumerate(("drivepid", "usd")):
        for column, load in enumerate(("air", "ground")):
            ax = axes[index, column]
            for row in runs:
                if row["kind"] != "velocity" or row["load"] not in (load, "frictionless_casters"):
                    continue
                if row["profile"] != profile or row["ground_mu"] != 1:
                    continue
                if row["load"] == "frictionless_casters" and column == 0:
                    continue
                label = row["solver"]
                if row["armature"] == 0:
                    label += ", zero armature"
                if row["load"] == "frictionless_casters":
                    label += ", frictionless casters"
                trace = row["plot_samples"]
                time_scale = 1000 if profile == "usd" else 1
                ax.plot([sample[0] * time_scale for sample in trace],
                        [fmean(sample[1:3]) for sample in trace],
                        linestyle=styles[row["solver"]], label=label)
                if row["failure"]:
                    ax.axvline(trace[-1][0] * time_scale, color=ax.lines[-1].get_color(), alpha=.5, linestyle=":")
            ax.axhline(COMMAND, color="black", linestyle="--", linewidth=1, label="Command")
            title = "DrivePID" if profile == "drivepid" else "Authored USD"
            unit = "ms" if profile == "usd" else "s"
            ax.set(title=f"{title} · {'ground start' if profile == 'usd' and load == 'ground' else load}", xlabel=f"Time after command ({unit})",
                   ylabel="Mean wheel speed (rad/s)")
            if profile == "usd":
                ax.set_xlim(0, 25)
            else:
                ax.axvspan(7, 12, color="grey", alpha=.12)
            ax.legend(fontsize=8)
            ax.grid(alpha=.2)
    for row in runs:
        if (row["profile"], row["load"], row["kind"]) != ("usd", "ground", "velocity"):
            continue
        time, _, _, height, _, wheels = zip(*row["plot_samples"])
        style = styles[row["solver"]]
        axes[2, 0].plot(time, height, linestyle=style, label=row["solver"])
        axes[2, 1].step(time, wheels, where="post", linestyle=style, label=row["solver"])
    axes[2, 0].set(title="Authored USD · ground start", ylabel="Chassis height (m)")
    axes[2, 1].set(title="Authored USD · ground start", ylabel="Driven wheels touching plane", yticks=(0, 1, 2))
    for ax in axes[2]:
        for start, end in GROUND_WINDOWS:
            ax.axvspan(start, end, color="grey", alpha=.12)
        ax.set(xlabel="Time after command (s)", xlim=(0, DURATION))
        ax.legend(fontsize=8)
        ax.grid(alpha=.2)
    for ax, armature in zip(axes[3], (0, 0.1)):
        for row in runs:
            if (row["profile"], row["solver"], row["load"], row["kind"], row["armature"]) != (
                    "drivepid", "Newton", "ground", "velocity", armature):
                continue
            trace = row["plot_samples"]
            ax.plot([s[0] for s in trace], [fmean(s[1:3]) for s in trace], label=f"μ = {row['ground_mu']}")
        ax.axhline(COMMAND, color="black", linestyle="--", linewidth=1, label="Command")
        for start, end in GROUND_WINDOWS:
            ax.axvspan(start, end, color="grey", alpha=.12)
        ax.set(title=f"DrivePID · Newton · ground · armature {armature} kg·m²",
               xlabel="Time after command (s)", ylabel="Mean wheel speed (rad/s)")
        ax.legend(fontsize=8, ncols=2)
        ax.grid(alpha=.2)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=155)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description="Measure the Jetbot wheel response to a 10 rad/s step.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chart", type=Path)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    path = model_path()
    if not path.is_file():
        parser.error("needs local models: converted/jetbot-4.2.xml")
    if args.video:
        from tools.record_law_videos import encoder

        video_context = encoder(args.video, (768, 432))
    else:
        video_context = nullcontext()
    runs, video_frames, comparisons = [], [], []
    with video_context as emit:
        for profile, solver, load, kind, armature, mu in cases():
            capture = emit if (profile, solver, load, kind, armature, mu) == (
                "drivepid", "Newton", "ground", "velocity", 0.1, 1.0) else None
            row = trial(path, DRIVES[profile], kind, solver, load, armature, emit=capture, mu=mu)
            trace = row.pop("trace")
            video_frames.extend(row.pop("frames"))
            row.update(profile=profile, kind=kind, solver=solver, load=load, armature=armature, ground_mu=mu,
                       plot_samples=[[trace[i][column] for column in PLOT_COLUMNS] for i in sorted(
                           set(range(0, len(trace), 60)) | set(range(min(60, len(trace))))
                           | {len(trace) - 1})])
            row["expected_contact_outcome_pass"] = expected_contact_outcome(row)
            runs.append(row)
            if kind == "velocity":
                velocity_trace = trace
            else:
                comparisons.append({"profile": profile, "solver": solver, "load": load,
                                    "identical": velocity_trace == trace and runs[-2]["failure"] == row["failure"]})
    if args.chart:
        plot(args.chart, runs)
    tau = 0.1 / DRIVES["drivepid"].damping
    predicted_rise = tau * math.log(9)
    air_rises = [rise for row in runs
                 if (row["profile"], row["load"], row["armature"]) == ("drivepid", "air", 0.1)
                 for rise in (row["summary"] or {"rise_10_to_90_s": [None]})["rise_10_to_90_s"]]
    payload = result("142", "mujoco", engine_version(), "src/script/exp_jetbot_actuator_speed.py",
                     {"command_rad_s": COMMAND, "dt_s": DT, "duration_s": DURATION,
                      "solver_iterations": 100, "integrator": "implicitfast", "tail_window_s": 5,
                      "precommand_settle_s": SETTLE_S,
                      "usd_damping_per_degree": USD_DAMPING_PER_DEGREE,
                      "drives": {name: asdict(drive) for name, drive in DRIVES.items()}},
                     {"plot_sample_columns": [TRACE_COLUMNS[column] for column in PLOT_COLUMNS], "cases": runs,
                      "formulation_comparisons": comparisons, "video_source_frames": video_frames},
                     [{"id": "equivalent_force_laws", "pass": all(c["identical"] for c in comparisons)},
                      {"id": "unloaded_armature_rise", "tau_s": tau, "predicted_rise_s": predicted_rise,
                       "relative_tolerance": 0.01,
                       "pass": all(rise is not None and math.isclose(rise, predicted_rise, rel_tol=0.01)
                                   for rise in air_rises)}],
                     [{"id": "drivepid_completed", "pass": all(r["failure"] is None for r in runs
                                                               if r["profile"].startswith("drivepid"))},
                      {"id": "expected_contact_outcomes",
                       "pass": all(r["expected_contact_outcome_pass"] for r in runs)}])
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
