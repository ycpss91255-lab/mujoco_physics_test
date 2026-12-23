import argparse
from hashlib import sha256
import math
import os
from pathlib import Path

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

HZ = 240
TARGET = 10.0
KP, KI = 0.005, 0.02
TORQUE_LIMIT = 0.3
TORQUE_LAG_S = 0.05
DURATION = 80
SETTLE_S = 1
ARMATURE = 0.1
CASTER_FRICTION = 1.0
SOLVERS = ("Newton", "PGS", "CG")
INTEGRATORS = ("implicitfast", "Euler")
CASES = [
    *((solver, integrator, ARMATURE, 1, KP, KI) for solver in SOLVERS for integrator in INTEGRATORS),
    ("Newton", "implicitfast", 0.0, 1, KP, KI),
    *(("Newton", "implicitfast", armature, 10, KP, KI) for armature in (ARMATURE, 0.001, 0.0)),
    ("Newton", "implicitfast", ARMATURE, 10, 0.5, 2.0),
]
PERIOD_BAND_S = (12, 30)
MIN_PEAK_AMPLITUDE = 0.01
CHART = "doc/experiments/charts/137-jetbot-240hz.png"


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


def spectrum(trace):
    import numpy as np

    signal = trace.mean(axis=1)
    window = np.hanning(len(signal))
    centered = signal - np.average(signal, weights=window)
    amplitude = 2 * np.abs(np.fft.rfft(centered * window)) / window.sum()
    return np.fft.rfftfreq(len(signal), 1 / HZ), amplitude


def summarize(trace):
    import numpy as np

    late = trace[-20 * HZ:]
    frequencies, amplitudes = spectrum(trace)
    band = np.flatnonzero((frequencies >= 1 / PERIOD_BAND_S[1])
                          & (frequencies <= 1 / PERIOD_BAND_S[0]))
    peak = None
    if band.size:
        index = band[np.argmax(amplitudes[band])]
        if amplitudes[index] >= MIN_PEAK_AMPLITUDE:
            peak = dict(frequency_hz=float(frequencies[index]), period_s=float(1 / frequencies[index]),
                        amplitude_rad_s=float(amplitudes[index]))
    window = trace[10 * HZ:15 * HZ]
    first = trace[:15 * HZ].argmax(axis=0)
    times = []
    if peak and peak["amplitude_rad_s"] >= 0.5:
        speed = trace.mean(axis=1)
        radius = PERIOD_BAND_S[0] * HZ // 2
        for i in range(radius, len(speed) - radius):
            if (speed[i] > TARGET and speed[i - 1] < speed[i] >= speed[i + 1]
                    and speed[i] == speed[i - radius:i + radius + 1].max()):
                times.append((i + 1) / HZ)
    return dict(window_10_15s=dict(mean_error_rad_s=(window.mean(axis=0) - TARGET).tolist(),
                                   std_rad_s=window.std(axis=0).tolist(),
                                   min_rad_s=window.min(axis=0).tolist(),
                                   max_rad_s=window.max(axis=0).tolist()),
                first_peak_s=((first + 1) / HZ).tolist(),
                first_peak_rad_s=trace[first, np.arange(trace.shape[1])].tolist(),
                slow_peak_times_s=times,
                mean_peak_spacing_s=float(np.diff(times).mean()) if len(times) >= 2 else None,
                late_mean_error_rad_s=(late.mean(axis=0) - TARGET).tolist(),
                late_std_rad_s=late.std(axis=0).tolist(),
                late_peak_to_peak_rad_s=np.ptp(late, axis=0).tolist(),
                last_5s_mean_error_rad_s=(trace[-5 * HZ:].mean(axis=0) - TARGET).tolist(),
                low_frequency_peak=peak, fft_bin_hz=HZ / len(trace))


def wheel_dofs(model):
    return [int(model.joint(name).dofadr[0]) for name in ("left_wheel", "right_wheel")]


