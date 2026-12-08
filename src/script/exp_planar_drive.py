import argparse
from contextlib import ExitStack, nullcontext
from hashlib import sha256
import math
import os
from pathlib import Path
from statistics import mean, median, pstdev
from time import monotonic, sleep

if __package__:
    from .common import laws, planar_ros
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common import laws, planar_ros
    from common.engine_version import engine_version
    from common.schema import result, write

DT = 1 / 60
MASS = 0.0786
SIDE = 0.3
INERTIA = MASS * SIDE**2 / 6
CASES = {
    "world_translation": (False, ((4, (0.5, 0, 0)),)),
    "body_arc": (True, ((4, (0.5, 0, 0.5)),)),
}


def trial(name, body_frame, segments, emit, command=None):
    import mujoco

    model = mujoco.MjModel.from_xml_string(f"""
    <mujoco model="Planar base">
      <option timestep="{DT}"/>
      <visual><global offwidth="768" offheight="432"/></visual>
      <worldbody>
        <light pos="0 0 5"/>
        <geom type="plane" size="10 10 .1" rgba=".4 .45 .48 1" contype="0" conaffinity="0"/>
        <body pos="0 0 .15">
          <joint type="slide" axis="1 0 0"/>
          <joint type="slide" axis="0 1 0"/>
          <joint type="hinge" axis="0 0 1"/>
          <inertial pos="0 0 0" mass="{MASS}" diaginertia="{INERTIA} {INERTIA} {INERTIA}"/>
          <geom type="box" size=".15 .15 .15" rgba=".18 .52 .82 1"/>
          <geom type="box" pos=".15 0 .09" size=".015 .08 .03" rgba=".95 .55 .15 1"/>
        </body>
      </worldbody>
    </mujoco>""")
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (1.4, 0.65, 0)
    camera.distance, camera.elevation = 4.2, -55
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    reference = (0, 0, 0)
    samples = []
    with context as renderer:
        for duration, twist in segments:
            if command is not None:
                twist = command(twist)
            for _ in range(round(duration / DT)):
                vx, vy, wz = twist
                if body_frame:
                    heading = data.qpos[2]
                    cos_yaw, sin_yaw = math.cos(heading), math.sin(heading)
                    vx, vy = vx * cos_yaw - vy * sin_yaw, vx * sin_yaw + vy * cos_yaw
                data.qvel[:] = (vx, vy, wz)
                mujoco.mj_step(model, data)
                reference = laws.integrate_twist(reference, twist, DT, body_frame)
                x, y, yaw = map(float, data.qpos)
                actual_vx, actual_vy, actual_wz = map(float, data.qvel)
                samples.append(dict(case=name, t_s=data.time, cmd_x_m=reference[0],
                                    cmd_y_m=reference[1], cmd_yaw_rad=reference[2],
                                    actual_x_m=x, actual_y_m=y, yaw_rad=yaw,
                                    cmd_vx_mps=vx, cmd_vy_mps=vy, cmd_wz_radps=wz,
                                    vx_mps=actual_vx, vy_mps=actual_vy, wz_radps=actual_wz))
                if renderer:
                    from PIL import Image

                    from tools.record_law_videos import hud

                    renderer.update_scene(data, camera=camera)
                    image = Image.fromarray(renderer.render())
                    detail = f"Command vx={vx:.2f}, vy={vy:.2f} m/s | yaw rate={wz:.2f} rad/s"
                    actual = f"Measured x={x:.2f}, y={y:.2f} m | heading={yaw:.2f} rad"
                    emit(hud(image, "Planar base", name.replace("_", " ").title(),
                             detail, actual).tobytes())
    row = dict(case=name, position_error_m=math.dist((x, y), reference[:2]),
               heading_error_rad=abs(yaw-reference[2]), final_pose=[x, y, yaw],
               predicted_pose=list(reference),
               linear_error_mps=max(math.hypot(p["vx_mps"]-p["cmd_vx_mps"], p["vy_mps"]-p["cmd_vy_mps"])
                                    for p in samples),
               angular_error_radps=max(abs(p["wz_radps"]-p["cmd_wz_radps"]) for p in samples))
    return row, samples


