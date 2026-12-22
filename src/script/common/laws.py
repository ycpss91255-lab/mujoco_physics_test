"""Engine-independent physics predictions and acceptance criteria (SI units)."""

import math
from itertools import accumulate, product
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
    try:
        _coverage(item, data, engine)
        rows = _GRADERS[item](params, data, engine)
        if not rows:
            raise ValueError("empty grade")
        return rows
    except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as error:
        return [verdict("incomplete_evidence", "complete prescribed evidence", str(error),
                        "required cases and measurements", False)]


def _sag(params, data, engine):
    rows = []
    for p in data["points"]:
        k = p["stiffness_N_per_m"]
        rows.extend((near(f"droop_{k}", p["droop_mm"], sag_mm(params["mass_kg"], k), 0.02),
                     band(f"drift_{k}", p["drift_mm"], 0, 0.001)))
    control = data["damping_control"]
    values = [p["droop_mm"] for p in control["points"]]
    spread = max(values) - min(values)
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
        if engine != "isaac" or p.get("drift_mm") is not None:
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
            if engine == "isaac" and f"stored_{key}" not in p:
                continue
            stored = p[f"stored_{key}"]
            si = engine_gain(stored, p["joint_kind"]) if engine == "isaac" else stored
            rows.append(near(f"stored_{key}_{i}", si, p[f"config_{key}"],
                             1e-4 if engine == "isaac" else 1e-6))
        if engine == "mujoco" or "stored_bias_K" in p:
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
        if engine == "isaac" and p["applied_drive_force_N"] is None:
            rows.append(unavailable(f"drive_force_{i}", "Isaac measured the joint reaction"))
        else:
            rows.append(_truth(f"effort_source_{i}", p["effort_source"] in
                               ("qfrc_actuator", "backend_effort", "free_travel_acceleration")))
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
        if engine == "mujoco":
            rows.append(near(f"{recipe}_fixed_axes", lane["plate_fixed_axes_max_error"], 0, 0))
        elif engine == "gazebo":
            rows.extend((below(f"{recipe}_fixed_axes", lane["plate_lock_error_m"], 1e-6),
                         below(f"{recipe}_fixed_angle", lane["plate_max_angle_error_deg"], 1e-4)))
    return rows


CARRY_MU = (0.2, 0.5, 1.0)
CARRY_NOMINAL = (0.18, 0.6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.5, 6.0, 12.0)


def carry_speeds(mu):
    critical = critical_speed(mu, 1.1)
    return sorted((*CARRY_NOMINAL, *(critical * n / 40 for n in range(34, 45))))


class CarryTrace:
    """Record carry events in seconds elapsed since carrier motion starts."""

    def __init__(self, plate_half_length, payload_half_width, payload_rest_center_z, plate_top_z,
                 *, motion_start_s=0.0):
        self.motion_start_s = motion_start_s
        self.footprint_limit = plate_half_length - payload_half_width
        self.fall_height = payload_rest_center_z - 0.01
        self.plate_top_z = plate_top_z
        self.events = dict(full_footprint_loss=None, top_contact_loss=None,
                           first_fall=None, final_excursion=None)
        self.supported_displacement_m = 0.0
        self.regime_pitch_deg = 0.0
        self.had_top_contact = False

    def observe(self, sample, touching):
        """Record a post-step pose and return it on the motion-relative clock."""
        sample = {**sample, "time_s": sample["time_s"] - self.motion_start_s}
        z = sample["payload_z_m"]
        pitch = abs(sample["pitch_deg"])
        if self.events["full_footprint_loss"] is None:
            if abs(sample["center_lag_m"]) > self.footprint_limit:
                self.events["full_footprint_loss"] = sample
                self.regime_pitch_deg = pitch
            else:
                self.regime_pitch_deg = max(self.regime_pitch_deg, pitch)
                self.supported_displacement_m = max(self.supported_displacement_m,
                                                    abs(sample["payload_travel_m"]))
        on_top = touching and z >= self.plate_top_z
        if (self.had_top_contact and not on_top and self.events["full_footprint_loss"] is not None
                and self.events["top_contact_loss"] is None):
            self.events["top_contact_loss"] = sample
        self.had_top_contact |= on_top
        if z < self.fall_height and self.events["first_fall"] is None:
            self.events["first_fall"] = sample
        self.events["final_excursion"] = sample
        return sample


