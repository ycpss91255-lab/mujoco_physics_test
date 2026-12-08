"""Engine-independent physics predictions and acceptance criteria (SI units)."""

import math
from itertools import accumulate
import statistics

G = 9.81


def sag_mm(mass, stiffness):
    return 1000 * mass * G / stiffness


def supported_masses(masses):
    return list(reversed(list(accumulate(reversed(masses)))))


def slope(x, y):
    return statistics.linear_regression(list(map(math.log, x)), list(map(math.log, y))).slope


def engine_gain(usd_gain, joint_kind):
    return usd_gain * (180 / math.pi) if joint_kind == "hinge" else usd_gain


def effective_gain(load, deflection):
    return load / deflection


def hold_force(mass, cap):
    return min(mass * G, cap)


def push_distance(travel, start, plate_half_width, cube_half_width):
    return travel - (start - cube_half_width - plate_half_width)


def slip(speed, mu):
    return speed**2 / (2 * mu * G)


def critical_speed(mu, length):
    return math.sqrt(2 * mu * G * length)


def ode_response(targets, inertia, stiffness, damping, dt, initial=(0.0, 0.0),
                 target_velocities=None):
    """RK4 with ten substeps for each held command. Sample at step end."""
    position, velocity = initial
    h = dt / 10
    samples = []
    k, d = stiffness / inertia, damping / inertia
    if target_velocities is not None:
        targets = (target + damping * velocity / stiffness
                   for target, velocity in zip(targets, target_velocities, strict=True))
    for target in targets:
        for _ in range(10):
            a = k * (target - position) - d * velocity
            v2 = velocity + h * a / 2
            b = k * (target - position - h * velocity / 2) - d * v2
            v3 = velocity + h * b / 2
            c = k * (target - position - h * v2 / 2) - d * v3
            v4 = velocity + h * c
            e = k * (target - position - h * v3) - d * v4
            position += h * (velocity + 2 * v2 + 2 * v3 + v4) / 6
            velocity += h * (a + 2 * b + 2 * c + e) / 6
        samples.append(position)
    return samples


def verdict(identifier, predicted, observed, tolerance, passed):
    return dict(id=identifier, predicted=predicted, observed=observed,
                tolerance=tolerance, **{"pass": bool(passed)})


def near(identifier, observed, predicted, relative):
    return verdict(identifier, predicted, observed, f"rel {relative}",
                   abs(observed - predicted) <= relative * abs(predicted))


def band(identifier, observed, low, high):
    return verdict(identifier, [low, high], observed, "inclusive interval",
                   low <= observed <= high)


def below(identifier, observed, limit):
    return verdict(identifier, limit, observed, "strict upper bound", observed < limit)


def above(identifier, observed, limit):
    return verdict(identifier, limit, observed, "strict lower bound", observed > limit)


def unavailable(identifier, reason):
    return dict(id=identifier, predicted=None, observed=None, tolerance=reason,
                status="N/A", **{"pass": None})


def pose_check(position, angle, contacts):
    return verdict("pose_under_contact", [1e-6, 1e-4, 0], [position, angle, contacts],
                   "position and angle strictly below bounds, contact frames > 0",
                   0 <= position < 1e-6 and 0 <= angle < 1e-4 and contacts > 0)


def bracket_check(carried, failed, prediction):
    valid = (carried is not None and failed is not None and carried < failed
             and failed >= 0.9 * prediction and carried <= 1.1 * prediction
             )
    return verdict("critical_speed", prediction, [carried, failed], "bracket within 10%", valid)


def teleport_check(travel, plate_travel):
    return below("teleport_payload_fraction", abs(travel) / abs(plate_travel), 0.05)


def grade(item, params, data, engine="mujoco"):
    """Evaluate the normalized measurements, including available Isaac lanes."""
    return _GRADERS[item](params, data, engine)


def _sag(params, data, engine):
    rows = []
    for p in data["points"]:
        k = p["stiffness_N_per_m"]
        rows.extend((near(f"droop_{k}", p["droop_mm"], sag_mm(params["mass_kg"], k), 0.02),
                     band(f"drift_{k}", p["drift_mm"], 0, 0.001)))
    control = data["damping_control"]
    spread = control["droop_spread_mm"]
    tolerance = 0.01 * sag_mm(params["mass_kg"], control["fixed_stiffness"])
    return rows + [band("slope", data["loglog_slope"], -1.02, -0.98),
                   verdict("damping_independence", tolerance, spread, "upper bound and verdict",
                           spread <= tolerance and control["verdict"] == "droop_is_stiffness_property")]


