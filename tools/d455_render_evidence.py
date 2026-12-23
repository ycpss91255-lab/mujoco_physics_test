import argparse
from bisect import bisect_right
from hashlib import sha256
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from statistics import linear_regression, median

from src.script import exp_d455_render_cost as bench
from tools.plot_results import Chart, Series, render
from tools.record_law_videos import FPS, encoder


SIZE = (960, 368)
METRICS = (
    ("render", "mean_render_ms_per_app_frame", "Render and readback (ms/app frame)"),
    ("rss", "peak_rss_mib", "Peak process RSS (MiB)"),
    ("app", "app_wall_hz", "App updates per wall second"),
)
LABELS = {"depth": "Depth only", "depth-rgb": "Depth + RGB"}


def write_json(path, data):
    path.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n")


def record(path, seconds):
    import numpy as np
    from matplotlib import colormaps
    from PIL import Image, ImageDraw, ImageFont

    profile = bench.load_profile(bench.profile_path())
    colors = colormaps["viridis"](np.linspace(0, 1, 256), bytes=True)[:, :3]
    font = ImageFont.load_default(size=20)
    canvas = Image.new("RGB", SIZE, "#111823")
    draw = ImageDraw.Draw(canvas)
    draw.text((18, 10), "MuJoCo D455-style depth + RGB", font=font)
    draw.text((16, 48), "Axial depth · 0.6 to 6 m · dark = no hit", font=font)
    draw.text((496, 48), "RGB · 1280 x 800 source", font=font)
    images = []
    proof = []

    def capture(frame, outputs):
        if bench.capture_due(frame):
            depth, rgb = (output[::-3, ::3].copy() for output in outputs)
            hashes = tuple(sha256(output).hexdigest() for output in outputs)
            images.append((depth, rgb, hashes))

    before = load()
    result = bench.run(profile, 1, "depth-rgb", 120, seconds * FPS, capture=capture)
    after = load()
    env = {key: result["run_env"][key] for key in ("renderer", "gl_backend", "mujoco")}
    env.update(image=os.environ.get("D455_IMAGE_BASE", "unknown"), load_before=before, load_after=after)
    ready_ns = [start + active for frame, (start, active, _) in enumerate(result["samples"])
                if bench.capture_due(frame)]
    first_ready = ready_ns[0]
    video_frames = round((result["wall_s"] - first_ready / 1e9) * FPS)
    previous = -1
    with encoder(path, SIZE) as emit:
        for frame in range(video_frames):
            wall_ns = first_ready + round(frame * 1e9 / FPS)
            capture_number = bisect_right(ready_ns, wall_ns) - 1
            depth, rgb, (depth_hash, rgb_hash) = images[capture_number]
            if capture_number != previous:
                scaled = np.clip((depth - profile[0].near) / (profile[0].far - profile[0].near), 0, 1)
                pixels = colors[(255 * scaled).astype(np.uint8)]
                pixels[~np.isfinite(depth)] = (17, 24, 35)
                canvas.paste(Image.fromarray(pixels).resize((448, 252)), (16, 84))
                canvas.paste(Image.fromarray(rgb).resize((448, 280)), (496, 84))
            previous = capture_number
            draw.rectangle((16, 338, 478, 367), fill="#111823")
            draw.text((16, 341), f"Frame {frame:03d}   ·   capture {capture_number:03d}   ·   {frame / FPS:.3f} s",
                      font=font)
            source = canvas.tobytes()
            proof.append({"frame": frame, "wall_ns": wall_ns, "sensor_capture": capture_number,
                          "depth_sha256": depth_hash, "rgb_sha256": rgb_hash,
                          "source_rgb_sha256": sha256(source).hexdigest()})
            emit(source)
    write_json(path.with_suffix(".source-frames.json"), {
        "fps": FPS, "capture_wall_s": result["wall_s"], "run_env": env,
        "capture_ready_ns": ready_ns,
        "sensor_frames": [{"depth_sha256": hashes[0], "rgb_sha256": hashes[1]} for _, _, hashes in images],
        "frames": proof,
    })


LIMITS = {"load": 24, "util_pct": 25, "drift_mib": 10}
REPEATS = 5
MAX_ATTEMPTS = 6


def idle_sample():
    values = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
        text=True)
    memory, utilization = map(int, values.split(","))
    return {"load": load(), "util_pct": utilization, "mib": memory}


def load():
    return float(Path("/proc/loadavg").read_text().split()[0])


def reject(before, after, start_mib=None):
    reasons = []
    if max(before["load"], after["load"]) > LIMITS["load"]:
        reasons.append("load")
    if max(before["util_pct"], after["util_pct"]) > LIMITS["util_pct"]:
        reasons.append("utilization")
    baselines = [before["mib"]] if start_mib is None else [before["mib"], start_mib]
    if any(abs(after["mib"] - value) > LIMITS["drift_mib"] for value in baselines):
        reasons.append("drift")
    return reasons


