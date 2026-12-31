import argparse
import hashlib
import json
import multiprocessing
import os
import subprocess
from pathlib import Path
from statistics import fmean, median
from time import monotonic, perf_counter_ns, sleep


REQUIRES_LOCAL_MODELS = True
OUTPUTS = ("joints", "odom_tf", "imu", "camera")
IMAGES = {
    "camera": (640, 480, "rgb8", 1920),
    "depth": (640, 480, "32FC1", 2560),
    "rgb1280": (1280, 720, "rgb8", 3840),
}
CAPTURE_TOPICS = ("camera", "depth")
LIDARS = {"lidar_2d": (1, 360), "lidar_3d": (16, 1800)}
SENSORS = ("depth", "rgb1280", *LIDARS)
MODEL = "converted/jetbot-4.2.xml"
MODEL_SHA256 = "44fe7c84a46565cb200f0d27da4b60d99a3c97edaf2df8d4c7b25b22ab1c728c"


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


def timing_levels(runs):
    deltas = [run["delta_ms"] for run in runs]
    blocks = []
    for run in runs:
        run["block_delta_ms"] = [
            (enabled - baseline) / count
            for enabled, baseline, count in zip(
                run["enabled_block_ms"], run["baseline_block_ms"], run["block_steps"], strict=True
            )
        ]
        blocks.extend(run["block_delta_ms"])

    def wide(values):
        return max(values) - min(values) > 0.25 * abs(fmean(values))

    spread = wide(deltas)
    mixed = spread or wide(blocks)
    scale = deltas if spread else blocks
    split = (min(scale) + max(scale)) / 2 if mixed else None
    for run in runs:
        levels = ["single" if split is None else "low" if x < split else "high"
                  for x in run["block_delta_ms"]]
        run["block_levels"] = levels
        run["level"] = levels[0] if len(set(levels)) == 1 else "mixed"
    return {
        "min_ms": min(deltas), "median_ms": median(deltas), "max_ms": max(deltas),
        "mean_ms": fmean(deltas), "spread": spread, "mixed_levels": mixed,
        "split_ms": split,
    }


def session_summary(sessions):
    levels = [timing_levels(runs) for runs in sessions]
    medians = [level["median_ms"] for level in levels]
    low, high = min(medians), max(medians)
    return {
        "sessions": levels,
        "medians_ms": medians,
        "envelope_ms": [low, high],
        "disagreement": high - low > 0.25 * abs(low),
    }


def combine_sessions(retained, sessions):
    def protocol(record):
        return {key: value for key, value in record.items()
                if key not in ("cases", "run_env", "timing_levels", "session_summary", "pending")}

    def environment(record):
        return {key: value for key, value in record["run_env"].items()
                if key not in ("load_1min_before", "load_1min_after", "repeat_load_1min",
                               "started_utc", "camera_gate_checks", "repeat_nproc", "launch")}

    names = sessions[0]["cases"].keys()
    if "pending" in retained and names != retained["pending"].keys():
        raise ValueError("Expected all pending camera cases")
    common = environment(retained)
    settings = protocol(retained)
    launches = []
    for record in sessions:
        if (record["cases"].keys() != names or protocol(record) != settings
                or environment(record) != common):
            raise ValueError("Inconsistent cases, protocol or environment")
        launches.append({k: v for k, v in record["run_env"].items() if k not in common})
    cases = {k: v for k, v in retained["cases"].items() if k not in names}
    previous = retained["run_env"]
    loads = {name: previous["repeat_load_1min"][name] for name in cases}
    env = {
        **common, "sessions": launches,
        "retained_run": {
            **{k: previous[k] for k in ("started_utc", "repeat_nproc", "launch") if k in previous},
            "load_1min_before": previous["load_1min_before"],
            "load_1min_after": previous["load_1min_after"],
            "repeat_load_1min": loads,
        },
    }
    summaries = {}
    for name in names:
        groups = [record["cases"][name] for record in sessions]
        summaries[name] = session_summary(groups)
        cases[name] = [{**run, "session": i} for i, group in enumerate(groups, 1) for run in group]
    return {**settings, "run_env": env, "session_summary": summaries, "cases": cases}


