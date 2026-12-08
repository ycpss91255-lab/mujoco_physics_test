"""Primitives-based MuJoCo L2 experiments."""

import math

import mujoco
import numpy as np

from . import drive, l2, laws

DT = 0.001
RECIPES = ("velocity", "teleport")
CARRY_SOLIMP = (0.99, 0.9999, 0.001)
FLOOR = '<geom type="plane" size="100 100 0.1" contype="1" conaffinity="1" friction="0.5 0.005 0.0001"/>'
CONTACT = 'condim="3" contype="2" conaffinity="2"'


def _box(name, half, mass, mu, contact, color):
    return (f'<geom name="{name}" type="box" size="{half}" mass="{mass}" {contact} '
            f'friction="{mu} 0.005 0.0001" rgba="{color}"/>')


def _cube(position, half, mass, mu, damping):
    geom = _box("cube", f"{half} {half} {half}", mass, mu, 'contype="3" conaffinity="3"',
                "0.96 0.43 0.13 1")
    return f'<body name="cube" pos="{position}"><joint type="free" damping="{damping}"/>{geom}</body>'


def _linear_damping(model, body):
    # MJCF's scalar free-joint damping also affects rotation. Keep it translational.
    dof = int(model.body(body).dofadr[0])
    model.dof_damping[dof+3:dof+6] = 0


def carry_trial(mu, speed, recipe, duration=5, damping=0.05, frame=None, plate_impedance=None, dt=DT, warmup=1):
    height = 0.6
    contact = CONTACT
    if plate_impedance is not None:
        impedance = " ".join(map(str, plate_impedance))
        contact += f' solimp="{impedance}"'
    plate = _box("plate", "1 0.3 0.1", l2.MASS, mu, contact, "0.14 0.53 0.86 1")
    bodies = FLOOR + l2.body("plate", recipe, '<joint name="plate" type="slide" axis="1 0 0"/>',
                             f"0 0 {height}", plate) + _cube("0 0 0.8", 0.1, 1, mu, damping)
    model = drive.model(bodies, dt=dt)
    data = mujoco.MjData(model)
    motion = l2.Kinematic(model, "plate", recipe)
    cube = model.body("cube").id
    plate_geom, cube_geom = model.geom("plate").id, model.geom("cube").id
    for _ in range(drive.steps(warmup, dt)):
        mujoco.mj_step(model, data)
    l2.refresh_pose(model, data)
    initial = float(data.xpos[cube, 0])
    supported_displacement = 0.0
    supported = True
    peak_pitch = 0.0
    events = dict(full_footprint_loss=None, top_contact_loss=None, first_fall=None)
    had_top_contact = False
    for tick in range(drive.steps(duration, dt)):
        # A mocap pose is placed at step end. A velocity-bearing pose integrates there.
        x = (tick + (recipe == "teleport")) * dt * speed
        motion.slide(data, x, speed, height)
        mujoco.mj_step(model, data)
        touched = l2.touching(data, plate_geom, cube_geom)
        l2.refresh_pose(model, data)
        dx = float(data.xpos[cube, 0]) - initial
        center_gap = float(data.xpos[motion.body_id, 0] - data.xpos[cube, 0])
        z = float(data.xpos[cube, 2])
        # Track the travel-axis tilt continuously through 90° and up to inversion.
        rotation = data.xmat[cube].reshape(3, 3)
        pitch = math.degrees(math.atan2(-rotation[2, 0], rotation[2, 2]))
        event = dict(time_s=(tick+1)*dt, center_lag_m=center_gap,
                     payload_travel_m=dx, payload_z_m=z, pitch_deg=pitch)
        if events["first_fall"] is None:
            peak_pitch = max(peak_pitch, abs(pitch))
            if z <= 0.45:
                events["first_fall"] = event
        if supported and abs(center_gap) > 0.9:
            supported = False
            events["full_footprint_loss"] = event
        if supported:
            supported_displacement = max(supported_displacement, abs(dx))
        on_top = touched and z >= height + 0.1
        if had_top_contact and not on_top and not supported and events["top_contact_loss"] is None:
            events["top_contact_loss"] = event
        had_top_contact |= on_top
        if frame is not None and tick % 40 == 0:
            mujoco.mj_forward(model, data)
            frame(tick, model, data)
    l2.refresh_pose(model, data)
    travel = float(data.xpos[motion.body_id, 0])
    payload = float(data.xpos[cube, 0]) - initial
    final_z = float(data.xpos[cube, 2])
    events["final_excursion"] = event
    return dict(recipe=recipe, mu=mu, max_abs_supported_pitch_deg=peak_pitch, travel_history=events, commanded_velocity_mps=speed, payload_carried=final_z > 0.45,
                payload_final_z_m=final_z, plate_travel_m=travel, payload_travel_m=payload,
                lag_m=travel-payload, predicted_slip_m=laws.slip(speed, mu),
                **(dict(payload_supported_displacement_m=supported_displacement,
                        payload_travel_fraction=abs(payload / travel),
                        carried_by_teleport=supported_displacement >= 0.05 * travel)
                   if recipe == "teleport" else {}))


