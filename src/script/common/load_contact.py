from . import laws


def load_checks(rows):
    platform_mass, payload_mass = 0.1, 10
    time_constant, damping_ratio = 0.02, 1.0
    saturated_impedance = 0.95
    force_per_corner = payload_mass * laws.G / 4
    inverse_mass = 1 / platform_mass + 1 / payload_mass
    compliance = (1 - saturated_impedance) * (time_constant * damping_ratio) ** 2
    gap_mm = -1000 * force_per_corner * inverse_mass * compliance
    checks = laws.load_precision(rows)
    for row in rows:
        checks.append(laws.near(f"payload_gap_{row['stiffness']:g}",
                                row["steady_payload_gap_mm"], gap_mm, 0.02))
    return checks
