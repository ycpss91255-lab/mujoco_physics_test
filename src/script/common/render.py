"""Render actual B-218 trajectories in a plate-tracking camera."""

from pathlib import Path
from tempfile import TemporaryDirectory

import mujoco
import numpy as np

from .contact_runs import CARRY_SOLIMP, carry_trial
from .laws import critical_speed


def scenario_caption(label, speed, critical, height):
    state = "on plate" if height > 0.45 else "off plate"
    return f"{label} | speed {speed:.2f} m/s | critical {critical:.2f} m/s | payload {state}"


def record(path):
    from .video_dependencies import video_writer

    write_frames = video_writer()
    from PIL import Image, ImageDraw

    width, height = 640, 360
    critical = critical_speed(0.5, 1.1)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        temporary = Path(directory) / "carry.mp4"
        writer = write_frames(str(temporary), (width, height), fps=25, quality=7,
                              macro_block_size=2, codec="libx264", output_params=["-movflags", "+faststart"])
        writer.send(None)
        try:
            for label, speed, recipe, mu, limit in (
                ("Sliding regime below critical", 0.9*critical, "velocity", 0.5, critical),
                ("Sliding regime above critical", 1.1*critical, "velocity", 0.5, critical),
                ("Teleport control", 1.8, "teleport", 0.5, critical),
                ("Tipping regime", 3.6, "velocity", 1, critical_speed(1, 1.1)),
            ):
                renderer = None
                camera = mujoco.MjvCamera()
                camera.distance, camera.azimuth, camera.elevation = 4.8, 88, -23
                previous = None
                changed = False

                def capture(tick, model, data):
                    nonlocal renderer, previous, changed
                    if renderer is None:
                        renderer = mujoco.Renderer(model, height=height, width=width)
                    plate_x = float(data.body("plate").xpos[0])
                    payload = data.body("cube").xpos
                    camera.lookat[:] = (plate_x - 0.5, 0, 0.38)
                    renderer.update_scene(data, camera=camera)
                    pixels = renderer.render()
                    if not np.any(np.ptp(pixels, axis=(0, 1)) > 20):
                        raise RuntimeError("MuJoCo returned a blank frame")
                    changed |= previous is not None and not np.array_equal(previous, pixels)
                    previous = pixels.copy()
                    frame = Image.fromarray(pixels)
                    draw = ImageDraw.Draw(frame)
                    draw.rectangle((0, 0, width, 43), fill=(17, 27, 41))
                    rotation = data.body("cube").xmat.reshape(3, 3)
                    pitch = np.degrees(np.arctan2(-rotation[2, 0], rotation[2, 2]))
                    draw.text((12, 6), f"B-218 | MuJoCo 3.12.0 | friction {mu:.2f} | pitch {pitch:+.1f}°",
                              fill="white")
                    draw.text((12, 24), scenario_caption(label, speed, limit, float(payload[2]))
                              + f" | {tick/1000:.2f} s", fill="white")
                    writer.send(frame.tobytes())

                try:
                    carry_trial(mu, speed, recipe, frame=capture, plate_impedance=CARRY_SOLIMP)
                    if not changed:
                        raise RuntimeError(f"Identical simulation frames for {label}")
                finally:
                    if renderer is not None:
                        renderer.close()
        finally:
            writer.close()
        if not 0 < temporary.stat().st_size < 9_500_000:
            raise RuntimeError("Video is empty or exceeds the attachment size budget")
        temporary.replace(path)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    record(parser.parse_args().out)


if __name__ == "__main__":
    main()
