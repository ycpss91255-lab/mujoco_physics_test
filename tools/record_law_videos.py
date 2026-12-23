"""Record the existing MuJoCo law experiments. Run from the repository root."""

import argparse
from contextlib import contextmanager
from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

FPS = 60
SIZE = (768, 432)


@dataclass(frozen=True)
class Case:
    # Zero-based MjData allocation order in the corresponding law runner.
    trial: int
    start: float
    end: float
    label: str
    target: tuple[float, float, float] = (0, 0, 0.5)
    distance: float = 3.2


CASES = {
    "P0": (
        Case(2, 0.9, 3, "Velocity-bearing plate | mu 0.5, 0.5 m/s", (0.5, 0, 0.5)),
        Case(6, 0.9, 3, "Mocap plate | mu 0.5, 0.5 m/s", (0.5, 0, 0.5)),
    ),
    "A-212": (Case(0, 0.001, 0.9, "10 kg | k = 5,000 N/m", (0, 0, 0.35), 1.4),),
    "A-227": (
        Case(0, 0.001, 0.8, "Three loaded slides settle under gravity", (0, 0, 0.46), 1.8),
        Case(0, 13.30, 14.30, "Step the top drive while holding the lower two", (0, 0, 0.63), 2.5),
    ),
    "A-216": (Case(0, 0.0001, 7.5, "Hinge tracking | k = 500 Nm/rad", (0, 0, 0), 1.7),),
    "A-219": (
        Case(2, 0.001, 2, "Effort below weight | lift falls to its lower stop", (0, 0, -0.7), 4.4),
        Case(3, 0.0001, 0.16, "Tuned upper stop", (0, 0, 0.55), 2.4),
        Case(4, 0.001, 0.24, "Default upper stop", (0, 0, 0.75), 3.2),
    ),
    "A-189": (Case(0, 0.001, 0.7, "Hinge under 1 Nm | angle shown at 200x", (0, 0, 0), 1.7),),
    "B-215": (
        Case(0, 0.001, 3, "Four velocity-bearing shapes under contact", (4.5, 0, 0.8), 12),
        Case(0, 3.001, 6, "Close-up | base link and dynamic pusher", (6, 0, 1.1), 2.65),
    ),
    "B-218": (
        Case(32, 1, 3.4, "Slide | mu 0.5, 3.039 m/s | carried", (3.8, 0, 0.6), 9.5),
        Case(33, 1, 3.4, "Slide | mu 0.5, 3.121 m/s | falls", (3.8, 0, 0.6), 9.5),
        Case(55, 1, 2.25, "Tip | mu 1, 4.181 m/s | motion clock", (2.7, 0, 0.6), 6.5),
        Case(55, 5.9, 6, "Final excursion | motion clock", (3.8, 0, 0.35), 3.2),
    ),
    "B-220": (
        Case(0, 1, 8, "Velocity-bearing plate pushes a 1 kg cube", (1.1, 0, 0.35), 3.5),
        Case(1, 1, 8, "Mocap overlap recovery moves the cube", (1.1, 0, 0.35), 3.5),
    ),
    "C-221": (
        Case(2, 0.001, 5.5, "Tree attachment | 100 kg", (1, 0, 1.65), 3.6),
        Case(10, 0.001, 5.5, "Equality weld | 100 kg | default impedance", (1, 0, 1.65), 3.6),
        Case(26, 0.001, 5.5, "Spring control | 100 kg", (1, 0, 1.65), 3.6),
    ),
    "C-229": (Case(1, 0.001, 2.5, "Hinged arm follows accelerating base | a = 5 m/s^2", (1.25, 0, 0.35), 4.2),),
    "D1": (Case(0, 1, 8, "L2.5 push | k = 10,000 N/m | no feed-forward", (1.1, 0, 0.35), 3.6),),
    "D2": (Case(0, 1, 8, "L2.5 carry | k = 10,000 N/m | no feed-forward", (2.35, 0, 0.45), 6.4),),
    "D2-fine": tuple(
        Case(index, 1, 6, f"240 Hz physics | k = {gain:,} N/m", (2.35, 0, 0.45), 6.4)
        for index, gain in enumerate((10_000, 100_000, 1_000_000))
    ),
    "D1-viz": (Case(0, 0, 5, "Command marker versus plate face | k = 10^4 and 10^6 N/m"),),
    "#209": (Case(0, 0, 6, "Static acceptance camera | primitive forklift"),),
    "#94": (Case(0, 0.001, 42, "Primitive Model A | fork engagement, turn and settling", (3.0, 0, 0.7), 13),),
    "C-221-artic": tuple(
        Case(trial, 0, 5.5, f"Floating weld | {mass:g} kg root", (1.15, 0, 1.7), 3.6)
        for trial, mass in enumerate((1, 10, 100, 1000))
    ),
    "94-local": (Case(0, 0.001, 42, "Staged Model A | approach, turn and settle", (3.0, 0, 0.7), 13),),
}


