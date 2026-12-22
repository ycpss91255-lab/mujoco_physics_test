"""Fixed attachment and driven-base experiments."""

import json
import math
from pathlib import Path

import mujoco
import numpy as np

from . import drive, l2, laws


def weld_trial(mechanism, mass, ramp, dt, stiff=False, reference=None):
    geom = f'<geom type="box" size=".15 .15 .15" mass="{mass}" contype="0" conaffinity="0"/>'
    floating = mechanism in ("loop", "artic")
    joint = ""
    if floating:
        joint = '<freejoint/>'
    elif mechanism == "spring_control":
        joint = f'<joint type="slide" axis="0 0 1" stiffness="10000" damping="{200*math.sqrt(mass)}"/>'
    link = (f'<body name="link" pos=".3 0 0"><geom type="box" size=".15 .15 .15"'
            f' mass="{mass / 2}" contype="0" conaffinity="0"/></body>') if mechanism == "artic" else ""
    height = 1.4 if floating else -0.6
    child = f'<body name="cube" pos="0 0 {height}">{joint}{geom}{link}</body>'
    anchor = f'''<body name="base" pos="0 0 2" gravcomp="1">
        <joint name="base" type="slide" axis="1 0 0"/>
        <geom type="box" size=".15 .15 .15" mass="{l2.MASS}" contype="0" conaffinity="0"/>
        {child if not floating else ""}
        </body>'''
    solver = dict(solref=[0.002, 1], solimp=[0.99, 0.9999, 0.001]) if stiff else (
        dict(solref=[0.02, 1], solimp=[0.9, 0.95, 0.001]) if floating else {})
    equality = ""
    if floating:
        attrs = " ".join(f'{k}="{" ".join(map(str, v))}"' for k, v in solver.items())
        equality = f'<equality><weld body1="base" body2="cube" {attrs}/></equality>'
    model = mujoco.MjModel.from_xml_string(f'''<mujoco>
        <option timestep="{dt}" integrator="implicitfast"/>
        <worldbody>{anchor}{child if floating else ""}</worldbody>{equality}</mujoco>''')
    data = mujoco.MjData(model)
    mover = l2.Kinematic(model, "base", "velocity")
    base, cube = data.body("base"), data.body("cube")
    warmup, moving = (reference["warmup_steps"], reference["motion_steps"]) if reference else (
        drive.steps(1.5, dt), drive.steps(4, dt))
    speed = reference["anchor_speed_mps"] if reference else 0.5
    static, motion = [], []
    start = max_lag = internal_give = 0.0
    trace = []
    for i in range(warmup + moving):
        t = max(0, i - warmup) * dt
        x, v = 0.0, 0.0
        if i >= warmup:
            u = min(1, t / 0.5)
            v = speed * (u*u*(3-2*u) if ramp else 1)
            x = (0.25*(u**3-0.5*u**4) + 0.5*max(0, t-0.5)) if ramp else speed*t
        mover.slide(data, x, v, 2)
        mujoco.mj_step(model, data)
        l2.refresh_pose(model, data)
        give = float(np.linalg.norm(cube.xpos - base.xpos - (0, 0, -0.6)))
        (static if i < warmup else motion).append(give)
        if mechanism == "artic":
            expected_link = cube.xpos + cube.xmat.reshape(3, 3) @ np.array([.3, 0, 0])
            internal_give = max(internal_give, float(np.linalg.norm(data.body("link").xpos - expected_link)))
            if i % 6 == 0:
                trace.append(dict(t_s=data.time, give_m=give))
        if i == warmup - 1:
            start = float(cube.xpos[0])
        if i >= warmup:
            max_lag = max(max_lag, float(base.xpos[0]-cube.xpos[0]))
    mean = static[-1] if reference else float(np.mean(static[2*warmup//3:]))
    metrics = dict(mechanism=mechanism, lane=("stiff" if stiff else "default") + ("_ramp" if ramp else ""),
                solver_params=solver, dt_s=dt, mass_kg=mass, static_give_mean_m=mean,
                static_give_max_m=max(static), motion_give_max_m=max(motion),
                follow_ratio=float((cube.xpos[0]-start)/base.xpos[0]),
                lag_m=max_lag, anchor_travel_m=float(base.xpos[0]),
                body_travel_m=float(cube.xpos[0]-start), compliant=mean > 1e-4,
                stable=bool(np.isfinite(static+motion).all() and max(static+motion)<2))

    if mechanism == "artic":
        metrics.update(internal_give_max_m=internal_give, trace=trace)
    return metrics


def weld():
    rows = [weld_trial(mechanism, mass, ramp, 0.0001 if stiff else 0.001, stiff)
            for mechanism, stiff in (("tree", False), ("loop", False), ("loop", True),
                                     ("spring_control", False))
            for ramp in (False, True)
            for mass in ((1, 10, 100) if mechanism == "spring_control" else (1, 10, 100, 1000))]
    ratios = {}
    for row in rows:
        ratios.setdefault(f'{row["mechanism"]}_{row["lane"]}', []).append(row["static_give_mean_m"])
    return dict(spring_stiffness_N_per_m=10000, warmup_s=1.5, motion_s=4), dict(
        lanes=rows, mass_independence_ratio={k: max(v)/min(v) if min(v) else None for k,v in ratios.items()})


def artic():
    pinned = Path(__file__).resolve().parents[3] / "test/isaac_ref/C-221-artic.json"
    reference = json.loads(pinned.read_text())
    params = {name: reference[name] for name in (
        "warmup_steps", "motion_steps", "anchor_speed_mps", "physics_dt", "masses_kg",
    )}
    rows = [weld_trial("artic", mass, False, params["physics_dt"], reference=params)
            for mass in params["masses_kg"]]
    return params, {"lanes": rows, "isaac_error": reference["error"]}


def base_profile(t, acceleration):
    up = min(t, 0.5)
    cruise = min(max(t-0.5, 0), 0.5)
    down = min(max(t-1, 0), 0.5)
    return (acceleration*(0.5*up**2 + 0.5*(cruise+down) - 0.5*down**2),
            acceleration*(up-down))


def _base(child=""):
    return f'''<body name="base" pos="0 0 .5" gravcomp="1">
        <joint name="base" type="slide" axis="1 0 0"/>
        <geom type="box" size=".3 .3 .3" mass="{l2.MASS}" contype="0" conaffinity="0"/>
        {child}</body>'''


def arm_trial(k, acceleration, dt=0.001, damping=None, warmup=0, with_reference=True):
    mass, length = 2, 0.4
    inertia = mass*length**2 + mass*0.2**2/6
    damping = drive.critical_damping(k, inertia) if damping is None else damping
    arm = '''<body name="arm"><joint name="arm" type="hinge" axis="0 1 0"/>
        <geom name="arm" type="box" size=".1 .1 .1" pos="0 0 -.4" mass="2"
              contype="0" conaffinity="0"/></body>'''
    model = drive.model(_base(arm), drive.position("arm", k, damping), dt)
    data = mujoco.MjData(model)
    mover = l2.Kinematic(model, "base", "velocity")
    for _ in range(warmup):
        mujoco.mj_step(model, data)
    angles, accelerations = [], []
    ride_error = 0.0
    for tick in range(drive.steps(2.5, dt)):
        t = tick*dt
        x, v = base_profile(t, acceleration)
        mover.slide(data, x, v, 0.5)
        # Overwritten velocity alone hides base acceleration from the solver.
        # Apply the commanded acceleration in generalized coordinates too.
        acc = acceleration if t < 0.5 else -acceleration if 1 <= t < 1.5 else 0
        data.qfrc_applied[mover.velocity_address] = (l2.MASS + mass) * acc
        mujoco.mj_step(model, data)
        l2.refresh_pose(model, data)
        angles.append(abs(float(data.joint("arm").qpos[0])))
        accelerations.append(acc)
        ride_error = max(ride_error, float(np.linalg.norm(data.body("arm").xpos-data.body("base").xpos)))
    ref = laws.pendulum_response(accelerations, mass, length, inertia, k, damping, dt) if with_reference else None
    travel = float(data.body("base").xpos[0])
    arm_travel = float(data.geom("arm").xpos[0])
    return dict(K=k, D=damping, inertia=inertia, accel=acceleration, base_travel_m=travel,
                arm_travel_m=arm_travel, follow_ratio=arm_travel/travel,
                ride_error_max_m=ride_error, peak_dev_accel_rad=max(angles[:drive.steps(.5,dt)]),
                peak_dev_decel_rad=max(angles[drive.steps(1,dt):drive.steps(1.5,dt)]),
                peak_ref_rad=max(map(abs,ref)) if ref else None, residual_rad=angles[-1],
                stable=bool(np.isfinite(angles).all()) and not any(data.warning.number))


def hierarchy(dt):
    arm = '''<body name="arm" pos="0 0 0.1"><freejoint/>
        <geom type="box" size=".1 .1 .1" mass="2" contype="0" conaffinity="0"/>
        <body pos="0 0 -.2"><joint type="hinge" axis="0 1 0"/>
        <geom type="box" size=".1 .1 .1" mass="1" contype="0" conaffinity="0"/></body></body>'''
    try:
        drive.model(_base(arm), dt=dt)
    except ValueError as error:
        compile_error = str(error)
    else:
        compile_error = ""
    model = drive.model(_base()+arm, dt=dt)
    data = mujoco.MjData(model)
    mover = l2.Kinematic(model, "base", "velocity")
    for tick in range(drive.steps(2.5, dt)):
        mover.slide(data, *base_profile(tick*dt, 5), 0.5)
        mujoco.mj_step(model, data)
    l2.refresh_pose(model, data)
    base, arm = (float(data.body(name).xpos[0]) for name in ("base", "arm"))
    return dict(engine_mechanism="top-level independent freejoint", compile_error=compile_error,
                lanes=[dict(base_driver="physics", base_travel_m=base, arm_travel_m=arm, follow_ratio=arm/base)])


def arm():
    rows = [arm_trial(k, a) for k in (1000, 10000) for a in (2, 5)]
    ratios = [dict(K=a["K"], peak_ratio=b["peak_dev_accel_rad"]/a["peak_dev_accel_rad"])
              for a, b in zip(rows[::2], rows[1::2])]
    return dict(dt_s=0.001, warmup_s=0, settle_s=1), dict(
        revolute=rows, accel_monotonic=ratios, hierarchy=hierarchy(0.001))
