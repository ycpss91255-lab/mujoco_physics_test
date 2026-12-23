import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

from tools import record_law_videos as video


def replay_case():
    case = video.Case(6, 1, 8, "Push at 10 million N/m | no feed-forward", (1.1, 0, .35), 3.6)
    metrics = {key: path.replace("points.0.", "points.3.") for key, path in video.METRICS["D1"].items()}
    return case, metrics


def replay(out):
    from OpenGL import GL

    encode = video.encoder

    @contextmanager
    def hashed_encoder(path, size):
        with encode(path, size) as emit, out.with_suffix(".sha256").open("w") as hashes:
            def append(frame):
                if not hashes.tell():
                    print(GL.glGetString(GL.GL_RENDERER).decode())
                print(sha256(frame).hexdigest(), file=hashes)
                emit(frame)
            yield append

    case, metrics = replay_case()
    with patch.object(video, "encoder", hashed_encoder), patch.dict(video.METRICS, D1=metrics):
        video.record("D1", out, Path("test/results"), cases=(case,))
    print(sha256(out.read_bytes()).hexdigest())


def select(rows, k, condim=3, scale=1, tau=.004, lane="noFF"):
    return next(row for row in rows if row["stiffness"] == k
                and row["drive_lane"] == lane and row["plate_contact"]["condim"] == condim
                and row["plate_contact"]["dt_scale"] == scale
                and row["plate_contact"]["solref"] == [tau, 1]
                and row["plate_contact"]["solimp"] == [.99, .9999, .001])


def excess(row):
    cube = row["cube"]
    return 100 * (cube["contact_backoff_mm"] / cube["predicted_backoff_mm"] - 1)


def chart(rows, out):
    import matplotlib.pyplot as plt

    ks = [10_000, 100_000, 1_000_000, 10_000_000]

    def series(condim=3, scale=1, tau=.004):
        return [select(rows, k, condim, scale, tau) for k in ks]


    baseline = series()
    control = series(condim=1)
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.6), layout="constrained")
    fig.suptitle("D1  |  Why soft plate contact increases push back-off", fontsize=16, fontweight="bold")
    a, b, c, d = axes.flat

    def annotate_axis(axis, title, ylabel):
        axis.set_title(title, loc="left", fontsize=11, fontweight="bold")
        axis.set_ylabel(ylabel)
        axis.grid(alpha=.2)
        axis.spines[["top", "right"]].set_visible(False)

    for axis in (a, c, d):
        axis.set_xscale("log")
        axis.set_xticks(ks, [f"$10^{i}$" for i in range(4, 8)])
        axis.set_xlabel("Servo stiffness (N/m)")

    for points, label, color in [(baseline, "Frictional plate", "#2359a0"), (control, "Frictionless plate", "#db7423")]:
        a.plot(ks, [excess(r) for r in points], "o-", color=color, label=label)
        paired = [100 * (np.array(r["cube"]["window_means_mm"]) / r["cube"]["predicted_backoff_mm"] - 1)
                  for r in points]
        a.fill_between(ks, [min(r) for r in paired], [max(r) for r in paired], color=color, alpha=.15)
    a.axhline(15, color="0.45", linestyle=":", label="15% relative target")
    annotate_axis(a, "Plate-friction intervention", "Signed back-off residual (%)")
    a.legend(frameon=False, fontsize=9)

    for scale, label, color in [(1, "Baseline timestep", "#2359a0"), (.5, "Half timestep", "#2e927f")]:
        taus = [.002, .004, .008]
        b.plot(np.array(taus) * 1000, [excess(select(rows, ks[-1], scale=scale, tau=tau)) for tau in taus],
               "o-", color=color, label=label)
    b.scatter(4, excess(select(rows, ks[-1], scale=.25)), marker="s", color="#8b42a4", label="Quarter timestep")
    b.set_xticks([2, 4, 8])
    b.set_xlabel("Plate solref time constant (ms)")
    annotate_axis(b, "Time constant and timestep at 10⁷ N/m", "Signed back-off residual (%)")
    b.legend(frameon=False, fontsize=9)

    for points, label, color in [(baseline, "Frictional", "#2359a0"), (control, "Frictionless", "#db7423")]:
        force = [row["force_balance"] for row in points]
        c.plot(ks, [f["servo_backoff_force_N"] for f in force], "o-", color=color, label=label)
        c.plot(ks, [f["floor_drag_plus_damping_N"] for f in force], "x", color="black", markersize=8)
    c.plot([], [], "kx", label="Measured floor drag + damping")
    c.axhline(4.985, color="0.45", linestyle=":", label="Weight-only prediction")
    annotate_axis(c, "Force balance over 3–5 s", "Horizontal force (N)")
    c.legend(frameon=False, fontsize=8)

    f = [r["force_balance"] for r in baseline]
    d.plot(ks, [1000 * x["cube_contact_vertical_speed_mean_mps"] for x in f],
           "o-", color="#2e927f")
    d.axhline(0, color="0.5", linestyle=":")
    d.set_ylim(-3, 12.5)
    annotate_axis(d, "Vertical motion at the plate contact (3–5 s)", "Mean cube contact-point speed (mm/s)")
    right = d.twinx()
    right.plot(ks, [-x["plate_on_cube_xyz_N"][2] for x in f], "s--", color="#8b42a4")
    right.set_ylabel("Downward plate force (N)", color="#8b42a4")
    right.spines["top"].set_visible(False)
    d.tick_params(axis="y", labelcolor="#2e927f")
    right.tick_params(axis="y", labelcolor="#8b42a4")
    fig.savefig(out, dpi=165)


