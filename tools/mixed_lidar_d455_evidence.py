import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
from statistics import median, quantiles

from src.script import mixed_camera as camera
from src.script import exp_mixed_lidar_d455 as bench
from src.script import mixed_lidar as lidar
from tools.plot_results import Chart, Series, render
from tools.record_law_videos import FPS, encoder


SIZE = (960, 488)


def write_json(path, payload):
    path.write_text(json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n")


def frame_timing(run):
    starts = [sample[0] for sample in run["samples"]]
    ends = starts[1:] + [round(run["wall_s"] * 1e9)]
    paced = [(end - start) / 1e6 for start, end in zip(starts, ends, strict=True)]
    active = [sample[1] / 1e6 for sample in run["samples"]]

    def distribution(values):
        cuts = quantiles(values, n=1000, method="inclusive")
        return {
            "p50": cuts[499], "p95": cuts[949], "p99": cuts[989], "p99_9": cuts[998],
            "max": max(values),
            "over_17_pct": 100 * sum(v > 17 for v in values) / len(values),
            "over_20_pct": 100 * sum(v > 20 for v in values) / len(values),
        }

    return {"paced_ms": distribution(paced), "active_ms": distribution(active)}


def summarize(directory, output, charts):
    runs = [json.loads(path.read_text()) for path in sorted(directory.glob("run-*.json"))]
    environments = [run.pop("run_env") for run in runs]
    before = [env.pop("load_1min_before") for env in environments]
    after = [env.pop("load_1min_after") for env in environments]
    if any(env != environments[0] for env in environments):
        raise ValueError("Mixed launch environments")
    environments[0].update(load_1min_before=before[0], load_1min_after=after[-1])
    rows = []
    for pairs in bench.ARMS:
        trials = [run for run in runs if run["pairs"] == pairs]
        if len(trials) != 3:
            raise ValueError(f"Expected three independent launches for {pairs}+{pairs}")
        row = {"pairs": pairs, "process_cpu_pct": 100 * median(r["process_cpu_cores"] for r in trials)}
        timings = [frame_timing(run) for run in trials]
        for scope in timings[0]:
            row[scope] = {key: median(t[scope][key] for t in timings) for key in timings[0][scope]}
        for key in ("app_wall_hz", "active_cpu_ms_per_frame", "peak_rss_mib"):
            row[key] = median(run[key] for run in trials)
        row["max_peak_rss_mib"] = max(run["peak_rss_mib"] for run in trials)
        for kind, streams, distinct, delivered, count in (
            ("lidar", [run["lidar_streams"] for run in trials], "distinct_wall_hz",
             "scan_wall_hz", "distinct_scans"),
            ("depth", [[s for s in run["streams"] if s["kind"] == "depth"] for run in trials],
             "distinct_hz", "capture_hz", "distinct_captures"),
            ("rgb", [[s for s in run["streams"] if s["kind"] == "rgb"] for run in trials],
             "distinct_hz", "capture_hz", "distinct_captures"),
        ):
            row[kind] = [
                {"distinct_hz": median(s[distinct] for s in samples),
                 "delivery_hz": median(s[delivered] for s in samples),
                 "distinct_count": median(s[count] for s in samples)}
                for samples in zip(*streams, strict=True)
            ]
        rows.append(row)
    targets = {"app": camera.APP_HZ, "lidar": runs[0]["lidar_profile"]["scan_hz"],
               "depth": camera.CAPTURE_HZ, "rgb": camera.CAPTURE_HZ}
    write_json(output, {"issue": 151, "run_env": environments[0], "targets_hz": targets,
                        "medians": rows, "runs": runs})
    charts.mkdir(parents=True, exist_ok=True)
    label = "Number of LiDARs and D455 pairs, each"
    measured = [Series("App", bench.ARMS, tuple(row["app_wall_hz"] for row in rows))]
    measured.extend(
        Series(kind, bench.ARMS,
               tuple(min(s["distinct_hz"] for s in row[kind]) for row in rows),
               "--" if kind == "rgb" else "-")
        for kind in ("lidar", "depth", "rgb")
    )
    measured.extend(Series(f"{rate} Hz target", bench.ARMS, (rate,) * len(bench.ARMS), ":")
                    for rate in sorted(set(targets.values())))
    render(Chart("cadence", label, "Updates or distinct deliveries per wall second", measured),
           "Mixed sensor wall cadence", charts / "151-mixed-cadence.png")
    for name, key, title in (
        ("cpu", "active_cpu_ms_per_frame", "Process CPU time (ms per app frame)"),
        ("rss", "max_peak_rss_mib", "Maximum peak process RSS (MiB)"),
    ):
        lines = [Series("MuJoCo", bench.ARMS, tuple(row[key] for row in rows))]
        render(Chart(name, label, title, lines), title, charts / f"151-mixed-{name}.png")


def record(path, seconds):
    import numpy as np
    from matplotlib import colormaps
    from PIL import Image, ImageDraw, ImageFont

    profile = lidar.load_profile(lidar.profile_path())
    depth_spec, _ = camera.load_profile(camera.profile_path())
    period = FPS // profile["scan_hz"]
    beams = np.argsort(profile["elevation_deg"])[::-1]
    colors = colormaps["viridis"](np.linspace(0, 1, 256), bytes=True)[:, :3]
    camera_images, scans = [], []

    def capture(frame, ranges, outputs, hashes):
        _, camera_due, scan_due = bench.frame_plan(frame, profile["columns"], period)
        if camera_due:
            depth, rgb = (output[::-3, ::3].copy() for output in outputs)
            camera_images.append((frame, depth, rgb, hashes))
        if scan_due:
            scans.append(ranges[0].copy())

    result = bench.run(1, frames=seconds * FPS, settle=0, capture=capture)
    ready_camera = [sum(result["samples"][frame][:2]) for frame, *_ in camera_images]
    scan_events = result["lidar_streams"][0]["scans"]
    ready_lidar = [event["ready_ns"] for event in scan_events]
    first = max(ready_camera[0], ready_lidar[0])
    frames = max(1, round((result["wall_s"] - first / 1e9) * FPS))
    canvas = Image.new("RGB", SIZE, "#111823")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=20)
    draw.text((16, 12), "MuJoCo mixed sensor capture", font=font)
    draw.text((16, 49), "D455 axial depth | 0.6 to 6 m", font=font)
    draw.text((496, 49), "D455 RGB", font=font)
    draw.text((16, 367), "VLP-16 range | clockwise azimuth | +15 to -15 degrees", font=font)
    draw.text((16, 463), "0 degrees", font=font)
    draw.text((850, 463), "360 degrees", font=font)
    proof = []
    last_camera = last_lidar = -1
    with encoder(path, SIZE) as emit:
        for index in range(frames):
            stamp = first + round(index * 1e9 / FPS)
            c = bisect_right(ready_camera, stamp) - 1
            r = bisect_right(ready_lidar, stamp) - 1
            _, depth, rgb, (depth_hash, rgb_hash) = camera_images[c]
            if c != last_camera:
                values = np.clip((depth - depth_spec.near) / (depth_spec.far - depth_spec.near), 0, 1)
                pixels = colors[(255 * values).astype(np.uint8)]
                pixels[~np.isfinite(depth)] = (17, 24, 35)
                canvas.paste(Image.fromarray(pixels).resize((448, 252)), (16, 78))
                canvas.paste(Image.fromarray(rgb).resize((448, 280)), (496, 78))
            if r != last_lidar:
                ranges = scans[r][:, beams].T
                pixels = colors[(255 * np.clip((ranges - 1) / 7, 0, 1)).astype(np.uint8)]
                pixels[ranges < 0] = (17, 24, 35)
                canvas.paste(Image.fromarray(pixels).resize((928, 66), Image.Resampling.NEAREST),
                             (16, 394))
            last_camera, last_lidar = c, r
            source = canvas.tobytes()
            proof.append({"frame": index, "wall_ns": stamp, "camera_ready_ns": ready_camera[c],
                          "lidar_ready_ns": ready_lidar[r], "depth_sha256": depth_hash,
                          "rgb_sha256": rgb_hash, "lidar_sha256": scan_events[r]["sha256"],
                          "source_rgb_sha256": sha256(source).hexdigest()})
            emit(source)
    write_json(path.with_suffix(".source-frames.json"), {
        "fps": FPS, "run_env": result["run_env"], "capture_wall_s": result["wall_s"], "frames": proof,
    })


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
