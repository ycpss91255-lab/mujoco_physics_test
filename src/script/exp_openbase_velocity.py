import argparse
from contextlib import nullcontext
import hashlib
import math
import os
import statistics
from pathlib import Path
import xml.etree.ElementTree as ET

from .common.engine_version import engine_version
from .common.schema import result, write

REQUIRES_LOCAL_MODELS = True

WHEELS = ("left", "back", "right")
JOINTS = tuple(f"{wheel}_rim_joint" for wheel in WHEELS)
MODEL = Path("tmp/mujoco_physics_test-150/openbase.xml")
CASES = {
    "left": (True, (5, 0, 0)),
    "back": (True, (0, 5, 0)),
    "right": (True, (0, 0, 5)),
    "combined": (True, (5, 5, 5)),
    "fixed_combined": (False, (5, 5, 5)),
}
SUBSTEPS = 10
DT = 1 / (60 * SUBSTEPS)
STEPS = 400 * SUBSTEPS
WARMUP_STEPS = 120 * SUBSTEPS
TAIL_STEPS = 60 * SUBSTEPS
TOLERANCE = 0.25
GROUNDED_GAIN = 0.02
FIXED_GAIN = 1000
SIZE = (768, 432)


def model_path():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / MODEL


def settling_time(times, errors, tolerance):
    start = None
    for time, error in reversed(list(zip(times, errors, strict=True))):
        if abs(error) > tolerance:
            break
        start = time
    return start


def drive_model(source, grounded):
    import mujoco

    root = ET.parse(source).getroot()
    compiler = root.find("compiler")
    compiler.set("meshdir", str((source.parent / compiler.get("meshdir")).resolve()))
    root.find("option").attrib.update(timestep=str(DT), integrator="implicitfast")
    base = root.find("./worldbody/body[@name='base_link']")
    base.set("pos", "0 0 .025" if grounded else "0 0 .035")
    if not grounded:
        base.remove(base.find("freejoint"))
    actuators = ET.SubElement(root, "actuator")
    gain = GROUNDED_GAIN if grounded else FIXED_GAIN
    for group, joint in enumerate(JOINTS):
        ET.SubElement(actuators, "velocity", name=joint, joint=joint, kv=str(gain), group=str(group))
    return mujoco.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))


def wheel_geometry(model, data):
    import numpy as np

    rows, radii = [], []
    origin = data.xpos[model.body("base_link").id]
    for joint in JOINTS:
        index = model.joint(joint).id
        axle = data.xaxis[index]
        hub = data.xanchor[index]
        tangent = np.cross(axle, (0, 0, 1))
        rows.append([*tangent[:2], np.cross(hub - origin, tangent)[2]])

        rim = model.jnt_bodyid[index]
        geoms = np.flatnonzero((model.geom_bodyid == rim)
                               | (model.body_parentid[model.geom_bodyid] == rim))
        radius = 0
        for geom in geoms:
            mesh = model.geom_dataid[geom]
            start, count = model.mesh_vertadr[mesh], model.mesh_vertnum[mesh]
            vertices = model.mesh_vert[start:start + count]
            offsets = vertices @ data.geom_xmat[geom].reshape(3, 3).T + data.geom_xpos[geom] - hub
            radius = max(radius, float(np.linalg.norm(np.cross(offsets, axle), axis=1).max()))
        radii.append(radius)
    return np.array(rows), np.array(radii)


def yaw_errors(samples):
    errors = [sample["body_twist"][2] - sample["wheel_predicted_twist"][2] for sample in samples]
    return statistics.fmean(errors), statistics.pstdev(errors)


