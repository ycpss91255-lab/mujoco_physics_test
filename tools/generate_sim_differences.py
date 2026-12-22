import argparse
import importlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


PINS = {
    "isaac": "30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f",
    "gazebo": "766cc7afa38504febcd9c371c15ca61f9abb7ffb",
    "mujoco": "c973e30df5f4d86d95128ba224101f2715abbef2",
}
MUJOCO_ROS_PIN = "e2b94c33fda12235b714c6afb580c46ba312e43f"
MUJOCO_ROS_RESULT = "test/results/planar-cmd-vel.json"
MUJOCO_ROS_CHART = "doc/experiments/charts/planar-cmd-vel.svg"
MUJOCO_ROS_IDS = {
    "world_translation_position_error_m": "straight position",
    "world_translation_heading_error_rad": "straight heading",
    "body_arc_position_error_m": "arc position",
    "body_arc_heading_error_rad": "arc heading",
}
ENGINES = ("Isaac", "Gazebo", "MuJoCo")
ISAAC_HISTORY = {
    "D1-viz-6.0.1.json": "test/.l25-viz-trace.json",
}
EXTRAS = {
    "C-221-artic": ("Articulated seam at 60 Hz", "Stable follow ratio near 1, with rigid internal links."),
    "A-212-load": ("Load precision (#184)", "Droop = (10.1 kg)g/k and mean contact force = (10 kg)g, both within 2%."),
    "planar-drive": ("Planar chassis twist", "Integrate the world-frame straight and body-frame arc twists for four seconds at 60 Hz. Position error ≤ 1 cm, heading error ≤ 1 µrad."),
    "planar-cmd-vel": ("Planar chassis ROS command path", "Track the straight and arc ROS commands at 60 Hz for four seconds and apply each engine’s recorded bounds for position, heading, and its additional observables."),
}
EXTRA_NOTES = {
    "C-221-artic": "differs — Isaac 6.2.0 reports a backend kinematic-target error before measuring the seam. Gazebo's impulse lane follows at 1.0 in an informational lane without a law verdict. MuJoCo's articulated weld follows with finite seam give and rigid internal links.",
    "A-212-load": "agrees — measured droop meets the 2% law in all three engines. Isaac records nominal payload weight only, while the ports measure contact force.",
    "planar-drive": "no Isaac record — Isaac supplies a straight-command implementation, but the pinned evidence supplies no time-stamped poses or timed endpoint. Gazebo integrates the exact planar increment and the MuJoCo arc uses discrete increments (hypothesis for the observed endpoint gap).",
    "planar-cmd-vel": "no Isaac record — Isaac has no timed ROS tracking trace in the pinned evidence. Gazebo and MuJoCo pass their own ROS bounds. Gazebo measures vertical drift and MuJoCo measures linear and angular velocity errors.",
}


ASSET_CHECKS = {
    "verify_collision_import": "test/.verify-collision-import.json",
    "verify_decomp_pocket": "test/.verify-decomp-pocket.json",
    "verify_import_fidelity": "test/.verify-import-fidelity.json",
    "verify_pallet_entry_map": "test/.pallet-entry-map.json",
    "verify_real_asset_collision": "test/.verify-real-asset-collision.json",
    "verify_real_pallet_insertion": "test/.verify-real-pallet-insertion.json",
    "verify_urdf_mesh_collision_path": "test/.verify-urdf-mesh-collision.json",
}
OPENBASE_COMMANDS = ("cmd_vel_planar_move", "cmd_vel_planar_standalone", "cmd_vel_planar_standalone_l2")


