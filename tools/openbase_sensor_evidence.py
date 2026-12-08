import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path

from src.script import exp_openbase_sensor_scene as experiment
from src.script.common import schema
from tools.plot_results import Chart, Series, render
from tools.record_law_videos import encoder


SIZE = (1024, 660)


def record(out, ticks):
    from matplotlib import colormaps
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    palette = colormaps["viridis"](np.linspace(0, 1, 256), bytes=True)[:, :3]
    font = ImageFont.load_default(size=18)
    latest = {}
    frames = []

    def capture(ready, outputs, samples):
        for name, output in outputs.items():
            if name == "rgb":
                pixels = output[::2, ::2].copy()
            else:
                near, far = (1, 7) if name == "lidar" else experiment.CAMERAS[name][-2:]
                view = output.T[np.argsort(experiment.ELEVATIONS)[::-1], ::2] if name == "lidar" else output[::2, ::2]
                indices = (255 * np.clip((view - near) / (far - near), 0, 1)).astype(np.uint8)
                pixels = palette[indices]
                pixels[(view < 0) | ~np.isfinite(view)] = (13, 19, 28)
            latest[name] = (Image.fromarray(pixels), samples[name])
        frames.append((ready, latest.copy()))

    result = experiment.run(ticks, capture=capture, paced=True)
    schema.write(out / "163-openbase-sensor-scene.json", result)
    if not result["pass"]:
        raise RuntimeError("Sensor acceptance failed; see the result JSON")

    first = frames[0][0]
    ready_times = [ready for ready, _ in frames]
    count = round((result["measurements"]["wall_s"] - first) * experiment.FPS)
    proof = []
    canvas = Image.new("RGB", SIZE, "#101722")
    draw = ImageDraw.Draw(canvas)
    draw.text((20, 12), "OpenBase L2 sensor acceptance", font=font, fill="white")
    panels = (
        ("rgb", (20, 78), (480, 300), "RGB | 1280 x 800"),
        ("depth", (524, 78), (480, 270), "Axial depth | 0.6 to 6 m"),
        ("lidar", (20, 466), (984, 110), "LiDAR | 360 deg x 16 beams | colors span 1 to 7 m"),
    )
    for _, (x, y), _, label in panels:
        draw.text((x, y - 26), label, font=font, fill="white")

    displayed = -1
    with encoder(out / "163-openbase-sensors.mp4", SIZE) as emit:
        for frame in range(count):
            elapsed = frame / experiment.FPS
            batch = bisect_right(ready_times, first + elapsed) - 1
            ready, images = frames[batch]
            if batch != displayed:
                for kind, (x, y), size, _ in panels:
                    image, sample = images[kind]
                    resample = Image.Resampling.NEAREST if kind == "lidar" else Image.Resampling.BILINEAR
                    canvas.paste(image.resize(size, resample), (x, y))
                    draw.rectangle((x, y + size[1], x + size[0], y + size[1] + 28), fill="#101722")
                    draw.text((x, y + size[1] + 5), f"Sensor time {sample['tick'] / experiment.FPS:.3f} s",
                              font=font, fill="white")
                displayed = batch
            draw.rectangle((20, 614, 1004, 652), fill="#101722")
            draw.text((20, 620), f"Playback wall time {elapsed:.3f} s", font=font, fill="white")
            source = canvas.tobytes()
            proof.append({
                "frame": frame, "wall_s": first + elapsed, "batch_ready_s": ready,
                "sensor_payloads": {kind: {"tick": sample["tick"], "sha256": sample["sha256"]}
                                    for kind, (_, sample) in images.items()},
                "source_rgb_sha256": sha256(source).hexdigest(),
            })
            emit(source)
    experiment.write_json(out / "163-openbase-sensors.source-frames.json", {
        "fps": experiment.FPS, "capture_wall_s": result["measurements"]["wall_s"], "frames": proof,
    })


def charts(result, out):
    out.mkdir(parents=True, exist_ok=True)
    specifications = (
        ("lidar", "Forward LiDAR return (m)", "forward_m", "expected_forward_m"),
        ("depth", "Center axial depth (m)", "center_m", "expected_center_m"),
        ("rgb", "Target width (pixels)", "target_width_px", "expected_width_px"),
    )
    for kind, ylabel, measured, predicted in specifications:
        rows = result["measurements"]["sensors"][kind]["samples"]
        times = tuple(row["tick"] / experiment.FPS for row in rows)
        series = [Series(label, times, tuple(row[key] for row in rows))
                  for label, key in (("Geometry", predicted), ("MuJoCo", measured))]
        render(Chart(kind, "Simulation time (s)", ylabel, series),
               f"OpenBase {kind.upper()} output versus geometry", out / f"163-openbase-{kind}.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--ticks", type=int, default=240)
    args = parser.parse_args()
    if experiment.hosted_or_missing():
        parser.error("needs local models")
    record(args.out, args.ticks)
    result = json.loads((args.out / "163-openbase-sensor-scene.json").read_text())
    charts(result, args.out)


if __name__ == "__main__":
    main()
