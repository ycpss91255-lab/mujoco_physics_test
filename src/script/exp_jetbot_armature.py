import argparse
from hashlib import sha256
from itertools import product
import math
import os
from pathlib import Path

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

HZ = 60
SUBSTEPS = 10
SETTLE_S = 1
DURATION_S = 15
WINDOW_S = 5
TARGET = 10.0
KP, KI = 0.005, 0.02
TORQUE_LIMIT = 0.3
TORQUE_LAG_S = 0.05
ARMATURES = (0.0, 0.001, 0.1)
SOLVERS = ("Newton", "PGS", "CG")
INTEGRATORS = ("implicitfast", "Euler")
WHEELS = ("left_wheel", "right_wheel")
ISAAC_STD = (2.586, 1.097, 2.178)
CHART = "doc/experiments/charts/143-jetbot-armature.png"


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


def measure(trace):
    import numpy as np

    late = trace[-WINDOW_S * HZ:]
    window = np.hanning(len(late))
    centered = late - np.average(late, axis=0, weights=window)
    amplitudes = 2 * np.abs(np.fft.rfft(centered * window[:, None], axis=0)) / window.sum()
    amplitudes[0] /= 2
    if len(late) % 2 == 0:
        amplitudes[-1] /= 2
    frequencies = np.fft.rfftfreq(len(late), 1 / HZ)
    peak_bins = 1 + amplitudes[1:].argmax(axis=0)
    peaks = amplitudes[peak_bins, np.arange(len(WHEELS))]
    return dict(
        mean_rad_s=late.mean(axis=0).tolist(),
        std_rad_s=late.std(axis=0).tolist(),
        peak_to_peak_rad_s=np.ptp(late, axis=0).tolist(),
        dominant_hz=[float(frequencies[index]) if peak > 1e-9 else None
                     for index, peak in zip(peak_bins, peaks)],
        dominant_amplitude_rad_s=peaks.tolist(),
    ), frequencies, amplitudes


def run_case(mujoco, solver, integrator, armature, *, airborne=False, capture=None,
             cone="pyramidal", iterations=100):
    import numpy as np

    model = mujoco.MjModel.from_xml_path(str(model_path()))
    dt = 1 / HZ
    model.opt.timestep = dt / SUBSTEPS
    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    model.opt.integrator = getattr(mujoco.mjtIntegrator, f"mjINT_{integrator.upper()}")
    model.opt.cone = getattr(mujoco.mjtCone, f"mjCONE_{cone.upper()}")
    model.opt.iterations = iterations
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    dofs = [int(model.joint(name).dofadr[0]) for name in WHEELS]
    model.dof_armature[dofs] = armature
    for name in ("caster_ball_front_collision", "caster_ball_back_collision"):
        caster = model.geom(name)
        caster.condim[0] = 3
        caster.friction[0] = 1
    if airborne:
        model.opt.gravity[:] = 0
        model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONTACT

    data = mujoco.MjData(model)
    mujoco.mj_setConst(model, data)
    mujoco.mj_step(model, data, nstep=SETTLE_S * HZ * SUBSTEPS)
    initial_position = data.qpos[:3].copy()
    integral = np.zeros(2)
    torque = np.zeros(2)
    blend = -math.expm1(-dt / TORQUE_LAG_S)
    trace = np.empty((DURATION_S * HZ, len(WHEELS)))
    contact_ticks = 0
    for tick in range(len(trace)):
        error = TARGET - data.qvel[dofs]
        candidate = integral + error * dt
        requested = KP * error + KI * candidate
        limited = np.clip(requested, -TORQUE_LIMIT, TORQUE_LIMIT)
        integral = np.where((requested - limited) * error <= 0, candidate, integral)
        torque += blend * (limited - torque)
        data.qfrc_applied[dofs] = torque
        mujoco.mj_step(model, data, nstep=SUBSTEPS)
        trace[tick] = data.qvel[dofs]
        contact_ticks += int(data.ncon > 0)
        if capture is not None:
            capture(model, data, tick + 1, trace[tick])
    if (any(warning.number for warning in data.warning)
            or not np.isfinite(trace).all()
            or not math.isclose(data.time, SETTLE_S + DURATION_S, abs_tol=1e-8)):
        raise RuntimeError(f"Invalid state for {solver}/{integrator} at armature {armature:g}")
    return trace, dict(
        contact_ticks=contact_ticks,
        planar_travel_m=float(np.linalg.norm((data.qpos[:3] - initial_position)[:2])),
        cone=mujoco.mjtCone(model.opt.cone).name.removeprefix("mjCONE_").lower(),
        solver_iterations=int(model.opt.iterations),
        solver_tolerance=float(model.opt.tolerance),
    )