def configure_model(model, hz, width=640, height=480):
    model.opt.timestep = 1 / hz
    framebuffer = model.vis.global_
    framebuffer.offwidth = max(framebuffer.offwidth, width)
    framebuffer.offheight = max(framebuffer.offheight, height)
    model.vis.quality.offsamples = 0
    model.light_castshadow[:] = [False] * model.nlight


def model_path():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / MODEL


def message_types():
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import Image, Imu, JointState, LaserScan, PointCloud2
    from tf2_msgs.msg import TFMessage

    return dict(joints=JointState, odom=Odometry, tf=TFMessage, imu=Imu,
                lidar_2d=LaserScan, lidar_3d=PointCloud2, **dict.fromkeys(IMAGES, Image))


def topic(name):
    return "/output_cost/" + name


def warmup_steps(seconds):
    deadline = monotonic() + seconds
    index = 0
    while index == 0 or monotonic() < deadline:
        yield index
        index += 1


def capture_frame(stamp, start, recorded, limit):
    return stamp >= start and recorded < limit


def receive(destination, capture, stop, capture_start, limit):
    import rclpy

    rclpy.init()
    node = rclpy.create_node("output_cost_receiver")
    samples = {name: [] for name in message_types()}
    hashes = []
    stamps = []
    with open(capture or os.devnull, "wb") as frames:
        def record(name, message):
            arrival = perf_counter_ns()
            stamp = (message.transforms[0] if name == "tf" else message).header.stamp
            source = stamp.sec * 1_000_000_000 + stamp.nanosec
            samples[name].append((source, arrival))
            if (capture and name in CAPTURE_TOPICS
                    and capture_frame(source, capture_start.value, len(hashes), limit)):
                stamps.append(source)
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
    destination.write_text(json.dumps({"samples": samples, "frame_sha256": hashes, "stamps": stamps}))


def fill_xyz(vector, values):
    vector.x, vector.y, vector.z = map(float, values)


def fill_quaternion(quaternion, values):
    quaternion.w, quaternion.x, quaternion.y, quaternion.z = map(float, values)


def ray_grid(layers, columns):
    import numpy as np

    azimuth = np.arange(columns) * (2 * np.pi / columns)
    elevation = np.radians(np.linspace(-15, 15, layers) if layers > 1 else [0])[:, None]
    return np.stack(np.broadcast_arrays(np.cos(elevation) * np.cos(azimuth),
                                        np.cos(elevation) * np.sin(azimuth),
                                        np.sin(elevation)), axis=-1)


class Bridge:
    def __init__(self, node, model, data, image):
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
        self.rays = {name: ray_grid(*shape) for name, shape in LIDARS.items()}
        angle = np.radians(15)
        c, s = np.cos(angle), np.sin(angle)
        self.mount = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        width, height = IMAGES[image][:2]
        self.renderer = mujoco.Renderer(model, height=height, width=width)
        if image == "depth":
            self.renderer.enable_depth_rendering()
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
            if name in IMAGES:
                self.camera(stamp, name)
            elif name in LIDARS:
                self.lidar(stamp, name)
            else:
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

    def camera(self, stamp, name="camera"):
        self.renderer.update_scene(self.data, camera=self.view)
        width, height, encoding, step = IMAGES[name]
        msg = self.types[name](height=height, width=width, encoding=encoding, step=step)
        msg.header.stamp = stamp
        msg.header.frame_id = "tracking_camera"
        msg.data.frombytes(self.renderer.render().tobytes())
        self.publishers[name].publish(msg)

    def lidar(self, stamp, name):
        import mujoco
        import numpy as np
        from sensor_msgs.msg import PointField

        rays = self.rays[name]
        layers, columns, _ = rays.shape
        rotation = self.robot.xmat.reshape(3, 3)
        origin = self.robot.xpos + rotation[:, 2] * 0.3
        directions = rays @ (rotation @ self.mount).T
        count = layers * columns
        distances = np.empty(count)
        mujoco.mj_multiRay(self.model, self.data, origin, directions.ravel(), None, 1,
                           self.robot.id, np.empty(count, np.int32), distances, None, count, 30.)
        missing = (distances < 0.1) | (distances > 30)
        msg = self.types[name]()
        msg.header.stamp = stamp
        msg.header.frame_id = "lidar"
        if layers == 1:
            msg.angle_increment = 2 * np.pi / columns
            msg.angle_max = (columns - 1) * msg.angle_increment
            msg.scan_time = 0.1
            msg.range_min, msg.range_max = 0.1, 30.
            distances[missing] = np.inf
            msg.ranges.frombytes(distances.astype("<f4").tobytes())
        else:
            msg.height, msg.width = layers, columns
            msg.fields = [PointField(name=axis, offset=i * 4, datatype=PointField.FLOAT32, count=1)
                          for i, axis in enumerate("xyz")]
            msg.point_step, msg.row_step = 12, columns * 12
            distances[missing] = np.nan
            points = rays.reshape(-1, 3) * distances[:, None]
            msg.data.frombytes(points.astype("<f4").tobytes())
        self.publishers[name].publish(msg)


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


