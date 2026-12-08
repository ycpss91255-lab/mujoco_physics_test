import argparse
from contextlib import ExitStack, nullcontext
import math
from pathlib import Path

import mujoco

if __package__:
    from .common import laws
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common import laws
    from common.engine_version import engine_version
    from common.schema import result, write

DT = 1 / 60
MASS = 0.0786
SIDE = 0.3
INERTIA = MASS * SIDE**2 / 6
CASES = {
    "world_translation": (False, ((4, (0.5, 0, 0)),)),
    "body_arc": (True, ((4, (0.5, 0, 0.5)),)),
}


def trial(name, body_frame, segments, emit, command=None):
    model = mujoco.MjModel.from_xml_string(f"""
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
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (1.4, 0.65, 0)
    camera.distance, camera.elevation = 4.2, -55
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    reference = (0, 0, 0)
    samples = []
    with context as renderer:
        for duration, twist in segments:
            if command is not None:
                twist = command(twist)
            for index in range(round(duration / DT)):
                vx, vy, wz = twist
                if body_frame:
                    heading = data.qpos[2]
                    cos_yaw, sin_yaw = math.cos(heading), math.sin(heading)
                    vx, vy = vx * cos_yaw - vy * sin_yaw, vx * sin_yaw + vy * cos_yaw
                data.qvel[:] = (vx, vy, wz)
                mujoco.mj_step(model, data)
                reference = laws.integrate_twist(reference, twist, DT, body_frame)
                x, y, yaw = map(float, data.qpos)
                actual_vx, actual_vy, actual_wz = map(float, data.qvel)
                samples.append(dict(case=name, t_s=data.time, cmd_x_m=reference[0],
                                    cmd_y_m=reference[1], cmd_yaw_rad=reference[2],
                                    actual_x_m=x, actual_y_m=y, yaw_rad=yaw,
                                    cmd_vx_mps=vx, cmd_vy_mps=vy, cmd_wz_radps=wz,
                                    vx_mps=actual_vx, vy_mps=actual_vy, wz_radps=actual_wz))
                if renderer and (command is not None or index % 3 == 0):
                    from PIL import Image

                    from tools.record_law_videos import hud

                    renderer.update_scene(data, camera=camera)
                    image = Image.fromarray(renderer.render())
                    detail = f"Command vx={vx:.2f}, vy={vy:.2f} m/s | yaw rate={wz:.2f} rad/s"
                    actual = f"Measured x={x:.2f}, y={y:.2f} m | heading={yaw:.2f} rad"
                    emit(hud(image, "Planar base", name.replace("_", " ").title(),
                             detail, actual).tobytes())
    row = dict(case=name, position_error_m=math.dist((x, y), reference[:2]),
               heading_error_rad=abs(yaw-reference[2]), final_pose=[x, y, yaw],
               predicted_pose=list(reference),
               linear_error_mps=max(math.hypot(p["vx_mps"]-p["cmd_vx_mps"], p["vy_mps"]-p["cmd_vy_mps"])
                                    for p in samples),
               angular_error_radps=max(abs(p["wz_radps"]-p["cmd_wz_radps"]) for p in samples))
    return row, samples


def main():
    parser = argparse.ArgumentParser(description="Verify prescribed planar twists against SE(2) integration.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--ros", action="store_true")
    args = parser.parse_args()
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, (768, 432))
    else:
        context = nullcontext()
    with ExitStack() as stack:
        emit = stack.enter_context(context)
        command = None
        if args.ros:
            from .common.planar_ros import planar_cmd_vel

            command = stack.enter_context(planar_cmd_vel())
        runs = [trial(name, body_frame, segments, emit, command)
                for name, (body_frame, segments) in CASES.items()]
    rows = [row for row, _ in runs]
    payload = result("planar-drive", "mujoco", engine_version(), "src/script/exp_planar_drive.py",
                     {"dt_s": DT, "chassis_mass_kg": MASS, "chassis_inertia_kg_m2": INERTIA,
                      "segments": CASES, "command_source": "/cmd_vel" if args.ros else "direct"},
                     {"cases": rows, "samples": [sample for _, trace in runs for sample in trace]},
                     laws.planar_drive(rows), [])
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
