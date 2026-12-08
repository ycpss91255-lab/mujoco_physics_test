import argparse
from hashlib import sha256
import math
import os
from pathlib import Path
from statistics import median
from time import perf_counter

from .common.engine_version import engine_version
from .common.schema import result, write

FREQUENCIES = (480, 1000, 2000, 5000, 10000, 1000000)
SUBSTEPS = (1, 10)
SOLVERS = ("Newton", "PGS", "CG")
REPEATS = 3
KP, KI = 0.02, 0.1
TARGET_RAD_S = 5.0
REACTION_RAD_S = 0.05
SETTLE_S = 0.25
CHART = "doc/experiments/charts/132-jetbot-control-ceiling.png"
PHYSX = (0.769, 0.428, 0.230, 0.089, 0.046, 0.0005)


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


class WheelController:
    def __init__(self, torque_limit):
        self.torque_limit = torque_limit
        self.integral = 0.0

    def update(self, error, dt):
        candidate = self.integral + error * dt
        torque = KP * error + KI * candidate
        limited = max(-self.torque_limit, min(self.torque_limit, torque))
        if (torque - limited) * error <= 0:
            self.integral = candidate
        return limited


def trial(model, frequency, substeps, duration, on_tick=None, *, solver="Newton"):
    import mujoco
    import numpy as np

    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    data = mujoco.MjData(model)
    dt = 1 / frequency
    model.opt.timestep = dt / substeps
    motors = [model.actuator(name) for name in ("left_motor", "right_motor")]
    joints = [int(model.jnt_dofadr[motor.trnid[0]]) for motor in motors]
    positions = [int(model.jnt_qposadr[motor.trnid[0]]) for motor in motors]
    controllers = [WheelController(float(motor.ctrlrange[1])) for motor in motors]
    for _ in range(round(SETTLE_S * frequency)):
        for joint, motor, controller in zip(joints, motors, controllers):
            data.ctrl[motor.id] = controller.update(-float(data.qvel[joint]), dt)
        mujoco.mj_step(model, data, nstep=substeps)

    robot = data.body("jetbot")
    start_x = float(robot.xpos[0])
    initial_velocity = tuple(float(data.qvel[joint]) for joint in joints)
    velocity = initial_velocity
    start_sim = float(data.time)
    previous_stamp = 0
    duplicates = missing = samples = 0
    reaction = None
    ticks = round(duration * frequency)
    step = mujoco.mj_step
    started = perf_counter()
    for tick in range(1, ticks + 1):
        for measured, motor, controller in zip(velocity, motors, controllers):
            error = TARGET_RAD_S - measured
            data.ctrl[motor.id] = controller.update(error, dt)

        if reaction is None:
            for substep in range(1, substeps + 1):
                step(model, data)
                if all(float(data.qvel[joint]) - baseline >= REACTION_RAD_S
                       for joint, baseline in zip(joints, initial_velocity)):
                    reaction = (tick - 1) * substeps + substep
                    if substep < substeps:
                        step(model, data, nstep=substeps - substep)
                    break
        else:
            step(model, data, nstep=substeps)

        sampled_time = float(data.time)
        position = tuple(float(data.qpos[index]) for index in positions)
        velocity = tuple(float(data.qvel[index]) for index in joints)
        samples += 1
        stamp = round((sampled_time - start_sim) * frequency)
        duplicates += stamp == previous_stamp
        missing += max(0, stamp - previous_stamp - 1)
        previous_stamp = stamp
        if on_tick is not None:
            on_tick(tick, data, sampled_time - start_sim, position, velocity)

    wall = perf_counter() - started
    sim = float(data.time) - start_sim
    mujoco.mj_forward(model, data)
    if not (np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all()
            and not any(warning.number for warning in data.warning)):
        raise RuntimeError(f"MuJoCo reported invalid state at {frequency} Hz, {substeps} substeps")
    if not math.isclose(sim, ticks * dt, abs_tol=1e-9):
        raise RuntimeError(f"Simulated duration {sim} differs from requested {ticks * dt}")
    return dict(solver=solver, control_hz=frequency, physics_hz=frequency * substeps, substeps=substeps,
                timestep_s=float(model.opt.timestep), physics_steps=ticks * substeps,
                control_ticks=ticks, wall_s=wall, sim_s=sim, rtf=sim / wall,
                wall_ms_per_physics_step=1000 * wall / (ticks * substeps),
                sensor_samples=samples, sensor_sim_hz=samples / sim, sensor_wall_hz=samples / wall,
                missing_stamps=missing, duplicate_stamps=duplicates, command_age_ticks=0,
                reaction_physics_steps=reaction,
                reaction_sim_s=None if reaction is None else reaction * model.opt.timestep,
                initial_wheel_rad_s=initial_velocity,
                final_wheel_rad_s=velocity, final_wheel_position_rad=position,
                forward_displacement_m=float(robot.xpos[0]) - start_x)


