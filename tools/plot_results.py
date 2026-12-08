import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean


@dataclass
class Series:
    label: str
    x: tuple
    y: tuple


@dataclass
class Chart:
    name: str
    xlabel: str
    ylabel: str
    series: list[Series]
    logarithmic: bool = False


PANELS = {
    "joint-angle": ("Joint angle (rad)", {"command_rad": "Command", "actual_rad": "Actual"}),
    "joint-position": ("Joint position (m)", {"command_m": "Command", "actual_m": "Actual"}),
    "joint-error": ("Tracking error (rad)", {"error_rad": "Command − actual"}),
    "position": ("Position (m)", {"cmd_x_m": "Command x", "actual_x_m": "Actual x",
                                   "cmd_y_m": "Command y", "actual_y_m": "Actual y"}),
    "heading": ("Heading (rad)", {"cmd_yaw_rad": "Command", "yaw_rad": "Actual"}),
    "linear-velocity": ("Linear velocity (m/s)", {"cmd_vx_mps": "Command x", "vx_mps": "Actual x",
                                                 "cmd_vy_mps": "Command y", "vy_mps": "Actual y"}),
    "angular-velocity": ("Angular velocity (rad/s)", {"cmd_wz_radps": "Command", "wz_radps": "Actual"}),
    "position-error": ("Tracking error (mm)", {"backoff_mm": "Command − actual"}),
    "displacement": ("Displacement (m)", {"cube_x_m": "Cube", "payload_x_m": "Payload"}),
    "object-speed": ("Speed (m/s)", {"cube_speed_mps": "Cube", "payload_speed_mps": "Payload"}),
}


def sag_chart(result, isaac):
    def measured(label, rows, key):
        points = sorted((row[key], row["droop_mm"]) for row in rows if row["droop_mm"] > 0)
        return Series(label, tuple(x for x, _ in points), tuple(y for _, y in points))

    rows = result["measurements"]["points"]
    stiffness_key = next(key for key in ("stiffness", "stiffness_N_per_m", "k") if key in rows[0])
    actual = measured("MuJoCo", rows, stiffness_key)
    series = [actual]
    if isaac is not None:
        series.append(measured("Isaac", isaac["points"], "stiffness"))
    params = result["params"]
    load_mn = 1000 * params["gravity"] * params["mass_kg"]
    series.append(Series("mg/k", actual.x, tuple(load_mn / k for k in actual.x)))
    return Chart("droop", "Stiffness (N/m)", "Droop (mm)", series, logarithmic=True)


def trace_groups(result, label):
    rows = result.get("samples", result.get("measurements", {}).get("frames", []))
    grouped = {}
    for row in rows:
        if "t_s" not in row:
            continue
        case = row.get("case", row.get("k"))
        name = label if case is None else f"{label} ({case})"
        grouped.setdefault(name, []).append(row)
    for name, samples in grouped.items():
        yield name, sorted(samples, key=lambda row: row["t_s"])


def trace_value(row, key):
    if key == "error_rad" and key not in row and {"command_rad", "actual_rad"} <= row.keys():
        return row["command_rad"] - row["actual_rad"]
    return row.get(key)


def ros_output_cost_charts(result):
    cases = result["cases"]
    panels = {
        "callback-type": ("Callback type", ("joints", "odom_tf", "imu", "camera")),
        "callback-count": ("Enabled callback count", ("noise", "joints", "count_2", "count_3", "count_4")),
    }
    for panel, (xlabel, names) in panels.items():
        if not all(name in cases for name in names):
            continue
        x = names if panel == "callback-type" else tuple(range(len(names)))
        means = tuple(fmean(run["delta_ms"] for run in cases[name]) for name in names)
        low = tuple(min(run["delta_ms"] for run in cases[name]) for name in names)
        high = tuple(max(run["delta_ms"] for run in cases[name]) for name in names)
        yield Chart(panel, xlabel, "Extra active wall time (ms/step)", [
            Series("Mean", x, means),
            Series("Minimum", x, low),
            Series("Maximum", x, high),
        ])


def charts(result, isaac=None):
    if result.get("item") == "155":
        return list(ros_output_cost_charts(result))

    if result.get("item") == "A-212" and "measurements" in result:
        return [sag_chart(result, isaac)]

    groups = list(trace_groups(result, "MuJoCo"))
    if isaac is not None:
        groups.extend(trace_groups(isaac, "Isaac"))

    output = []
    for name, (ylabel, fields) in PANELS.items():
        series = []
        for label, rows in groups:
            times = tuple(row["t_s"] for row in rows)
            for key, quantity in fields.items():
                values = tuple(trace_value(row, key) for row in rows)
                if any(value is not None for value in values):
                    series.append(Series(f"{label} {quantity}", times, values))
        if series:
            output.append(Chart(name, "Time (s)", ylabel, series))
    if not output:
        raise ValueError("No supported time series in the result")
    return output


def render(plot, title, path):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figure = Figure(figsize=(8, 4.5), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    for line in plot.series:
        axis.plot(line.x, line.y, label=line.label, marker="." if plot.logarithmic else None)
    if plot.logarithmic:
        axis.set(xscale="log", yscale="log")
    axis.set(title=title, xlabel=plot.xlabel, ylabel=plot.ylabel)
    axis.grid(alpha=0.25)
    axis.legend()
    figure.savefig(path, dpi=150)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Plot physics results as PNG line charts.")
    parser.add_argument("result", type=Path)
    parser.add_argument("--isaac", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    result = json.loads(args.result.read_text())
    isaac = json.loads(args.isaac.read_text()) if args.isaac else None
    item = result.get("item", args.result.stem)
    try:
        figures = charts(result, isaac)
    except ValueError as error:
        parser.error(str(error))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for plot in figures:
        render(plot, item, args.out_dir / f"{item}-{plot.name}.png")


if __name__ == "__main__":
    main()
