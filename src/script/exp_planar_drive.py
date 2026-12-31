import argparse
from contextlib import ExitStack, nullcontext
import hashlib
import math
import os
from pathlib import Path
from statistics import mean, median, pstdev
from time import monotonic, sleep

if __package__:
    from .common import jetbot, laws, planar_ros
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common import jetbot, laws, planar_ros
    from common.engine_version import engine_version
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 200
MODEL_FREE_LANES = (("planar-drive",),)
LOCAL_VARIANTS = ((10, "--openbase"), (30, "--jetbot"))

DT = 1 / 60
MASS = 0.0786
SIDE = 0.3
INERTIA = MASS * SIDE**2 / 6
CASES = {
    "world_translation": (False, ((4, (0.5, 0, 0)),)),
    "body_arc": (True, ((4, (0.5, 0, 0.5)),)),
}

OPENBASE_CASES = {
    "world_translation": CASES["world_translation"],
    "world_lateral_yaw": (False, ((4, (0.5, 0.2, 0.5)), (1, (0, 0, 0)))),
}
OPENBASE_MJCF = Path("converted/mujoco/openbase-fixed-twist.xml")
OPENBASE_USD = Path("local/sim_asset_ws/src/usd/robot/guiritter/openbase/openbase.usda")


def openbase_model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    if not all((root / path).is_file() for path in (OPENBASE_MJCF, OPENBASE_USD)):
        raise FileNotFoundError(
            f"needs local models: stage {OPENBASE_USD} and {OPENBASE_MJCF} under ISAAC_TEST_MODELS"
        )
    return root / OPENBASE_MJCF


def openbase_checks(rows):
    limits = dict(position_error_m=1e-6, heading_error_rad=1e-6, linear_error_mps=1e-6,
                  angular_error_radps=1e-6, vertical_error_m=1e-6, contact_steps=0)
    checks = [laws.band(f"{row['case']}_{key}", row[key], 0, limit)
              for row in rows for key, limit in limits.items()]
    checks.append({"id": "openbase.cases",
                   "pass": sorted(row["case"] for row in rows) == sorted(OPENBASE_CASES)})
    return checks