# Paths into the law measurements are shared by the HUD and the numerical check.
METRICS = {
    "P0": {
        "Velocity payload travel {v:.4f} m": "pairs.2.payload_travel_m",
        "Mocap payload travel {v:.4f} m": "pairs.6.payload_travel_m",
    },
    "A-212": {
        "Settled droop {v:.3f} mm": "points.0.droop_mm",
        "mg/k {v:.3f} mm": "points.0.predicted_mm",
    },
    "A-227": {
        "Tip sag {v:.2f} mm": "chain.cumulative_tip_error_mm",
        "Prediction {v:.2f} mm": "chain.sum_of_predicted_mm",
        "Held joint peak {v:.2f} mm": "coupling.held_joints.0.peak_transient_deviation_mm",
    },
    "A-216": {
        "Sine RMS {v:.3f} mrad": "stiffness_sweep.0.sine.rms_tracking_error_mrad",
        "ODE RMS {v:.3f} mrad": "stiffness_sweep.0.ref.rms_mrad",
    },
    "A-219": {
        "Applied effort {v:.2f} N": "effort_clamp.points.2.applied_drive_force_N",
        "Overshoot tuned {v:.3f} mm": "position_limit.overshoot_past_limit_mm",
        "Default {v:.2f} mm": "default_position_limit.overshoot_past_limit_mm",
    },
    "A-189": {
        "Effective gain {v:.0f} Nm/rad": "dynamic.0.K_eff",
        "Configured gain {v:.0f} Nm/rad": "dynamic.0.config_K",
        "+180 deg = {v:.5f} rad": "range_check.stored_rad.1",
    },
    "B-215": {
        "Base peak error {v:.3g} m": "lanes.0.shapes.2.max_position_error_m",
        "Base contact steps {v:d}": "lanes.0.shapes.2.contact_frames",
    },
    "B-218": {
        "Slide bracket {v:.3f}": "thresholds.1.carried_max_v",
        "to {v:.3f} m/s": "thresholds.1.failed_min_v",
        "Tip pitch {v:.1f} deg at footprint loss": "pairs.51.regime_pitch_deg",
        "Footprint {v:.3f} s": "pairs.51.travel_history.full_footprint_loss.time_s",
        "Top contact {v:.3f} s": "pairs.51.travel_history.top_contact_loss.time_s",
        "Fall {v:.3f} s": "pairs.51.travel_history.first_fall.time_s",
        "Final {v:.3f} s": "pairs.51.travel_history.final_excursion.time_s",
    },
    "B-220": {
        "Velocity cube travel {v:.4f} m": "lanes.0.cube.displacement_m",
        "Mocap cube travel {v:.4f} m": "lanes.1.cube.displacement_m",
    },
    "C-221": {
        "Tree give {v:.3g} m": "lanes.2.static_give_mean_m",
        "Weld give {v:.6f} m": "lanes.10.static_give_mean_m",
        "Spring give {v:.4f} m": "lanes.26.static_give_mean_m",
    },
    "C-229": {
        "Acceleration peak {v:.6f} rad": "revolute.1.peak_dev_accel_rad",
        "ODE peak {v:.6f} rad": "revolute.1.peak_ref_rad",
        "Follow ratio {v:.3f}": "revolute.1.follow_ratio",
    },
    "D1": {
        "Unloaded lag {v:.3f} mm": "points.0.control.steady_lag_mm",
        "Contact back-off {v:.3f} mm": "points.0.cube.contact_backoff_mm",
        "Cube travel {v:.4f} m": "points.0.cube.displacement_m",
    },
    "D2": {
        "Peak carrier error {v:.2f} mm": "points.0.carrier.err_max_mm",
        "Payload travel {v:.4f} m": "points.0.payload.travel_m",
        "Delivery lag {v:.2g} mm": "points.0.payload.lag_mm",
    },
    "D2-fine": {
        f"k = {gain:,} lag {{v:+.3g}} mm": f"points.{index}.payload.lag_mm"
        for index, gain in enumerate((10_000, 100_000, 1_000_000))
    },
    "#209": {
        "{v:d} boxes": "inventory.cubes", "{v:d} lights": "inventory.lights",
        "{v:d} camera": "inventory.cameras", "{v:d} materials": "inventory.materials",
        "Mean luminance {v:.2f}": "frame.mean_lum",
    },
    "#94": {
        "Peak chassis error {v:.3g} m": "chassis.track_pos_max_m",
        "Pallet displacement {v:.3f} m": "pallet_displacement_m",
    },
    "C-221-artic": {
        "1 kg peak give {v:.3g} m": "lanes.0.motion_give_max_m",
        "10 kg {v:.3g} m": "lanes.1.motion_give_max_m",
        "100 kg {v:.3g} m": "lanes.2.motion_give_max_m",
        "1000 kg {v:.3g} m": "lanes.3.motion_give_max_m",
    },
}


