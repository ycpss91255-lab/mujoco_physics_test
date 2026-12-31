import argparse
import json
from math import atan2, cos, pi, sin
from pathlib import Path

import mujoco
import numpy as np

if __package__:
    from .common.drive import critical_damping
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common.drive import critical_damping
    from common.engine_version import engine_version
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = False
MODEL_FREE_LANES = (("160-articulation-realization",),)

FPS = 60
SUBSTEPS = 10
STEPS = 600
MASS = 10
GRAVITY = 9.81
TARGET = 0.3
GAINS = (5000, 10000, 100000, 500000, 1000000)
LOWER_LIMIT = -2.0
UPPER_LIMIT = 0.5
LIMIT_TARGET = 2.0
EFFORT = 1e6
HEIGHT = 0.6


def model_data(bodies, *, gravity=GRAVITY, actuator="", equality=""):
    model = mujoco.MjModel.from_xml_string(f"""
    <mujoco>
      <option timestep="{1 / (FPS * SUBSTEPS)}" gravity="0 0 {-gravity}"
              integrator="implicitfast" solver="Newton"/>
      <visual><global offwidth="640" offheight="360"/></visual>
      <worldbody>
        <geom type="plane" size="2 2 .1" rgba=".19 .24 .30 1" contype="0" conaffinity="0"/>
        {bodies}
      </worldbody>
      <actuator>{actuator}</actuator>
      <equality>{equality}</equality>
    </mujoco>
    """)
    return model, mujoco.MjData(model)


def ramp(step):
    return (1 - cos(pi * min(step / FPS, 1))) / 2


def drive_trial(stiffness, capture=None, *, hybrid=False, moving=True, target=TARGET):
    base = '<geom type="box" size=".19 .16 .06" rgba=".26 .66 .87 1"/>'
    payload = f'<geom type="box" size=".13 .13 .09" mass="{MASS}" rgba=".96 .64 .22 1"/>'
    joint = f'<joint name="lift" type="slide" axis="0 0 1" range="{LOWER_LIMIT} {UPPER_LIMIT}" solreflimit=".004 1" solimplimit=".999 .9999 .001"/>'
    actuator = ""
    if stiffness is None:
        bodies = f"""
        <body name="base" pos="0 0 .13">{base}</body>
        <body name="carriage" mocap="true" pos="0 0 {HEIGHT}">{payload}</body>
        """
    else:
        arm = """
        <body name="arm">
          <joint name="hinge" axis="0 1 0" damping=".5"/>
          <geom type="capsule" fromto="0 0 0 0 0 -.28" size=".036" mass="1" rgba=".38 .87 .64 1"/>
        </body>
        """ if hybrid else ""
        mocap = 'mocap="true"' if hybrid else ""
        bodies = f"""
        <body name="base" {mocap} pos="0 0 .13">
          {base}
          <body name="carriage" pos="0 0 {HEIGHT - .13}">
            {joint}{payload}{arm}
          </body>
        </body>
        """
        damping = critical_damping(stiffness, MASS + int(hybrid))
        actuator = f'<position joint="lift" kp="{stiffness}" kv="{damping}" forcerange="{-EFFORT} {EFFORT}"/>'

    model, data = model_data(bodies, actuator=actuator)
    if hybrid:
        data.joint("hinge").qpos[0] = 0.65
    trace = {name: [] for name in ("time_s", "target_m", "droop_m", "transverse_error_m",
                                    "limit_violation_m", "base_x_m", "base_y_m", "yaw_rad",
                                    "hinge_rad")}
    if target > UPPER_LIMIT:
        trace["tick_peak_violation_m"] = []
    peak_effort = peak_violation = saturated = 0
    for step in range(1, STEPS + 1):
        command = target * ramp(step)
        if stiffness is None:
            data.mocap_pos[0, 2] = HEIGHT + command
        else:
            data.ctrl[0] = command
            if hybrid:
                phase = 2 * pi * min(step / (3 * FPS), 1) if moving else 0
                yaw = .4 * sin(phase)
                data.mocap_pos[0, :2] = .3 * sin(phase), .1 * (1 - cos(phase))
                data.mocap_quat[0] = cos(yaw / 2), 0, 0, sin(yaw / 2)
        if target > UPPER_LIMIT:
            tick_peak = 0.
            for _ in range(SUBSTEPS):
                mujoco.mj_step(model, data)
                effort = abs(float(data.actuator_force[0]))
                peak_effort = max(peak_effort, effort)
                saturated += int(effort >= EFFORT)
                tick_peak = max(tick_peak, float(data.qpos[0]) - UPPER_LIMIT,
                                LOWER_LIMIT - float(data.qpos[0]))
            trace["tick_peak_violation_m"].append(tick_peak)
            peak_violation = max(peak_violation, tick_peak)
        else:
            mujoco.mj_step(model, data, nstep=SUBSTEPS)
        mujoco.mj_kinematics(model, data)
        carriage = data.body("carriage").xpos
        base_pos = data.body("base").xpos
        displacement = float(carriage[2] - HEIGHT)
        trace["time_s"].append(step / FPS)
        trace["target_m"].append(command)
        trace["droop_m"].append(command - displacement)
        trace["transverse_error_m"].append(float(np.linalg.norm(carriage[:2] - base_pos[:2])))
        trace["limit_violation_m"].append(max(0., displacement - UPPER_LIMIT, LOWER_LIMIT - displacement))
        if hybrid:
            trace["base_x_m"].append(float(carriage[0]))
            trace["base_y_m"].append(float(carriage[1]))
            quat = data.body("carriage").xquat
            trace["yaw_rad"].append(2 * atan2(quat[3], quat[0]))
            trace["hinge_rad"].append(float(data.joint("hinge").qpos[0]))
        if capture and step <= (3 * FPS if hybrid else FPS):
            capture(step, model, data)
    summary = {
        "stiffness_n_per_m": stiffness,
        "settled_droop_m": float(np.mean(trace["droop_m"][-FPS:])),
        "predicted_droop_m": (
            None if target > UPPER_LIMIT else (MASS + int(hybrid)) * GRAVITY / stiffness
            if stiffness else 0.
        ),
        "peak_tracking_error_m": max(abs(droop) for droop in trace["droop_m"]),
        "transverse_error_m": max(trace["transverse_error_m"]),
        "peak_limit_violation_m": max(trace["limit_violation_m"]),
        "settled_limit_violation_m": float(np.mean(trace["limit_violation_m"][-FPS:])),
    }
    if target > UPPER_LIMIT:
        summary.update(overcommand_m=target - UPPER_LIMIT, peak_effort_n=peak_effort,
                       saturated_steps=saturated, peak_limit_violation_m=peak_violation)
    if hybrid:
        summary.update(
            x_span_m=float(np.ptp(trace["base_x_m"])),
            y_span_m=float(np.ptp(trace["base_y_m"])),
            yaw_span_rad=float(np.ptp(trace["yaw_rad"])),
            settled_sub_mm=abs(summary["settled_droop_m"]) < .001,
            hinge_excursion_rad=max(trace["hinge_rad"]) - min(trace["hinge_rad"]),
        )
    return summary, {key: values for key, values in trace.items() if values}


