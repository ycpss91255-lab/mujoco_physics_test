"""Shared command-line and result handling for physics drivers."""

import argparse
from pathlib import Path
import sys

# Direct execution adds src/script to sys.path. The pinned adapter is at repo root.
_REPO_ROOT = str(Path(__file__).resolve().parents[3])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from . import coexistence, contact_runs, drive_runs, interaction, laws, model_a
from .engine_version import engine_version
from .schema import result, write

grade = laws.grade

DRIVERS = {
    "P0": "probe_velocity_semantics", "A-212": "exp_l25_sag_sweep",
    "A-227": "exp_multijoint_sag", "A-189": "exp_revolute_gain_scaling",
    "A-216": "exp_traj_tracking", "A-219": "exp_drive_limits",
    "B-215": "exp_l2_kinematic_substitution", "B-220": "exp_l2_push_dynamic",
    "B-218": "exp_l2_carry_speed_limit",
    "C-221": "exp_l2_loop_joint_boundary",
    "C-229": "exp_l2_base_carries_arm",
    "D1": "exp_l25_dynamic_interaction", "D2": "exp_l25_dynamic_interaction",
    "D1-viz": "exp_l25_dynamic_interaction",
    "#209": "exp_visual_metric_acceptance", "#94": "exp_modela_stability",
    "94-local": "exp_modela_stability",
}
_EXPERIMENTS = {
    "P0": contact_runs.probe, "A-212": drive_runs.sag, "A-227": drive_runs.serial,
    "A-189": drive_runs.gain_units, "A-216": drive_runs.tracking, "A-219": drive_runs.limits,
    "B-215": contact_runs.poses, "B-220": contact_runs.push, "B-218": contact_runs.carry,
    "C-221": coexistence.weld, "C-229": coexistence.arm,
    "D1": interaction.push, "D2": interaction.carry, "#94": model_a.run,
    "94-local": model_a.run_local,
}
DIFFERENCES = {
    "P0": ["A mocap plate gives zero solver velocity."],
    "A-212": ["At the law-test step size the explicit proportional drive reproduces mg/k across the damping sweep."],
    "A-227": ["Transient peaks are resolved at 1 ms and can differ from Isaac's 1/60 s values."],
    "A-189": ["Angular gains stay per radian when MJCF joint limits are authored in degrees."],
    "A-216": ["Isaac's overdamped, coarse-step tracking slope is a discretization regime."],
    "A-219": ["MuJoCo position constraints are soft. A tuned lane and a default lane are reported.",
              "MuJoCo has no native joint velocity limit."],
    "B-215": ["Frictional transport depends on solver velocity and geometry."],
    "B-220": ["The mocap lane moves the cube by penetration recovery."],
    "B-218": ["The pyramidal contact cone and contact softness can perturb slip near the edge.",
              "Teleport acceptance uses peak horizontal excursion before trailing-edge overhang."],
    "C-221": ["The reduced tree is exact. Equality-weld compliance is solver impedance."],
    "C-229": ["The solver sees the base acceleration via the applied generalized force."],
    "D1": ["Matched steady windows isolate cube reaction from command following."],
    "D2": ["The carry reference uses the combined slider and payload inertia."],
    "D1-viz": ["The green bar marks the commanded front face. Contact adds the steady cube reaction."],
    "#209": ["Two directional lights represent the key and ambient contribution."],
    "#94": ["The chassis is rebuilt from primitives and the pallet mass is assumed to be 15 kg."],
    "94-local": ["The converted forklift is a single velocity-bearing L2 body. Its solver mass enforces the prescribed chassis trajectory.",
                 "MuJoCo clutter has zero linear damping. Isaac uses 0.2, which affects obstacle speed and displacement."],
}


def _run(runner):
    def execute():
        params, measurements = runner()
        return {"gravity": laws.G} | params, measurements
    return execute


RUNNERS = {item: _run(runner) for item, runner in _EXPERIMENTS.items()}


def save(item, output, artifacts=None, matched=False):
    artifact_dir = output.parent / "artifacts"
    differences = DIFFERENCES[item]
    if matched:
        from tools.isaac_adapter import load_reference
        from . import isaac_matched

        params, data, artifacts = isaac_matched.run(
            item, load_reference("#94" if item == "94-local" else item), artifact_dir)
        grades = [laws.unavailable("acceptance", "Informational Isaac-matched lane")]
        differences = [isaac_matched.NOTES[item]] if item in isaac_matched.NOTES else differences
    else:
        if item in ("D1-viz", "#209"):
            from . import visual_runs

            run = visual_runs.viz if item == "D1-viz" else visual_runs.visual
            params, data, artifacts = run(artifact_dir)
            params["gravity"] = laws.G
        else:
            params, data = RUNNERS[item]()
        grades = grade("#94" if item == "94-local" else item, params, data)
    payload = result(item, "mujoco", engine_version(), f"src/script/{DRIVERS[item]}.py",
                     params, data, grades, [], differences, artifacts)
    write(output, payload)
    status = "MEASURED" if matched else "PASS" if payload["pass"] else "FAIL"
    print(f"{item} {status} {output}", flush=True)
    for entry in grades:
        if entry["pass"] is False:
            print(f"  {entry['id']}: {entry['observed']} versus {entry['predicted']} ({entry['tolerance']})")
    return matched or payload["pass"]


def main(item):
    parser = argparse.ArgumentParser(description=f"Run MuJoCo experiment {item}")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--isaac-matched", action="store_true")
    if item == "dynamic":
        parser.add_argument("--mode", choices=("push", "carry", "viz"), required=True)
    if item == "B-218":
        parser.add_argument("--video", type=Path)
    if item == "#94":
        parser.add_argument("--local-model", action="store_true")
    args = parser.parse_args()
    if item == "#94" and args.local_model:
        item = "94-local"
    if item == "dynamic":
        item = {"push": "D1", "carry": "D2", "viz": "D1-viz"}[args.mode]
    if args.isaac_matched and item in ("P0", "D1-viz"):
        parser.error(f"{item} has no committed Isaac numeric reference")
    artifacts = None
    if item == "B-218" and args.video and not args.isaac_matched:
        from .render import record
        record(args.video)
        artifacts = {"mp4": str(args.video)}
    try:
        return 0 if save(item, args.out, artifacts, matched=args.isaac_matched) else 1
    except FileNotFoundError as error:
        if item != "94-local":
            raise
        print(f"94-local SKIP {error}", flush=True)
        return 0