COUNTERPARTS = {
    "gazebo": {
        "verify_collision_import": [("analytic-collision-import", "Recorded")],
        "verify_decomp_pocket": [("convex-pocket", "Recorded")],
        "verify_import_fidelity": [("urdf-inertial-fidelity", "Recorded")],
        "verify_pallet_entry_map": [("pallet-entry-map", "Recorded")],
        "verify_real_asset_collision": [("vendor-collision-inventory", "Partial · collider inventory")],
        "verify_urdf_mesh_collision_path": [("urdf-mesh-collision", "Recorded")],
        **{item: [("openbase-fixed-twist", "Partial · OpenBase fixed twist"),
                  ("planar-cmd-vel", "Partial · primitive chassis ROS tracking")]
           for item in OPENBASE_COMMANDS},
    },
    "mujoco": {item: [("planar-cmd-vel", "Partial · primitive chassis ROS tracking")]
               for item in OPENBASE_COMMANDS},
}


def coverage_rows(tracked):
    inventory = {
        **{item: (f"test/{item}.py", result) for item, result in ASSET_CHECKS.items()},
        "velocity_test": ("src/script/velocity_test.py", None),
        **{item: (f"src/script/{item}.py", None) for item in OPENBASE_COMMANDS},
        "warehouse_pushback": ("src/scene/warehouse_pushback.yaml", None),
    }
    rows = []
    for item, (source, result) in inventory.items():
        if result in tracked["isaac"]:
            status = link("isaac", result, "Recorded")
            if source in tracked["isaac"]:
                status += " · " + link("isaac", source, "script")
        elif source in tracked["isaac"]:
            status = link("isaac", source, "Scene only" if source.endswith(".yaml") else "Script only")
        else:
            status = "missing"
        statuses = [status]
        for engine, counterparts in COUNTERPARTS.items():
            links = []
            for name, label in counterparts.get(item, []):
                path = f"test/results/{name}.json"
                if path in tracked[engine]:
                    links.append(link(engine, path, label))
            statuses.append(" · ".join(links) or "missing")
        rows.append("| " + " | ".join([item, *statuses]) + " |")
    return rows


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def revision(engine, path):
    if engine == "mujoco" and path in (MUJOCO_ROS_RESULT, MUJOCO_ROS_CHART):
        return MUJOCO_ROS_PIN
    return PINS[engine]


def raw(root, engine, path):
    return git(root, "show", f"{revision(engine, path)}:{path}")


def link(engine, path, label):
    return f"[{label}](https://github.com/ycpss91255-lab/{engine}_physics_test/blob/{revision(engine, path)}/{path})"


def format_value(value):
    if type(value) in (int, float):
        return f"{value:.7g}"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(map(format_value, value)) + "]"
    return str(value).replace("|", r"\|").replace("\n", " ")


def gap(entries):
    numbers = [row["observed"] for row in entries if row and type(row.get("observed")) in (float, int)]
    return format_value(max(numbers) - min(numbers)) if len(numbers) >= 2 else "—"


def summarize(result):
    if result is None:
        return "N/A"
    return result.get("verdict", "PASS" if result["pass"] else "FAIL")


def cell(row):
    if row is None:
        return "missing"
    passed = row["pass"]
    marker = {True: "✓", False: "✗", None: "N/A"}[passed]
    observation = row.get("observed")
    return f"{format_value(observation) if observation is not None else '—'} {marker}"


def measurement_table(results, index=None):
    if index is None:
        index = lambda result: {row["id"]: row for row in result["laws"] + result["checks"]} if result else {}

    tables = [{re.sub(r"(?<=\d)\.0+(?=_|$)", "", key): row
               for key, row in index(result).items()} for result in results]
    lines = [
        "| Measurement | Law prediction · tolerance | Isaac | Gazebo | MuJoCo | Max − min |",
        "|---|---|---|---|---|---|",
    ]
    for key in dict.fromkeys(key for table in tables for key in table):
        entries = [table.get(key) for table in tables]
        predictions = [(engine, f"{format_value(row['predicted'])} · {format_value(row['tolerance'])}")
                       for engine, row in zip(ENGINES, entries) if row and "predicted" in row]
        unique = {prediction for _, prediction in predictions}
        prediction = "—"
        if len(unique) == 1:
            prediction = predictions[0][1]
        elif unique:
            prediction = "<br>".join(f"{engine} {value}" for engine, value in predictions)
        spread = "—" if key.startswith("sample_time ·") else gap(entries)
        values = [format_value(key), prediction, *map(cell, entries), spread]
        lines.append("| " + " | ".join(values) + " |")
    verdicts = [f"**{summarize(result)}**" for result in results]
    lines.append("| Law verdict | | " + " | ".join(verdicts) + " | |")
    return lines


