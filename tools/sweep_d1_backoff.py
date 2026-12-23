import argparse
import itertools
from pathlib import Path
import json

import mujoco
import numpy as np

from src.script.common import drive, interaction, laws, schema


def contact_sample(model, data):
    cube = data.body("cube")
    cube_id = cube.id
    cube_geom, plate_geom = model.geom("cube").id, model.geom("plate").id
    rotation = cube.xmat.reshape(3, 3)
    velocity = np.zeros(6)
    mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_XBODY, cube_id, velocity, 0)
    plate_force = np.zeros(3)
    wrench = np.zeros(6)
    tangent_speeds = []
    for index, contact in enumerate(data.contact):
        if contact.efc_address < 0 or {contact.geom1, contact.geom2} != {plate_geom, cube_geom}:
            continue
        mujoco.mj_contactForce(model, data, index, wrench)
        force = contact.frame.reshape(3, 3).T @ wrench[:3]
        plate_force += force if contact.geom2 == cube_geom else -force
        point_velocity = velocity[3:] + np.cross(velocity[:3], contact.pos - cube.xpos)
        tangent_speeds.append(point_velocity[2])
    floor_force = data.qfrc_constraint[model.body("cube").dofadr[0]:][:3] - plate_force
    pitch = np.arctan2(rotation[0, 2], rotation[2, 2])
    return np.r_[plate_force, floor_force, velocity[3], pitch], tangent_speeds


def run(k, lane, dt_scale=1.0, solref=interaction.PLATE_SOLREF, solimp=interaction.PLATE_SOLIMP,
        condim=3, dt=None):
    dt = drive.stable_step(k, 1) * dt_scale if dt is None else dt
    samples, tangent_speeds = [], []

    def observe(t, model, data):
        if 3 <= t < 5:
            row, speeds = contact_sample(model, data)
            samples.append(row)
            tangent_speeds.extend(speeds)

    point = interaction.push_point(k, lane, dt=dt, plate_condim=condim,
                                   plate_solref=solref, plate_solimp=solimp, observe_step=observe)
    means = np.mean(samples, axis=0)
    point["plate_contact"] = dict(condim=condim, solref=solref, solimp=solimp,
                                  dt_scale=dt / drive.stable_step(k, 1))
    point["force_balance"] = dict(
        samples=len(samples), plate_on_cube_xyz_N=means[:3].tolist(),
        floor_on_cube_xyz_N=means[3:6].tolist(), cube_speed_mps=float(means[6]),
        cube_pitch_rad=float(means[7]),
        cube_contact_vertical_speed_mean_mps=float(np.mean(tangent_speeds)),
        cube_contact_vertical_speed_rms_mps=float(np.sqrt(np.mean(np.square(tangent_speeds)))),
        servo_backoff_force_N=k * point["cube"]["force_window_backoff_mm"] / 1000,
        floor_drag_plus_damping_N=float(-means[3] + 0.2 * means[6]),
        measured_normal_prediction_mm=float(1000 * (0.5 * means[5] + 0.2 * means[6]) / k))
    return point


def sweep():
    for lane, k in itertools.product(interaction.DRIVE_LANES, interaction.STIFFNESSES):
        yield run(k, lane)
    for k in interaction.STIFFNESSES:
        yield run(k, "noFF", condim=1)
        for scale, tau in itertools.product((1.0, 0.5), (0.002, 0.004, 0.008)):
            if (scale, tau) != (1.0, 0.004):
                yield run(k, "noFF", dt_scale=scale, solref=(tau, 1))
    high = interaction.STIFFNESSES[-1]
    yield run(high, "noFF", dt_scale=0.25)
    yield run(high, "noFF", solimp=(0.9999, 0.9999, 0.001))
    for damping in (0.5, 2):
        yield run(high, "noFF", solref=(0.004, damping))
    yield run(1_000_000, "noFF", dt=drive.stable_step(high, 1))


def build_result(rows):
    baseline = [{key: value for key, value in row.items()
                 if key not in {"run_env", "engine_version", "plate_contact", "force_balance"}}
                for row in rows[:len(interaction.DRIVE_LANES) * len(interaction.STIFFNESSES)]]
    params, data = interaction.push_summary(baseline)
    params["gravity"] = laws.G
    data["backoff_investigation"] = dict(
        command="python -m tools.sweep_d1_backoff test/results/D1.json",
        chart="doc/experiments/charts/assets/D1-backoff-sweep.png",
        finding="Plate friction adds downward load and increases floor drag.",
        baseline_timestep_rule="min(0.001, 0.1 * sqrt(1 / stiffness))",
        primary_window="First contact plus 0.5 s to the end of the ramp (exclusive)",
        uncertainty="Range of four adjacent means with paired loaded and unloaded steps",
        relative_error="Absolute error divided by prediction magnitude, null for zero prediction",
        relative_target_fraction=0.15, late_window_s=[4.5, 5], force_window_s=[3, 5],
        force_sampling="Every solve with pre-integration contact-point velocity",
        sweep=[{key: value for key, value in row.items() if key != "contact_series"}
               for row in rows])
    return schema.result("D1", "mujoco", {"mujoco": mujoco.__version__},
                         "tools/sweep_d1_backoff.py", params, data, laws.grade("D1", params, data), [])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.out.suffix == ".jsonl":
        with args.out.open("w") as output:
            env = schema.run_env({"mujoco": mujoco.__version__})
            for point in sweep():
                print(json.dumps(point | {"run_env": env}, allow_nan=False),
                      file=output, flush=True)
    else:
        schema.write(args.out, build_result(list(sweep())))


if __name__ == "__main__":
    main()
