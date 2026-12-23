import argparse
import asyncio
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import struct

from src.script.common.schema import run_env

REQUIRES_LOCAL_MODELS = True

TARGET_M = 0.3
STEPS = 300
FRAME = struct.Struct("<4sIdIId")


def fixture_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    path = root / "converted" / "mujoco" / "proto-sag.xml"
    if not path.is_file():
        raise FileNotFoundError("needs local models: converted/mujoco/proto-sag.xml under ISAAC_TEST_MODELS")
    return path


def settled_metrics(positions, target):
    tail = positions[-60:]
    return dict(settled_position_m=tail[-1], droop_mm=1000 * (target - tail[-1]),
                drift_mm=1000 * (max(tail) - min(tail)))


async def stream_trial(sim):
    from aiohttp import ClientSession, ClientTimeout, web
    import mujoco
    from mjviz import create_app

    runner = web.AppRunner(create_app(sim, run_simulation=False))
    await runner.setup()
    with socket.socket() as listener:
        try:
            listener.bind(("127.0.0.1", 0))
            await web.SockSite(runner, listener).start()
            endpoint = f"http://127.0.0.1:{listener.getsockname()[1]}"
            async with ClientSession(timeout=ClientTimeout(total=20)) as client:
                async with client.ws_connect(endpoint + "/ws") as ws:
                    hello = await ws.receive_json(timeout=5)
                    if hello["protocol"] != "mjviz.v1" or hello["model_sha256"] != sim.manifest["model_sha256"]:
                        raise ValueError("unexpected prototype stream identity")
                    start = asyncio.get_running_loop().time()
                    samples = []
                    for step in range(STEPS):
                        mujoco.mj_step(sim.model, sim.data)
                        peer, = sim.peers
                        peer.offer((sim.generation, sim.frame()))
                        frame = await asyncio.wait_for(ws.receive_bytes(), timeout=5)
                        magic, sequence, time_s, nq, nmocap, position = FRAME.unpack(frame)
                        if (magic, sequence, nq, nmocap) != (b"MJS1", step, 1, 0):
                            raise ValueError(f"invalid stream packet at step {step}")
                        samples.append(dict(t_s=time_s, command_m=TARGET_M, actual_m=position))
                        await asyncio.sleep(max(0, start + time_s - asyncio.get_running_loop().time()))
                    return samples
        finally:
            await runner.cleanup()


def render_video(path, model, samples):
    import mujoco
    from PIL import Image
    from tools.record_law_videos import SIZE, encoder, hud

    camera = mujoco.MjvCamera()
    camera.lookat[:] = (0, 0, 0.29)
    camera.distance = 1.3
    camera.azimuth = 130
    camera.elevation = -15
    data = mujoco.MjData(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    hashes = []
    with mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]) as renderer, encoder(path, SIZE) as emit:
        for sample in samples:
            data.qpos[0] = sample["actual_m"]
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=camera)
            image = Image.fromarray(renderer.render())
            hashes.append(sha256(image.tobytes()).hexdigest())
            detail = f"Time {sample['t_s']:.3f} s   |   Lift {data.qpos[0]:.6f} m"
            summary = f"Target {TARGET_M:.3f} m   |   Error {(TARGET_M-data.qpos[0])*1000:+.3f} mm"
            emit(hud(image, "Proto sag", "Converted lift over mjviz.v1", detail, summary).tobytes())
    path.with_suffix(".source-sha256.txt").write_text("\n".join(hashes) + "\n")


def trial_result(version, parameters, samples, *, rendered=False):
    measurements = settled_metrics([sample["actual_m"] for sample in samples], TARGET_M)
    return dict(item="proto-sag", engine="mujoco", run_env=run_env({"mujoco": version}, rendered=rendered),
                parameters=parameters, measurements=measurements, samples=samples,
                stream=dict(protocol="mjviz.v1", frames_received=len(samples)))


def main():
    parser = argparse.ArgumentParser(description="Measure the staged prototype lift through MuJoCo streaming.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    try:
        path = fixture_path()
    except FileNotFoundError as error:
        print(f"proto-sag SKIP {error}", flush=True)
        return
    import mujoco
    from mjviz import Config, Simulation

    sim = Simulation(Config(path, 0, 60, "", False))
    sim.data.ctrl[0] = TARGET_M
    samples = asyncio.run(stream_trial(sim))
    model = sim.model
    mass = float(model.body("lift_link").mass[0])
    stiffness = float(model.actuator("lift_drive").gainprm[0])
    gravity = -float(model.opt.gravity[2])
    expected_mm = mass * gravity / stiffness * 1000
    parameters = dict(steps=STEPS, timestep_s=model.opt.timestep, mass_kg=mass,
                      stiffness_N_per_m=stiffness, target_m=TARGET_M,
                      predicted_droop_mm=expected_mm)
    result = trial_result(mujoco.__version__, parameters, samples, rendered=args.video is not None)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    if args.video is not None:
        render_video(args.video, model, samples)


if __name__ == "__main__":
    main()