METRICS["94-local"] = METRICS["#94"]


def frame_times(start, duration):
    start = Fraction(str(start))
    duration = Fraction(str(duration))
    return [start + Fraction(index, FPS) for index in range(math.ceil(duration * FPS))]


def case_times(case):
    duration = Fraction(str(case.end)) - Fraction(str(case.start))
    return frame_times(case.start, duration)


def verify_metrics(observed, expected):
    for key, value in expected.items():
        if key not in observed or not math.isclose(observed[key], value, rel_tol=1e-6, abs_tol=1e-8):
            raise ValueError(f"{key}: recorded {observed.get(key)!r}, expected {value!r}")


def values(item, measurements):
    if item == "D1-viz":
        frames = measurements["frames"]
        return {f"Steady gap at {gain:.0e} N/m {{v:g}} px": max(
            f["marker_edge_px"] - f["plate_edge_px"] for f in frames
            if f["k"] == gain and f["in_contact"] and 2.9 <= f["t_s"] <= 4.9
        ) for gain in (10000, 1000000)}
    metrics = {}
    for label, path in METRICS[item].items():
        value = measurements
        for key in path.split("."):
            value = value[int(key)] if isinstance(value, list) else value[key]
        metrics[label] = round(value, 2) if path == "frame.mean_lum" else value
    return metrics


def hud(image, item, label, detail, summary):
    from PIL import ImageDraw, ImageFont

    draw = ImageDraw.Draw(image)
    header = ImageFont.load_default(size=22)
    small = ImageFont.load_default(size=16)
    width, height = image.size
    draw.rectangle((0, 0, width, 68), fill="#111c2c")
    draw.text((16, 9), f"{item}   {label}", font=header, fill="white")
    draw.text((16, 41), detail, font=small, fill="#b9ddff")
    lines = summary.split("\n")
    draw.rectangle((0, height - 15 - 23 * len(lines), width, height), fill="#111c2c")
    for index, line in enumerate(lines):
        draw.text((16, height - 9 - 23 * (len(lines) - index)), line, font=small, fill="white")
    return image


def metrics_summary(metrics):
    labels = [label.format(v=value) for label, value in metrics.items()]
    if len(labels) > 4:
        return "   |   ".join(labels[:3]) + "\n" + "   |   ".join(labels[3:])
    return "   |   ".join(labels)


