import argparse
from contextlib import nullcontext
from hashlib import sha256
import math
import os
from pathlib import Path

from .common.engine_version import engine_version
from .common.laws import integrate_twist
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True
FPS = 60
DT = 1 / FPS
SIZE = (768, 432)
WHEEL_RADIUS = 0.01905
WHEEL_OFFSET = 0.04
MODEL = Path("tmp/mujoco_physics_test-167/openbase-167.xml")
WHEELS = ("left_rim_joint", "back_rim_joint", "right_rim_joint")
CASES = {
    "forward": ((0.5, 0.0, 0.0), 2.0),
    "lateral": ((0.0, 0.3, 0.0), 2.0),
    "arc": ((0.25, 0.10, 0.6), 2.0),
}


def model_path():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / MODEL


def wheel_rates(twist):
    vx, vy, wz = twist
    side = math.sqrt(3) * vy / 2
    turn = WHEEL_OFFSET * wz
    speeds = (-vx / 2 - side + turn, vx + turn, -vx / 2 + side + turn)
    return tuple(speed / WHEEL_RADIUS for speed in speeds)


def smoke_check(final_pose):
    x, y, _ = final_pose
    error = max(abs(x - 1.0), abs(y))
    return {"id": "isaac_planar_smoke", "observed_m": float(error),
            "tolerance_m": 0.05, "pass": bool(x > 0 and error <= 0.05)}


def measurements(model, data, base):
    import mujoco
    import numpy as np

    rotation = data.xmat[base].reshape(3, 3)
    heading = math.atan2(rotation[1, 0], rotation[0, 0])
    velocity = np.zeros(6)
    mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_BODY, base, velocity, 0)
    c, s = math.cos(heading), math.sin(heading)
    vx, vy = velocity[3:5]
    return (*map(float, data.xpos[base, :2]), heading), (c * vx + s * vy, -s * vx + c * vy, velocity[2])


def trial(model, case, twist, duration, exchange, emit):
    import mujoco
    import numpy as np

    data = mujoco.MjData(model)
    substeps = round(DT / model.opt.timestep)
    if not math.isclose(substeps * model.opt.timestep, DT):
        raise ValueError("Model timestep must divide the 60 Hz sample period")
    base = model.body("base_link").id
    joints = [model.joint(name).id for name in WHEELS]
    actuators = [model.actuator(name).id for name in WHEELS]
    dofs = model.jnt_dofadr[joints]
    floor = model.geom("floor").id
    rim_bodies = model.jnt_bodyid[joints]
    rollers = {body: index for index, rim in enumerate(rim_bodies)
               for body in range(1, model.nbody) if model.body_parentid[body] == rim}
    if set(rollers.values()) != {0, 1, 2}:
        raise ValueError("Expected passive roller bodies on all three rims")

    mujoco.mj_step(model, data, nstep=60 * substeps)
    mujoco.mj_forward(model, data)
    initial, _ = measurements(model, data, base)
    z = float(data.xpos[base, 2])
    target = (0.0, 0.0, 0.0)
    twist = exchange(twist)
    rates = wheel_rates(twist)
    data.ctrl[actuators] = rates
    jacobian = np.empty((3, model.nv))
    rotation = np.array([[math.cos(initial[2]), math.sin(initial[2])],
                         [-math.sin(initial[2]), math.cos(initial[2])]])
    samples = []
    context = mujoco.Renderer(model, height=SIZE[1], width=SIZE[0]) if emit else nullcontext()
    with context as renderer:
        for frame in range(round(duration * FPS)):
            mujoco.mj_step(model, data, nstep=substeps)
            mujoco.mj_forward(model, data)
            pose, achieved = measurements(model, data, base)
            xy = rotation @ (np.array(pose[:2]) - initial[:2])
            yaw = math.atan2(math.sin(pose[2] - initial[2]), math.cos(pose[2] - initial[2]))
            relative_pose = [*xy, yaw]
            target = integrate_twist(target, twist, DT)
            slip = [[], [], []]
            for contact in data.contact:
                if floor not in contact.geom or contact.efc_address < 0:
                    continue
                geom = contact.geom[1] if contact.geom[0] == floor else contact.geom[0]
                body = model.geom_bodyid[geom]
                if body not in rollers:
                    continue
                wheel = rollers[body]
                axis = data.xaxis[joints[wheel]]
                rolling = np.cross(axis, (0, 0, 1))
                rolling /= np.linalg.norm(rolling)
                mujoco.mj_jac(model, data, jacobian, None, contact.pos, body)
                slip[wheel].append(float(rolling @ jacobian @ data.qvel))
            samples.append(dict(t_s=(frame + 1) * DT, pose=relative_pose, target_pose=target,
                                twist=achieved, command=twist, wheel_rates=data.qvel[dofs].tolist(),
                                target_wheel_rates=rates, rolling_slip_mps=[
                                    math.sqrt(sum(v * v for v in wheel) / len(wheel)) if wheel else None
                                    for wheel in slip]))
            if renderer:
                draw(renderer, data, case, frame, twist, achieved, pose, emit)

    actual = samples[-1]["pose"]
    summary = dict(final_pose=actual, target_pose=target, settled_base_z_m=z,
                   final_xy_error_m=math.dist(actual[:2], target[:2]),
                   final_yaw_error_rad=abs(actual[2] - target[2]),
                   twist_rmse=np.sqrt(np.mean((np.array([s["twist"] for s in samples]) - twist) ** 2,
                                              axis=0)).tolist(),
                   contact_samples=[sum(s["rolling_slip_mps"][i] is not None for s in samples)
                                    for i in range(len(WHEELS))])
    summary["rolling_slip_rms_mps"] = [
        math.sqrt(sum(v * v for v in values) / len(values)) if values else None
        for values in ([s["rolling_slip_mps"][i] for s in samples if s["rolling_slip_mps"][i] is not None]
                       for i in range(len(WHEELS)))]
    return dict(case=case, summary=summary, samples=samples)


