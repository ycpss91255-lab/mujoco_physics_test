import argparse
from hashlib import sha256
import math
import os
from pathlib import Path

from .common.engine_version import engine_version
from .common.schema import result, write

HZ = 60
SUBSTEPS = 10
DRIVE_S = 12
SETTLE_S = 60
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


def trial(mode, targets, duration=DRIVE_S, caster_drag=False, delay_s=0, capture=None):
    import mujoco
    import numpy as np

    model = mujoco.MjModel.from_xml_path(str(model_path()))
    model.opt.timestep = 1 / (HZ * SUBSTEPS)
    model.opt.solver = mujoco.mjtSolver.mjSOL_NEWTON
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_ACTUATION
    if caster_drag:
        for name in CASTERS:
            model.geom(name).condim[0] = 3
            model.geom(name).friction[0] = 1
    data = mujoco.MjData(model)
    mujoco.mj_step(model, data, nstep=SETTLE_S * HZ * SUBSTEPS)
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
            if mode == "velocity":
                for _ in range(SUBSTEPS):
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
                mujoco.mj_step(model, data, nstep=SUBSTEPS)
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
    moving = trace[np.hypot(trace[:, 1], trace[:, 2]) > 0.0002, 0]
    return dict(forward_m=x, lateral_m=y, heading_error_deg=math.degrees(yaw),
                shortfall_m=DISTANCE_M - x, command_no_slip_m=ideal,
                wheel_tracking_loss_m=ideal - rolled, rolling_loss_m=rolled - arc,
                heading_projection_loss_m=arc - x,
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
    baseline = trial("velocity", (cases["A"][1],) * 2)
    straight = np.diff(baseline[2 * HZ::6], axis=0)[:, [5, 6, 4]]
    pivots = [trial("velocity", (-direction * 3, direction * 3), duration=4)
              for direction in (-1, 1)]
    turn = np.concatenate([np.diff(pivot[HZ::6], axis=0)[:, [5, 6, 3]] for pivot in pivots])
    fitted_radius, fitted_track = fit_geometry(straight, turn)
    geometry.update(effective_radius_m=fitted_radius, effective_track_m=fitted_track,
                    pivot_final_heading_deg=[math.degrees(pivot[-1, 3]) for pivot in pivots],
                    pivot_trace_10hz=[pivot[::6].tolist() for pivot in pivots])
    cases["B calibrated"] = ("pi", DISTANCE_M / DRIVE_S / fitted_radius, False, 0)
    runs = {}
    for name, (mode, target, drag, delay) in cases.items():
        trace = baseline if name == "A" else trial(mode, (target, target), caster_drag=drag, delay_s=delay)
        runs[name] = dict(controller=mode, target_rad_s=target, caster_drag=drag, delay_s=delay,
                          metrics=summarize(trace, target, radius), trace_10hz=trace[::6].tolist())
    return geometry, runs


def chart(runs, path):
    import matplotlib.pyplot as plt
    import numpy as np

    figure, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    forward, trajectory, heading, wheel = axes.flat
    for name, run in runs.items():
        time, x, y, yaw, _, left, right = np.array(run["trace_10hz"]).T
        line, = forward.plot(time, x, label=name)
        color = line.get_color()
        trajectory.plot(x, 1000 * y, color=color)
        heading.plot(time, np.rad2deg(yaw), color=color)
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

    from tools.record_law_videos import FPS, SIZE, encoder, hud

    if FPS != HZ:
        raise ValueError("recording requires one frame per controller tick")
    frames = []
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
                    frames.append(dict(lane=name, time_s=row[0],
                                       sha256=sha256(raw.tobytes()).hexdigest()))
                    detail = f"{name} | {run['controller']} | 10 rad/s | real time"
                    status = f"t = {row[0]:.3f} s | forward {row[1]:.3f} m | target {DISTANCE_M:.2f} m"
                    emit(hud(Image.fromarray(raw), "#147", "Jetbot straight line", detail, status).tobytes())

                trial(run["controller"], (run["target_rad_s"],) * 2, capture=capture)
    return frames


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
    frames = record(runs, args.video) if args.video else []
    checks = [dict(id="both_primary_lanes_move", **{"pass": all(
        runs[name]["metrics"]["forward_m"] > 2 for name in ("A", "B"))})]
    payload = result(
        "147", "mujoco", engine_version(), "native velocity feedback / wheel PI",
        dict(model="converted/jetbot-4.2.xml", controller_hz=HZ, substeps=SUBSTEPS,
             solver="Newton", integrator="implicitfast", settle_s=SETTLE_S, command_s=DRIVE_S,
             nominal_distance_m=DISTANCE_M, configured_radius_m=CONTROLLER_RADIUS_M,
             configured_track_m=CONTROLLER_TRACK_M, pi_kp=KP, pi_ki=KI, torque_limit_nm=TORQUE_LIMIT,
             trace_columns=["t_s", "forward_m", "lateral_m", "heading_rad", "body_arc_m",
                            "left_angle_rad", "right_angle_rad"]),
        dict(geometry=geometry, runs=runs, source_frames=frames), [], checks,
        artifacts={"png": [args.chart.name], "mp4": args.video.name if args.video else None})
    write(args.output, payload)


if __name__ == "__main__":
    main()
