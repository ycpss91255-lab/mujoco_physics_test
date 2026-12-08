"""Run the pinned Isaac inputs through MuJoCo without gating on the comparison."""


import mujoco
import numpy as np

from . import coexistence, contact_runs, drive, drive_runs, interaction, laws, model_a, visual_runs


def _sag(raw):
    dt, mass, target = (raw[key] for key in ("physics_dt", "mass_kg", "target_m"))
    duration = raw["settle_steps"]*dt

    def point(k, d):
        _, positions, _, stable = drive_runs._hold(
            k,d,target,dt,mass,duration=duration,return_health=True)
        return dict(stiffness_N_per_m=k, damping_Ns_per_m=d, settled_position_m=positions[-1],
                    droop_mm=1000*(target-positions[-1]),
                    drift_mm=1000*float(np.ptp(positions[-60:])), stable=stable)

    points = [point(p["stiffness"],p["damping_critical"]) for p in raw["points"]]
    control = raw["damping_control"]
    rows = [dict(point(control["fixed_stiffness"], p["damping"]),damping_factor=p["damping_factor"])
            for p in control["points"]]
    return dict(points=points, damping_control=dict(points=rows, fixed_stiffness=control["fixed_stiffness"],
                droop_spread_mm=float(np.ptp([p["droop_mm"] for p in rows]))))


def _limits(raw):
    dt, k, mass = (raw[key] for key in ("physics_dt","stiffness_ref","mass_kg"))
    duration = raw["settle_steps"]*dt

    def run(stiffness, target, cap, upper=2, iterations=100):
        attrs = f'actuatorfrcrange="-{cap} {cap}"'
        _, trace, _, stable = drive_runs._hold(stiffness, drive.critical_damping(stiffness,mass),
                                             target,dt,mass,f"-2 {upper}",attrs,iterations,
                                             duration,return_health=True)
        return dict(settled_position_m=trace[-1], droop_mm=1000*(target-trace[-1]),
                    stable=stable, peak_position_m=max(trace), drift_mm=1000*float(np.ptp(trace[-60:])))

    effort = [dict(run(k,p["target_m"],p["max_force_N"]), max_force_N=p["max_force_N"])
              for p in raw["effort_clamp"]["points"]]
    p = raw["position_limit"]
    position = run(k,p["commanded_target_m"],1e7,p["upper_limit_m"])
    position.update(overshoot_past_limit_mm=1000*(position["peak_position_m"]-p["upper_limit_m"]),
                    settled_error_from_limit_mm=1000*(position["settled_position_m"]-p["upper_limit_m"]))
    solver_k = raw["solver_iterations"]["stiffness"]
    iterations = [dict(run(solver_k,.5,1e7,iterations=p["solver_position_iterations"]),
                       iterations=p["solver_position_iterations"]) for p in raw["solver_iterations"]["points"]]
    return dict(effort_clamp=dict(points=effort), position_limit=position,
                solver_iterations=dict(points=iterations, droop_spread_mm=float(np.ptp(
                    [p["droop_mm"] for p in iterations]))),
                velocity_clamp=dict(reason="No native MuJoCo joint velocity limit"))


def _gain(raw):
    cases = []
    for p in raw["cases"]:
        k, d = (p["gain_deg"][key] for key in ("stiffness","damping"))
        model = drive.model('<body><joint name="hinge" type="hinge"/>'
                            '<geom size=".1" mass="1"/></body>',drive.position("hinge",k,d))
        cases.extend(dict(path=path,joint_kind="hinge",config_K=k,
                          stored_K=float(model.actuator_gainprm[0,0]),
                          stored_D=float(-model.actuator_biasprm[0,2]))
                     for path in ("import_path","runtime_apply_path"))
    model = drive.model('<body><joint name="slide" type="slide"/>'
                        '<geom size=".1" mass="1"/></body>',drive.position("slide",800,0))
    return dict(cases=cases+[dict(path="drive_limits",joint_kind="slide",config_K=800,
                                  stored_K=float(model.actuator_gainprm[0,0]))])


def _carry(raw):
    dt = raw["physics_dt"]
    rows = [contact_runs.carry_trial(p["mu"],p["commanded_velocity_mps"],"velocity",
                                     duration=raw["carry_steps"]*dt, dt=dt,
                                     warmup=raw["warmup_steps"]*dt) for p in raw["pairs"]]
    thresholds = []
    for mu in raw["frictions"]:
        passed = [p["commanded_velocity_mps"] for p in rows if p["mu"] == mu and p["payload_carried"]]
        failed = [p["commanded_velocity_mps"] for p in rows if p["mu"] == mu and not p["payload_carried"]]
        thresholds.append(dict(mu=mu,carried_max_v=max(passed,default=None),
                               failed_min_v=min(failed,default=None)))
    return dict(pairs=rows, thresholds=thresholds)


