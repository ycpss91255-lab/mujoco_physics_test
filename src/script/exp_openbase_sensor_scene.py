import argparse
from contextlib import ExitStack
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import time
import xml.etree.ElementTree as ET

from src.script.common import schema


REQUIRES_LOCAL_MODELS = True
FPS = 60
MODEL = Path("converted/openbase-163.xml")
LIDAR_HZ = 10
CAMERA_HZ = 30
LIDAR_RANGE = (1.0, 100.0)
ELEVATIONS = (-15, 1, -13, 3, -11, 5, -9, 7, -7, 9, -5, 11, -3, 13, -1, 15)
COLUMNS = 1810
RIG_HEIGHT = 0.28
CAMERAS = {
    "depth": (1280, 720, 87, 58, 0.6, 6.0),
    "rgb": (1280, 800, 90, 65, 0.1, 20.0),
}
HALF_BOX = (0.15, 0.65, 0.6)
ROOM = (
    ((0, 0, -0.1), (8, 8, 0.1)),
    ((-4.1, 0, 2), (0.1, 4, 2)),
    ((5.1, 0, 2), (0.1, 4, 2)),
    ((0.5, -4.1, 2), (4.5, 0.1, 2)),
    ((0.5, 4.1, 2), (4.5, 0.1, 2)),
)


def model_path():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser() / MODEL


def hosted_or_missing():
    return os.environ.get("GITHUB_ACTIONS") == "true" or not model_path().is_file()