def solver_controls(mujoco):
    controls = {}
    for key, options in (("elliptic", {"cone": "elliptic"}),
                         ("iterations_200", {"iterations": 200})):
        trace, diagnostics = run_case(mujoco, "Newton", "implicitfast", 0, **options)
        controls[key] = dict(metrics=measure(trace)[0], **diagnostics)
    return controls


def record(mujoco, path, expected_trace):
    import numpy as np
    from contextlib import ExitStack
    from PIL import Image

    from tools.record_law_videos import FPS, SIZE, encoder, hud

    if FPS != HZ:
        raise ValueError("Recording requires one rendered frame per 60 Hz control sample")
    path.parent.mkdir(parents=True, exist_ok=True)
    camera = mujoco.MjvCamera()
    camera.distance, camera.azimuth, camera.elevation = 0.76, 135, -28
    frames = []
    start = (DURATION_S - WINDOW_S) * HZ
    with ExitStack() as stack:
        emit = stack.enter_context(encoder(path, SIZE))
        renderer = None

        def capture(model, data, tick, velocity):
            nonlocal renderer
            if tick <= start:
                return
            if renderer is None:
                planes = model.geom_type == mujoco.mjtGeom.mjGEOM_PLANE
                model.geom_size[planes, :2] = 12
                model.vis.quality.offsamples = 0
                model.vis.quality.shadowsize = 256
                model.vis.headlight.ambient[:] = (0.45, 0.45, 0.45)
                model.vis.headlight.diffuse[:] = (0.75, 0.75, 0.75)
                renderer = stack.enter_context(mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]))
                renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = False
                renderer.scene.flags[mujoco.mjtRndFlag.mjRND_REFLECTION] = False
            mujoco.mj_kinematics(model, data)
            camera.lookat[:] = data.body("jetbot").xpos + (0, 0, 0.025)
            renderer.update_scene(data, camera=camera)
            raw = renderer.render()
            frames.append(dict(tick=tick, drive_time_s=tick / HZ,
                               velocity_rad_s=velocity.tolist(),
                               sha256=sha256(raw.tobytes()).hexdigest()))
            label = f"t = {tick / HZ:.3f} s | L {velocity[0]:.3f}, R {velocity[1]:.3f} rad/s"
            emit(hud(Image.fromarray(raw), "Jetbot", "PI effort drive",
                     "Newton / implicitfast | Zero armature | Target 10 rad/s", label).tobytes())

        trace, _ = run_case(mujoco, "Newton", "implicitfast", 0, capture=capture)
    np.testing.assert_array_equal(trace, expected_trace)
    return frames