def interface_trial(welded, capture=None):
    bodies = """
      <body name="pusher" mocap="true" pos="-.2 0 .2">
        <geom type="box" size=".1 .15 .1" rgba=".26 .66 .87 1" condim="1"/>
      </body>
      <body name="slider" pos="0 0 .2">
        <joint name="slide" type="slide" axis="1 0 0" stiffness="100" damping="20"/>
        <geom type="box" size=".1 .1 .1" mass="1" rgba=".96 .64 .22 1" condim="1"/>
      </body>
    """
    equality = '<weld body1="pusher" body2="slider"/>' if welded else ""
    model, data = model_data(bodies, gravity=0, equality=equality)
    if welded:
        model.geom_contype[1:] = 0
        model.geom_conaffinity[1:] = 0
    wrench = np.zeros(6)
    minimum_normal = float("inf")
    trace = {name: [] for name in ("time_s", "force_n", "balance_n", "normal_force_n", "gap_m",
                                   "pusher_displacement_m", "slider_displacement_m")}
    for step in range(1, 3 * FPS + 1):
        start_velocity = float(data.qvel[0])
        force = normal_sum = resistance = 0.
        for substep in range(1, SUBSTEPS + 1):
            tick = step - 1 + substep / SUBSTEPS
            command = .15 * ramp(tick) if tick <= FPS else .15 - .30 * ramp((tick - FPS) / 2)
            data.mocap_pos[0, 0] = -.2 + command
            resistance += 100 * data.qpos[0]
            mujoco.mj_step(model, data)
            resistance += 20 * data.qvel[0]
            force += data.qfrc_constraint[0]
            for index in range(data.ncon):
                mujoco.mj_contactForce(model, data, index, wrench)
                normal = float(wrench[0])
                minimum_normal = min(minimum_normal, normal)
                normal_sum += normal
        mujoco.mj_kinematics(model, data)
        trace["time_s"].append(step / FPS)
        trace["force_n"].append(float(force / SUBSTEPS))
        trace["balance_n"].append(float((data.qvel[0] - start_velocity) * FPS + resistance / SUBSTEPS))
        trace["normal_force_n"].append(normal_sum / SUBSTEPS)
        trace["gap_m"].append(float(data.body("slider").xpos[0] - command))
        trace["pusher_displacement_m"].append(command)
        trace["slider_displacement_m"].append(float(data.joint("slide").qpos[0]))
        if capture:
            capture(step, model, data)
    retreat = trace["force_n"][FPS:]
    separated = [abs(force) for force, gap in zip(retreat, trace["gap_m"][FPS:]) if gap > 1e-4]
    return {
        "interface": "weld" if welded else "contact",
        "peak_forward_force_n": max(trace["force_n"][:FPS]),
        "min_normal_force_n": minimum_normal if np.isfinite(minimum_normal) else None,
        "peak_force_balance_error_n": max(abs(a - b) for a, b in zip(trace["force_n"], trace["balance_n"])),
        "retreat_peak_force_n": max(retreat),
        "retreat_min_force_n": min(retreat),
        "separated_retreat_steps": len(separated),
        "separated_retreat_force_max_n": max(separated, default=None),
        "peak_penetration_m": max(0., -min(trace["gap_m"])) if not welded else None,
    }, trace


