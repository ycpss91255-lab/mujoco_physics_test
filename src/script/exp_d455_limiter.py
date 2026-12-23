import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import mean, median, quantiles
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Condition, Thread
import time

from src.script import exp_d455_render_cost as bench

REQUIRES_LOCAL_MODELS = True


REPEATS = 5
LOAD_LIMIT = 32
MAX_ATTEMPTS = 6
ARMS = ("capped", "uncapped", "restored")
COLUMNS = ("start_ns", "physics_ns", "render_ns", "readback_ns", "cap_ns",
           "publish_ns", "generation")


def delivery(generations, wall_s):
    polls = len(generations)
    fresh = sum(current > previous for previous, current in
                zip([0, *generations], generations))
    return {"polls": polls, "fresh": fresh, "stale": polls - fresh,
            "missed": generations[-1] - fresh if polls else 0,
            "poll_hz": polls / wall_s, "fresh_hz": fresh / wall_s}


class Readers:
    def __init__(self):
        self.condition = Condition()
        self.generation = 0
        self.done = False
        self.samples = {"latest": [], "blocking": []}
        self.threads = [Thread(target=self.read, args=(mode,)) for mode in self.samples]

    def publish(self, generation):
        with self.condition:
            self.generation = generation
            self.condition.notify_all()

    def read(self, mode):
        samples = self.samples[mode]
        previous = 0
        with self.condition:
            self.condition.wait_for(lambda: self.done or self.generation)
            deadline = time.perf_counter_ns()
            while not self.done:
                now = time.perf_counter_ns()
                if mode == "latest" and now < deadline:
                    self.condition.wait((deadline - now) / 1e9)
                    continue
                if mode == "blocking" and self.generation == previous:
                    self.condition.wait()
                    continue
                previous = self.generation
                samples.append((now, previous))
                period = round(1e9 / bench.APP_HZ)
                deadline += ((now - deadline) // period + 1) * period

    def __enter__(self):
        for thread in self.threads:
            thread.start()
        return self

    def __exit__(self, *exc):
        with self.condition:
            self.done = True
            self.condition.notify_all()
        for thread in self.threads:
            thread.join()


def noncapture_sleep(rows):
    sleeps = []
    for row, following in zip(rows, rows[1:]):
        start, physics, render, readback, actual, publish, _ = row
        if render or readback or not actual:
            continue
        earliest = start + physics
        latest = following[0] - publish - actual
        low = bench.pace_remaining_ns(start, latest, bench.APP_HZ)
        high = bench.pace_remaining_ns(start, earliest, bench.APP_HZ)
        sleeps.append((low, high, actual, actual - high, actual - low))
    if not sleeps:
        return {"count": 0}
    low, high, actual, over_low, over_high = map(median, zip(*sleeps))
    return {"count": len(sleeps), "median_requested_ns_bounds": [low, high],
            "median_actual_ns": actual, "median_overshoot_ns_bounds": [over_low, over_high]}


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
            "over_50_ms": sum(value > 50 for value in intervals), "slowest": slowest,
            "noncapture_sleep": noncapture_sleep(rows)}


def startup(timing, started):
    return {name.removesuffix("_ns") + "_ms": (timing[name] - started) / 1e6
            for name in ("entered_ns", "model_ready_ns", "context_ready_ns", "first_valid_ns")}


