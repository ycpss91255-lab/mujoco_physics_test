import argparse
import asyncio
from hashlib import sha256
import json
import math
from pathlib import Path
import socket
import struct
from tempfile import TemporaryDirectory
from time import perf_counter
from xml.etree import ElementTree

import mujoco

if __package__:
    from .common.schema import run_env
else:
    from common.schema import run_env

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 240
MODEL_FREE_LANES = (("sag-import-modes",),)


DT = 1 / 60
STEPS = 400
MASS = 10
KP = 100_000
DAMPING = 2 * math.sqrt(KP * MASS)
TARGET = 0.3
GRAVITY = 9.81
SCENES = ("urdf", "mjcf")
FRAME = struct.Struct("<4sIdIId")


def urdf_link(name, mass, inertia):
    return f"""<link name="{name}">
      <inertial>
        <mass value="{mass}"/>
        <inertia ixx="{inertia}" ixy="0" ixz="0" iyy="{inertia}" iyz="0" izz="{inertia}"/>
      </inertial>
      <visual><geometry><box size="0.1 0.1 0.1"/></geometry></visual>
    </link>"""


def make_spec(scene):
    if scene == "urdf":
        description = f"""<robot name="sag_lift">
          <mujoco><compiler discardvisual="false" fusestatic="false"/></mujoco>
          {urdf_link('base_link', 1, 0.01)}
          {urdf_link('lift_link', MASS, 0.1)}
          <joint name="lift_joint" type="prismatic">
            <parent link="base_link"/><child link="lift_link"/>
            <origin xyz="0 0 0.2"/><axis xyz="0 0 1"/>
            <limit lower="-1" upper="1" effort="100000" velocity="10"/>
          </joint>
        </robot>"""
    elif scene == "mjcf":
        description = f"""<mujoco model="sag_lift">
          <worldbody>
            <body name="base_link">
              <geom type="box" size="0.05 0.05 0.05" contype="0" conaffinity="0"/>
              <body name="lift_link" pos="0 0 0.2">
                <inertial pos="0 0 0" mass="{MASS}" diaginertia="0.1 0.1 0.1"/>
                <joint name="lift_joint" type="slide" axis="0 0 1" range="-1 1"/>
                <geom type="box" size="0.05 0.05 0.05" contype="0" conaffinity="0"/>
              </body>
            </body>
          </worldbody>
        </mujoco>"""
    else:
        raise ValueError(f"unknown scene {scene!r}")
    spec = mujoco.MjSpec.from_string(description)
    spec.option.timestep = DT
    spec.option.gravity = (0, 0, -GRAVITY)
    spec.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    drive = spec.add_actuator(name="lift_drive", target="lift_joint",
                              trntype=mujoco.mjtTrn.mjTRN_JOINT,
                              biastype=mujoco.mjtBias.mjBIAS_AFFINE)
    drive.gainprm[0] = KP
    drive.biasprm[:3] = (0, -KP, -DAMPING)
    return spec


def summarize(frames):
    tail = [position for _, position in frames[-60:]]
    if len(frames) != STEPS or not all(math.isfinite(value) for _, value in frames):
        raise ValueError("incomplete or invalid lift trace")
    return dict(settled_position_m=tail[-1], droop_mm=(TARGET - tail[-1]) * 1000,
                drift_mm=(max(tail) - min(tail)) * 1000)


def measure_headless(model):
    data = mujoco.MjData(model)
    data.ctrl[0] = TARGET
    frames = []
    for _ in range(STEPS):
        mujoco.mj_step(model, data)
        frames.append((data.time, float(data.qpos[0])))
    return summarize(frames), frames


