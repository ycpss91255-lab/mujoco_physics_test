import argparse
import ast
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import resource
import shutil
import socket
import subprocess
import time

REQUIRES_LOCAL_MODELS = True

APP_HZ = 60
CAPTURE_HZ = 30
ARMS = (0, 1, 2, 4)
MODES = ("depth", "depth-rgb")
SCENE = """
<mujoco>
  <option timestep="0.016666666666666666" gravity="0 0 0"/>
  <visual><global offwidth="{width}" offheight="{height}"/><quality offsamples="0"/></visual>
  <worldbody>
    <light pos="0 1 -1" dir="0 -1 -1" directional="true"/>
    <body name="wall" mocap="true" pos="0 0 -3.05">
      <geom type="box" size="1.3 1.1 .05" rgba=".5 .55 .65 1"/>
    </body>
    <geom type="box" pos="-1.2 -.55 -2" size=".3 .3 .15" rgba=".8 .15 .1 1"/>
    <geom type="box" pos="1.2 .55 -2.5" size=".325 .325 .15" rgba=".1 .3 .8 1"/>
    <geom type="box" pos="-.24 -.2 -.3" size=".065 .05 .02" rgba=".9 .2 .2 1"/>
    <geom type="box" pos="4.4 0 -7" size=".4 .4 .06" rgba=".1 .9 .2 1"/>
    <body name="beacon" mocap="true" pos="0 .7 -1.55">
      <geom type="box" size=".0175 .0275 .009" rgba="0 1 0 1"/>
    </body>
    <body pos="-1 -1 -2.3">
      <freejoint/>
      <geom type="sphere" size=".12"/>
    </body>
    {cameras}
  </worldbody>
</mujoco>
"""


@dataclass(frozen=True)
class Stream:
    kind: str
    width: int
    height: int
    hfov: float
    vfov: float
    near: float
    far: float


def profile_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "local/isaac_physics_test_ws/data/depth-d455-bench/scripts/camera_bench.py"


def load_profile(path):
    tree = ast.parse(path.read_text())
    values = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in ("STREAMS", "HZ")
    }
    if values["HZ"] != CAPTURE_HZ:
        raise ValueError(f"Expected a {CAPTURE_HZ} Hz profile")
    return tuple(
        Stream(kind, *values["STREAMS"][source][0], *values["STREAMS"][source][1],
               *values["STREAMS"][source][2])
        for kind, source in (("depth", "distance_to_image_plane"), ("rgb", "rgb"))
    )


