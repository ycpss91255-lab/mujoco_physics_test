import argparse
import json
import os
from pathlib import Path
from xml.etree import ElementTree as ET

if __package__:
    from .common.schema import run_env
else:
    from common.schema import run_env

REQUIRES_LOCAL_MODELS = True


def fixture_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "tmp" / "urdf-collision-import" / "multibox.urdf"


def collision_geoms(model):
    for index in range(model.ngeom):
        geom = model.geom(index)
        if geom.contype[0] or geom.conaffinity[0]:
            yield index, geom


def measure(path):
    import mujoco

    default_model = mujoco.MjModel.from_xml_path(str(path))
    default_owners = [
        default_model.body(int(geom.bodyid[0])).name
        for _, geom in collision_geoms(default_model)
    ]
    import_settings = {"fusestatic": False}
    robot = ET.parse(path).getroot()
    compiler = ET.SubElement(ET.SubElement(robot, "mujoco"), "compiler")
    compiler.set("fusestatic", str(import_settings["fusestatic"]).lower())

    authored = {}
    names = ("cb_a", "cb_b", "cb_c")
    for name, collision in zip(names, robot.findall("link/collision"), strict=True):
        collision.set("name", name)
        center = tuple(map(float, collision.find("origin").attrib["xyz"].split()))
        size = tuple(map(float, collision.find("geometry/box").attrib["size"].split()))
        authored[name] = (center, size)

    model = mujoco.MjModel.from_xml_string(ET.tostring(robot, encoding="unicode"))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    colliders = []
    for index, geom in collision_geoms(model):
        center, size = authored[geom.name]
        kind = mujoco.mjtGeom(geom.type[0]).name.removeprefix("mjGEOM_").lower()
        colliders.append(dict(name=geom.name, geom_type=kind,
                              body=model.body(int(geom.bodyid[0])).name,
                              authored_center_m=center, authored_size_m=size,
                              world_center_m=data.geom_xpos[index].tolist(),
                              size_m=(2 * geom.size).tolist()))
    return dict(item="urdf-collision-import", engine="mujoco",
                run_env=run_env({"mujoco": mujoco.__version__}),
                import_settings=import_settings,
                default_import=dict(n_bodies=default_model.nbody,
                                    n_colliders=len(default_owners),
                                    collider_owners=sorted(set(default_owners))),
                n_colliders=len(colliders), n_mesh_assets=model.nmesh, colliders=colliders)


def main():
    parser = argparse.ArgumentParser(description="Measure analytic box preservation in the MuJoCo URDF importer.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    path = fixture_path()
    if not path.is_file():
        parser.error(f"needs local models: {path}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(measure(path), indent=2) + "\n")


if __name__ == "__main__":
    main()
