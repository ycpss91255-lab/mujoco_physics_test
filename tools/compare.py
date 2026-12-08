"""Regenerate the three-engine physics comparison from result records."""

import argparse
import json
from pathlib import Path
import platform
import sys
import subprocess

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.script.common.laws import solver_health, engine_gain, grade, unavailable, verdict
from tools.isaac_adapter import ARTIFACT, FILES, adapt, reference_name

ITEMS = {
    "P0": ("Velocity semantics", "Payload travel = plate travel − v²/(2μg). Teleport travel < 5%."),
    "A-212": ("Single-joint sag", "Droop = mg/k within 2%. Log-log slope −1 ± 0.02. Damping spread ≤ 1%."),
    "A-227": ("Serial sag and coupling", "Joint sag = supported weight/k within 5%. Held joints deviate and recover."),
    "A-216": ("Trajectory tracking", "RMS within 10% of the zero-order-hold ODE reference. Decade slopes −0.5 ± 0.1."),
    "A-219": ("Drive limits", "Hold at mg/k or stall under the force cap. Position overshoot ≤ 2 mm."),
    "A-189": ("Angular gain units", "SI storage ratio = 1 ± 10⁻⁶. Effective gain = load/deflection within 1%."),
    "B-215": ("L2 pose tracking", "Position error < 1 μm and angle error < 0.0001° with contact."),
    "B-218": ("L2 carry-speed limit", "vcrit = √(2μgL), L = 1.1 m. Slip = v²/(2μg) within 10%. Supported teleport displacement < 5% of plate travel."),
    "B-220": ("L2 push", "Plate tracking < 1 μm. Cube displacement 1.20 ± 0.02 m at 0.36–0.48 m/s."),
    "C-221": ("Weld give", "Tree give < 1 μm. Loop give < 1 mm and mass ratio ≤ 2. Spring give = mg/k ±5%."),
    "C-229": ("L2 base carries a jointed arm", "Jointed follow ≈ 1. Pendulum peaks match the driven ODE within 10%. Unjointed follow < 1%."),
    "D1": ("Finite-stiffness push", "Ramp lag = 2v√(m/k) ±3%. Contact back-off = (μmg+cv)/k ±15%."),
    "D2": ("Finite-stiffness delivery", "Payload lag < 1 mm. ODE carrier error within 10% and decreasing with stiffness."),
    "D1-viz": ("Push visualization", "Image thresholds, trace within 3% of steady lag, and color-segmented gap."),
    "#209": ("Visual and metric acceptance", "Inventory, poses within 2 mm, dimensions within 1 cm, frame stats and NDC."),
    "#94": ("Model A primitive analog", "Chassis track < 1 μm, lock drift < 10⁻⁶, settle < 0.05 m/s, pallet moves > 0.5 m."),
}


def value(number):
    if isinstance(number, bool):
        return str(number).lower()
    if isinstance(number, (int, float)):
        return f"{number:.6g}"
    if isinstance(number, list):
        return "[" + ", ".join(value(item) for item in number) + "]"
    return "—" if number is None else str(number)


def observation(row):
    if row is None:
        return "—"
    if row["pass"] is None:
        return f'N/A ({row["tolerance"]})'
    predicted, observed = row["predicted"], row["observed"]
    deviation = ""
    if type(observed) in (float, int):
        if type(predicted) in (float, int):
            deviation = (f" ({(observed/predicted-1)*100:+.1f}%)" if predicted
                         else f" (Δ {observed:.3g})")
        elif isinstance(predicted, list) and len(predicted) == 2:
            low, high = predicted
            deviation = f" (Δ from band {observed-min(high, max(low, observed)):+.3g})"
    elif type(predicted) in (float, int) and predicted and isinstance(observed, list):
        if all(type(bound) in (float, int) for bound in observed):
            deviation = " (" + ", ".join(f"{(bound/predicted-1)*100:+.1f}%" for bound in observed) + ")"
    mark = "✔" if row["pass"] else "✘"
    details = (f" (full travel {row['full_travel_fraction']:.2%})"
               if "full_travel_fraction" in row else "")
    return f"{value(observed)}{deviation} {mark}{details}"


