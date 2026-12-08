"""Canonical Isaac-matched tables for both physics reports."""

try:
    from src.script.common.laws import engine_gain, solver_health
except ModuleNotFoundError:
    from common.laws import engine_gain, solver_health


def value(number):
    if isinstance(number, bool):
        return str(number).lower()
    if isinstance(number, (int, float)):
        return f"{number:.6g}"
    if isinstance(number, list):
        return "[" + ", ".join(value(item) for item in number) + "]"
    return "—" if number is None else str(number)


def deviation(observed, reference):
    if reference == 0:
        return "0.0%" if observed == 0 else "undefined (zero reference)"
    return f"{100*(observed-reference)/abs(reference):+.1f}%"


def _quantities(data, item, diagnostics, prefix="", unhealthy=False):
    """Name repeated measurements by their input case, not their list offset."""
    if isinstance(data, dict):
        health = solver_health(data)
        if health == "unstable":
            diagnostics[prefix or "whole run"] = None
        unhealthy = unhealthy or health == "unstable"
        failed_aggregate = any(solver_health(row) == "unstable"
                               for row in data.get("points", []))
        for key, child in data.items():
            if (key.startswith(("predicted", "err_ref")) or key in
                    {"dt_s", "physics_dt", "solver_params", "damping", "stiffness", "K", "D",
                     "mass_kg", "inertia", "zeta", "contact_reaction_mm", "commanded_velocity_mps",
                     "predicted_mm", "damping_Ns_per_m", "stiffness_N_per_m", "damping_critical",
                     "K_Nm_per_rad", "config_K", "config_D", "inertia_kg_m2", "damping_factor"}):
                continue
            if failed_aggregate and key in {"droop_spread_mm", "loglog_slope"}:
                diagnostics[f"{prefix}.{key}" if prefix else key] = child
                continue
            if key == "points" and "fixed_stiffness" in data:
                child = [{"stiffness_N_per_m": data["fixed_stiffness"]} | row for row in child]
            yield from _quantities(child, item, diagnostics, f"{prefix}.{key}" if prefix else key,
                                   unhealthy)
    elif isinstance(data, list):
        labels = set()
        for i, child in enumerate(data):
            label = str(i)
            if isinstance(child, dict):
                if "commanded_velocity_mps" in child:
                    label = f'{child["mu"]:g}μ,{child["commanded_velocity_mps"]:.9g}m/s'
                    if child.get("recipe") not in (None, "velocity"):
                        label += f',{child["recipe"]}'
                elif "drive_lane" in child:
                    label = f'{child["stiffness"]:g},{child.get("reference_drive_lane", child["drive_lane"])}'
                elif "joint_kind" in child:
                    label = f'{child.get("path","drive")},{child["joint_kind"]},{child["config_K"]:g}'
                elif "mass_kg" in child:
                    label = f'{child["mass_kg"]:g}kg'
                    if child.get("mechanism"):
                        profile = child.get("profile", child.get("lane", "default"))
                        profile = {"default": "impulse", "default_ramp": "ramp"}.get(profile, profile)
                        label += f',{child["mechanism"]},{profile}'
                elif item == "D1-viz" and "k" in child:
                    label = f'{child["k"]:g},step {child["sample_id"]}'
                elif "K" in child:
                    label = f'{child["K"]:.7g},{child["accel"]:g}'
                elif "base_driver" in child:
                    label = child["base_driver"]
                elif "max_force_N" in child:
                    label = f'{child["max_force_N"]:g}N'
                elif "iterations" in child:
                    label = f'{child["iterations"]:g}'
                elif "recipe" in child:
                    label = child["recipe"]
                elif "K_Nm_per_rad" in child:
                    label = f'{child["K_Nm_per_rad"]:.9g}'
                elif "damping_factor" in child:
                    label = f'{child["damping_factor"]:g}×'
                    if "stiffness_N_per_m" in child:
                        label += f',{child["stiffness_N_per_m"]:g}'
                elif "stiffness_N_per_m" in child:
                    label = f'{child["stiffness_N_per_m"]:g}'
                elif "mu" in child:
                    label = f'{child["mu"]:g}μ'
                elif "name" in child:
                    label = child["name"]
                    if item == "B-215":
                        label = label.removesuffix("_link").removesuffix("_shape")
            if label in labels:
                raise ValueError(f"duplicate matched case {prefix}[{label}]")
            labels.add(label)
            yield from _quantities(child, item, diagnostics, f"{prefix}[{label}]", unhealthy)
    elif type(data) in (int, float):
        if unhealthy:
            diagnostics[prefix] = data
        else:
            yield prefix, data


