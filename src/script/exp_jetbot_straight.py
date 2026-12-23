import argparse
from copy import copy
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

HZ = 60
SUBSTEPS = 10
DRIVE_S = 12
SETTLE_S = 60
HEADING_START_S = 4
TARGET_RAD_S = 10
USD_RADIUS_M = 0.0335
DISTANCE_M = TARGET_RAD_S * USD_RADIUS_M * DRIVE_S
CONTROLLER_RADIUS_M = 0.03
CONTROLLER_TRACK_M = 0.1125
KP, KI = 0.005, 0.02
TORQUE_LIMIT = 0.3
WHEELS = ("left_wheel", "right_wheel")
CASTERS = ("caster_ball_front_collision", "caster_ball_back_collision")
CHART = "doc/experiments/charts/147-jetbot-straight.png"


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


def fit_geometry(straight, turn):
    def slope(pairs, name):
        pairs = list(pairs)
        denominator = sum(x * x for x, _ in pairs)
        if denominator <= 1e-12:
            raise ValueError(f"insufficient motion to fit {name}")
        return sum(x * y for x, y in pairs) / denominator

    radius = slope((((left + right) / 2, arc) for left, right, arc in straight), "radius")
    inverse_track = slope(((right - left, yaw) for left, right, yaw in turn), "track")
    if radius <= 0 or inverse_track <= 0:
        raise ValueError("nonpositive effective geometry")
    return radius, radius / inverse_track


def geometry_of(model, data):
    import mujoco
    import numpy as np

    collisions = [model.geom(name + "_collision") for name in WHEELS]
    visual_radii = []
    for name in WHEELS:
        visual = model.geom(name + "_visual")
        mesh = model.mesh(int(visual.dataid[0]))
        start, count = int(mesh.vertadr[0]), int(mesh.vertnum[0])
        pose = data.geom(visual.id)
        offsets = (model.mesh_vert[start:start + count] @ pose.xmat.reshape(3, 3).T
                   + pose.xpos - data.joint(name).xanchor)
        axis = data.joint(name).xaxis
        radial = offsets - np.outer(offsets @ axis, axis)
        visual_radii.append(float(np.linalg.norm(radial, axis=1).max()))
    return {
        "collision_type": ["sphere" if geom.type[0] == mujoco.mjtGeom.mjGEOM_SPHERE else str(int(geom.type[0]))
                           for geom in collisions],
        "collision_radius_m": [float(geom.size[0]) for geom in collisions],
        "visual_max_radial_extent_m": visual_radii,
        "joint_track_m": float(abs(data.joint(WHEELS[0]).xanchor[1]
                                   - data.joint(WHEELS[1]).xanchor[1])),
        "contact_track_m": float(abs(data.geom(collisions[0].id).xpos[1]
                                     - data.geom(collisions[1].id).xpos[1])),
    }


def settled_pose(template):
    import mujoco
    import numpy as np

    model = copy(template)
    model.opt.timestep = 1 / (HZ * SUBSTEPS)
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    model.dof_damping[:] = 1
    data = mujoco.MjData(model)
    mujoco.mj_step(model, data, nstep=SETTLE_S * HZ * SUBSTEPS)
    if any(w.number for w in data.warning) or not np.all(np.abs(data.qvel) < 1e-3):
        raise RuntimeError("Jetbot failed to settle")
    return data.qpos.copy(), data.qvel.tolist()