def contact_charts(points, directory):
    import matplotlib.pyplot as plt

    for lane in ("noFF", "FF"):
        rows = [p for p in points if p["drive_lane"] == lane]
        fig, axes = plt.subplots(len(rows), 3, figsize=(15, 10), sharex=True, layout="constrained")
        mode = "With" if lane == "FF" else "Without"
        fig.suptitle(f"D1   /   {mode} velocity feed-forward     •     Shading marks the steady mean window",
                     fontsize=17)
        for point, (lag, backoff, force) in zip(rows, axes):
            series = point["contact_series"]
            t = series["sim_time_s"]
            for ax in lag, backoff, force:
                ax.axvspan(*series["steady_window_s"], color="#e2efe4")
                ax.grid(axis="y", alpha=.25)
                ax.spines[["right", "top"]].set_visible(False)
                ax.ticklabel_format(axis="y", useOffset=False)
            lag.set_ylabel(f"{point['stiffness']:,} N/m", weight="bold")
            lag.plot(t, series["cube_lag_mm"], color="#155490", label="Loaded")
            lag.plot(t, series["control_lag_mm"], color="#bf4920", label="Control")
            lag.axhline(series["predicted_lag_mm"], color="#222", ls=":", label="Predicted control")
            delta = np.subtract(series["cube_lag_mm"], series["control_lag_mm"])
            backoff.plot(t, 1000 * delta, color="#155490", label="Loaded − control")
            backoff.axhline(1000 * series["predicted_backoff_mm"], color="#bf4920", ls="--",
                            label="Predicted")
            force.plot(t, series["contact_normal_force_N"], color="#00746d", lw=1)
        titles = ("Plate lag (mm)", "Paired back-off (µm)", "Plate–cube normal force (N)")
        for ax, title in zip(axes[0], titles):
            ax.set_title(title, weight="bold")
        for ax in axes[0, :2]:
            ax.legend(fontsize=8, loc="upper right")
        for ax in axes[-1]:
            ax.set_xlabel("Simulation time (s)")
        fig.savefig(directory / f"D1-contact-{lane}.png", dpi=145)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    if args.video:
        replay(args.video)
    else:
        data = json.loads(Path("test/results/D1.json").read_text())["measurements"]
        investigation = data["backoff_investigation"]
        contact_charts(data["points"], Path(investigation["chart"]).parent)
        chart(investigation["sweep"], investigation["chart"])


if __name__ == "__main__":
    main()