def payload_regime(pitch_deg):
    if not math.isfinite(pitch_deg) or pitch_deg < 0:
        raise ValueError("invalid peak payload pitch")
    return "tip" if pitch_deg > 10 else "slide"


def _carry(params, data, engine):
    rows, sliding_limits = [], []
    length = data["half_length_m"]
    tipping_mu = 1 if engine == "isaac" else data["payload_width_m"] / data["payload_height_m"]
    for mu in CARRY_MU:
        cases = sorted((p for p in data["pairs"] if p["mu"] == mu),
                       key=lambda p: p["commanded_velocity_mps"])
        prediction = critical_speed(mu, length)
        if mu >= tipping_mu:
            rows.append(unavailable(f"critical_speed_mu_{mu}", "Coulomb law outside sliding regime"))
            for p in cases:
                identifier = f'regime_mu_{mu}_v_{p["commanded_velocity_mps"]:.8g}'
                if engine == "isaac":
                    rows.append(unavailable(identifier, "pinned Isaac trace has no orientation"))
                else:
                    regime = payload_regime(p["regime_pitch_deg"])
                    rows.append(verdict(identifier, "slide or tip", regime, "pitch threshold 10°", True))
            continue
        carried = [p["commanded_velocity_mps"] for p in cases if p["payload_final_z_m"] > 0.45]
        failed = [p["commanded_velocity_mps"] for p in cases if p["payload_final_z_m"] <= 0.45]
        low, high = max(carried, default=None), min(failed, default=None)
        check = bracket_check(low, high, prediction)
        rows.append(dict(check, id=f"critical_speed_mu_{mu}"))
        if engine != "isaac":
            width = high - low if high is not None and low is not None else None
            rows.append(verdict(f"bracket_width_mu_{mu}", 0.05 * prediction, width,
                                "at most 5% of critical speed", width is not None and 0 < width <= 0.05 * prediction))
        sliding_limits.append(low)
        for p in cases:
            if p["payload_final_z_m"] > 0.45 and p["lag_m"] >= 0.05:
                v = p["commanded_velocity_mps"]
                rows.append(near(f"slip_mu_{mu}_v_{v:.8g}", p["lag_m"], slip(v, mu), 0.10))
    rows.append(_truth("friction_monotonic", all(
        a is not None and b is not None and a < b for a, b in zip(sliding_limits, sliding_limits[1:]))))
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
            check = verdict(identifier, "supported-phase measurement", None, "required", False)
        else:
            check = dict(teleport_check(supported, p["plate_travel_m"]), id=identifier)
        checks.append(dict(check, full_travel_fraction=abs(p["payload_travel_m"] / p["plate_travel_m"])))
    return checks