def record(model, path):
    import mujoco
    from PIL import Image

    from tools.record_law_videos import FPS, SIZE, encoder, hud

    frequency = 1000
    frames = []
    camera = mujoco.MjvCamera()
    camera.distance, camera.azimuth, camera.elevation = 0.62, 135, -28
    width, height = SIZE

    def on_tick(tick, data, time_s, position, velocity):
        if tick * FPS < (len(frames) + 1) * frequency:
            return
        mujoco.mj_kinematics(model, data)
        camera.lookat[:] = data.body("jetbot").xpos + (0, 0, 0.025)
        renderer.update_scene(data, camera=camera)
        raw = renderer.render()
        left, right = velocity
        detail = f"1 kHz control and physics | target {TARGET_RAD_S:g} rad/s"
        summary = f"t = {time_s:.3f} s | Joint velocity L {left:.3f}, R {right:.3f} rad/s"
        frames.append(dict(tick=tick, time_s=time_s, joint_position_rad=position,
                           joint_velocity_rad_s=velocity, sha256=sha256(raw.tobytes()).hexdigest()))
        emit(hud(Image.fromarray(raw), "Jetbot", "Wheel velocity step", detail, summary).tobytes())

    with mujoco.Renderer(model, width=width, height=height) as renderer, encoder(path, SIZE) as emit:
        trial(model, frequency, 1, 4.0, on_tick)
    return frames


def chart(rows, path):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(figsize=(9, 5.4), layout="constrained")
    for solver in SOLVERS:
        for substeps in SUBSTEPS:
            groups = [[row["rtf"] for row in rows
                       if (row["solver"], row["control_hz"], row["substeps"])
                       == (solver, frequency, substeps)]
                      for frequency in FREQUENCIES]
            unit = "substep" if substeps == 1 else "substeps"
            line, = axes.loglog(FREQUENCIES, [median(group) for group in groups], "o-",
                                label=f"MuJoCo {solver}, {substeps} {unit} per tick")
            axes.fill_between(FREQUENCIES, [min(group) for group in groups],
                              [max(group) for group in groups], color=line.get_color(), alpha=0.15)
    axes.loglog(FREQUENCIES, PHYSX, "s--", label="Isaac PhysX, ROS closed loop")
    axes.loglog((1000, 10000, 1000000), (0.462, 0.054, 0.0006), "^--",
                label="Isaac Newton, ROS closed loop (10 substeps)")
    axes.loglog((1000, 10000), (1.22, 0.14), "^:", label="Isaac Newton (1 substep)")
    axes.axhline(1, color="grey", linestyle=":", label="Real time")
    axes.set(title="Jetbot closed-loop wheel velocity", xlabel="Control frequency (Hz)",
             ylabel="Real-time factor (simulation time / wall time)")
    axes.grid(alpha=0.25, which="both")
    axes.legend(fontsize="small", ncol=2)
    figure.savefig(path, dpi=160)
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
    rows = [trial(model, hz, substeps, 0.055 if hz == 1000000 else 1.0, solver=solver)
            | {"repeat": repeat}
            for hz in FREQUENCIES for substeps in SUBSTEPS
            for repeat in range(1, REPEATS + 1) for solver in SOLVERS]
    frames = record(model, args.video) if args.video else []
    if args.chart:
        chart(rows, args.chart)
    checks = [
        {"id": "sensor_stamp_continuity", "pass": all(
            row["sensor_samples"] == row["control_ticks"]
            and row["missing_stamps"] == row["duplicate_stamps"] == 0 for row in rows)},
        {"id": "step_response", "pass": all(row["reaction_physics_steps"] is not None for row in rows)},
    ]
    payload = result(
        "#132", "mujoco", engine_version(), "in-process Python PI",
        dict(host=args.host, model="NVIDIA Isaac 4.2 Jetbot", integrator="implicitfast",
             solvers=SOLVERS, frequencies_hz=FREQUENCIES, substeps=SUBSTEPS, repeats=REPEATS, settle_s=SETTLE_S,
             target_rad_s=TARGET_RAD_S, reaction_threshold_rad_s=REACTION_RAD_S, kp=KP, ki=KI),
        dict(trials=rows, video_source_frames=frames), [], checks,
        differences=["Direct joint state reads and torque writes use the same control tick.",
                     "MuJoCo integrates explicit substeps while holding the control output."],
        artifacts={"png": [CHART] if args.chart else [],
                   "mp4": args.video.name if args.video else None},
    )
    write(args.out, payload)
    if not payload["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
