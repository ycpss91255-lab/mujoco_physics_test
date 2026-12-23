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

REQUIRES_LOCAL_MODELS = True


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
CONTROLS = ("jetbot-position", "jetbot-velocity", "jetbot-effort")
SIX = (*CONTROLS, *(case + "-cg" for case in CONTROLS))
SHARED = (*CONTROLS, "franka-baseline", "franka-one-substep")
CHART = "doc/experiments/charts/assets/162-wall-time.png"


def model_path(case):
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    name = "jetbot-4.2.xml" if case in JETBOT_CASES else "franka-4.2-effort-pd/franka.xml"
    return root / "converted" / name


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
                  .encode()).hexdigest()


def replay_robot(case, mujoco, np):
    cg = case.endswith("-cg")
    case = case.removesuffix("-cg")
    started = perf_counter()
    model = mujoco.MjModel.from_xml_path(str(model_path(case)))
    load_s = perf_counter() - started
    if not model.nmesh:
        raise ValueError(f"Missing robot meshes for {case}")
    model.opt.solver = mujoco.mjtSolver.mjSOL_CG if cg else mujoco.mjtSolver.mjSOL_NEWTON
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
                planned_steps=planned_steps, warning_indices=warning), load_s


def worker(cases, launched):
    import mujoco
    import numpy as np

    from .common.experiments import RUNNERS, grade

    startup = perf_counter() - launched
    rows = {}
    for case in cases:
        started = perf_counter()
        load_s = None
        if case in MODEL_CASES or case in SIX:
            data, load_s = replay_robot(case, mujoco, np)
            checks = []
        else:
            params, measurements = RUNNERS[case]()
            checks = grade(case, params, measurements)
            data = dict(params=params, measurements=measurements, checks=checks)
        rows[case] = dict(sha256=digest(data), wall_s=perf_counter() - started,
                          law_failures=[check["id"] for check in checks if check["pass"] is False],
                          model_load_s=load_s, robot=data if load_s is not None else None)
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
                model_load_s={case: row["model_load_s"] for case, row in results.items()
                              if row["model_load_s"] is not None},
                case_wall_s={case: row["wall_s"] for case, row in results.items()},
                law_failures={case: row["law_failures"] for case, row in results.items()
                              if row["law_failures"]},
                robot={case: row["robot"] for case, row in results.items() if row["robot"] is not None})


