import argparse
from contextlib import ExitStack
from hashlib import sha256
from itertools import product
import math
import os
from pathlib import Path
import statistics

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

FPS = 60
RADIUS = 0.033
TRACK = 0.160
ROUTES = ("straight", "square")
SOLVERS = ("Newton", "PGS", "CG")
DAMPING = (1, 10, 174.5)
SUBSTEPS = (1, 2, 5, 10)
REPEATS = 3
SIZE = (768, 432)
BASELINE = ("Newton", 1, 10)
JOINTS = ("wheel_left_joint", "wheel_right_joint")


def schedule(route):
    straight_ticks = round(FPS / (5 * RADIUS))
    speed = FPS / (RADIUS * straight_ticks)
    straight = ((straight_ticks, speed, speed),)
    if route == "straight":
        return straight
    if route != "square":
        raise ValueError(f"Unknown route: {route}")
    turn_ticks = round(FPS * math.pi / 2)
    turn_speed = (math.pi / 2) * TRACK * FPS / (2 * RADIUS * turn_ticks)
    return (straight + ((turn_ticks, -turn_speed, turn_speed),)) * 12


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", Path.home() / "isaac_test_models"))
    path = root / "converted" / "tb3-open-loop" / "sphere.xml"
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def yaw(quat):
    w, x, y, z = quat
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def trial(path, solver, damping, substeps, route, capture=None):
    import mujoco
    import numpy as np

    model = mujoco.MjModel.from_xml_path(str(path))
    model.opt.timestep = 1 / (FPS * substeps)
    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    model.opt.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    model.opt.iterations = 100
    data = mujoco.MjData(model)
    actuators = [model.actuator(name).id for name in JOINTS]
    dofs = [model.jnt_dofadr[model.joint(name).id] for name in JOINTS]
    gain = math.degrees(damping)
    model.actuator_gainprm[actuators, 0] = gain
    model.actuator_biasprm[actuators, 2] = -gain
    ground = model.geom("ground").id
    wheels = {model.geom(f"{side}_wheel").id for side in ("left", "right")}
    if any(model.geom_type[wheel] != mujoco.mjtGeom.mjGEOM_SPHERE for wheel in wheels):
        raise ValueError("Expected spherical wheel colliders")
    mujoco.mj_step(model, data, nstep=FPS * substeps)
    mujoco.mj_forward(model, data)

    base = data.body("base_link")
    start = base.xpos.copy()
    start_yaw = yaw(base.xquat)
    state_spec = mujoco.mjtState.mjSTATE_INTEGRATION
    state = np.empty(mujoco.mj_stateSize(model, state_spec), dtype="<f8")
    digest = sha256()
    trace = []
    contact_samples = 0
    invalid_state_tick = None
    phases = schedule(route)
    commands = [(left, right) for ticks, left, right in phases for _ in range(ticks)]
    commands.append((0.0, 0.0))
    with ExitStack() as stack:
        if capture:
            renderer = stack.enter_context(mujoco.Renderer(model, height=SIZE[1], width=SIZE[0]))
            camera = mujoco.MjvCamera()
            camera.lookat[:] = (0.5, 0.5 if route == "square" else 0, 0)
            camera.distance = 2.5
            camera.elevation = -75
            camera.azimuth = 90
        for tick, (left, right) in enumerate(commands):
            data.ctrl[actuators] = (left, right)
            mujoco.mj_getState(model, data, state, state_spec)
            digest.update(state.tobytes())
            x, y, z = base.xpos - start
            heading = yaw(base.xquat) - start_yaw
            trace.append([tick / FPS, float(x), float(y), float(z), heading, *map(float, data.qvel[dofs])])
            contact_samples += any(
                (contact.geom1 == ground and contact.geom2 in wheels)
                or (contact.geom2 == ground and contact.geom1 in wheels)
                for contact in data.contact
            )
            if tick == len(commands) - 1:
                break
            if capture:
                renderer.update_scene(data, camera=camera)
                capture(renderer.render(), route, tick, x, y, left, right)
            mujoco.mj_step(model, data, nstep=substeps)
            mujoco.mj_forward(model, data)
            if abs(data.time - (1 + (tick + 1) / FPS)) > 1e-8 or not np.isfinite(data.qpos).all():
                invalid_state_tick = tick + 1
                break

    target_x = 1 if route == "straight" else 0
    headings = np.unwrap([sample[4] for sample in trace])
    completed = invalid_state_tick is None
    return {
        "solver": mujoco.mjtSolver(model.opt.solver).name.removeprefix("mjSOL_"),
        "integrator": mujoco.mjtIntegrator(model.opt.integrator).name.removeprefix("mjINT_"),
        "iterations": int(model.opt.iterations),
        "timestep_s": model.opt.timestep,
        "substeps": substeps,
        "damping_usd_per_degree": damping,
        "gain_nm_s_per_rad": float(model.actuator_gainprm[actuators[0], 0]),
        "route": route,
        "command_duration_s": (len(commands) - 1) / FPS,
        "invalid_state_tick": invalid_state_tick,
        "endpoint_xy_m": [float(x), float(y)] if completed else None,
        "endpoint_error_mm": 1000 * math.hypot(x - target_x, y) if completed else None,
        "heading_error_deg": (
            math.degrees(headings[-1] - (3 * math.tau if route == "square" else 0))
            if completed else None
        ),
        "path_m": sum(math.hypot(b[1] - a[1], b[2] - a[2]) for a, b in zip(trace, trace[1:])),
        "z_std_mm": 1000 * statistics.pstdev(sample[3] for sample in trace),
        "wheel_contact_samples": contact_samples,
        "state_sha256": digest.hexdigest(),
    }, trace