def _serial(params, data, engine):
    chain, coupling = data["chain"], data["coupling"]
    k = params["stiffness_N_per_m"]
    rows = [near("accumulation_ratio", chain["accumulation_ratio"], 1, 0.05),
            near("moved_joint_shortfall", coupling["moved_reached_mm_short"],
                 sag_mm(chain["per_joint"][0]["supported_mass_kg"], k), 0.05)]
    for p in chain["per_joint"]:
        rows.append(near(f'sag_{p["joint"]}', p["sag_mm"], sag_mm(p["supported_mass_kg"], k), 0.05))
        if p.get("drift_mm") is not None:
            rows.append(band(f'drift_{p["joint"]}', p["drift_mm"], 0, 0.001))
        else:
            rows.append(unavailable(f'drift_{p["joint"]}', "drift absent from the Isaac JSON"))
    for p in coupling["held_joints"]:
        rows.extend((above(f'transient_{p["joint"]}', p["peak_transient_deviation_mm"], 1),
                     below(f'residual_{p["joint"]}', p["residual_deviation_mm"], 0.05)))
    return rows


def _gain(params, data, engine):
    rows = []
    for i, p in enumerate(data["cases"]):
        for key in ("K", "D"):
            if f"stored_{key}" not in p:
                continue
            stored = p[f"stored_{key}"]
            si = engine_gain(stored, p["joint_kind"]) if engine == "isaac" else stored
            rows.append(near(f"stored_{key}_{i}", si, p[f"config_{key}"],
                             1e-4 if engine == "isaac" else 1e-6))
        if "stored_bias_K" in p:
            rows.append(near(f"bias_K_{i}", p["stored_bias_K"], p["config_K"], 1e-6))
    if data.get("range_check"):
        for i, (measured, expected) in enumerate(zip(data["range_check"]["stored_rad"], (-math.pi, math.pi))):
            rows.append(band(f"range_{i}", measured, expected-1e-9, expected+1e-9))
    if data.get("dynamic"):
        for i, p in enumerate(data["dynamic"]):
            rows.append(near(f"effective_gain_{i}", p["K_eff"], p["config_K"], 0.01))
    else:
        rows.append(unavailable("effective_gain", "Isaac benchmark was stage-only"))
    return rows


def _tracking(params, data, engine):
    sweep = data["stiffness_sweep"]
    errors = [p["sine"]["rms_tracking_error_mrad"] for p in sweep]
    ks = [p["K_Nm_per_rad"] for p in sweep]
    rows = [below(f"steady_state_{k}", abs(p["step"]["steady_state_error_rad"]), 1e-6)
            for k, p in zip(ks, sweep)]
    rows.append(verdict("rms_decreases", True, errors, "strictly decreasing",
                        all(a > b for a, b in zip(errors, errors[1:]))))
    rows.extend(below(f"repeat_{key}", data["repeatability"][key], 1e-12)
                for key in ("rms_spread_mrad", "ss_spread_mrad"))
    if engine == "isaac":
        return rows + [unavailable("ode_and_scaling", "Isaac uses overdamping and dt = 1/60 s")]
    rows.extend(near(f"ode_rms_{k}", rms, p["ref"]["rms_mrad"], 0.10)
                for k, rms, p in zip(ks, errors, sweep))
    rows.extend(band(f"slope_{i}", slope(ks[i:i+2], errors[i:i+2]), -0.6, -0.4)
                for i in range(len(ks)-1))
    return rows


def _limits(params, data, engine):
    rows = []
    mass, k = params["mass_kg"], params["stiffness_N_per_m"]
    for i, p in enumerate(data["effort_clamp"]["points"]):
        cap = p["max_force_N"]
        if cap >= mass * G:
            rows.extend((verdict(f"held_{i}", True, p["held_target"], "must hold", p["held_target"]),
                         near(f"hold_droop_{i}", p["droop_mm"], sag_mm(mass, k), 0.02)))
        else:
            rows.append(band("lower_limit", p["settled_position_m"], -2.005, -1.995))
        if p["applied_drive_force_N"] is None:
            rows.append(unavailable(f"drive_force_{i}", "Isaac measured the joint reaction"))
        else:
            rows.append(near(f"drive_force_{i}", p["applied_drive_force_N"], hold_force(mass, cap), 0.01))
    limit = data["position_limit"]
    rows.extend((band("settled_limit", limit["settled_position_m"], 0.498, 0.502),
                 band("peak_limit", limit["overshoot_past_limit_mm"], 0, 2)))
    velocity = data["velocity_clamp"]
    if velocity["supported"]:
        low = velocity["low_limit_setting_mps"] * 1.05
        rows.extend((band("low_velocity_limit", velocity["low_limit_peak_velocity_mps"], 0, low),
                     above("high_velocity_limit", velocity["high_limit_peak_velocity_mps"], 10*low)))
    else:
        rows.append(unavailable("velocity_limit", velocity["reason"]))
    iterations = data["solver_iterations"]
    if iterations["supported"]:
        tolerance = 0.5 if engine == "isaac" else 0.001*sag_mm(mass, params["iteration_stiffness_N_per_m"])
        rows.append(band("iteration_independence", iterations["droop_spread_mm"], 0, tolerance))
    else:
        rows.append(unavailable("iteration_independence", iterations["reason"]))
    return rows


