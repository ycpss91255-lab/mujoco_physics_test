"""Drive experiments using reduced-coordinate MuJoCo models."""

import math

import mujoco
import numpy as np

from . import drive, laws


def _hold(k, d, target, dt=0.001, mass=10, limits="-1 1", attrs="", iterations=100, duration=10, return_health=False):
    if not return_health:
        dt = duration / math.ceil(duration / dt)
    model = drive.model(f'<body pos="0 0 0.2">{drive.slide("lift", mass, limits, attrs)}</body>',
                        drive.position("lift", k, d), dt, iterations)
    data = mujoco.MjData(model)
    data.ctrl[0] = target
    positions, forces = [], []
    for _ in range(drive.steps(duration, dt)):
        mujoco.mj_step(model, data)
        positions.append(float(data.qpos[0]))
        forces.append(float(data.qfrc_actuator[0]))
    output = (dt, positions, forces)
    return (*output, not any(data.warning.number)) if return_health else output


def sag():
    mass, target = 10, 0.3
    stiffnesses = [5000, 10000, 100000, 500000, 1000000]
    transient_s, transient_interval_s, tail_interval_s = 0.5, 0.002, 0.05

    def point(k, factor):
        damping = factor * drive.critical_damping(k, mass)
        dt, q, _ = _hold(k, damping, target, drive.stable_step(k, mass))
        transient_end = int(transient_s / dt)
        transient_stride = math.ceil(transient_interval_s / dt)
        tail_stride = math.ceil(tail_interval_s / dt)
        steps = [*range(1, transient_end + 1, transient_stride),
                 *range(transient_end + 1, len(q), tail_stride), len(q)]
        predicted_mm = laws.sag_mm(mass, k)
        return dict(stiffness_N_per_m=k, damping_Ns_per_m=damping, dt_s=dt,
                    settled_position_m=q[-1], droop_mm=1000 * (target - q[-1]),
                    predicted_mm=predicted_mm,
                    drift_mm=1000 * float(np.ptp(q[-drive.steps(1, dt):])),
                    time_series=dict(sim_time_s=[0.0, *(step * dt for step in steps)],
                                     joint_displacement_m=[0.0, *(q[step - 1] for step in steps)],
                                     mg_over_k_m=predicted_mm / 1000))

    points = [point(k, 1) for k in stiffnesses]
    k = stiffnesses[-1]
    control = [dict(point(k, factor), damping_factor=factor) for factor in (0.25, 0.5, 1, 2)]
    spread = float(np.ptp([row["droop_mm"] for row in control]))
    prediction = laws.sag_mm(mass, k)
    return dict(mass_kg=mass, target_m=target, sim_time_s=10, target_velocity_mps=0,
                time_series_sampling=dict(transient_end_s=transient_s,
                                          transient_min_interval_s=transient_interval_s,
                                          tail_min_interval_s=tail_interval_s),
                largest_stable_stiffness_N_per_m=k), dict(
        points=points, damping_control=dict(fixed_stiffness=k, predicted_mm=prediction,
        points=control, droop_spread_mm=spread,
        verdict="droop_is_stiffness_property" if spread <= 0.01 * prediction
        else "droop_depends_on_damping_ARTIFACT"),
        loglog_slope=laws.slope(stiffnesses, [p["droop_mm"] for p in points]))


def serial(reference=None):
    masses, k, dt, target, delta = [5, 5, 5], 5000, 0.001, 0.0, 0.5
    settle_time, coupling_time = 800/60, 1100/60
    if reference:
        masses, k, dt, target, delta = (reference[key] for key in (
            "masses_kg", "stiffness", "physics_dt", "target_m", "step_delta_m"))
        settle_time, coupling_time = reference["settle_steps"]*dt, reference["coupling_steps"]*dt
    supported = laws.supported_masses(masses)
    names = [f"joint_{i}" for i in range(len(masses))]
    bodies = ""
    for name, mass in reversed(list(zip(names, masses))):
        bodies = f'<body pos="0 0 0.2">{drive.slide(name, mass, "-1 2")}{bodies}</body>'
    actuators = "".join(drive.position(name, k, drive.critical_damping(k, mass))
                        for name, mass in zip(names, supported))
    model = drive.model(bodies, actuators, dt)
    data = mujoco.MjData(model)

    def collect(duration):
        trace = np.empty((drive.steps(duration, dt), len(masses)))
        for sample in trace:
            mujoco.mj_step(model, data)
            sample[:] = data.qpos
        return trace

    data.ctrl[:] = target
    settled = collect(settle_time)
    rest = settled[-1]
    rows = [dict(joint=name, supported_mass_kg=mass, settled_position_m=float(rest[i]),
                 sag_mm=float(1000 * (target - rest[i])), predicted_mm=laws.sag_mm(mass, k),
                 drift_mm=float(1000 * np.ptp(settled[-(60 if reference else 1000):, i])))
            for i, (name, mass) in enumerate(zip(names, supported))]
    tip = sum(row["sag_mm"] for row in rows)
    prediction = sum(row["predicted_mm"] for row in rows)
    data.ctrl[0] = target + delta
    coupled = collect(coupling_time)
    held = []
    for i in (1, 2):
        dev = np.abs(coupled[:, i] - rest[i]) * 1000
        peak = int(np.argmax(dev))
        held.append(dict(joint=names[i], resting_position_m=float(rest[i]),
                         peak_transient_deviation_mm=float(dev[peak]),
                         peak_at_time_s=(peak + 1) * dt, residual_deviation_mm=float(dev[-1])))
    final = float(coupled[-1, 0])
    return dict(masses_kg=masses, stiffness_N_per_m=k, target_m=target, step_delta_m=delta,
                dt_s=dt, settle_time_s=len(settled)*dt, coupling_time_s=len(coupled)*dt,
                target_velocity_mps=0), dict(
        chain=dict(per_joint=rows, cumulative_tip_error_mm=tip,
                   sum_of_predicted_mm=prediction, accumulation_ratio=tip / prediction),
        coupling=dict(moved_target_m=delta, moved_settled_m=final,
                      moved_reached_mm_short=1000 * (delta - final), held_joints=held))