def _matched_measurements(record, diagnostics=None):
    if not record:
        return {}
    item, data = record["item"], record["measurements"]
    if item == "A-189" and record["engine"] == "isaac":
        cases = [
            case | {key: engine_gain(case[key], case["joint_kind"])
                    for key in ("stored_K", "stored_D") if key in case}
            for case in data["cases"]
        ]
        data = data | {"cases": cases}
    if item == "D1-viz" and data.get("frame_checks"):
        frames = [frame | {"frame_mean_luminance": stats["mean_lum"]}
                  for frame, stats in zip(data["frames"], data["frame_checks"], strict=True)]
        data = data | {"frames": frames}
    return dict(_quantities(data, item, {} if diagnostics is None else diagnostics))


def _matched_table(lines, reference, local, peer, item):
    if reference is None or (local is None and not peer):
        return
    records = dict(peer)
    records["MuJoCo"] = local
    left = _matched_measurements(reference)
    diagnostics = [{} for _ in records]
    readings = [_matched_measurements(record, notes)
                for record, notes in zip(records.values(), diagnostics, strict=True)]
    keys = [key for key in left if any(key in values for values in readings)]
    if not keys and not any(diagnostics):
        return
    heading = ["Quantity", "Isaac", *(f"{label} (Δ vs Isaac)" for label in records)]
    if any(diagnostics):
        heading.append("Solver diagnostics")
    lines.extend(["### Isaac-matched measurements", "",
                  "| " + " | ".join(heading) + " |", "|" + "---|" * len(heading)])
    for key in left:
        want = left[key]
        issues = []
        for name, notes in zip(records, diagnostics, strict=True):
            if key in notes and notes[key] is not None:
                issues.append(f"{name}: unstable (raw {value(notes[key])})")
            elif any(note == "whole run" or key == note or key.startswith((note + ".", note + "["))
                     for note in notes):
                issues.append(f"{name}: unstable")
        if key not in keys and not issues:
            continue
        formatted = [f"{value(values[key])} ({deviation(values[key], want)})" if key in values else "N/A"
                     for values in readings]
        if any(diagnostics):
            formatted.append("; ".join(issues))
        lines.append(f"| {key} | {value(want)} | {' | '.join(formatted)} |")
    for name, notes in zip(records, diagnostics, strict=True):
        if notes:
            lines.append("| — | — | " + "— | " * len(records)
                         + f"{name}: unstable evidence at {', '.join(sorted(k for k, v in notes.items() if v is None)) or 'sweep aggregate'} |")
    lines.append("")
    if item in ("D1", "D2") and peer and local:
        lines.extend(["The Isaac driver requested feed-forward. Gazebo applies the requested velocity term. "
                      "The MuJoCo matched lane uses zero target velocity to model the inert feed-forward "
                      "observed in PhysX. Rows use stiffness and the matched command profile.", ""])
    if "Gazebo native spring" in records:
        lines.extend(["Gazebo native spring uses DART’s implicit spring and damper with a target-force offset. "
                      "Gazebo explicit PD computes the feedback force from the prior state.", ""])
        if item == "A-219":
            lines.extend(["The passive spring tests equilibrium droop without an actuator effort cap.", ""])
    for record in records.values():
        if record:
            lines.extend(record.get("expected_engine_differences", []))
    lines.append("")
    for name, record in records.items():
        if record:
            measurements = record["measurements"]
            if failure := measurements.get("solver_failure"):
                lines.extend([f"{name} diverged ({failure}).", ""])
            for failure in measurements.get("solver_failures", []):
                lines.extend([f"{name} diverged at k = {failure['stiffness']:g} ({failure['reason']}).", ""])
            candidates = measurements.get("points", measurements.get("revolute",
                         measurements.get("stiffness_sweep", [])))
            unstable = [value(p.get("stiffness",p.get("K",p.get("K_Nm_per_rad",p.get("stiffness_N_per_m")))))
                        for p in candidates if p.get("stable") is False]
            if unstable:
                lines.extend([f"{name} reported solver instability at gains {', '.join(unstable)}. "
                              "Those resets leave no comparable measurement.", ""])