def capture_due(frame):
    return frame % (APP_HZ // CAPTURE_HZ) == 0


def set_frustum(camera, stream):
    camera.frustum_near = stream.near
    camera.frustum_far = stream.far
    camera.frustum_width = stream.near * math.tan(math.radians(stream.hfov / 2))
    camera.frustum_top = stream.near * math.tan(math.radians(stream.vfov / 2))
    camera.frustum_bottom = -camera.frustum_top


def summarize_stream(captures, wall_s):
    distinct = sum(current != previous for previous, current in
                   zip([None, *captures], captures))
    return {
        "captures": len(captures),
        "capture_hz": len(captures) / wall_s,
        "distinct_captures": distinct,
        "distinct_hz": distinct / wall_s,
    }


def gpu_memory():
    command = shutil.which("nvidia-smi")
    if not command:
        return {"status": "not applicable: nvidia-smi unavailable"}
    sample = {"status": "no single-device memory sample"}
    query = subprocess.run([command, "--query-compute-apps=pid,used_memory",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True)
    for line in query.stdout.splitlines() if not query.returncode else ():
        pid, memory = (value.strip() for value in line.split(",", 1))
        if pid == str(os.getpid()) and memory.isdecimal():
            sample["process_mib"] = int(memory)
    device = subprocess.run([command, "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                            capture_output=True, text=True)
    if not device.returncode and device.stdout.strip().isdecimal():
        sample.update(status="device-wide", mib=int(device.stdout))
    return sample


def pace_remaining_ns(start_ns, now_ns, rate):
    if rate is None:
        return 0
    return max(0, start_ns + round(1e9 / rate) - now_ns)


def run(profile, pairs, mode, warmup, frames, *, moving=True, capture=None,
        timing=None, cap_hz=APP_HZ, publish=None):
    entered = time.perf_counter_ns()
    import mujoco
    import numpy as np

    if pairs not in ARMS or mode not in MODES:
        raise ValueError("Unsupported camera arm")
    if warmup < 0 or frames <= 0 or not capture_due(warmup) or not capture_due(frames):
        raise ValueError("Warmup and measurement must contain whole capture periods")
    streams = [(pair, spec) for pair in range(pairs)
               for spec in profile[:1 if mode == "depth" else 2]]
    width = max((spec.width for _, spec in streams), default=1)
    height = max((spec.height for _, spec in streams), default=1)
    cameras = "".join(f'<camera name="rig{pair}" pos="{pair * .14} 0 0"/>'
                      for pair in range(pairs))
    model = mujoco.MjModel.from_xml_string(SCENE.format(width=width, height=height, cameras=cameras))
    data = mujoco.MjData(model)
    model_ready = time.perf_counter_ns()
    samples = []
    hashes = [[] for _ in streams]
    outputs = [
        np.empty((spec.height, spec.width), dtype=np.float32) if spec.kind == "depth"
        else np.empty((spec.height, spec.width, 3), dtype=np.uint8)
        for _, spec in streams
    ]
    beacon_y, beacon_z = model.body("beacon").pos[1:]
    probes = [
        output[spec.height // 2, spec.width // 2:spec.width // 2 + 1]
        if spec.kind == "depth" else
        output[int(spec.height * (.5 + beacon_y / (-2 * beacon_z * math.tan(math.radians(spec.vfov / 2))))), ::8]
        for (_, spec), output in zip(streams, outputs)
    ]
    backend = None
    rects = []
    with ExitStack() as stack:
        if streams:
            from OpenGL import GL

        gpu_before = gpu_memory() if timing is None else None
        if streams:
            gl = mujoco.GLContext(width, height)
            stack.callback(gl.free)
            gl.make_current()
            backend = GL.glGetString(GL.GL_RENDERER).decode()
            context = mujoco.MjrContext(model, mujoco.mjtFontScale.mjFONTSCALE_100)
            stack.callback(context.free)
            context.readDepthMap = mujoco.mjtDepthMap.mjDEPTH_ZEROFAR
            mujoco.mjr_setBuffer(mujoco.mjtFramebuffer.mjFB_OFFSCREEN, context)
            scene = mujoco.MjvScene(model, maxgeom=100)
            option = mujoco.MjvOption()
            camera = mujoco.MjvCamera()
            camera.type = mujoco.mjtCamera.mjCAMERA_FIXED
            rects = [mujoco.MjrRect(0, 0, spec.width, spec.height) for _, spec in streams]

        clock = time.perf_counter_ns
        context_ready = clock()
        start = context_ready
        cpu_start = time.process_time_ns()
        first_valid = None
        for frame in range(-warmup, frames):
            if frame == 0:
                start = clock()
                cpu_start = time.process_time_ns()
            tick = frame + warmup
            frame_start = clock()
            if moving:
                data.mocap_pos[0, 2] = -3.05 - .002 * tick
                data.mocap_pos[1, 0] = -.56 + (tick % 32) * .036
            mujoco.mj_step(model, data)
            physics_ns = clock() - frame_start
            timings = []
            render_ns = readback_ns = 0
            if capture_due(frame):
                for (pair, spec), rect, output in zip(streams, rects, outputs):
                    render_start = clock()
                    camera.fixedcamid = pair
                    mujoco.mjv_updateScene(model, data, option, None, camera,
                                           mujoco.mjtCatBit.mjCAT_ALL, scene)
                    for eye in scene.camera:
                        set_frustum(eye, spec)
                    depth = spec.kind == "depth"
                    scene.flags[mujoco.mjtRndFlag.mjRND_SEGMENT] = depth
                    scene.flags[mujoco.mjtRndFlag.mjRND_IDCOLOR] = depth
                    mujoco.mjr_render(rect, scene, context)
                    readback_start = clock()
                    render_ns += readback_start - render_start
                    if depth:
                        mujoco.mjr_readPixels(None, output, rect, context)
                        valid = output > 0
                        output *= (spec.far - spec.near) / spec.far
                        output += spec.near / spec.far
                        np.divide(spec.near, output, out=output)
                        output[~valid] = np.inf
                    else:
                        mujoco.mjr_readPixels(output, None, rect, context)
                    stream_end = clock()
                    readback_ns += stream_end - readback_start
                    timings.append(stream_end - render_start)

                if timing is not None and first_valid is None and streams:
                    if all(np.isfinite(output).any() if spec.kind == "depth" else output.any()
                           for (_, spec), output in zip(streams, outputs)):
                        first_valid = clock()

            active_end = clock()
            cap_end = active_end
            if timing is not None:
                remaining = pace_remaining_ns(frame_start, active_end, cap_hz)
                if remaining > 0:
                    time.sleep(remaining / 1e9)
                    cap_end = clock()
            if frame >= 0:
                if timings:
                    for stream_hashes, probe in zip(hashes, probes):
                        stream_hashes.append(sha256(probe.tobytes()).hexdigest())
                    if publish is not None:
                        publish(len(hashes[0]))
                ready = clock()
                samples.append((frame_start - start, ready - frame_start, timings))
                if capture is not None:
                    capture(frame, outputs)
                if timing is not None:
                    timing["frames"].append((frame_start - start, physics_ns, render_ns,
                                             readback_ns, cap_end - active_end,
                                             ready - cap_end, len(hashes[0])))
            if timing is None:
                elapsed = frame + 1 if frame >= 0 else tick + 1
                remaining = start + elapsed * 1e9 / APP_HZ - clock()
                if remaining > 0:
                    time.sleep(remaining / 1e9)
        end = clock()
        if timing is not None:
            if first_valid is None:
                raise RuntimeError("No valid depth and RGB frame")
            timing.update(start_ns=start, end_ns=end, entered_ns=entered, model_ready_ns=model_ready,
                          context_ready_ns=context_ready, first_valid_ns=first_valid)
        wall_s = (end - start) / 1e9
        cpu_s = (time.process_time_ns() - cpu_start) / 1e9
        gpu_sample = gpu_memory()
    return {
        "pairs": pairs, "mode": mode, "moving": moving, "warmup_frames": warmup,
        "measured_frames": frames, "wall_s": wall_s, "app_wall_hz": frames / wall_s,
        "app_target_hz": APP_HZ, "stream_target_hz": CAPTURE_HZ,
        "mean_render_ms_per_app_frame": sum(sum(timing) for _, _, timing in samples) / frames / 1e6,
        "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        "process_cpu_cores": cpu_s / wall_s,
        "gpu_memory_before": gpu_before, "gpu_memory_end": gpu_sample,
        "run_env": {
            "renderer": backend, "gl_backend": os.environ.get("MUJOCO_GL"),
            "host": socket.gethostname(), "mujoco": mujoco.__version__,
        },
        "profile": [asdict(spec) for spec in profile],
        "sample_columns": ["start_ns", "active_ns", "render_ns_by_stream"],
        "samples": samples,
        "streams": [
            {"pair": pair, "kind": spec.kind, **summarize_stream(payloads, wall_s),
             "mean_render_ms": sum(timing[index] for _, _, timing in samples if timing)
             / len(payloads) / 1e6}
            for index, ((pair, spec), payloads) in enumerate(zip(streams, hashes))
        ],
    }


def main():
    parser = argparse.ArgumentParser(description="Measure D455-style MuJoCo offscreen render cost")
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("pairs", type=int, choices=ARMS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--warmup", type=int, default=120)
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--static", action="store_true")
    parser.add_argument("--host", default=socket.gethostname())
    args = parser.parse_args()
    path = profile_path()
    if not path.is_file():
        parser.error("needs local models: staged D455 camera_bench.py under ISAAC_TEST_MODELS")
    result = run(load_profile(path), args.pairs, args.mode, args.warmup, args.frames,
                 moving=not args.static)
    result["run_env"]["host"] = args.host
    result["profile_sha256"] = sha256(path.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, allow_nan=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
