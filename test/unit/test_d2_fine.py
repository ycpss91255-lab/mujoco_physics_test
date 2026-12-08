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
            self.assertIn(point["solver_health"], ("ok", "unstable"))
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
                                             (0.138, 0.018, 0.012),
                                             (6.46, 20.5, 32.1)):
            with self.subTest(stiffness=point["stiffness"]):
                self.assertAlmostEqual(point["carrier"]["err_max_mm"], 7.8, delta=0.02)
                self.assertLess(abs(point["carrier"].get("err_same_instant_max_mm", 7.8)
                                    - aligned), 0.003)
                self.assertAlmostEqual(point["payload"]["peak_relative_displacement_mm"],
                                       excursion, delta=0.15)
        sensitivity, = measurements["feed_forward_sensitivity"]
        self.assertAlmostEqual(sensitivity["payload"]["lag_mm"], -29.86, delta=0.05)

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
