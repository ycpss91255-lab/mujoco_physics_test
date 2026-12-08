import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import socket
import time

from src.script import exp_d455_render_cost as camera
from src.script import exp_vlp16_lidar_cost as lidar


ARMS = (1, 4)
EXTRA_GEOMS = """
<geom type="box" pos="7 0 0" size=".1 7 3"/>
<geom type="box" pos="-7 0 0" size=".1 7 3"/>
<geom type="box" pos="0 7 0" size="7 .1 3"/>
<geom type="box" pos="0 -7 0" size="7 .1 3"/>
<body mocap="true" pos="3 0 -1.1">
  <geom type="box" size=".5 .5 .6"/>
</body>
"""


def frame_plan(frame, columns, scan_period):
    selected = lidar.column_slice(frame, columns, scan_period)
    return selected, camera.capture_due(frame), selected.stop == columns


def run(pairs, warmup=120, frames=600, *, settle=8, capture=None):
    import mujoco
    import numpy as np

    lidar_path, camera_path = lidar.profile_path(), camera.profile_path()
    profile = lidar.load_profile(lidar_path)
    camera_profile = camera.load_profile(camera_path)
    period = camera.APP_HZ // profile["scan_hz"]
    if pairs not in ARMS or warmup < 0 or frames <= 0 or warmup % period or frames % period:
        raise ValueError("Use a supported arm and whole scan periods")
    columns = profile["columns"]
    beams = len(profile["elevation_deg"])
    directions = lidar.ray_directions(profile)
    origins = np.array([(index * .14, 0, -1.1) for index in range(pairs)])
    ranges = np.full((pairs, columns, beams), -1, dtype="<f4")
    distances = np.empty(math.ceil(columns / period) * beams)
    geom_ids = np.empty(distances.size, dtype=np.int32)
    scans = [[] for _ in range(pairs)]

    def before_step(data, tick):
        data.mocap_pos[2, 1] = 2 * math.sin(tick * 2 * math.pi / (camera.APP_HZ * 5))

    def after_step(model, data, frame, start):
        selected, _, scan_due = frame_plan(frame, columns, period)
        rays = directions[selected].reshape(-1)
        count = rays.size // 3
        distance = distances[:count]
        for index, origin in enumerate(origins):
            mujoco.mj_multiRay(model, data, origin, rays, None, 1, -1,
                               geom_ids[:count], distance, None, count, profile["far_m"])
            valid = (distance >= profile["near_m"]) & (distance <= profile["far_m"])
            ranges[index, selected] = np.where(valid, distance, -1).reshape(-1, beams)
        if frame >= 0 and scan_due:
            for output, stream in zip(ranges, scans, strict=True):
                stream.append({
                    "frame": frame + 1,
                    "ready_ns": time.perf_counter_ns() - start,
                    "hits": int(np.count_nonzero(output >= 0)),
                    "sha256": sha256(output).hexdigest(),
                })

    def capture_outputs(frame, outputs, hashes):
        capture(frame, ranges, outputs, hashes)

    result = camera.run(
        camera_profile, pairs, "depth-rgb", warmup, frames, extra_geoms=EXTRA_GEOMS,
        before_step=before_step, after_step=after_step, settle=settle, per_frame_pacing=True,
        capture=capture_outputs if capture else None,
    )
    if "llvmpipe" in result["gl_renderer"].lower():
        result["gpu_memory_end"] = {"status": "N/A: llvmpipe uses system memory"}
    result.update(
        host=socket.gethostname(),
        settle_s=settle,
        lidar_profile=profile,
        camera_profile_sha256=sha256(camera_path.read_bytes()).hexdigest(),
        lidar_streams=[lidar.summarize_stream(stream, result["wall_s"]) for stream in scans],
        active_cpu_ms_per_frame=sum(result["active_cpu_ns"]) / frames / 1e6,
    )
    return result


def main():
    parser = argparse.ArgumentParser(description="Measure simultaneous VLP-16 and D455-style delivery")
    parser.add_argument("pairs", type=int, choices=ARMS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--warmup", type=int, default=120)
    parser.add_argument("--frames", type=int, default=600)
    args = parser.parse_args()
    if not lidar.profile_path().is_file() or not camera.profile_path().is_file():
        parser.error("needs local models: VLP-16 and D455 profiles under ISAAC_TEST_MODELS")
    result = run(args.pairs, args.warmup, args.frames)
    args.output.write_text(json.dumps(result, allow_nan=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