def isaac_normalized(roots, comparison):
    adapter = importlib.import_module("tools.isaac_adapter")
    with tempfile.TemporaryDirectory() as directory:
        adapter.ROOT = adapter.REF = adapter.round_two.REF = Path(directory)
        (adapter.REF / "SHA").write_text(PINS["isaac"])
        results = {}
        for item, (suffix, _) in comparison.FILES.items():
            filename = f"{item.lstrip('#')}-{suffix}.json"
            source = ISAAC_HISTORY.get(filename, f"test/.reval-6.2.0/{filename}")
            data = raw(roots["isaac"], "isaac", source)
            (adapter.REF / filename).write_bytes(data)
            results[item] = (source, None)
        hierarchy = json.loads(raw(roots["isaac"], "isaac", "test/.l2-basecarry.json"))
        flattened = hierarchy["topologies"]["usd_child"]["lanes"]
        (adapter.REF / "C-229-hierarchy-6.0.1.json").write_text(json.dumps({"lanes": flattened}))
        return {item: (source, adapter.adapt(item)) for item, (source, _) in results.items()}


def read_result(roots, engine, item):
    path = f"test/results/{item.lstrip('#')}.json"
    result = json.loads(raw(roots[engine], engine, path))
    if engine == "mujoco" and item == "planar-cmd-vel":
        if result["params"]["command_source"] != "/cmd_vel":
            raise ValueError("The MuJoCo planar ROS evidence must record /cmd_vel as its command source.")
        for row in result["laws"]:
            row["id"] = MUJOCO_ROS_IDS.get(row["id"], row["id"])
    return path, result


def record(observations, passed, verdict=None, checks=()):
    result = {"laws": observations, "checks": list(checks), "pass": passed}
    if verdict:
        result["verdict"] = verdict
    return result


def extra_isaac(roots, laws):
    root = roots["isaac"]
    load_path = "test/.reval-6.2.0/184-precision-load.json"
    load = json.loads(raw(root, "isaac", load_path))
    rows = [laws.near(f"droop_{point['stiffness']:g}", point["error_mm"],
                      laws.sag_mm(load["supported_mass_kg"], point["stiffness"]), 0.02)
            for point in load["points"]]
    artic_path = "test/.reval-6.2.0/C-221-artic.json"
    artic = json.loads(raw(root, "isaac", artic_path))
    artic_rows = [laws.verdict("backend execution", "measured articulated seam", artic["error"],
                               "complete run", False)]
    return {
        "A-212-load": (load_path, record(rows, all(row["pass"] for row in rows), "PASS (droop only)")),
        "C-221-artic": (artic_path, record(artic_rows, False, "ERROR")),
        "planar-drive": ("src/script/cmd_vel_planar_standalone_l2.py", None),
    }


def articulation(result, laws):
    rows = []
    for lane in result["measurements"]["lanes"]:
        mass = lane["mass_kg"]
        rows.append(laws.near(f"follow ratio at {mass:g} kg", lane["follow_ratio"], 1, 0.001))
        rows.append({**laws.unavailable(f"static seam give at {mass:g} kg (m)", "observational"),
                     "observed": lane["static_give_max_m"]})
    report = {**result, "laws": rows + result["laws"]}
    if result["laws"] and all(row["pass"] is None for row in result["laws"]):
        report["verdict"] = "N/A (informational)"
    return report