def matrix(directory, lock):
    directory.mkdir()
    env = {"perf_lock": lock, "limits": LIMITS, "max_attempts": MAX_ATTEMPTS,
           "repeats": REPEATS, "attempts": [], "load_before": load()}
    for repeat in range(1, REPEATS + 1):
        for pairs in bench.ARMS:
            for mode in bench.MODES:
                path = directory / f"run-{mode}-{pairs}-{repeat}.json"
                for attempt in range(1, MAX_ATTEMPTS + 1):
                    before = idle_sample()
                    subprocess.run([sys.executable, "-m", "src.script.exp_d455_render_cost",
                                    mode, str(pairs), str(path), "--host", "local-wsl2",
                                    "--warmup", "60", "--frames", "240"], check=True)
                    time.sleep(1)
                    after = idle_sample()
                    run = json.loads(path.read_text())
                    if pairs and run["run_env"]["renderer"] != "D3D12 (NVIDIA GeForce RTX 5070 Ti)":
                        raise RuntimeError("Expected hardware D3D12")
                    start = run["gpu_memory_before"]["mib"]
                    reasons = reject(before, after, start)
                    trial = dict(mode=mode, pairs=pairs, repeat=repeat, attempt=attempt,
                                 before=before, after=after, start_mib=start,
                                 delta_mib=run["gpu_memory_end"]["mib"] - start, rejected=reasons)
                    env["attempts"].append(trial)
                    print(trial, flush=True)
                    if not reasons:
                        break
                    path.unlink()
                else:
                    write_json(directory / "environment.json", env)
                    raise RuntimeError(f"Trial budget exhausted for {path}")
    env["load_after"] = load()
    write_json(directory / "environment.json", env)


def statistics(trials, keys):
    ranges = {}
    for key in keys:
        values = [trial[key] for trial in trials]
        ranges[key] = [min(values), median(values), max(values)] if None not in values else [None] * 3
    return {"ranges": ranges, **{key: span[1] for key, span in ranges.items()}}


def summarize(directory, result_path, charts):
    metadata = directory / "environment.json"
    env = json.loads(metadata.read_text())
    runs = [json.loads(path.read_text()) for path in sorted(directory.glob("run-*.json"))]
    for run in runs:
        for key, value in run.pop("run_env").items():
            if value is not None and env.setdefault(key, value) != value:
                raise ValueError(f"Mixed environments for {key}")
        before, end = run.get("gpu_memory_before", {}), run["gpu_memory_end"]
        run["gpu_delta_mib"] = (end["mib"] - before["mib"]
                                if before.get("status") == end.get("status") == "device-wide" else None)
    rows = []
    device_memory = {}
    for mode in bench.MODES:
        for pairs in bench.ARMS:
            trials = [run for run in runs if (run["mode"], run["pairs"]) == (mode, pairs)]
            if len(trials) != env["repeats"]:
                raise ValueError(f"Unexpected repeat count for {mode} with {pairs} pairs")
            row = {"mode": mode, "pairs": pairs, **statistics(trials, (
                "app_wall_hz", "mean_render_ms_per_app_frame", "peak_rss_mib",
                "process_cpu_cores", "gpu_delta_mib"))}
            cost = row["mean_render_ms_per_app_frame"]
            row["predicted_app_hz"] = min(bench.APP_HZ, 1000 / cost) if cost else bench.APP_HZ
            row["streams"] = [
                {"kind": streams[0]["kind"], "pair": streams[0]["pair"],
                 **statistics(streams, ("capture_hz", "distinct_hz", "mean_render_ms"))}
                for streams in zip(*(run["streams"] for run in trials), strict=True)
            ]
            rows.append(row)
        values = [row["gpu_delta_mib"] for row in rows if row["mode"] == mode]
        if None not in values:
            device_memory[mode] = {
                "first_pair_mib": values[1] - values[0],
                "slope_mib_per_pair": linear_regression(bench.ARMS, values).slope,
            }
    write_json(result_path, {"issue": 130, "run_env": env, "medians": rows,
                             "device_memory": device_memory, "runs": runs})
    charts.mkdir(parents=True, exist_ok=True)
    metrics = list(METRICS)
    if len(device_memory) == len(bench.MODES):
        metrics.append(("gpu", "gpu_delta_mib", "Device-wide GPU memory change (MiB)"))
    for name, metric, title in metrics:
        lines = [Series(LABELS[mode], bench.ARMS, tuple(row[metric] for row in rows if row["mode"] == mode))
                 for mode in bench.MODES]
        if name == "app":
            lines[0].marker, lines[1].marker = "s", "x"
            lines.append(Series("60 Hz target", bench.ARMS, (bench.APP_HZ,) * len(bench.ARMS), linestyle="--"))
        render(Chart(name, "Camera pairs", title, lines), title, charts / f"130-d455-{name}.png")
    nonzero = bench.ARMS[1:]
    lines = [Series(f"{LABELS[mode]} · {kind}", nonzero, tuple(
        min(stream["distinct_hz"] for stream in row["streams"] if stream["kind"] == kind)
        for row in rows if row["mode"] == mode and row["pairs"]))
        for mode, kind in (("depth", "depth"), ("depth-rgb", "depth"), ("depth-rgb", "rgb"))]
    lines[0].marker, lines[1].marker, lines[2].marker = "s", "x", "+"
    lines[1].linestyle = "-."
    lines[2].linestyle = ":"
    lines.append(Series("30 Hz target", nonzero, (bench.CAPTURE_HZ,) * len(nonzero), linestyle="--"))
    render(Chart("cadence", "Camera pairs", "Distinct captures per wall second", lines),
           "Slowest stream of each type", charts / "130-d455-cadence.png")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    video = commands.add_parser("record")
    video.add_argument("output", type=Path)
    video.add_argument("--seconds", type=int, default=6)
    sweep = commands.add_parser("matrix")
    sweep.add_argument("directory", type=Path)
    sweep.add_argument("--lock", required=True)
    report = commands.add_parser("summarize")
    report.add_argument("directory", type=Path)
    report.add_argument("result", type=Path)
    report.add_argument("charts", type=Path)
    args = parser.parse_args()
    if args.command == "record":
        record(args.output, args.seconds)
    elif args.command == "matrix":
        matrix(args.directory, args.lock)
    else:
        summarize(args.directory, args.result, args.charts)


if __name__ == "__main__":
    main()
