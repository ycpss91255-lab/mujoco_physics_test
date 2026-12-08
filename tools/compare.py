"""Regenerate the round-one Isaac–MuJoCo comparison from result records."""

import argparse
import json
from pathlib import Path
import platform
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.script.common.laws import grade
from tools.isaac_adapter import ARTIFACT, FILES, adapt

ITEMS = {
    "P0": ("Velocity semantics", "Payload travel = plate travel − v²/(2μg). Teleport travel < 5%."),
    "A-212": ("Single-joint sag", "Droop = mg/k within 2%. Log-log slope −1 ± 0.02. Damping spread ≤ 1%."),
    "A-227": ("Serial sag and coupling", "Joint sag = supported weight/k within 5%. Held joints deviate and recover."),
    "A-216": ("Trajectory tracking", "RMS within 10% of the zero-order-hold ODE reference. Decade slopes −0.5 ± 0.1."),
    "A-219": ("Drive limits", "Hold at mg/k or stall under the force cap. Position overshoot ≤ 2 mm."),
    "A-189": ("Angular gain units", "SI storage ratio = 1 ± 10⁻⁶. Effective gain = load/deflection within 1%."),
    "B-215": ("L2 pose tracking", "Position error < 1 μm and angle error < 0.0001° with contact."),
    "B-218": ("L2 carry-speed limit", "vcrit = √(2μgL), L = 1.1 m. Slip = v²/(2μg) within 10%."),
    "B-220": ("L2 push", "Plate tracking < 1 μm. Cube displacement 1.20 ± 0.02 m at 0.36–0.48 m/s."),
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
    return f"{value(observed)}{deviation} {mark}"


def _grades(result):
    if result is None:
        return {}
    item, data = result["item"], result["measurements"]
    rows = {}
    for row in grade(item, result["params"], data, result["engine"]):
        name = row["id"]
        if item == "A-212":
            name = name.removesuffix(".0")
        if item == "A-189" and name.startswith(("stored_", "bias_K_")):
            prefix, index = name.rsplit("_", 1)
            case = data["cases"][int(index)]
            name = f'{prefix}_{case["joint_kind"]}_{case["config_K"]:g}'
            if case.get("path") == "runtime_apply_path":
                name += "_runtime"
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


def report(results, hardware):
    sample = results["P0"]
    lines = [
        "# Round-one physics comparison", "",
        f'- MuJoCo {sample["engine_version"]["mujoco"]} · {sample["git_sha"]} · {sample["image"]}',
        f'- Isaac Sim 6.2.0 · {adapt("A-189")["git_sha"]} · pinned benchmark records',
        f'- MuJoCo run date {sample["timestamp_utc"][:10]} · {hardware}', "",
        "A percentage is the deviation from a scalar prediction. Δ from band is the distance outside the acceptance interval.",
        "Checks with engine-specific gains or lanes appear on separate rows.", "",
    ]
    matrix = []
    for item, (title, law) in ITEMS.items():
        local = results[item]
        reference = adapt(item) if item in FILES else None
        left, right = _grades(reference), _grades(local)
        lines.extend([f"## {item} — {title}", "", law, "",
                      "| Check | Predicted | Isaac 6.2.0 | MuJoCo 3.12 |",
                      "|---|---|---|---|"])
        for name in dict.fromkeys([*left, *right]):
            isaac, mujoco = left.get(name), right.get(name)
            a, b = [row["predicted"] if row else None for row in (isaac, mujoco)]
            prediction = value(a if b is None else b)
            if a is not None and b is not None and a != b:
                prediction = f"Isaac {value(a)} / MuJoCo {value(b)}"
            lines.append(f"| {name} | {prediction} | {observation(isaac)}{_note(item, name, isaac)}"
                         f" | {observation(mujoco)} |")
        left_status, right_status = _status(left), _status(right)
        lines.extend([f"| **Law pass** | | **{left_status}** | **{right_status}** |", ""])
        lines.extend([*local["expected_engine_differences"], ""])
        if reference:
            lines.extend([*reference["expected_engine_differences"], "",
                          f'[Isaac measurements](../test/isaac_ref/{item}-{FILES[item][0]}.json) · '
                          f'[MuJoCo measurements](../test/results/{item}.json)', ""])
        else:
            lines.extend([f"[MuJoCo measurements](../test/results/{item}.json)", ""])
        if item == "B-218":
            control = local["measurements"]["default_contact_control"]
            delta = 100*(control["lag_m"]/control["predicted_slip_m"]-1)
            lines.extend([f'Default-impedance control at μ = 1 and {control["commanded_velocity_mps"]:.3f} m/s '
                          f'gave {control["lag_m"]:.5f} m slip ({delta:+.2f}%).',
                          "", "[Carry demo](../test/results/artifacts/B-218.mp4)", ""])
        matrix.append((item, left_status, right_status))
    lines.extend(["## Roll-up", "", "| Item | Isaac 6.2.0 | MuJoCo 3.12 | Behavioral agreement |",
                  "|---|---|---|---|"])
    reasons = {"A-212": "Isaac droop and damping control deviate at high gain.",
               "A-219": "Isaac held droop and low velocity limit deviate.",
               "B-218": "High-friction slip deviates from the Coulomb prediction."}
    for item, left, right in matrix:
        if left == "N/A":
            verdict = "Only the MuJoCo velocity-semantics probe was run."
        elif left == right == "PASS":
            verdict = "Both engines satisfy their applicable checks."
        else:
            verdict = reasons[item]
        lines.append(f"| {item} | {left} | {right} | {verdict} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("test/results"))
    parser.add_argument("--out", type=Path, default=Path("doc/COMPARISON.md"))
    parser.add_argument("--hardware", default=platform.machine())
    args = parser.parse_args()
    results = {item: json.loads((args.results / f"{item}.json").read_text()) for item in ITEMS}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report(results, args.hardware))


if __name__ == "__main__":
    main()
