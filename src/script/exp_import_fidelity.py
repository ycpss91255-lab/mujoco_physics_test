import argparse
import json
from pathlib import Path

if __package__:
    from .common.schema import run_env
else:
    from common.schema import run_env

REQUIRES_LOCAL_MODELS = False
CI_ORDER = 230
MODEL_FREE_LANES = (("import-fidelity",),)

MASS = 7.5
INERTIA = (0.021, 0.034, 0.047)
ORIGIN = (0.3, -0.2, 0.15)
SIZE = (0.2, 0.3, 0.4)
JOINT_Z = 0.5


def build_urdf():
    ixx, iyy, izz = INERTIA
    origin = " ".join(map(str, ORIGIN))
    size = " ".join(map(str, SIZE))
    return f"""<robot name="fidelity">
      <mujoco><compiler fusestatic="false" discardvisual="false"/></mujoco>
      <link name="base_link">
        <inertial>
          <mass value="1"/>
          <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
        </inertial>
        <visual><geometry><box size="0.05 0.05 0.05"/></geometry></visual>
      </link>
      <link name="probe_link">
        <inertial>
          <mass value="{MASS}"/>
          <inertia ixx="{ixx}" ixy="0" ixz="0" iyy="{iyy}" iyz="0" izz="{izz}"/>
        </inertial>
        <collision name="probe_collision">
          <origin xyz="{origin}"/>
          <geometry><box size="{size}"/></geometry>
        </collision>
        <visual name="probe_visual">
          <origin xyz="{origin}"/>
          <geometry><box size="{size}"/></geometry>
        </visual>
      </link>
      <joint name="j" type="fixed">
        <origin xyz="0 0 {JOINT_Z}"/>
        <parent link="base_link"/><child link="probe_link"/>
      </joint>
    </robot>"""


def measure():
    import mujoco
    import numpy as np

    model = mujoco.MjModel.from_xml_string(build_urdf())
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    body = model.body("probe_link")
    geom = model.geom("probe_collision")
    if geom.type[0] != mujoco.mjtGeom.mjGEOM_BOX or geom.bodyid[0] != body.id:
        raise ValueError("probe collision box was not retained on the fixed link")
    principal_axes = np.empty(9)
    mujoco.mju_quat2Mat(principal_axes, body.iquat)
    rotation = principal_axes.reshape(3, 3)
    link_inertia = rotation @ np.diag(body.inertia) @ rotation.T
    authored = dict(mass_kg=MASS, diagonal_inertia_kg_m2=INERTIA, collision_center_local_m=ORIGIN,
                    collision_center_world_m=(ORIGIN[0], ORIGIN[1], ORIGIN[2]+JOINT_Z),
                    collision_size_m=SIZE, joint_z_m=JOINT_Z)
    observed = dict(mass_kg=float(body.mass[0]), diagonal_inertia_kg_m2=np.diag(link_inertia).tolist(),
                    principal_moments_kg_m2=body.inertia.tolist(),
                    inertia_tensor_link_kg_m2=link_inertia.tolist(),
                    collision_center_local_m=geom.pos.tolist(),
                    collision_center_world_m=data.geom_xpos[geom.id].tolist(),
                    collision_size_m=(2 * geom.size).tolist())
    return dict(item="urdf-import-fidelity", engine="mujoco",
                run_env=run_env({"mujoco": mujoco.__version__}),
                authored=authored, observed=observed)


def main():
    parser = argparse.ArgumentParser(description="Measure URDF mass, inertia, and collision pose fidelity.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(measure(), indent=2) + "\n")


if __name__ == "__main__":
    main()
