"""Write velocity-bearing joint state or a zero-velocity mocap pose."""

import mujoco

MASS = 1e6


class Kinematic:
    def __init__(self, model, name, recipe):
        body = model.body(name)
        self.recipe = recipe
        self.body_id = body.id
        if recipe == "teleport":
            self.mocap = int(model.body_mocapid[body.id])
        else:
            joint = model.joint(name)
            self.position_address = int(joint.qposadr[0])
            self.velocity_address = int(joint.dofadr[0])

    def slide(self, data, x, speed, height):
        if self.recipe == "teleport":
            data.mocap_pos[self.mocap] = (x, 0, height)
        else:
            data.qpos[self.position_address] = x
            data.qvel[self.velocity_address] = speed

    def free(self, data, position, quaternion, velocity):
        if self.recipe == "teleport":
            data.mocap_pos[self.mocap] = position
            data.mocap_quat[self.mocap] = quaternion
        else:
            p, v = self.position_address, self.velocity_address
            data.qpos[p:p+3] = position
            data.qpos[p+3:p+7] = quaternion
            data.qvel[v:v+6] = velocity


def body(name, recipe, joint, position, geom):
    mocap = 'mocap="true"' if recipe == "teleport" else 'gravcomp="1"'
    return f'<body name="{name}" pos="{position}" {mocap}>{joint if recipe == "velocity" else ""}{geom}</body>'


def touching(data, first, second):
    for index in range(data.ncon):
        contact = data.contact[index]
        if ((contact.geom1 == first and contact.geom2 == second)
                or (contact.geom1 == second and contact.geom2 == first)):
            return True
    return False


def refresh_pose(model, data):
    """mj_step integrates qpos after computing Cartesian quantities."""
    mujoco.mj_kinematics(model, data)
