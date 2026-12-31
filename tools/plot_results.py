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
    linestyle: str = "-"
    marker: str | None = None
    bounds: tuple | None = None


@dataclass
class Chart:
    name: str
    xlabel: str
    ylabel: str
    series: list[Series]
    logarithmic: bool = False
    case_boundaries: tuple = ()
    log_y: bool = True
    markers: bool = False
    linthresh: float | None = None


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
    "vertical-displacement": ("Vertical displacement (m)", {"dz_m": "Actual", "predicted_dz_m": "Predicted"}),
    "vertical-velocity": ("Vertical velocity (m/s)", {"vz_mps": "Actual", "predicted_vz_mps": "Predicted"}),
}


PALLET_VARIANTS = {
    "boundingCube": "Bounding cube",
    "convexHull": "Convex hull",
    "convexDecomposition": "Convex decomposition",
}


def pallet_charts(result, isaac):
    if isaac is None or any(isaac[axis] != result[axis] for axis in ("ys", "zs")):
        raise ValueError("Pallet entry maps require an Isaac reference on the same grid")

    heights = tuple(reversed(result["zs"]))
    plots = []
    for variant in PALLET_VARIANTS:
        series = []
        for engine, data in (("Isaac / PhysX", isaac), ("MuJoCo", result)):
            rows = data["variants"][variant]["ascii_map_top_to_bottom"]
            series.append(Series(engine, heights, tuple(row.count(".") for row in reversed(rows))))
        plots.append(Chart(variant, "Height z (m)", f"Open rays out of {len(result['ys'])}", series))
    return plots