def plot(traces, path):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(2, 3, figsize=(12, 7), layout="constrained", sharey="row", sharex="row")
    for row, route in enumerate(ROUTES):
        ideal = [(0, 0), (1, 0)] if route == "straight" else [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
        for column, solver in enumerate(SOLVERS):
            axis = axes[row, column]
            axis.plot(*zip(*ideal), "k--", label="No-slip")
            for substeps in SUBSTEPS:
                trace = traces[solver, substeps, route]
                _, x, y, *_ = zip(*trace)
                axis.plot(x, y, label=f"{substeps} substeps")
                axis.scatter(x[-1], y[-1], color=axis.lines[-1].get_color(), s=12)
            axis.set_title(f"{solver} · {route}")
            axis.set_xlabel("X (m)")
            axis.grid(alpha=0.25)
            if route == "square":
                axis.set_aspect("equal", adjustable="box")
        axes[row, 0].set_ylabel("Y (m)")
    axes[0, 0].legend(fontsize="small")
    figure.suptitle("TurtleBot3 Burger trajectories at drive damping 1")
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description="Sweep MuJoCo solvers on paired TB3 open-loop routes.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chart", type=Path)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    try:
        path = model_path()
    except FileNotFoundError as error:
        parser.exit(2, f"needs local models: {error}\n")

    cases, traces = [], {}
    with ExitStack() as stack:
        capture = None
        if args.video:
            from PIL import Image
            from tools.record_law_videos import encoder, hud

            emit = stack.enter_context(encoder(args.video, SIZE))
            hashes = stack.enter_context(args.video.with_suffix(".frames.sha256").open("w"))

            def capture(pixels, route, tick, x, y, left, right):
                hashes.write(f"{sha256(pixels.tobytes()).hexdigest()}  {route}/{tick:05d}\n")
                image = Image.fromarray(pixels)
                frame = hud(image, "TB3 Burger", f"Newton · {route} · 10 substeps",
                            f"t = {tick / FPS:.3f} s | x = {x:.3f} m | y = {y:.3f} m",
                            f"L = {left:.3f}, R = {right:.3f} rad/s")
                emit(frame.tobytes())

        for solver, damping, substeps, route in product(SOLVERS, DAMPING, SUBSTEPS, ROUTES):
            repeats = []
            for index in range(REPEATS):
                record = capture if (solver, damping, substeps) == BASELINE and index == 0 else None
                run, trace = trial(path, solver, damping, substeps, route, record)
                repeats.append(run)
                if damping == 1 and index == 0:
                    traces[solver, substeps, route] = trace
            finished = [run for run in repeats if run["invalid_state_tick"] is None]
            errors = [run["endpoint_error_mm"] for run in finished]
            endpoints = [run["endpoint_xy_m"] for run in finished]
            complete_group = len(finished) == REPEATS
            cases.append({
                "solver": solver, "damping_usd_per_degree": damping, "substeps": substeps, "route": route,
                "completed_repeats": len(finished),
                "mean_error_mm": statistics.mean(errors) if errors else None,
                "max_endpoint_spread_mm": (
                    1000 * max(math.dist(a, b) for a, b in product(endpoints, repeat=2))
                    if complete_group else None
                ),
                "bit_identical": len({run["state_sha256"] for run in repeats}) == 1 if complete_group else None,
                "runs": repeats,
            })
    if args.chart:
        plot(traces, args.chart)
    baseline_cases = [case for case in cases
                      if case["damping_usd_per_degree"] == 1 and case["substeps"] == 10]
    checks = [
        {"id": "baseline-completion", "pass": all(
            case["completed_repeats"] == REPEATS for case in baseline_cases
        )},
        {"id": "baseline-wheel-contact-and-motion", "pass": all(
            run["wheel_contact_samples"] > 0 and run["path_m"] > 0.5
            for case in baseline_cases for run in case["runs"]
        )},
    ]
    payload = result(
        "131", "mujoco", engine_version(), "src/script/exp_tb3_open_loop.py",
        {"robot": "TB3 Burger", "wheel_collider": "sphere", "sample_hz": FPS, "settle_s": 1,
         "wheel_radius_m": RADIUS, "track_m": TRACK, "repeats": REPEATS,
         "model_sha256": sha256(path.read_bytes()).hexdigest(),
         "phase_columns": ["ticks", "left_rad_s", "right_rad_s"],
         "phases": {route: schedule(route) for route in ROUTES}},
        {"cases": cases, "trace_columns": ["time_s", "x_m", "y_m", "z_m", "heading_rad",
                                           "left_rad_s", "right_rad_s"],
         "damping_one_traces": {
             f"{solver}/{substeps}/{route}": trace[:-1:30] + trace[-1:]
             for (solver, substeps, route), trace in traces.items()
         },
         "isaac_reported_errors_mm": {"PhysX": {"straight": 25.6, "square": 334},
                                      "Newton": {"straight": 14.0, "square": 168}}},
        [{"id": "no-slip-endpoint", "target_xy_m": {"straight": [1, 0], "square": [0, 0]},
          "status": "N/A", "pass": None}],
        checks,
        rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
