import argparse
from hashlib import sha256
import json
from pathlib import Path


def plot(trace, path):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 2, figsize=(12, 10), layout="constrained")
    drives, sag, contact, limit, hybrid, hinge = axes.flat
    for label in ("L2 mocap", "Drive 5000 N/m", f"Drive {1000000:g} N/m"):
        lane = trace[label]
        drives.plot(lane["time_s"][:180], [1000 * e for e in lane["droop_m"][:180]], label=label)
    drives.set(title="Position tracking under gravity", ylabel="Command minus lift (mm)")
    drives.legend()
    gains = [5000, 10000, 100000, 500000, 1000000]
    measured = [1000 * sum(trace[f"Drive {k:g} N/m"]["droop_m"][-60:]) / 60 for k in gains]
    sag.loglog(gains, [98100 / gain for gain in gains], "--", label="10 kg × g / stiffness")
    sag.loglog(gains, measured, "o-", label="MuJoCo")
    sag.loglog(gains, [19.432324, 9.630191, .856447, .117528, .037867], "s:", label="Isaac 6.2 A-212")
    sag.set(title="Settled sag", xlabel="Stiffness (N/m)", ylabel="Sag (mm)")
    sag.legend()
    for label in ("Contact", "Weld"):
        lane = trace[label]
        contact.plot(lane["time_s"], lane["force_n"], label=label)
    lane = trace["Contact"]
    contact.plot(lane["time_s"], lane["balance_n"], "k:", label="Contact from momentum balance")
    contact.axvline(1, color="grey", linestyle=":", label="Retreat begins")
    contact.axhline(0, color="grey", linewidth=0.6)
    contact.set(title="Push and retreat · tick means", ylabel="Force on slider along +X (N)")
    contact.legend()
    lane = trace["Prismatic limit"]
    limit.plot(lane["time_s"][:180], [1000 * e for e in lane["tick_peak_violation_m"][:180]])
    limit.set(title="Prismatic limit under overcommand", ylabel="Tick peak violation (mm)")
    lane = trace["Mocap base and dynamic chain"]
    time = lane["time_s"][:180]
    for key, label in (("base_x_m", "X (m)"), ("base_y_m", "Y (m)"), ("yaw_rad", "Yaw (rad)")):
        hybrid.plot(time, lane[key][:180], label=label)
    hybrid.set(title="Carriage world pose on prescribed SE(2) base", ylabel="Position (m) or yaw (rad)")
    hybrid.legend()
    for gain in (1000, 10000):
        for acceleration in (2, 5):
            lane = trace[f"Held hinge K={gain} a={acceleration}"]
            hinge.plot(lane["time_s"], [1000 * x for x in lane["hinge_rad"]],
                       label=f"K={gain}, {acceleration} m/s²")
    hinge.set(title="Force-driven base · held joint", ylabel="Hinge error (mrad)")
    hinge.legend()
    for axis in axes.flat:
        if axis is not sag:
            axis.set_xlabel("Simulation time (s)")
        axis.grid(alpha=.25)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def record(path, hash_path):
    from imageio_ffmpeg import write_frames
    import mujoco
    from PIL import Image, ImageDraw

    from src.script.exp_l2_l3_articulation_realization import FPS, run

    width, height = 640, 360
    writer = write_frames(str(path), (width, height), fps=FPS, codec="libx264", quality=8,
                          macro_block_size=2, output_params=["-movflags", "+faststart"])
    writer.send(None)
    renderer = None
    try:
        with hash_path.open("w") as hashes:
            hashes.write("lane,frame,simulation_time_s,source_rgb_sha256\n")

            def lane_recorder(label):
                nonlocal renderer
                if renderer is not None:
                    renderer.close()
                    renderer = None
                camera = mujoco.MjvCamera()
                is_interface = label in ("Contact", "Weld")
                camera.lookat[:] = (0, 0, .23 if is_interface else .64)
                camera.distance = 1.15 if is_interface else 2.05
                camera.azimuth, camera.elevation = 78, -19
                if label.startswith("Held hinge"):
                    camera.lookat[:] = (1.25, 0, .5)
                    camera.distance = 2.5
                seen = set()

                def capture(step, model, data):
                    nonlocal renderer
                    if renderer is None:
                        renderer = mujoco.Renderer(model, width=width, height=height)
                    mujoco.mj_forward(model, data)
                    renderer.update_scene(data, camera=camera)
                    pixels = renderer.render()
                    digest = sha256(pixels.tobytes()).hexdigest()
                    seen.add(digest)
                    hashes.write(f"{label},{step},{step / FPS:.9f},{digest}\n")
                    if step == FPS and len(seen) < FPS // 2:
                        raise RuntimeError(f"Insufficient scene motion in {label}")
                    frame = Image.fromarray(pixels)
                    draw = ImageDraw.Draw(frame)
                    draw.rectangle((0, 0, width, 28), fill=(20, 27, 39))
                    draw.text((12, 8), f"MuJoCo | {label}", fill="white")
                    writer.send(frame.tobytes())

                return capture

            run(lane_recorder)
    finally:
        if renderer is not None:
            renderer.close()
        writer.close()


def video_proof(video, hashes, environment):
    import csv
    import subprocess

    from imageio_ffmpeg import get_ffmpeg_exe

    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,duration,nb_frames,nb_read_frames",
        "-of", "json", str(video),
    ])
    decimate = "mpdecimate=hi=0:lo=0:frac=0"
    progress = subprocess.check_output([
        get_ffmpeg_exe(), "-v", "error", "-i", str(video), "-vf", decimate,
        "-fps_mode", "vfr", "-progress", "pipe:1", "-f", "null", "-",
    ], text=True)
    retained = int(dict(line.split("=", 1) for line in progress.splitlines())["frame"])
    lanes = {}
    with hashes.open() as stream:
        for row in csv.DictReader(stream):
            lanes.setdefault(row["lane"], []).append(row["source_rgb_sha256"])
    return {
        "run_env": environment,
        "ffprobe": json.loads(probe),
        "mpdecimate_filter": decimate,
        "mpdecimate_retained_frames": retained,
        "lanes": {name: {"source_frames": len(values), "unique_source_frames": len(set(values))}
                  for name, values in lanes.items()},
        "video_sha256": sha256(video.read_bytes()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description="Plot and record the articulation realization experiment.")
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--chart", type=Path, required=True)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--hashes", type=Path, required=True)
    parser.add_argument("--proof", type=Path, required=True)
    args = parser.parse_args()
    trace = json.loads(args.trace.read_text())
    plot(trace, args.chart)
    record(args.video, args.hashes)
    proof = video_proof(args.video, args.hashes, trace["run_env"])
    args.proof.write_text(json.dumps(proof, indent=2) + "\n")


if __name__ == "__main__":
    main()
