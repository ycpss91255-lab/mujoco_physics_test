"""Regenerate the three-engine physics comparison from result records."""

import argparse
import json
from pathlib import Path
import platform
import sys
import subprocess

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.script.common.laws import (
    ROLLUP_HEADER, agreement_with_isaac, grade, isaac_viz_record,
)
from tools.matched_report import _matched_measurements, _matched_table, deviation, value
from tools.isaac_adapter import FILES, adapt, load_reference, reference_name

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
    graded = grade(item, result["params"], data, result["engine"])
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


def _name(item):
    return item.lstrip("#") + ".json"


def _reference(item):
    if item in FILES:
        return adapt(item)
    if item == "D1-viz":
        return isaac_viz_record(load_reference(item))
    return None


_isaac_viz = isaac_viz_record


def _push_teleport_agreement(evidence):
    trials = evidence["trials"]
    matches = [(trial, lane) for trial in trials for lane in trial["lanes"] if lane["within_5_percent"]]
    if not matches:
        return None
    trial, lane = min(matches, key=lambda match: abs(match[1]["relative_displacement_error"]))
    engine = "Bullet Featherstone" if trial["configuration"].startswith("bullet-featherstone") else "DART"
    agreement = (f"Gazebo {engine} {lane['carrier']} pose-only teleport matches Isaac displacement "
                 f"within 5% at {trial['dt_s'] * 1000:.6g} ms.")
    dart = next((entry for entry in trials if entry["configuration"] == "dart-1ms"), None)
    if dart:
        static = next(lane for lane in dart["lanes"] if lane["carrier"] == "static")
        displacement_um = static["cube_displacement_m"] * 1e6
        agreement += (f" The default DART pose-only lane moves the cube ~{displacement_um:.0f} µm "
                      "(engine/solver dependent).")
    if any(entry["configuration"].endswith("-60hz") for entry in trials) and not any(
            entry["configuration"].endswith("-60hz") for entry, _ in matches):
        agreement += " The 60 Hz trials do not agree."
    return agreement


def report(results, hardware, peer=None, peer_sha=None, matched=None, peer_matched=None,
           local_sha=None, isaac_viz=None, *, peer_push_teleport=None):
    peer, matched, peer_matched = peer or {}, matched or {}, peer_matched or {}
    sample = next(iter(results.values()), None)
    peer_sample = next(iter(peer.values()), {})
    peer_env = peer_sample.get("run_env", peer_sample.get("engine_version", {}))
    versions = {key: peer_env[key] for key in ("gz_sim", "gz_physics") if key in peer_env}
    image = sample.get("run_env", sample).get("image") if sample else None
    lines = [
        "# Three-engine physics comparison", "",
             "Simulator differences · [Isaac Sim](https://github.com/ycpss91255-lab/isaac_physics_test/blob/main/doc/SIM_DIFFERENCES.md) · [Gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/main/doc/SIM_DIFFERENCES.md) · [MuJoCo](SIM_DIFFERENCES.md)", "",
        f'- Isaac Sim 6.2.0 · {adapt("A-189")["git_sha"]} · pinned benchmark records',
        f'- Gazebo (dartsim) · {peer_sha or "no peer commit supplied"}'
        + (f' · {value(versions)}' if versions else ""),
        f'- MuJoCo 3.12 · {local_sha or (sample["git_sha"] if sample else "no local commit supplied")}'
        + (f' · {image}' if image else ""),
        f'- MuJoCo hardware {hardware}' + (f' · run date {sample["timestamp_utc"][:10]}' if sample else ""),
        "",
        "Percentages in the law tables compare observations with the prediction. Δ from band is distance outside the acceptance interval. The Isaac-matched tables use the signed difference divided by the absolute Isaac value. They are informational.",
        "",
    ]
    matrix = []
    for item, (title, law) in ITEMS.items():
        local, other = results.get(item), peer.get(item)
        reference = isaac_viz if item == "D1-viz" and isaac_viz else _reference(item)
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
        elif reference:
            lines.extend(["[Isaac 6.0.1 visual trace](../test/isaac_ref/D1-viz-6.0.1.json)", ""])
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
    lines.extend(["## Roll-up", "", ROLLUP_HEADER, "|---|---|---|---|---|"])
    for item, statuses in matrix:
        agreement = agreement_with_isaac(item, item in peer, item in results)
        if item == "B-220" and peer_push_teleport is not None:
            agreement = _push_teleport_agreement(peer_push_teleport) or agreement
        lines.append(f"| {item} | {' | '.join(statuses)} | {agreement} |")
    return "\n".join(lines) + "\n"


def _teleport_trace(lines, peer):
    point = next((p for p in peer["measurements"]["teleport_control"]
                  if p["mu"] == 0.5 and p["commanded_velocity_mps"] == 0.6), None)
    if not point or "travel_history" not in point:
        return
    history = point["travel_history"]
    lines.extend(["Gazebo teleport trace, μ = 0.5 and plate speed = 0.6 m/s.", "",
                  "| Event | Time since motion start (s) | Payload Δx (m) | Payload z (m) |", "|---|---|---|---|"])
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
    parser.add_argument("--matched-json", action="store_true",
                        help="Print canonical matched Markdown fragments keyed by item as JSON.")
    args = parser.parse_args()
    peer, peer_matched, peer_sha, isaac_viz = {}, {}, args.peer_sha, None
    if args.matched_json:
        local = _load(args.results / "isaac-matched")
        peer = _load_peer_matched(args.peer / "isaac-matched") if args.peer else {}
        fragments = {}
        for item in ITEMS:
            lines = []
            _matched_table(lines, _reference(item), local.get(item), peer.get(item, {}), item)
            fragments[item] = lines
        print(json.dumps(fragments))
        return
    peer_push_teleport = None
    if args.peer:
        attempts = args.peer / "B-220-teleport.json"
        peer_push_teleport = json.loads(attempts.read_text())
        peer = _load(args.peer)
        peer_matched = _load_peer_matched(args.peer/"isaac-matched")
        if peer_sha is None:
            peer_sha = subprocess.check_output(
                ["git", "-C", str(args.peer), "rev-parse", "HEAD"], text=True).strip()
    local_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report(_load(args.results), args.hardware, peer, peer_sha,
                               _load(args.results/"isaac-matched"), peer_matched, local_sha, isaac_viz,
                               peer_push_teleport=peer_push_teleport))


if __name__ == "__main__":
    main()
