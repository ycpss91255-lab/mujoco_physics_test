import argparse
from contextlib import ExitStack, nullcontext
import hashlib
import math
import os
from pathlib import Path

if __package__:
    from .common import laws
    from .common.engine_version import engine_version
    from .common.planar_ros import planar_cmd_vel
    from .common.schema import result, write
else:
    from common import laws
    from common.engine_version import engine_version
    from common.planar_ros import planar_cmd_vel
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 200
MODEL_FREE_LANES = (("planar-drive",),)
LOCAL_VARIANTS = ((10, "--openbase"),)

DT = 1 / 60
MASS = 0.0786
SIDE = 0.3
INERTIA = MASS * SIDE**2 / 6
CASES = {
    "world_translation": (False, ((4, (0.5, 0, 0)),)),
    "body_arc": (True, ((4, (0.5, 0, 0.5)),)),
}

OPENBASE_CASES = {
    "world_translation": CASES["world_translation"],
    "world_lateral_yaw": (False, ((4, (0.5, 0.2, 0.5)), (1, (0, 0, 0)))),
}
OPENBASE_MJCF = Path("converted/mujoco/openbase-fixed-twist.xml")
OPENBASE_USD = Path("local/sim_asset_ws/src/usd/robot/guiritter/openbase/openbase.usda")


def openbase_model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    if not all((root / path).is_file() for path in (OPENBASE_MJCF, OPENBASE_USD)):
        raise FileNotFoundError(
            f"needs local models: stage {OPENBASE_USD} and {OPENBASE_MJCF} under ISAAC_TEST_MODELS"
        )
    return root / OPENBASE_MJCF


def openbase_checks(rows):
    limits = dict(position_error_m=1e-6, heading_error_rad=1e-6, linear_error_mps=1e-6,
                  angular_error_radps=1e-6, vertical_error_m=1e-6, contact_steps=0)
    checks = [laws.band(f"{row['case']}_{key}", row[key], 0, limit)
              for row in rows for key, limit in limits.items()]
    checks.append({"id": "openbase.cases",
                   "pass": sorted(row["case"] for row in rows) == sorted(OPENBASE_CASES)})
    return checks


def primitive_model(mujoco):
    return mujoco.MjModel.from_xml_string(f"""
    <mujoco model="Planar base">
      <option timestep="{DT}"/>
      <visual><global offwidth="768" offheight="432"/></visual>
      <worldbody>
        <light pos="0 0 5"/>
        <geom type="plane" size="10 10 .1" rgba=".4 .45 .48 1" contype="0" conaffinity="0"/>
        <body pos="0 0 .15">
          <joint type="slide" axis="1 0 0"/>
          <joint type="slide" axis="0 1 0"/>
          <joint type="hinge" axis="0 0 1"/>
          <inertial pos="0 0 0" mass="{MASS}" diaginertia="{INERTIA} {INERTIA} {INERTIA}"/>
          <geom type="box" size=".15 .15 .15" rgba=".18 .52 .82 1"/>
          <geom type="box" pos=".15 0 .09" size=".015 .08 .03" rgba=".95 .55 .15 1"/>
        </body>
      </worldbody>
    </mujoco>""")