def _probe(params, data, engine):
    moving = [p for p in data["pairs"] if p["recipe"] == "velocity"]
    teleport = [p for p in data["pairs"] if p["recipe"] == "teleport"]
    return [near(f'payload_travel_mu_{p["mu"]}_v_{p["commanded_velocity_mps"]}',
                 p["payload_travel_m"], p["plate_travel_m"]-slip(p["commanded_velocity_mps"], p["mu"]),
                 0.10) for p in moving] + [
        dict(teleport_check(p["payload_travel_m"], p["plate_travel_m"]),
             id=f'teleport_mu_{p["mu"]}_v_{p["commanded_velocity_mps"]}')
        for p in teleport]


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
                      if engine != "isaac" or p.get("peak_ref_rad") is not None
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
        lag = control["max_lag_mm"] if engine == "isaac" else control["steady_lag_mm"]
        prediction = ramp_lag_mm(0.4, 1, p["stiffness"])
        if engine != "isaac":
            checks.append(_truth(f"stable_{i}", p["stable"] and cube["contact_frames"] > 0))
        if p["drive_lane"] == "noFF":
            checks.append(near(f"control_lag_{i}", lag, prediction, 0.03))
        else:
            checks.append(below(f"control_lag_{i}", abs(lag), max(0.001, prediction * 0.01)))
        checks.extend((band(f"cube_travel_{i}", cube["displacement_m"], 1.18, 1.22),
                       band(f"cube_height_{i}", cube["final_z_m"], 0.145, 0.155)))
        if engine != "isaac" or "contact_backoff_mm" in cube:
            damping = params.get("cube_damping_N_s_per_m", 0 if engine == "gazebo" else 0.2)
            pred = push_backoff_mm(params.get("mu", 0.5), params.get("cube_mass_kg", 1),
                                   damping, params.get("speed_mps", 0.4), p["stiffness"])
            tolerance = 0.15 * abs(pred)
            if engine != "mujoco" and p["stiffness"] >= 1e7:
                tolerance = max(tolerance, 0.0002)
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
        if engine == "mujoco":
            checks.append(_truth(f"stable_{i}", p["stable"]))
        checks.extend((below(f"payload_lag_{i}", abs(payload["lag_mm"]), 1),
                       above(f"riding_{i}", payload["final_z_m"], 0.45),
                       below(f"settle_{i}", abs(carrier["err_settle_mm"]), 0.001)))
        checks.append(near(f"carrier_{i}", carrier["err_max_mm"], carrier["err_ref_max_mm"], 0.1)
                      if engine != "isaac" or carrier.get("err_ref_max_mm") is not None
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
                     _truth(f"ndc_{name}", len(p["ndc"]) == 2 and all(-1 <= n <= 1 for n in p["ndc"]))))
    return rows + frame_checks(data["frame"])


def isaac_viz_record(raw):
    """Normalize the historical Isaac frame trace while preserving its physics clock."""
    dt = raw["physics_dt"]
    frames = [
        sample | {"k": point["stiffness"], "sample_id": sample["step"],
                  "sample_dt_s": dt, "backoff_mm": sample["back_off_mm"]}
        for point in sorted(raw["per_k"].values(), key=lambda point: point["stiffness"])
        for sample in point["frames"]
    ]
    params = {"warmup_s": raw["warmup_steps"] * dt}
    return dict(item="D1-viz", engine="isaac", params=params, measurements={"frames": frames},
                expected_engine_differences=[
                    f'Isaac {raw["isaac_variant"]} supplies a historical command/pose trace. '
                    "The pre-contact lag can be graded. Calibrated pixel edges, full frame "
                    "statistics, and synchronized contact measurements are unavailable."])


def _viz_lag(index, frame, prediction):
    lag_mm = 1000 * (frame["cmd_x_m"] - frame["actual_x_m"])
    return near(f"lag_{index}", lag_mm, prediction, 0.03)


