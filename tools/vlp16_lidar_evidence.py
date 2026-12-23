import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from src.script.exp_vlp16_lidar_cost import ARMS, FRAME_HZ, column_slice, load_profile, profile_path, run
from tools.plot_results import Chart, Series, render
from tools.record_law_videos import FPS, encoder


SIZE = (1280, 544)


def record(path, seconds):
    import numpy as np
    from matplotlib import colormaps
    from PIL import Image, ImageDraw, ImageFont

    profile = load_profile(profile_path())
    frames_per_scan = FRAME_HZ // profile["scan_hz"]
    colors = colormaps["viridis"](np.linspace(0, 1, 256), bytes=True)[:, :3]
    order = np.argsort(profile["elevation_deg"])[::-1]
    hashes = []
    title = ImageFont.load_default(size=26)
    text = ImageFont.load_default(size=16)
    width = 1152
    left = 96

    snapshots = []

    def capture(frame, ranges):
        snapshots.append((frame, ranges.copy()))

    result = run(profile, 4, 120, seconds * FPS, capture=capture)
    with encoder(path, SIZE) as emit:
        for frame, ranges in snapshots:
            canvas = Image.new("RGB", SIZE, "#101722")
            draw = ImageDraw.Draw(canvas)
            draw.text((24, 13), "MuJoCo VLP-16 range images", font=title)
            draw.text((24, 50), "Four rotating sensors   |   16 beams each   |   1,810 columns per sweep   |   10 sweeps/s",
                      font=text, fill="#b6c4d7")
            stops = column_slice(frame, profile["columns"], frames_per_scan)
            for index, panel in enumerate(ranges):
                y = 102 + 95 * index
                distances = panel[:, order].T
                scaled = np.clip((distances - 1) / 15 * 255, 0, 255).astype(np.uint8)
                pixels = colors[scaled]
                pixels[distances < 0] = (16, 23, 34)
                image = Image.fromarray(pixels).resize((width, 64), Image.Resampling.NEAREST)
                canvas.paste(image, (left, y))
                draw.text((24, y + 20), f"LiDAR {index + 1}", font=text)
                begin = left + width * stops.start // profile["columns"]
                end = left + width * stops.stop // profile["columns"] - 1
                draw.line((begin, y + 69, end, y + 69), fill="#ebf1fa", width=2)
            for fraction, label in ((0, "0°"), (.25, "90°"), (.5, "180°"), (.75, "270°"), (1, "360°")):
                draw.text((left + width * fraction, 464), label, font=text, anchor="mt")
            draw.text((left, 494), "Clockwise azimuth   |   +15° at top, -15° at bottom   |   White line marks newly sampled columns",
                      font=text, fill="#b6c4d7")
            legend = Image.fromarray(colors[None, :, :]).resize((140, 12))
            canvas.paste(legend, (1080, 500))
            draw.text((1072, 497), "1 m", font=text, anchor="rt")
            draw.text((1228, 497), "16+ m", font=text)
            rgb = canvas.tobytes()
            hashes.append({
                "frame": frame,
                "sim_time_s": (frame + 1) / FPS,
                "sampled_sector_sha256": sha256(ranges[:, stops].tobytes()).hexdigest(),
                "ranges_sha256": sha256(ranges.tobytes()).hexdigest(),
                "source_rgb_sha256": sha256(rgb).hexdigest(),
            })
            emit(rgb)

    write_json(path.with_suffix(".source-frames.json"), {
        "run_env": result["run_env"],
        "fps": FPS,
        "capture_wall_s": result["wall_s"],
        "frames": hashes,
    })


def write_json(path, payload):
    path.write_text(json.dumps(payload, allow_nan=False, indent=2) + "\n")


def summarize(directory, result_path, charts_dir):
    runs = [json.loads(path.read_text()) for path in sorted(directory.glob("run-*.json"))]
    control = json.loads((directory / "static-control.json").read_text())
    if any(sum(run["sensors"] == arm for run in runs) != 3 for arm in ARMS):
        raise ValueError("Expected three independent processes for each arm")

    environments = [trial.pop("run_env") for trial in [*runs, control]]
    before = environments[0]["load_1min_before"]
    after = environments[-1]["load_1min_after"]
    for env in environments:
        del env["load_1min_before"], env["load_1min_after"]
        if env != environments[0]:
            raise ValueError("Mixed measurement environments")
    summary = []
    for arm in ARMS:
        trials = [trial for trial in runs if trial["sensors"] == arm]
        keys = ("app_wall_hz", "real_time_factor", "active_cpu_ms_per_frame", "process_cpu_cores", "peak_rss_mib")
        row = {"sensors": arm, **{key: median(trial[key] for trial in trials) for key in keys}}
        row["max_peak_rss_mib"] = max(trial["peak_rss_mib"] for trial in trials)
        row["ray_cpu_ms_per_sensor_scan"] = median(trial["ray_cpu_ms_per_sensor_scan"] for trial in trials) if arm else None
        for key in ("scan_wall_hz", "distinct_wall_hz", "distinct_scans"):
            row[key] = [median(trial["streams"][index][key] for trial in trials) for index in range(arm)]
        summary.append(row)
    write_json(result_path, {
        "issue": 127,
        "run_env": dict(environments[0], load_1min_before=before, load_1min_after=after),
        "profile": runs[0]["profile"],
        "app_target_hz": FRAME_HZ,
        "gpu_and_vram": None,
        "medians": summary,
        "runs": runs,
        "static_control": control,
    })

    charts_dir.mkdir(parents=True, exist_ok=True)
    for name, key, label in (
        ("cpu", "active_cpu_ms_per_frame", "Active CPU time per frame (ms)"),
        ("rss", "peak_rss_mib", "Peak process RSS (MiB)"),
    ):
        plot = Chart(name, "LiDAR count", label, [Series("MuJoCo", ARMS, tuple(row[key] for row in summary))])
        render(plot, "VLP-16 LiDAR cost by sensor count", charts_dir / f"127-vlp16-{name}.png", xticks=ARMS)
    scan_arms = ARMS[1:]
    cadence = (
        Series("10 Hz target", ARMS, (10,) * len(ARMS), "--"),
        Series("Distinct sweeps (median sensor)", scan_arms,
               tuple(median(row["distinct_wall_hz"]) for row in summary[1:]), linestyle=":", marker="o"),
    )
    render(Chart("cadence", "LiDAR count", "Distinct sweeps per wall second", list(cadence)),
           "VLP-16 distinct sweep cadence", charts_dir / "127-vlp16-cadence.png", xticks=ARMS, ylim=(0, 11))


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