async def stream_frames(path, realtime):
    from aiohttp import ClientSession, ClientTimeout, web
    from mjviz import Config, Simulation, create_app

    sim = Simulation(Config(path, 0, 60, "", False))
    sim.data.ctrl[0] = TARGET
    server = web.AppRunner(create_app(sim, run_simulation=False))
    await server.setup()
    listener = socket.socket()
    try:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        await web.SockSite(server, listener).start()
        async with ClientSession(timeout=ClientTimeout(total=30)) as client:
            endpoint = f"http://127.0.0.1:{port}"
            async with client.ws_connect(endpoint + "/ws") as ws:
                hello = await ws.receive_json(timeout=5)
                if (hello["protocol"], hello["nq"], hello["nmocap"]) != ("mjviz.v1", 1, 0):
                    raise ValueError(f"unexpected stream metadata {hello}")
                frames = []
                start = asyncio.get_running_loop().time()
                for tick in range(STEPS):
                    mujoco.mj_step(sim.model, sim.data)
                    for peer in sim.peers:
                        peer.offer((sim.generation, sim.frame()))
                    raw = await asyncio.wait_for(ws.receive_bytes(), timeout=5)
                    magic, sequence, time_s, nq, nmocap, position = FRAME.unpack(raw)
                    if (magic, sequence, nq, nmocap) != (b"MJS1", tick, 1, 0):
                        raise ValueError(f"invalid stream frame at step {tick}")
                    frames.append((time_s, position))
                    if realtime:
                        await asyncio.sleep(max(0, start + time_s - asyncio.get_running_loop().time()))
                return frames
    finally:
        await server.cleanup()
        listener.close()


def measure_stream(scene, realtime=True):
    with TemporaryDirectory(prefix="sag-import-") as scratch:
        path = Path(scratch) / "lift.xml"
        spec = make_spec(scene)
        spec.compile()
        model_xml = ElementTree.fromstring(spec.to_xml())
        model_xml.find("option").set("timestep", repr(DT))
        ElementTree.ElementTree(model_xml).write(path)
        frames = asyncio.run(stream_frames(path, realtime))
    return summarize(frames) | {"frames_received": len(frames)}, frames


def render_video(path, streamed):
    from PIL import Image
    from tools.record_law_videos import SIZE, encoder, hud

    hashes = []
    path.parent.mkdir(parents=True, exist_ok=True)
    with encoder(path, SIZE) as emit:
        for scene, frames in streamed:
            spec = make_spec(scene)
            spec.visual.global_.offwidth, spec.visual.global_.offheight = SIZE
            model = spec.compile()
            model.geom_rgba[:, :] = (0.28, 0.55, 0.9, 1)
            data = mujoco.MjData(model)
            camera = mujoco.MjvCamera()
            camera.lookat[:] = (0, 0, 0.29)
            camera.distance = 1.3
            camera.azimuth = 130
            camera.elevation = -15
            with mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]) as renderer:
                for time_s, position in frames:
                    data.qpos[0] = position
                    mujoco.mj_forward(model, data)
                    renderer.update_scene(data, camera=camera)
                    image = Image.fromarray(renderer.render())
                    hashes.append(sha256(image.tobytes()).hexdigest())
                    detail = f"Simulation {time_s:.3f} s   |   lift position {position:.6f} m"
                    summary = f"Target {TARGET:.3f} m   |   error {(TARGET-position)*1000:+.3f} mm"
                    emit(hud(image, "Sag", scene.upper() + " over mjviz.v1", detail, summary).tobytes())
    path.with_suffix(".source-sha256.txt").write_text("\n".join(hashes) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Measure sag through MuJoCo's URDF and MJCF paths.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    points, streamed = [], []
    for scene in SCENES:
        for transport in ("headless", "mjviz"):
            start = perf_counter()
            if transport == "headless":
                summary, frames = measure_headless(make_spec(scene).compile())
            else:
                summary, frames = measure_stream(scene)
                streamed.append((scene, frames))
            points.append(dict(scene=scene, transport=transport, elapsed_s=perf_counter() - start,
                               samples=[dict(t_s=t, command_m=TARGET, actual_m=x) for t, x in frames],
                               **summary))
    expected = MASS * GRAVITY / KP * 1000
    payload = dict(item="sag-livestream-import", engine="mujoco",
                   run_env=run_env({"mujoco": mujoco.__version__}, rendered=bool(args.video)),
                   parameters=dict(timestep_s=DT, steps=STEPS, mass_kg=MASS, stiffness_N_per_m=KP,
                                   damping_N_s_per_m=DAMPING, target_m=TARGET, predicted_droop_mm=expected),
                   points=points)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    if args.video is not None:
        render_video(args.video, streamed)


if __name__ == "__main__":
    main()