def _grades(result):
    if result is None:
        return {}
    item, data = result["item"], result["measurements"]
    rows = {}
    recorded = result.get("laws", [])
    try:
        graded = recorded if item == "D1-viz" and result["engine"] == "isaac" else (
            grade(item, result["params"], data, result["engine"]))
    except (KeyError, TypeError):
        if result["engine"] != "gazebo":
            raise
        graded = recorded  # Older peer commits may use a different measurement shape.
    for row in graded:
        name = row["id"]
        if item == "A-212":
            name = name.removesuffix(".0")
        if item == "A-189" and name.startswith(("stored_", "bias_K_")):
            prefix, index = name.rsplit("_", 1)
            case = data["cases"][int(index)]
            name = f'{prefix}_{case["joint_kind"]}_{case["config_K"]:g}'
            if case.get("path") == "runtime_apply_path":
                name += "_runtime"
        if item == "C-221" and name.rsplit("_", 1)[-1].isdigit():
            prefix, index = name.rsplit("_", 1)
            lane = data["lanes"][int(index)]
            name = f'{prefix}_{lane["mechanism"]}_{lane.get("lane", "default")}_{lane["mass_kg"]:g}kg'
        rows[name] = row
    return rows


def _status(grades):
    applicable = [r["pass"] for r in grades.values() if r["pass"] is not None]
    return ("PASS" if all(applicable) else "FAIL") if applicable else "N/A"


def _note(item, name, row):
    if row and row["pass"] is False:
        if item == "A-212" or (item == "A-219" and name.startswith("hold_droop")):
            return f" · [{ARTIFACT}](experiments/REPRODUCE.md#isaac-reference-artifacts)"
    return ""


def deviation(observed, reference):
    if reference == 0:
        return "0.0%" if observed == 0 else "undefined (zero reference)"
    return f"{100*(observed-reference)/abs(reference):+.1f}%"


def _quantities(data, item, diagnostics, prefix="", unhealthy=False):
    """Name repeated measurements by their input case, not their list offset."""
    if isinstance(data, dict):
        health = solver_health(data)
        if health == "unstable":
            diagnostics.add(prefix or "whole run")
        unhealthy = unhealthy or health == "unstable" or any(
            child.get("solver_health") == "unstable" or child.get("stable") is False
            for child in data.get("points", []) if isinstance(child, dict))
        # A failed constituent invalidates numeric aggregates, but leaves other cases comparable.
        failed_aggregate = any(
            solver_health(row) == "unstable" for row in data.get("points", []))
        if not unhealthy or health == "unstable":
            failed_aggregate = False
        unhealthy = unhealthy and not failed_aggregate
        for key, child in data.items():
            if (key.startswith(("predicted", "err_ref")) or key in
                    {"dt_s", "physics_dt", "solver_params", "damping", "stiffness", "K", "D",
                     "mass_kg", "inertia", "zeta", "contact_reaction_mm", "commanded_velocity_mps",
                     "predicted_mm", "damping_Ns_per_m", "stiffness_N_per_m", "damping_critical",
                     "K_Nm_per_rad", "config_K", "config_D", "inertia_kg_m2", "damping_factor"}):
                continue
            if failed_aggregate and key != "points":
                diagnostics.add(f"{prefix}.{key}" if prefix else key)
                continue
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
                        label += f',{child["mechanism"]},{child.get("profile", child.get("lane", "default"))}' 
                elif item == "D1-viz" and "k" in child:
                    label = f'{child["k"]:g},{child["i"]}'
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
    elif not unhealthy and type(data) in (int, float):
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
    return dict(_quantities(data, item, set() if diagnostics is None else diagnostics))


def _artifact_links(lines, record, base):
    artifacts = record["artifacts"]
    files = artifacts.get("png", [])
    mp4 = artifacts.get("mp4")
    if mp4:
        files = [mp4, *files]
    if not files:
        return
    link = lambda name: base + str(name).removeprefix("test/results/")
    lines.extend([" · ".join(f'[{Path(name).name}]({link(name)})' for name in files[:2]), ""])


def _matched_table(lines, reference, local, peer, item):
    if reference is None or (local is None and not peer):
        return
    records = dict(peer)
    records["MuJoCo"] = local
    left = _matched_measurements(reference)
    diagnostics = [set() for _ in records]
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
        issues = [f"{name}: unstable" for name, notes in zip(records, diagnostics, strict=True)
                  if any(note == "whole run" or key == note or key.startswith((note + ".", note + "["))
                         for note in notes)]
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
                         + f"{name}: unstable evidence at {', '.join(sorted(notes))} |")
    lines.append("")
    if item in ("D1", "D2") and peer and local:
        lines.extend(["The Isaac driver requested feed-forward. Gazebo applies the requested velocity term. "
                      "The MuJoCo matched lane uses zero target velocity to model the inert feed-forward "
                      "observed in PhysX. Rows pair runs by stiffness.", ""])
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


def _name(item):
    return item.lstrip("#") + ".json"