def trial(template, mode, targets, duration=DRIVE_S, caster_drag=False, delay_s=0, capture=None,
          substeps=SUBSTEPS, solver="Newton", ground=None, wheel_mu=1, pose=None):
    import mujoco
    import numpy as np

    model = copy(template)
    model.opt.timestep = 1 / (HZ * substeps)
    model.opt.solver = mujoco.mjtSolver.mjSOL_PGS if solver == "PGS" else mujoco.mjtSolver.mjSOL_NEWTON
    for name in WHEELS:
        model.geom(name + "_collision").friction[0] = wheel_mu
    if ground is not None:
        plane, = np.flatnonzero(model.geom_type == mujoco.mjtGeom.mjGEOM_PLANE)
        model.geom_priority[plane] = 3
        model.geom_friction[plane, 0] = ground
    if mode == "implicit":
        model.actuator_biastype[:] = mujoco.mjtBias.mjBIAS_AFFINE
        model.actuator_biasprm[:, 2] = -1
        model.actuator_ctrllimited[:] = False
        model.actuator_forcelimited[:] = True
        model.actuator_forcerange[:] = (-TORQUE_LIMIT, TORQUE_LIMIT)
    else:
        model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    if caster_drag:
        for name in CASTERS:
            model.geom(name).condim[0] = 3
            model.geom(name).friction[0] = 1
    data = mujoco.MjData(model)
    data.qpos[:] = settled_pose(template)[0] if pose is None else pose
    data.qvel[:] = 0
    mujoco.mj_forward(model, data)
    dofs = [int(model.joint(name).dofadr[0]) for name in WHEELS]
    angles = [int(model.joint(name).qposadr[0]) for name in WHEELS]
    mujoco.mj_kinematics(model, data)
    start_xy = data.body("jetbot").xpos[:2].copy()
    start_angles = data.qpos[angles].copy()
    start_matrix = data.body("jetbot").xmat.reshape(3, 3)
    start_yaw = math.atan2(start_matrix[1, 0], start_matrix[0, 0])
    rotation = np.array([[math.cos(start_yaw), math.sin(start_yaw)],
                         [-math.sin(start_yaw), math.cos(start_yaw)]])
    integral = np.zeros(2)
    trace = []
    arc = yaw = 0.0
    xy = np.zeros(2)
    targets = np.array(targets)
    start_time = data.time

    for tick in range(round(duration * HZ) + 1):
        if tick:
            command = targets if (tick - 1) >= round(delay_s * HZ) else np.zeros(2)
            if mode == "implicit":
                data.ctrl[:] = command
                mujoco.mj_step(model, data, nstep=substeps)
            elif mode == "velocity":
                for _ in range(substeps):
                    data.qfrc_applied[dofs] = np.clip(command - data.qvel[dofs],
                                                     -TORQUE_LIMIT, TORQUE_LIMIT)
                    mujoco.mj_step(model, data)
            else:
                error = command - data.qvel[dofs]
                candidate = integral + error / HZ
                requested = KP * error + KI * candidate
                torque = np.clip(requested, -TORQUE_LIMIT, TORQUE_LIMIT)
                integral = np.where((requested - torque) * error <= 0, candidate, integral)
                data.qfrc_applied[dofs] = torque
                mujoco.mj_step(model, data, nstep=substeps)
            mujoco.mj_kinematics(model, data)
            matrix = data.body("jetbot").xmat.reshape(3, 3)
            wrapped_yaw = math.atan2(matrix[1, 0], matrix[0, 0]) - start_yaw
            next_yaw = yaw + math.remainder(wrapped_yaw - yaw, 2 * math.pi)
            next_xy = rotation @ (data.body("jetbot").xpos[:2] - start_xy)
            mid_yaw = (yaw + next_yaw) / 2
            arc += float((next_xy - xy) @ (math.cos(mid_yaw), math.sin(mid_yaw)))
            xy, yaw = next_xy, next_yaw
        row = [tick / HZ, *xy, yaw, arc, *(data.qpos[angles] - start_angles)]
        trace.append(row)
        if capture is not None and tick < round(duration * HZ):
            capture(model, data, row)

    if (any(warning.number for warning in data.warning) or not np.isfinite(trace).all()
            or not math.isclose(data.time - start_time, duration, abs_tol=1e-7)):
        raise RuntimeError(f"Invalid Jetbot simulation state in {mode}")
    return np.asarray(trace)


def summarize(trace, target, radius):
    import numpy as np

    _, x, y, yaw, arc, left, right = trace[-1]
    ideal = target * radius * DRIVE_S
    rolled = radius * (left + right) / 2
    steady = trace[-1] - trace[2 * HZ]
    wheel_angle = steady[5:7].mean()
    headings = np.rad2deg(trace[trace[:, 0] >= HEADING_START_S, 3])
    moving = trace[np.hypot(trace[:, 1], trace[:, 2]) > 0.0002, 0]
    return dict(forward_m=x, lateral_m=y, heading_error_deg=math.degrees(yaw),
                shortfall_m=DISTANCE_M - x, command_no_slip_m=ideal,
                wheel_tracking_loss_m=ideal - rolled, rolling_loss_m=rolled - arc,
                heading_projection_loss_m=arc - x,
                steady_heading_mean_deg=headings.mean(),
                steady_heading_ptp_deg=np.ptp(headings),
                steady_speed_m_s=steady[4] / (DRIVE_S - 2),
                wheel_rad_s=(steady[5:7] / (DRIVE_S - 2)).tolist(),
                speed_ratio=steady[4] / (radius * wheel_angle),
                effective_radius_m=steady[4] / wheel_angle,
                wheel_mean_rad_s=wheel_angle / (DRIVE_S - 2),
                first_motion_s=moving[0] if moving.size else None)


