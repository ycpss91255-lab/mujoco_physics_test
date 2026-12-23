import argparse
import hashlib
import math
import os
from pathlib import Path


if __package__:
    from .common.schema import result, write
else:
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = True


SOURCE_SHA256 = "74036911680682c6d698cc0a46f8913403ee9a0cd2071f1379b9b50a0c980110"
SOLVERS = ("Newton", "PGS", "CG")
DURATION = 10
INITIAL_HINGE_RAD = 0.2


def model_paths():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    source = root / "upstream/newton/cartpole_mjc.usda"
    converted = root / "tmp/mujoco_physics_test-105/cartpole_mjc.xml"
    if not source.is_file() or not converted.is_file():
        raise FileNotFoundError("needs local models: upstream/newton/cartpole_mjc.usda and tmp/mujoco_physics_test-105/cartpole_mjc.xml")
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("cartpole USDA SHA-256 does not match the Isaac pin")
    return converted


def sweep(model, solver):
    import mujoco

    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    data = mujoco.MjData(model)
    hinge = data.joint("hinge")
    slider = data.joint("slider")
    hinge.qpos[0] = INITIAL_HINGE_RAD
    mujoco.mj_forward(model, data)
    initial = float(hinge.qpos[0])
    trajectory = [[0, initial, float(slider.qpos[0])]]
    max_travel = 0.0
    nonfinite = 0
    steps = round(DURATION / model.opt.timestep)
    for _ in range(steps):
        mujoco.mj_step(model, data)
        finite = all(map(math.isfinite, data.qpos)) and all(map(math.isfinite, data.qvel))
        if not finite:
            nonfinite += 1
            trajectory.append([data.time, None, None])
            continue
        angle = float(hinge.qpos[0])
        max_travel = max(max_travel, abs(angle - initial))
        trajectory.append([data.time, angle, float(slider.qpos[0])])
    return {
        "solver": solver,
        "physics_steps": steps,
        "simulation_seconds": data.time,
        "samples": steps,
        "nonfinite_samples": nonfinite,
        "max_hinge_travel_rad": max_travel,
        "trajectory": trajectory,
    }


def run():
    converted = model_paths()
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(converted))
    if model.opt.timestep != 0.01:
        raise ValueError("converted cartpole must preserve the USDA timestep of 0.01 s")
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_AUTORESET
    params = {
        "source_sha256": SOURCE_SHA256,
        "converted_sha256": hashlib.sha256(converted.read_bytes()).hexdigest(),
        "timestep_seconds": model.opt.timestep,
        "initial_hinge_rad": INITIAL_HINGE_RAD,
        "duration_seconds": DURATION,
    }
    runs = [sweep(model, solver) for solver in SOLVERS]
    measurements = {
        "trajectory_columns": ["simulation_seconds", "hinge_rad", "slider_m"],
        "runs": runs,
    }
    checks = [
        {
            "id": row["solver"],
            "pass": math.isclose(row["simulation_seconds"], DURATION)
            and row["nonfinite_samples"] == 0
            and row["max_hinge_travel_rad"] > 0.01,
        }
        for row in runs
    ]
    return result("#105", "mujoco", {"mujoco": mujoco.__version__},
                  "src/script/exp_cartpole_solvers.py", params, measurements, [], checks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = run()
    except (FileNotFoundError, ValueError) as exc:
        parser.error(str(exc))
    write(args.out, result)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