def probe():
    rows = [carry_trial(mu, v, recipe, duration=2, damping=0)
            for recipe in RECIPES for mu in (0.2, 0.5) for v in (0.5, 1.8)]
    for row in rows:
        row["predicted_payload_travel_m"] = 0 if row["recipe"] == "teleport" else row["plate_travel_m"] - row["predicted_slip_m"]
    return dict(dt_s=DT, warmup_s=1, sim_time_s=2, half_length_m=1.1), dict(pairs=rows)


def carry():
    length = 1.1
    rows, thresholds, teleport = [], [], []
    for mu in laws.CARRY_MU:
        pred = laws.critical_speed(mu, length)
        cases = [carry_trial(mu, v, "velocity", plate_impedance=CARRY_SOLIMP)
                 for v in laws.carry_speeds(mu)]
        rows.extend(cases)
        carried = max((r["commanded_velocity_mps"] for r in cases if r["payload_carried"]), default=None)
        failed = min((r["commanded_velocity_mps"] for r in cases if not r["payload_carried"]), default=None)
        thresholds.append(dict(mu=mu, predicted_v_crit_mps=pred, carried_max_v=carried,
                               failed_min_v=failed, bracket_contains_prediction_10pct=
                               laws.bracket_check(carried, failed, pred)["pass"]))
        teleport.extend(carry_trial(mu, v, "teleport", plate_impedance=CARRY_SOLIMP)
                        for v in (0.6, 1.8))
    monotonic = all(a["carried_max_v"] < b["carried_max_v"]
                    for a, b in zip(thresholds, thresholds[1:]))
    baseline = carry_trial(1.0, 0.85*laws.critical_speed(1, length), "velocity")
    return dict(dt_s=DT, warmup_s=1, carry_s=5, payload_free_joint_damping=0.05,
                cone="pyramidal", plate_solimp=list(CARRY_SOLIMP)), dict(
        half_length_m=length, payload_width_m=0.2, payload_height_m=0.2, dt_s=DT, pairs=rows, thresholds=thresholds,
        friction_monotonic=monotonic, teleport_control=teleport, default_contact_control=baseline)


def push(reference=None):
    dt = reference["physics_dt"] if reference else DT
    warmup = reference["warmup_steps"] if reference else drive.steps(1, dt)
    sweep_steps = reference["push_steps"] if reference else drive.steps(5, dt)
    lanes = []
    for recipe in ("teleport",) if reference else RECIPES:
        plate = _box("plate", "0.05 0.5 0.3", l2.MASS, 0.5,
                     CONTACT + ' priority="1" solref="0.004 2" solimp="0.95 0.99 0.001"',
                     "0.14 0.53 0.86 1")
        model = drive.model(FLOOR + l2.body("plate", recipe,
                            '<joint name="plate" type="slide" axis="1 0 0"/>',
                            "0 0 0.3", plate) + _cube("1 0 0.15", 0.15, 1, 0.5, 0.2), dt=dt)
        _linear_damping(model, "cube")
        data = mujoco.MjData(model)
        motion = l2.Kinematic(model, "plate", recipe)
        plate_geom, cube_geom = model.geom("plate").id, model.geom("cube").id
        cube = model.body("cube")
        dof = int(cube.dofadr[0])
        for _ in range(warmup):
            mujoco.mj_step(model, data)
        l2.refresh_pose(model, data)
        start = float(data.xpos[cube.id, 0])
        max_error, contact_error, contacts, peak, fixed_error = 0., 0., 0, 0., 0.
        previous = data.xpos[cube.id].copy()
        for i in range(sweep_steps if reference else drive.steps(7, dt)):
            x, end = min(2, 2*i/sweep_steps), min(2, 2*(i+1)/sweep_steps)
            command = x if reference else end
            motion.slide(data, command if recipe == "teleport" else x, (end-x)/dt, 0.3)
            mujoco.mj_step(model, data)
            touched = l2.touching(data, plate_geom, cube_geom)
            l2.refresh_pose(model, data)
            pose = data.xpos[motion.body_id]
            error = float(np.linalg.norm(pose-(command, 0, 0.3)))
            max_error = max(max_error, error)
            if reference:
                touched = pose[0] + 0.05 >= data.xpos[cube.id, 0] - 0.15 - 0.02
                peak = max(peak, float(np.linalg.norm(data.xpos[cube.id]-previous)/dt))
                previous[:] = data.xpos[cube.id]
            else:
                peak = max(peak, float(np.linalg.norm(data.qvel[dof:dof+3])))
            if touched:
                contacts += 1
                contact_error = max(contact_error, error)
            fixed_error = max(fixed_error, float(np.linalg.norm(pose[1:]-(0, 0.3))),
                              float(np.linalg.norm(data.xquat[motion.body_id]-(1, 0, 0, 0))))
        final_x, _, final_z = map(float, data.xpos[cube.id])
        lanes.append(dict(recipe=recipe, plate_max_pos_error_m=max_error,
                          plate_max_pos_error_during_contact_m=contact_error, contact_frames=contacts,
                          plate_fixed_axes_max_error=fixed_error,
                          cube=dict(start_x_m=start, final_x_m=final_x, displacement_m=final_x-start,
                                    geometric_expected_m=laws.push_distance(2, 1, 0.05, 0.15),
                                    peak_speed_mps=peak, final_z_m=final_z)))
    return dict(dt_s=dt, warmup_s=warmup*dt, sweep_s=sweep_steps*dt, settle_s=0 if reference else 2, speed_mps=0.4,
                plate_solref=[0.004, 2], plate_solimp=[0.95, 0.99, 0.001]), dict(lanes=lanes)


