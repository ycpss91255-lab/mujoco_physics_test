from pathlib import Path


def plot(path, runs):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = {
        "internal": "Internal PI · 60 Hz",
        "external": "External PI · 60 Hz",
        "external_step": "240 Hz physics step",
        "external_step_120": "120 Hz physics step",
        "external_timer": "240 Hz wall timer",
        "external_timer_60": "60 Hz wall timer",
    }
    figure, axes = plt.subplots(3, 1, figsize=(10, 9), layout="constrained")
    for run in runs[:2]:
        hz = run["physics_hz"]
        ticks, left, right, *_ = zip(*run["samples"])
        line, = axes[0].plot([(tick - hz) / hz for tick in ticks], left, linewidth=1.2,
                             label=labels[run["case"]])
        axes[0].plot([(tick - hz) / hz for tick in ticks], right, linewidth=.9,
                     linestyle=":", color=line.get_color())
    axes[0].axhline(10, linestyle="--", color=".35", label="10 rad/s target")
    axes[0].set(xlabel="Simulation time from step (s)", ylabel="Wheel speed (rad/s)", xlim=(-.15, 3),
                title="60 Hz effort control · left wheel solid, right wheel dotted")
    for run in runs[2:]:
        arrivals = run["arrivals"]
        for axis, clock, unit in ((axes[1], 0, 1000 / run["physics_hz"]), (axes[2], 1, 1e-6)):
            pairs = [(b[1] / 1e9, (b[clock] - a[clock]) * unit)
                     for a, b in zip(arrivals, arrivals[1:]) if b[1] < 230_000_000]
            times, intervals = zip(*pairs)
            axis.plot(times, intervals, ".-", linewidth=.8, markersize=2, label=labels[run["case"]])
    axes[1].set(ylabel="Stamp interval (ms)", title="Delivered joint states at 120 and 240 Hz physics")
    axes[2].set(ylabel="Receipt interval (ms)", xlabel="Wall time from first plotted receipt (s)")
    for axis in axes:
        axis.grid(alpha=.25)
        axis.legend(loc="upper right")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=155)
    plt.close(figure)
