import argparse
from hashlib import sha256
import os
from pathlib import Path

if __package__:
    from .common.engine_version import engine_version
    from .common.schema import result, write
else:
    from common.engine_version import engine_version
    from common.schema import result, write

REQUIRES_LOCAL_MODELS = True


SOURCE = Path("nvidia/6.0/Isaac/Props/Pallet/pallet.usd")
EXPORT = Path("converted/mujoco/urdf-mesh-collision")
RAY_X = -1.5
RAY_MAX = 3.5
OPEN_DIST = 1.095
HULL_TOLERANCE = 1e-7
YS = [index / 20 for index in range(-8, 9)]
ZS = [index / 100 for index in range(13, 0, -1)]


def models_directory():
    return Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()


def classify_entry(distances):
    rows = ["".join("." if distance >= OPEN_DIST else "#" for distance in row)
            for row in distances]
    return rows, sum(row.count(".") for row in rows)


def hull_triangles(model, data, geom):
    mesh = model.geom_dataid[geom]
    address = model.mesh_graphadr[mesh]
    if address < 0:
        raise ValueError("Collision mesh has no compiled hull graph")
    vertices, faces = model.mesh_graph[address:address + 2]
    start = address + 2 + 3 * vertices + 3 * faces
    indices = model.mesh_graph[start:start + 3 * faces].reshape(-1, 3)
    triangles = model.mesh_vert[model.mesh_vertadr[mesh] + indices].astype(float)
    rotation = data.geom_xmat[geom].reshape(3, 3)
    return triangles @ rotation.T + data.geom_xpos[geom]


def hull_ray_distances(triangles, origins):
    import numpy as np

    a, b, c = triangles.transpose(1, 0, 2)
    normals = np.cross(b - a, c - a)
    lengths = np.linalg.norm(normals, axis=1)
    valid = lengths > 0
    normals = normals[valid] / lengths[valid, None]
    a = a[valid]
    interior = triangles.mean(axis=(0, 1))
    normals[(normals * (interior - a)).sum(axis=1) > 0] *= -1

    projection = normals[:, 0]
    entering = projection < -1e-9
    leaving = projection > 1e-9
    parallel = ~(entering | leaving)
    support = (triangles.reshape(-1, 3) @ normals.T).max(axis=0)
    offsets = support + HULL_TOLERANCE - origins @ normals.T
    near = (offsets[:, entering] / projection[entering]).max(axis=1).clip(min=0)
    far = (offsets[:, leaving] / projection[leaving]).min(axis=1).clip(max=RAY_MAX)
    inside_parallel = (offsets[:, parallel] >= 0).all(axis=1)
    return np.where(inside_parallel & (near <= far), near, RAY_MAX)


def run(directory):
    import mujoco
    import numpy as np

    source = directory / SOURCE
    export = directory / EXPORT
    urdf = export / "pallet.urdf"
    obj = export / "pallet.obj"
    source_digest = sha256(source.read_bytes()).hexdigest()
    obj_text = obj.read_text().splitlines()
    exported_obj = {"verts": sum(line.startswith("v ") for line in obj_text),
                    "faces": sum(line.startswith("f ") for line in obj_text)}

    model = mujoco.MjModel.from_xml_path(str(urdf))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    origins = np.array([(RAY_X, y, z) for z in ZS for y in YS])
    colliders = []
    hull_distances = np.full(len(origins), RAY_MAX)
    surface_distances = np.full(len(origins), RAY_MAX)
    direction = np.array([1., 0., 0.])
    for geom in range(model.ngeom):
        contype = int(model.geom_contype[geom])
        conaffinity = int(model.geom_conaffinity[geom])
        if not (contype or conaffinity):
            continue
        geom_type = mujoco.mjtGeom(model.geom_type[geom]).name.removeprefix("mjGEOM_").lower()
        entry = {"id": geom, "type": geom_type, "contype": contype, "conaffinity": conaffinity}
        colliders.append(entry)
        if geom_type == "mesh":
            triangles = hull_triangles(model, data, geom)
            entry["hull_faces"] = len(triangles)
            hull_distances = np.minimum(hull_distances, hull_ray_distances(triangles, origins))
            hits = np.array([mujoco.mj_rayMesh(model, data, geom, origin, direction)
                             for origin in origins])
            surface_distances = np.minimum(surface_distances, np.where(hits >= 0, hits, RAY_MAX))

    hull_grid = hull_distances.reshape(len(ZS), len(YS)).tolist()
    surface_grid = surface_distances.reshape(len(ZS), len(YS)).tolist()
    rows, open_cells = classify_entry(hull_grid)
    surface_rows, surface_open_cells = classify_entry(surface_grid)
    return result(
        "103", "mujoco", engine_version(mujoco), "src/script/exp_urdf_mesh_collision.py",
        {"source_asset": str(SOURCE), "source_sha256": source_digest,
         "obj_sha256": sha256(obj.read_bytes()).hexdigest(),
         "ray_origin_x_m": RAY_X, "ray_direction": direction.tolist(), "ray_max_m": RAY_MAX,
         "open_distance_m": OPEN_DIST, "hull_tolerance_m": HULL_TOLERANCE,
         "y_m": YS, "z_m": ZS},
        {"exported_obj": exported_obj, "collision_geoms": colliders,
         "entry_map_ascii": rows, "entry_open_cells": open_cells,
         "tunnels_survived_import": open_cells > 8, "hull_distances_m": hull_grid,
         "mesh_surface_distances_m": surface_grid, "mesh_surface_entry_map_ascii": surface_rows,
         "mesh_surface_open_cells": surface_open_cells}, [],
        [{"id": "isaac_export_topology", "pass": exported_obj == {"verts": 192, "faces": 164}},
         {"id": "one_mesh_collision_hull",
          "pass": len(colliders) == 1 and colliders[0].get("hull_faces", 0) > 0},
         {"id": "collision_entries_closed", "pass": open_cells == 0},
         {"id": "mesh_surface_entries_open", "pass": surface_open_cells > 8}],
        ["The MuJoCo mesh ray query intersects source triangles. Collision entry distances "
         "come from ray intersections with the compiled hull."],
        artifacts={"png": ["doc/experiments/charts/assets/103-entry-cells.png",
                           "doc/experiments/charts/assets/103-entry-distance.png"]},
    )


def main():
    parser = argparse.ArgumentParser(description="Measure pallet entries after URDF collision import.")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    directory = models_directory()
    if not (directory / SOURCE).is_file() or not (directory / EXPORT / "pallet.urdf").is_file():
        parser.error("needs local models: staged NVIDIA pallet and exported URDF under ISAAC_TEST_MODELS")
    payload = run(directory)
    write(args.out, payload)
    return 0 if payload["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
