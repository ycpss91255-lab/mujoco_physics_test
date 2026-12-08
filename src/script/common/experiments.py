"""Shared command-line and result handling for round-one drivers."""

import argparse
from pathlib import Path

from . import contact_runs, drive_runs, laws
from .engine_version import engine_version
from .schema import result, write

grade = laws.grade

DRIVERS = {
    "P0": "probe_velocity_semantics", "A-212": "exp_l25_sag_sweep",
    "A-227": "exp_multijoint_sag", "A-189": "exp_revolute_gain_scaling",
    "A-216": "exp_traj_tracking", "A-219": "exp_drive_limits",
    "B-215": "exp_l2_kinematic_substitution", "B-220": "exp_l2_push_dynamic",
    "B-218": "exp_l2_carry_speed_limit",
}
_EXPERIMENTS = {
    "P0": contact_runs.probe, "A-212": drive_runs.sag, "A-227": drive_runs.serial,
    "A-189": drive_runs.gain_units, "A-216": drive_runs.tracking, "A-219": drive_runs.limits,
    "B-215": contact_runs.poses, "B-220": contact_runs.push, "B-218": contact_runs.carry,
}
DIFFERENCES = {
    "P0": ["A mocap plate gives zero solver velocity."],
    "A-212": ["The explicit proportional drive reproduces mg/k under each damping factor."],
    "A-227": ["Transient peaks are resolved at 1 ms and can differ from Isaac's 1/60 s values."],
    "A-189": ["Angular gains stay per radian when MJCF joint limits are authored in degrees."],
    "A-216": ["Isaac's overdamped, coarse-step tracking slope is a discretization regime."],
    "A-219": ["MuJoCo position constraints are soft. A tuned lane and a default lane are reported.",
              "MuJoCo has no native joint velocity limit."],
    "B-215": ["Frictional transport depends on solver velocity and geometry."],
    "B-220": ["The mocap lane moves the cube by penetration recovery."],
    "B-218": ["The pyramidal contact cone and contact softness can perturb slip near the edge."],
}


def _run(runner):
    def execute():
        params, measurements = runner()
        return {"gravity": laws.G} | params, measurements
    return execute


RUNNERS = {item: _run(runner) for item, runner in _EXPERIMENTS.items()}


def save(item, output, artifacts=None):
    params, data = RUNNERS[item]()
    grades = grade(item, params, data)
    payload = result(item, "mujoco", engine_version(), f"src/script/{DRIVERS[item]}.py",
                     params, data, grades, [], DIFFERENCES[item], artifacts)
    write(output, payload)
    print(f"{item} {'PASS' if payload['pass'] else 'FAIL'} {output}", flush=True)
    for entry in grades:
        if entry["pass"] is False:
            print(f"  {entry['id']}: {entry['observed']} versus {entry['predicted']} ({entry['tolerance']})")
    return payload["pass"]


def main(item):
    parser = argparse.ArgumentParser(description=f"Run MuJoCo experiment {item}")
    parser.add_argument("--out", type=Path, required=True)
    if item == "B-218":
        parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    artifacts = None
    if item == "B-218" and args.video:
        from .render import record
        record(args.video)
        artifacts = {"mp4": str(args.video)}
    return 0 if save(item, args.out, artifacts) else 1