def trial(name, body_frame, segments, emit, command=None, *, openbase_path=None):
    import mujoco

    if openbase_path is None:
        model = primitive_model(mujoco)
    else:
        import numpy as np

        model = mujoco.MjModel.from_xml_path(str(openbase_path))
        base = model.body("base_link").id
        root = model.joint("base_free")
        if (root.type[0] != mujoco.mjtJoint.mjJNT_FREE or root.bodyid[0] != base
                or model.nu or model.nmesh == 0):
            raise ValueError("expected a mesh-backed OpenBase with a free base_link and passive joints")
        model.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_GRAVITY
        model.opt.integrator = mujoco.mjtIntegrator.mjINT_EULER
        model.opt.timestep = DT
        rotation = np.empty((3, 3))
        model.vis.map.znear = 0.001
    data = mujoco.MjData(model)
    if openbase_path is not None:
        pos_start, vel_start = root.qposadr[0], root.dofadr[0]
        qpos = data.qpos[pos_start:pos_start + 7]
        qvel = data.qvel[vel_start:vel_start + 6]
        start = qpos[:3].copy()
        initial_yaw = free_joint_yaw(mujoco, rotation, qpos)
        yaw = 0
        contact_steps = 0
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (1.4, 0.65, 0)
    camera.distance, camera.elevation = 4.2, -55

    close_camera = mujoco.MjvCamera()
    if openbase_path is not None:
        camera.lookat[:] = (1, 0.4, start[2] / 2)
        camera.distance, camera.elevation, camera.azimuth = 3.1, -22, 64
        close_camera.distance, close_camera.elevation, close_camera.azimuth = 0.19, -35, 120
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    inset = (mujoco.Renderer(model, height=126, width=224)
             if emit and openbase_path is not None else nullcontext())
    reference = (0, 0, 0)
    samples = []
    with context as renderer, inset as detail_renderer:
        for duration, twist in segments:
            if command is not None:
                twist = command(twist)
            for _ in range(round(duration / DT)):
                vx, vy, wz = twist
                if body_frame:
                    heading = data.qpos[2] if openbase_path is None else initial_yaw + yaw
                    cos_yaw, sin_yaw = math.cos(heading), math.sin(heading)
                    vx, vy = vx * cos_yaw - vy * sin_yaw, vx * sin_yaw + vy * cos_yaw
                if openbase_path is None:
                    data.qvel[:] = (vx, vy, wz)
                    mujoco.mj_step(model, data)
                    x, y, yaw = map(float, data.qpos)
                    actual_vx, actual_vy, actual_wz = map(float, data.qvel)
                else:
                    qvel[:3] = (vx, vy, 0)
                    qvel[3:] = wz * rotation[2, :]
                    mujoco.mj_step(model, data)
                    contact_steps += bool(data.ncon)
                    x, y, dz = map(float, qpos[:3] - start)
                    heading = free_joint_yaw(mujoco, rotation, qpos) - initial_yaw
                    yaw += math.remainder(heading - yaw, math.tau)
                    actual_vx, actual_vy = map(float, qvel[:2])
                    actual_wz = float(rotation[2, :] @ qvel[3:])
                reference = laws.integrate_twist(reference, twist, DT, body_frame)
                samples.append(dict(case=name, t_s=data.time, cmd_x_m=reference[0],
                                    cmd_y_m=reference[1], cmd_yaw_rad=reference[2],
                                    actual_x_m=x, actual_y_m=y, yaw_rad=yaw,
                                    cmd_vx_mps=vx, cmd_vy_mps=vy, cmd_wz_radps=wz,
                                    vx_mps=actual_vx, vy_mps=actual_vy, wz_radps=actual_wz))
                if openbase_path is not None:
                    samples[-1].update(dz_m=dz, vz_mps=float(qvel[2]))
                if renderer:
                    from PIL import Image

                    from tools.record_law_videos import hud

                    if detail_renderer:
                        mujoco.mj_forward(model, data)
                    renderer.update_scene(data, camera=camera)
                    image = Image.fromarray(renderer.render())
                    detail = f"Command vx={vx:.2f}, vy={vy:.2f} m/s | yaw rate={wz:.2f} rad/s"
                    actual = f"Measured x={x:.2f}, y={y:.2f} m | heading={yaw:.2f} rad"
                    if detail_renderer:
                        close_camera.lookat[:] = qpos[:3]
                        detail_renderer.update_scene(data, camera=close_camera)
                        image.paste(Image.fromarray(detail_renderer.render()), (532, 80))
                        rendered = image.tobytes()
                        actual = f"t={data.time:.3f} s | {actual}"
                        annotated = hud(image, "OpenBase /cmd_vel", name.replace("_", " ").title(),
                                        detail, actual)
                        emit(rendered, annotated.tobytes())
                    else:
                        emit(hud(image, "Planar base", name.replace("_", " ").title(),
                                 detail, actual).tobytes())
    row = dict(case=name, position_error_m=math.dist((x, y), reference[:2]),
               heading_error_rad=abs(yaw-reference[2]), final_pose=[x, y, yaw],
               predicted_pose=list(reference),
               linear_error_mps=max(math.hypot(p["vx_mps"]-p["cmd_vx_mps"], p["vy_mps"]-p["cmd_vy_mps"])
                                    for p in samples),
               angular_error_radps=max(abs(p["wz_radps"]-p["cmd_wz_radps"]) for p in samples))
    if openbase_path is not None:
        row.update(
            base_mass_kg=float(model.body_mass[base]),
            assembly_mass_kg=float(model.body_subtreemass[base]),
            mesh_count=model.nmesh,
            passive_hinges=int(np.count_nonzero(model.jnt_type == mujoco.mjtJoint.mjJNT_HINGE)),
            contact_steps=contact_steps,
            vertical_error_m=max(abs(p["dz_m"]) for p in samples),
            position_error_m=max(math.dist((p["actual_x_m"], p["actual_y_m"]),
                                           (p["cmd_x_m"], p["cmd_y_m"])) for p in samples),
            heading_error_rad=max(abs(p["yaw_rad"] - p["cmd_yaw_rad"]) for p in samples),
        )
    return row, samples


