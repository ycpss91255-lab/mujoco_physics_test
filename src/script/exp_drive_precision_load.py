import argparse
from contextlib import nullcontext
from pathlib import Path

import mujoco
import numpy as np

if __package__:
    from .common import drive, laws
    from .common.engine_version import engine_version
    from .common.load_contact import load_checks
    from .common.schema import result, write
else:
    from common import drive, laws
    from common.engine_version import engine_version
    from common.load_contact import load_checks
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 190
MODEL_FREE_LANES = (("#184",),)


def payload_contact(model, data, platform, payload, force):
    gap = None
    total = 0.0
    for index in range(data.ncon):
        contact = data.contact[index]
        if (min(contact.geom) != min(platform, payload)
                or max(contact.geom) != max(platform, payload)):
            continue
        gap = contact.dist if gap is None else min(gap, contact.dist)
        mujoco.mj_contactForce(model, data, index, force)
        total += force[0]
    if gap is None:
        gap = mujoco.mj_geomDistance(model, data, platform, payload, 1.0, None)
    return 1000 * float(gap), float(total)


def trial(stiffness, emit):
    mass, payload_mass, target = 0.1, 10, 0.3
    dt = drive.stable_step(stiffness, mass)
    bodies = f"""
    <body name="platform" pos="0 0 .2">
      {drive.slide("lift", mass, "-1 1")}
      <geom name="support" type="box" size=".2 .2 .02" rgba=".18 .48 .8 1" mass="0"/>
    </body>
    <body name="payload" pos="0 0 .622">
      <freejoint/>
      <geom name="load" type="box" size=".1 .1 .1" rgba=".9 .55 .2 1" mass="{payload_mass}"/>
    </body>"""
    actuator = drive.position("lift", stiffness, drive.critical_damping(stiffness, mass + payload_mass))
    model = drive.model(bodies, actuator, dt,
                        visual='<visual><global offwidth="768" offheight="432"/></visual>')
    data = mujoco.MjData(model)
    platform, payload = model.geom("support").id, model.geom("load").id
    data.ctrl[0] = target
    data.qpos[0] = target
    camera = mujoco.MjvCamera()
    camera.lookat[:] = (0, 0, 0.42)
    camera.distance, camera.azimuth, camera.elevation = 1.6, 135, -18
    context = mujoco.Renderer(model, height=432, width=768) if emit else nullcontext()
    samples, settled_forces, settled_gaps = [], [], []
    force = np.zeros(6)
    duration = 1000 / 60
    sample_step = max(1, round(0.01 / dt))
    frame = 1
    if emit:
        from tools.record_law_videos import FPS
    with context as renderer:
        for index in range(drive.steps(duration, dt)):
            contact_time = data.time
            mujoco.mj_step(model, data)
            sample = index % sample_step == 0
            settled = data.time >= duration - 1
            render = renderer and frame <= 3 * FPS and (index + 1) * dt >= frame / FPS
            if sample or settled or render:
                gap_mm, normal_force = payload_contact(model, data, platform, payload, force)
            if sample:
                samples.append(dict(t_s=data.time, command_m=target, actual_m=float(data.qpos[0]),
                                    case=f"{stiffness:g} N/m", payload_gap_t_s=contact_time,
                                    payload_gap_mm=gap_mm, payload_normal_force_N=normal_force))
            if settled:
                settled_forces.append(normal_force)
                settled_gaps.append(gap_mm)
            if render:
                from PIL import Image

                from tools.record_law_videos import hud

                renderer.update_scene(data, camera=camera)
                image = Image.fromarray(renderer.render())
                detail = (f"t = {data.time:.3f} s | droop = {1000 * (target - data.qpos[0]):.3f} mm"
                          f" | gap = {gap_mm:+.3f} mm")
                prediction = f"Static prediction = {laws.sag_mm(mass + payload_mass, stiffness):.3f} mm"
                emit(hud(image, "#184", f"External load | k = {stiffness:g} N/m", detail, prediction).tobytes())
                frame += 1
    row = dict(stiffness=stiffness, dt_s=dt, droop_mm=1000 * (target - float(data.qpos[0])),
               contact_force_N=float(np.mean(settled_forces)),
               steady_payload_gap_mm=float(np.mean(settled_gaps)), ideal_payload_gap_mm=0.0)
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
                     load_checks(rows), [],
                     rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