def push_lanes(roots, isaac, gazebo, mujoco):
    path = "test/results/B-220-teleport.json"
    evidence = json.loads(raw(roots["gazebo"], "gazebo", path))
    ix = next(lane for lane in isaac["measurements"]["lanes"] if lane["recipe"] == "teleport")
    reference = ix["cube"]["displacement_m"]
    mj = next(lane for lane in mujoco["measurements"]["lanes"] if lane["recipe"] == "teleport")
    lines = [
        "### B-220 pose-only engine lanes", "",
        f"Isaac travels {reference:.7g} m. MuJoCo travels {mj['cube']['displacement_m']:.7g} m. "
        "The supplementary agreement band is ±5% of Isaac travel. The main law verdict grades velocity-bearing push separately.", "",
        "| Gazebo configuration | Step (ms) | Carrier | Gazebo travel (m) | Δ vs Isaac (m) | Δ vs MuJoCo (m) | Agreement band |",
        "|---|---:|---|---:|---:|---:|---|",
    ]
    for trial in evidence["trials"]:
        for lane in trial["lanes"]:
            distance = lane["cube_displacement_m"]
            verdict = "PASS" if abs(distance - reference) <= 0.05 * abs(reference) else "FAIL"
            values = (trial["configuration"], 1000 * trial["dt_s"], lane["carrier"], distance,
                      distance - reference, distance - mj["cube"]["displacement_m"], verdict)
            lines.append("| " + " | ".join(map(format_value, values)) + " |")
    controls = gazebo["measurements"]
    lines += ["", "| DART pose-only control | Contact-normal impulse magnitude (N·s) | Peak overlap (m) |",
              "|---|---:|---:|"]
    for lane in (next(lane for lane in controls["lanes"] if lane["recipe"] == "teleport"),
                 controls["nonstatic_teleport"]):
        values = (lane["recipe"], lane["normal_contact_impulse_Ns"], lane["max_geometric_overlap_m"])
        lines.append("| " + " | ".join(map(format_value, values)) + " |")
    return [*lines, "", link("gazebo", path, "Gazebo engine sweep JSON"), ""]


def evidence_links(engine, path, result, tracked, item):
    if path is None:
        return []
    links = [link(engine, path, f"{engine} {'JSON' if path.endswith('.json') else 'command source'}")]
    candidates = {f"doc/experiments/charts/{item.lstrip('#')}.md": "line charts"}
    if engine == "isaac" and item == "C-229":
        candidates["test/.l2-basecarry.json"] = "hierarchy JSON"
    if engine == "isaac" and item == "D2":
        candidates["test/.l25-dynamic-carry-finedt.json"] = "fine-step JSON"
    if engine == "isaac" and item == "#209":
        candidates["test/.reval-6.2.0/visual_metric_frame.png"] = "frame"
    if engine == "mujoco" and item == "planar-cmd-vel":
        links.append(link(engine, MUJOCO_ROS_CHART, "MuJoCo line chart"))
    artifacts = (result or {}).get("artifacts", {})
    candidates.update({p: "video" for p in (artifacts.get("mp4"),) if p})
    candidates.update({p: "frame" for p in artifacts.get("png", [])[:1]})
    links.extend(link(engine, p, f"{engine} {label}") for p, label in candidates.items() if p in tracked)
    return links