def trial(model, solver, integrator, armature, substeps=1, duration=DURATION, on_sample=None,
          *, kp=KP, ki=KI):
    import mujoco
    import numpy as np

    dt = 1 / HZ
    model.opt.timestep = dt / substeps
    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    model.opt.integrator = getattr(mujoco.mjtIntegrator, f"mjINT_{integrator.upper()}")
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    dofs = wheel_dofs(model)
    model.dof_armature[dofs] = armature
    for name in ("caster_ball_front_collision", "caster_ball_back_collision"):
        caster = model.geom(name)
        caster.condim[0] = 3
        caster.friction[0] = CASTER_FRICTION
    data = mujoco.MjData(model)
    mujoco.mj_setConst(model, data)
    mujoco.mj_step(model, data, nstep=SETTLE_S * HZ * substeps)
    start_time = data.time

    integral = np.zeros(2)
    torque = np.zeros(2)
    blend = -math.expm1(-dt / TORQUE_LAG_S)
    trace = np.empty((round(duration * HZ), 2))
    for tick in range(len(trace)):
        error = TARGET - data.qvel[dofs]
        candidate = integral + error * dt
        requested = kp * error + ki * candidate
        limited = np.clip(requested, -TORQUE_LIMIT, TORQUE_LIMIT)
        integral = np.where((requested - limited) * error <= 0, candidate, integral)
        torque += blend * (limited - torque)
        data.qfrc_applied[dofs] = torque
        mujoco.mj_step(model, data, nstep=substeps)
        trace[tick] = data.qvel[dofs]
        if on_sample is not None:
            on_sample(tick + 1, data, trace[tick])

    if (any(warning.number for warning in data.warning)
            or not np.isfinite(trace).all()
            or not math.isclose(data.time - start_time, len(trace) * dt, abs_tol=1e-8)):
        raise RuntimeError(f"Invalid simulation state in {solver}/{integrator}, armature {armature:g}")
    return trace


def run_case(model, solver, integrator, armature, substeps, kp, ki, duration=DURATION):
    trace = trial(model, solver, integrator, armature, substeps, duration, kp=kp, ki=ki)
    dofs = wheel_dofs(model)
    row = dict(solver=solver, integrator=integrator, armature_kg_m2=armature,
               wheel_dof_M0_kg_m2=model.dof_M0[dofs].tolist(), kp=kp, ki=ki,
               substeps=substeps, physics_hz=HZ * substeps, samples=len(trace), **summarize(trace))
    return trace, row


def record(model, path):
    import mujoco
    from PIL import Image

    from tools.record_law_videos import FPS, SIZE, encoder, hud

    camera = mujoco.MjvCamera()
    camera.distance, camera.azimuth, camera.elevation = 0.62, 135, -28
    frames = []
    steps_per_frame = HZ // FPS
    start_s, end_s = 5, 11
    model.vis.quality.offsamples = 0
    model.vis.quality.shadowsize = 256

    def sample(tick, data, velocity):
        if tick <= start_s * HZ or tick % steps_per_frame:
            return
        mujoco.mj_kinematics(model, data)
        camera.lookat[:] = data.body("jetbot").xpos + (0, 0, 0.025)
        renderer.update_scene(data, camera=camera)
        raw = renderer.render()
        frames.append(dict(tick=tick, time_s=tick / HZ, sha256=sha256(raw.tobytes()).hexdigest()))
        detail = "Newton / implicitfast | 240 Hz | Target 10 rad/s"
        summary = f"t = {tick / HZ:.3f} s | Left {velocity[0]:.2f}, right {velocity[1]:.2f} rad/s"
        emit(hud(Image.fromarray(raw), "Jetbot", "Wheel velocity step", detail, summary).tobytes())

    with mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]) as renderer, encoder(path, SIZE) as emit:
        from OpenGL import GL
        print(GL.glGetString(GL.GL_RENDERER).decode())
        renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = False
        renderer.scene.flags[mujoco.mjtRndFlag.mjRND_REFLECTION] = False
        trial(model, "Newton", "implicitfast", ARMATURE, duration=end_s, on_sample=sample)
    return frames


