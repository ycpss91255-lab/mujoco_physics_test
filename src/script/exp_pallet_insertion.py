import argparse
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path

if __package__:
    from .common.schema import run_env
else:
    from common.schema import run_env

REQUIRES_LOCAL_MODELS = True

LANES = ("free_control", "boundingCube", "convexHull", "convexDecomposition")
OFFSETS = (-0.15, 0.0, 0.15)
FRONT_X = -0.605
HALF_LENGTH = 0.7
START_GAP = 0.03
START_X = FRONT_X - HALF_LENGTH - START_GAP
HEIGHT = 0.05
VELOCITY = 0.5
THRESHOLD = 0.3
STEPS = 320
SUBSTEPS = 2
DT = 1 / 120


def fixture_directory():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    directory = root / "converted" / "mujoco" / "pallet-lanes"
    if not all((directory / f"{lane}.xml").is_file() for lane in LANES[1:]):
        raise FileNotFoundError("needs local models: converted/mujoco/pallet-lanes under ISAAC_TEST_MODELS")
    return directory


def make_model(lane, directory):
    import mujoco

    if lane == "free_control":
        spec = mujoco.MjSpec()
    else:
        spec = mujoco.MjSpec.from_file(str(directory / f"{lane}.xml"))
    spec.option.timestep = DT
    spec.visual.global_.offwidth = 768
    spec.visual.global_.offheight = 432
    for index, offset in enumerate(OFFSETS):
        body = spec.worldbody.add_body(name=f"fork_{index}", pos=(START_X, offset, HEIGHT), gravcomp=1)
        body.add_joint(name=f"slide_{index}", type=mujoco.mjtJoint.mjJNT_SLIDE, axis=(1, 0, 0))
        body.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=(HALF_LENGTH, .04, .03),
                      mass=1, rgba=(.12, .57, .91, 1))
    return spec.compile()


def measure_lane(lane, directory, video_frame=None, hashes=None):
    import mujoco

    model = make_model(lane, directory)
    data = mujoco.MjData(model)
    data.qvel[:] = VELOCITY
    bodies = [data.body(f"fork_{index}") for index in range(len(OFFSETS))]
    samples = []
    with ExitStack() as resources:
        if video_frame is not None:
            from PIL import Image
            from tools.record_law_videos import SIZE, hud

            renderer = resources.enter_context(mujoco.Renderer(model, height=SIZE[1], width=SIZE[0]))
            camera = mujoco.MjvCamera()
            camera.lookat[:] = (-.2, 0, .12)
            camera.distance = 4.5
            camera.azimuth = 107
            camera.elevation = -23
        for _ in range(STEPS):
            mujoco.mj_forward(model, data)
            depth = [float(body.xpos[0]) + HALF_LENGTH - FRONT_X for body in bodies]
            samples.append(dict(t_s=data.time, penetration_m=depth))
            if video_frame is not None:
                renderer.update_scene(data, camera=camera)
                image = Image.fromarray(renderer.render())
                hashes.append(sha256(image.tobytes()).hexdigest())
                detail = "   |   ".join(f"y {offset:+.2f}: {value:.3f} m" for offset, value in
                                          zip(OFFSETS, depth, strict=True))
                video_frame(hud(image, "Pallet insertion", lane,
                                f"{data.time:.3f} s   |   {detail}", "Entry threshold: 0.30 m").tobytes())
            mujoco.mj_step(model, data, nstep=SUBSTEPS)
    maxima = [max(point["penetration_m"][i] for point in samples) for i in range(len(OFFSETS))]
    forks = [dict(lateral_y_m=offset, max_center_x_m=depth + FRONT_X - HALF_LENGTH,
                  penetration_m=depth, entered=depth > THRESHOLD)
             for offset, depth in zip(OFFSETS, maxima, strict=True)]
    count = sum(model.geom(i).name.startswith("pallet_collision") for i in range(model.ngeom))
    return dict(lane=lane, pallet_collision_geoms=count, forks=forks,
                best_penetration_m=max(maxima), any_entered=max(maxima) > THRESHOLD), samples


def write_chart(source, destination):
    import matplotlib.pyplot as plt

    result = json.loads(source.read_text())
    fig, axes = plt.subplots(2, 2, figsize=(11, 6), layout="constrained")
    for ax, lane in zip(axes.flat, result["lanes"], strict=True):
        points = lane["samples"]
        for index, (fork, style) in enumerate(zip(lane["forks"], ("-", "--", ":"), strict=True)):
            ax.plot([p["t_s"] for p in points], [p["penetration_m"][index] for p in points],
                    style, label=f'{fork["lateral_y_m"]:+.2f} m', linewidth=3 - index * .6)
        ax.set_title(lane["lane"])
        ax.grid(alpha=.2)
        ax.set_xlim(left=0)
        ax.axhline(0, color="grey", linewidth=.6)
        if lane["any_entered"]:
            ax.axhline(result["parameters"]["entry_threshold_m"], color="grey", linestyle="--")
    axes[0, 0].legend(title="Lateral offset")
    fig.supxlabel("Time (s)")
    fig.supylabel("Fork tip depth (m)")
    fig.suptitle("EUR pallet insertion   •   Independent vertical scales")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Measure fork travel through each converted EUR-pallet collider.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--chart", type=Path, help="Plot the existing --out JSON without running physics")
    args = parser.parse_args()
    if args.chart is not None:
        if args.video is not None:
            parser.error("--chart reads existing results and cannot record --video")
        write_chart(args.out, args.chart)
        return
    try:
        directory = fixture_directory()
    except FileNotFoundError as error:
        print(f"pallet-insertion SKIP {error}", flush=True)
        return
    import mujoco

    metadata = directory / "conversion.json"
    conversion = json.loads(metadata.read_text()) if metadata.exists() else None
    hashes = []
    with ExitStack() as resources:
        frame = None
        if args.video is not None:
            from tools.record_law_videos import SIZE, encoder
            args.video.parent.mkdir(parents=True, exist_ok=True)
            frame = resources.enter_context(encoder(args.video, SIZE))
        lanes = []
        for lane in LANES:
            summary, samples = measure_lane(lane, directory, frame, hashes)
            lanes.append(summary | {"samples": samples})
    result = dict(item="pallet-insertion", engine="mujoco",
                  run_env=run_env({"mujoco": mujoco.__version__}, rendered=bool(args.video)),
                  conversion=conversion,
                  parameters=dict(front_face_x_m=FRONT_X, pallet_depth_m=1.21, fork_dimensions_m=[1.4, .08, .06],
                                  initial_speed_mps=VELOCITY, fork_height_m=HEIGHT, steps=STEPS,
                                  substeps=SUBSTEPS, timestep_s=DT, entry_threshold_m=THRESHOLD,
                                  expected_free_penetration_m=VELOCITY * (STEPS - 1) * DT * SUBSTEPS - START_GAP),
                  lanes=lanes)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    if args.video is not None:
        args.video.with_suffix(".source-sha256.txt").write_text("\n".join(hashes) + "\n")


if __name__ == "__main__":
    main()
