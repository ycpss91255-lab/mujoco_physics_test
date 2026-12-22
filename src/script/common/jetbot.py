import math
import os
from pathlib import Path


TARGET = 10.0
KP, KI = 0.005, 0.02
TORQUE_LIMIT = 0.3
TORQUE_LAG_S = 0.05


def model_path():
    root = Path(os.environ.get("ISAAC_TEST_MODELS", "~/isaac_test_models")).expanduser()
    return root / "converted" / "jetbot-4.2.xml"


def wheel_dofs(model):
    return [int(model.joint(name).dofadr[0]) for name in ("left_wheel", "right_wheel")]


class JetbotPI:
    def __init__(self, hz, kp=KP, ki=KI, start_tick=None):
        self.hz = hz
        self.kp, self.ki = kp, ki
        start_tick = hz if start_tick is None else start_tick
        self.last_tick = start_tick - 1
        self.integral = [0., 0.]
        self.effort = (0., 0.)

    def update(self, tick, velocity):
        if tick <= self.last_tick:
            return self.effort
        dt = (tick - self.last_tick) / self.hz
        self.last_tick = tick
        blend = -math.expm1(-dt / TORQUE_LAG_S)
        outputs = []
        for wheel, (speed, previous) in enumerate(zip(velocity, self.effort, strict=True)):
            error = TARGET - float(speed)
            candidate = self.integral[wheel] + error * dt
            requested = self.kp * error + self.ki * candidate
            limited = min(TORQUE_LIMIT, max(-TORQUE_LIMIT, requested))
            if (requested - limited) * error <= 0:
                self.integral[wheel] = candidate
            outputs.append(previous + blend * (limited - previous))
        self.effort = tuple(outputs)
        return self.effort
