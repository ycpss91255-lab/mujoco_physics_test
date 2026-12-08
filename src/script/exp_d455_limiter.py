import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from src.script import exp_d455_render_cost as bench


ARMS = ("capped", "uncapped", "restored")
COLUMNS = ("start_ns", "physics_ns", "render_ns", "readback_ns", "cap_ns",
           "poll_ns", "generation")


def delivery(generations, wall_s):
    polls = len(generations)
    fresh = sum(current > previous for previous, current in
                zip([0, *generations], generations))
    return {"polls": polls, "fresh": fresh, "stale": polls - fresh,
            "poll_hz": polls / wall_s, "fresh_hz": fresh / wall_s}


def frame_statistics(rows):
    intervals = [(after[0] - before[0]) / 1e6 for before, after in zip(rows, rows[1:])]
    slowest = []
    for index in sorted(range(len(intervals)), key=intervals.__getitem__, reverse=True)[:5]:
        stages = {name.removesuffix("_ns"): value / 1e6
                  for name, value in zip(COLUMNS[1:-1], rows[index][1:-1])}
        wall_ms = intervals[index]
        stages["other"] = wall_ms - sum(stages.values())
        slowest.append({"index": index, "wall_ms": wall_ms, "stages_ms": stages,
                        "largest_stage": max(stages, key=stages.__getitem__)})
    return {"p50_ms": median(intervals),
            "p99_ms": quantiles(intervals, n=100, method="inclusive")[98],
            "max_ms": max(intervals), "over_20_ms": sum(value > 20 for value in intervals),
            "over_50_ms": sum(value > 50 for value in intervals), "slowest": slowest}


def startup(timing, started):
    return {name.removesuffix("_ns") + "_ms": (timing[name] - started) / 1e6
            for name in ("entered_ns", "model_ready_ns", "context_ready_ns", "first_valid_ns")}


def measure(arm, output, launched_ns):
    path = bench.profile_path()
    if not path.is_file():
        raise FileNotFoundError("needs local models: staged D455 camera_bench.py under ISAAC_TEST_MODELS")

    profile = bench.load_profile(path)
    timing = {"frames": []}
    result = bench.run(profile, 4, "depth-rgb", 120, 600, timing=timing,
                       cap_hz=None if arm == "uncapped" else bench.APP_HZ)
    warm_started = time.perf_counter_ns()
    warm = {"frames": []}
    bench.run(profile, 4, "depth-rgb", 0, 2, timing=warm, cap_hz=None)
    rows = timing["frames"]
    wall_s = result["wall_s"]
    payload = {
        "arm": arm, "app_wall_hz": result["app_wall_hz"], "wall_s": wall_s,
        "profile": result["profile"], "profile_sha256": sha256(path.read_bytes()).hexdigest(),
        "gl_renderer": result["gl_renderer"], "gl_backend": result["gl_backend"],
        "mujoco_version": result["mujoco_version"],
        "samples": rows, "streams": result["streams"],
        "delivery": delivery([row[-1] for row in rows], wall_s),
        "intervals": frame_statistics(rows),
        "cold": startup(timing, launched_ns), "warm": startup(warm, warm_started),
    }
    output.write_text(json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n")


def suite(output):
    runs = []
    with TemporaryDirectory() as directory:
        trial = Path(directory) / "trial.json"
        for repeat in range(1, 4):
            for arm in ARMS:
                launched_ns = time.perf_counter_ns()
                subprocess.run([sys.executable, "-m", "src.script.exp_d455_limiter",
                                str(trial), "--arm", arm, "--launched-ns", str(launched_ns)],
                               check=True, timeout=180)
                run = json.loads(trial.read_text())
                runs.append({"repeat": repeat, **run})
                print(f"{repeat} {arm}: {run['app_wall_hz']:.2f} app Hz", flush=True)
                output.write_text(json.dumps({
                    "issue": 154, "warmup_frames": 120, "measured_frames": 600,
                    "pairs": 4, "app_cap_hz": 60, "nominal_stream_hz": 30,
                    "sample_columns": COLUMNS, "runs": runs,
                }, allow_nan=False, separators=(",", ":")) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Measure D455 capture pacing and startup")
    parser.add_argument("output", type=Path)
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--launched-ns", type=int)
    args = parser.parse_args()
    if args.arm is None:
        suite(args.output)
    else:
        measure(args.arm, args.output, args.launched_ns or time.perf_counter_ns())


if __name__ == "__main__":
    main()