def _viz(params, data, engine):
    if engine == "isaac":
        checks = [unavailable("gap", "Historical Isaac trace has no calibrated pixel edges"),
                  unavailable("frame_checks", "Historical Isaac trace has no full image statistics"),
                  unavailable("contact_lag", "Historical Isaac trace has no synchronized contact measurement")]
        gains = set()
        for i, frame in enumerate(data["frames"]):
            t = frame["t_s"]
            checks.append(near(f"sample_time_{i}", t, frame["sample_id"] * frame["sample_dt_s"], 1e-8))
            if 0.5 <= t - params["warmup_s"] < 1.9:
                gains.add(frame["k"])
                checks.append(_viz_lag(i, frame, ramp_lag_mm(0.4, 1, frame["k"])))
        if gains != {1e4, 1e6}:
            raise ValueError("steady pre-contact samples required at both gains")
        return checks
    checks = []
    for i, (p, stats) in enumerate(zip(data["frames"], data["frame_checks"], strict=True)):
        checks.extend(dict(row, id=f"{row['id']}_{i}") for row in frame_checks(stats))
        t = p["t_s"]
        gap = p["marker_edge_px"] - p["plate_edge_px"]
        lag = p["cmd_x_m"] - p["actual_x_m"]
        in_contact = p["in_contact"]
        scale = p["pixels_per_m"]
        if (type(p["sample_id"]) is not int or p["sample_dt_s"] <= 0 or scale <= 0
                or not all(math.isfinite(x) for x in (gap, lag, scale))):
            raise ValueError("invalid frame geometry or sample index")
        checks.append(near(f"sample_time_{i}", t, p["sample_id"] * p["sample_dt_s"], 1e-8))
        # Exclude startup and the collision transient. Grade the full steady ramp on either side.
        if t >= 0.5 and (t < 1.9 or t >= 2.5):
            prediction = ramp_lag_mm(0.4, 1, p["k"])
            if t >= 2.5:
                checks.append(_truth(f"contact_{i}", in_contact))
                prediction += push_backoff_mm(0.5, 1, params.get("cube_damping_Ns_per_m", 0.2), 0.4, p["k"])
            checks.append(_viz_lag(i, p, prediction))
            gap_px = lag * scale
            checks.append(band(f"gap_{i}", gap, max(10, gap_px - 2), gap_px + 2)
                          if p["k"] == 1e4 else band(f"gap_{i}", gap, -1, 2))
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


def require_cases(rows, keys, expected):
    observed = [tuple(row[k] for k in keys) for row in rows]
    if len(observed) != len(set(observed)) or set(observed) != set(expected):
        raise ValueError(f"missing, unexpected or duplicate cases keyed by {keys}")


def _one_key(rows, key, values):
    require_cases(rows, (key,), ((v,) for v in values))


