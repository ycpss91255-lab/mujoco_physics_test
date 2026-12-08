
from src.script.common import laws


def test_grades_external_load_at_both_gains():
    rows = [{"stiffness": k, "droop_mm": 1000 * 10.1 * 9.81 / k,
             "contact_force_N": 98.1} for k in (1e5, 5e3)]
    assert all(check["pass"] for check in laws.load_precision(rows))
    assert laws.load_precision(rows[:1])[0]["pass"] is False
    rows[0]["contact_force_N"] = 0
    assert any(not check["pass"] for check in laws.load_precision(rows))
