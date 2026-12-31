import argparse
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import dataclass
from hashlib import sha256
import math
import os
from pathlib import Path
from time import monotonic

if __package__:
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common.engine_version import engine_version
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = True
FPS = 60
SUBSTEPS = 10
SIZE = (768, 432)
SEGMENTS = (
    ("initialize", 3, 0, 0),
    ("approach", 4, 0.9, 0),
    ("insert", 3, 1.0, 0),
    ("lift", 4, 0, 0.4),
    ("carry", 8, -2.0, 0.4),
    ("lower", 4, 0, 0),
    ("withdraw", 5, -2.0, 0),
    ("settle", 1, 0, 0),
)
DOMAIN = "166"
TOPICS = ("/forklift_blocky/cmd_vel", "/forklift_blocky/lift_command")


@dataclass(frozen=True)
class Command:
    phase: str
    twist: tuple
    lift: float


def commands():
    previous_height = 0
    for phase, duration, distance, height in SEGMENTS:
        count = duration * FPS
        for frame in range(1, count + 1):
            elapsed = (frame - 0.5) / FPS
            ramp = min(elapsed / 0.5, (duration - elapsed) / 0.5, 1)
            velocity = distance * ramp / (duration - 0.5)
            yield Command(phase, (velocity, 0, 0),
                          previous_height + (height - previous_height) * frame / count)
        previous_height = height