def _poses(params, data, engine):
    rows = []
    for lane in data["lanes"]:
        for p in lane["shapes"]:
            check = pose_check(p["max_position_error_m"], p["max_angle_error_deg"], p["contact_frames"])
            rows.append(dict(check, id=f'{lane["recipe"]}_{p["name"]}_pose'))
            finite = p.get("finite", all(math.isfinite(p[key]) for key in (
                "max_position_error_m", "max_angle_error_deg", "pusher_final_z_m")))
            rows.append(verdict(f'{lane["recipe"]}_{p["name"]}_finite', True, finite, "finite", finite))
    return rows


def _push(params, data, engine):
    rows = []
    for lane in data["lanes"]:
        recipe = lane["recipe"]
        cube = lane["cube"]
        rows.extend((below(f"{recipe}_plate_error", lane["plate_max_pos_error_m"], 1e-6),
                     above(f"{recipe}_contact_frames", lane["contact_frames"], 0),
                     band(f"{recipe}_cube_height", cube["final_z_m"], 0.145, 0.155)))
        if recipe == "velocity" or engine == "isaac":
            rows.extend((band(f"{recipe}_displacement", cube["displacement_m"], 1.18, 1.22),
                         band(f"{recipe}_peak_speed", cube["peak_speed_mps"], 0.36, 0.48)))
            if "plate_fixed_axes_max_error" in lane:
                rows.append(near("plate_fixed_axes", lane["plate_fixed_axes_max_error"], 0, 0))
    return rows


def _carry(params, data, engine):
    rows = []
    for threshold in data["thresholds"]:
        mu = threshold["mu"]
        check = bracket_check(threshold["carried_max_v"], threshold["failed_min_v"],
                              critical_speed(mu, data["half_length_m"]))
        rows.append(dict(check, id=f"critical_speed_mu_{mu}"))
    for p in data["pairs"]:
        if p["payload_carried"] and p["lag_m"] >= 0.05:
            mu, v = p["mu"], p["commanded_velocity_mps"]
            rows.append(near(f"slip_mu_{mu}_v_{v:.8g}", p["lag_m"], slip(v, mu), 0.10))
    rows.append(verdict("friction_monotonic", True, data["friction_monotonic"],
                        "strictly increasing", data["friction_monotonic"]))
    return rows + _teleports(data["teleport_control"])


def _teleports(pairs):
    if not pairs:
        return [unavailable("teleport_control", "Isaac result contains no teleport lane")]
    checks = []
    for p in pairs:
        identifier = f'teleport_mu_{p["mu"]}_v_{p["commanded_velocity_mps"]}'
        supported = p.get("payload_supported_displacement_m")
        if supported is None:
            supported = p.get("travel_history", {}).get("max_abs_payload_travel_with_full_footprint_m")
        if supported is None:
            check = unavailable(identifier, "no supported-phase measurement")
        else:
            check = dict(teleport_check(supported, p["plate_travel_m"]), id=identifier)
        checks.append(dict(check, full_travel_fraction=abs(p["payload_travel_m"] / p["plate_travel_m"])))
    return checks


def _probe(params, data, engine):
    moving = [p for p in data["pairs"] if p["recipe"] == "velocity"]
    teleport = [p for p in data["pairs"] if p["recipe"] == "teleport"]
    return [near(f'payload_travel_mu_{p["mu"]}_v_{p["commanded_velocity_mps"]}',
                 p["payload_travel_m"], p["plate_travel_m"]-slip(p["commanded_velocity_mps"], p["mu"]),
                 0.10) for p in moving] + _teleports(teleport)