def render(roots):
    project = roots["gazebo"].resolve()
    if git(project, "rev-parse", "HEAD").decode().strip() != PINS["gazebo"]:
        raise ValueError("Check out the pinned Gazebo revision to load its comparison helpers.")
    git(project, "diff", "--quiet", "HEAD", "--", "tools", "src/script/common")
    sys.path[:0] = [str(project), str(project / "src/script")]
    comparison = importlib.import_module("tools.compare")
    laws = comparison.laws
    isaac = isaac_normalized(roots, comparison)
    isaac.update(extra_isaac(roots, laws))
    tracked = {engine: set(git(roots[engine], "ls-tree", "-r", "--name-only", PINS[engine]).decode().splitlines())
               for engine in PINS}
    tracked["mujoco"].update(p for p in (MUJOCO_ROS_RESULT, MUJOCO_ROS_CHART)
                             if git(roots["mujoco"], "ls-tree", MUJOCO_ROS_PIN, "--", p))
    lines = ["# Simulator differences", "", "## Evidence revisions", ""]
    lines.extend(f"- {engine} `{PINS[engine.lower()]}`" for engine in ENGINES)
    lines.append(f"- MuJoCo R14 ROS trace and tracking chart `{MUJOCO_ROS_PIN}`")
    lines += ["", "Law verdicts apply to each engine's recorded test. Agreement describes behavior across engines. "
              "Max − min is the absolute cross-engine spread for reported numeric observations in the row's units. "
              "`missing` marks an absent matching case. N/A marks an ungraded check. "
              "A dash marks an unavailable observation, prediction, or numeric spread.", ""]
    details = []
    summary = []
    for item, (name, law) in {**comparison.ITEMS, **EXTRAS}.items():
        sources = [isaac.get(item, (None, None)), *(read_result(roots, engine, item) for engine in ("gazebo", "mujoco"))]
        results = [result for _, result in sources]
        if item == "C-221-artic":
            results[1:] = [articulation(result, laws) for result in results[1:]]
        agreement = EXTRA_NOTES.get(item, laws.agreement_with_isaac(item, bool(results[1]), bool(results[2])))
        if item == "P0":
            agreement = "no Isaac record — Gazebo and MuJoCo agree on velocity-bearing travel and the teleport bound."
        if item == "B-220":
            agreement = "partial — velocity-bearing push meets the law. Static pose-only Bullet Featherstone at 1 ms agrees with Isaac and MuJoCo. DART and the 60 Hz Bullet trials differ. Hypothesis: timestep-dependent solver and contact handling."
        if item == "B-218":
            law = "Sliding: critical speed = √(2μgL), lag = v²/(2μg), with L = 1.1 m. At μ ≥ w/h classify sliding versus tipping."
            agreement = "partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. B-218 pitch: no Isaac record because the pinned carry trace omits payload orientation."
        if item == "D1":
            agreement = "partial — all push the cube and Isaac’s maximum lag exceeds the feed-forward bound at every gain. D1 steady contact window: no Isaac record because the pinned trace provides maxima without the matched free-control and steady contact samples needed to isolate back-off."
        notes = comparison.NOTES.get(item, "")
        notes = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", notes)
        details += [f"## {item} · {name}", "", law, "", f"**Agreement** {agreement}", ""]
        if notes:
            details += [notes, ""]
        aligned = comparison.align_viz_frames(results)
        details += measurement_table(aligned, None if item in EXTRAS else comparison.items_by_id)
        details += ["", " · ".join(url for (engine, (path, result)) in zip(PINS, sources)
                                  for url in evidence_links(engine, path, result, tracked[engine], item)), ""]
        if item == "B-220":
            details.extend(push_lanes(roots, *results))
        summary.append("| " + " | ".join([item, *map(summarize, results), agreement]) + " |")
    lines += ["## Roll-up", "", "| Item | Isaac | Gazebo | MuJoCo | Behavioral agreement |",
              "|---|---|---|---|---|", *summary, "",
              "## Additional Isaac experiment coverage", "",
              "Statuses describe the pinned physics repositories. Recorded means archived output exists. "
              "Script only and Scene only identify source without archived output. "
              "Partial identifies related evidence. Fixed twist bypasses ROS and wheel drives. The ROS traces use primitive chassis. Neither measures velocity_test wheel speeds.",
              "", "| Item | Isaac | Gazebo | MuJoCo |", "|---|---|---|---|",
              *coverage_rows(tracked), "", *details]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for engine in PINS:
        parser.add_argument(f"--{engine}", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.write_text(render({engine: getattr(args, engine) for engine in PINS}), encoding="utf-8")
