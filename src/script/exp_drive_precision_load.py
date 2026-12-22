import argparse
from contextlib import nullcontext
from pathlib import Path

import mujoco
import numpy as np

if __package__:
    from .common import drive, laws
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common import drive, laws
    from common.engine_version import engine_version
    from common.schema import result, write


def trial(stiffness, emit):
    mass, payload_mass, target = 0.1, 10, 0.3
    dt = drive.stable_step(stiffness, mass)
    bodies = f"""
    <body name="platform" pos="0 0 .2">
      {drive.slide("lift", mass, "-1 1")}
      <geom type="box" size=".2 .2 .02" rgba=".18 .48 .8 1" mass="0"/>
    </body>
    <body name="payload" pos="0 0 .622">
      <freejoint/>
      <geom type="box" size=".1 .1 .1" rgba=".9 .55 .2 1" mass="{payload_mass}"/>
    </body>"""
    actuator = drive.position("lift", stiffness, drive.critical_damping(stiffness, mass + payload_mass))
    model = drive.model(bodies, actuator, dt,
                        visual='<visual><global offwidth="768" offheight="432"/></visual>')
    data = mujoco.MjData(model)
    data.ctrl[0] = target
    data.qpos[0] = target
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (0, 0, 0.42)
    camera.distance, camera.azimuth, camera.elevation = 1.6, 135, -18
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    samples, settled_forces = [], []
    duration = 1000 / 60
    sample_step = max(1, round(0.01 / dt))
    frame = 1
    if emit:
        from tools.record_law_videos import FPS
    with context as renderer:
        for index in range(drive.steps(duration, dt)):
            mujoco.mj_step(model, data)
            if index % sample_step == 0:
                samples.append(dict(t_s=data.time, command_m=target, actual_m=float(data.qpos[0]),
                                    case=f"{stiffness:g} N/m"))
            if data.time >= duration - 1:
                force = np.zeros(6)
                total = 0.0
                for contact in range(data.ncon):
                    mujoco.mj_contactForce(model, data, contact, force)
                    total += force[0]
                settled_forces.append(total)
            if renderer and frame <= 3 * FPS and (index + 1) * dt >= frame / FPS:
                from PIL import Image

                from tools.record_law_videos import hud

                renderer.update_scene(data, camera=camera)
                image = Image.fromarray(renderer.render())
                detail = f"t = {data.time:.3f} s | droop = {1000 * (target - data.qpos[0]):.3f} mm"
                prediction = f"Static prediction = {laws.sag_mm(mass + payload_mass, stiffness):.3f} mm"
                emit(hud(image, "#184", f"External load | k = {stiffness:g} N/m", detail, prediction).tobytes())
                frame += 1
    row = dict(stiffness=stiffness, dt_s=dt, droop_mm=1000 * (target - float(data.qpos[0])),
               contact_force_N=float(np.mean(settled_forces)))
    return row, samples


def main():
    parser = argparse.ArgumentParser(description="Measure position-drive droop under contact load.")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, (768, 432))
    else:
        context = nullcontext()
    with context as emit:
        runs = [trial(k, emit) for k in (1e5, 5e3)]
    rows = [row for row, _ in runs]
    payload = result("#184", "mujoco", engine_version(), "src/script/exp_drive_precision_load.py",
                     {"lane": "A-212 external load", "platform_mass_kg": 0.1, "payload_mass_kg": 10},
                     {"points": rows, "samples": [sample for _, trace in runs for sample in trace]},
                     laws.load_precision(rows), [],
                     rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
