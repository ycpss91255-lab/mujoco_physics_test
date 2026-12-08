import argparse
import hashlib
import json
import multiprocessing
import os
import platform
import subprocess
from pathlib import Path
from statistics import fmean
from time import monotonic, perf_counter_ns, sleep


OUTPUTS = ("joints", "odom_tf", "imu", "camera")
WIDTH, HEIGHT = 640, 480
MODEL = "converted/jetbot-4.2.xml"


def measure_pairs(steps, blocks, measure, outputs):
    base, remainder = divmod(steps, blocks)
    counts = [base + (index < remainder) for index in range(blocks)]
    baseline, enabled = [], []
    for index, count in enumerate(counts):
        if index % 2 == 0:
            baseline.append(measure((), count))
            enabled.append(measure(outputs, count))
        else:
            enabled.append(measure(outputs, count))
            baseline.append(measure((), count))
    return {
        "block_steps": counts,
        "baseline_block_ms": baseline,
        "enabled_block_ms": enabled,
        "delta_ms": (sum(enabled) - sum(baseline)) / steps,
    }


def configure_model(model, hz):
    model.opt.timestep = 1 / hz
    framebuffer = model.vis.global_
    framebuffer.offwidth = max(framebuffer.offwidth, WIDTH)
    framebuffer.offheight = max(framebuffer.offheight, HEIGHT)
    model.vis.quality.offsamples = 0
    model.light_castshadow[:] = [False] * model.nlight


def model_path():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / MODEL


def message_types():
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import Image, Imu, JointState
    from tf2_msgs.msg import TFMessage

    return dict(joints=JointState, odom=Odometry, tf=TFMessage, imu=Imu, camera=Image)


def topic(name):
    return "/output_cost/" + name


def receive(destination, capture, stop):
    import rclpy

    rclpy.init()
    node = rclpy.create_node("output_cost_receiver")
    samples = {name: [] for name in message_types()}
    hashes = []
    with open(capture or os.devnull, "wb") as frames:
        def record(name, message):
            arrival = perf_counter_ns()
            stamp = (message.transforms[0] if name == "tf" else message).header.stamp
            source = stamp.sec * 1_000_000_000 + stamp.nanosec
            samples[name].append((source, arrival))
            if capture and name == "camera":
                frames.write(message.data)
                hashes.append(hashlib.sha256(message.data).hexdigest())

        for name, kind in message_types().items():
            node.create_subscription(kind, topic(name), lambda message, name=name: record(name, message), 10)
        try:
            while not stop.is_set():
                rclpy.spin_once(node, timeout_sec=0.05)
        finally:
            node.destroy_node()
            rclpy.try_shutdown()
    destination.write_text(json.dumps({"samples": samples, "frame_sha256": hashes}))


def fill_xyz(vector, values):
    vector.x, vector.y, vector.z = map(float, values)


def fill_quaternion(quaternion, values):
    quaternion.w, quaternion.x, quaternion.y, quaternion.z = map(float, values)