def _coverage(item, data, engine):
    isaac = engine == "isaac"
    if item == "P0":
        require_cases(data["pairs"], ("recipe", "mu", "commanded_velocity_mps"),
                      product(("teleport", "velocity"), (0.2, 0.5), (0.5, 1.8)))
    elif item == "A-212":
        _one_key(data["points"], "stiffness_N_per_m", (5000, 10000, 100000, 500000, 1000000))
        _one_key(data["damping_control"]["points"], "damping_factor", (0.25, 0.5, 1, 2))
    elif item == "A-227":
        _one_key(data["chain"]["per_joint"], "joint", ("joint_0", "joint_1", "joint_2"))
        _one_key(data["coupling"]["held_joints"], "joint", ("joint_1", "joint_2"))
    elif item == "A-189":
        if isaac:
            if len(data["cases"]) != 5:
                raise ValueError("five Isaac drive readbacks required")
        else:
            kinds = ("hinge", "slide") if engine == "mujoco" else ("revolute", "prismatic")
            for name in ("cases", "dynamic"):
                require_cases(data[name], ("joint_kind", "config_K"), product(kinds, (180, 800)))
            if engine == "mujoco" and len(data["range_check"]["stored_rad"]) != 2:
                raise ValueError("both hinge range endpoints required")
    elif item == "A-216":
        ks = (500, 5000, 50000)
        _one_key(data["stiffness_sweep"], "K_Nm_per_rad",
                 [engine_gain(k, "hinge") for k in ks] if isaac else ks)
        repeat = data["repeatability"]
        keys = ("rms_tracking_error_rad_per_run", "steady_state_error_rad_per_run") if isaac else (
            "rms_per_run", "ss_per_run")
        if not all(len(repeat[k]) == 3 for k in keys):
            raise ValueError("three tracking repeats required")
    elif item == "A-219":
        caps = [p["max_force_N"] for p in data["effort_clamp"]["points"]]
        if len(caps) != 3 or any(not math.isclose(a, b) for a, b in zip(sorted(caps), (49.05, 117.72, 1e6))):
            raise ValueError("three prescribed effort caps required")
        if engine == "mujoco":
            _one_key(data["solver_iterations"]["points"], "iterations", (1, 4, 32))
    elif item in ("B-215", "B-220"):
        _one_key(data["lanes"], "recipe", ("teleport",) if isaac else ("teleport", "velocity"))
        if item == "B-215":
            names = ("leaf", "internal", "base", "odd") if isaac else (
                "leaf_link", "internal_link", "base_link", "odd_shape")
            for lane in data["lanes"]:
                _one_key(lane["shapes"], "name", names)
                for p in lane["shapes"]:
                    if not math.isfinite(p["pusher_final_z_m"]):
                        raise ValueError("pusher height is not finite")
    elif item == "B-218":
        if not isaac:
            if (data["payload_width_m"], data["payload_height_m"]) != (0.2, 0.2):
                raise ValueError("Isaac payload dimensions required")
            require_cases(data["teleport_control"], ("mu", "commanded_velocity_mps"),
                          product(CARRY_MU, (0.6, 1.8)))
            for p in data["pairs"]:
                for name in ("full_footprint_loss", "top_contact_loss", "first_fall", "final_excursion"):
                    if name not in p["travel_history"]:
                        raise ValueError(f"missing carry event {name}")
        require_cases([p | {"commanded_velocity_mps": round(p["commanded_velocity_mps"], 9)}
                       for p in data["pairs"]], ("mu", "commanded_velocity_mps"),
                      ((mu, round(v, 9)) for mu in CARRY_MU
                       for v in (CARRY_NOMINAL if isaac else carry_speeds(mu))))
    elif item == "C-221":
        profiles = {"loop": ("default",)} if isaac else (
            {"tree": ("default", "default_ramp"), "spring_control": ("default", "default_ramp"),
             "loop": ("default", "default_ramp", "stiff", "stiff_ramp")} if engine == "mujoco"
            else dict.fromkeys(("tree", "loop", "spring_control"), ("impulse", "ramp")))
        require_cases(data["lanes"], ("mechanism", "lane", "mass_kg"),
                      ((mechanism, profile, mass) for mechanism, lanes in profiles.items()
                       for profile in lanes for mass in (
                           (1, 10, 100) if mechanism == "spring_control" else (1, 10, 100, 1000))))
    elif item == "C-229":
        gains = [engine_gain(k, "hinge") for k in (1000, 10000)] if isaac else (1000, 10000)
        require_cases(data["revolute"], ("K", "accel"), product(gains, (2, 5)))
        if len(data["accel_monotonic"]) != 2:
            raise ValueError("both acceleration ratios required")
        _one_key(data["hierarchy"]["lanes"], "base_driver",
                 ("physics", "teleport") if engine == "gazebo" else ("physics",))
    elif item in ("D1", "D2"):
        lanes = ("noFF",) if isaac else ("noFF", "FF")
        require_cases(data["points"], ("drive_lane", "stiffness"), product(lanes, (1e4, 1e5, 1e6, 1e7)))
        if item == "D1" and not isaac and set(data["backoff_loglog_slope"]) != set(lanes):
            raise ValueError("both back-off slopes required")
    elif item == "D1-viz":
        require_cases(data["frames"], ("k", "i"), product((1e4, 1e6), range(32)))
        if isaac:
            return  # Historical data can grade trace lag without the port image artifacts.
        if not data["mp4"]:
            raise ValueError("video required")
        for gain in (1e4, 1e6):
            frames = sorted((p for p in data["frames"] if p["k"] == gain), key=lambda p: p["i"])
            for i, p in enumerate(frames):
                if abs(p["t_s"] - 4.98*i/31) > 0.02 or not p["png"]:
                    raise ValueError("frame missing from the prescribed time grid")
    elif item == "#209":
        _one_key(data["parts"], "name", ("base",) if isaac else ("base", "mast", "fork_left", "fork_right"))
        if isaac:
            _one_key(data["framing"], "name", ("robot_centroid", "base_pos", "mast_top", "fork_tip"))
    elif item == "#94":
        _one_key(data["bodies"], "name", ("pallet", "light_a", "light_b", "medium_a",
                 "heavy_backstop", "baffle_wall", "drop_a", "drop_b", "drop_c"))