def summarize(samples, targets, grounded):
    import numpy as np

    bias, deviation = yaw_errors(samples[-TAIL_STEPS:]) if grounded else (None, None)
    times = [sample["t_s"] for sample in samples]
    velocities = np.array([sample["wheel_radps"] for sample in samples])
    measured = np.array([sample["body_twist"] for sample in samples])[-TAIL_STEPS:]
    predicted = (np.array([sample["wheel_predicted_twist"] for sample in samples])[-TAIL_STEPS:]
                 if grounded else None)
    return {
        "wheel_mean_radps": velocities[-TAIL_STEPS:].mean(axis=0).tolist(),
        "settling_s": {
            wheel: settling_time(times, velocities[:, index] - target, TOLERANCE)
            for index, (wheel, target) in enumerate(zip(WHEELS, targets, strict=True)) if target
        },
        "passive_peak_abs_radps": {
            wheel: float(np.abs(velocities[:, index]).max())
            for index, (wheel, target) in enumerate(zip(WHEELS, targets, strict=True)) if not target
        },
        "mean_body_twist": measured.mean(axis=0).tolist(),
        "mean_wheel_predicted_twist": predicted.mean(axis=0).tolist() if grounded else None,
        "yaw_bias_radps": bias,
        "yaw_error_std_radps": deviation,
        "twist_rmse": np.sqrt(np.mean((measured - predicted)**2, axis=0)).tolist() if grounded else None,
        "floor_contact_fraction": sum(sample["floor_contact"] for sample in samples) / len(samples),
    }


def trial(source, name, grounded, targets, emit=None, frame_hashes=None):
    import mujoco
    import numpy as np

    model = drive_model(source, grounded)
    data = mujoco.MjData(model)
    angles = [model.joint(joint).qposadr[0] for joint in JOINTS]
    dofs = [model.joint(joint).dofadr[0] for joint in JOINTS]
    base = model.body("base_link").id
    floor = model.geom("floor").id
    mujoco.mj_forward(model, data)
    rows, radii = wheel_geometry(model, data)
    forward = np.linalg.solve(rows, np.diag(radii))
    if grounded:
        mujoco.mj_step(model, data, nstep=WARMUP_STEPS)
    data.time = 0
    model.opt.disableactuator = sum(1 << group for group, target in enumerate(targets) if not target)
    data.ctrl[:] = targets
    target_prediction = forward @ targets
    velocity = np.zeros(6)
    camera = mujoco.MjvCamera()
    camera.distance, camera.elevation, camera.azimuth = 0.30, -35, 135
    samples = []
    arms = [[] for _ in JOINTS]
    rims = [model.jnt_bodyid[model.joint(joint).id] for joint in JOINTS]
    context = mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]) if emit else nullcontext()
    with context as renderer:
        for index in range(STEPS):
            mujoco.mj_step(model, data)
            mujoco.mj_forward(model, data)
            wheels = data.qvel[dofs]
            mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_XBODY, base, velocity, 0)
            rotation = data.xmat[base].reshape(3, 3)
            yaw = math.atan2(rotation[1, 0], rotation[0, 0])
            cosine, sine = math.cos(yaw), math.sin(yaw)
            twist = [cosine * velocity[3] + sine * velocity[4],
                     -sine * velocity[3] + cosine * velocity[4], velocity[2]]
            contacts = data.contact.geom[:data.ncon]
            if grounded and index >= STEPS - TAIL_STEPS:
                for contact in data.contact:
                    if floor not in contact.geom:
                        continue
                    geom = contact.geom[1] if contact.geom[0] == floor else contact.geom[0]
                    body = model.geom_bodyid[geom]
                    wheel = rims.index(body if body in rims else model.body_parentid[body])
                    x, y, _ = rotation.T @ (contact.pos - data.xpos[base])
                    arms[wheel].append(x * rows[wheel, 1] - y * rows[wheel, 0])
            samples.append({
                "t_s": data.time,
                "wheel_radps": wheels.tolist(),
                "body_twist": twist,
                "wheel_predicted_twist": (forward @ wheels).tolist() if grounded else None,
                "floor_contact": bool(np.any(contacts == floor)),
            })
            if renderer is not None and (index + 1) % SUBSTEPS == 0:
                from PIL import Image
                from tools.record_law_videos import hud

                camera.lookat[:] = data.xpos[base]
                renderer.update_scene(data, camera=camera)
                pixels = renderer.render()
                speed = " / ".join(f"{value:+.2f}" for value in wheels)
                command = " / ".join(f"{value:g}" if value else "off" for value in targets)
                image = hud(Image.fromarray(pixels), "OpenBase velocity", name.replace("_", " "),
                            f"L / B / R (rad/s)   Target {command}   Measured {speed}",
                            f"Body yaw rate: {twist[2]:+.2f} rad/s | t = {data.time:.2f} s")
                encoded = image.tobytes()
                frame_hashes.append({
                    "case": name, "tick": index + 1,
                    "wheel_angle_rad": data.qpos[angles].tolist(),
                    "render_sha256": hashlib.sha256(pixels).hexdigest(),
                    "encoder_input_sha256": hashlib.sha256(encoded).hexdigest(),
                })
                emit(encoded)
    summary = summarize(samples, targets, grounded)
    if grounded and all(arms):
        contact_rows = rows.copy()
        contact_rows[:, 2] = [np.mean(values) for values in arms]
        adjusted = np.linalg.solve(contact_rows, radii * summary["wheel_mean_radps"])
        summary["mean_contact_arms_m"] = contact_rows[:, 2].tolist()
        summary["contact_arm_yaw_bias_radps"] = float(summary["mean_body_twist"][2] - adjusted[2])
    return {
        "case": name, "grounded": grounded, "target_radps": targets,
        "rolling_radius_m": radii.tolist(), "inverse_kinematic_rows": rows.tolist(),
        "nominal_target_twist": target_prediction.tolist() if grounded else None,
        **summary, "samples": samples,
    }