def carry_trial(gain, acceleration, capture=None):
    bodies = """
      <body name="base" pos="0 0 .65">
        <joint type="slide" axis="1 0 0"/>
        <geom type="box" size=".19 .12 .05" mass="100" rgba=".26 .66 .87 1"/>
        <body name="arm">
          <joint name="hold" axis="0 1 0"/>
          <geom type="capsule" fromto="0 0 0 0 0 -.4" size=".015" mass="0"/>
          <geom type="box" pos="0 0 -.4" size=".1 .1 .1" mass="2" rgba=".96 .64 .22 1"/>
        </body>
      </body>
    """
    damping = critical_damping(gain, 2 * (.4**2 + .2**2 / 6))
    actuator = f'<position joint="hold" kp="{gain}" kv="{damping}"/>'
    model, data = model_data(bodies, actuator=actuator)
    trace = {"time_s": [], "base_x_m": [], "hinge_rad": []}
    half = FPS // 2
    for tick in range(5 * half):
        direction = 1 if tick < half else -1 if 2 * half <= tick < 3 * half else 0
        data.qfrc_applied[0] = model.body_mass.sum() * acceleration * direction
        mujoco.mj_step(model, data, nstep=SUBSTEPS)
        trace["time_s"].append((tick + 1) / FPS)
        trace["base_x_m"].append(float(data.qpos[0]))
        trace["hinge_rad"].append(float(data.qpos[1]))
        if capture and tick < 3 * half:
            capture(tick + 1, model, data)
    angles = np.abs(trace["hinge_rad"])
    return {
        "gain_nm_per_rad": gain,
        "acceleration_m_s2": acceleration,
        "travel_m": trace["base_x_m"][-1],
        "static_prediction_rad": .8 * acceleration / (gain + .8 * GRAVITY),
        "peak_accel_rad": float(max(angles[:half])),
        "peak_decel_rad": float(max(angles[2 * half:3 * half])),
        "residual_rad": float(angles[-1]),
    }, trace


def run(record=lambda label: None):
    drives, traces = [], {}
    for gain in (None, *GAINS):
        label = "L2 mocap" if gain is None else f"Drive {gain:g} N/m"
        capture = record(label) if gain in (None, GAINS[0], GAINS[-1]) else None
        summary, traces[label] = drive_trial(gain, capture)
        drives.append(summary)
    hybrid, traces["Mocap base and dynamic chain"] = drive_trial(
        GAINS[2], record("Mocap base and dynamic chain"), hybrid=True)
    _, control = drive_trial(GAINS[2], hybrid=True, moving=False)
    traces["Stationary control"] = control
    moving = traces["Mocap base and dynamic chain"]
    for metric, key in (("hinge_delta_vs_static_rad", "hinge_rad"), ("lift_delta_vs_static_m", "droop_m")):
        hybrid[metric] = max(abs(a - b) for a, b in zip(moving[key], control[key]))
    limit, traces["Prismatic limit"] = drive_trial(GAINS[2], record("Prismatic limit"), target=LIMIT_TARGET)
    interfaces = []
    for welded, label in ((False, "Contact"), (True, "Weld")):
        summary, traces[label] = interface_trial(welded, record(label))
        interfaces.append(summary)
    carry = []
    for gain in (1000, 10000):
        for acceleration in (2, 5):
            label = f"Held hinge K={gain} a={acceleration}"
            capture = record(label) if gain == 1000 and acceleration == 5 else None
            summary, traces[label] = carry_trial(gain, acceleration, capture)
            carry.append(summary)
    return {"base_carry": carry, "drives": drives, "hybrid": hybrid, "limit": limit, "interfaces": interfaces}, traces


