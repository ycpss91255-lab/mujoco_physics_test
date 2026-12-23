"""Finite-stiffness push and carry experiments."""


from math import ceil

import mujoco
import numpy as np

from . import drive, l2, laws
from .contact_runs import FLOOR, _box, _cube, _linear_damping


STIFFNESSES = (10000, 100000, 1000000, 10000000)
DRIVE_LANES = ("noFF", "FF")
SWEEP, SETTLE, WARMUP = 5, 2, 1
PLATE_SOLREF = (0.004, 1)
PLATE_SOLIMP = (0.99, 0.9999, 0.001)
FINE_TIMESTEP = 0.004166667
CARRY_ACCELERATION = 0.75


def command(t, mode, sweep=SWEEP):
    if mode == "push":
        return min(2, 0.4*t), 0.4 if t < SWEEP else 0
    midpoint = sweep / 2
    up, down = min(t, midpoint), min(max(t-midpoint, 0), midpoint)
    return CARRY_ACCELERATION*(up**2/2 + midpoint*down - down**2/2), CARRY_ACCELERATION*(up-down)


def trial(k, lane, mode, with_cube=True, dt=None, capture=None, matched=False, *,
          plate_condim=3, plate_solref=PLATE_SOLREF, plate_solimp=PLATE_SOLIMP, observe_step=None,
          sweep=SWEEP, step_end_feed_forward=True, payload_linear_damping=0, contact_forces=None):
    dt = drive.stable_step(k, 1) if dt is None else dt
    damping = drive.critical_damping(k, 1)
    carry = mode == "carry"
    solref = " ".join(map(str, plate_solref))
    solimp = " ".join(map(str, plate_solimp))
    plate = _box("plate", "1 .3 .1" if carry else ".05 .5 .3", 1, 0.5,
                 f'condim="{plate_condim}" contype="2" conaffinity="2" priority="1" '
                 f'solref="{solref}" solimp="{solimp}"', "0.15 0.45 0.9 1")
    z = 0.6 if carry else 0.32
    bodies = FLOOR + f'''<body name="plate" pos="0 0 {z}">
        <joint name="plate" type="slide" axis="1 0 0"/>{plate}</body>'''
    if with_cube:
        bodies += _cube("0 0 .8" if carry else "1 0 .15",
                        0.1 if carry else 0.15, 1, 0.5, payload_linear_damping if carry else 0.2)
    if capture:
        bodies = bodies.replace('type="plane"', 'type="plane" material="grid"', 1)
        bodies = bodies.replace('</body>', """
            <geom type="box" pos=".02 -.502 .24" size=".03 .003 .025"
                  material="plate_edge" contype="0" conaffinity="0" mass="0"/>
        </body>""", 1)
        bodies += """<body name="reference" mocap="true" pos=".05 -.502 .56">
            <geom type="box" pos=".02 0 0" size=".02 .003 .025"
                  material="marker" contype="0" conaffinity="0"/>
            <camera name="gap" pos="0 -1 0" xyaxes="1 0 0 0 0 1" fovy="6"/>
        </body>""" + capture.camera_xml
    actuators = drive.position("plate", k, 0) + f'<velocity joint="plate" kv="{damping}"/>'
    model = drive.model(bodies, actuators, dt, assets=capture.assets if capture else "",
                        visual=capture.visual if capture else "")
    if with_cube:
        _linear_damping(model, "cube")
    data = mujoco.MjData(model)
    plate_body = data.body("plate")
    if with_cube:
        cube = data.body("cube")
        cube_geom, plate_geom = model.geom("cube").id, model.geom("plate").id
        dof = int(model.body("cube").dofadr[0])
    for _ in range(drive.steps(WARMUP, dt)):
        mujoco.mj_step(model, data)
    l2.refresh_pose(model, data)
    start = float(cube.xpos[0]) if with_cube else 0.0
    measure_carry = carry and matched and with_cube
    start_relative = start - float(plate_body.xpos[0])
    settle_velocities = []
    same_instant_max = peak_relative_displacement = 0.0
    errors, disturbances = [], []
    first_contact, contacts = None, 0
    contact_errors = []
    force = np.zeros(6) if contact_forces is not None else None
    previous = data.body("cube").xpos.copy() if with_cube else None
    peak_speed = 0.0
    sweep_steps = drive.steps(sweep, dt)
    for tick in range(drive.steps(sweep+SETTLE, dt)):
        t = tick * dt
        x, v = command(t, mode, sweep)
        desired_velocity = command(t+dt, mode, sweep)[1] if carry and step_end_feed_forward else v
        data.ctrl[:] = x, desired_velocity if lane == "FF" else 0
        actual = float(plate_body.xpos[0])
        errors.append(1000*(x-actual))
        acceleration = CARRY_ACCELERATION if t < sweep/2 else -CARRY_ACCELERATION if t < sweep else 0
        disturbances.append((2*acceleration + (damping*v if lane == "noFF" else 0))/k)
        if capture and tick in capture.ticks:
            data.mocap_pos[0, 0] = x + 0.05
            mujoco.mj_forward(model, data)
            capture(t, model, data, x, actual, float(cube.xpos[0]), float(data.qvel[dof]),
                    sample_id=tick, in_contact=first_contact is not None)
        mujoco.mj_step(model, data)
        if observe_step is not None:
            observe_step(t, model, data)
        touched = with_cube and l2.touching(data, plate_geom, cube_geom)
        l2.refresh_pose(model, data)
        if matched:
            errors[-1] = abs(1000*(x-float(plate_body.xpos[0])))
        if measure_carry:
            end_x = float(plate_body.xpos[0])
            end_command = command((tick+1)*dt, mode, sweep)[0]
            same_instant_max = max(same_instant_max, abs(1000*(end_command-end_x)))
            if tick < sweep_steps:
                relative = float(cube.xpos[0]) - end_x
                if tick == sweep_steps - 1:
                    motion_end_lag = 1000*(end_x - (float(cube.xpos[0]) - start))
                peak_relative_displacement = max(peak_relative_displacement,
                                                 abs(1000*(relative-start_relative)))
            else:
                settle_velocities.append(1000 * float(data.joint("plate").qvel[0]))
        if with_cube:
            if matched and not carry:
                touched = plate_body.xpos[0]+0.05 >= cube.xpos[0]-0.15-0.02
            if touched:
                if contact_forces is not None:
                    normal_force = 0.0
                    for index in range(data.ncon):
                        contact = data.contact[index]
                        if {contact.geom1, contact.geom2} == {plate_geom, cube_geom}:
                            mujoco.mj_contactForce(model, data, index, force)
                            normal_force += float(force[0])
                    contact_forces[tick] = normal_force
                contact_errors.append(abs(errors[-1]))
                contacts += 1
                if first_contact is None:
                    first_contact = tick
            measured = (cube.xpos-previous)/dt if matched else data.qvel[dof:dof+3]
            peak_speed = max(peak_speed, float(np.linalg.norm(measured)))
            previous[:] = cube.xpos
    final_x = float(plate_body.xpos[0])
    row = dict(stiffness=k, damping=damping, dt_s=dt, drive_lane=lane,
               stable=not any(data.warning.number))
    if carry:
        travel = float(cube.xpos[0])-start
        lag = 1000*(final_x-travel)
        riding = bool(cube.xpos[2] > 0.45)
        ref = None
        if dt <= drive.stable_step(k, 1):
            response = laws.ode_response(disturbances, 2, k, damping, dt)
            ref = 1000 * max(map(abs, response))
        row.update(
            carrier=dict(travel_m=final_x, err_max_mm=max(map(abs, errors)),
                         err_plateau_mean_mm=float(np.mean(errors[int(0.15*sweep_steps):int(0.4*sweep_steps)])),
                         err_settle_mm=(float(np.mean(errors[sweep_steps:])) if matched
                                        else 1000*(command(sweep, mode, sweep)[0]-final_x)), err_ref_max_mm=ref),
            payload=dict(travel_m=travel, lag_mm=lag, final_z_m=float(cube.xpos[2]),
                         riding=riding, delivery_ok=riding and abs(lag)<1))
        if measure_carry:
            late = settle_velocities[len(settle_velocities)//2:]
            row["carrier"].update(
                err_same_instant_max_mm=same_instant_max,
                late_settle_peak_speed_mm_s=max(map(abs, late)) if row["stable"] else None)
            row["payload"].update(
                motion_end_lag_mm=motion_end_lag if row["stable"] else None,
                settle_drift_mm=lag-motion_end_lag if row["stable"] else None)
            if row["stable"] and all(min(window) < -1 and max(window) > 1
                                     for window in np.array_split(late, 4)):
                row["carrier"]["persistent_oscillation"] = True
            row["payload"]["peak_relative_displacement_mm"] = peak_relative_displacement
        return row
    stats = dict(max_lag_mm=max(errors), stable=row["stable"])
    if with_cube:
        stats.update(contact_frames=contacts, displacement_m=float(cube.xpos[0])-start,
                     peak_speed_mps=peak_speed, final_z_m=float(cube.xpos[2]))
        if matched:
            stats.update(max_contact_lag_mm=max(contact_errors, default=0),
                         settle_lag_mm=float(np.mean(errors[sweep_steps:])))
    steady_start = (first_contact or drive.steps(2, dt)) + drive.steps(0.5, dt)
    steady_start = min(steady_start, sweep_steps-1)
    return row, stats, errors, steady_start, sweep_steps


def window_errors(values, prediction, first, last, edges):
    means = [float(np.mean(values[a:b])) for a, b in zip(edges[:-1], edges[1:])]
    error = abs(float(np.mean(values[first:last])) - prediction)
    return dict(absolute_error_mm=error, relative_error=error / abs(prediction) if prediction else None,
                window_means_mm=means, window_spread_mm=max(means) - min(means))


def push_point(k, lane, dt=None, matched=False, *, observe_step=None,
               plate_condim=3, plate_solref=PLATE_SOLREF, plate_solimp=PLATE_SOLIMP):
    contact = dict(plate_condim=plate_condim, plate_solref=plate_solref, plate_solimp=plate_solimp)
    contact_forces = None if matched else {}
    row, cube, errors, first, last = trial(k, lane, "push", dt=dt, matched=matched,
                                          observe_step=observe_step, contact_forces=contact_forces, **contact)
    _, control, baseline, _, _ = trial(k, lane, "push", with_cube=False, dt=dt, matched=matched,
                                       **contact)
    if matched:
        cube["max_minus_max_mm"] = max(0, cube["max_contact_lag_mm"]-control["max_lag_mm"])
    predicted_lag = laws.ramp_lag_mm(0.4, 1, k) if lane == "noFF" else 0.0
    control.update(steady_lag_mm=float(np.mean(baseline[first:last])),
                   predicted_lag_mm=predicted_lag)
    cube.update(steady_lag_mm=float(np.mean(errors[first:last])),
                predicted_backoff_mm=laws.push_backoff_mm(0.5, 1, 0.2, 0.4, k))
    cube["contact_backoff_mm"] = cube["steady_lag_mm"] - control["steady_lag_mm"]
    paired = np.asarray(errors) - baseline
    edges = np.linspace(first, last, min(4, last - first) + 1, dtype=int)
    control.update(window_errors(baseline, predicted_lag, first, last, edges))
    cube.update(window_errors(paired, cube["predicted_backoff_mm"], first, last, edges))
    cube["within_relative_target"] = cube["relative_error"] <= 0.15
    if not matched:
        for name, start_s in (("force", 3), ("late", 4.5)):
            start = np.searchsorted(np.arange(last) * row["dt_s"], start_s)
            if start < last:
                cube[f"{name}_window_backoff_mm"] = float(np.mean(paired[start:last]))
    if contact_forces is not None:
        dt = row["dt_s"]
        warmup_ticks = drive.steps(WARMUP, dt)
        stride = ceil(1 / (120 * dt))
        ticks = []
        if contact_forces:
            start, end = min(contact_forces), max(contact_forces)
            ticks = list(range(start, end, stride)) + [end]
        times = [(warmup_ticks + tick) * dt for tick in ticks]
        row["contact_series"] = dict(
            stride_steps=stride,
            sweep_ticks=ticks,
            sim_time_s=times,
            contact_window_s=[times[0], times[-1]] if times else None,
            steady_window_s=[(warmup_ticks + first) * dt, (warmup_ticks + last) * dt],
            control_lag_mm=[baseline[tick] for tick in ticks],
            cube_lag_mm=[errors[tick] for tick in ticks],
            contact_normal_force_N=[contact_forces.get(tick, 0.0) for tick in ticks],
            predicted_lag_mm=control["predicted_lag_mm"],
            predicted_backoff_mm=cube["predicted_backoff_mm"],
        )
    return row | dict(control=control, cube=cube, window_edges_s=(edges * row["dt_s"]).tolist())


def push():
    rows = [push_point(k, lane) for lane in DRIVE_LANES for k in STIFFNESSES]
    return push_summary(rows)


def push_summary(rows):
    slopes = {}
    for lane in DRIVE_LANES:
        backoff = [p["cube"]["contact_backoff_mm"] for p in rows if p["drive_lane"] == lane]
        slopes[lane] = laws.slope(STIFFNESSES, backoff) if min(backoff) > 0 else None
    return dict(warmup_s=WARMUP, sweep_s=SWEEP, settle_s=SETTLE,
                cube_damping_N_s_per_m=0.2), dict(points=rows, backoff_loglog_slope=slopes)


def carry():
    rows = [trial(k, lane, "carry") for lane in DRIVE_LANES for k in STIFFNESSES]
    return dict(warmup_s=WARMUP, sweep_s=SWEEP, settle_s=SETTLE), dict(points=rows)


def carry_fine():
    move_steps = 1200
    sweep = move_steps * FINE_TIMESTEP
    parameters = dict(
        physics_dt=FINE_TIMESTEP, warmup_steps=240, move_steps=move_steps,
        settle_steps=480, payload_linear_damping=0.05, carrier_mass_kg=1, payload_mass_kg=1, friction_mu=0.5,
        plate_dims_m=[2, 0.6, 0.2], payload_size_m=0.2,
        commanded_acceleration_mps2=CARRY_ACCELERATION,
        commanded_travel_m=command(sweep, "carry", sweep)[0],
        sliding_acceleration_mps2=0.5*laws.G,
        feed_forward_velocity_sample="step_end",
        peak_travel_per_tick_mm=1000 * command(sweep/2, "carry", sweep)[1] * FINE_TIMESTEP,
    )

    def measure(stiffness, step_end, damping):
        point = trial(stiffness, "FF", "carry", dt=FINE_TIMESTEP, matched=True, sweep=sweep,
                      step_end_feed_forward=step_end, payload_linear_damping=damping)
        point["payload_linear_damping"] = damping
        point["feed_forward_velocity_sample"] = "step_end" if step_end else "step_start"
        point["solver_health"] = laws.solver_health(point)
        if point["carrier"].get("persistent_oscillation"):
            point["solver_health"] = "oscillating"
        payload = point["payload"]
        if point["solver_health"] == "unstable":
            payload.update(riding=False, delivery_ok=False, archive_delivery_ok=None)
        else:
            payload["archive_delivery_ok"] = payload["final_z_m"] > 0.45 and abs(payload["lag_mm"]) < 10
        return point

    def sweep_samples(damping):
        return dict(
            points=[measure(k, True, damping) for k in STIFFNESSES],
            feed_forward_sensitivity=[measure(k, False, damping) for k in STIFFNESSES],
        )

    return parameters, dict(**sweep_samples(parameters["payload_linear_damping"]),
                            zero_damping=sweep_samples(0))


def fine_carry_grade(measurements):
    checks = []
    for point in measurements["points"]:
        identifier = f"payload_lag_{point['stiffness']:.0f}"
        if point["solver_health"] == "unstable":
            checks.append(laws.unavailable(identifier, "Solver instability invalidates delivery lag"))
            continue
        payload = point["payload"]
        lag = payload["lag_mm"]
        checks.append(laws.verdict(identifier, 0, lag, "Payload retained and absolute lag < 1 mm",
                                   payload["riding"] and abs(lag) < 1))
    return checks