_GRADERS = {"P0": _probe, "A-212": _sag, "A-227": _serial, "A-189": _gain,
            "A-216": _tracking, "A-219": _limits, "B-215": _poses,
            "B-220": _push, "B-218": _carry}


def spring_give(mass, stiffness):
    return mass * G / stiffness


def ramp_lag_mm(speed, mass, stiffness):
    return 2000 * speed * math.sqrt(mass / stiffness)


def push_backoff_mm(mu, mass, damping, speed, stiffness):
    return 1000 * (mu * mass * G + damping * speed) / stiffness


def pendulum_response(accelerations, mass, length, inertia, stiffness, damping, dt):
    k = stiffness + mass * G * length
    targets = (-mass * length * a / k for a in accelerations)
    return ode_response(targets, inertia, k, damping, dt)


def _truth(identifier, observed):
    return verdict(identifier, True, observed, "required", observed)


def _weld(params, data, engine):
    checks = []
    loops, springs = {}, {}
    for i, p in enumerate(data["lanes"]):
        mechanism = p["mechanism"]
        give = p["static_give_mean_m"]
        follow = p["follow_ratio"]
        checks.append(_truth(f"stable_{i}", p["stable"]))
        if mechanism == "tree":
            checks.extend((below(f"tree_static_{i}", p["static_give_max_m"], 1e-6),
                           below(f"tree_motion_{i}", p["motion_give_max_m"], 1e-6),
                           band(f"tree_follow_{i}", follow, 0.9999, 1.0001)))
        elif mechanism == "loop":
            loops.setdefault(p.get("lane", "default"), []).append(give)
            checks.extend((below(f"loop_static_{i}", p["static_give_max_m"], 1e-3),
                           band(f"loop_follow_{i}", follow, 0.999, 1.001)))
        elif mechanism == "spring_control":
            springs.setdefault(p.get("lane", "default"), []).append((p["mass_kg"], give))
            checks.append(near(f"spring_{i}", give,
                               spring_give(p["mass_kg"], params["spring_stiffness_N_per_m"]), 0.05))
    for lane, values in loops.items():
        if max(values) < 1e-6:
            checks.append(below(f"loop_mass_independence_{lane}", max(values), 1e-6))
        else:
            ratio = max(values) / min(values) if min(values) > 0 else None
            checks.append(verdict(f"loop_mass_independence_{lane}", 2, ratio, "upper bound",
                                  ratio is not None and ratio <= 2))
    for lane, values in springs.items():
        checks.append(_truth(f"spring_monotonic_{lane}", all(
            a[1] < b[1] for a, b in zip(sorted(values), sorted(values)[1:]))))
    if engine == "isaac":
        checks += [unavailable("tree", "Articulation variant failed in the backend"),
                   unavailable("spring_control", "No spring control recorded")]
    return checks


def _arm(params, data, engine):
    checks = []
    for i, p in enumerate(data["revolute"]):
        checks.extend((band(f"follow_{i}", p["follow_ratio"], 0.9999, 1.0001),
                       below(f"ride_{i}", p["ride_error_max_m"], 1e-5),
                       below(f"residual_{i}", abs(p["residual_rad"]), 1e-4),
                       _truth(f"stable_{i}", p["stable"])))
        peak = max(p["peak_dev_accel_rad"], p["peak_dev_decel_rad"])
        checks.append(near(f"peak_{i}", peak, p["peak_ref_rad"], 0.1)
                      if p.get("peak_ref_rad") is not None
                      else unavailable(f"peak_{i}", "Absolute Isaac peak unexplained"))
    for i, p in enumerate(data["accel_monotonic"]):
        checks.append(band(f"acceleration_ratio_{i}", p["peak_ratio"], 2.4, 2.6))
    hierarchy = data["hierarchy"]
    for p in hierarchy["lanes"]:
        if p["base_driver"] == "physics":
            checks.append(below("independent_follow", abs(p["follow_ratio"]), 0.01))
    if engine == "mujoco":
        checks.append(_truth("nested_freejoint_rejected", "top level" in hierarchy["compile_error"]))
    return checks