def main():
    parser = argparse.ArgumentParser(description="Verify prescribed planar twists against SE(2) integration.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--ros", action="store_true")
    parser.add_argument("--jetbot", action="store_true")
    parser.add_argument("--chart", type=Path)

    args = parser.parse_args()
    if args.jetbot:
        path = jetbot_model_path()
        if not path.is_file():
            parser.error("needs local models (converted Jetbot MJCF under ISAAC_TEST_MODELS)")
        if not os.environ.get("ROS_DOMAIN_ID") or os.environ.get("ROS_LOCALHOST_ONLY") != "1":
            parser.error("set an isolated ROS_DOMAIN_ID and ROS_LOCALHOST_ONLY=1")
        return run_jetbot(path, args.out, args.chart, args.video)
    if args.chart:
        parser.error("--chart requires --jetbot")
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, (768, 432))
    else:
        context = nullcontext()
    with ExitStack() as stack:
        emit = stack.enter_context(context)
        command = None
        if args.ros:
            command = stack.enter_context(planar_ros.planar_cmd_vel())
        runs = [trial(name, body_frame, segments, emit, command)
                for name, (body_frame, segments) in CASES.items()]
    rows = [row for row, _ in runs]
    payload = result("planar-drive", "mujoco", engine_version(), "src/script/exp_planar_drive.py",
                     {"dt_s": DT, "chassis_mass_kg": MASS, "chassis_inertia_kg_m2": INERTIA,
                      "segments": CASES, "command_source": "/cmd_vel" if args.ros else "direct"},
                     {"cases": rows, "samples": [sample for _, trace in runs for sample in trace]},
                     laws.planar_drive(rows), [])
    write(args.out, payload)
    return 0 if payload["pass"] else 1


JETBOT_TARGET = 10
JETBOT_SECONDS = 8
JETBOT_KP, JETBOT_KI, JETBOT_CAP, JETBOT_LAG = .005, .02, .3, .05
JETBOT_CASES = (
    ("internal", 60, None),
    ("external", 60, None),
    ("external_step", 240, None),
    ("external_timer", 240, 240),
    ("external_timer_60", 240, 60),
)


def jetbot_model_path():
    return Path(os.getenv("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / "converted/jetbot-4.2.xml"


class JetbotPI:
    def __init__(self, hz):
        self.hz = hz
        self.last_tick = -1
        self.integral = [0., 0.]
        self.effort = (0., 0.)

    def update(self, tick, velocity):
        if tick <= self.last_tick:
            return self.effort
        dt = (tick - max(self.last_tick, self.hz - 1)) / self.hz
        self.last_tick = tick
        if tick < self.hz:
            return self.effort
        alpha = -math.expm1(-dt / JETBOT_LAG)
        outputs = []
        for wheel, (speed, previous) in enumerate(zip(velocity, self.effort, strict=True)):
            error = JETBOT_TARGET - speed
            proposed = self.integral[wheel] + JETBOT_KI * error * dt
            raw = JETBOT_KP * error + proposed
            if abs(raw) <= JETBOT_CAP or raw * error < 0:
                self.integral[wheel] = proposed
            torque = min(JETBOT_CAP, max(-JETBOT_CAP, JETBOT_KP * error + self.integral[wheel]))
            outputs.append(previous + alpha * (torque - previous))
        self.effort = tuple(outputs)
        return self.effort


def jetbot_cadence(arrivals, hz):
    if len(arrivals) < 2 or arrivals[-1][0] <= arrivals[0][0]:
        raise ValueError("insufficient delivered Jetbot state stamps")
    sim = [(b[0] - a[0]) / hz for a, b in zip(arrivals, arrivals[1:])]
    wall = [(b[1] - a[1]) / 1e9 for a, b in zip(arrivals, arrivals[1:])]
    duplicates = sim.count(0)
    return {
        "delivered": len(arrivals), "duplicates": duplicates,
        "delivered_sim_hz": len(sim) / sum(sim),
        "unique_sim_hz": (len(sim) - duplicates) / sum(sim),
        "delivered_wall_hz": len(wall) / sum(wall),
        "sim_jitter_ms": 1000 * pstdev(sim), "wall_jitter_ms": 1000 * pstdev(wall),
    }


def jetbot_trial(path, name, hz, wall_hz, realtime=True, capture=False):
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(path))
    model.opt.timestep = 1 / hz
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    data = mujoco.MjData(model)
    joints = [model.joint(wheel).id for wheel in planar_ros.WHEEL_NAMES]
    dofs = model.jnt_dofadr[joints]
    positions = model.jnt_qposadr[joints]
    model.dof_armature[dofs] = 0
    controller = JetbotPI(hz)
    external = name != "internal"
    bridge = planar_ros.jetbot_dds(hz, external, controller, wall_hz) if realtime else nullcontext()
    samples, frames, command_ages = [], [], []
    batch = hz // 60
    source_tick, effort = None, (0., 0.)
    with bridge as dds:
        started = monotonic()
        for tick in range(JETBOT_SECONDS * hz):
            if realtime and tick % batch == 0:
                delay = started + tick / hz - monotonic()
                if delay > 0:
                    sleep(delay)
            if external:
                pending = dds[1]()
                if pending is not None and pending[0] != source_tick:
                    source_tick, effort = pending
                    if source_tick >= hz:
                        command_ages.append(tick - source_tick + 1)
            else:
                effort = controller.update(tick, data.qvel[dofs])
            data.qfrc_applied[dofs] = effort
            mujoco.mj_step(model, data)
            position = tuple(map(float, data.qpos[positions]))
            velocity = tuple(map(float, data.qvel[dofs]))
            if dds:
                dds[0](tick + 1, position, velocity)
            samples.append((tick + 1, *velocity, *effort))
            if capture and (tick + 1) % batch == 0:
                frames.append(data.qpos.copy())
        if realtime:
            remaining = started + JETBOT_SECONDS - monotonic()
            if remaining > 0:
                sleep(remaining)
        elapsed = monotonic() - started
    baseline = samples[hz - 1][1:3]
    reaction = next((tick - hz for tick, left, right, _, _ in samples[hz:]
                     if min(left - baseline[0], right - baseline[1]) >= .05), None)
    first_effort = next((tick - hz for tick, _, _, left, right in samples[hz:] if max(left, right) > 0), None)
    late = list(zip(*samples[-2 * hz:]))
    arrivals = [(tick, wall) for tick, wall in dds[2] if hz <= tick <= (JETBOT_SECONDS - 1) * hz] if dds else []
    return {
        "case": name, "physics_hz": hz, "physics_steps_per_batch": batch, "wall_timer_hz": wall_hz,
        "rtf": JETBOT_SECONDS / elapsed, "reaction_steps": reaction,
        "first_effort_steps": first_effort, "median_feedback_to_integrated_steps": median(command_ages) if command_ages else None,
        "late_error_rad_s": [mean(wheel) - JETBOT_TARGET for wheel in late[1:3]],
        "late_speed_std_rad_s": [pstdev(wheel) for wheel in late[1:3]],
        "samples": samples, "cadence": jetbot_cadence(arrivals, hz) if dds else None,
        "arrivals": [(tick, wall - arrivals[0][1]) for tick, wall in arrivals],
    }, (model, frames)


def jetbot_video(path, run, simulation):
    import mujoco
    from PIL import Image

    from tools.record_law_videos import encoder, hud

    model, frames = simulation
    model.vis.global_.offwidth, model.vis.global_.offheight = 768, 432
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    camera.type = mujoco.mjtCamera.mjCAMERA_TRACKING
    camera.trackbodyid = model.body("jetbot").id
    camera.distance, camera.azimuth, camera.elevation = .72, 132, -27
    proof = []
    path.parent.mkdir(parents=True, exist_ok=True)
    batch = run["physics_steps_per_batch"]
    with mujoco.Renderer(model, height=432, width=768) as renderer, encoder(path, (768, 432)) as emit:
        for index, qpos in enumerate(frames):
            tick, left, right, *_ = run["samples"][(index + 1) * batch - 1]
            data.qpos[:] = qpos
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=camera)
            raw = renderer.render()
            proof.append({"tick": tick, "sha256": sha256(raw.tobytes()).hexdigest()})
            emit(hud(Image.fromarray(raw), "Jetbot", "External ROS 2 PI · physics-step publication",
                     f"Simulation time {tick / 240:.3f} s | physics and joint states 240 Hz",
                     f"Left {left:.2f} rad/s | right {right:.2f} rad/s").tobytes())
    return proof


