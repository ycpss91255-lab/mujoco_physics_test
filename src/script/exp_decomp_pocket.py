import argparse
from contextlib import ExitStack
from hashlib import sha256
from importlib.metadata import version
import itertools
import json
from pathlib import Path

if __package__:
    from .common.schema import run_env
else:
    from common.schema import run_env

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 210
MODEL_FREE_LANES = (("decomp-pocket",),)

DT = 1 / 60
STEPS = 210
THRESHOLD_M = 0.58
LANES = (("single_hull", None), ("decomposition_8", 8), ("decomposition_64", 64))
COLORS = ("0.85 0.28 0.21", "0.25 0.75 0.33", "0.2 0.50 0.9")


def channel_mesh():
    import numpy as np

    grid = ((-0.5, -0.2, 0.2, 0.5), (-0.25, 0.25), (0, 0.3, 0.6))
    filled = {(0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 0, 1), (2, 0, 1)}
    vertices, triangles = {}, []
    for cell in sorted(filled):
        for axis, side in itertools.product(range(3), (-1, 1)):
            neighbor = list(cell)
            neighbor[axis] += side
            if tuple(neighbor) in filled:
                continue
            u, v = (axis + 1) % 3, (axis + 2) % 3
            corners = []
            for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                point = list(cell)
                point[axis] += int(side > 0)
                point[u] += du
                point[v] += dv
                vertex = tuple(value[index] for value, index in zip(grid, point, strict=True))
                corners.append(vertices.setdefault(vertex, len(vertices)))
            if side < 0:
                corners.reverse()
            a, b, c, d = corners
            triangles.extend(((a, b, c), (a, c, d)))
    return np.asarray(list(vertices), dtype=float), np.asarray(triangles, dtype="uint32")


def mesh_element(name, mesh):
    vertices, faces = mesh
    points = " ".join(map(str, vertices.ravel()))
    triangles = " ".join(map(str, faces.ravel()))
    return f'<mesh name="{name}" vertex="{points}" face="{triangles}"/>'


def build_model():
    import mujoco
    import numpy as np
    import vhacdx

    original = channel_mesh()
    assets = [mesh_element("channel", original)]
    counts, discarded, bodies = [], [], ['<geom type="plane" size="10 10 0.1" rgba=".18 .21 .27 1"/>']
    for index, ((name, limit), color) in enumerate(zip(LANES, COLORS, strict=True)):
        y = 3 * index
        if limit is None:
            pieces = [original]
        else:
            faces = np.column_stack((np.full(len(original[1]), 3, dtype="uint32"), original[1]))
            pieces = vhacdx.compute_vhacd(original[0], faces.ravel(), maxConvexHulls=limit,
                                          resolution=500_000, minimumVolumePercentErrorAllowed=0.0,
                                          maxNumVerticesPerCH=64, shrinkWrap=True, asyncACD=False)
        solid_pieces = [piece for piece in pieces
                        if np.linalg.matrix_rank(piece[0] - piece[0][0], tol=1e-7) == 3]
        counts.append(len(solid_pieces))
        discarded.append(len(pieces) - len(solid_pieces))
        visual = (f'<geom type="mesh" mesh="channel" pos="0 {y} 0" '
                  'contype="0" conaffinity="0" rgba=".58 .63 .73 1"/>')
        bodies.append(visual)
        for part, mesh in enumerate(solid_pieces):
            mesh_name = f"{name}_{part}"
            assets.append(mesh_element(mesh_name, mesh))
            bodies.append(f'<geom type="mesh" mesh="{mesh_name}" pos="0 {y} 0" rgba="0 0 0 0"/>')
        bodies.append(f'<body name="{name}" pos="0 {y} 1.1"><freejoint/>'
                      f'<geom type="box" size=".15 .20 .15" mass="1" rgba="{color} 1"/></body>')
    return mujoco.MjModel.from_xml_string(f"""<mujoco>
      <option timestep="{DT!r}" integrator="implicitfast" gravity="0 0 -9.81"/>
      <visual><global offwidth="768" offheight="432"/></visual>
      <asset>{''.join(assets)}</asset>
      <worldbody>{''.join(bodies)}</worldbody>
    </mujoco>"""), counts, discarded


def measure(video=None):
    import mujoco

    model, counts, discarded = build_model()
    data = mujoco.MjData(model)
    samples, hashes = [], []
    bodies = [data.body(name) for name, _ in LANES]
    with ExitStack() as resources:
        if video is not None:
            from PIL import Image
            from tools.record_law_videos import SIZE, encoder, hud

            video.parent.mkdir(parents=True, exist_ok=True)
            renderer = resources.enter_context(mujoco.Renderer(model, width=SIZE[0], height=SIZE[1]))
            emit = resources.enter_context(encoder(video, SIZE))
            camera = mujoco.MjvCamera()
            camera.lookat[:] = (0, 3, .55)
            camera.distance = 8.8
            camera.azimuth = 0
            camera.elevation = -13
        for _ in range(STEPS):
            mujoco.mj_step(model, data)
            mujoco.mj_forward(model, data)
            heights = [float(body.xpos[2]) for body in bodies]
            samples.append(dict(t_s=data.time, probe_z_m=heights))
            if video is not None:
                renderer.update_scene(data, camera=camera)
                image = Image.fromarray(renderer.render())
                hashes.append(sha256(image.tobytes()).hexdigest())
                detail = "  |  ".join(f"{label} {z:.3f} m" for label, z in
                                       zip(("Hull", "V-HACD 8", "V-HACD 64"), heights, strict=True))
                emit(hud(image, "Pocket", "Drop a 1 kg probe above each channel",
                         f"{data.time:.3f} s   |   {detail}", "Entry threshold: probe center below 0.58 m").tobytes())
    if video is not None:
        video.with_suffix(".source-sha256.txt").write_text("\n".join(hashes) + "\n")
    results = [dict(lane=name, max_convex_hulls=limit, convex_hulls=count,
                    degenerate_hulls_discarded=degenerate, probe_final_z_m=z,
                    entered_pocket=z < THRESHOLD_M)
               for (name, limit), count, degenerate, z in zip(LANES, counts, discarded, heights, strict=True)]
    return dict(item="decomp-pocket", engine="mujoco",
                run_env=run_env({"mujoco": mujoco.__version__}, vhacdx=version("vhacdx"), rendered=bool(video)),
                timestep_s=DT, steps=STEPS,
                slot_width_m=0.4, probe_width_m=0.3, probe_mass_kg=1,
                wall_top_z_m=0.6, base_top_z_m=0.3, enter_z_threshold_m=THRESHOLD_M,
                lanes=results, samples=samples)


def main():
    parser = argparse.ArgumentParser(description="Measure pocket entry after convex mesh decomposition.")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(measure(args.video), indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