SHAPES = {
    "leaf_link": ("box", "0.05 0.05 0.05", 0.05),
    "internal_link": ("box", "0.2 0.05 0.05", 0.05),
    "base_link": ("box", "0.3 0.3 0.1", 0.1),
    "odd_shape": ("cylinder", "0.15 0.15", 0.15),
}


def _trajectory(index, t):
    omega = math.tau / 6
    phase = omega * t
    x, y, z = 3*index + 0.5*math.sin(phase), 0.3*math.sin(2*phase), 1+0.2*math.sin(phase)
    return (x, y, z), np.array((math.cos(phase/2), 0, 0, math.sin(phase/2))), (
        0.5*omega*math.cos(phase), 0.6*omega*math.cos(2*phase),
        0.2*omega*math.cos(phase), 0, 0, omega)


def poses(reference=None):
    dt = reference["physics_dt"] if reference else DT
    steps = reference["steps"] if reference else drive.steps(6, dt)
    lanes = []
    for recipe in ("teleport",) if reference else RECIPES:
        bodies = FLOOR
        for index, (name, (geom, size, top)) in enumerate(SHAPES.items()):
            shape = f'<geom name="{name}" type="{geom}" size="{size}" mass="{l2.MASS}" {CONTACT}/>'
            bodies += l2.body(name, recipe, f'<freejoint name="{name}"/>', f"{3*index} 0 1", shape)
            pusher = (f'<geom name="pusher_{name}" type="box" size="0.06 0.06 0.06" '
                      'mass="0.5" contype="3" conaffinity="3"/>')
            bodies += (f'<body name="pusher_{name}" pos="{3*index} 0 {1+top+0.06+(0.02 if reference else 0)}">'
                       f'<joint type="free" damping="0.25"/>{pusher}</body>')
        model = drive.model(bodies, dt=dt)
        for name in SHAPES:
            _linear_damping(model, f"pusher_{name}")
        data = mujoco.MjData(model)
        motions = [l2.Kinematic(model, name, recipe) for name in SHAPES]
        geom_pairs = [(model.geom(name).id, model.geom(f"pusher_{name}").id) for name in SHAPES]
        stats = [dict(name=name, geometry=dict(type=geom, half_sizes_m=size),
                      max_position_error_m=0., max_angle_error_deg=0., contact_frames=0,
                      finite=True) for name, (geom, size, _) in SHAPES.items()]
        for tick in range(steps):
            t = (tick + (recipe == "teleport" and not reference)) * dt
            for index, motion in enumerate(motions):
                position, quaternion, velocity = _trajectory(index, t)
                if recipe == "velocity" and reference is None:
                    end, _, _ = _trajectory(index, (tick+1)*dt)
                    velocity = (*((np.asarray(end) - position)/dt), *velocity[3:])
                motion.free(data, position, quaternion, velocity)
            mujoco.mj_step(model, data)
            contacts = [l2.touching(data, *pair) for pair in geom_pairs]
            l2.refresh_pose(model, data)
            for index, (motion, row, contact) in enumerate(zip(motions, stats, contacts)):
                expected, quaternion, _ = _trajectory(index, t if reference else (tick+1)*dt)
                if reference:
                    pusher_z = data.body(f'pusher_{row["name"]}').xpos[2]
                    contact = pusher_z > max(0.3, data.xpos[motion.body_id,2])
                observed = data.xquat[motion.body_id]
                # Quaternion chord length avoids acos resolution loss near zero.
                chord = min(np.linalg.norm(quaternion-observed), np.linalg.norm(quaternion+observed))
                angle = math.degrees(4*math.asin(min(1, float(chord)/2)))
                error = float(np.linalg.norm(data.xpos[motion.body_id]-expected))
                row["finite"] &= math.isfinite(error) and math.isfinite(angle)
                row["max_position_error_m"] = max(row["max_position_error_m"], error)
                row["max_angle_error_deg"] = max(row["max_angle_error_deg"], angle)
                row["contact_frames"] += int(contact)
        for row in stats:
            z = float(data.body(f'pusher_{row["name"]}').xpos[2])
            row.update(pusher_carried=z > 0.8, pusher_final_z_m=z,
                       zero_error=row["max_position_error_m"] < 1e-6
                       and row["max_angle_error_deg"] < 1e-4)
        lanes.append(dict(recipe=recipe, shapes=stats))
    return dict(dt_s=dt, sim_time_s=steps*dt, l2_mass_kg=l2.MASS), dict(
        lanes=lanes, all_zero_error=all(s["zero_error"] for lane in lanes for s in lane["shapes"]))