def twist_laws(rows):
    tolerance = [0.006, 0.006, 0.12]
    laws = []
    for row in rows:
        if not row["grounded"]:
            continue
        for reference in ("mean_wheel_predicted_twist", "nominal_target_twist"):
            errors = [actual - expected for actual, expected in
                      zip(row["mean_body_twist"], row[reference], strict=True)]
            laws.append({"id": f"{row['case']}.{reference}", "error": errors,
                         "absolute_tolerance": tolerance,
                         "pass": all(abs(e) <= t for e, t in zip(errors, tolerance, strict=True))})
    return laws


def checks(rows):
    return [
        {"id": f"{row['case']}.wheel_attainment", "pass": all(
            time is not None and time <= (STEPS - TAIL_STEPS + 1) * DT
            for time in row["settling_s"].values())}
        for row in rows
    ] + [
        {"id": f"{row['case']}.floor_contact",
         "pass": (row["floor_contact_fraction"] > 0.95 if row["grounded"]
                  else row["floor_contact_fraction"] == 0)}
        for row in rows
    ]


def main():
    parser = argparse.ArgumentParser(description="Drive and read back the staged OpenBase rims.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    source = model_path()
    if not source.is_file():
        parser.error(f"needs local models: {MODEL} under ISAAC_TEST_MODELS")
    context = nullcontext()
    if args.video:
        from tools.record_law_videos import encoder

        context = encoder(args.video, SIZE)
    frame_hashes = []
    with context as emit:
        rows = [trial(source, name, grounded, targets, emit, frame_hashes)
                for name, (grounded, targets) in CASES.items()]
    payload = result(
        "150", "mujoco", engine_version(), "src/script/exp_openbase_velocity.py",
        {"dt_s": DT, "steps_per_case": STEPS, "physics_steps_per_video_frame": SUBSTEPS,
         "wheel_order": WHEELS,
         "ground_warmup_steps": WARMUP_STEPS, "steady_window_steps": TAIL_STEPS,
         "settling_band_radps": TOLERANCE, "velocity_gain_nm_s_per_rad": {
             "grounded": GROUNDED_GAIN, "fixed": FIXED_GAIN},
         "model": MODEL.as_posix(), "model_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
         "twist_units": ["m/s", "m/s", "rad/s"]},
        {"cases": rows, "video_source_frames": frame_hashes}, twist_laws(rows), checks(rows),
        ["Grounded trials leave uncommanded rims passive. The kinematic reference assumes no slip "
         "along the drive tangent and uses each mesh's outer rolling radius."],
        rendered=bool(args.video))
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