def sample_detail(item, case, data, view):
    t = data.time
    if item in {"P0", "B-218", "B-220", "D1", "D2", "D2-fine"}:
        plate, cube = (view.body(name).xpos for name in ("plate", "cube"))
        detail = f"Motion {max(0, t-1):.3f} s   |   plate x {plate[0]:.3f} m   |   payload x {cube[0]:.3f} m, z {cube[2]:.3f} m"
        if item == "B-218" and case.trial == 55:
            matrix = view.body("cube").xmat.reshape(3, 3)
            pitch = math.degrees(math.atan2(-matrix[2, 0], matrix[2, 2]))
            detail = (f"Motion {t-1:.3f} s   |   simulation {t:.3f} s   |   lag {plate[0]-cube[0]:.3f} m"
                      f"   |   pitch {pitch:.1f} deg")
        if item in {"D1", "D2", "D2-fine"}:
            detail = f"Motion {max(0, t-1):.3f} s   |   drive error {(data.ctrl[0]-plate[0])*1000:+.3f} mm   |   payload x {cube[0]:.3f} m"
        return detail
    if item in {"A-212", "A-227"}:
        gaps = " / ".join(f"{1000*(target-q):.2f}" for target, q in zip(data.ctrl, data.qpos, strict=True))
        return f"Simulation {t:.3f} s   |   target minus position {gaps} mm"
    if item == "A-216":
        return f"Simulation {t:.3f} s   |   command {data.ctrl[0]:+.4f} rad   |   hinge {data.qpos[0]:+.4f} rad"
    if item == "A-189":
        return f"Simulation {t:.3f} s   |   hinge {1000*data.qpos[0]:+.3f} mrad"
    if item == "A-219":
        return f"Simulation {t:.3f} s   |   lift {data.qpos[0]:+.4f} m   |   applied {data.qfrc_actuator[0]:.2f} N"
    if item == "C-221":
        base, cube = (view.body(name).xpos for name in ("base", "cube"))
        return f"Simulation {t:.3f} s   |   vertical give {1000*(base[2]-cube[2]-.6):+.4f} mm"
    if item == "C-221-artic":
        base, cube, link = (view.body(name).xpos for name in ("base", "cube", "link"))
        give = math.hypot(cube[0] - base[0], cube[1] - base[1], cube[2] - base[2] + 0.6)
        span = math.dist(cube, link)
        return f"Simulation {t:.3f} s   |   weld give {1000*give:.3f} mm   |   root to child {span:.3f} m"
    if item == "C-229":
        return f"Simulation {t:.3f} s   |   base x {data.qpos[0]:.3f} m   |   hinge {1000*data.qpos[1]:+.3f} mrad"
    if item in {"#94", "94-local"}:
        return f"Simulation {t:.2f} s   |   pallet x {view.body('pallet').xpos[0]:.3f} m"
    return f"Simulation {t:.3f} s   |   four independently driven L2 bodies and dynamic pushers"


def decorate(mujoco, np, renderer, item, model, view, data):
    """Draw presentation geometry for the law models with inertial-only bodies."""
    scene = renderer.scene
    blue = (0.16, 0.57, 0.96, 1)
    green = (0.27, 0.94, 0.61, 1)
    gold = (0.99, 0.60, 0.25, 1)

    def box(pos, size, color, rotation=None):
        geom = scene.geoms[scene.ngeom]
        matrix = np.eye(3).ravel() if rotation is None else rotation
        mujoco.mjv_initGeom(geom, mujoco.mjtGeom.mjGEOM_BOX, np.array(size),
                            np.array(pos), matrix, np.array(color, dtype=np.float32))
        scene.ngeom += 1

    if item in {"A-212", "A-227", "A-219"}:
        for body in range(1, model.nbody):
            pos = view.xpos[body]
            box(pos, (.13, .11, .06), (blue, gold, green)[(body - 1) % 3])
            if item != "A-227":
                target = model.jnt_range[0, 1] if item == "A-219" and data.ctrl[0] > 1 else data.ctrl[0]
                box((0, .15, model.body_pos[1, 2]+target), (.18, .015, .009), green)
    if item in {"A-189", "A-216"}:
        q = data.qpos[0]
        if item == "A-189":
            angle = 200 * q
            rotation = (1, 0, 0, 0, math.cos(angle), -math.sin(angle), 0, math.sin(angle), math.cos(angle))
            box((0, .26*math.cos(angle), .26*math.sin(angle)), (.028, .26, .028), blue, np.array(rotation))
            box((0, .26, 0), (.013, .26, .009), green)
        else:
            for angle, z, color in ((data.ctrl[0], -.065, green), (q, 0, blue)):
                c, s = math.cos(angle), math.sin(angle)
                rotation = np.array((c, -s, 0, s, c, 0, 0, 0, 1))
                box((.27*c, .27*s, z), (.27, .026, .024), color, rotation)
    if item in {"B-215", "C-221", "C-229", "#94", "C-221-artic", "94-local"}:
        for geom in scene.geoms[:scene.ngeom]:
            if geom.objid < 0 or model.geom_type[geom.objid] == mujoco.mjtGeom.mjGEOM_PLANE:
                continue
            name = model.body(int(model.geom_bodyid[geom.objid])).name
            if name == "link" and item == "C-221-artic":
                geom.rgba[:] = green
            else:
                geom.rgba[:] = gold if name.startswith("pusher_") or name in {"cube", "arm", "pallet"} else blue