def gain_units():
    cases, dynamic = [], []
    range_check = {}
    for kind, load in (("hinge", 1), ("slide", 10)):
        for k, d in ((800, 40), (180, 90)):
            limits = "-180 180" if kind == "hinge" else "-1 1"
            bodies = (f'<body><joint name="joint" type="{kind}" axis="1 0 0" range="{limits}"/>'
                      '<inertial pos="0 0 0" mass="1" diaginertia="0.1 0.1 0.1"/></body>')
            model = drive.model(bodies, drive.position("joint", k, d)
                                + '<motor joint="joint"/>', angle="degree")
            stored_k = float(model.actuator_gainprm[0, 0])
            stored_d = float(-model.actuator_biasprm[0, 2])
            cases.append(dict(joint_kind=kind, config_K=k, config_D=d, stored_K=stored_k,
                              stored_D=stored_d, stored_bias_K=float(-model.actuator_biasprm[0, 1]),
                              ratio_K=stored_k/k, ratio_D=stored_d/d,
                              unit="Nm/rad" if kind == "hinge" else "N/m"))
            if kind == "hinge":
                range_check = dict(authored_deg=[-180, 180], stored_rad=model.jnt_range[0].tolist())
            data = mujoco.MjData(model)
            data.ctrl[1] = load
            for _ in range(15000):
                mujoco.mj_step(model, data)
            deflection = float(data.qpos[0])
            effective = laws.effective_gain(load, deflection)
            dynamic.append(dict(joint_kind=kind, config_K=k, applied_load=load,
                                deflection=deflection, K_eff=effective, ratio_K_eff=effective/k))
    measurements = dict(cases=cases, range_check=range_check, dynamic=dynamic)
    measurements["all_pass"] = all(row["pass"] for row in laws.grade("A-189", {}, measurements))
    return dict(dt_s=0.001, sim_time_s=15, target_velocity=0), measurements


