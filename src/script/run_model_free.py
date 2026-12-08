import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter


MODEL_FREE = (
    ("P0", "probe_velocity_semantics"),
    ("A-212", "exp_l25_sag_sweep"),
    ("A-227", "exp_multijoint_sag"),
    ("A-189", "exp_revolute_gain_scaling"),
    ("A-216", "exp_traj_tracking"),
    ("A-219", "exp_drive_limits"),
    ("B-215", "exp_l2_kinematic_substitution"),
    ("B-218", "exp_l2_carry_speed_limit"),
    ("B-220", "exp_l2_push_dynamic"),
    ("C-221", "exp_l2_loop_joint_boundary"),
    ("C-221-artic", "exp_l2_loop_joint_boundary", "--artic"),
    ("C-229", "exp_l2_base_carries_arm"),
    ("D1", "exp_l25_dynamic_interaction", "--mode", "push"),
    ("D2", "exp_l25_dynamic_interaction", "--mode", "carry"),
    ("D1-viz", "exp_l25_dynamic_interaction", "--mode", "viz"),
    ("#209", "exp_visual_metric_acceptance"),
    ("#94", "exp_modela_stability"),
    ("#184", "exp_drive_precision_load"),
    ("planar-drive", "exp_planar_drive"),
)

LOCAL_MODELS = ("Figure #94 original USD",)


def main():
    parser = argparse.ArgumentParser(description="Run the primitive-scene MuJoCo acceptance drivers.")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ, ISAAC_TEST_MODELS=str(out.absolute() / "unavailable-local-models"))
    skips = dict.fromkeys(LOCAL_MODELS, "needs local models")
    for item, reason in skips.items():
        print(f"{item} SKIP: {reason}", flush=True)

    results = {}
    for item, driver, *options in MODEL_FREE:
        path = out / f"{item.lstrip('#')}.json"
        path.unlink(missing_ok=True)
        start = perf_counter()
        run = subprocess.run(
            [sys.executable, f"src/script/{driver}.py", "--out", str(path), *options],
            env=env,
        )
        elapsed = round(perf_counter() - start, 3)
        payload = json.loads(path.read_text()) if path.is_file() else {}
        checks = payload.get("laws", []) + payload.get("checks", [])
        passed = run.returncode == 0 and payload.get("pass") is True
        results[item] = {"seconds": elapsed, "pass": passed, "checks": checks}
        print(f"{item} {'PASS' if passed else 'FAIL'} {elapsed:.3f}s ({len(checks)} checks)", flush=True)

    (out / "model-free-ci.json").write_text(
        json.dumps({"results": results, "skips": skips}, indent=2, allow_nan=False) + "\n",
    )
    return 0 if all(row["pass"] for row in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
