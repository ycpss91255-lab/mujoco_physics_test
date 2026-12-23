import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import resource
import time

from src.script.common.schema import run_env

REQUIRES_LOCAL_MODELS = True


FRAME_HZ = 60
ARMS = (0, 1, 2, 4)
PROFILE = Path("local/isaac_physics_test_ws/data/lidar-vlp16-bench/scripts/vlp16.usda")
ROOM = """
<mujoco model="lidar_room">
  <option timestep="0.016666666666666666"/>
  <worldbody>
    <geom type="box" pos="0 0 -.25" size="90 90 .25"/>
    <geom type="box" pos="10 0 2" size=".25 11 2"/>
    <geom type="box" pos="-10 0 2" size=".25 11 2"/>
    <geom type="box" pos="0 11 2" size="10 .25 2"/>
    <geom type="box" pos="0 -11 2" size="10 .25 2"/>
    <body mocap="true" pos="4 3 1">
      <geom type="box" size="1 1 1"/>
    </body>
  </worldbody>
</mujoco>
"""


def profile_path():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / PROFILE


def load_profile(path):
    source = path.read_bytes()
    fields = dict(re.findall(r"omni:sensor:[\w:]*?([\w]+)\s*=\s*(\[[^\]]*\]|[^\n]+)", source.decode()))
    scan_hz = int(fields["scanRateBaseHz"])
    columns, remainder = divmod(int(fields["patternFiringRateHz"]), scan_hz)
    elevations = json.loads(fields["elevationDeg"])
    if (remainder or FRAME_HZ % scan_hz or columns < FRAME_HZ // scan_hz
            or len(elevations) != int(fields["numberOfEmitters"])
            or fields["rotationDirection"].strip() != '"CW"'
            or fields["scanType"].strip() != '"ROTARY"'
            or int(fields["maxReturns"]) != 1
            or float(fields["validEndAzimuthDeg"]) - float(fields["validStartAzimuthDeg"]) != 360):
        raise ValueError("Expected a full clockwise single-return profile with frame-aligned sweeps")
    return {
        "sha256": sha256(source).hexdigest(),
        "scan_hz": scan_hz,
        "columns": columns,
        "elevation_deg": elevations,
        "emitter_azimuth_deg": json.loads(fields["azimuthDeg"]),
        "fire_time_ns": json.loads(fields["fireTimeNs"]),
        "start_azimuth_deg": float(fields["startAzimuthOffsetDeg"]) + float(fields["validStartAzimuthDeg"]),
        "near_m": float(fields["nearRangeM"]),
        "far_m": float(fields["farRangeM"]),
    }