def _isaac_viz(raw):
    frames, checks = [], []
    for point in sorted(raw["per_k"].values(), key=lambda row: row["stiffness"]):
        k = point["stiffness"]
        samples = point["frames"]
        nonblack = sum(sample["nonblack"] for sample in samples)
        checks.append(verdict(f"nonblack_{k:g}", 32, nonblack, "all 32 frames",
                              len(samples) == nonblack == 32))
        frames.extend(sample | {"k": k, "backoff_mm": sample["back_off_mm"]} for sample in samples)
    checks.append(unavailable("gap", "The Isaac trace has no pixel-gap measurement"))
    return dict(item="D1-viz", engine="isaac", params={}, measurements={"frames": frames}, laws=checks,
                expected_engine_differences=[f'Isaac {raw["isaac_variant"]} passes the recorded nonblack '
                                             "checks. Pixel-gap and steady-law checks are unavailable."])


def report(results, hardware, peer=None, peer_sha=None, matched=None, peer_matched=None, local_sha=None, isaac_viz=None):
    peer, matched, peer_matched = peer or {}, matched or {}, peer_matched or {}
    sample = next(iter(results.values()), None)
    peer_sample = next(iter(peer.values()), None)
    lines = [
        "# Three-engine physics comparison", "",
        f'- Isaac Sim 6.2.0 · {adapt("A-189")["git_sha"]} · pinned benchmark records',
        f'- Gazebo (dartsim) · {peer_sha or "no peer commit supplied"}'
        + (f' · {value(peer_sample["engine_version"])}' if peer_sample else ""),
        f'- MuJoCo 3.12 · {local_sha or (sample["git_sha"] if sample else "no local commit supplied")}'
        + (f' · {sample["image"]}' if sample else ""),
        f'- MuJoCo hardware {hardware}' + (f' · run date {sample["timestamp_utc"][:10]}' if sample else ""),
        "",
        "Percentages in the law tables compare observations with the prediction. Δ from band is distance outside the acceptance interval. The Isaac-matched tables use the signed difference divided by the absolute Isaac value. They are informational.",
        "",
    ]
    matrix = []
    for item, (title, law) in ITEMS.items():
        local, other = results.get(item), peer.get(item)
        reference = adapt(item) if item in FILES else isaac_viz if item == "D1-viz" else None
        grades = [_grades(record) for record in (reference, other, local)]
        lines.extend([f"## {item} — {title}", "", law, "",
                      "| Check | Predicted | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 |",
                      "|---|---|---|---|---|"])
        for name in dict.fromkeys(row for engine in grades for row in engine):
            rows = [engine.get(name) for engine in grades]
            predictions = [r["predicted"] if r else None for r in rows]
            active = [(engine, p) for engine,p in zip(("Isaac","Gazebo","MuJoCo"),predictions) if p is not None]
            prediction = value(active[0][1]) if active and all(p == active[0][1] for _,p in active) else (
                " / ".join(f"{engine} {value(p)}" for engine,p in active) or "—")
            cells = [observation(r) for r in rows]
            cells[0] += _note(item,name,rows[0])
            lines.append(f"| {name} | {prediction} | {' | '.join(cells)} |")
        statuses = [_status(rows) for rows in grades]
        lines.extend(["| **Law pass** | | " + " | ".join(f"**{status}**" for status in statuses) + " |", ""])
        for record in (reference,other,local):
            if record:
                lines.extend(record["expected_engine_differences"])
        lines.append("")
        peer_base = f"https://github.com/ycpss91255-lab/gazebo_physics_test/blob/{peer_sha}/test/results/"
        if item in FILES:
            lines.extend([f"[Isaac measurements](../test/isaac_ref/{reference_name(item)})", ""])
        elif reference and peer_sha:
            lines.extend([f"[Isaac 6.0.1 visual trace]({peer_base.removesuffix('results/')}isaac_ref/D1-viz-6.0.1.json)", ""])
        if other and peer_sha:
            lines.extend([f"[Gazebo measurements]({peer_base}{_name(item)})", ""])
            _artifact_links(lines,other,peer_base)
        if local:
            lines.extend([f"[MuJoCo measurements](../test/results/{_name(item)})", ""])
            _artifact_links(lines,local,"../test/results/")
        if item == "B-218" and other:
            _teleport_trace(lines, other)
        _matched_table(lines,reference,matched.get(item),peer_matched.get(item, {}),item)
        matrix.append((item, statuses))
    lines.extend(["## Roll-up", "", "| Item | Isaac 6.2.0 | Gazebo (dartsim) | MuJoCo 3.12 | Behavioral agreement |",
                  "|---|---|---|---|---|"])
    reasons = {
        "A-212":"Isaac high-gain sag and damping independence deviate.",
        "A-219":"Isaac held droop and low velocity limit deviate.",
        "B-218":"Isaac high-friction slip deviates. The teleport control is available from the two ports.",
        "C-229":"Carriage and acceleration scaling agree where measured. Isaac's absolute peak is unexplained.",
        "D1":"Isaac low-gain following lag deviates and contact back-off is unmeasured.",
        "D2":"Isaac high-gain runs slip and fail delivery.",
        "D1-viz":"All engines pass the recorded visual checks. Isaac has no pixel-gap measurement.",
    }
    for item, statuses in matrix:
        failed = [engine for engine, status in zip(("Isaac", "Gazebo", "MuJoCo"), statuses) if status == "FAIL"]
        if failed:
            verdict = f'{", ".join(failed)} deviates. ' + reasons.get(item, "See the failing checks above.")
        elif "N/A" in statuses:
            verdict = "Available engines pass their applicable checks. Three-engine agreement is unmeasured."
        else:
            verdict = reasons.get(item, "All engines show the law in their applicable lanes.")
        absent = ("No pinned numeric record", "No committed peer result", "No committed local result")
        rendered = [f"N/A ({reason})" if status == "N/A" else status
                    for status, reason in zip(statuses, absent)]
        lines.append(f"| {item} | {' | '.join(rendered)} | {verdict} |")
    return "\n".join(lines) + "\n"


