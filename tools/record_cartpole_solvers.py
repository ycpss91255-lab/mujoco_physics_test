import argparse
import hashlib
import json
from pathlib import Path

from src.script.exp_cartpole_solvers import DURATION, model_paths
from tools.plot_results import Chart, Series, render
from tools.record_law_videos import FPS, SIZE, encoder, frame_times, hud


def charts(result, directory):
    for suffix, label, column in (
        ("hinge", "Hinge angle (rad)", 1),
        ("slider", "Slider position (m)", 2),
    ):
        series = [
            Series(row["solver"], tuple(point[0] for point in row["trajectory"]),
                   tuple(point[column] for point in row["trajectory"]))
            for row in result["measurements"]["runs"]
        ]
        plot = Chart(suffix, "Simulation time (s)", label, series)
        render(plot, f"Cartpole {suffix} by MuJoCo solver", directory / f"105-cartpole-{suffix}.png")


def record(result, directory):
    import mujoco
    import numpy as np
    from PIL import Image

    converted = model_paths()
    if hashlib.sha256(converted.read_bytes()).hexdigest() != result["params"]["converted_sha256"]:
        raise ValueError("converted model does not match the trajectory")
    model = mujoco.MjModel.from_xml_path(str(converted))
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (0, 0, 0.02)
    camera.distance, camera.azimuth, camera.elevation = 3.6, 85, -13
    times = np.array(frame_times(0, DURATION), dtype=float)
    width, height = SIZE
    model.vis.global_.offwidth = width
    model.vis.global_.offheight = height
    hashes = []
    with (mujoco.Renderer(model, width=width, height=height) as renderer,
          encoder(directory / "105-cartpole.mp4", SIZE) as emit):
        for row in result["measurements"]["runs"]:
            trace = np.array(row["trajectory"], dtype=float)
            if row["nonfinite_samples"] or not np.isfinite(trace).all():
                raise ValueError(f"cannot render nonfinite trajectory for {row['solver']}")
            angles = np.interp(times, trace[:, 0], trace[:, 1])
            positions = np.interp(times, trace[:, 0], trace[:, 2])
            for index, (angle, position) in enumerate(zip(angles, positions, strict=True)):
                data.joint("hinge").qpos[0] = angle
                data.joint("slider").qpos[0] = position
                mujoco.mj_forward(model, data)
                renderer.update_scene(data, camera=camera)
                pixels = renderer.render()
                digest = hashlib.sha256(pixels.tobytes()).hexdigest()
                hashes.append(f"{row['solver']} {index:03} {digest}")
                frame = hud(Image.fromarray(pixels), "#105", f"MuJoCo {row['solver']}",
                            f"Simulation playback at {FPS} fps",
                            f"Peak hinge travel {row['max_hinge_travel_rad']:.4f} rad")
                emit(frame.tobytes())
    (directory / "105-cartpole-frames.sha256").write_text("\n".join(hashes) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("result", type=Path)
    parser.add_argument("--charts", type=Path, required=True)
    parser.add_argument("--video", type=Path, required=True)
    args = parser.parse_args()
    result = json.loads(args.result.read_text())
    args.charts.mkdir(parents=True, exist_ok=True)
    args.video.mkdir(parents=True, exist_ok=True)
    charts(result, args.charts)
    record(result, args.video)


if __name__ == "__main__":
    main()
