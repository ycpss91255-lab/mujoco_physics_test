import argparse
from contextlib import nullcontext
import hashlib
import math
import os
from pathlib import Path

from src.script.common.engine_version import engine_version
from src.script.common.laws import integrate_twist
from src.script.common.schema import result, write

REQUIRES_LOCAL_MODELS = True

FPS = 60
DT = 1 / FPS
STEPS = 4 * FPS
SIZE = (768, 432)
MODEL = Path("converted/mujoco/openbase-fixed-twist.xml")
USD = Path("local/sim_asset_ws/src/usd/robot/guiritter/openbase/openbase.usda")
CASES = {
    "gravity_on": ((0.5, 0.0, 0.0), False),
    "gravity_compensated": ((0.5, 0.0, 0.0), True),
    "lateral_and_yaw": ((0.5, 0.2, 0.5), True),
}


def local_model():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    if not (root / USD).is_file() or not (root / MODEL).is_file():
        raise FileNotFoundError(f"needs local models: stage {USD} and convert to {MODEL} under ISAAC_TEST_MODELS")
    return root / MODEL


def checks(rows):
    limits = {
        "planar": dict(position_error_m=0.005, heading_error_rad=0.005,
                       linear_error_mps=0.005, angular_error_radps=0.01),
        "vertical": dict(peak_vz_error_mps=0.005, peak_z_error_m=0.005),
    }
    verdicts = [
        {"id": f"{row['case']}.{group}", "limits": metrics,
         "pass": all(row[key] <= limit for key, limit in metrics.items())}
        for row in rows for group, metrics in limits.items()
    ]
    verdicts.append({"id": "openbase.cases",
                     "pass": sorted(row["case"] for row in rows) == sorted(CASES)})
    return verdicts


