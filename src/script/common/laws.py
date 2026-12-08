"""Engine-independent round-one predictions and acceptance criteria (SI units)."""

import math
from itertools import accumulate
import statistics

G = 9.81


def sag_mm(mass, stiffness):
    return 1000 * mass * G / stiffness


def supported_masses(masses):
    return list(reversed(list(accumulate(reversed(masses)))))


def slope(x, y):
    return statistics.linear_regression(list(map(math.log, x)), list(map(math.log, y))).slope


def engine_gain(usd_gain, joint_kind):
    return usd_gain * (180 / math.pi) if joint_kind == "hinge" else usd_gain


def effective_gain(load, deflection):
    return load / deflection


def hold_force(mass, cap):
    return min(mass * G, cap)


def push_distance(travel, start, plate_half_width, cube_half_width):
    return travel - (start - cube_half_width - plate_half_width)


def slip(speed, mu):
    return speed**2 / (2 * mu * G)


def critical_speed(mu, length):
    return math.sqrt(2 * mu * G * length)


def ode_response(targets, inertia, stiffness, damping, dt, initial=(0.0, 0.0)):
    """RK4 with ten substeps for each held command. Sample at step end."""
    position, velocity = initial
    h = dt / 10
    samples = []
    k, d = stiffness / inertia, damping / inertia
    for target in targets:
        for _ in range(10):
            a = k * (target - position) - d * velocity
            v2 = velocity + h * a / 2
            b = k * (target - position - h * velocity / 2) - d * v2
            v3 = velocity + h * b / 2
            c = k * (target - position - h * v2 / 2) - d * v3
            v4 = velocity + h * c
            e = k * (target - position - h * v3) - d * v4
            position += h * (velocity + 2 * v2 + 2 * v3 + v4) / 6
            velocity += h * (a + 2 * b + 2 * c + e) / 6
        samples.append(position)
    return samples


def verdict(identifier, predicted, observed, tolerance, passed):
    return dict(id=identifier, predicted=predicted, observed=observed,
                tolerance=tolerance, **{"pass": bool(passed)})


def near(identifier, observed, predicted, relative):
    return verdict(identifier, predicted, observed, f"rel {relative}",
                   abs(observed - predicted) <= relative * abs(predicted))


def band(identifier, observed, low, high):
    return verdict(identifier, [low, high], observed, "inclusive interval",
                   low <= observed <= high)


def below(identifier, observed, limit):
    return verdict(identifier, limit, observed, "strict upper bound", observed < limit)


def above(identifier, observed, limit):
    return verdict(identifier, limit, observed, "strict lower bound", observed > limit)


def unavailable(identifier, reason):
    return dict(id=identifier, predicted=None, observed=None, tolerance=reason,
                status="N/A", **{"pass": None})


def pose_check(position, angle, contacts):
    return verdict("pose_under_contact", [1e-6, 1e-4, 0], [position, angle, contacts],
                   "position and angle strictly below bounds, contact frames > 0",
                   0 <= position < 1e-6 and 0 <= angle < 1e-4 and contacts > 0)


def bracket_check(carried, failed, prediction):
    valid = (carried is not None and failed is not None and carried < failed
             and failed >= 0.9 * prediction and carried <= 1.1 * prediction
             )
    return verdict("critical_speed", prediction, [carried, failed], "bracket within 10%", valid)


def teleport_check(travel, plate_travel):
    return below("teleport_payload_fraction", abs(travel) / abs(plate_travel), 0.05)