class Bridge:
    def __init__(self, node, model, data):
        import mujoco
        import numpy as np

        self.model = model
        self.data = data
        self.types = message_types()
        self.publishers = {
            name: node.create_publisher(kind, topic(name), 10) for name, kind in self.types.items()
        }
        self.robot = data.body("jetbot")
        self.joints = ["left_wheel", "right_wheel"]
        self.velocity = np.empty(6)
        self.acceleration = np.empty(6)
        self.renderer = mujoco.Renderer(model, height=HEIGHT, width=WIDTH)
        self.view = mujoco.MjvCamera()
        self.view.type = mujoco.mjtCamera.mjCAMERA_TRACKING
        self.view.trackbodyid = self.robot.id
        self.view.distance = 0.5
        self.view.azimuth = 145
        self.view.elevation = -28

    def publish(self, names, stamp_ns):
        from builtin_interfaces.msg import Time

        seconds, nanos = divmod(stamp_ns, 1_000_000_000)
        stamp = Time(sec=seconds, nanosec=nanos)
        for name in names:
            getattr(self, name)(stamp)

    def joints_output(self, stamp):
        msg = self.types["joints"]()
        msg.header.stamp = stamp
        msg.name = self.joints
        msg.position = [float(self.data.joint(name).qpos[0]) for name in self.joints]
        msg.velocity = [float(self.data.joint(name).qvel[0]) for name in self.joints]
        self.publishers["joints"].publish(msg)

    def odom_tf(self, stamp):
        import mujoco
        from geometry_msgs.msg import TransformStamped

        msg = self.types["odom"]()
        msg.header.stamp = stamp
        msg.header.frame_id = "world"
        msg.child_frame_id = "jetbot"
        fill_xyz(msg.pose.pose.position, self.robot.xpos)
        fill_quaternion(msg.pose.pose.orientation, self.robot.xquat)
        mujoco.mj_objectVelocity(self.model, self.data, mujoco.mjtObj.mjOBJ_BODY,
                                 self.robot.id, self.velocity, 1)
        fill_xyz(msg.twist.twist.angular, self.velocity[:3])
        fill_xyz(msg.twist.twist.linear, self.velocity[3:])
        self.publishers["odom"].publish(msg)
        transform = TransformStamped(header=msg.header, child_frame_id=msg.child_frame_id)
        fill_xyz(transform.transform.translation, self.robot.xpos)
        transform.transform.rotation = msg.pose.pose.orientation
        self.publishers["tf"].publish(self.types["tf"](transforms=[transform]))

    def imu(self, stamp):
        import mujoco

        msg = self.types["imu"]()
        msg.header.stamp = stamp
        msg.header.frame_id = "jetbot"
        fill_quaternion(msg.orientation, self.robot.xquat)
        mujoco.mj_objectVelocity(self.model, self.data, mujoco.mjtObj.mjOBJ_BODY,
                                 self.robot.id, self.velocity, 1)
        mujoco.mj_rnePostConstraint(self.model, self.data)
        mujoco.mj_objectAcceleration(self.model, self.data, mujoco.mjtObj.mjOBJ_BODY,
                                     self.robot.id, self.acceleration, 1)
        fill_xyz(msg.angular_velocity, self.velocity[:3])
        fill_xyz(msg.linear_acceleration, self.acceleration[3:])
        self.publishers["imu"].publish(msg)

    def camera(self, stamp):
        self.renderer.update_scene(self.data, camera=self.view)
        msg = self.types["camera"](height=HEIGHT, width=WIDTH, encoding="rgb8", step=WIDTH * 3)
        msg.header.stamp = stamp
        msg.header.frame_id = "tracking_camera"
        msg.data.frombytes(self.renderer.render().tobytes())
        self.publishers["camera"].publish(msg)


def preflight():
    if not os.environ.get("ROS_DOMAIN_ID", "").isdigit() or os.environ.get("ROS_LOCALHOST_ONLY") != "1":
        raise RuntimeError("Set a dedicated ROS_DOMAIN_ID and ROS_LOCALHOST_ONLY=1")
    topics = sorted(subprocess.check_output(
        ["ros2", "topic", "list", "--no-daemon"], text=True, timeout=15
    ).split())
    if set(topics) - {"/parameter_events", "/rosout"}:
        raise RuntimeError(f"Unexpected topics in benchmark domain: {topics}")
    return topics


