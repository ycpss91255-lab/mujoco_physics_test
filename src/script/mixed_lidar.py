from hashlib import sha256
import json
import os
from pathlib import Path
import re


FRAME_HZ = 60
PROFILE = Path("local/isaac_physics_test_ws/data/lidar-vlp16-bench/scripts/vlp16.usda")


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
