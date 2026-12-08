import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from time import perf_counter

from .common.schema import result, write


MODULE = "src.script.exp_batch_throughput"
MODES = ("solo", "packed", "parallel")
LAW_CASES = ("P0", "A-212", "A-227", "A-189", "A-216", "A-219", "B-215",
             "B-220", "B-218", "C-221", "C-229", "D1", "D2", "#94")
JETBOT_CASES = {
    "jetbot-position": ("position", 5.0),
    "jetbot-position-slow": ("position", 2.5),
    "jetbot-velocity": ("velocity", 5.0),
    "jetbot-velocity-slow": ("velocity", 2.5),
    "jetbot-effort": ("effort", 0.03),
}
FRANKA_CASES = {
    "franka-baseline": (60, 10, 0.1),
    "franka-zero-armature": (60, 10, 0.0),
    "franka-one-substep": (60, 1, 0.1),
    "franka-forty-substeps": (60, 40, 0.1),
    "franka-240-hz": (240, 10, 0.1),
}
MODEL_CASES = (*JETBOT_CASES, *FRANKA_CASES)
CHART = "doc/experiments/charts/assets/162-wall-time.png"


def model_path(case):
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    name = "jetbot-4.2.xml" if case in JETBOT_CASES else "franka-4.2-effort-pd/franka.xml"
    return root / "converted" / name


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
                  .encode()).hexdigest()