def run_jetbot(path, output, chart, video):
    runs = []
    frames = []
    for name, hz, timer in JETBOT_CASES:
        capture = video is not None and name == "external_step"
        run, simulation = jetbot_trial(path, name, hz, timer, capture=capture)
        runs.append(run)
        if capture:
            frames = jetbot_video(video, run, simulation)
    if chart:
        from tools.plot_jetbot_loop import plot

        plot(chart, runs)
    checks = [
        {"id": run["case"] + "_response_and_delivery",
         "pass": run["reaction_steps"] is not None and run["cadence"]["unique_sim_hz"] > 0}
        for run in runs
    ]
    expected_hz = 240
    step_rate = runs[2]["cadence"]["unique_sim_hz"]
    cadence = [{"id": "physics_step_delivered_cadence", "prediction_hz": expected_hz, "measured_hz": step_rate,
                "pass": abs(step_rate - expected_hz) <= .02 * expected_hz}]
    payload = result(
        "jetbot-loop-placement", "mujoco", engine_version(), "src/script/exp_planar_drive.py",
        {"model_sha256": sha256(path.read_bytes()).hexdigest(), "target_rad_s": JETBOT_TARGET,
         "kp": JETBOT_KP, "ki": JETBOT_KI, "torque_cap_nm": JETBOT_CAP, "torque_lag_s": JETBOT_LAG,
         "duration_s": JETBOT_SECONDS, "step_s": 1, "nominal_rtf": 1, "domain_id": int(os.environ["ROS_DOMAIN_ID"]),
         "localhost_only": True, "ros_distro": os.getenv("ROS_DISTRO"), "armature_kg_m2": 0,
         "cadence_window_s": [1, JETBOT_SECONDS - 1], "joint_state_depth": 32, "effort_depth": 1,
         "sample_columns": ["tick", "left_rad_s", "right_rad_s", "left_nm", "right_nm"],
         "arrival_columns": ["tick", "elapsed_wall_ns"]},
        {"cases": runs, "video_source_frames": frames}, cadence, checks,
        artifacts={"png": [chart.as_posix()] if chart else [], "mp4": video.name if video else None})
    write(output, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