def draw(renderer, data, case, frame, twist, achieved, pose, emit):
    import mujoco
    from PIL import Image

    from tools.record_law_videos import hud

    camera = mujoco.MjvCamera()
    camera.lookat[:] = (pose[0], pose[1], 0)
    camera.distance, camera.elevation, camera.azimuth = 0.36, -58, 135
    renderer.update_scene(data, camera=camera)
    pixels = renderer.render()
    image = Image.fromarray(pixels)
    detail = "Command (vx, vy, wz) = " + ", ".join(f"{value:+.2f}" for value in twist)
    actual = "Measured (vx, vy, wz) = " + ", ".join(f"{value:+.2f}" for value in achieved)
    emit(hud(image, "OpenBase", f"{case.title()} | {(frame + 1) / FPS:.3f} s",
             detail, actual).tobytes(), pixels.tobytes())


def chart(runs, path):
    import matplotlib.pyplot as plt
    import numpy as np

    fig, axes = plt.subplots(4, len(runs), figsize=(14, 10), sharex=True, layout="constrained")
    for column, run in enumerate(runs):
        t = [sample["t_s"] for sample in run["samples"]]
        axes[0, column].set_title(run["case"].title())
        signals = [
            ("twist", "command", ("vx (m/s)", "vy (m/s)", "yaw rate (rad/s)")),
            ("pose", "target_pose", ("x (m)", "y (m)", "yaw (rad)")),
            ("wheel_rates", "target_wheel_rates", ("left", "back", "right")),
            ("rolling_slip_mps", None, ("left", "back", "right")),
        ]
        for row, (actual, target, labels) in enumerate(signals):
            ax = axes[row, column]
            values = np.array([sample[actual] for sample in run["samples"]], dtype=float)
            for index, label in enumerate(labels):
                line, = ax.plot(t, values[:, index], label=label)
                if target:
                    ax.plot(t, [sample[target][index] for sample in run["samples"]],
                            color=line.get_color(), linestyle="--", alpha=0.7)
            ax.grid(alpha=0.25)
            if column == 0:
                ax.legend(loc="best", fontsize=8)
        axes[-1, column].set_xlabel("Simulation time (s)")
    for ax, label in zip(axes[:, 0], ("Body twist", "Relative pose", "Rim speed (rad/s)", "Rolling slip (m/s)")):
        ax.set_ylabel(label)
    fig.suptitle("OpenBase /cmd_vel | measured (solid), commanded or integrated (dashed)")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Measure a contact-driven OpenBase receiving ROS Twist.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chart", type=Path)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    path = model_path()
    if not path.is_file():
        parser.error(f"needs local models: {MODEL} under ISAAC_TEST_MODELS")
    if os.environ.get("ROS_LOCALHOST_ONLY") != "1" or os.environ.get("ROS_DOMAIN_ID") != "167":
        parser.error("OpenBase requires ROS_LOCALHOST_ONLY=1 and ROS_DOMAIN_ID=167")

    import mujoco

    from .common.planar_ros import planar_cmd_vel

    context = nullcontext()
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, SIZE)
    frames = []
    render_frames = []
    model = mujoco.MjModel.from_xml_path(str(path))
    with planar_cmd_vel() as exchange, context as send:
        def emit(pixels, rendered):
            frames.append(sha256(pixels).hexdigest())
            render_frames.append(sha256(rendered).hexdigest())
            send(pixels)

        runs = [trial(model, case, twist, duration, exchange, emit if send else None)
                for case, (twist, duration) in CASES.items()]
    checks = [smoke_check(runs[0]["summary"]["final_pose"])]
    checks.extend({"id": f"{r['case']}_roller_contact",
                   "pass": all(count > 0 for count in r["summary"]["contact_samples"])} for r in runs)
    if args.chart:
        chart(runs, args.chart)
    payload = result("openbase-ros-true-l2", "mujoco", engine_version(),
                     "src/script/exp_openbase_ros_true_l2.py",
                     dict(upstream_revision="05dfe70f8efb207b20a9f2b79d7883473ce044cc",
                          command_topic="/cmd_vel",
                          wheel_order=WHEELS, wheel_radius_m=WHEEL_RADIUS, wheel_offset_m=WHEEL_OFFSET,
                          timestep_s=model.opt.timestep, sample_hz=FPS, cases=CASES),
                     dict(cases=runs, source_frame_sha256=frames, rendered_frame_sha256=render_frames), [], checks,
                     rendered=bool(args.video),
                     environment=dict(ros_localhost_only=True, ros_distro=os.environ["ROS_DISTRO"],
                                      dockerfile="docker/167.Dockerfile"),
                     differences=["Isaac sets a kinematic chassis pose. MuJoCo drives the three rims against "
                                  "the ground through passive rollers.",
                                  "The planar smoke uses displacement from the settled start. Chassis height "
                                  "is determined by wheel contact."],
                     artifacts={"png": [args.chart.name] if args.chart else [],
                                "mp4": args.video.name if args.video else None})
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