def measure():
    import mujoco
    import numpy as np

    model = mujoco.MjModel.from_xml_path(str(model_path()))
    data = mujoco.MjData(model)
    mujoco.mj_kinematics(model, data)
    geometry = geometry_of(model, data)
    radius = sum(geometry["collision_radius_m"]) / 2
    cases = {
        "A": ("velocity", 0.3 / CONTROLLER_RADIUS_M, False, 0),
        "B": ("pi", TARGET_RAD_S, False, 0),
        "B delayed": ("pi", TARGET_RAD_S, False, 1.05),
        "A caster drag": ("velocity", TARGET_RAD_S, True, 0),
    }
    pose, residual = settled_pose(model)
    geometry.update(settle_qvel=residual)
    baseline = trial(model, "velocity", (cases["A"][1],) * 2, pose=pose)
    straight = np.diff(baseline[2 * HZ::6], axis=0)[:, [5, 6, 4]]
    pivots = [trial(model, "velocity", (-direction * 3, direction * 3), duration=4, pose=pose)
              for direction in (-1, 1)]
    turn = np.concatenate([np.diff(pivot[HZ::6], axis=0)[:, [5, 6, 3]] for pivot in pivots])
    fitted_radius, fitted_track = fit_geometry(straight, turn)
    geometry.update(effective_radius_m=fitted_radius, effective_track_m=fitted_track,
                    pivot_final_heading_deg=[math.degrees(pivot[-1, 3]) for pivot in pivots],
                    pivot_trace_10hz=[pivot[::6].tolist() for pivot in pivots])
    cases["B calibrated"] = ("pi", DISTANCE_M / DRIVE_S / fitted_radius, False, 0)
    runs = {}

    def add(name, mode, target, caster_drag=False, delay_s=0, substeps=SUBSTEPS,
            solver="Newton", ground=None, wheel_mu=1):
        trace = baseline if name == "A" else trial(
            model, mode, (target, target), caster_drag=caster_drag, delay_s=delay_s,
            substeps=substeps, solver=solver, ground=ground, wheel_mu=wheel_mu, pose=pose)
        runs[name] = dict(controller=mode, target_rad_s=target, caster_drag=caster_drag,
                          delay_s=delay_s, physics_hz=HZ * substeps, solver=solver,
                          ground_override=ground, wheel_mu=wheel_mu,
                          metrics=summarize(trace, target, radius),
                          heading_deg_60hz=np.rad2deg(trace[:, 3]).tolist(),
                          trace_10hz=trace[::6].tolist())

    for name, args in cases.items():
        add(name, *args)
    for steps in (1, 2, 4, 8):
        add(f"B {HZ * steps} Hz", "pi", TARGET_RAD_S, substeps=steps)
    add("B PGS 240 Hz", "pi", TARGET_RAD_S, substeps=4, solver="PGS")
    add("B wheel 0.5", "pi", TARGET_RAD_S, substeps=1, wheel_mu=0.5)
    add("B caster drag", "pi", TARGET_RAD_S, caster_drag=True, substeps=1)
    for steps, mu in ((1, 0.25), (1, 0.5), (1, 1), (4, 1), (10, 0.25), (10, 0.5), (10, 1)):
        add(f"Drive {HZ * steps} Hz ground {mu}", "implicit", TARGET_RAD_S,
            caster_drag=True, substeps=steps, ground=mu)
    return geometry, runs


def chart(runs, path):
    import matplotlib.pyplot as plt
    import numpy as np

    figure, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    forward, trajectory, heading, wheel = axes.flat
    for name in ("A", "B", "B delayed", "A caster drag", "B calibrated", "B 60 Hz"):
        run = runs[name]
        time, x, y, yaw, _, left, right = np.array(run["trace_10hz"]).T
        line, = forward.plot(time, x, label=name)
        color = line.get_color()
        trajectory.plot(x, 1000 * y, color=color)
        heading.plot(np.arange(len(run["heading_deg_60hz"])) / HZ, run["heading_deg_60hz"], color=color)
        wheel.plot(time[1:], np.diff((left + right) / 2) / np.diff(time), color=color)
    forward.plot([0, DRIVE_S], [0, DISTANCE_M], "k:", label="Collision-radius ideal")
    forward.legend(fontsize=8)
    forward.set(xlabel="Time (s)", ylabel="Forward travel (m)")
    trajectory.set(xlabel="Forward travel (m)", ylabel="Lateral drift (mm)")
    heading.set(xlabel="Time (s)", ylabel="Heading error (deg)")
    wheel.set(xlabel="Time (s)", ylabel="Mean wheel rate (rad/s)")
    figure.suptitle("Jetbot straight-line geometry and caster drag")
    for axis in axes.flat:
        axis.grid(alpha=0.25)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def record(runs, path):
    from contextlib import ExitStack

    import mujoco
    from PIL import Image
    from OpenGL import GL

    from tools.record_law_videos import FPS, SIZE, encoder, hud

    if FPS != HZ:
        raise ValueError("recording requires one frame per controller tick")
    frames = []
    renderers = set()
    template = mujoco.MjModel.from_xml_path(str(model_path()))
    with encoder(path, SIZE) as emit:
        for name in ("A", "B"):
            run = runs[name]
            with ExitStack() as stack:
                renderer = None
                camera = mujoco.MjvCamera()
                camera.distance, camera.azimuth, camera.elevation = 0.8, 140, -27

                def capture(model, data, row):
                    nonlocal renderer
                    if renderer is None:
                        renderer = stack.enter_context(mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]))
                        renderer.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW] = False
                    camera.lookat[:] = data.body("jetbot").xpos + (0.1, 0, 0.025)
                    renderer.update_scene(data, camera=camera)
                    raw = renderer.render()
                    if row[0] == 0:
                        renderers.add(GL.glGetString(GL.GL_RENDERER).decode())
                    frames.append(dict(lane=name, time_s=row[0],
                                       sha256=sha256(raw.tobytes()).hexdigest()))
                    detail = f"{name} | {run['controller']} | 10 rad/s | real time"
                    status = f"t = {row[0]:.3f} s | forward {row[1]:.3f} m | target {DISTANCE_M:.2f} m"
                    emit(hud(Image.fromarray(raw), "#147", "Jetbot straight line", detail, status).tobytes())

                trace = trial(template, run["controller"], (run["target_rad_s"],) * 2, capture=capture)
                if trace[::6].tolist() != run["trace_10hz"]:
                    raise RuntimeError("video replay diverged from measured trajectory")
    renderer_name, = renderers
    return frames, renderer_name


