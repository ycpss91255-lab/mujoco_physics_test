import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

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

    result = bench.run(profile, 1, "depth-rgb", 120, seconds * FPS, capture=capture)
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
        "fps": FPS, "capture_wall_s": result["wall_s"], "gl_renderer": result["gl_renderer"],
        "capture_ready_ns": ready_ns,
        "sensor_frames": [{"depth_sha256": hashes[0], "rgb_sha256": hashes[1]} for _, _, hashes in images],
        "frames": proof,
    })


def summarize(directory, result_path, charts):
    runs = [json.loads(path.read_text()) for path in sorted(directory.glob("run-*.json"))]
    rows = []
    for mode in bench.MODES:
        for pairs in bench.ARMS:
            trials = [run for run in runs if (run["mode"], run["pairs"]) == (mode, pairs)]
            if len(trials) != 3:
                raise ValueError(f"Expected three runs for {mode} with {pairs} pairs")
            row = {"mode": mode, "pairs": pairs}
            for key in ("app_wall_hz", "mean_render_ms_per_app_frame", "peak_rss_mib", "process_cpu_cores"):
                row[key] = median(run[key] for run in trials)
            row["streams"] = [
                {"kind": streams[0]["kind"], "pair": streams[0]["pair"],
                 **{key: median(stream[key] for stream in streams)
                    for key in ("capture_hz", "distinct_hz", "mean_render_ms")}}
                for streams in zip(*(run["streams"] for run in trials), strict=True)
            ]
            rows.append(row)
    write_json(result_path, {"issue": 130, "medians": rows, "runs": runs})
    charts.mkdir(parents=True, exist_ok=True)
    for name, metric, title in METRICS:
        lines = [Series(LABELS[mode], bench.ARMS, tuple(row[metric] for row in rows if row["mode"] == mode))
                 for mode in bench.MODES]
        if name == "app":
            lines.append(Series("60 Hz target", bench.ARMS, (bench.APP_HZ,) * len(bench.ARMS)))
        render(Chart(name, "Camera pairs", title, lines), title, charts / f"130-d455-{name}.png")
    nonzero = bench.ARMS[1:]
    lines = [Series(f"{LABELS[mode]} · {kind}", nonzero, tuple(
        min(stream["distinct_hz"] for stream in row["streams"] if stream["kind"] == kind)
        for row in rows if row["mode"] == mode and row["pairs"]))
        for mode, kind in (("depth", "depth"), ("depth-rgb", "depth"), ("depth-rgb", "rgb"))]
    lines.append(Series("30 Hz target", nonzero, (bench.CAPTURE_HZ,) * len(nonzero)))
    render(Chart("cadence", "Camera pairs", "Distinct captures per wall second", lines),
           "Slowest stream of each type", charts / "130-d455-cadence.png")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    video = commands.add_parser("record")
    video.add_argument("output", type=Path)
    video.add_argument("--seconds", type=int, default=6)
    report = commands.add_parser("summarize")
    report.add_argument("directory", type=Path)
    report.add_argument("result", type=Path)
    report.add_argument("charts", type=Path)
    args = parser.parse_args()
    if args.command == "record":
        record(args.output, args.seconds)
    else:
        summarize(args.directory, args.result, args.charts)


if __name__ == "__main__":
    main()