def model_path():
    root = Path(os.getenv("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted/mujoco/forklift-blocky-driver.xml"


@contextmanager
def ros_commands():
    if os.getenv("ROS_DOMAIN_ID") != DOMAIN or os.getenv("ROS_LOCALHOST_ONLY") != "1":
        raise RuntimeError(f"Set ROS_DOMAIN_ID={DOMAIN} and ROS_LOCALHOST_ONLY=1")
    from geometry_msgs.msg import Twist
    import rclpy
    from rclpy.executors import SingleThreadedExecutor
    from std_msgs.msg import Float64

    context = rclpy.Context()
    rclpy.init(context=context)
    with ExitStack() as stack:
        stack.callback(rclpy.try_shutdown, context=context)
        source = rclpy.create_node("forklift_sequence", context=context)
        stack.callback(source.destroy_node)
        drive = rclpy.create_node("forklift_drive", context=context)
        stack.callback(drive.destroy_node)
        executor = SingleThreadedExecutor(context=context)
        stack.callback(executor.shutdown)
        executor.add_node(drive)
        twist_pub = source.create_publisher(Twist, TOPICS[0], 10)
        lift_pub = source.create_publisher(Float64, TOPICS[1], 10)
        received = {}
        drive.create_subscription(
            Twist, TOPICS[0],
            lambda msg: received.update(twist=(msg.linear.x, msg.linear.y, msg.angular.z)), 10,
        )
        drive.create_subscription(
            Float64, TOPICS[1], lambda msg: received.update(lift=msg.data), 10,
        )
        deadline = monotonic() + 5
        while not (twist_pub.get_subscription_count() and lift_pub.get_subscription_count()):
            if monotonic() >= deadline:
                raise RuntimeError("Forklift ROS subscriptions were not discovered")
            executor.spin_once(timeout_sec=0.05)

        def exchange(twist, lift):
            message = Twist()
            message.linear.x, message.linear.y, message.angular.z = map(float, twist)
            received.clear()
            twist_pub.publish(message)
            lift_pub.publish(Float64(data=lift))
            deadline = monotonic() + 2
            while len(received) < 2 and monotonic() < deadline:
                executor.spin_once(timeout_sec=0.02)
            if received != {"twist": twist, "lift": lift}:
                raise RuntimeError(f"Unexpected forklift ROS command readback: {received}")
            return received["twist"], received["lift"]

        yield exchange


def measure(data, pallet, fork, deck, floor, fork_geoms, pallet_geoms):
    rotation = fork.xmat.reshape(3, 3)
    position = rotation.T @ (pallet.xpos - fork.xpos)
    orientation = rotation.T @ pallet.xmat.reshape(3, 3)
    pairs = [{contact.geom1, contact.geom2} for contact in data.contact if contact.efc_address >= 0]
    support = sum({geom, deck} in pairs for geom in fork_geoms)
    grounded = any(floor in pair and pair & pallet_geoms for pair in pairs)
    return position.tolist(), orientation.flatten().tolist(), support, grounded


def summarize(samples, initial, target):
    phases = {phase: [row for row in samples if row["phase"] == phase]
              for phase, *_ in SEGMENTS}
    ends = {phase: rows[-1] for phase, rows in phases.items()}
    carry = phases["carry"]
    reference = ends["lift"]
    for row in carry:
        row["slip_m"] = math.dist(reference["pallet_in_fork_m"], row["pallet_in_fork_m"])
        cosine = (sum(a * b for a, b in zip(reference["pallet_in_fork_rotation"],
                                             row["pallet_in_fork_rotation"])) - 1) / 2
        row["rotation_drift_deg"] = math.degrees(math.acos(max(-1, min(1, cosine))))
    final = ends["settle"]
    placement_error = math.dist(final["pallet_m"][:2], target)
    tracking = [row["lift_m"] - row["lift_command_m"] for row in samples]
    slip = max(row["slip_m"] for row in carry)
    checks = {
        "initialize": ends["initialize"]["grounded"],
        "approach": abs(ends["approach"]["tip_overlap_m"]) <= 0.005 and ends["approach"]["grounded"],
        "insert": ends["insert"]["tip_overlap_m"] >= 0.9 and ends["insert"]["grounded"]
                  and math.dist(ends["insert"]["pallet_m"], initial) < 0.01,
        "lift": reference["pallet_m"][2] - initial[2] > 0.35 and reference["fork_support"] == 2,
        "carry": slip < 0.02 and ends["carry"]["fork_support"] == 2
                 and all(not row["grounded"] and row["pallet_m"][2] - initial[2] > 0.35
                         for row in carry),
        "lower": ends["lower"]["grounded"] and ends["lower"]["fork_support"] == 0,
        "withdraw": ends["withdraw"]["tip_overlap_m"] < -0.1 and ends["withdraw"]["grounded"],
        "settle": final["grounded"] and final["pallet_speed_mps"] < 0.01 and placement_error < 0.03,
        "lift_tracking": max(map(abs, tracking)) < 0.005,
    }
    traced = [row for index, row in enumerate(samples, 1) if index % 6 == 0]
    metrics = dict(phase_end=ends, samples=traced, carry_peak_slip_m=slip,
                   carry_peak_rotation_drift_deg=max(row["rotation_drift_deg"] for row in carry),
                   carry_supported_frames=sum(row["fork_support"] > 0 for row in carry),
                   carry_total_frames=len(carry),
                   lift_peak_error_m=max(map(abs, tracking)),
                   lift_rmse_m=math.sqrt(sum(error**2 for error in tracking) / len(tracking)),
                   target_xy_m=target, final_placement_error_m=placement_error,
                   final_yaw_error_deg=abs(final["pallet_yaw_deg"]))
    return metrics, [{"id": phase, "pass": bool(passed)} for phase, passed in checks.items()]


def trial(path, exchange, emit=None, hash_frame=None):
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(path))
    if not math.isclose(model.opt.timestep * SUBSTEPS, 1 / FPS):
        raise ValueError("Expected 10 physics substeps per 60 Hz command")
    data = mujoco.MjData(model)
    pallet, fork = data.body("pallet"), data.body("fork_frame")
    chassis, lift = data.joint("drive_x"), data.joint("lift")
    forks = [model.geom(name).id for name in ("left_fork", "right_fork")]
    deck, floor = model.geom("top_deck").id, model.geom("floor").id
    pallet_body = model.body("pallet")
    start = int(pallet_body.geomadr[0])
    pallet_geoms = set(range(start, start + int(pallet_body.geomnum[0])))
    initial = pallet_body.pos.tolist()
    target = [initial[0] + next(distance for phase, _, distance, _ in SEGMENTS if phase == "carry"),
              initial[1]]
    tip = model.geom(forks[0]).pos[0] + model.geom(forks[0]).size[0]
    samples = []
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (0.75, 0, 0.8)
    camera.distance, camera.azimuth, camera.elevation = 9, 108, -19
    context = mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]) if emit else nullcontext()
    with context as renderer:
        for command in commands():
            (forward, lateral, yaw_rate), height = exchange(command.twist, command.lift)
            for remaining in range(SUBSTEPS, 0, -1):
                heading = data.joint("drive_yaw").qpos[0]
                c, s = math.cos(heading), math.sin(heading)
                data.joint("drive_x").qvel[0] = c * forward - s * lateral
                data.joint("drive_y").qvel[0] = s * forward + c * lateral
                data.joint("drive_yaw").qvel[0] = yaw_rate
                lift.qvel[0] = (height - lift.qpos[0]) / (remaining * model.opt.timestep)
                mujoco.mj_step(model, data)
            mujoco.mj_forward(model, data)
            local_pos, local_rot, support, grounded = measure(
                data, pallet, fork, deck, floor, forks, pallet_geoms)
            pallet_x, _, _ = pallet.xpos
            overlap = fork.xpos[0] + tip - (pallet_x - model.geom(deck).size[0])
            row = dict(phase=command.phase, t_s=data.time, chassis_x_m=chassis.qpos[0],
                       cmd_vx_mps=forward, lift_command_m=height, lift_m=lift.qpos[0],
                       pallet_m=pallet.xpos.tolist(), pallet_in_fork_m=local_pos,
                       pallet_in_fork_rotation=local_rot, fork_support=support, grounded=grounded,
                       tip_overlap_m=overlap, pallet_speed_mps=math.hypot(*pallet.cvel[3:]),
                       pallet_yaw_deg=math.degrees(math.atan2(pallet.xmat[3], pallet.xmat[0])))
            samples.append(row)
            if renderer:
                from PIL import Image

                from tools.record_law_videos import hud

                renderer.update_scene(data, camera=camera)
                rgb = renderer.render()
                hash_frame(sha256(rgb.tobytes()).hexdigest())
                detail = f"{data.time:05.2f} s  |  ROS drive {forward:+.3f} m/s  |  ROS lift {height:.3f} m"
                summary = f"Pallet x {pallet_x:.3f} m  |  z {pallet.xpos[2]:.3f} m  |  forks supporting {support}/2"
                emit(hud(Image.fromarray(rgb), "Forklift blocky", command.phase.title(),
                         detail, summary).tobytes())
    return summarize(samples, initial, target)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the forklift pallet cycle over isolated ROS 2.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--chart", type=Path)
    args = parser.parse_args(argv)
    path = model_path()
    if not path.is_file():
        print("SKIP needs local models (forklift_blocky conversion)")
        return 77
    with ExitStack() as stack:
        emit = hash_frame = None
        exchange = stack.enter_context(ros_commands())
        if args.video:
            from tools.record_law_videos import encoder

            emit = stack.enter_context(encoder(args.video, SIZE))
            hashes = stack.enter_context(args.video.with_suffix(".source-sha256.txt").open("w"))
            hash_frame = lambda digest: hashes.write(digest + "\n")
        metrics, checks = trial(path, exchange, emit, hash_frame)
    charts = [args.chart.name] if args.chart else []
    payload = result("166", "mujoco", engine_version(), "src/script/exp_forklift_blocky_driver.py",
                     dict(physics_dt_s=1 / (FPS * SUBSTEPS), command_hz=FPS, segments=SEGMENTS,
                          topics=TOPICS,
                          converted_model_sha256=sha256(path.read_bytes()).hexdigest()),
                     metrics, [], checks, artifacts={"png": charts}, rendered=bool(args.video),
                     environment=dict(ros_localhost_only=True, ros_distro=os.environ["ROS_DISTRO"],
                                      ros_automatic_discovery_range="LOCALHOST",
                                      dockerfile="docker/166.Dockerfile"))
    write(args.out, payload)
    if args.chart:
        plot(args.chart, metrics["samples"])
    return 0 if payload["pass"] else 1