def tracking(reference=None):
    inertia, dt, target, amplitude, frequency = 0.1, 0.0001, 0.5, 0.5, 0.5
    if reference:
        inertia, dt, target, amplitude, frequency = (reference[key] for key in (
            "axis_inertia_izz", "physics_dt", "step_rad", "amp_rad", "freq_hz"))
    omega = math.tau*frequency
    step = np.full(drive.steps(3, dt), target)
    reseat = np.zeros(drive.steps(0.5, dt))
    t = np.arange(drive.steps(4, dt))*dt
    sine = amplitude*np.sin(omega*t)
    command = np.concatenate((step, reseat, sine))

    def run(k, d=None, with_ode=True):
        d = drive.critical_damping(k, inertia) if d is None else d
        model = drive.model(
            '<body><joint name="arm" type="hinge" axis="0 0 1" range="-3.14159 3.14159"/>'
            '<inertial pos="0 0 0" mass="1" diaginertia="0.1 0.1 0.1"/></body>',
            drive.position("arm", k, d), dt)
        data = mujoco.MjData(model)
        q = np.empty(len(command))
        for i, value in enumerate(command):
            data.ctrl[0] = value
            mujoco.mj_step(model, data)
            q[i] = data.qpos[0]
        step_q, sine_q = q[:len(step)], q[-len(sine):]
        outside = np.flatnonzero(np.abs(step_q - target) > 0.02 * target)
        settled = (int(outside[-1]) + 2) * dt if len(outside) else dt
        last = len(sine)//2
        harmonic = np.exp(-1j*omega*t[-last:])
        response = np.dot(sine_q[-last:], harmonic) / np.dot(sine[-last:], harmonic)
        err = sine - sine_q
        row = dict(K_Nm_per_rad=k, D=d, zeta=d/drive.critical_damping(k, inertia), dt_s=dt,
                   stable=not any(data.warning.number), step=dict(
            settled_rad=float(np.mean(step_q[-drive.steps(0.5, dt):])),
            settle_step=settled/dt-1,
            steady_state_error_rad=float(target - np.mean(step_q[-drive.steps(0.5, dt):])),
            overshoot_frac=float((np.max(step_q)-target)/target), settle_time_s=settled,
            has_nan=not bool(np.isfinite(q).all())), sine=dict(
            rms_tracking_error_mrad=float(1000*np.sqrt(np.mean(err**2))),
            max_tracking_error_mrad=float(1000*np.max(np.abs(err))),
            amplitude_ratio=float(np.ptp(sine_q[-last:])/(2*amplitude)) if reference else float(abs(response)),
            phase_lag_deg=float(-np.angle(response, deg=True))))
        if with_ode:
            ref = np.asarray(laws.ode_response(command.tolist(), inertia, k, d, dt))
            ref_error = sine - ref[-len(sine):]
            row["ref"] = dict(rms_mrad=float(1000*np.sqrt(np.mean(ref_error**2))),
                              max_mrad=float(1000*np.max(np.abs(ref_error))),
                              ss_rad=float(target-np.mean(ref[:len(step)][-5000:])))
        return row

    gains = [(laws.engine_gain(p["stiffness_stored"], "hinge"),
              laws.engine_gain(p["damping_stored"], "hinge"))
             for p in reference["stiffness_sweep"]] if reference else [(k,None) for k in (500,5000,50000)]
    rows = [run(k, d, with_ode=not reference) for k,d in gains]
    repeats = [run(*gains[1], with_ode=False) for _ in range(3)]
    rms = [r["sine"]["rms_tracking_error_mrad"] for r in repeats]
    ss = [r["step"]["steady_state_error_rad"] for r in repeats]
    spread_rms, spread_ss = float(np.ptp(rms)), float(np.ptp(ss))*1000
    return dict(dt_s=dt, inertia_kg_m2=inertia, step_s=3, reseat_s=0.5, sine_s=4,
                target_velocity_rad_per_s=0), dict(lane="isaac_mirror" if reference else "primary", stiffness_sweep=rows,
        repeatability=dict(runs=3, rms_per_run=rms, ss_per_run=ss, rms_spread_mrad=spread_rms,
                           ss_spread_mrad=spread_ss, deterministic=max(spread_rms, spread_ss) < 1e-12))


def limits():
    mass, k, target = 10, 100000, 0.5
    load = mass * laws.G
    damping = drive.critical_damping(k, mass)
    effort = []
    for cap in (1e6, 1.2 * load, 0.5 * load):
        dt, q, force = _hold(k, damping, target, limits="-2 2",
                             attrs=f'actuatorfrcrange="-{cap} {cap}"')
        effort.append(dict(max_force_N=cap, max_force_vs_load=cap/load, settled_position_m=q[-1],
                           droop_mm=1000*(target-q[-1]), effort_source="qfrc_actuator", applied_drive_force_N=float(
                               np.mean(np.abs(force[-drive.steps(1, dt):]))),
                           held_target=abs(target-q[-1]) < 0.05,
                           stalled_at_lower_limit=q[-1] < -1.5))

    def bound(dt, attrs):
        dt, q, _ = _hold(k, damping, 2, dt, limits="-2 0.5", attrs=attrs + ' actuatorfrcrange="-1e7 1e7"')
        peak = max(q)
        return dict(upper_limit_m=0.5, commanded_target_m=2, settled_position_m=q[-1],
                    peak_position_m=peak, overshoot_past_limit_mm=1000*(peak-0.5),
                    settled_error_from_limit_mm=1000*(q[-1]-0.5), dt_s=dt,
                    limit_params=attrs or "MuJoCo defaults")

    position = bound(0.0001, 'limited="true" solreflimit="0.0002 1" solimplimit="0.99 0.9999 0.001"')
    default = bound(0.001, "")
    iterations = []
    for n in (1, 4, 32):
        _, q, _ = _hold(5000, drive.critical_damping(5000, mass), target, iterations=n, limits="-2 2")
        iterations.append(dict(iterations=n, droop_mm=1000*(target-q[-1])))
    return dict(mass_kg=mass, stiffness_N_per_m=k, iteration_stiffness_N_per_m=5000,
                target_velocity_mps=0, sim_time_s=10, dt_s=0.001), dict(
        effort_clamp=dict(predicted_droop_when_held_mm=laws.sag_mm(mass, k), points=effort),
        velocity_clamp=dict(supported=False, high_limit_peak_velocity_mps=None,
                            low_limit_peak_velocity_mps=None, low_limit_setting_mps=None,
                            clamp_confirmed=None, reason="MuJoCo has no joint velocity limit"),
        position_limit=position, default_position_limit=default, solver_iterations=dict(
            supported=True, points=iterations,
            droop_spread_mm=float(np.ptp([r["droop_mm"] for r in iterations]))))
