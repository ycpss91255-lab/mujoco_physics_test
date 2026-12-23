"""Run the C-221 experiment on MuJoCo."""

import argparse
from pathlib import Path
import sys

from common.experiments import main

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 100
MODEL_FREE_LANES = (
    ("C-221",),
    ("C-221-artic", "--artic"),
)


def artic():
    from common.coexistence import artic as run_artic
    from common.engine_version import engine_version
    from common.schema import result, write

    parser = argparse.ArgumentParser(description="Measure the floating multibody weld.")
    parser.add_argument("--artic", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    params, measurements = run_artic()
    rows = measurements["lanes"]
    checks = [
        {"id": "stable_and_follows", "pass": all(
            row["stable"] and abs(row["follow_ratio"] - 1) < .03 for row in rows
        )},
        {"id": "rigid_internal_link", "pass": all(row["internal_give_max_m"] < 1e-10 for row in rows)},
    ]
    payload = result("C-221-artic", "mujoco", engine_version(),
                     "src/script/exp_l2_loop_joint_boundary.py", params,
                     measurements, [], checks)
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(artic() if "--artic" in sys.argv else main("C-221"))
