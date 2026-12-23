import argparse
from dataclasses import asdict, dataclass
import hashlib
import itertools
import json
import os
from pathlib import Path

from src.script.common.schema import run_env
from tools.record_law_videos import FPS, SIZE, encoder, frame_times

REQUIRES_LOCAL_MODELS = True


@dataclass(frozen=True)
class Case:
    name: str
    control_hz: int = 60
    substeps: int = 10
    armature_kg_m2: float = 0.1


CASES = (
    Case("baseline"),
    Case("zero_armature", armature_kg_m2=0),
    Case("one_substep", substeps=1),
    Case("forty_substeps", substeps=40),
    Case("240_hz", control_hz=240),
)
SOLVERS = ("Newton", "PGS", "CG")
INTEGRATORS = ("implicitfast", "implicit", "Euler", "RK4")
DURATION_S = 10
ATTEMPTS = 3
KP = (20, 20, 20, 20, 2, 2, 0.5)
KD = (2, 2, 2, 2, 0.1, 0.1, 0.02)
JOINT_NAMES = tuple(f"panda_joint{index}" for index in range(1, 8))


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "franka-4.2-effort-pd" / "franka.xml"


def target_positions(initial):
    target = list(initial)
    target[0] = 0.5
    target[3] = -2.0
    return target


