"""Normalize the pinned Isaac Sim 6.2.0 benchmark output."""

import argparse
import json
import math
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.script.common import laws
from src.script.common.schema import result, write

REFERENCE = Path(__file__).resolve().parents[1] / "test" / "isaac_ref"
FILES = {
    "A-189": ("gain", "exp_revolute_gain_scaling"),
    "A-212": ("sag", "exp_l25_sag_sweep"),
    "A-216": ("tracking", "exp_traj_tracking"),
    "A-219": ("limits", "exp_drive_limits"),
    "A-227": ("multijoint", "exp_multijoint_sag"),
    "B-215": ("hold", "exp_l2_kinematic_substitution"),
    "B-218": ("carry", "exp_l2_carry_speed_limit"),
    "B-220": ("push", "exp_l2_push_dynamic"),
    "C-221": ("seam", "exp_l2_loop_joint_boundary"),
    "C-229": ("basecarry", "exp_l2_base_carries_arm"),
    "D1": ("l25-push", "exp_l25_dynamic_interaction"),
    "D2": ("l25-carry", "exp_l25_dynamic_interaction"),
    "#209": ("visual-metric", "exp_visual_metric_acceptance"),
    "#94": ("modela-stability", "exp_modela_usd_stability"),
}
NOTES = {
    "A-212": ["Isaac high-stiffness sag and damping dependence deviate. Hypothesis: PhysX-specific drive handling."],
    "A-216": ["Discretization regime. Coarse steps and overdamping preclude the primary ODE and scaling checks."],
    "A-219": ["Isaac held droop undershoots. Reaction-force read-back includes constraint force."],
    "B-218": ["The μ=1 sweep sits at the tipping threshold. The pinned Isaac trace lacks orientation and a teleport control."],
    "D1": ["Isaac maxima include transients. The pinned trace lacks steady contact-only back-off."],
    "D2": ["The Isaac payload slips at high gain. Its finer step reduces slip at k = 1e5, with substantial slip at higher gains."],
    "#94": ["Isaac used the original USD asset. The primitive analog compares stability across different assets."],
}


def _sag(raw, params):
    params["mass_kg"] = raw["mass_kg"]
    points = [dict(p, stiffness_N_per_m=p["stiffness"], damping_Ns_per_m=p["damping_critical"],
                   dt_s=params["dt_s"]) for p in raw["points"]]
    return dict(points=points, damping_control=raw["damping_control"],
                loglog_slope=laws.slope([p["stiffness"] for p in points], [p["droop_mm"] for p in points]))


def _serial(raw, params):
    params["stiffness_N_per_m"] = raw["stiffness"]
    coupling = raw["coupling"]
    held = [dict(p, peak_at_time_s=(p["peak_at_step"]+1)*params["dt_s"]) for p in coupling["held_joints"]]
    return dict(chain=raw["chain"], coupling=dict(coupling, held_joints=held))


def _gain(raw, params):
    cases = []
    for p in raw["cases"]:
        for path in ("import_path", "runtime_apply_path"):
            k, d = p[path]["stiffness"], p[path]["damping"]
            cases.append(dict(path=path, joint_kind="hinge", config_K=k["deg_input"],
                              config_D=d["deg_input"], stored_K=k["stored"], stored_D=d["stored"],
                              unit="Nm/degree"))
    limits = json.loads((REFERENCE / "A-219-limits.json").read_text())
    linear = next(p for p in limits["gain_scaling_pi_over_180"]["cases"] if p["joint_kind"] == "prismatic")
    cases.append(dict(path="drive_limits", joint_kind="slide", config_K=800.0,
                      stored_K=linear["stored_stiffness_usd"], unit="N/m"))
    return dict(cases=cases, dynamic=[], range_check=None)


def _tracking(raw, params):
    rows = [dict(K_Nm_per_rad=laws.engine_gain(p["stiffness_stored"], "hinge"),
                 D=laws.engine_gain(p["damping_stored"], "hinge"), zeta=(180 / math.pi)**0.5,
                 dt_s=params["dt_s"], step=p["step_phase"], sine=p["sine_phase"], ref=None)
            for p in raw["stiffness_sweep"]]
    return dict(lane="isaac_mirror", stiffness_sweep=rows, repeatability=raw["repeatability"],
                loglog_slope=laws.slope([p["K_Nm_per_rad"] for p in rows],
                                        [p["sine"]["rms_tracking_error_mrad"] for p in rows]))