def column_slice(frame, columns, frames_per_scan):
    phase = frame % frames_per_scan
    return slice(phase * columns // frames_per_scan, (phase + 1) * columns // frames_per_scan)


def ray_directions(profile):
    import numpy as np

    elevations = np.deg2rad(profile["elevation_deg"])
    columns = np.arange(profile["columns"])[:, None]
    firing_fraction = np.asarray(profile["fire_time_ns"]) * 1e-9 * profile["scan_hz"]
    azimuths = np.deg2rad(profile["start_azimuth_deg"] + np.asarray(profile["emitter_azimuth_deg"])
                         - 360 * (columns / profile["columns"] + firing_fraction))
    return np.stack((np.cos(azimuths) * np.cos(elevations),
                     np.sin(azimuths) * np.cos(elevations),
                     np.broadcast_to(np.sin(elevations), azimuths.shape)), axis=-1)


def run(profile, sensors, warmup, frames, *, paced=True, moving=True, capture=None):
    import mujoco
    import numpy as np

    frames_per_scan = FRAME_HZ // profile["scan_hz"]
    if warmup < 0 or frames <= 0 or warmup % frames_per_scan or frames % frames_per_scan:
        raise ValueError("Warmup and measurement must cover whole sweeps")
    columns = profile["columns"]
    beams = len(profile["elevation_deg"])
    before = float(Path("/proc/loadavg").read_text().split()[0])
    model = mujoco.MjModel.from_xml_string(ROOM)
    data = mujoco.MjData(model)
    directions = ray_directions(profile) if sensors else None
    origins = np.array([(0, index * .4, 1.5) for index in range(sensors)])
    ranges = np.full((sensors, columns, beams), -1, dtype="<f4")
    distances = np.empty(math.ceil(columns / frames_per_scan) * beams)
    geom_ids = np.empty(distances.size, dtype=np.int32)
    streams = [[] for _ in range(sensors)]
    frame_samples = []

    wall_start = time.perf_counter_ns()
    for frame in range(-warmup, frames):
        if frame == 0:
            wall_start = time.perf_counter_ns()
            cpu_start = time.process_time_ns()
        frame_cpu_start = time.process_time_ns()
        if moving:
            data.mocap_pos[0, 1] = 3 + 2 * math.sin(2 * math.pi * data.time / 5)
        mujoco.mj_step(model, data)
        selected = column_slice(frame, columns, frames_per_scan)
        ray_cpu_start = time.process_time_ns()
        if sensors:
            rays = directions[selected].reshape(-1)
            count = rays.size // 3
            distance = distances[:count]
            for index, origin in enumerate(origins):
                mujoco.mj_multiRay(model, data, origin, rays, None, 1, -1,
                                   geom_ids[:count], distance, None, count, profile["far_m"])
                valid = (distance >= profile["near_m"]) & (distance <= profile["far_m"])
                ranges[index, selected] = np.where(valid, distance, -1).reshape(-1, beams)
        ray_cpu_ns = time.process_time_ns() - ray_cpu_start if sensors else 0
        if frame >= 0 and selected.stop == columns:
            ready_ns = time.perf_counter_ns() - wall_start
            for output, stream in zip(ranges, streams):
                stream.append({
                    "frame": frame + 1,
                    "ready_ns": ready_ns,
                    "hits": int(np.count_nonzero(output >= 0)),
                    "sha256": sha256(output.tobytes()).hexdigest(),
                })
        if frame >= 0:
            frame_samples.append((time.process_time_ns() - frame_cpu_start, ray_cpu_ns))
            if capture is not None:
                capture(frame, ranges)
        if paced:
            elapsed_frames = frame + 1 if frame >= 0 else frame + warmup + 1
            remaining = wall_start + elapsed_frames * 1e9 / FRAME_HZ - time.perf_counter_ns()
            if remaining > 0:
                time.sleep(remaining * 1e-9)

    wall_s = (time.perf_counter_ns() - wall_start) * 1e-9
    cpu_s = (time.process_time_ns() - cpu_start) * 1e-9
    scan_count = sum(len(stream) for stream in streams)
    ray_cpu_ns = sum(sample[1] for sample in frame_samples)
    return {
        "run_env": run_env({"mujoco": mujoco.__version__}, load_1min_before=before,
                           load_1min_after=float(Path("/proc/loadavg").read_text().split()[0])),
        "sensors": sensors,
        "warmup_frames": warmup,
        "measured_frames": frames,
        "paced": paced,
        "moving_box": moving,
        "wall_s": wall_s,
        "app_wall_hz": frames / wall_s,
        "real_time_factor": frames / FRAME_HZ / wall_s,
        "active_cpu_ms_per_frame": sum(sample[0] for sample in frame_samples) / frames / 1e6,
        "process_cpu_cores": cpu_s / wall_s,
        "ray_cpu_ms_per_sensor_scan": ray_cpu_ns / scan_count / 1e6 if scan_count else None,
        "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        "frame_sample_columns": ["active_cpu_ns", "ray_cpu_ns"],
        "frame_samples": frame_samples,
        "streams": [summarize_stream(stream, wall_s) for stream in streams],
    }


def summarize_stream(scans, wall_s):
    previous = None
    distinct = 0
    for scan in scans:
        if scan["hits"] and scan["sha256"] != previous:
            distinct += 1
        previous = scan["sha256"]
    return {
        "scans": scans,
        "scan_wall_hz": len(scans) / wall_s,
        "distinct_scans": distinct,
        "distinct_wall_hz": distinct / wall_s,
    }


def main():
    parser = argparse.ArgumentParser(description="Measure the CPU cost of VLP-16-style MuJoCo scans")
    parser.add_argument("sensors", type=int, choices=ARMS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--warmup", type=int, default=120)
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--static", action="store_true")
    parser.add_argument("--uncapped", action="store_true")
    args = parser.parse_args()
    path = profile_path()
    if not path.is_file():
        parser.error("needs local models: staged vlp16.usda under ISAAC_TEST_MODELS")
    profile = load_profile(path)
    result = run(profile, args.sensors, args.warmup, args.frames,
                 paced=not args.uncapped, moving=not args.static)
    result["profile"] = profile
    args.output.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