def output_environment(version, renderer, before, after):
    from src.script.common.schema import run_env

    return run_env(
        {"mujoco": version}, renderer=renderer,
        image="ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:"
              "ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c",
        dockerfile="tools/jetbot.Dockerfile",
        ros_distro=os.environ["ROS_DISTRO"], ros_localhost_only=True,
        load_1min_before=before, load_1min_after=after,
    )


def load_1min():
    return float(Path("/proc/loadavg").read_text().split()[0])


def starting_load():
    load = load_1min()
    if load > 8:
        print(f"One-minute load {load} exceeds 8, retry in five minutes", flush=True)
        raise SystemExit(75)
    return load


def image_mode(cases, noise_image):
    if cases == ["noise"]:
        return noise_image
    return next((name for name in cases or () if name in IMAGES), "camera")


def run(args, path, receiver_path):
    import mujoco
    import rclpy

    topics = preflight()
    context = multiprocessing.get_context("spawn")
    stop = context.Event()
    capture_start = context.Value("q", 2**63 - 1 if args.timed_capture else 0)
    limit = (args.steps + 4) // 5 if args.timed_capture else args.steps
    receiver = context.Process(target=receive, args=(receiver_path, args.capture or args.timed_capture, stop, capture_start, limit))
    rclpy.init()
    node = rclpy.create_node("output_cost_publisher")
    model = mujoco.MjModel.from_xml_path(str(path))
    image = image_mode(args.case, args.noise_image)
    configure_model(model, args.hz, *IMAGES[image][:2])
    data = mujoco.MjData(model)
    bridge = Bridge(node, model, data, image)
    from OpenGL.GL import GL_RENDERER, glGetString
    renderer = glGetString(GL_RENDERER).decode()
    print(renderer, flush=True)
    cases = {
        "noise": (), **{name: (name,) for name in OUTPUTS},
        "count_2": OUTPUTS[:2], "count_3": OUTPUTS[:3], "count_4": OUTPUTS,
        "joints_imu": ("joints", "imu"),
    }
    if args.capture:
        cases = {}
    elif args.case:
        cases = {name: (name,) if name in SENSORS else cases[name] for name in args.case}
    intervals = []

    def measure(outputs, count=None):
        methods = tuple("joints_output" if name == "joints" else name for name in outputs)
        mujoco.mj_resetData(model, data)
        stride = args.hz // 10 if any(name in LIDARS for name in outputs) else 1
        start = perf_counter_ns()
        active_ns = 0
        for index in warmup_steps(args.warmup_sec) if count is None else range(count):
            before = perf_counter_ns()
            data.ctrl[:] = [0.025, 0.035]
            mujoco.mj_step(model, data)
            if methods and index % stride == 0:
                bridge.publish(methods, perf_counter_ns())
            active_ns += perf_counter_ns() - before
            sleep(max(0, (start - perf_counter_ns()) / 1e9 + (index + 1) / args.hz))
        end = perf_counter_ns()
        if count is None:
            return
        names = set(outputs)
        if "odom_tf" in names:
            names.update(("odom", "tf"))
        intervals.append((names, start, end, (count + stride - 1) // stride))
        return active_ns / 1e6

    results = {}
    repeat_loads = {}
    repeat_nproc = {}
    receiver.start()
    try:
        deadline = monotonic() + 20
        while any(pub.get_subscription_count() != 1 for pub in bridge.publishers.values()):
            if monotonic() >= deadline or not receiver.is_alive():
                raise RuntimeError("Expected one separate receiver per topic")
            sleep(0.05)
        before = starting_load()
        if args.capture:
            measure((image,), args.steps)
        for name, outputs in cases.items():
            runs = []
            results[name] = runs
            repeat_loads[name] = []
            repeat_nproc[name] = []
            for _ in range(args.repeats):
                for selection in ((), outputs):
                    if args.warmup_sec:
                        measure(selection)
                if args.timed_capture and not runs:
                    capture_start.value = perf_counter_ns()
                intervals.clear()
                result = measure_pairs(args.steps, min(5, args.steps), measure, outputs)
                result["windows"] = [(sorted(names), start, end, count)
                                     for names, start, end, count in intervals]
                repeat_loads[name].append(load_1min())
                repeat_nproc[name].append(len(os.sched_getaffinity(0)))
                runs.append(result)
                print(name, result["delta_ms"], flush=True)
        after = load_1min()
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
    if args.timed_capture:
        first = results[image][0]
        window = first["windows"][1]
        _, start, end, count = window
        sent = records["stamps"]
        if len(sent) != count or not all(start <= stamp <= end for stamp in sent):
            raise RuntimeError("Capture does not match first enabled block")
        first["first_block_sha256"] = records["frame_sha256"]
        first["first_block_delivery"] = delivery(records["samples"], [window])
    for runs in results.values():
        for result in runs:
            result["delivery"] = delivery(records["samples"], result.pop("windows"))
    return {
        "item": "155",
        "timing_levels": {name: timing_levels(runs) for name, runs in results.items() if name != "noise"},
        "run_env": {
            **output_environment(mujoco.__version__, renderer, before, after),
            "model_sha256": MODEL_SHA256, "repeat_load_1min": repeat_loads,
            "repeat_nproc": repeat_nproc,
        },
        "preflight_topics": topics, "step_hz": args.hz,
        "warmup_seconds_per_state": args.warmup_sec, "steps_per_state": args.steps,
        "resolution": IMAGES[image][:2], "cases": results,
        "capture_delivery": delivery(records["samples"], intervals) if args.capture else {},
        "frame_sha256": records["frame_sha256"] if args.capture else [],
    }


def main():
    import tempfile

    parser = argparse.ArgumentParser(description="Measure marginal MuJoCo ROS 2 publisher cost")
    parser.add_argument("--noise-image", choices=IMAGES, default="camera")
    parser.add_argument("--hz", type=int, default=60)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--warmup-sec", type=float, default=30)
    parser.add_argument("--out", type=Path, required=True)
    capture = parser.add_mutually_exclusive_group()
    capture.add_argument("--capture", type=Path)
    capture.add_argument("--timed-capture", type=Path)
    parser.add_argument("--case", action="append", choices=(
        "noise", *OUTPUTS, *SENSORS, "count_2", "count_3", "count_4", "joints_imu",
    ))
    args = parser.parse_args()
    if min(args.hz, args.steps, args.repeats) < 1 or not 0 <= args.warmup_sec < float("inf"):
        parser.error("Rate, steps and repeats must be positive and warm-up must be finite and nonnegative")
    selected = set(args.case or ())
    if selected.intersection({"depth", "rgb1280"}) and len(selected.intersection(IMAGES.keys() | {"count_4"})) > 1:
        parser.error("Use one camera mode per run")
    if args.timed_capture and args.case not in (["camera"], ["depth"]):
        parser.error("Timed capture requires a single camera or depth case")
    if args.capture and (len(selected) > 1 or selected.difference(CAPTURE_TOPICS)):
        parser.error("Capture one camera or depth topic at a time")
    if selected.intersection(LIDARS) and args.hz % 10:
        parser.error("Lidar requires a step rate divisible by 10")
    path = model_path()
    if not path.is_file():
        parser.exit(77, f"SKIP: needs local models ({MODEL} under ISAAC_TEST_MODELS)\n")
    if hashlib.sha256(path.read_bytes()).hexdigest() != MODEL_SHA256:
        parser.error(f"Expected shared Jetbot conversion {MODEL} with SHA-256 {MODEL_SHA256}")
    if args.capture:
        args.warmup_sec = 0
    with tempfile.TemporaryDirectory() as directory:
        result = run(args, path, Path(directory) / "receiver.json")
    args.out.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