def _limits(raw, params):
    params.update(mass_kg=raw["mass_kg"], stiffness_N_per_m=raw["stiffness_ref"],
                  iteration_stiffness_N_per_m=raw["solver_iterations"]["stiffness"])
    effort = raw["effort_clamp"]
    rows = [dict(p, applied_drive_force_N=None) for p in effort["points"]]
    v = raw["velocity_clamp"]
    velocity = dict(supported=True, high_limit_peak_velocity_mps=v["high_limit_peak_velocity"],
                    low_limit_peak_velocity_mps=v["low_limit_peak_velocity"],
                    low_limit_setting_mps=v["low_limit_setting"], clamp_confirmed=v["clamp_confirmed"])
    return dict(effort_clamp=dict(effort, points=rows), velocity_clamp=velocity,
                position_limit=raw["position_limit"], solver_iterations=dict(raw["solver_iterations"], supported=True))


def _poses(raw, params):
    shapes = [dict(name=p["name"], geometry=dict(type=p["kind"], dimensions_m=p["dims"]),
                   max_position_error_m=p["max_pos_err_m"], max_angle_error_deg=p["max_ang_err_deg"],
                   contact_frames=p["pusher_carried_frames"], pusher_carried=p["pusher_carried"],
                   pusher_final_z_m=p["pusher_final_z_m"], zero_error=p["zero_error"]) for p in raw["bodies"]]
    return dict(lanes=[dict(recipe="teleport", shapes=shapes)], all_zero_error=raw["all_zero_error"])


def _push(raw, params):
    plate, cube = raw["plate"], raw["cube"]
    return dict(lanes=[dict(recipe="teleport", plate_max_pos_error_m=plate["max_pos_err_m"],
                            plate_max_pos_error_during_contact_m=plate["max_pos_err_contact_m"],
                            contact_frames=plate["contact_frames"], cube=dict(
                                start_x_m=cube["baseline_pos_m"][0], final_x_m=cube["final_pos_m"][0],
                                displacement_m=cube["displacement_x_m"], geometric_expected_m=1.2,
                                peak_speed_mps=cube["max_speed_mps"], final_z_m=cube["final_z_m"]))])


def _carry(raw, params):
    length, dt = raw["back_edge_reach_m"], params["dt_s"]
    pairs = [dict(p, recipe="velocity", plate_travel_m=p["plate_travel_x_m"],
                  payload_travel_m=p["payload_travel_x_m"], payload_final_z_m=p["payload_z_final_m"],
                  predicted_slip_m=laws.slip(p["commanded_velocity_mps"], p["mu"])) for p in raw["pairs"]]
    thresholds = []
    for p in raw["threshold_by_friction"].values():
        carried, failed = [value/dt for value in p["threshold_between_m"]]
        pred = laws.critical_speed(p["mu"], length)
        thresholds.append(dict(mu=p["mu"], predicted_v_crit_mps=pred, carried_max_v=carried,
                               failed_min_v=failed, bracket_contains_prediction_10pct=
                               laws.bracket_check(carried, failed, pred)["pass"]))
    return dict(half_length_m=length, dt_s=dt, pairs=pairs, thresholds=thresholds,
                teleport_control=[], friction_monotonic=raw["friction_monotonic"])


def _weld(raw, params):
    rows = [dict(mechanism="loop", mass_kg=p["mass_kg"], lane="default",
                 static_give_mean_m=p["static_give_norm_m"], static_give_max_m=p["static_give_norm_m"],
                 motion_give_max_m=p["max_give_norm_motion_m"], follow_ratio=p["follow_ratio"],
                 lag_m=p["max_lag_x_m"], anchor_travel_m=p["anchor_travel_x_m"],
                 body_travel_m=p["body_travel_x_m"], stable=p["stable"]) for p in raw["lanes"]]
    return dict(lanes=rows, mass_independence_ratio={"loop_default": 1.0})


def _arm(raw, params):
    rows = [dict(K=laws.engine_gain(p["stiffness_stored"],"hinge"),
                 D=laws.engine_gain(p["damping_stored"],"hinge"), inertia=p["axis_inertia_izz"],
                 accel=p["base_peak_accel_mps2"], base_travel_m=p["base_travel_x_m"],
                 arm_travel_m=p["arm_travel_x_m"], follow_ratio=p["follow_ratio"],
                 ride_error_max_m=p["ride_along_anchor_err_max_m"],
                 peak_dev_accel_rad=p["hold_peak_dev_accel_rad"],
                 peak_dev_decel_rad=p["hold_peak_dev_decel_rad"],
                 residual_rad=p["hold_residual_rad"], stable=p["stable"]) for p in raw["lanes"]]
    ratios = [dict(peak_ratio=p["peak_dev_rad"][1]/p["peak_dev_rad"][0])
              for p in raw["disturbance_scales_with_accel"].values()]
    history = json.loads((REFERENCE/"C-229-usd-child-6.0.1.json").read_text())
    return dict(revolute=rows, accel_monotonic=ratios, hierarchy=dict(
        engine_mechanism="USD child on Isaac 6.0.1", lanes=[
            dict(base_driver="physics", base_travel_m=p["base_travel_x_m"],
                 arm_travel_m=p["arm_root_travel_x_m"], follow_ratio=p["follow_ratio"])
            for p in history["lanes"]]))


