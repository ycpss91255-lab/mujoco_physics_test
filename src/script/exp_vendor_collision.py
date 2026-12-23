import argparse
import json
import os
from pathlib import Path

from src.script.common.schema import result, write

REQUIRES_LOCAL_MODELS = True

ASSETS = ("pallet", "o3dyn_pallet", "pallet_holder", "small_KLT", "small_KLT_visual_collision")


def bundle_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    directory = root / "converted" / "mujoco" / "vendor-collision"
    missing = [f"{name}.{ext}" for name in ASSETS for ext in ("xml", "json")
               if not (directory / f"{name}.{ext}").is_file()]
    if missing:
        raise FileNotFoundError("needs local models in converted/mujoco/vendor-collision: " + ", ".join(missing))
    return directory


def mesh_geometry(model, data, name):
    geom = model.geom(name)
    mesh = model.mesh(int(geom.dataid[0]))
    address = int(mesh.vertadr[0])
    vertices = model.mesh_vert[address:address + int(mesh.vertnum[0])]
    points = vertices @ data.geom_xmat[geom.id].reshape(3, 3).T + data.geom_xpos[geom.id]
    return int(mesh.facenum[0]), points.min(axis=0), points.max(axis=0)


O3DYN_WOOD_ISAAC_M = {
    "min": [-0.6, -0.3978, 0.0018],
    "max": [0.6, 0.3978, 0.1423],
    "size": [1.2, 0.7956, 0.1405],
}


def geom_bounds(model, data, geom, kind):
    import numpy as np

    if kind == "mesh":
        return mesh_geometry(model, data, geom.name)[1:]
    rotation = data.geom_xmat[geom.id].reshape(3, 3)
    center = data.geom_xpos[geom.id]
    if kind == "box":
        radius = np.abs(rotation) @ geom.size
    elif kind == "plane":
        radius = np.where(np.any(np.abs(rotation[:, :2]) > 1e-12, axis=1), np.inf, 0)
    else:
        raise ValueError(f"unsupported collider type {kind}")
    return center - radius, center + radius


def collider_bbox(bounds):
    import numpy as np

    lower = np.min([lo for lo, _ in bounds], axis=0)
    upper = np.max([hi for _, hi in bounds], axis=0)
    return {key: [float(x) if np.isfinite(x) else None for x in values]
            for key, values in (("min", lower), ("max", upper), ("size", upper - lower))}


def inventory(directory, name):
    import mujoco
    import numpy as np

    metadata = json.loads((directory / f"{name}.json").read_text())
    model = mujoco.MjModel.from_xml_path(str(directory / f"{name}.xml"))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    measured_meshes = [mesh_geometry(model, data, row["target_geometry"]) for row in metadata["meshes"]]
    bounds = [(lower, upper) for row, (_, lower, upper) in zip(metadata["meshes"], measured_meshes, strict=True)
              if row["include_in_bounds"]]
    lower = np.min([minimum for minimum, _ in bounds], axis=0)
    upper = np.max([maximum for _, maximum in bounds], axis=0)
    collisions = []
    for row in metadata["colliders"]:
        kinds = []
        child_bounds = []
        for child in row["target_geometries"]:
            geom = model.geom(child)
            if not (geom.contype[0] or geom.conaffinity[0]):
                raise ValueError(f"collider {child} is disabled")
            kinds.append(mujoco.mjtGeom(geom.type[0]).name.removeprefix("mjGEOM_").lower())
            child_bounds.append(geom_bounds(model, data, geom, kinds[-1]))
        bbox = collider_bbox(child_bounds)
        collision = dict(source_type=row["source_type"], source_approximation=row["source_approximation"],
                         target_geom_types=sorted(set(kinds)), target_geom_count=len(kinds), world_bbox_m=bbox)
        if name == "o3dyn_pallet" and row["source_approximation"] == "convexDecomposition":
            collision["isaac_world_bbox_m"] = O3DYN_WOOD_ISAAC_M
            collision["mujoco_minus_isaac_m"] = {
                key: (np.asarray(bbox[key]) - reference).tolist()
                for key, reference in O3DYN_WOOD_ISAAC_M.items()
            }
        collisions.append(collision)
    return dict(asset=metadata["source"], source_sha256=metadata["source_sha256"], mesh_count=len(measured_meshes),
                total_triangles=sum(count for count, _, _ in measured_meshes),
                source_triangles=sum(row["source_triangles"] for row in metadata["meshes"]),
                source_collider_count=len(collisions),
                target_collider_count=sum(row["target_geom_count"] for row in collisions),
                compiled_mesh_assets=model.nmesh, colliders=collisions,
                world_bbox_min_m=lower.tolist(), world_bbox_max_m=upper.tolist(),
                world_size_m=(upper - lower).tolist())


def main():
    parser = argparse.ArgumentParser(description="Inventory collision geometry from locally converted vendor assets.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        directory = bundle_path()
    except FileNotFoundError as error:
        print(f"vendor-collision SKIP {error}", flush=True)
        return
    import mujoco

    assets = [inventory(directory, name) for name in ASSETS]
    checks = [{"id": row["asset"], "pass": row["source_triangles"] == row["total_triangles"]}
              for row in assets]
    payload = result("vendor-collision", "mujoco", {"mujoco": mujoco.__version__},
                     "exp_vendor_collision", {}, {"assets": assets}, [], checks,
                     artifacts={"png": ["doc/experiments/charts/vendor-collision.png"]})
    write(args.out, payload)


if __name__ == "__main__":
    main()