def measure(arm, output, launched_ns):
    path = bench.profile_path()
    if not path.is_file():
        raise FileNotFoundError("needs local models: staged D455 camera_bench.py under ISAAC_TEST_MODELS")

    profile = bench.load_profile(path)
    timing = {"frames": []}
    with Readers() as readers:
        result = bench.run(profile, 4, "depth-rgb", 120, 600, timing=timing,
                           cap_hz=None if arm == "uncapped" else bench.APP_HZ,
                           publish=readers.publish)
    warm_started = time.perf_counter_ns()
    warm = {"frames": []}
    bench.run(profile, 4, "depth-rgb", 0, 2, timing=warm, cap_hz=None)
    rows = timing["frames"]
    wall_s = result["wall_s"]
    observations = {}
    for mode, samples in readers.samples.items():
        polls = [(stamp - timing["start_ns"], generation) for stamp, generation in samples
                 if stamp < timing["end_ns"]]
        stats = delivery([generation for _, generation in polls], wall_s)
        observations[mode] = {**stats, "unseen": rows[-1][-1] - stats["fresh"], "polls_ns_generation": polls}
    payload = {
        "arm": arm, "app_wall_hz": result["app_wall_hz"], "wall_s": wall_s,
        "profile": result["profile"], "profile_sha256": sha256(path.read_bytes()).hexdigest(),
        "run_env": {key: result["run_env"][key] for key in ("renderer", "gl_backend", "mujoco")},
        "samples": rows, "streams": result["streams"],
        "readers": observations, "capture_hz": rows[-1][-1] / wall_s,
        "intervals": frame_statistics(rows),
        "cold": startup(timing, launched_ns), "warm": startup(warm, warm_started),
    }
    output.write_text(json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n")


def load():
    return float(Path("/proc/loadavg").read_text().split()[0])


def gated_trial(trial, repeat, arm, attempts):
    for index in range(MAX_ATTEMPTS):
        if index:
            time.sleep(10)
        before = load()
        attempt = {"repeat": repeat, "arm": arm, "load_before": before, "accepted": False}
        attempts.append(attempt)
        if before > LOAD_LIMIT:
            continue
        launched_ns = time.perf_counter_ns()
        subprocess.run([sys.executable, "-m", "src.script.exp_d455_limiter",
                        str(trial), "--arm", arm, "--launched-ns", str(launched_ns)],
                       check=True, timeout=180)
        attempt["load_after"] = load()
        if attempt["load_after"] <= LOAD_LIMIT:
            attempt["accepted"] = True
            return json.loads(trial.read_text())
    raise RuntimeError(f"Exceeded load limit after {MAX_ATTEMPTS} attempts for {repeat} {arm}")


def launch_ranges(runs):
    ranges = {}
    for arm in ARMS:
        ranges[arm] = {}
        for key in ("app_wall_hz", "capture_hz"):
            values = [run[key] for run in runs if run["arm"] == arm]
            ranges[arm][key] = {"min": min(values), "median": median(values),
                                "max": max(values), "spread": max(values) - min(values)}
    return ranges


def cap_prediction(runs):
    rates = []
    for run in runs:
        if run["arm"] == "uncapped":
            rows = run["samples"]
            intervals = ((b[0] - a[0]) / 1e6 for a, b in zip(rows, rows[1:]))
            rates.append(1000 / mean(max(16.667, ms) for ms in intervals))
    measured = median(run["app_wall_hz"] for run in runs if run["arm"] == "capped")
    predicted = median(rates)
    return {"by_round_hz": rates, "median_hz": predicted, "residual_hz": predicted - measured}


def suite(output):
    runs = []
    attempts = []
    env = None
    with TemporaryDirectory() as directory:
        trial = Path(directory) / "trial.json"
        for repeat in range(1, REPEATS + 1):
            for arm in ARMS:
                run = gated_trial(trial, repeat, arm, attempts)
                trial_env = run.pop("run_env")
                if env is not None and trial_env != env:
                    raise RuntimeError("D455 environment changed between trials")
                env = trial_env
                runs.append({"repeat": repeat, **run})
                print(f"{repeat} {arm}: {run['app_wall_hz']:.2f} app Hz", flush=True)
    first = next(attempt for attempt in attempts if attempt["accepted"])
    output.write_text(json.dumps({
        "run_env": dict(env, image=os.environ.get("D455_IMAGE_BASE", "unknown"),
                        load_before=first["load_before"], load_after=attempts[-1]["load_after"],
                        load_limit=LOAD_LIMIT, attempts=attempts),
        "issue": 154, "warmup_frames": 120, "measured_frames": 600,
        "pairs": 4, "app_cap_hz": 60, "nominal_stream_hz": 30,
        "sample_columns": COLUMNS, "ranges": launch_ranges(runs),
        "cap_prediction": cap_prediction(runs), "runs": runs,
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
