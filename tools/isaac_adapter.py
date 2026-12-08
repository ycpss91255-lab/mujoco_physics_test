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
}
ARTIFACT = "Isaac artifact (implicit drive, dt = 1/60)"
NOTES = {
    "A-212": [ARTIFACT + ". High stiffness and damping-control droop deviate from static equilibrium."],
    "A-216": ["Discretization regime. Coarse steps and overdamping preclude the primary ODE and scaling checks."],
    "A-219": [ARTIFACT + ". Held droop undershoots. Reaction-force read-back includes constraint force."],
    "B-218": ["The high-friction lag deviates from Coulomb slip. The pinned run contains no teleport control."],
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


_ADAPTERS = {"A-212": _sag, "A-227": _serial, "A-189": _gain, "A-216": _tracking,
             "A-219": _limits, "B-215": _poses, "B-218": _carry, "B-220": _push}


def adapt(item):
    suffix, driver = FILES[item]
    raw = json.loads((REFERENCE / f"{item}-{suffix}.json").read_text())
    if raw["error"] is not None:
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
