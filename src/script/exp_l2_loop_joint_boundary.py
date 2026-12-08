"""Run the C-221 experiment on MuJoCo."""

import argparse
import json
from pathlib import Path
import sys

from common.experiments import main


def artic():
    from common.coexistence import weld_trial
    from common.engine_version import engine_version
    from common.schema import result, write

    parser = argparse.ArgumentParser(description="Measure the floating multibody weld.")
    parser.add_argument("--artic", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    pinned = Path(__file__).resolve().parents[2] / "test/isaac_ref/C-221-artic.json"
    reference = json.loads(pinned.read_text())
    params = {name: reference[name] for name in (
        "warmup_steps", "motion_steps", "anchor_speed_mps", "physics_dt", "masses_kg",
    )}
    rows = [weld_trial("artic", mass, False, params["physics_dt"], reference=params)
            for mass in params["masses_kg"]]
    checks = [
        {"id": "stable_and_follows", "pass": all(
            row["stable"] and abs(row["follow_ratio"] - 1) < .03 for row in rows
        )},
        {"id": "rigid_internal_link", "pass": all(row["internal_give_max_m"] < 1e-10 for row in rows)},
    ]
    payload = result("C-221-artic", "mujoco", engine_version(),
                     "src/script/exp_l2_loop_joint_boundary.py", params,
                     {"lanes": rows, "isaac_error": reference["error"]}, [], checks)
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(artic() if "--artic" in sys.argv else main("C-221"))