def trial(case, solver, integrator, record=None, *, model=None):
    import mujoco
    import numpy as np

    if model is None:
        model = mujoco.MjModel.from_xml_path(str(model_path()))
    model.opt.solver = getattr(mujoco.mjtSolver, f"mjSOL_{solver.upper()}")
    model.opt.integrator = getattr(mujoco.mjtIntegrator, f"mjINT_{integrator.upper()}")
    model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_AUTORESET
    physics_hz = case.control_hz * case.substeps
    model.opt.timestep = 1 / physics_hz
    joints = [model.joint(name) for name in JOINT_NAMES]
    qpos = [int(joint.qposadr[0]) for joint in joints]
    dofs = [int(joint.dofadr[0]) for joint in joints]
    model.dof_armature[dofs] = case.armature_kg_m2
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, model.key("initial").id)
    mujoco.mj_forward(model, data)
    initial = data.qpos[qpos].tolist()
    target = np.array(target_positions(initial))
    kp, kd = np.array(KP), np.array(KD)
    planned = DURATION_S * physics_hz
    squared_error = np.zeros(len(joints))
    peak_speed = 0.0
    finite_count = 0
    nan_count = inf_count = 0
    first_failure = None
    final_error = None
    trace = []
    warnings = (mujoco.mjtWarning.mjWARN_BADQPOS, mujoco.mjtWarning.mjWARN_BADQVEL,
                mujoco.mjtWarning.mjWARN_BADQACC)
    capture_steps = set()
    if record is not None:
        capture_steps = {int(time * physics_hz) for time in frame_times(0, DURATION_S)}
    for step in range(1, planned + 1):
        previous_step = step - 1
        if previous_step % case.substeps == 0:
            data.qfrc_applied[dofs] = kp * (target - data.qpos[qpos]) - kd * data.qvel[dofs]
        if previous_step in capture_steps:
            record(model, data)
        effort = data.qfrc_applied[dofs].copy()
        mujoco.mj_step(model, data)
        state = np.concatenate((data.qpos, data.qvel, data.qacc))
        has_nan = bool(np.isnan(state).any())
        has_inf = bool(np.isinf(state).any())
        bad_warnings = [warning.name for warning in warnings if data.warning[warning].number]
        nan_count += has_nan
        inf_count += has_inf
        if has_nan or has_inf or bad_warnings:
            first_failure = {"step": step, "time_s": step / physics_hz, "warnings": bad_warnings}
            break
        finite_count += 1
        position = data.qpos[qpos]
        speed = float(np.max(np.abs(data.qvel[dofs])))
        peak_speed = max(peak_speed, speed)
        final_error = target - position
        squared_error += final_error ** 2
        if step % (physics_hz // FPS) == 0:
            sample = [step / physics_hz, *position.tolist(), speed, *effort.tolist()]
            trace.append([round(value, 9) for value in sample])
    return {
        "initial_rad": initial,
        "target_rad": target.tolist(),
        "physics_dt_s": model.opt.timestep,
        "planned_samples": planned,
        "finite_samples": finite_count,
        "nonfinite_samples": int(first_failure is not None and (has_nan or has_inf)),
        "nan_samples": nan_count,
        "inf_samples": inf_count,
        "first_failure": first_failure,
        "rms_error_rad": np.sqrt(squared_error / finite_count).tolist() if finite_count else None,
        "final_error_rad": final_error.tolist() if finite_count else None,
        "peak_joint_speed_rad_s": peak_speed if finite_count else None,
        "trace": trace,
    }


def plot(runs, directory):
    import matplotlib.pyplot as plt
    import numpy as np

    directory.mkdir(parents=True, exist_ok=True)
    for integrator in INTEGRATORS:
        fig, axes = plt.subplots(len(CASES), 2, figsize=(11, 10), sharex="row")
        for case, row in zip(CASES, axes):
            for solver, style in zip(SOLVERS, ("-", "--", ":")):
                run = next(run for run in runs if
                           (run["case"]["name"], run["solver"], run["integrator"], run["attempt"])
                           == (case.name, solver, integrator, 1))
                if run["trace"]:
                    trace = np.array(run["trace"])
                    error = trace[:, 1:8] - np.array(run["target_rad"])
                    row[0].plot(trace[:, 0], np.sqrt(np.mean(error ** 2, axis=1)), style, label=solver)
                    row[1].plot(trace[:, 0], trace[:, 8], style, label=solver)
            row[0].set_ylabel(case.name.replace("_", " "))
            for axis in row:
                if case.name == "zero_armature":
                    axis.set_yscale("symlog", linthresh=1)
                else:
                    axis.set_xlim(0, DURATION_S)
                axis.grid(alpha=0.25)
        axes[0, 0].legend()
        axes[0, 0].set_title("Joint tracking RMS (rad)")
        axes[0, 1].set_title("Max absolute joint velocity (rad/s)")
        for axis in axes[-1]:
            axis.set_xlabel("Simulation time (s)")
        fig.suptitle(f"Franka external effort PD · {integrator} · first attempt")
        fig.tight_layout()
        fig.savefig(directory / f"139-franka-{integrator.lower()}.png", dpi=120)
        plt.close(fig)


def record_video(path):
    import mujoco

    class Recorder:
        def __init__(self, emit):
            self.emit = emit
            self.renderer = None
            self.render_data = None
            self.hashes = []

        def __call__(self, model, data):
            if self.renderer is None:
                self.renderer = mujoco.Renderer(model, width=SIZE[0], height=SIZE[1])
                self.render_data = mujoco.MjData(model)
            self.render_data.qpos[:] = data.qpos
            mujoco.mj_forward(model, self.render_data)
            self.renderer.update_scene(self.render_data, camera="overview")
            frame = self.renderer.render().tobytes()
            self.hashes.append(hashlib.sha256(frame).hexdigest())
            self.emit(frame)

    with encoder(path, SIZE) as emit:
        recorder = Recorder(emit)
        try:
            trial(CASES[0], "Newton", "implicitfast", recorder)
        finally:
            if recorder.renderer is not None:
                recorder.renderer.close()
    Path(path).with_suffix(".sha256").write_text(
        "".join(f"{digest}  frame-{index:04d}.rgb\n" for index, digest in enumerate(recorder.hashes))
    )


def main():
    parser = argparse.ArgumentParser(description="Run the Franka effort PD solver and integrator sweep")
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--charts", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    if not model_path().is_file():
        parser.error("needs local models: converted/franka-4.2-effort-pd/franka.xml")
    import mujoco

    model = mujoco.MjModel.from_xml_path(str(model_path()))
    runs = []
    for case, solver, integrator, attempt in itertools.product(
        CASES, SOLVERS, INTEGRATORS, range(1, ATTEMPTS + 1)
    ):
        result = trial(case, solver, integrator, model=model)
        if attempt != 1:
            del result["trace"]
        runs.append(dict(case=asdict(case), solver=solver, integrator=integrator, attempt=attempt, **result))
    payload = {
        "run_env": run_env({"mujoco": mujoco.__version__}, rendered=bool(args.video)),
        "fixture": "NVIDIA Isaac 4.2 Franka USD converted to MJCF",
        "duration_s": DURATION_S,
        "kp_nm_per_rad": KP,
        "kd_nm_s_per_rad": KD,
        "trace_fields": ["time_s", *[f"{name}_rad" for name in JOINT_NAMES],
                         "max_abs_joint_speed_rad_s", *[f"{name}_effort_nm" for name in JOINT_NAMES]],
        "runs": runs,
    }
    args.results.parent.mkdir(parents=True, exist_ok=True)
    args.results.write_text(json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n")
    plot(runs, args.charts)
    if args.video is not None:
        record_video(args.video)


if __name__ == "__main__":
    main()