def plot(path, rows):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True, layout="constrained")
    time = [row["t_s"] for row in rows]
    axes[0].plot(time, [row["chassis_x_m"] for row in rows], label="Chassis")
    axes[0].plot(time, [row["pallet_m"][0] for row in rows], label="Pallet")
    axes[0].set_ylabel("Position x (m)")
    axes[0].set_title("Forklift pickup and release over ROS 2")
    axes[1].plot(time, [row["lift_m"] for row in rows], label="Measured lift")
    axes[1].plot(time, [row["lift_command_m"] for row in rows], "--", label="ROS lift command")
    axes[1].plot(time, [row["pallet_m"][2] for row in rows], label="Pallet height")
    axes[1].set_ylabel("Height (m)")
    carry = [row for row in rows if "slip_m" in row]
    axes[2].plot([row["t_s"] for row in carry], [row["slip_m"] * 1000 for row in carry],
                 label="Pallet drift in fork frame")
    axes[2].set_ylabel("Carry slip (mm)")
    axes[2].set_xlabel("Simulation time (s)")
    for axis in axes:
        axis.grid(alpha=0.25)
        axis.legend(loc="best")
    figure.savefig(path, dpi=150)
    plt.close(figure)


if __name__ == "__main__":
    raise SystemExit(main())