def delivery(records, intervals):
    report = {}
    for name, rows in records.items():
        blocks = [(start, end, count) for topics, start, end, count in intervals if name in topics]
        if not blocks:
            continue
        latencies = [(arrival - sent) / 1e6 for sent, arrival in rows
                     if any(start <= sent <= end for start, end, _ in blocks)]
        if not latencies:
            raise RuntimeError(f"No timed messages received on {name}")
        latencies.sort()
        duration = sum(end - start for start, end, _ in blocks) / 1e9
        published = sum(count for _, _, count in blocks)
        report[name] = dict(
            published=published, received=len(latencies), publish_hz=published / duration,
            receive_hz=len(latencies) / duration, mean_ms=fmean(latencies),
            p95_ms=latencies[(95 * len(latencies) - 1) // 100],
        )
    return report


def run(args, path, receiver_path):
    import mujoco
    import rclpy

    topics = preflight()
    context = multiprocessing.get_context("spawn")
    stop = context.Event()
    receiver = context.Process(target=receive, args=(receiver_path, args.capture, stop))
    rclpy.init()
    node = rclpy.create_node("output_cost_publisher")
    model = mujoco.MjModel.from_xml_path(str(path))
    configure_model(model, args.hz)
    data = mujoco.MjData(model)
    bridge = Bridge(node, model, data)
    cases = {
        "noise": (), **{name: (name,) for name in OUTPUTS},
        "count_2": OUTPUTS[:2], "count_3": OUTPUTS[:3], "count_4": OUTPUTS,
        "joints_imu": ("joints", "imu"),
    }
    if args.capture:
        cases = {}
    elif args.case:
        cases = {name: cases[name] for name in args.case}
    intervals = []

    def measure(outputs, count):
        methods = tuple("joints_output" if name == "joints" else name for name in outputs)
        mujoco.mj_resetData(model, data)
        start = perf_counter_ns()
        active_ns = 0
        for index in range(count):
            before = perf_counter_ns()
            data.ctrl[:] = [0.025, 0.035]
            mujoco.mj_step(model, data)
            if methods:
                bridge.publish(methods, perf_counter_ns())
            active_ns += perf_counter_ns() - before
            sleep(max(0, (start - perf_counter_ns()) / 1e9 + (index + 1) / args.hz))
        end = perf_counter_ns()
        names = set(outputs)
        if "odom_tf" in names:
            names.update(("odom", "tf"))
        intervals.append((names, start, end, count))
        return active_ns / 1e6

    results = {}
    receiver.start()
    try:
        deadline = monotonic() + 20
        while any(pub.get_subscription_count() != 1 for pub in bridge.publishers.values()):
            if monotonic() >= deadline or not receiver.is_alive():
                raise RuntimeError("Expected one separate receiver per topic")
            sleep(0.05)
        if args.capture:
            measure(("camera",), args.steps)
        for name, outputs in cases.items():
            runs = []
            results[name] = runs
            for _ in range(args.repeats):
                for selection in ((), outputs):
                    if args.warmup_sec:
                        measure(selection, max(1, round(args.warmup_sec * args.hz)))
                intervals.clear()
                result = measure_pairs(args.steps, min(5, args.steps), measure, outputs)
                result["windows"] = [(sorted(names), start, end, count)
                                     for names, start, end, count in intervals]
                result["loadavg"] = os.getloadavg()
                runs.append(result)
                print(name, result["delta_ms"], flush=True)
        sleep(0.5)
    finally:
        stop.set()
        receiver.join(10)
        if receiver.is_alive():
            receiver.terminate()
            receiver.join()
        bridge.renderer.close()
        node.destroy_node()
        rclpy.try_shutdown()
    if receiver.exitcode:
        raise RuntimeError(f"Receiver exit status {receiver.exitcode}")
    records = json.loads(receiver_path.read_text())
    for runs in results.values():
        for result in runs:
            result["delivery"] = delivery(records["samples"], result.pop("windows"))
    return {
        "item": "155", "mujoco_version": mujoco.__version__, "ros_distro": os.environ["ROS_DISTRO"],
        "kernel": platform.release(), "model_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "preflight_topics": topics, "ros_domain_id": int(os.environ["ROS_DOMAIN_ID"]),
        "localhost_only": True, "step_hz": args.hz, "warmup_seconds_per_state": args.warmup_sec,
        "steps_per_state": args.steps, "resolution": [WIDTH, HEIGHT], "cases": results,
        "capture_delivery": delivery(records["samples"], intervals) if args.capture else {},
        "frame_sha256": records["frame_sha256"],
    }


def main():
    import tempfile

    parser = argparse.ArgumentParser(description="Measure marginal MuJoCo ROS 2 publisher cost")
    parser.add_argument("--hz", type=int, default=60)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--warmup-sec", type=float, default=30)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--case", action="append", choices=(
        "noise", *OUTPUTS, "count_2", "count_3", "count_4", "joints_imu",
    ))
    args = parser.parse_args()
    if min(args.hz, args.steps, args.repeats) < 1 or not 0 <= args.warmup_sec < float("inf"):
        parser.error("Rate, steps and repeats must be positive and warm-up must be finite and nonnegative")
    path = model_path()
    if not path.is_file():
        parser.exit(77, f"SKIP: needs local models ({MODEL} under ISAAC_TEST_MODELS)\n")
    with tempfile.TemporaryDirectory() as directory:
        result = run(args, path, Path(directory) / "receiver.json")
    args.out.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