def render_pallet_grid(result, isaac, path):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.colors import ListedColormap
    from matplotlib.figure import Figure

    ys = result["ys"]
    zs = result["zs"]
    half_width = (ys[1] - ys[0]) / 2
    half_height = (zs[0] - zs[1]) / 2
    extent = (ys[0] - half_width, ys[-1] + half_width, zs[-1] - half_height, zs[0] + half_height)
    colors = ListedColormap(["#33445b", "#58c8aa"])
    figure = Figure(figsize=(11, 6), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots(2, 3, sharex=True, sharey=True)
    for axes_row, (engine, data) in zip(axes, (("Isaac / PhysX", isaac), ("MuJoCo", result))):
        for axis, (variant, label) in zip(axes_row, PALLET_VARIANTS.items()):
            rows = data["variants"][variant]["ascii_map_top_to_bottom"]
            occupancy = [[cell == "." for cell in row] for row in rows]
            axis.imshow(occupancy, extent=extent, interpolation="nearest",
                        cmap=colors, vmin=0, vmax=1, aspect="auto")
            axis.set_title(f"{label} · {sum(map(sum, occupancy))} open")
            axis.set(xticks=ys[::4], yticks=zs[::-3])
        axes_row[0].set_ylabel(f"{engine}\nz (m)")
    figure.supxlabel("Lateral position y (m) · gray = solid, green = open")
    figure.savefig(path, dpi=150)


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


def pocket_chart(result):
    samples = result["samples"]
    times = tuple(row["t_s"] for row in samples)
    labels = ("Single hull", "V-HACD (cap 8)", "V-HACD (cap 64)")
    series = [
        Series(label, times, tuple(row["probe_z_m"][index] for row in samples))
        for index, label in enumerate(labels)
    ]
    threshold = result["enter_z_threshold_m"]
    series.append(Series("Pocket entry threshold", (times[0], times[-1]), (threshold, threshold)))
    return Chart("height", "Time (s)", "Probe center height (m)", series)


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


def model_a_charts(result):
    frames = result["measurements"]["frames"]
    times = tuple(frame["t_s"] for frame in frames)
    error = Series("Chassis", times, tuple(frame["track_pos_error_m"] for frame in frames))
    displacement = [
        Series(name, times, tuple(frame["body_displacement_m"][name] for frame in frames))
        for name in frames[0]["body_displacement_m"]
    ]
    return [
        Chart("chassis-error", "Time (s)", "Position tracking error (m)", [error]),
        Chart("body-displacement", "Time (s)", "Displacement from first warmup sample (m)", displacement),
    ]


def fine_carry_charts(result, isaac):
    samples = (("step end", "points"), ("step start", "feed_forward_sensitivity"))
    for name, ylabel, group, measurements, reference_key in (
        ("tracking", "Peak carrier error (mm)", "carrier",
         (("MuJoCo archive convention", "err_max_mm"),
          ("MuJoCo same instant", "err_same_instant_max_mm")), "carrier_track_err_max_mm"),
        ("lag", "Final cargo lag (mm)", "payload",
         (("MuJoCo", "lag_mm"),), "payload_lag_mm"),
        ("slip", "Peak cargo displacement relative to carrier (mm)", "payload",
         (("MuJoCo", "peak_relative_displacement_mm"),), None),
    ):
        series = []
        for sample, field in samples:
            stable = [point for point in result["measurements"][field] if point["solver_health"] != "unstable"]
            stiffnesses = tuple(point["stiffness"] for point in stable)
            for label, key in measurements:
                series.append(Series(f"{label} {sample}", stiffnesses,
                                     tuple(point[group][key] for point in stable),
                                     "--" if field == "feed_forward_sensitivity" else "-"))
        if name == "lag":
            for sample, field in samples:
                rows = [p for p in result["measurements"]["zero_damping"][field] if p["stable"]]
                series.append(Series(f"Zero damping {sample}", tuple(p["stiffness"] for p in rows),
                                     tuple(p["payload"]["lag_mm"] for p in rows), ":"))
        if isaac is not None and reference_key is not None:
            points = isaac["points"]
            label = "Isaac archive convention" if name == "tracking" else "Isaac"
            series.append(Series(label, tuple(point["stiffness"] for point in points),
                                 tuple(point[reference_key] for point in points)))
        yield Chart(name, "Stiffness (N/m)", ylabel, series, logarithmic=True, log_y=False)


def output_cost_values(result, case):
    if case in result.get("pending", {}):
        return [float("nan")]
    if case in result.get("session_summary", {}):
        return result["session_summary"][case]["medians_ms"]
    return [run["delta_ms"] for run in result["cases"][case]]


def matched_output_chart(directory):
    archive = {
        "jsimu200": ("Joints + IMU\n200 Hz", 0.1954),
        "depth30": ("Depth 640\n30 Hz", 0.8801),
        "rgb30": ("RGB 640\n30 Hz", 1.1987),
        "rgb60": ("RGB 640\n60 Hz", 1.6699),
        "rgb1280": ("RGB 1280\n30 Hz", 5.1635),
        "lidar2d": ("2D lidar\n30 Hz", None),
        "lidar3d": ("3D lidar\n30 Hz", None),
    }
    prototype = {"jsimu200": 0.040, "depth30": 0.804, "rgb30": 0.448, "rgb1280": 0.630}
    shared_ranges = {
        "jsimu200": (-0.1598, 0.6971), "depth30": (0.5888, 1.2361),
        "rgb30": (-0.9742, 3.3077), "rgb60": (1.3930, 1.9854),
        "rgb1280": (4.5492, 5.8024),
    }
    shared_bounds = []
    references = {}
    labels, means, noise, archived = [], [], [], []
    low, high = [], []
    for key, (label, reading) in archive.items():
        path = directory / f"155-matched-{key}.json"
        if not path.exists():
            continue
        result = json.loads(path.read_text())
        cases = result["cases"]
        if "noise" not in cases:
            continue
        floor = cases.pop("noise")
        case, = cases or result["pending"]
        labels.append(label)
        values = output_cost_values(result, case)
        means.append(fmean(values))
        low.append(min(values))
        high.append(max(values))
        noise.append(fmean(abs(run["delta_ms"]) for run in floor))
        if reading is not None:
            archived.append(reading)
            shared_bounds.append(shared_ranges[key])
        if key in prototype:
            references[label] = prototype[key]
    if labels:
        return Chart("matched", "Workload and physics rate", "Extra wall time (ms/step)", [
            Series("MuJoCo ROS 2", tuple(labels), tuple(means), bounds=(tuple(low), tuple(high))),
            Series("Isaac OutputHub (shared host)", tuple(labels[:len(archived)]), tuple(archived),
                   bounds=tuple(zip(*shared_bounds))),
            Series("MuJoCo baseline |Δ|", tuple(labels), tuple(noise)),
            Series("Isaac prototype (#365)", tuple(references), tuple(references.values()), "none"),
        ], markers=True, linthresh=0.1)


def ros_output_cost_charts(result):
    cases = result["cases"]
    panels = {
        "callback-type": ("Callback type", ("joints", "odom_tf", "imu", "camera")),
        "callback-count": ("Enabled callback count", ("noise", "joints", "count_2", "count_3", "count_4")),
    }
    for panel, (xlabel, names) in panels.items():
        if not all(name in cases or name in result.get("pending", {}) for name in names):
            continue
        x = names if panel == "callback-type" else tuple(range(len(names)))
        values = [output_cost_values(result, name) for name in names]
        means = tuple(map(fmean, values))
        low = tuple(map(min, values))
        high = tuple(map(max, values))
        yield Chart(panel, xlabel, "Extra active wall time (ms/step)", [
            Series("Mean", x, means),
            Series("Minimum", x, low),
            Series("Maximum", x, high),
        ], markers=True, linthresh=0.1)


def charts(result, isaac=None):
    if result.get("item") == "94-local":
        return model_a_charts(result)
    if result.get("item") == "D2-fine":
        return list(fine_carry_charts(result, isaac))
    if result.get("item") == "pallet-entry-map":
        return pallet_charts(result, isaac)

    if result.get("item") == "103":
        return pallet_entry_charts(result, isaac)
    if result.get("item") == "155":
        return list(ros_output_cost_charts(result))

    if result.get("item") == "A-212" and "measurements" in result:
        return [sag_chart(result, isaac)]
    if result.get("item") == "150":
        return openbase_velocity_charts(result)
    if result.get("item") == "decomp-pocket":
        return [pocket_chart(result)]

    if result.get("item") == "#162":
        grouped = {}
        for row in result["measurements"]["trials"]:
            grouped.setdefault(row["mode"], []).append((row["repeat"], row["wall_s"]))
        lines = []
        for mode, samples in grouped.items():
            repeats, durations = zip(*sorted(samples))
            lines.append(Series(mode, repeats, durations))
        name = "jetbot-six" if len(result.get("params", {}).get("cases", [])) == 6 else "wall-time"
        return [Chart(name, "Trial", "Batch wall time (s)", lines)]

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


def pallet_entry_charts(result, isaac):
    params = result["params"]
    measured = result["measurements"]
    heights = tuple(params["z_m"])
    widths = tuple(params["y_m"])
    open_series = [
        Series(label, heights, tuple(row.count(".") for row in rows))
        for label, rows in (
            ("MuJoCo mesh triangles", measured["mesh_surface_entry_map_ascii"]),
            ("MuJoCo collision hull", measured["entry_map_ascii"]),
        )
    ]
    if isaac is not None:
        open_series.append(Series("Isaac collision hull", heights,
                                  tuple(row.count(".") for row in isaac["entry_map_ascii"]),
                                  linestyle="--"))
    center_row = heights.index(0.07)
    distance_series = [
        Series("Open-cell threshold", widths, (params["open_distance_m"],) * len(widths)),
        Series("MuJoCo mesh triangles", widths,
               tuple(measured["mesh_surface_distances_m"][center_row])),
        Series("MuJoCo collision hull", widths, tuple(measured["hull_distances_m"][center_row])),
    ]
    return [
        Chart("entry-cells", "Probe height z (m)", "Open cells at each height", open_series),
        Chart("entry-distance", "Probe position y (m) at z = 0.07 m",
              "First hit or maximum ray distance (m)", distance_series),
    ]


def render(plot, title, path, *, xticks=None, ylim=None):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    figure = Figure(figsize=(8, 4.5), layout="constrained")
    FigureCanvasAgg(figure)
    axis = figure.subplots()
    for line in plot.series:
        style = dict(markerfacecolor="none", markersize=9, markeredgewidth=1.6) if line.marker else {}
        artist, = axis.plot(line.x, line.y, label=line.label, linestyle=line.linestyle,
                            marker="." if plot.logarithmic or plot.markers else line.marker, **style)
        if line.bounds:
            axis.vlines(line.x, *line.bounds, color=artist.get_color(), linewidth=3,
                        alpha=0.55, label=f"{line.label.split()[0]} min–max")
    if plot.logarithmic:
        axis.set(xscale="log", yscale="log" if plot.log_y else "linear")
    for time in plot.case_boundaries:
        axis.axvline(time, color="0.45", alpha=0.35, linewidth=0.7)
    axis.set(title=title, xlabel=plot.xlabel, ylabel=plot.ylabel)
    if plot.linthresh:
        axis.set_yscale("symlog", linthresh=plot.linthresh)
        axis.yaxis.set_major_formatter("{x:g}")
        axis.set_ylabel(f"{plot.ylabel} · symlog")
    if xticks is not None:
        axis.set_xticks(xticks)
    if ylim is not None:
        axis.set_ylim(ylim)
    axis.grid(alpha=0.25)
    if plot.xlabel == "Trial":
        axis.set_xticks(sorted({x for line in plot.series for x in line.x}))
        for line in axis.lines:
            line.set_marker("o")
    if any(line.bounds for line in plot.series):
        axis.legend(loc="lower center", bbox_to_anchor=(0.5, 1.11), ncol=3, fontsize=8)
    else:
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
    stem = "162" if item == "#162" else item
    if item == "155" and args.result.stem == "155":
        matched = matched_output_chart(args.result.parent)
        if matched:
            figures.append(matched)
    title = item
    if item == "94-local":
        dt = result["params"]["dt_s"]
        title = f"Staged Model A | {dt*1000:.4g} ms step"
        if result["params"].get("lane") == "isaac-matched":
            stem += "-matched"
    elif item == "103":
        title = "Pallet entry clearance after URDF import"
    if item == "pallet-entry-map":
        render_pallet_grid(result, isaac, args.out_dir / f"{item}.png")
    for plot in figures:
        if item == "pallet-entry-map":
            title = PALLET_VARIANTS[plot.name]
        if item == "155":
            title = {
                "matched": "Jetbot output cost across seven matched workloads",
                "callback-type": "Jetbot ROS 2 cost by callback at 60 Hz",
                "callback-count": "Jetbot ROS 2 cost as callbacks accumulate at 60 Hz",
            }[plot.name]
            if result.get("pending") and plot.name != "matched":
                title += " (RGB pending)"
        path = args.out_dir / f"{stem}-{plot.name}.png"
        if plot.name == "callback-count":
            render(plot, title, path, xticks=plot.series[0].x)
        else:
            render(plot, title, path)


def openbase_velocity_charts(result):
    cases = result["measurements"]["cases"]
    duration = result["params"]["dt_s"] * result["params"]["steps_per_case"]
    points = [(index * duration + sample["t_s"], sample)
              for index, case in enumerate(cases) for sample in case["samples"]]
    times, samples = zip(*points)
    boundaries = tuple(index * duration for index in range(1, len(cases)))
    xlabel = "Sequence time (s)  |  Left, back, right, combined, fixed combined"
    wheel_lines = [
        Series(wheel.title(), times, tuple(sample["wheel_radps"][index] for sample in samples))
        for index, wheel in enumerate(result["params"]["wheel_order"])
    ]
    target = max(max(case["target_radps"]) for case in cases)
    wheel_lines.append(Series("Active target", times, (target,) * len(times), "--"))
    output = [Chart("wheel-readback", xlabel, "Rim velocity (rad/s)", wheel_lines,
                    case_boundaries=boundaries)]
    for name, indices, units in (("body-linear", (0, 1), "m/s"), ("body-yaw", (2,), "rad/s")):
        lines = [
            Series(f"{label} {('vx', 'vy', 'yaw rate')[index]}", times,
                   tuple(sample[field][index] if sample[field] is not None else None
                         for sample in samples), style)
            for index in indices
            for label, field, style in (("Measured", "body_twist", "-"),
                                        ("No-slip prediction", "wheel_predicted_twist", "--"))
        ]
        output.append(Chart(name, xlabel, f"Chassis velocity ({units})", lines,
                            case_boundaries=boundaries))
    return output


if __name__ == "__main__":
    main()