def acceptance(samples, frames, hz, tolerance_m):
    errors = [sample["error_m"] for sample in samples if sample["error_m"] is not None]
    checks = {
        "cadence": [sample["tick"] for sample in samples] == list(range(0, frames, FPS // hz)),
        "output": bool(samples) and all(sample["valid"] for sample in samples),
        "geometry": tolerance_m is None or (
            len(errors) == len(samples) and bool(errors) and max(errors) <= tolerance_m
        ),
    }
    return {"pass": all(checks.values()), "checks": checks, "max_error_m": max(errors, default=None)}


def vector(values):
    return " ".join(map(str, values))


def build_model(mujoco):
    tree = ET.parse(model_path())
    world = tree.find("worldbody")
    base = world.find(".//body[@name='base_link']")
    ET.SubElement(base, "site", name="lidar", pos=f"0 0 {RIG_HEIGHT}", size="0.025")
    for kind in CAMERAS:
        ET.SubElement(base, "camera", name=kind, pos=f"0 0 {RIG_HEIGHT}", xyaxes="0 -1 0 0 0 1")
    visual = ET.SubElement(tree.getroot(), "visual")
    ET.SubElement(visual, "global", offwidth="1280", offheight="800")
    ET.SubElement(world, "light", pos="0 0 3", dir="1 0 -1", diffuse=".8 .8 .8")
    for index, (position, size) in enumerate(ROOM):
        ET.SubElement(world, "geom", name=f"room_{index}", type="box", pos=vector(position),
                      size=vector(size), group="2", rgba=".18 .35 .8 1")
    target = ET.SubElement(world, "body", name="target", mocap="true")
    ET.SubElement(target, "geom", type="box", size=vector(HALF_BOX), group="2", rgba=".9 .1 .04 1")
    return mujoco.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


def directions(np):
    elev = np.deg2rad(ELEVATIONS)[None, :]
    azimuth = -2 * np.pi * (np.arange(COLUMNS)[:, None] / COLUMNS + np.arange(16) * 2.304e-6 * LIDAR_HZ)
    return np.stack((np.cos(azimuth) * np.cos(elev), np.sin(azimuth) * np.cos(elev),
                     np.broadcast_to(np.sin(elev), azimuth.shape)), axis=-1)


def expected_ranges(np, origin, rays, target):
    best = np.full(rays.shape[0], np.inf)
    for center, half in (*ROOM, (target, HALF_BOX)):
        lower = np.asarray(center) - half - origin
        upper = np.asarray(center) + half - origin
        with np.errstate(divide="ignore"):
            a, b = lower / rays, upper / rays
        enter = np.max(np.minimum(a, b), axis=1)
        leave = np.min(np.maximum(a, b), axis=1)
        best = np.minimum(best, np.where((enter >= 0) & (enter <= leave), enter, np.inf))
    near, far = LIDAR_RANGE
    return np.where((best >= near) & (best <= far), best, -1)


def camera_output(mj, model, data, context, scene, option, camera, kind):
    import numpy as np

    width, height, hfov, vfov, near, far = CAMERAS[kind]
    camera.fixedcamid = model.camera(kind).id
    mj.mjv_updateScene(model, data, option, None, camera, mj.mjtCatBit.mjCAT_ALL, scene)
    for eye in scene.camera:
        eye.frustum_near = near
        eye.frustum_far = far
        eye.frustum_width = near * math.tan(math.radians(hfov / 2))
        eye.frustum_top = near * math.tan(math.radians(vfov / 2))
        eye.frustum_bottom = -eye.frustum_top
    depth = kind == "depth"
    scene.flags[mj.mjtRndFlag.mjRND_SEGMENT] = depth
    scene.flags[mj.mjtRndFlag.mjRND_IDCOLOR] = depth
    rect = mj.MjrRect(0, 0, width, height)
    mj.mjr_render(rect, scene, context)
    if depth:
        output = np.empty((height, width), np.float32)
        mj.mjr_readPixels(None, output, rect, context)
        valid = output > 0
        output *= (far - near) / far
        output += near / far
        np.divide(near, output, out=output)
        output[~valid] = np.inf
        return output[::-1].copy()
    output = np.empty((height, width, 3), np.uint8)
    mj.mjr_readPixels(output, None, rect, context)
    return output[::-1].copy()


def sensor_sample(np, kind, output, tick, expected):
    height, width = output.shape[:2]
    center = output[height // 2, width // 2]
    error = None
    measurement = {}
    if kind == "lidar":
        hits = output >= 0
        near, far = LIDAR_RANGE
        valid = (output.shape == (COLUMNS, 16) and output.dtype == np.float32 and hits.any()
                 and np.all((output == -1) | ((output >= near) & (output <= far))))
        error = float(np.max(np.abs(output - expected)))
        measurement = {"hits": int(hits.sum()), "expected_hits": int((expected >= 0).sum()),
                       "forward_m": float(output[0, 1]), "expected_forward_m": float(expected[0, 1])}
    elif kind == "depth":
        near, far = CAMERAS[kind][-2:]
        hits = np.isfinite(output)
        valid = (output.shape == (720, 1280) and output.dtype == np.float32 and hits.any()
                 and np.all((output == np.inf) | ((output >= near) & (output <= far))))
        if np.isfinite(center):
            error = abs(float(center) - expected)
        measured_width = int(np.count_nonzero(np.abs(output[height // 2] - expected) <= 0.001))
        expected_width = width * HALF_BOX[1] / (expected * math.tan(math.radians(CAMERAS[kind][2] / 2)))
        width_error = abs(measured_width - expected_width)
        measurement = {"center_m": float(center) if np.isfinite(center) else None,
                       "expected_center_m": expected, "target_width_px": measured_width,
                       "expected_width_px": expected_width, "width_error_px": width_error}
    else:
        background = output[height // 2, width // 16]
        valid = (output.shape == (800, 1280, 3) and output.dtype == np.uint8
                 and int(center[0]) > 2 * int(center[2]) and int(background[2]) > 2 * int(background[0]))
        row = output[height // 2].astype(np.uint16)
        measured_width = int(np.count_nonzero(row[:, 0] > 2 * row[:, 2]))
        expected_width = width * HALF_BOX[1] / (expected * math.tan(math.radians(CAMERAS[kind][2] / 2)))
        width_error = abs(measured_width - expected_width)
        measurement = {"target_rgb": center.tolist(), "wall_rgb": background.tolist(),
                       "target_width_px": measured_width, "expected_width_px": expected_width,
                       "width_error_px": width_error}
    return {"tick": tick, "valid": bool(valid), "error_m": error,
            "sha256": sha256(output.tobytes()).hexdigest(), **measurement}


def run(frames, capture=None, paced=False):
    import mujoco as mj
    import numpy as np
    from OpenGL import GL

    if frames < 12 or frames % 6:
        raise ValueError("Use at least 12 ticks and a whole number of LiDAR periods")
    model = build_model(mj)
    data = mj.MjData(model)
    base = model.body("base_link")
    site = model.site("lidar")
    ray_basis = directions(np).reshape(-1, 3)
    geom_ids = np.empty(len(ray_basis), np.int32)
    distances = np.empty(len(ray_basis))
    groups = np.array([0, 0, 1, 0, 0, 0], dtype=np.uint8)
    samples = {kind: [] for kind in ("lidar", *CAMERAS)}
    types = {"lidar": "rangefinder rays", "depth": "pinhole axial depth", "rgb": "pinhole RGB"}
    mounts = {"lidar": int(site.bodyid[0]),
              **{kind: int(model.camera(kind).bodyid[0]) for kind in CAMERAS}}
    clock = time.perf_counter
    with ExitStack() as stack:
        gl = mj.GLContext(1280, 800)
        stack.callback(gl.free)
        gl.make_current()
        renderer = GL.glGetString(GL.GL_RENDERER).decode()
        context = mj.MjrContext(model, mj.mjtFontScale.mjFONTSCALE_100)
        stack.callback(context.free)
        context.readDepthMap = mj.mjtDepthMap.mjDEPTH_ZEROFAR
        mj.mjr_setBuffer(mj.mjtFramebuffer.mjFB_OFFSCREEN, context)
        scene = mj.MjvScene(model, maxgeom=256)
        option = mj.MjvOption()
        camera = mj.MjvCamera()
        camera.type = mj.mjtCamera.mjCAMERA_FIXED
        load_before = round(os.getloadavg()[0], 2)
        started = clock()
        for tick in range(frames):
            t = tick / FPS
            data.time = t
            target = (2.5 + 0.65 * math.sin(2 * math.pi * t / 4), 0, 0.6)
            data.mocap_pos[0] = target
            mj.mj_forward(model, data)
            outputs = {}
            if tick % (FPS // LIDAR_HZ) == 0:
                origin = data.site_xpos[site.id]
                rays = ray_basis @ data.site_xmat[site.id].reshape(3, 3).T
                mj.mj_multiRay(model, data, origin, rays.reshape(-1), groups, 1, -1,
                               geom_ids, distances, None, len(rays), LIDAR_RANGE[1])
                near, far = LIDAR_RANGE
                valid = (distances >= near) & (distances <= far)
                outputs["lidar"] = np.where(valid, distances, -1).astype(np.float32).reshape(COLUMNS, 16)
                expected = expected_ranges(np, origin, rays, target).reshape(COLUMNS, 16)
                samples["lidar"].append(sensor_sample(np, "lidar", outputs["lidar"], tick, expected))
            if tick % (FPS // CAMERA_HZ) == 0:
                for kind in CAMERAS:
                    outputs[kind] = camera_output(mj, model, data, context, scene, option, camera, kind)
                    expected = float(target[0] - HALF_BOX[0] - data.cam_xpos[model.camera(kind).id, 0])
                    samples[kind].append(sensor_sample(np, kind, outputs[kind], tick, expected))
            if outputs:
                ready_s = clock() - started
                for kind in outputs:
                    samples[kind][-1]["ready_s"] = ready_s
                if capture:
                    capture(tick, outputs, {kind: samples[kind][-1] for kind in outputs})
            if paced:
                time.sleep(max(0, started + (tick + 1) / FPS - clock()))
        wall_s = clock() - started
        load_after = round(os.getloadavg()[0], 2)
    sensors = {}
    for kind, trace in samples.items():
        hz = LIDAR_HZ if kind == "lidar" else CAMERA_HZ
        tolerance = {"lidar": 0.001, "depth": 0.001, "rgb": None}[kind]
        report = acceptance(trace, frames, hz, tolerance)
        report["checks"]["frame"] = mounts[kind] == base.id
        report["checks"]["freshness"] = len({sample["sha256"] for sample in trace}) > 1
        if kind in CAMERAS:
            report["max_width_error_px"] = max(sample["width_error_px"] for sample in trace)
            report["checks"]["projection"] = report["max_width_error_px"] <= 3
        report["pass"] = all(report["checks"].values())
        sensors[kind] = {
            **report, "type": types[kind], "parent_frame": model.body(mounts[kind]).name,
            "sensor_frame": kind, "mount_xyz_m": [0, 0, RIG_HEIGHT],
            "axes_in_base": "+X forward, +Z up" if kind == "lidar" else "+X right, +Y up, -Z forward (camera local)",
            "target_sim_hz": hz, "output_shape": list(outputs_shape(kind)),
            "wall_hz": len(trace) / wall_s, "tolerance_m": tolerance, "samples": trace,
            "range_m": list(LIDAR_RANGE if kind == "lidar" else CAMERAS[kind][-2:]),
            **({"fov_deg": list(CAMERAS[kind][2:4])} if kind in CAMERAS else {}),
        }
    return schema.result(
        "#163", "mujoco", {"mujoco": mj.__version__}, "src/script/exp_openbase_sensor_scene.py",
        params={"tick_hz": FPS, "ticks": frames, "paced": paced},
        measurements={
            "sim_s": frames / FPS, "wall_s": wall_s, "sensors": sensors,
            "robot": {
                "upstream_commit": "05dfe70f8efb207b20a9f2b79d7883473ce044cc",
                "hinge_joints": int(np.count_nonzero(model.jnt_type == mj.mjtJoint.mjJNT_HINGE)),
                "root": "fixed",
            },
        },
        environment={"renderer": renderer, "load_before": load_before, "load_after": load_after},
        laws=[],
        checks=[{"id": kind, "pass": sensor["pass"]} for kind, sensor in sensors.items()],
        differences=("Instantaneous CPU LiDAR sweep", "Rasterized axial depth and RGB",
                     "Fixture-defined mount poses"),
    )


def outputs_shape(kind):
    if kind == "lidar":
        return COLUMNS, len(ELEVATIONS)
    width, height, *_ = CAMERAS[kind]
    return (height, width) if kind == "depth" else (height, width, 3)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Check the OpenBase sensor scene")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--frames", type=int, default=240)
    args = parser.parse_args()
    if hosted_or_missing():
        parser.error("needs local models")
    result = run(args.frames, paced=True)
    schema.write(args.out, result)
    return int(not result["pass"])


if __name__ == "__main__":
    raise SystemExit(main())