def validate_video(stream, retained, source_count):
    expected = 2 * HZ * DRIVE_S
    if (stream["avg_frame_rate"] != f"{HZ}/1" or float(stream["duration"]) != 2 * DRIVE_S
            or not int(stream["nb_read_frames"]) == retained == source_count == expected):
        raise ValueError("unexpected frame rate, duration or frame count")


def video_proof(path, frames):
    from imageio_ffmpeg import get_ffmpeg_exe

    fields = "codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_read_frames"
    output = subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
        "-show_entries", f"stream={fields}", "-of", "json", str(path)])
    stream, = json.loads(output)["streams"]
    decimate = "mpdecimate=hi=0:lo=0:frac=0"
    progress = subprocess.check_output([
        get_ffmpeg_exe(), "-v", "error", "-i", str(path), "-vf", decimate,
        "-fps_mode", "passthrough", "-progress", "pipe:1", "-f", "null", "-"], text=True)
    retained = int(dict(line.split("=", 1) for line in progress.splitlines())["frame"])
    validate_video(stream, retained, len(frames))
    return dict(ffprobe=stream, filter=decimate, retained_frames=retained,
                distinct_sources=len({frame["sha256"] for frame in frames}),
                mp4_sha256=sha256(path.read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description="Measure Jetbot straight travel and effective wheel geometry")
    parser.add_argument("--output", type=Path, default=Path("test/results/147.json"))
    parser.add_argument("--chart", type=Path, default=Path(CHART))
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    if not model_path().is_file():
        parser.error("needs local models: converted/jetbot-4.2.xml")

    geometry, runs = measure()
    chart(runs, args.chart)
    measurements = dict(geometry=geometry, runs=runs, source_frames=[])
    environment = {}
    if args.video:
        frames, environment["renderer"] = record(runs, args.video)
        measurements["source_frames"] = frames
        measurements["video_proof"] = video_proof(args.video, frames)
    checks = [dict(id="both_primary_lanes_move", **{"pass": all(
        runs[name]["metrics"]["forward_m"] > 2 for name in ("A", "B"))})]
    payload = result(
        "147", "mujoco", engine_version(), "native velocity feedback / wheel PI",
        dict(model="converted/jetbot-4.2.xml", controller_hz=HZ, primary_substeps=SUBSTEPS,
             primary_solver="Newton", integrator="implicitfast", settle_s=SETTLE_S, command_s=DRIVE_S,
             settle_damping=1, settle_hz=HZ * SUBSTEPS,
             heading_window_s=[HEADING_START_S, DRIVE_S], nominal_distance_m=DISTANCE_M,
             configured_radius_m=CONTROLLER_RADIUS_M,
             configured_track_m=CONTROLLER_TRACK_M, pi_kp=KP, pi_ki=KI, torque_limit_nm=TORQUE_LIMIT,
             trace_columns=["t_s", "forward_m", "lateral_m", "heading_rad", "body_arc_m",
                            "left_angle_rad", "right_angle_rad"]),
        measurements, [], checks, rendered=bool(args.video), environment=environment,
        artifacts={"png": [args.chart.name], "mp4": args.video.name if args.video else None})
    write(args.output, payload)


if __name__ == "__main__":
    main()
