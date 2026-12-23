import argparse
from contextlib import ExitStack
from hashlib import sha256
import math
import os
from pathlib import Path
import statistics

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

FPS = 60
SUBSTEPS = 10
SETTLE = 1
DURATION = 10
TARGET = 5
RADIUS = 0.033
GAIN = 180 / math.pi
IDEAL = RADIUS * TARGET * DURATION
SOLVERS = ("Newton", "PGS", "CG")
SHAPES = ("cylinder", "hull", "sphere")
CASES = tuple((solver, shape) for solver in SOLVERS for shape in SHAPES)
JOINTS = ("wheel_left_joint", "wheel_right_joint")
SIZE = (768, 432)


def load_cases():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", Path.home() / "isaac_test_models"))
    paths = {shape: root / "converted" / "tb3-wheel-colliders" / f"{shape}.xml"
             for shape in SHAPES}
    for path in paths.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    return paths


def trial(path, solver, shape, capture=None):
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(path))
    model.opt.timestep = 1 / (FPS * SUBSTEPS)
    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    model.opt.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    model.opt.iterations = 100
    data = mujoco.MjData(model)
    dofs = [model.jnt_dofadr[model.joint(name).id] for name in JOINTS]
    for name in JOINTS:
        actuator = model.actuator(name)
        actuator.gainprm[0] = GAIN
        actuator.biasprm[2] = -GAIN
    wheels = {model.geom(f"{side}_wheel").id for side in ("left", "right")}
    geom_type = {"cylinder": mujoco.mjtGeom.mjGEOM_CYLINDER,
                 "hull": mujoco.mjtGeom.mjGEOM_MESH, "sphere": mujoco.mjtGeom.mjGEOM_SPHERE}
    if any(model.geom_type[wheel] != geom_type[shape] for wheel in wheels):
        raise ValueError(f"{path.name}: expected two {shape} wheel geoms")
    ground = model.geom("ground").id
    base = data.body("base_link")
    mujoco.mj_forward(model, data)
    start = base.xpos.copy()
    series = []
    contact_samples = 0
    with ExitStack() as stack:
        if capture:
            renderer = stack.enter_context(mujoco.Renderer(model, height=SIZE[1], width=SIZE[0]))
        for tick in range(-SETTLE * FPS, DURATION * FPS + 1):
            if tick == 0:
                start = base.xpos.copy()
                start_yaw = yaw(base.xquat)
                start_angles = [float(data.joint(name).qpos[0]) for name in JOINTS]
                data.ctrl[:] = TARGET
            position = base.xpos - start
            speeds = list(map(float, data.qvel[dofs]))
            if tick >= 0:
                series.append([tick / FPS, *map(float, position), *speeds])
                contact_samples += any(
                    ground in (contact.geom1, contact.geom2)
                    and bool(wheels.intersection((contact.geom1, contact.geom2)))
                    for contact in data.contact
                )
            if tick == DURATION * FPS:
                break
            if capture:
                renderer.update_scene(data, camera="overview")
                capture(renderer.render(), solver, shape, tick, position, speeds)
            mujoco.mj_step(model, data, nstep=SUBSTEPS)
            mujoco.mj_forward(model, data)
            if abs(data.time - (tick + 1 + SETTLE * FPS) / FPS) > 1e-8:
                raise RuntimeError(f"{solver}/{shape}: simulation time reset at tick {tick}")
    tail = series[-(2 * FPS + 1):]
    return {
        "solver": solver, "shape": shape,
        "distance_m": math.hypot(*position[:2]), "dx": float(position[0]), "dy": float(position[1]),
        "z_range_m": max(row[3] for row in series) - min(row[3] for row in series),
        "z_tail_std_m": statistics.pstdev(row[3] for row in tail),
        "wheel_speed_qd_tail_mean": [statistics.mean(values) for values in zip(*(row[4:] for row in tail))],
        "wheel_qd_tail_std": [statistics.pstdev(values) for values in zip(*(row[4:] for row in tail))],
        "wheel_angle_change_rad": [float(data.joint(name).qpos[0]) - angle
                                   for name, angle in zip(JOINTS, start_angles)],
        "yaw_change_rad": math.remainder(yaw(base.xquat) - start_yaw, math.tau),
        "wheel_contact_samples": contact_samples,
    }, series