class StepCapture:
    """Observe post-step qpos on a separate MjData so rendering cannot affect physics."""

    def __init__(self, mujoco, np, image, emit, item, cases, summary):
        self.mujoco, self.np, self.image = mujoco, np, image
        self.emit, self.item, self.cases, self.summary = emit, item, cases, summary
        self.index = -1
        self.data = None
        self.active = []
        self.renderer = None
        self.step = mujoco.mj_step
        self.frames = 0
        self.source_hashes = []

    def __call__(self, model, data):
        if data is not self.data:
            self.close()
            self.data = data
            self.index += 1
            self.active = [(case, deque(map(float, case_times(case))))
                           for case in self.cases if case.trial == self.index]
        before = data.time
        if not self.active or before + model.opt.timestep + 1e-9 < self.active[0][1][0]:
            self.step(model, data)
            return
        qpos = data.qpos.copy()
        mocap_pos = data.mocap_pos.copy()
        mocap_quat = data.mocap_quat.copy()
        self.step(model, data)
        velocity = self.np.empty(model.nv)
        while self.active:
            case, stamps = self.active[0]
            if stamps[0] > data.time + 1e-9:
                return
            stamp = stamps.popleft()
            elapsed = max(0, min(stamp - before, data.time - before))
            fraction = elapsed / (data.time - before)
            self.mujoco.mj_differentiatePos(model, velocity, data.time - before, qpos, data.qpos)
            self.draw(model, data, case, stamp, qpos, velocity, elapsed,
                      mocap_pos, mocap_quat, fraction)
            if not stamps:
                self.active.pop(0)

    def draw(self, model, data, case, stamp, qpos, velocity, elapsed,
             mocap_pos, mocap_quat, fraction):
        if self.renderer is None:
            width, height = SIZE
            model.vis.global_.offwidth = max(width, model.vis.global_.offwidth)
            model.vis.global_.offheight = max(height, model.vis.global_.offheight)
            self.renderer = self.mujoco.Renderer(model, height=height, width=width)
            self.view = self.mujoco.MjData(model)
        self.view.time = stamp
        self.view.qpos[:] = qpos
        self.mujoco.mj_integratePos(model, self.view.qpos, velocity, elapsed)
        self.view.mocap_pos[:] = mocap_pos + fraction * (data.mocap_pos - mocap_pos)
        for index, quat in enumerate(mocap_quat):
            tangent = self.np.empty(3)
            self.mujoco.mju_subQuat(tangent, data.mocap_quat[index], quat)
            self.view.mocap_quat[index] = quat
            self.mujoco.mju_quatIntegrate(self.view.mocap_quat[index], tangent, fraction)
        self.view.ctrl[:] = data.ctrl
        self.view.qfrc_actuator[:] = data.qfrc_actuator
        self.mujoco.mj_fwdPosition(model, self.view)
        camera = self.mujoco.MjvCamera()
        camera.lookat[:] = case.target
        camera.distance = case.distance
        camera.azimuth = 90 if self.item in {"B-215", "B-218"} else 125
        camera.elevation = -22
        self.renderer.update_scene(self.view, camera=camera)
        decorate(self.mujoco, self.np, self.renderer, self.item, model, self.view, self.view)
        image = self.image.fromarray(self.renderer.render())
        if self.item in {"94-local", "D2-fine"}:
            self.source_hashes.append(sha256(image.tobytes()).hexdigest())
        detail = sample_detail(self.item, case, self.view, self.view)
        self.emit(hud(image, self.item, case.label, detail, self.summary).tobytes())
        self.frames += 1

    def close(self):
        if self.renderer:
            self.renderer.close()
            self.renderer = None


