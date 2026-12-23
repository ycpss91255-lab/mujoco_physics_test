from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec("mujoco"), "requires the pinned MuJoCo image")
class FineCarryTest(unittest.TestCase):
    def test_archived_profile_and_delivery_metrics(self):
        from src.script.common import interaction

        parameters, measurements = interaction.carry_fine()
        self.assertEqual(parameters["physics_dt"], 0.004166667)
        self.assertEqual(parameters["move_steps"], 1200)
        self.assertAlmostEqual(parameters["commanded_travel_m"], 4.68750075)
        self.assertAlmostEqual(parameters["sliding_acceleration_mps2"], 4.905)
        points = measurements["points"]
        self.assertEqual([point["stiffness"] for point in points], list(interaction.STIFFNESSES))
        for point in points:
            self.assertEqual(point["dt_s"], parameters["physics_dt"])
            self.assertEqual(point["drive_lane"], "FF")
            self.assertIn(point["solver_health"], ("ok", "oscillating", "unstable"))
            self.assertEqual(point["payload"]["delivery_ok"],
                             point["payload"]["riding"] and abs(point["payload"]["lag_mm"]) < 1)
        self.assertTrue(points[0]["stable"])
        self.assertTrue(points[0]["payload"]["delivery_ok"])

    def test_unstable_cargo_is_not_retained_and_stable_lag_is_graded(self):
        from src.script.common import interaction

        _, measurements = interaction.carry_fine()
        points = measurements["points"]
        self.assertEqual(points[-1]["solver_health"], "unstable")
        self.assertFalse(points[-1]["payload"]["riding"])
        self.assertFalse(points[-1]["payload"]["delivery_ok"])
        self.assertEqual(
            [point["payload"].get("archive_delivery_ok") for point in points],
            [True, True, True, None],
        )
        checks = {check["id"]: check["pass"]
                  for check in interaction.fine_carry_grade(measurements)}
        self.assertEqual(checks, {
            "payload_lag_10000": True,
            "payload_lag_100000": True,
            "payload_lag_1000000": False,
            "payload_lag_10000000": None,
        })

    def test_tracking_and_transient_slip_use_synchronized_poses(self):
        from src.script.common import interaction

        _, measurements = interaction.carry_fine()
        for point, aligned, excursion in zip(measurements["points"][:3],
                                             (0.129, 0.017, 0.011),
                                             (6.46, 20.5, 28.2)):
            with self.subTest(stiffness=point["stiffness"]):
                self.assertAlmostEqual(point["carrier"]["err_max_mm"], 7.8, delta=0.02)
                self.assertLess(abs(point["carrier"].get("err_same_instant_max_mm", 7.8)
                                    - aligned), 0.003)
                self.assertAlmostEqual(point["payload"]["peak_relative_displacement_mm"],
                                       excursion, delta=0.15)

    def test_step_start_archive_verdicts(self):
        from src.script.common import interaction

        _, measurements = interaction.carry_fine()
        points = measurements["feed_forward_sensitivity"]
        self.assertEqual([p["payload"].get("archive_delivery_ok") for p in points],
                         [True, True, False, None])
        self.assertEqual([p["stiffness"] for p in points], list(interaction.STIFFNESSES))
        for point in points:
            self.assertEqual(point["feed_forward_velocity_sample"], "step_start")
        self.assertAlmostEqual(points[2]["payload"]["lag_mm"], -30.044, delta=0.05)
        self.assertFalse(points[-1]["payload"]["riding"])

    def test_driver_accepts_only_expected_delivery_verdicts(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from src.script.common import experiments, interaction

        params, data = interaction.carry_fine()
        with TemporaryDirectory() as folder:
            output = Path(folder) / "result.json"
            with patch.dict(experiments.RUNNERS, {"D2-fine": lambda: (params, data)}):
                self.assertTrue(experiments.save("D2-fine", output))
                data["points"][1]["payload"]["lag_mm"] = 2
                self.assertFalse(experiments.save("D2-fine", output))

    def test_lag_chart_compares_velocity_samples(self):
        from src.script.common import interaction
        from tools.plot_results import charts

        _, measurements = interaction.carry_fine()
        _, lag, _ = charts({"item": "D2-fine", "measurements": measurements})
        self.assertEqual([line.label for line in lag.series[:2]],
                         ["MuJoCo step end", "MuJoCo step start"])
        self.assertEqual(lag.series[1].x, interaction.STIFFNESSES[:3])
        self.assertAlmostEqual(lag.series[1].y[-1], -30.044, delta=0.05)

    def test_settle_drift_and_persistent_drive_oscillation(self):
        from src.script.common import interaction

        _, data = interaction.carry_fine()
        for key in ("feed_forward_sensitivity", "points"):
            rows = data[key]
            self.assertEqual([p["solver_health"] for p in rows],
                             ["ok", "ok", "oscillating", "unstable"])
            for point in rows[:3]:
                payload = point["payload"]
                self.assertAlmostEqual(payload["motion_end_lag_mm"] + payload["settle_drift_mm"],
                                       payload["lag_mm"])
            self.assertLess(abs(rows[2]["payload"]["motion_end_lag_mm"]), 10)
            self.assertGreater(rows[2]["carrier"]["late_settle_peak_speed_mm_s"], 1)
            self.assertIsNone(rows[3]["payload"]["motion_end_lag_mm"])
        self.assertLess(data["feed_forward_sensitivity"][2]["payload"]["settle_drift_mm"], -30)

    def test_payload_damping_sensitivity(self):
        from src.script.common import interaction

        params, data = interaction.carry_fine()
        self.assertEqual(params["payload_linear_damping"], 0.05)
        for key, damped, undamped in (("points", -1.362, -5.154),
                                      ("feed_forward_sensitivity", -30.044, -29.859)):
            for rows, damping, expected in ((data[key], 0.05, damped),
                                            (data["zero_damping"][key], 0, undamped)):
                self.assertEqual([p["stiffness"] for p in rows], list(interaction.STIFFNESSES))
                self.assertTrue(all(p["payload_linear_damping"] == damping for p in rows))
                self.assertAlmostEqual(rows[2]["payload"]["lag_mm"], expected, delta=0.01)