def solver_health(row):
    """Read an explicit case flag, including the stable flag in older records."""
    health = row.get("solver_health")
    if health is not None:
        if health not in ("ok", "unstable"):
            raise ValueError(f"unknown solver health {health!r}")
        return health
    return "unstable" if row.get("stable") is False or row.get("solver_failure") else "ok"


ROLLUP_HEADER = "| Item | Isaac law | Gazebo law | MuJoCo law | Behavioral agreement with Isaac |"


def agreement_with_isaac(item, gazebo_available, mujoco_available):
    if item == "P0":
        return "N/A (no Isaac velocity-semantics record)"
    if not gazebo_available or not mujoco_available:
        return "N/A (three-engine evidence incomplete)"
    return {
        "A-212": "partial — Isaac high-gain undershoot and damping dependence. Hypothesis: PhysX-specific drive behavior. DART implicit spring at 1/60 s gives mg/k.",
        "A-216": "partial — tracking improves with stiffness in all engines. Isaac uses overdamped per-degree gains and a coarser step.",
        "A-219": "partial — effort-cap stall and position stop agree. Isaac held sag and velocity clamp deviate.",
        "B-218": "partial — carry and fall agree in sliding lanes. At μ=1 MuJoCo tips in some runs and Gazebo predominantly slides before falling. Isaac orientation is unavailable.",
        "B-220": "Gazebo differs — Isaac and MuJoCo push by pose teleport. Gazebo static-model teleport imparts negligible displacement.",
        "C-221": "partial — jointed carriage agrees. Isaac tree and spring controls are unavailable.",
        "C-229": "partial — carriage and acceleration scaling agree. Isaac absolute pendulum peaks remain unexplained.",
        "D1": "partial — all push the cube. Isaac low-gain following lag differs and its trace lacks steady contact-only back-off.",
        "D2": "differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain.",
        "D1-viz": "partial — moving plate and command marker agree visually. Isaac pixel-gap evidence is unavailable.",
    }.get(item, "agrees — common measured behavior")


def integrate_twist(pose, twist, duration, body_frame=True):
    x, y, heading = pose
    vx, vy, wz = twist
    turn = wz * duration
    if body_frame:
        half_turn = turn / 2
        scale = math.sin(half_turn) / half_turn if half_turn else 1
        angle = heading + half_turn
        vx, vy = scale * (vx * math.cos(angle) - vy * math.sin(angle)), scale * (
            vx * math.sin(angle) + vy * math.cos(angle))
    return x + vx * duration, y + vy * duration, heading + turn


def planar_drive(rows):
    try:
        require_cases(rows, ("case",), (("world_translation",), ("body_arc",)))
        limits = {"position_error_m": 0.01, "heading_error_rad": 1e-6,
                  "linear_error_mps": 1e-6, "angular_error_radps": 1e-6}
        return [band(f"{row['case']}_{key}", row[key], 0, maximum)
                for row in rows for key, maximum in limits.items()]
    except (KeyError, TypeError, ValueError) as error:
        return [verdict("incomplete_evidence", "both cases and all error metrics",
                        str(error), "prescribed cases", False)]


def load_precision(rows):
    try:
        require_cases(rows, ("stiffness",), ((1e5,), (5e3,)))
        checks = []
        for row in rows:
            k = row["stiffness"]
            checks.extend((near(f"droop_{k:g}", row["droop_mm"], sag_mm(10.1, k), 0.02),
                           near(f"contact_force_{k:g}", row["contact_force_N"], 10 * G, 0.02)))
        return checks
    except (KeyError, TypeError, ValueError) as error:
        return [verdict("incomplete_evidence", "both stiffnesses and contact forces",
                        str(error), "prescribed cases", False)]