def chart(runs, path):
    import matplotlib.pyplot as plt
    import numpy as np

    figure, (speed, ripple, spectral) = plt.subplots(
        3, 1, figsize=(10, 10), layout="constrained", height_ratios=(2, 1, 2))
    for (solver, integrator, armature, substeps, kp, ki), trace in runs.items():
        label = f"{solver} / {integrator}" + f" ×{substeps}"
        if (kp, ki) != (KP, KI):
            label += " retuned"
        style = "--" if integrator == "Euler" else "-"
        time = (np.arange(len(trace)) + 1) / HZ
        if armature == ARMATURE:
            speed.plot(time, trace.mean(axis=1), style, label=label)
        else:
            label += f" J_add={armature:g}"
            zoom = (time >= 60) & (time <= 62)
            ripple.plot(time[zoom], trace[zoom, 0], label=f"{label} left")
            ripple.plot(time[zoom], trace[zoom, 1], label=f"{label} right", alpha=0.7)
        frequency, amplitude = spectrum(trace)
        low = (frequency > 0) & (frequency <= 0.25)
        spectral.plot(frequency[low], amplitude[low], style, label=label)
    speed.axhline(TARGET, color="black", linestyle=":", label="Target")
    speed.axvspan(10, 15, color="orange", alpha=0.15, label="Isaac window")
    speed.axvspan(DURATION - 20, DURATION, color="black", alpha=0.07, label="Late window")
    speed.set(title="Wheel response with 0.1 kg·m² armature",
              xlabel="Time after step (s)", ylabel="Mean wheel velocity (rad/s)")
    ripple.axhline(TARGET, color="black", linestyle=":", label="Target")
    ripple.set(title="Low armature (kg·m²), Newton / implicitfast", xlabel="Time after step (s)",
               ylabel="Wheel velocity (rad/s)")
    ripple.legend(ncol=2, fontsize=8)
    speed.legend(ncol=3, fontsize=8)
    spectral.axvline(1 / 20, color="black", linestyle=":", label="Isaac ~20 s")
    spectral.set(xlabel="Frequency (Hz)", ylabel="Hann spectrum amplitude (rad/s)")
    spectral.legend(fontsize=8, ncol=2)
    for axis in (speed, ripple, spectral):
        axis.grid(alpha=0.25)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chart", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--host", required=True)
    args = parser.parse_args()
    path = model_path()
    if not path.is_file():
        parser.error("needs local models: converted Jetbot MJCF under ISAAC_TEST_MODELS")

    import mujoco

    model = mujoco.MjModel.from_xml_path(str(path))
    runs, rows = {}, []
    for case in CASES:
        runs[case], row = run_case(model, *case)
        rows.append(row)
    frames = record(model, args.video) if args.video else []
    if args.chart:
        chart(runs, args.chart)
    payload = result(
        "#137", "mujoco", engine_version(), "in-process wheel torque PI",
        dict(model="NVIDIA Isaac 4.2 Jetbot", mjcf_sha256=sha256(path.read_bytes()).hexdigest(),
             control_hz=HZ, duration_s=DURATION, settle_s=SETTLE_S,
             target_rad_s=TARGET, torque_limit_nm=TORQUE_LIMIT, torque_lag_s=TORQUE_LAG_S,
             caster_sliding_friction=CASTER_FRICTION, late_window_s=20,
             spectrum_period_band_s=PERIOD_BAND_S,
             spectrum_amplitude_floor_rad_s=MIN_PEAK_AMPLITUDE, iterations=model.opt.iterations),
        dict(trials=rows, video_source_frames=frames), [],
        [{"id": "complete_finite_traces", "pass": all(len(trace) == HZ * DURATION for trace in runs.values())}],
        differences=["Native MuJoCo contact and integration with one or ten substeps per control tick.",
                     "Converted Jetbot uses approximate inertias and native MuJoCo contact geometry."],
        artifacts={"png": [CHART] if args.chart else []},
        rendered=bool(args.video), environment={"host": args.host})
    write(args.out, payload)


if __name__ == "__main__":
    main()