def primitive_model(mujoco):
    return mujoco.MjModel.from_xml_string(f"""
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


def trial(name, body_frame, segments, emit, command=None, *, openbase_path=None):
    import mujoco

    if openbase_path is None:
        model = primitive_model(mujoco)
    else:
        import numpy as np

        model = mujoco.MjModel.from_xml_path(str(openbase_path))
        base = model.body("base_link").id
        root = model.joint("base_free")
        if (root.type[0] != mujoco.mjtJoint.mjJNT_FREE or root.bodyid[0] != base
                or model.nu or model.nmesh == 0):
            raise ValueError("expected a mesh-backed OpenBase with a free base_link and passive joints")
        model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_GRAVITY
        model.opt.integrator = mujoco.mjtIntegrator.mjINT_EULER
        model.opt.timestep = DT
        rotation = np.empty((3, 3))
        model.vis.map.znear = 0.001
    data = mujoco.MjData(model)
    if openbase_path is not None:
        pos_start, vel_start = root.qposadr[0], root.dofadr[0]
        qpos = data.qpos[pos_start:pos_start + 7]
        qvel = data.qvel[vel_start:vel_start + 6]
        start = qpos[:3].copy()
        initial_yaw = free_joint_yaw(mujoco, rotation, qpos)
        yaw = 0
        contact_steps = 0
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (1.4, 0.65, 0)
    camera.distance, camera.elevation = 4.2, -55

    close_camera = mujoco.MjvCamera()
    if openbase_path is not None:
        camera.lookat[:] = (1, 0.4, start[2] / 2)
        camera.distance, camera.elevation, camera.azimuth = 3.1, -22, 64
        close_camera.distance, close_camera.elevation, close_camera.azimuth = 0.19, -35, 120
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    inset = (mujoco.Renderer(model, height=126, width=224)
             if emit and openbase_path is not None else nullcontext())
    reference = (0, 0, 0)
    samples = []
    with context as renderer, inset as detail_renderer:
        for duration, twist in segments:
            if command is not None:
                twist = command(twist)
            for _ in range(round(duration / DT)):
                vx, vy, wz = twist
                if body_frame:
                    heading = data.qpos[2] if openbase_path is None else initial_yaw + yaw
                    cos_yaw, sin_yaw = math.cos(heading), math.sin(heading)
                    vx, vy = vx * cos_yaw - vy * sin_yaw, vx * sin_yaw + vy * cos_yaw
                if openbase_path is None:
                    data.qvel[:] = (vx, vy, wz)
                    mujoco.mj_step(model, data)
                    x, y, yaw = map(float, data.qpos)
                    actual_vx, actual_vy, actual_wz = map(float, data.qvel)
                else:
                    qvel[:3] = (vx, vy, 0)
                    qvel[3:] = wz * rotation[2, :]
                    mujoco.mj_step(model, data)
                    contact_steps += bool(data.ncon)
                    x, y, dz = map(float, qpos[:3] - start)
                    heading = free_joint_yaw(mujoco, rotation, qpos) - initial_yaw
                    yaw += math.remainder(heading - yaw, math.tau)
                    actual_vx, actual_vy = map(float, qvel[:2])
                    actual_wz = float(rotation[2, :] @ qvel[3:])
                reference = laws.integrate_twist(reference, twist, DT, body_frame)
                samples.append(dict(case=name, t_s=data.time, cmd_x_m=reference[0],
                                    cmd_y_m=reference[1], cmd_yaw_rad=reference[2],
                                    actual_x_m=x, actual_y_m=y, yaw_rad=yaw,
                                    cmd_vx_mps=vx, cmd_vy_mps=vy, cmd_wz_radps=wz,
                                    vx_mps=actual_vx, vy_mps=actual_vy, wz_radps=actual_wz))
                if openbase_path is not None:
                    samples[-1].update(dz_m=dz, vz_mps=float(qvel[2]))
                if renderer:
                    from PIL import Image

                    from tools.record_law_videos import hud

                    if detail_renderer:
                        mujoco.mj_forward(model, data)
                    renderer.update_scene(data, camera=camera)
                    image = Image.fromarray(renderer.render())
                    detail = f"Command vx={vx:.2f}, vy={vy:.2f} m/s | yaw rate={wz:.2f} rad/s"
                    actual = f"Measured x={x:.2f}, y={y:.2f} m | heading={yaw:.2f} rad"
                    if detail_renderer:
                        close_camera.lookat[:] = qpos[:3]
                        detail_renderer.update_scene(data, camera=close_camera)
                        image.paste(Image.fromarray(detail_renderer.render()), (532, 80))
                        rendered = image.tobytes()
                        actual = f"t={data.time:.3f} s | {actual}"
                        annotated = hud(image, "OpenBase /cmd_vel", name.replace("_", " ").title(),
                                        detail, actual)
                        emit(rendered, annotated.tobytes())
                    else:
                        emit(hud(image, "Planar base", name.replace("_", " ").title(),
                                 detail, actual).tobytes())
    row = dict(case=name, position_error_m=math.dist((x, y), reference[:2]),
               heading_error_rad=abs(yaw-reference[2]), final_pose=[x, y, yaw],
               predicted_pose=list(reference),
               linear_error_mps=max(math.hypot(p["vx_mps"]-p["cmd_vx_mps"], p["vy_mps"]-p["cmd_vy_mps"])
                                    for p in samples),
               angular_error_radps=max(abs(p["wz_radps"]-p["cmd_wz_radps"]) for p in samples))
    if openbase_path is not None:
        row.update(
            base_mass_kg=float(model.body_mass[base]),
            assembly_mass_kg=float(model.body_subtreemass[base]),
            mesh_count=model.nmesh,
            passive_hinges=int(np.count_nonzero(model.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)),
            contact_steps=contact_steps,
            vertical_error_m=max(abs(p["dz_m"]) for p in samples),
            position_error_m=max(math.dist((p["actual_x_m"], p["actual_y_m"]),
                                           (p["cmd_x_m"], p["cmd_y_m"])) for p in samples),
            heading_error_rad=max(abs(p["yaw_rad"] - p["cmd_yaw_rad"]) for p in samples),
        )
    return row, samples


def free_joint_yaw(mujoco, rotation, qpos):
    mujoco.mju_quat2Mat(rotation.ravel(), qpos[3:])
    return math.atan2(rotation[1, 0], rotation[0, 0])


def main():
    parser = argparse.ArgumentParser(description="Verify prescribed planar twists against SE(2) integration.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--ros", action="store_true")
    parser.add_argument("--openbase", action="store_true")
    parser.add_argument("--frame-hashes", type=Path)
    parser.add_argument("--jetbot", action="store_true")
    parser.add_argument("--chart", type=Path)

    args = parser.parse_args()
    if args.jetbot:
        if args.openbase or args.frame_hashes or args.ros:
            parser.error("--jetbot uses its own ROS bridge and frame hashes")
        path = jetbot.model_path()
        if not path.is_file():
            parser.error("needs local models (converted Jetbot MJCF under ISAAC_TEST_MODELS)")
        domain = os.environ.get("ROS_DOMAIN_ID", "")
        if not domain.isdigit() or int(domain) == 0 or os.environ.get("ROS_LOCALHOST_ONLY") != "1":
            parser.error("set an isolated ROS_DOMAIN_ID and ROS_LOCALHOST_ONLY=1")
        return run_jetbot(path, args.out, args.chart, args.video)
    if args.chart:
        parser.error("--chart requires --jetbot")
    path = None
    if args.openbase:
        if not args.ros:
            parser.error("--openbase requires --ros")
        if bool(args.video) != bool(args.frame_hashes):
            parser.error("--openbase requires --video and --frame-hashes together")
        if (not os.environ.get("ROS_DOMAIN_ID", "").isdigit()
                or os.environ["ROS_DOMAIN_ID"] == "0"
                or os.environ.get("ROS_LOCALHOST_ONLY") != "1"):
            parser.error("--openbase requires an isolated ROS_DOMAIN_ID and ROS_LOCALHOST_ONLY=1")
        try:
            path = openbase_model_path()
            model_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        except FileNotFoundError as error:
            parser.error(str(error))
    elif args.frame_hashes:
        parser.error("--frame-hashes requires --openbase")
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, (768, 432))
    else:
        context = nullcontext()
    cases = OPENBASE_CASES if args.openbase else CASES
    hashes = []
    with ExitStack() as stack:
        writer = stack.enter_context(context)
        command = stack.enter_context(planar_ros.planar_cmd_vel()) if args.ros else None
        emit = writer
        if args.openbase and writer:
            def emit(rendered, annotated):
                hashes.append((hashlib.sha256(rendered).hexdigest(),
                               hashlib.sha256(annotated).hexdigest()))
                writer(annotated)

        runs = [trial(name, body_frame, segments, emit, command, openbase_path=path)
                for name, (body_frame, segments) in cases.items()]
    if args.frame_hashes:
        args.frame_hashes.write_text("frame render_sha256 encoder_input_sha256\n" + "".join(
            f"{i} {rendered} {annotated}\n"
            for i, (rendered, annotated) in enumerate(hashes, 1)
        ))
    rows = [row for row, _ in runs]
    trace = [sample for _, samples in runs for sample in samples]
    params = {"dt_s": DT, "segments": cases, "command_source": "/cmd_vel" if args.ros else "direct"}
    if args.openbase:
        item = "openbase-ros-planar"
        params.update(model=str(OPENBASE_MJCF), model_sha256=model_sha256, source_stage=str(OPENBASE_USD),
                      gravity_enabled=False)
        measurements = {"cases": rows, "frames": trace}
        checks = openbase_checks(rows)
    else:
        item = "planar-drive"
        params.update(chassis_mass_kg=MASS, chassis_inertia_kg_m2=INERTIA)
        measurements = {"cases": rows, "samples": trace}
        checks = laws.planar_drive(rows)
    payload = result(item, "mujoco", engine_version(), "src/script/exp_planar_drive.py",
                     params, measurements, checks, [],
                     rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


JETBOT_SECONDS = 8
JETBOT_CASES = (
    ("internal", 60, None),
    ("external", 60, None),
    ("external_step", 240, None),
    ("external_timer", 240, 240),
    ("external_timer_60", 240, 60),
    ("external_step_120", 120, None),
)


def applied_effort_hz(samples, hz, start, end):
    changes = sum(a[3:] != b[3:] for a, b in zip(samples, samples[1:])
                  if start * hz < b[0] <= end * hz)
    return changes / (end - start)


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


def pace_step(started, tick, hz):
    delay = started + tick / hz - monotonic()
    if delay > 0:
        sleep(delay)


def step_response(samples, hz):
    speeds = [(tick, (left + right) / 2) for tick, left, right, *_ in samples]
    low, high = (next((tick for tick, speed in speeds if speed >= fraction * jetbot.TARGET), None)
                 for fraction in (.1, .9))

    def metrics(values, prefix, first_step):
        peak = max(values, default=None)
        last_outside = max((i for i, v in enumerate(values) if abs(v - jetbot.TARGET) > .02 * jetbot.TARGET),
                           default=-1)
        settled = first_step + last_outside + 1
        return {
            prefix + "overshoot_pct": max(0, peak / jetbot.TARGET - 1) * 100 if peak is not None else None,
            prefix + "settling_ms": settled * 1000 / hz if settled <= len(samples) else None,
        }

    raw = [speed for _, speed in speeds]
    window = round(.15 * hz)
    smooth = [mean(raw[i - window:i]) for i in range(window, len(raw) + 1)]
    return {"rise_ms": (high - low) * 1000 / hz if high is not None else None,
            **metrics(raw, "", 1), **metrics(smooth, "smoothed_", window)}


def jetbot_trial(path, name, hz, wall_hz, realtime=True, capture=False, phase_steps=None):
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(path))
    model.opt.timestep = 1 / hz
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    data = mujoco.MjData(model)
    joints = [model.joint(wheel).id for wheel in planar_ros.WHEEL_NAMES]
    dofs = jetbot.wheel_dofs(model)
    positions = model.jnt_qposadr[joints]
    model.dof_armature[dofs] = 0
    mujoco.mj_setConst(model, data)
    controller = jetbot.JetbotPI(hz)
    external = name != "internal"
    bridge = planar_ros.jetbot_dds(hz, external, controller, wall_hz, phase_steps) if realtime else nullcontext()
    samples, frames, command_ages = [], [], []
    frame_stride = hz // 60
    source_tick, effort = None, (0., 0.)
    with bridge as dds:
        started = monotonic()
        for tick in range(JETBOT_SECONDS * hz):
            if realtime:
                pace_step(started, tick, hz)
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
            if capture and (tick + 1) % frame_stride == 0:
                frames.append(data.qpos.copy())
        if realtime:
            pace_step(started, JETBOT_SECONDS * hz, hz)
        elapsed = monotonic() - started
    baseline = samples[hz - 1][1:3]
    reaction = next((tick - hz for tick, left, right, _, _ in samples[hz:]
                     if min(left - baseline[0], right - baseline[1]) >= .05), None)
    first_effort = next((tick - hz for tick, _, _, left, right in samples[hz:] if max(left, right) > 0), None)
    late = list(zip(*samples[-2 * hz:]))
    arrivals = [(tick, wall) for tick, wall in dds[2] if hz <= tick <= (JETBOT_SECONDS - 1) * hz] if dds else []
    return {
        "case": name, "physics_hz": hz, "physics_steps_per_batch": 1, "wall_timer_hz": wall_hz,
        "rtf": JETBOT_SECONDS / elapsed, "reaction_steps": reaction,
        "first_effort_steps": first_effort, "median_feedback_to_integrated_steps": median(command_ages) if command_ages else None,
        **step_response(samples[hz:], hz),
        "pre_step_rad_s": baseline,
        "applied_effort_hz": applied_effort_hz(samples, hz, 1, JETBOT_SECONDS - 1),
        "late_error_rad_s": [mean(wheel) - jetbot.TARGET for wheel in late[1:3]],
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
    model.vis.quality.offsamples = 0
    model.vis.quality.shadowsize = 256
    proof = []
    path.parent.mkdir(parents=True, exist_ok=True)
    frame_stride = run["physics_hz"] // 60
    with mujoco.Renderer(model, height=432, width=768) as renderer, encoder(path, (768, 432)) as emit:
        from OpenGL import GL

        print("GL_RENDERER", GL.glGetString(GL.GL_RENDERER).decode(), flush=True)
        for index, qpos in enumerate(frames):
            tick, left, right, *_ = run["samples"][(index + 1) * frame_stride - 1]
            data.qpos[:] = qpos
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=camera)
            raw = renderer.render()
            proof.append({"tick": tick, "sha256": hashlib.sha256(raw.tobytes()).hexdigest()})
            emit(hud(Image.fromarray(raw), "Jetbot", "External ROS 2 PI · physics-step publication",
                     f"Simulation time {tick / 240:.3f} s | physics and joint states 240 Hz",
                     f"Left {left:.2f} rad/s | right {right:.2f} rad/s").tobytes())
    return proof


def timer_phase_sweep(path):
    metrics = ("reaction_steps", "first_effort_steps", "median_feedback_to_integrated_steps",
               "rise_ms", "overshoot_pct")
    trials = []
    for offset in (.5, 1.5, 2.5, 3.5) * 2:
        run, _ = jetbot_trial(path, "external_timer_60", 240, 60, phase_steps=offset)
        trials.append({"phase_steps": offset, **{key: run[key] for key in metrics}})
    summary = {}
    for key in metrics:
        values = [trial[key] for trial in trials]
        summary[key] = {"min": min(values), "median": median(values), "max": max(values)}
    return {"case": "external_timer_60", "trials": trials, "summary": summary}


def run_jetbot(path, output, chart, video):
    runs = []
    recording = None
    before = float(Path("/proc/loadavg").read_text().split()[0])
    for name, hz, timer in JETBOT_CASES:
        capture = video is not None and name == "external_step"
        run, simulation = jetbot_trial(path, name, hz, timer, capture=capture)
        runs.append(run)
        if capture:
            recording = run, simulation
    after = float(Path("/proc/loadavg").read_text().split()[0])
    sweep = timer_phase_sweep(path)
    sweep_after = float(Path("/proc/loadavg").read_text().split()[0])
    frames = jetbot_video(video, *recording) if recording else []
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
        {"model_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "target_rad_s": jetbot.TARGET,
         "kp": jetbot.KP, "ki": jetbot.KI, "torque_cap_nm": jetbot.TORQUE_LIMIT, "torque_lag_s": jetbot.TORQUE_LAG_S,
         "duration_s": JETBOT_SECONDS, "step_s": 1, "nominal_rtf": 1, "armature_kg_m2": 0,
         "cadence_window_s": [1, JETBOT_SECONDS - 1], "joint_state_depth": 32, "effort_depth": 1,
         "sample_columns": ["tick", "left_rad_s", "right_rad_s", "left_nm", "right_nm"],
         "arrival_columns": ["tick", "elapsed_wall_ns"]},
        {"cases": runs, "video_source_frames": frames, "timer_phase_sweep": sweep}, cadence, checks,
        rendered=bool(video),
        environment={"ros_localhost_only": os.getenv("ROS_LOCALHOST_ONLY") == "1",
                     "ros_distro": os.getenv("ROS_DISTRO", "unknown"),
                     "load_1min_before": before, "load_1min_after": after,
                     "phase_load_1min_before": after, "phase_load_1min_after": sweep_after},
        artifacts={"png": [chart.as_posix()] if chart else [], "mp4": video.name if video else None})
    write(output, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