def package_version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def paired_trace(case, gains):
    import mujoco
    import numpy as np

    started = perf_counter()
    path = str(model_path(case))
    spec = mujoco.MjSpec.from_file(path)
    if len(gains) == 2:
        child = mujoco.MjSpec.from_file(path)
        for geom in child.geoms:
            geom.contype <<= 1
            geom.conaffinity <<= 1
        spec.attach(child, prefix="peer_", frame=spec.worldbody.add_frame())
    model = spec.compile()
    model.opt.solver = mujoco.mjtSolver.mjSOL_NEWTON
    model.opt.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_AUTORESET
    jetbot = case in JETBOT_CASES
    frequency, substeps = (1000, 1) if jetbot else FRANKA_CASES[case][:2]
    model.opt.timestep = 1 / (frequency * substeps)
    data = mujoco.MjData(model)
    count = len(gains)
    q = data.qpos.reshape(count, -1)
    v = data.qvel.reshape(count, -1)
    a = data.qacc.reshape(count, -1)
    scale = np.array(gains)[:, None]
    if jetbot:
        motors = [model.actuator(name) for name in ("left_motor", "right_motor")]
        joints = [motor.trnid[0] for motor in motors]
        pos = model.jnt_qposadr[joints]
        vel = model.jnt_dofadr[joints]
        limits = model.actuator_ctrlrange[[motor.id for motor in motors]]
        mujoco.mj_step(model, data, nstep=frequency // 4)
        initial = q[:, pos].copy()
        mode, command = JETBOT_CASES[case]
        integral = np.zeros_like(initial)

        def control(tick):
            if mode == "position":
                error = initial + command * (tick + 1) / frequency - q[:, pos]
                torque = 0.05 * error - 0.02 * scale * v[:, vel]
            elif mode == "velocity":
                error = command - v[:, vel]
                candidate = integral + error / frequency
                torque = 0.02 * scale * error + 0.1 * candidate
                limited = np.clip(torque, limits[:, 0], limits[:, 1])
                integral[:] = np.where((torque - limited) * error <= 0, candidate, integral)
            else:
                torque = scale * command
            data.ctrl.reshape(count, -1)[:] = np.clip(torque, limits[:, 0], limits[:, 1])
    else:
        joints = [model.joint(f"panda_joint{i}").id for i in range(1, 8)]
        pos = model.jnt_qposadr[joints]
        vel = model.jnt_dofadr[joints]
        model.dof_armature.reshape(count, -1)[:, vel] = FRANKA_CASES[case][2]
        q[:] = model.key("initial").qpos[:q.shape[1]]
        mujoco.mj_forward(model, data)
        target = q[:, pos].copy()
        target[:, [0, 3]] = (0.5, -2.0)
        kp = np.array((20, 20, 20, 20, 2, 2, 0.5))
        kd = np.array((2, 2, 2, 2, 0.1, 0.1, 0.02))

        def control(_tick):
            force = kp * (target - q[:, pos]) - kd * scale * v[:, vel]
            data.qfrc_applied.reshape(count, -1)[:, vel] = force

    steps = 10 * frequency * substeps
    states = np.empty((count, steps, q.shape[1] + 2 * v.shape[1]))
    for step in range(steps):
        if step % substeps == 0:
            control(step // substeps)
        mujoco.mj_step(model, data)
        states[:, step] = np.concatenate((q, v, a), axis=1)
    if any(data.warning.number) or not np.isfinite(states).all():
        raise ValueError(f"Invalid shared trajectory for {case}")
    return states, perf_counter() - started


def shared_trials():
    import numpy as np

    rows = []
    for case in SHARED:
        solo = {gain: paired_trace(case, [gain]) for gain in (1, 2)}
        for gains in ([1, 1], [1, 2]):
            states, wall = paired_trace(case, gains)
            comparisons = []
            for state, gain in zip(states, gains):
                reference, duration = solo[gain]
                different = np.flatnonzero(np.any(state.view("u8") != reference[0].view("u8"), axis=1))
                comparisons.append(dict(
                    identical=not different.size, solo_wall_s=duration,
                    first_difference_step=int(different[0]+1) if different.size else None,
                    solo_sha256=sha256(reference[0].tobytes()).hexdigest(),
                    shared_sha256=sha256(state.tobytes()).hexdigest(),
                    max_abs_by_coordinate=np.max(np.abs(state-reference[0]), axis=0).tolist()))
            rows.append(dict(case=case, multipliers=gains, wall_s=wall,
                             cases_per_s=2/wall, comparisons=comparisons))
    return rows


def mjx_sag():
    missing = [name for name in ("jax", "mujoco-mjx") if package_version(name) is None]
    if missing:
        return dict(status="N/A", missing=missing)

    import math
    import mujoco
    import numpy as np

    from .common import drive, drive_runs

    stiffness, mass, target = 1000000, 10, 0.3
    factors = (0.25, 0.5, 1, 2)
    damping = [factor * drive.critical_damping(stiffness, mass) for factor in factors]
    step = drive.stable_step(stiffness, mass)
    steps = math.ceil(10 / step)
    started = perf_counter()
    solo = np.array([drive_runs._hold(stiffness, d, target, step)[1] for d in damping])
    solo_wall = perf_counter() - started

    started = perf_counter()
    import jax
    import jax.numpy as jnp
    from mujoco import mjx

    jax.config.update("jax_enable_x64", True)
    with jax.default_device(jax.devices("cpu")[0]):
        model = drive.model(f'<body pos="0 0 0.2">{drive.slide("lift", mass)}</body>',
                            drive.position("lift", stiffness, damping[0]), 10 / steps)
        data = mujoco.MjData(model)
        data.ctrl[0] = target
        base = mjx.put_model(model)
        initial = mjx.put_data(model, data)

        def simulate(d):
            lane = base.replace(actuator_biasprm=base.actuator_biasprm.at[0, 2].set(-d))

            def advance(state, _):
                state = mjx.step(lane, state)
                return state, state.qpos[0]

            return jax.lax.scan(advance, initial, None, length=steps)[1]

        batch = jax.jit(jax.vmap(simulate))
        inputs = jnp.asarray(damping)
        cold = np.asarray(batch(inputs))
        cold_wall = perf_counter() - started
        started = perf_counter()
        warm = np.asarray(batch(inputs))
        warm_wall = perf_counter() - started
        single = jax.jit(simulate)
        singles = np.stack([np.asarray(single(d)) for d in inputs])

    return dict(status="measured",
                case="A-212", damping_factors=factors, steps=steps, native_solo_wall_s=solo_wall,
                cold_wall_s=cold_wall, warm_wall_s=warm_wall, warm_cases_per_s=len(factors)/warm_wall,
                repeat_identical=cold.tobytes() == warm.tobytes(),
                mjx_solo_identical=singles.tobytes() == warm.tobytes(),
                max_mjx_solo_error_m=float(np.max(np.abs(singles - warm))),
                native_identical=solo.tobytes() == warm.tobytes(),
                max_native_error_m=float(np.max(np.abs(solo - warm))),
                native_settled_m=solo[:, -1].tolist(), settled_m=warm[:, -1].tolist())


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
    parser.add_argument("--host", required=True, choices=("local-wsl2", "core.cyc-nuc-002", "core.cyc-nuc-004"))
    parser.add_argument("--workers", type=positive, default=4)
    parser.add_argument("--repeats", type=positive, default=6)
    suite = parser.add_mutually_exclusive_group()
    suite.add_argument("--jetbot-six", action="store_true")
    suite.add_argument("--laws-only", action="store_true")
    args = parser.parse_args()
    cases = LAW_CASES if args.laws_only else (*LAW_CASES, *MODEL_CASES)
    if args.jetbot_six:
        cases = SIX
    missing = [] if args.laws_only else [case for case in SHARED if not model_path(case).is_file()]
    if missing:
        parser.error(f"needs local models under ISAAC_TEST_MODELS for {', '.join(missing)}")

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
        solo_times = {row["repeat"]: row["wall_s"] for row in trials if row["mode"] == "solo"}
        speedups = [solo_times[row["repeat"]] / row["wall_s"] for row in rows]
        summaries[mode] = dict(
            wall_range_s=[min(row["wall_s"] for row in rows), max(row["wall_s"] for row in rows)],
            paired_speedup_range=[min(speedups), max(speedups)],
            median_paired_speedup=median(speedups),
            median_wall_s=median(row["wall_s"] for row in rows),
            median_cases_per_s=median(row["cases_per_s"] for row in rows),
            median_startup_s=median(sample for row in rows for sample in row["startup_s"]),
            processes=len(rows[0]["startup_s"]),
        )
    checks = [
        {"id": "bit_identical_to_first_solo", "pass": not mismatches},
        {"id": "existing_law_checks", "pass": not any(row["law_failures"] for row in trials)},
    ]
    shared = [] if args.laws_only else shared_trials()
    mjx = mjx_sag()
    environment = dict(host=args.host, python=platform.python_version(), cpu_count=os.cpu_count(),
                       thread_limits={key: os.environ.get(key) for key in
                                      ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS")})
    if mjx["status"] == "measured":
        environment.update(mjx_backend="cpu", jax=version("jax"), mjx=version("mujoco-mjx"))
    payload = result(
        "#162", "mujoco", {"mujoco": version("mujoco"), "numpy": version("numpy")},
        "src/script/exp_batch_throughput.py",
        dict(workers=args.workers, repeats=args.repeats, cases=cases, robot_duration_s=10,
             jetbot_cases=JETBOT_CASES, franka_cases=FRANKA_CASES),
        dict(trials=trials, summaries=summaries, mismatches=mismatches,
             shared=shared, mjx=mjx),
        [], checks, environment=environment,
        artifacts={"png": [CHART.replace("wall-time", "jetbot-six") if args.jetbot_six else CHART]},
    )
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
