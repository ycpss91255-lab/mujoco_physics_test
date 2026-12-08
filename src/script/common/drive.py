"""MJCF drive authoring in SI units."""

from math import sqrt

import mujoco


def critical_damping(k, inertia):
    return 2 * sqrt(k * inertia)


def stable_step(k, inertia):
    return min(0.001, 0.1 * sqrt(inertia / k))


def position(joint, k, d):
    return f'<position joint="{joint}" kp="{k}" kv="{d}"/>'


def model(bodies, actuators="", dt=0.001, iterations=100, angle="radian", assets="", visual=""):
    return mujoco.MjModel.from_xml_string(f"""
        <mujoco>
          <compiler angle="{angle}"/>
          <option timestep="{dt}" gravity="0 0 -9.81"
                  integrator="implicitfast" iterations="{iterations}"/>
          {visual}
          <asset>{assets}</asset>
          <worldbody>{bodies}</worldbody>
          <actuator>{actuators}</actuator>
        </mujoco>
    """)


def slide(name, mass, limits="-1 1", attrs=""):
    return (f'<joint name="{name}" type="slide" axis="0 0 1" range="{limits}" {attrs}/>'
            f'<inertial pos="0 0 0" mass="{mass}" diaginertia="0.1 0.1 0.1"/>')


def steps(duration, dt):
    return round(duration / dt)