def trial(path, case, emit=None):
    import mujoco
    import numpy as np

    twist, compensated = CASES[case]
    model = mujoco.MjModel.from_xml_path(str(path))
    base = model.body("base_link").id
    root = model.joint("base_free")
    if (root.type[0] != mujoco.mjtJoint.mjJNT_FREE or root.bodyid[0] != base
            or model.nu or model.nmesh == 0):
        raise ValueError("expected an unactuated, mesh-backed OpenBase with a free base_link")
    model.opt.timestep = DT
    model.opt.integrator = mujoco.mjtIntegrator.mjINT_EULER
    if compensated:
        model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_GRAVITY
    data = mujoco.MjData(model)
    qpos = data.qpos[root.qposadr[0]:root.qposadr[0] + 7]
    qvel = data.qvel[root.dofadr[0]:root.dofadr[0] + 6]
    start = qpos[:3].copy()
    vx, vy, wz = twist
    world_angular = np.array([0.0, 0.0, wz])
    rotation = np.empty((3, 3))
    expected_vz = 0.0 if compensated else float(model.opt.gravity[2]) * DT
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (1.0, 0.35, 0.45)
    camera.distance, camera.elevation, camera.azimuth = 3.1, -22, 64
    close_camera = mujoco.MjvCamera()
    close_camera.distance, close_camera.elevation, close_camera.azimuth = 0.19, -35, 120
    model.vis.map.znear = 0.001
    context = mujoco.Renderer(model, height=SIZE[1], width=SIZE[0]) if emit else nullcontext()
    inset = mujoco.Renderer(model, height=126, width=224) if emit else nullcontext()
    samples = []
    contact_steps = 0
    with context as renderer, inset as detail_renderer:
        for step in range(1, STEPS + 1):
            mujoco.mju_quat2Mat(rotation.ravel(), qpos[3:])
            qvel[:3] = (vx, vy, 0.0)
            qvel[3:] = rotation.T @ world_angular
            mujoco.mj_step(model, data)
            contact_steps += bool(data.ncon)
            mujoco.mju_quat2Mat(rotation.ravel(), qpos[3:])
            x, y, dz = map(float, qpos[:3] - start)
            yaw = math.atan2(rotation[1, 0], rotation[0, 0])
            actual_vx, actual_vy, actual_vz = map(float, qvel[:3])
            actual_wz = float((rotation @ qvel[3:])[2])
            target_x, target_y, target_yaw = integrate_twist(
                (0, 0, 0), twist, step * DT, body_frame=False)
            samples.append(dict(case=case, t_s=step * DT, actual_x_m=x, actual_y_m=y,
                                yaw_rad=yaw, cmd_x_m=target_x, cmd_y_m=target_y,
                                cmd_yaw_rad=target_yaw, dz_m=dz, predicted_dz_m=step * DT * expected_vz,
                                vx_mps=actual_vx, vy_mps=actual_vy, wz_radps=actual_wz,
                                vz_mps=actual_vz, predicted_vz_mps=expected_vz))
            if renderer:
                from PIL import Image
                from tools.record_law_videos import hud

                mujoco.mj_forward(model, data)
                renderer.update_scene(data, camera=camera)
                image = Image.fromarray(renderer.render())
                close_camera.lookat[:] = qpos[:3]
                detail_renderer.update_scene(data, camera=close_camera)
                image.paste(Image.fromarray(detail_renderer.render()), (SIZE[0] - 236, 80))
                command = f"World command ({vx:.2f}, {vy:.2f}) m/s | yaw {wz:.2f} rad/s"
                measured = f"t={step * DT:.3f} s | x={x:.3f} m | z change={dz:+.3f} m | vz={actual_vz:+.3f} m/s"
                annotated = hud(image.copy(), "OpenBase fixed twist", case.replace("_", " ").title(),
                                command, measured)
                emit(image.tobytes(), annotated.tobytes())
    row = dict(
        case=case, base_mass_kg=float(model.body_mass[base]),
        assembly_mass_kg=float(model.body_subtreemass[base]), mesh_count=model.nmesh,
        passive_hinges=int(np.count_nonzero(model.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)),
        final_pose=[x, y, yaw], predicted_pose=[target_x, target_y, target_yaw],
        position_error_m=max(math.dist((p["actual_x_m"], p["actual_y_m"]),
                                       (p["cmd_x_m"], p["cmd_y_m"])) for p in samples),
        heading_error_rad=max(abs(p["yaw_rad"] - p["cmd_yaw_rad"]) for p in samples),
        linear_error_mps=max(math.hypot(p["vx_mps"] - vx, p["vy_mps"] - vy) for p in samples),
        angular_error_radps=max(abs(p["wz_radps"] - wz) for p in samples),
        peak_vz_error_mps=max(abs(p["vz_mps"] - expected_vz) for p in samples),
        peak_z_error_m=max(abs(p["dz_m"] - p["predicted_dz_m"]) for p in samples),
        final_z_change_m=dz, final_vz_mps=actual_vz,
        mean_drift_mps=dz / (STEPS * DT), spawn_z_m=float(start[2]),
        contact_steps=contact_steps,
    )
    return row, samples


def main():
    parser = argparse.ArgumentParser(description="Measure a fixed world-frame twist on the staged OpenBase.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--frame-hashes", type=Path)
    args = parser.parse_args()
    if bool(args.video) != bool(args.frame_hashes):
        parser.error("--video and --frame-hashes are required together")
    try:
        path = local_model()
    except FileNotFoundError as error:
        parser.error(str(error))
    context = nullcontext()
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, SIZE)
    hashes = []
    with context as writer:
        def emit(rendered, annotated):
            hashes.append((hashlib.sha256(rendered).hexdigest(),
                           hashlib.sha256(annotated).hexdigest()))
            writer(annotated)

        runs = [trial(path, case, emit if writer else None) for case in CASES]
    if args.frame_hashes:
        header = "frame render_sha256 encoder_input_sha256\n"
        args.frame_hashes.write_text(header + "".join(
            f"{i} {render} {encoded}\n" for i, (render, encoded) in enumerate(hashes)))
    rows = [row for row, _ in runs]
    payload = result("openbase-fixed-twist", "mujoco", engine_version(),
                     "src/script/exp_openbase_fixed_twist.py",
                     {"dt_s": DT, "duration_s": STEPS * DT, "model": str(MODEL),
                      "source_stage": str(USD), "cases": CASES},
                     {"cases": rows, "frames": [frame for _, trace in runs for frame in trace]},
                     checks(rows),
                     [{"id": "openbase.contact_free", "pass": all(row["contact_steps"] == 0 for row in rows)}],
                     rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