def _weld(raw):
    return dict(lanes=[coexistence.weld_trial("loop", mass, False, raw["physics_dt"], reference=raw)
                       for mass in raw["masses_kg"]])


def _arm(raw):
    dt = raw["physics_dt"]
    rows = [coexistence.arm_trial(laws.engine_gain(p["stiffness_stored"],"hinge"),
                                 p["base_peak_accel_mps2"], dt,
                                 laws.engine_gain(p["damping_stored"],"hinge"),
                                 raw["warmup_steps"], with_reference=False) for p in raw["lanes"]]
    return dict(revolute=rows,hierarchy=coexistence.hierarchy(dt))


_RUNS = {
    "A-189":_gain, "A-212":_sag, "A-216":lambda r:drive_runs.tracking(r)[1],
    "A-219":_limits, "A-227":lambda r:drive_runs.serial(r)[1],
    "B-215":lambda r:contact_runs.poses(r)[1], "B-218":_carry, "B-220":lambda r:contact_runs.push(r)[1],
    "C-221":_weld, "C-229":_arm,
    "D1":lambda r:dict(points=[interaction.push_point(p["stiffness"],"noFF",r["physics_dt"],matched=True)
                               for p in r["points"]]),
    "D2":lambda r:dict(points=[interaction.trial(p["stiffness"],"noFF","carry",dt=r["physics_dt"],matched=True)
                               for p in r["points"]]),
    "#94":lambda r:model_a.run(r["physics_dt"])[1],
    "#209":lambda r:None,
}

NOTES = {
    "A-212": "At Isaac’s 1/60 s step, MuJoCo’s explicit drive is unstable at k = 1e6 "
             "for damping factors 0.25, 0.5 and 1. The 2× case settles to mg/k.",
    "A-189":"MuJoCo stages expose SI gains. Isaac angular readback is converted to SI before computing deviation.",
    "A-216":"Uses Isaac's stored angular gains converted to SI and the recorded overdamping.",
    "A-219":"MuJoCo has no native velocity clamp. Joint-stop and constraint-solver semantics differ.",
    "B-215":"Uses the recorded zero-velocity pose setter and the same height proxy for contact frames.",
    "C-221":"MuJoCo weld impedance allows deflection at finite compliance. Isaac's static value is near its readback floor.",
    "C-229":"Maximal-coordinate pendulum uses Isaac drive gains and the authored box inertia. USD hierarchy uses the 6.0.1 reference.",
    "D1":"Uses the post-step absolute maximum and settle-mean measurements. The PhysX velocity target was inert in the reference.",
    "D1-viz":"Uses the historical camera and the 32 Isaac physics sample indices per gain.",
    "D2":"Uses the post-step absolute tracking error and Isaac's coarse step. Coarse steps can destabilize MuJoCo's explicit stiffness.",
    "#209":"Same scene and lens. Pixel statistics vary with lighting and renderer implementation.",
    "#94":"Same timing, path and clutter. The primitive forklift and 15 kg pallet are approximations of the unavailable USD.",
}


def run(item, raw, artifact_dir):
    params = {}
    if item == "94-local":
        params, data = model_a.run_local(raw["physics_dt"])
        artifacts = None
    elif item == "#209":
        _, data, artifacts = visual_runs.visual(artifact_dir)
    elif item == "D1-viz":
        _, data, artifacts = visual_runs.viz(artifact_dir, raw)
    else:
        data, artifacts = _RUNS[item](raw), None
    _record_health(data)
    timing = {key:value for key,value in raw.items() if key.endswith("_steps") or key in ("steps","physics_dt")}
    return dict(params | timing, lane="isaac-matched"), data, artifacts



def _record_health(data):
    """Attach health to each measured case and propagate failed sweep aggregates."""
    if isinstance(data, list):
        for row in data:
            _record_health(row)
            if isinstance(row, dict):
                row.setdefault("solver_health", laws.solver_health(row))
        return
    if not isinstance(data, dict):
        return
    for child in data.values():
        _record_health(child)
    if "stable" in data:
        data["solver_health"] = laws.solver_health(data)