def main():
    parser = argparse.ArgumentParser(description="Measure L2/L2.5/L3 realization on primitive fixtures.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    measurements, traces = run()
    drives = measurements["drives"]
    contact, weld = measurements["interfaces"]
    hybrid = measurements["hybrid"]
    limit = measurements["limit"]
    laws = [{"id": "static_load_over_stiffness", "pass": all(
        abs(lane["settled_droop_m"] / lane["predicted_droop_m"] - 1) < .01
        for lane in [*drives[1:], hybrid]
    )}]
    checks = [
        {"id": "held_hinge_under_acceleration", "pass": all(
            abs(lane["travel_m"] - .5 * lane["acceleration_m_s2"]) < .001
            and abs(lane["peak_accel_rad"] / lane["static_prediction_rad"] - 1) < .02
            and abs(lane["peak_decel_rad"] / lane["peak_accel_rad"] - 1) < .01
            and lane["residual_rad"] < 1e-6 for lane in measurements["base_carry"]
        )},
        {"id": "prescribed_pose", "pass": drives[0]["peak_tracking_error_m"] < 1e-12},
        {"id": "prismatic_axis", "pass": max(lane["transverse_error_m"] for lane in drives) < 1e-10},
        {"id": "prismatic_limit", "pass": 0 <= limit["settled_limit_violation_m"] < .001
         and limit["peak_limit_violation_m"] < .005 and limit["saturated_steps"] == 0},
        {"id": "unilateral_contact", "pass": contact["peak_forward_force_n"] > 1
         and contact["min_normal_force_n"] is not None and contact["min_normal_force_n"] >= 0 and contact["retreat_min_force_n"] >= -1e-10
         and contact["separated_retreat_steps"] > 0 and contact["separated_retreat_force_max_n"] == 0
         and max(contact["peak_force_balance_error_n"], weld["peak_force_balance_error_n"]) < 1e-8
         and weld["retreat_min_force_n"] < -1},
        {"id": "se2_pose_without_inertial_coupling", "pass": hybrid["x_span_m"] > .5
         and hybrid["y_span_m"] > .1 and hybrid["yaw_span_rad"] > .5
         and hybrid["hinge_delta_vs_static_rad"] < 1e-10 and hybrid["lift_delta_vs_static_m"] < 1e-10
         and hybrid["hinge_excursion_rad"] > .1},
    ]
    payload = result(
        "160-articulation-realization", "mujoco", engine_version(),
        "src/script/exp_l2_l3_articulation_realization.py",
        {"outer_dt_s": 1 / FPS, "substeps": SUBSTEPS, "drive_steps": STEPS, "payload_kg": MASS,
         "target_m": TARGET, "gravity_m_per_s2": GRAVITY, "solver": "Newton",
         "integrator": "implicitfast", "prismatic_limit_m": [LOWER_LIMIT, UPPER_LIMIT], "limit_target_m": LIMIT_TARGET,
         "effort_cap_n": EFFORT, "hybrid_y_amplitude_m": .1, "hybrid_yaw_amplitude_rad": .4,
         "carry_base_kg": 100, "carry_arm_kg": 2, "carry_offset_m": .4,
         "carry_accel_cruise_decel_settle_s": [.5, .5, .5, 1],
         "contact_slider_mass_kg": 1, "contact_spring_n_per_m": 100,
         "contact_damping_n_s_per_m": 20, "contact_advance_s": 1, "contact_retreat_s": 2,
         "hybrid_base_amplitude_m": .3, "hybrid_base_period_s": 3, "hybrid_arm_mass_kg": 1},
        measurements, laws, checks,
        differences=["Mocap parenting changes world pose without transmitting inertial load to the hinge."],
        artifacts={"png": ["doc/experiments/charts/assets/160-articulation-realization.png"],
                   "mp4": "160-articulation-realization.mp4", "trace": args.trace.name if args.trace else None},
    )
    write(args.out, payload)
    if args.trace:
        traces["run_env"] = payload["run_env"]
        args.trace.write_text(json.dumps(traces, allow_nan=False) + "\n")
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