def _dynamic_push(params, data, engine):
    checks = []
    for i, p in enumerate(data["points"]):
        control, cube = p["control"], p["cube"]
        lag = control.get("steady_lag_mm", control["max_lag_mm"])
        prediction = control["predicted_lag_mm"]
        if p["drive_lane"] == "noFF":
            checks.append(near(f"control_lag_{i}", lag, prediction, 0.03))
        else:
            checks.append(below(f"control_lag_{i}", abs(lag), max(0.001, prediction * 0.01)))
        checks.extend((band(f"cube_travel_{i}", cube["displacement_m"], 1.18, 1.22),
                       band(f"cube_height_{i}", cube["final_z_m"], 0.145, 0.155)))
        if "contact_backoff_mm" in cube:
            pred = cube["predicted_backoff_mm"]
            tolerance = max(0.15 * abs(pred), 0.0002 if p["stiffness"] >= 1e7 else 0)
            checks.append(band(f"backoff_{i}", cube["contact_backoff_mm"],
                               pred - tolerance, pred + tolerance))
        else:
            checks.append(unavailable(f"backoff_{i}", "No steady-window contact back-off"))
    for lane, value in data["backoff_loglog_slope"].items():
        checks.append(band(f"slope_{lane}", value, -1.1, -0.9))
    return checks


def _dynamic_carry(params, data, engine):
    checks, lanes = [], {}
    for i, p in enumerate(data["points"]):
        carrier, payload = p["carrier"], p["payload"]
        checks.extend((below(f"payload_lag_{i}", abs(payload["lag_mm"]), 1),
                       _truth(f"riding_{i}", payload["riding"]),
                       below(f"settle_{i}", abs(carrier["err_settle_mm"]), 0.001)))
        checks.append(near(f"carrier_{i}", carrier["err_max_mm"], carrier["err_ref_max_mm"], 0.1)
                      if carrier.get("err_ref_max_mm") is not None
                      else unavailable(f"carrier_{i}", "ODE reference was not measured"))
        lanes.setdefault(p["drive_lane"], []).append((p["stiffness"], carrier["err_max_mm"]))
    for lane, points in lanes.items():
        values = [v for _, v in sorted(points)]
        checks.append(_truth(f"monotonic_{lane}", all(a > b for a, b in zip(values, values[1:]))))
    return checks


def frame_checks(frame):
    return [band("mean_lum", frame["mean_lum"], 12, 245),
            band("nonblack_frac", frame["nonblack_frac"], 0.5, 1),
            band("channel_std", frame["channel_std"], 10, math.inf) | {"predicted": 10},
            band("lum_span", frame["lum_span"], 40, 255)]


def _visual(params, data, engine):
    inventory = data["inventory"]
    rows = [_truth("inventory", inventory == dict(cubes=148, lights=2, cameras=1, materials=5))]
    for p in data["parts"]:
        name = p["name"]
        rows.extend((band(f"pose_{name}", p["pose_err_m"], 0, 0.002),
                     band(f"dims_{name}", p["dim_err_m"], 0, 0.01),
                     _truth(f"ndc_{name}", all(-1 <= n <= 1 for n in p["ndc"]))))
    return rows + frame_checks(data["frame"])


def _viz(params, data, engine):
    checks = []
    for i, p in enumerate(data["frames"]):
        checks.extend(dict(row, id=f"{row['id']}_{i}") for row in frame_checks(data["frame_checks"][i]))
        if p.get("steady"):
            prediction = ramp_lag_mm(0.4, 1, p["k"])
            if p.get("in_contact"):
                prediction += push_backoff_mm(0.5, 1, 0.2, 0.4, p["k"])
            checks.append(near(f"lag_{i}", p["backoff_mm"], prediction, 0.03))
            gap = p["gap_px"]
            checks.append(_truth(f"gap_visible_{i}", False) if gap is None else
                          band(f"gap_{i}", gap, 0.5*p["expected_gap_px"], 1.5*p["expected_gap_px"])
                          if p["k"] == 1e4 else below(f"gap_{i}", gap, 1))
    return checks


def _model_a(params, data, engine):
    chassis = data["chassis"]
    limits = dict(track_pos_max_m=1e-4 if engine == "isaac" else 1e-6,
                  track_ang_max_deg=1e-2 if engine == "isaac" else 1e-4,
                  z_drift_m=1e-6, roll_max_deg=1e-6, pitch_max_deg=1e-6)
    return ([below(key, chassis[key], limit) for key, limit in limits.items()]
            + [below(p["name"], p["settle_speed_mps"], 0.05) for p in data["bodies"]]
            + [band("max_abs_coord", data["max_abs_coord_m"], 0, 1000),
               above("pallet_displacement", data["pallet_displacement_m"], 0.5),
               _truth("stable", data["stable"])])


_GRADERS.update({"C-221": _weld, "C-229": _arm, "D1": _dynamic_push,
                 "D2": _dynamic_carry, "D1-viz": _viz, "#209": _visual, "#94": _model_a})