def _dynamic_push(raw, params):
    return dict(points=[dict(stiffness=p["stiffness"], damping=p["damping_critical"],
                 drive_lane="noFF", control=dict(max_lag_mm=p["control_following_lag_mm"],
                     predicted_lag_mm=laws.ramp_lag_mm(raw["sweep_velocity_mps"],raw["slider_mass_kg"],p["stiffness"])),
                 cube=dict(max_lag_mm=p["backoff_overall_mm"], max_contact_lag_mm=p["backoff_contact_mm"],
                           max_minus_max_mm=p["contact_reaction_mm"], settle_lag_mm=p["steady_lag_mm"],
                           contact_frames=p["contact_frames"], displacement_m=p["cube_displacement_x_m"],
                           peak_speed_mps=p["cube_max_speed_mps"], final_z_m=p["cube_final_z_m"]))
                 for p in raw["points"]], backoff_loglog_slope={})


def _dynamic_carry(raw, params):
    return dict(points=[dict(stiffness=p["stiffness"], damping=p["damping_critical"], drive_lane="noFF",
                 carrier=dict(travel_m=p["carrier_travel_x_m"], err_max_mm=p["carrier_track_err_max_mm"],
                              err_plateau_mean_mm=p["carrier_track_err_plateau_mm"],
                              err_settle_mm=p["carrier_track_err_settle_mm"]),
                 payload=dict(travel_m=p["payload_travel_x_m"], lag_mm=p["payload_lag_mm"],
                              final_z_m=p["payload_z_final_m"], riding=p["payload_rode"],
                              delivery_ok=p["delivery_ok"])) for p in raw["points"]])


def _visual(raw, params):
    frame = raw["frame"]
    base = raw["key_prims"]["base"]
    authored = raw["key_prims"]["authored"]
    parts = [dict(name="base", pose_err_m=max(abs(a-b) for a,b in zip(base["world_pos"], authored["base_pos"])),
                  dim_err_m=max(abs(a-b) for a,b in zip(base["extent"], authored["base_dims"])),
                  ndc=raw["camera_framing"][1]["ndc"])]
    return dict(inventory={k:raw["inventory"][k] for k in raw["inventory_expected"]}, parts=parts,
                framing=raw["camera_framing"], frame=dict(mean_lum=frame["mean_luminance"],
                    nonblack_frac=frame["nonblack_fraction"], channel_std=frame["min_channel_std"],
                    lum_span=frame["luminance_span"]))


def _model_a(raw, params):
    lock = raw["chassis_lock"]
    bodies = [dict(name=p["name"].lower(), role=p["role"], displacement_m=p["displacement_m"],
                  settle_speed_mps=p["settle_mean_speed_mps"], settled=p["settled"])
              for p in raw["obstacles"]]
    return dict(chassis=dict(track_pos_max_m=max(p["max_pos_track_err_m"] for p in raw["cubes"]),
                             track_ang_max_deg=max(p["max_ang_track_err_deg"] for p in raw["cubes"]),
                             z_drift_m=lock["z_lock_max_dev_m"], roll_max_deg=lock["roll_lock_max_dev_deg"],
                             pitch_max_deg=lock["pitch_lock_max_dev_deg"]),
                bodies=bodies, pallet_displacement_m=bodies[0]["displacement_m"],
                max_abs_coord_m=raw["explosion_max_abs_coord_m"], stable=raw["stable"])


_ADAPTERS = {"A-212": _sag, "A-227": _serial, "A-189": _gain, "A-216": _tracking,
             "A-219": _limits, "B-215": _poses, "B-218": _carry, "B-220": _push, "C-221": _weld,
             "C-229": _arm, "D1": _dynamic_push, "D2": _dynamic_carry, "#209": _visual, "#94": _model_a}


def reference_name(item):
    return f"{item.lstrip('#')}-{FILES[item][0]}.json"


def load_reference(item):
    name = "D1-viz-6.0.1.json" if item == "D1-viz" else reference_name(item)
    return json.loads((REFERENCE / name).read_text())


def adapt(item):
    _, driver = FILES[item]
    raw = load_reference(item)
    if raw.get("error") is not None:
        raise ValueError(f"Isaac reference for {item} contains an error")
    params = {"gravity": raw.get("gravity", laws.G), "dt_s": raw.get("physics_dt")}
    normalized = _ADAPTERS[item](raw, params)
    return result(item, "isaac", {"isaac_sim": raw["isaac_variant"]}, f"src/script/{driver}.py",
                  params, normalized, laws.grade(item, params, normalized, engine="isaac"), [],
                  NOTES.get(item, ()), git_sha=(REFERENCE / "SHA").read_text().strip(),
                  image="Isaac Sim 6.2.0 (pinned reference)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("item", choices=FILES)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    write(args.out, adapt(args.item))


if __name__ == "__main__":
    main()