def plot(runs, reference, path):
    import matplotlib.pyplot as plt
    import numpy as np

    figure, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    std, span, speed, spectrum = axes.flat
    for solver, integrator in product(SOLVERS, INTEGRATORS):
        lanes = [lane for lane in runs if (lane["solver"], lane["integrator"]) == (solver, integrator)]
        label = f"{solver} / {integrator}"
        style = dict(marker="o", linestyle="-" if integrator == "implicitfast" else "--")
        for axis, metric in ((std, "std_rad_s"), (span, "peak_to_peak_rad_s")):
            axis.plot(ARMATURES, [lane["metrics"][metric][0] for lane in lanes], label=label, **style)
    std.plot(ARMATURES, ISAAC_STD, "k:x", label="Isaac Newton")
    for axis, label in ((std, "Left wheel std (rad/s)"), (span, "Left wheel peak to peak (rad/s)")):
        axis.set(xlabel="Armature (kg·m²)", ylabel=label, xscale="symlog", xlim=(-0.0001, 0.15))
        axis.set_xscale("symlog", linthresh=0.001)
        axis.set_xticks(ARMATURES, ["0", "0.001", "0.1"])
    std.legend(fontsize="small")
    for armature, trace in reference.items():
        _, frequency, amplitude = measure(trace)
        time = np.arange(1, DURATION_S * HZ + 1) / HZ
        left, = speed.plot(time, trace[:, 0], label=f"{armature:g} kg·m²")
        speed.plot(time, trace[:, 1], "--", color=left.get_color(), alpha=0.55)
        spectrum.plot(frequency[1:], amplitude[1:, 0], color=left.get_color())
        spectrum.plot(frequency[1:], amplitude[1:, 1], "--", color=left.get_color(), alpha=0.55)
    speed.axhline(TARGET, color="black", linestyle=":", linewidth=1)
    speed.axvspan(DURATION_S - WINDOW_S, DURATION_S, color="black", alpha=0.08)
    speed.set(xlabel="Drive time (s)", ylabel="Wheel speed (rad/s)", title="Newton / implicitfast")
    spectrum.set(xlabel="Frequency (Hz)", ylabel="Hann amplitude (rad/s)",
                 title="Final 5 s, left solid / right dashed", xscale="log", yscale="log")
    speed.legend(fontsize="small")
    for axis in axes.flat:
        axis.grid(alpha=0.25)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)


def main():
    import mujoco
    import numpy as np

    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("test/results/143.json"))
    parser.add_argument("--chart", type=Path, default=Path(CHART))
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    if not model_path().is_file():
        parser.error("needs local models: converted/jetbot-4.2.xml")
    runs, reference = [], {}
    for solver, integrator, armature in product(SOLVERS, INTEGRATORS, ARMATURES):
        trace, diagnostics = run_case(mujoco, solver, integrator, armature)
        runs.append(dict(solver=solver, integrator=integrator, armature_kg_m2=armature,
                         metrics=measure(trace)[0], **diagnostics))
        if (solver, integrator) == ("Newton", "implicitfast"):
            reference[armature] = trace

    airborne, airborne_diagnostics = run_case(mujoco, "Newton", "implicitfast", 0, airborne=True)
    airborne_metrics = measure(airborne)[0]
    repeats = [measure(run_case(mujoco, "Newton", "implicitfast", 0)[0])[0] for _ in range(2)]
    repeat_std = [runs[0]["metrics"]["std_rad_s"], *(entry["std_rad_s"] for entry in repeats)]
    controls = solver_controls(mujoco)
    plot(runs, reference, args.chart)
    frames = record(mujoco, args.video, reference[0.0]) if args.video else []
    write(args.out, result(
        "143", "mujoco", engine_version(mujoco), "in-process PI joint effort",
        dict(wheels=WHEELS, target_rad_s=TARGET, armature_kg_m2=ARMATURES, control_hz=HZ,
             physics_hz=HZ * SUBSTEPS, substeps=SUBSTEPS, duration_s=DURATION_S, settle_s=SETTLE_S,
             end_window_s=WINDOW_S, fft_bin_hz=1 / WINDOW_S, kp=KP, ki=KI,
             effort_limit_nm=TORQUE_LIMIT, effort_lag_s=TORQUE_LAG_S,
             cone="pyramidal", caster_sliding_friction=1.0,
             model_sha256=sha256(model_path().read_bytes()).hexdigest()),
        dict(runs=runs, zero_armature_newton_implicitfast_controls=controls,
             zero_armature_newton_std_runs_rad_s=repeat_std,
             airborne_zero_armature=dict(metrics=airborne_metrics, **airborne_diagnostics),
             isaac_newton_left_std_rad_s=ISAAC_STD, video_source_frames=frames),
        [], [{"id": "ground_contact_observed",
              "pass": all(r["contact_ticks"] for r in [*runs, *controls.values()])},
             {"id": "airborne_contact_free", "pass": airborne_diagnostics["contact_ticks"] == 0},
             {"id": "airborne_tracks_target",
              "pass": bool(np.allclose(airborne_metrics["mean_rad_s"], TARGET, atol=0.01, rtol=0))}],
        differences=["Native CPU MuJoCo contacts and converted inertias", "No ROS or Isaac scheduling"],
        rendered=bool(args.video),
        artifacts=dict(png=[args.chart.name], mp4=args.video.name if args.video else None),
    ))


if __name__ == "__main__":
    main()