def _teleport_trace(lines, peer):
    point = next((p for p in peer["measurements"]["teleport_control"]
                  if p["mu"] == 0.5 and p["commanded_velocity_mps"] == 0.6), None)
    if not point or "travel_history" not in point:
        return
    history = point["travel_history"]
    lines.extend(["Gazebo teleport trace, μ = 0.5 and plate speed = 0.6 m/s.", "",
                  "| Event | Time (s) | Payload Δx (m) | Payload z (m) |", "|---|---|---|---|"])
    for key, row in history.items():
        if isinstance(row, dict):
            lines.append(f'| {key.replace("_", " ")} | {row["time_s"]:.3f} | '
                         f'{row["payload_travel_m"]:+.6f} | {row["payload_z_m"]:.6f} |')
    lines.extend(["", "The plate reports zero solver speed. The cube is stationary under full support. "
                  "Once the trailing edge passes under the footprint, the cube tips and loses support. "
                  "Edge contact and the subsequent landing account for the backward excursion. The trace "
                  "shows motion has already begun before ground contact. Full-travel displacement is reported "
                  "for context and excluded from the supported-phase check. A separate no-floor run "
                  "reproduced the initial drift and −7° pitch at support loss.", "",
                  "[Gazebo control trace with and without the floor](../test/results/artifacts/gazebo-teleport-trace.json)", ""])


def _load(directory):
    records = {}
    for path in sorted(directory.glob("*.json")):
        value = json.loads(path.read_text())
        if isinstance(value, dict) and value.get("item") in ITEMS:
            records[value["item"]] = value
    return records


def _load_peer_matched(directory):
    records = {item: {"Gazebo": result} for item, result in _load(directory).items()}
    forms = {}
    for subdir, label in (("native-spring", "Gazebo native spring"), ("explicit-pd", "Gazebo explicit PD")):
        for item, result in _load(directory / subdir).items():
            forms.setdefault(item, {})[label] = result
    return records | forms


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("test/results"))
    parser.add_argument("--peer", type=Path)
    parser.add_argument("--peer-sha", help="Commit to cite. Defaults to the peer checkout HEAD.")
    parser.add_argument("--out", type=Path, default=Path("doc/COMPARISON.md"))
    parser.add_argument("--hardware", default=platform.machine())
    args = parser.parse_args()
    peer, peer_matched, peer_sha, isaac_viz = {}, {}, args.peer_sha, None
    if args.peer:
        peer = _load(args.peer)
        peer_matched = _load_peer_matched(args.peer/"isaac-matched")
        peer_viz_path = args.peer.parent / "isaac_ref" / "D1-viz-6.0.1.json"
        if peer_viz_path.is_file():
            isaac_viz = _isaac_viz(json.loads(peer_viz_path.read_text()))
        if peer_sha is None:
            peer_sha = subprocess.check_output(
                ["git", "-C", str(args.peer), "rev-parse", "HEAD"], text=True).strip()
    local_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report(_load(args.results), args.hardware, peer, peer_sha,
                               _load(args.results/"isaac-matched"), peer_matched, local_sha, isaac_viz))


if __name__ == "__main__":
    main()