def replay_robot(case, mujoco, np):
    model = mujoco.MjModel.from_xml_path(str(model_path(case)))
    model.opt.solver = mujoco.mjtSolver.mjSOL_NEWTON
    model.opt.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_AUTORESET
    if case in JETBOT_CASES:
        frequency, substeps = 1000, 1
        motors = [model.actuator(name) for name in ("left_motor", "right_motor")]
        joint_ids = [motor.trnid[0] for motor in motors]
    else:
        frequency, substeps, armature = FRANKA_CASES[case]
        joint_ids = [model.joint(f"panda_joint{index}").id for index in range(1, 8)]
    qpos = model.jnt_qposadr[joint_ids]
    dofs = model.jnt_dofadr[joint_ids]
    if case in FRANKA_CASES:
        model.dof_armature[dofs] = armature
    model.opt.timestep = 1 / (frequency * substeps)
    data = mujoco.MjData(model)
    if case in JETBOT_CASES:
        mode, command = JETBOT_CASES[case]
        motor_ids = [motor.id for motor in motors]
        limits = model.actuator_ctrlrange[motor_ids]
        mujoco.mj_step(model, data, nstep=frequency // 4)
        initial = data.qpos[qpos].copy()
        integral = np.zeros(len(dofs))

        def control(tick):
            velocity = data.qvel[dofs]
            if mode == "position":
                torque = 0.05 * (initial + command * (tick + 1) / frequency - data.qpos[qpos]) - 0.02 * velocity
            elif mode == "velocity":
                error = command - velocity
                candidate = integral + error / frequency
                torque = 0.02 * error + 0.1 * candidate
                limited = np.clip(torque, limits[:, 0], limits[:, 1])
                integral[:] = np.where((torque - limited) * error <= 0, candidate, integral)
            else:
                torque = command
            data.ctrl[motor_ids] = np.clip(torque, limits[:, 0], limits[:, 1])
    else:
        mujoco.mj_resetDataKeyframe(model, data, model.key("initial").id)
        mujoco.mj_forward(model, data)
        target = data.qpos[qpos].copy()
        target[[0, 3]] = (0.5, -2.0)
        kp = np.array((20, 20, 20, 20, 2, 2, 0.5))
        kd = np.array((2, 2, 2, 2, 0.1, 0.1, 0.02))

        def control(_tick):
            data.qfrc_applied[dofs] = kp * (target - data.qpos[qpos]) - kd * data.qvel[dofs]

    trace = sha256()
    warning = []
    finite_steps = 0
    planned_steps = 10 * frequency * substeps
    for step in range(planned_steps):
        if step % substeps == 0:
            control(step // substeps)
        mujoco.mj_step(model, data)
        warning = [index for index, count in enumerate(data.warning.number) if count]
        state = np.concatenate((data.qpos, data.qvel, data.qacc))
        trace.update(state.astype("<f8", copy=False).tobytes())
        if warning or not np.isfinite(state).all():
            break
        finite_steps += 1
    return dict(state_sha256=trace.hexdigest(), finite_steps=finite_steps,
                planned_steps=planned_steps, warning_indices=warning)


def worker(cases, launched):
    import mujoco
    import numpy as np

    from .common.experiments import RUNNERS, grade

    startup = perf_counter() - launched
    rows = {}
    for case in cases:
        started = perf_counter()
        if case in MODEL_CASES:
            data = replay_robot(case, mujoco, np)
            checks = []
        else:
            params, measurements = RUNNERS[case]()
            checks = grade(case, params, measurements)
            data = dict(params=params, measurements=measurements, checks=checks)
        rows[case] = dict(sha256=digest(data), wall_s=perf_counter() - started,
                          law_failures=[check["id"] for check in checks if check["pass"] is False],
                          robot=data if case in MODEL_CASES else None)
    print(json.dumps(dict(startup_s=startup, cases=rows), allow_nan=False))


def run_worker(cases):
    command = [sys.executable, "-m", MODULE, "--worker"]
    completed = subprocess.run([*command, repr(perf_counter()), *cases],
                               capture_output=True, text=True)
    if completed.returncode:
        raise RuntimeError(f"Worker failed for {', '.join(cases)}: {completed.stderr.strip()}")
    return json.loads(completed.stdout)


def run_trial(mode, cases, workers):
    started = perf_counter()
    load_before = os.getloadavg()
    if mode == "solo":
        groups = [run_worker([case]) for case in cases]
    elif mode == "packed":
        groups = [run_worker(cases)]
    else:
        count = min(workers, len(cases))
        shards = [cases[index::count] for index in range(count)]
        with ThreadPoolExecutor(max_workers=count) as pool:
            groups = list(pool.map(run_worker, shards))
    wall = perf_counter() - started
    results = {case: row for group in groups for case, row in group["cases"].items()}
    return dict(mode=mode, wall_s=wall, cases_per_s=len(cases) / wall,
                load_before=load_before, startup_s=[group["startup_s"] for group in groups],
                digests={case: row["sha256"] for case, row in results.items()},
                case_wall_s={case: row["wall_s"] for case, row in results.items()},
                law_failures={case: row["law_failures"] for case, row in results.items()
                              if row["law_failures"]},
                robot={case: row["robot"] for case, row in results.items() if row["robot"] is not None})


def package_version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def main():
    if sys.argv[1:2] == ["--worker"]:
        worker(sys.argv[3:], float(sys.argv[2]))
        return
    parser = argparse.ArgumentParser(description="Compare solo, packed and parallel MuJoCo batches.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--host", required=True, choices=("core.cyc-nuc-002", "core.cyc-nuc-004"))
    parser.add_argument("--workers", type=positive, default=4)
    parser.add_argument("--repeats", type=positive, default=3)
    parser.add_argument("--laws-only", action="store_true")
    args = parser.parse_args()
    cases = LAW_CASES if args.laws_only else (*LAW_CASES, *MODEL_CASES)
    missing = [case for case in cases if case in MODEL_CASES and not model_path(case).is_file()]
    if missing:
        parser.error(f"needs local models under ISAAC_TEST_MODELS for {', '.join(missing)}")

    jax = package_version("jax")
    mjx = (dict(status="N/A", reason="JAX is absent from the benchmark Python environment")
           if jax is None else dict(status="not run", jax_version=jax))
    trials = []
    for repeat in range(args.repeats):
        offset = repeat % len(MODES)
        for mode in (*MODES[offset:], *MODES[:offset]):
            trials.append(dict(run_trial(mode, cases, args.workers), repeat=repeat + 1))
    reference = trials[0]
    mismatches = []
    for trial in trials:
        for case in cases:
            if trial["digests"][case] != reference["digests"][case]:
                mismatches.append(dict(mode=trial["mode"], repeat=trial["repeat"], case=case))
    summaries = {}
    for mode in MODES:
        rows = [row for row in trials if row["mode"] == mode]
        summaries[mode] = dict(
            median_wall_s=median(row["wall_s"] for row in rows),
            median_cases_per_s=median(row["cases_per_s"] for row in rows),
            median_startup_s=median(sample for row in rows for sample in row["startup_s"]),
            processes=len(rows[0]["startup_s"]),
        )
    checks = [
        {"id": "bit_identical_to_first_solo", "pass": not mismatches},
        {"id": "existing_law_checks", "pass": not any(row["law_failures"] for row in trials)},
    ]
    payload = result(
        "#162", "mujoco", {"mujoco": version("mujoco"), "numpy": version("numpy")},
        "src/script/exp_batch_throughput.py",
        dict(host=args.host, python=platform.python_version(), cpu_count=os.cpu_count(),
             workers=args.workers, repeats=args.repeats, cases=cases, robot_duration_s=10,
             thread_limits={key: os.environ.get(key) for key in
                            ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")},
             jetbot_cases=JETBOT_CASES, franka_cases=FRANKA_CASES),
        dict(trials=trials, summaries=summaries, mismatches=mismatches,
             mjx=mjx),
        [], checks, artifacts={"png": [CHART]},
    )
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
