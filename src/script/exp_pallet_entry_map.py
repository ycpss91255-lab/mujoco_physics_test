import argparse
import json
import os
from pathlib import Path

from src.script.common.schema import run_env

REQUIRES_LOCAL_MODELS = True

VARIANTS = ("boundingCube", "convexHull", "convexDecomposition")
YS = tuple(i / 100 for i in range(-40, 41, 5))
ZS = tuple(i / 100 for i in range(13, 0, -1))
ORIGIN_X = -1.5
FRONT_FACE_X = -0.605
RAY_MAX = 3.5
OPEN_DISTANCE = FRONT_FACE_X - ORIGIN_X + 0.20


def model_paths():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    directory = root / "converted/mujoco/pallet-entry-map"
    paths = {variant: directory / f"{variant}.xml" for variant in VARIANTS}
    missing = [path.name for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "needs local models in ISAAC_TEST_MODELS/converted/mujoco/pallet-entry-map "
            f"(missing {', '.join(missing)})"
        )
    return paths


def sample_grid(cast):
    hits, occupancy = [], []
    for z in ZS:
        hit_row, open_row = [], []
        for y in YS:
            distance = cast((ORIGIN_X, y, z))
            hit = 0 <= distance <= RAY_MAX
            hit_row.append(round(ORIGIN_X + distance, 3) if hit else None)
            open_row.append("." if not hit or distance >= OPEN_DISTANCE else "#")
        hits.append(hit_row)
        occupancy.append("".join(open_row))
    return {
        "grid_hit_x": hits,
        "ascii_map_top_to_bottom": occupancy,
        "open_count": sum(row.count(".") for row in occupancy),
        "miss_count": sum(row.count(None) for row in hits),
    }


def measure(paths, observe=None):
    import mujoco
    import numpy as np

    runs = {}
    direction = np.array([1., 0., 0.])
    geom_id = np.empty(1, dtype=np.int32)
    for variant, path in paths.items():
        model = mujoco.MjModel.from_xml_path(str(path))
        data = mujoco.MjData(model)
        mujoco.mj_forward(model, data)

        def cast(origin):
            distance = mujoco.mj_ray(model, data, np.array(origin), direction, None, True, -1, geom_id)
            if observe is not None:
                observe(variant, origin, distance)
            return distance

        runs[variant] = {"collider_count": model.ngeom, **sample_grid(cast)}

    return {
        "item": "pallet-entry-map",
        "source_asset": "NVIDIA Isaac 6.0/Isaac/Props/Pallet/pallet.usd",
        "run_env": run_env({"mujoco": mujoco.__version__}, renderer="none (CPU mj_ray)"),
        "ys": YS,
        "zs": ZS,
        "origin_x": ORIGIN_X,
        "front_face_x": FRONT_FACE_X,
        "max_distance": RAY_MAX,
        "open_distance": OPEN_DISTANCE,
        "variants": runs,
    }


def main():
    parser = argparse.ArgumentParser(description="Measure the staged pallet entry face with MuJoCo rays.")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        paths = model_paths()
    except FileNotFoundError as error:
        parser.exit(1, f"{error}\n")
    result = measure(paths)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
