"""Primitive Model A chassis, pallet and clutter on a flat floor."""

import math

import mujoco
import numpy as np

from . import drive, l2
from .contact_runs import FLOOR


PARTS = (
    ("body", (0, 0, 0.5), (1.5, 1, 1)),
    ("mast_lower", (0.85, 0, 1.4), (0.15, 0.4, 1.8)),
    ("mast_upper", (0.85, 0, 1.3), (0.13, 0.35, 1.6)),
    ("carriage", (0.95, 0, 0.075), (0.08, 0.6, 0.15)),
    ("fork_left", (1.5, -0.2, 0.075), (1, 0.08, 0.05)),
    ("fork_right", (1.5, 0.2, 0.075), (1, 0.08, 0.05)),
)
CLUTTER = (
    ("light_a", "path", (2.4, .55, .12), (.22,)*3, .5),
    ("light_b", "path", (2.7, -.55, .12), (.22,)*3, .5),
    ("medium_a", "path", (3.1, .95, .16), (.32,)*3, 5),
    ("heavy_backstop", "backstop", (5.6, 0, .3), (.5, .5, .6), 50),
    ("baffle_wall", "baffle", (6.6, 0, .35), (.15, 2, .7), 30),
    ("drop_a", "drop", (-1.8, 3.2, 1), (.3,)*3, 2),
    ("drop_b", "drop", (.4, -3.4, 1.25), (.3,)*3, 2),
    ("drop_c", "drop", (1.6, 4.1, .85), (.25,)*3, 1),
)


def xyz(values):
    return " ".join(map(str, values))


def box(name, pos, dims, mass, mask):
    return (f'<geom name="{name}" type="box" pos="{xyz(pos)}" mass="{mass}" '
            f'size="{xyz(d/2 for d in dims)}" contype="{mask}" conaffinity="{mask}" '
            'condim="3" friction="0.5 0.005 0.0001"/>')


def smoothstep(t, duration):
    u = min(1, max(0, t/duration))
    return u*u*(3-2*u), 6*u*(1-u)/duration


def path(t):
    phase, rate = smoothstep(t, 8)
    angle, omega = (math.pi/3*v for v in smoothstep(t-8, 20))
    c, s = math.cos(angle), math.sin(angle)
    return (2.5*phase+4*s, 4*(1-c), 0), (math.cos(angle/2), 0, 0, math.sin(angle/2)), (
        2.5*rate+4*c*omega, 4*s*omega, 0, 0, 0, omega)


def run(dt=0.001):
    chassis = "".join(box(name, pos, dims, l2.MASS/len(PARTS), 2)
                      for name, pos, dims in PARTS)
    bodies = FLOOR + l2.body("chassis", "velocity", '<freejoint name="chassis"/>', "0 0 0", chassis)
    pallet = box("bottom", (0,0,.015), (1.2,.8,.03), 3, 3) + box("deck", (0,0,.145), (1.2,.8,.03), 8, 3)
    for i, (x, y) in enumerate((x,y) for x in (-.5,.5) for y in (-.35,.35)):
        pallet += box(f"leg_{i}", (x,y,.08), (.1,.1,.1), 1, 3)
    bodies += f'<body name="pallet" pos="3.5 0 0"><freejoint/>{pallet}</body>'
    for name, _, pos, dims, mass in CLUTTER:
        geom = box(name, (0,0,0), dims, mass, 3)
        bodies += f'<body name="{name}" pos="{xyz(pos)}"><freejoint/>{geom}</body>'
    model = drive.model(bodies, dt=dt)
    data = mujoco.MjData(model)
    motion = l2.Kinematic(model, "chassis", "velocity")
    records = [(data.body(name), int(model.body(name).dofadr[0]), role)
               for name, role in [("pallet", "pallet")] + [(row[0], row[1]) for row in CLUTTER]]
    for _ in range(drive.steps(2, dt)):
        motion.free(data, *path(0))
        mujoco.mj_step(model, data)
    l2.refresh_pose(model, data)
    baseline = [body.xpos.copy() for body, _, _ in records]
    settle = np.zeros(len(records))
    maximum = np.zeros(5)
    world_max, stable = 0.0, True
    window = drive.steps(8, dt)
    ticks = drive.steps(40, dt)
    for i in range(ticks):
        position, rotation, velocity = path(i*dt)
        motion.free(data, position, rotation, velocity)
        mujoco.mj_step(model, data)
        l2.refresh_pose(model, data)
        expected, quaternion, _ = path((i+1)*dt)
        body = data.body("chassis")
        matrix = body.xmat.reshape(3,3)
        track = np.linalg.norm(body.xpos-expected)
        chord = np.linalg.norm(body.xquat-quaternion)
        angle = math.degrees(4*math.asin(min(1, chord/2)))
        roll = abs(math.degrees(math.atan2(matrix[2,1], matrix[2,2])))
        pitch = abs(math.degrees(math.asin(np.clip(-matrix[2,0],-1,1))))
        maximum = np.maximum(maximum, (track, angle, abs(body.xpos[2]), roll, pitch))
        world_max = max(world_max, float(np.max(np.abs(data.xpos))))
        stable &= bool(np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all())
        if i >= ticks-window:
            settle += [np.linalg.norm(data.qvel[dof:dof+3]) for _, dof, _ in records]
    dynamic = [dict(name=body.name, role=role, displacement_m=float(np.linalg.norm(body.xpos-start)),
                    settle_speed_mps=float(speed/window), settled=bool(speed/window < .05))
               for (body, _, role), start, speed in zip(records, baseline, settle)]
    keys = ("track_pos_max_m", "track_ang_max_deg", "z_drift_m", "roll_max_deg", "pitch_max_deg")
    return dict(dt_s=dt, warmup_s=2, drive_s=40, pallet_mass_kg=15, l2_mass_kg=l2.MASS), dict(
        chassis=dict(zip(keys, map(float,maximum))), bodies=dynamic,
        pallet_displacement_m=dynamic[0]["displacement_m"], max_abs_coord_m=world_max, stable=stable)