def free_joint_yaw(mujoco, rotation, qpos):
    mujoco.mju_quat2Mat(rotation.ravel(), qpos[3:])
    return math.atan2(rotation[1, 0], rotation[0, 0])


def main():
    parser = argparse.ArgumentParser(description="Verify prescribed planar twists against SE(2) integration.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--ros", action="store_true")
    parser.add_argument("--openbase", action="store_true")
    parser.add_argument("--frame-hashes", type=Path)
    args = parser.parse_args()
    path = None
    if args.openbase:
        if not args.ros:
            parser.error("--openbase requires --ros")
        if bool(args.video) != bool(args.frame_hashes):
            parser.error("--openbase requires --video and --frame-hashes together")
        if (not os.environ.get("ROS_DOMAIN_ID", "").isdigit()
                or os.environ["ROS_DOMAIN_ID"] == "0"
                or os.environ.get("ROS_LOCALHOST_ONLY") != "1"):
            parser.error("--openbase requires an isolated ROS_DOMAIN_ID and ROS_LOCALHOST_ONLY=1")
        try:
            path = openbase_model_path()
            model_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        except FileNotFoundError as error:
            parser.error(str(error))
    elif args.frame_hashes:
        parser.error("--frame-hashes requires --openbase")
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, (768, 432))
    else:
        context = nullcontext()
    cases = OPENBASE_CASES if args.openbase else CASES
    hashes = []
    with ExitStack() as stack:
        writer = stack.enter_context(context)
        command = stack.enter_context(planar_cmd_vel()) if args.ros else None
        emit = writer
        if args.openbase and writer:
            def emit(rendered, annotated):
                hashes.append((hashlib.sha256(rendered).hexdigest(),
                               hashlib.sha256(annotated).hexdigest()))
                writer(annotated)

        runs = [trial(name, body_frame, segments, emit, command, openbase_path=path)
                for name, (body_frame, segments) in cases.items()]
    if args.frame_hashes:
        args.frame_hashes.write_text("frame render_sha256 encoder_input_sha256\n" + "".join(
            f"{i} {rendered} {annotated}\n"
            for i, (rendered, annotated) in enumerate(hashes, 1)
        ))
    rows = [row for row, _ in runs]
    trace = [sample for _, samples in runs for sample in samples]
    params = {"dt_s": DT, "segments": cases, "command_source": "/cmd_vel" if args.ros else "direct"}
    if args.openbase:
        item = "openbase-ros-planar"
        params.update(model=str(OPENBASE_MJCF), model_sha256=model_sha256, source_stage=str(OPENBASE_USD),
                      gravity_enabled=False)
        measurements = {"cases": rows, "frames": trace}
        checks = openbase_checks(rows)
    else:
        item = "planar-drive"
        params.update(chassis_mass_kg=MASS, chassis_inertia_kg_m2=INERTIA)
        measurements = {"cases": rows, "samples": trace}
        checks = laws.planar_drive(rows)
    payload = result(item, "mujoco", engine_version(), "src/script/exp_planar_drive.py",
                     params, measurements, checks, [],
                     rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