def yaw(quaternion):
    w, x, y, z = quaternion
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def plot(runs, path):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(3, len(SOLVERS), figsize=(12, 8), sharex=True, sharey="row")
    for column, solver in enumerate(SOLVERS):
        distance, speed, height = axes[:, column]
        for (case_solver, shape), trace in runs.items():
            if case_solver == solver:
                t, x, y, z, left, right = zip(*trace)
                distance.plot(t, list(map(math.hypot, x, y)), label=shape)
                speed.plot(t, [(a + b) / 2 for a, b in zip(left, right)])
                height.plot(t, [value * 1000 for value in z])
        distance.plot([0, DURATION], [0, IDEAL], "--", color="black", label="No-slip prediction")
        speed.axhline(TARGET, linestyle="--", color="black")
        distance.set_title(solver)
        height.set_xlabel("Command time (s)")
        for axis in (distance, speed, height):
            axis.grid(alpha=0.25)
    axes[0, 0].set_ylabel("Planar displacement (m)")
    axes[1, 0].set_ylabel("Mean wheel speed (rad/s)")
    axes[2, 0].set_ylabel("Vertical displacement (mm)")
    axes[0, 0].legend()
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=140)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description="Sweep TB3 wheel collider shapes and MuJoCo solvers.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chart", type=Path)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    try:
        models = load_cases()
    except FileNotFoundError as error:
        parser.exit(2, f"needs local models: {error}\n")
    rows, traces = [], {}
    with ExitStack() as stack:
        capture = None
        if args.video:
            from PIL import Image

            from tools.record_law_videos import encoder, hud

            emit = stack.enter_context(encoder(args.video, SIZE))
            hashes = stack.enter_context(args.video.with_suffix(".frames.sha256").open("w"))

            def capture(pixels, solver, shape, tick, position, speeds):
                digest = sha256(pixels.tobytes()).hexdigest()
                hashes.write(f"{digest}  {solver}/{shape}/{tick + SETTLE * FPS:04d}\n")
                image = Image.fromarray(pixels)
                frame = hud(image, "TB3 Waffle Pi", f"{solver} / {shape}",
                            f"t = {tick / FPS:.3f} s | target = {TARGET if tick >= 0 else 0} rad/s",
                            f"x = {position[0]:.3f} m | wheels = {speeds[0]:.3f}, {speeds[1]:.3f} rad/s")
                emit(frame.tobytes())

        for solver, shape in CASES:
            for repeat in range(3):
                row, trace = trial(models[shape], solver, shape, capture if repeat == 0 else None)
                rows.append(dict(row, repeat=repeat + 1))
                if repeat == 0:
                    traces[solver, shape] = trace
    if args.chart:
        plot(traces, args.chart)
    checks = [{"id": "wheel-ground-contact", "pass": all(row["wheel_contact_samples"] > 0 for row in rows)}]
    laws = [{"id": "no-slip-displacement", "expected_m": IDEAL, "tolerance_m": 0.04,
             "pass": all(abs(row["distance_m"] - IDEAL) <= 0.04 for row in rows)}]
    payload = result(
        "106", "mujoco", engine_version(), "src/script/exp_tb3_wheel_colliders.py",
        {"robot": "TB3 Waffle Pi", "settle_s": SETTLE, "command_s": DURATION, "sample_hz": FPS,
         "substeps": SUBSTEPS, "integrator": "implicitfast", "solver_iterations": 100,
         "wheel_radius_m": RADIUS, "wheel_width_m": 0.018, "hull_sides": 64,
         "velocity_gain_nm_s_per_rad": GAIN, "target_rad_s": TARGET, "armature": 0.1,
         "ground_wheel_friction": 1.0, "ground_caster_friction": 0.01,
         "model_sha256": {shape: sha256(path.read_bytes()).hexdigest() for shape, path in models.items()}},
        {"cases": rows, "trace_columns": ["t_s", "dx_m", "dy_m", "dz_m", "left_rad_s", "right_rad_s"],
         "traces": {f"{solver}/{shape}": [[round(value, 8) for value in row] for row in trace[::6]]
                    for (solver, shape), trace in traces.items()}},
        laws, checks,
        rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