@contextmanager
def encoder(path, size):
    from src.script.common.video_dependencies import video_writer

    write_frames = video_writer()

    writer = write_frames(str(path), size, fps=FPS, codec="libx264", quality=7,
                          macro_block_size=2, output_params=["-movflags", "+faststart"])
    writer.send(None)
    try:
        yield writer.send
    finally:
        writer.close()


def render_visual(item, emit, output, summary):
    from PIL import Image
    from src.script.common import visual_runs

    case, = CASES[item]
    if item == "#209":
        _, measurements, _ = visual_runs.visual(output)
        with Image.open(measurements["png"]) as frame:
            image = frame.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
        pixels = hud(image, item, case.label, "Fixed camera | regenerated EGL render", summary).tobytes()
        for _ in case_times(case):
            emit(pixels)
    else:
        _, measurements, _ = visual_runs.viz(output)
        from src.script.common import interaction

        videos = []
        substeps = 100
        for stiffness in (10000, 1000000):
            capture = visual_runs.PushCapture(stiffness, output)
            capture.dt = 1 / (FPS * substeps)
            frame_count = len(case_times(case))
            capture.ticks = {index * substeps for index in range(frame_count)}
            try:
                interaction.trial(stiffness, "noFF", "push", dt=capture.dt, capture=capture)
                if len(capture.images) != frame_count:
                    raise ValueError(f"{item}: incomplete capture ({len(capture.images)} frames)")
                videos.append(capture.images)
            finally:
                if capture.renderer:
                    capture.renderer.close()
                if capture.inset:
                    capture.inset.close()
        for index, (left, right) in enumerate(zip(*videos, strict=True)):
            image = Image.new("RGB", SIZE, "#202a37")
            for frame, x in ((left, 0), (right, SIZE[0] // 2)):
                overview = frame.crop((0, 0, 960, 348)).resize((384, 139), Image.Resampling.LANCZOS)
                image.paste(overview, (x, 68))
                image.paste(frame.crop((12, 348, 342, 528)), (x + 27, 209))
            detail = f"Simulation {index / FPS:.3f} s   |   blue plate face and green command marker"
            emit(hud(image, item, case.label, detail, summary).tobytes())
    return measurements


def record(item, path, results, cases=None):
    import mujoco
    import numpy as np
    from src.script.common import experiments

    cases = CASES[item] if cases is None else cases
    reference = json.loads((results / f"{item.lstrip('#')}.json").read_text())
    expected = values(item, reference["measurements"])
    summary = metrics_summary(expected)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as scratch:
        temporary = Path(scratch) / path.name
        with encoder(temporary, SIZE) as emit:
            from PIL import Image

            if item in {"D1-viz", "#209"}:
                with TemporaryDirectory() as output:
                    measurements = render_visual(item, emit, Path(output), summary)
            else:
                capture = StepCapture(mujoco, np, Image, emit, item, cases, summary)
                try:
                    with patch.object(mujoco, "mj_step", capture):
                        if item == "94-local":
                            from src.script.common import model_a

                            _, measurements = model_a.run_local(reference["params"]["dt_s"])
                        elif item == "C-221-artic":
                            _, measurements = experiments.coexistence.artic()
                        else:
                            _, measurements = experiments.RUNNERS[item]()
                finally:
                    capture.close()
                if capture.frames != sum(len(case_times(case)) for case in cases):
                    raise ValueError(f"{item}: incomplete capture ({capture.frames} frames)")
            verify_metrics(values(item, measurements), expected)
        temporary.replace(path)
    if item in {"94-local", "D2-fine"}:
        path.with_suffix(".source-sha256.txt").write_text("\n".join(capture.source_hashes) + "\n")
    print(f"{item} matches {reference['item']} JSON | {summary.replace(chr(10), ' | ')}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", nargs="*", metavar="ITEM", help=f"defaults to all {len(CASES)} items")
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--results", default=Path("test/results"), type=Path)
    args = parser.parse_args()
    os.environ.setdefault("MUJOCO_GL", "egl")
    for item in args.items or (item for item in CASES if item != "94-local"):
        if item not in CASES:
            parser.error(f"unknown item: {item}")
        record(item, args.out_dir / f"{item.lstrip('#')}.mp4", args.results)


if __name__ == "__main__":
    main()
