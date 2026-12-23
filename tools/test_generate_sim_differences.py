import json
import unittest
from unittest.mock import patch

from generate_sim_differences import gap, measurement_table, read_result, summarize


class ReportTest(unittest.TestCase):
    def test_cross_engine_gap_needs_two_numeric_observations(self):
        self.assertEqual(gap([{"observed": 1.25}, None, {"observed": 1.5}]), "0.25")
        self.assertEqual(gap([{"observed": True}, None, {"observed": 1.5}]), "—")

    def test_renders_distinct_predictions_and_verdicts(self):
        def result(value, target, passed):
            row = dict(id="sample", observed=value, predicted=target, tolerance="abs", **{"pass": passed})
            return {"laws": [row], "checks": [], "pass": passed}

        rows = measurement_table([result(2, 1, False), result(2, 2, True), None])
        self.assertIn("Isaac 1", rows[2])
        self.assertIn("Gazebo 2", rows[2])
        self.assertIn("**FAIL** | **PASS** | **N/A**", rows[-1])

    def test_reads_mujoco_ros_evidence_and_aligns_shared_measurements(self):
        result = {
            "params": {"command_source": "/cmd_vel"},
            "laws": [
                {"id": "world_translation_position_error_m"},
                {"id": "body_arc_heading_error_rad"},
                {"id": "body_arc_angular_error_radps"},
            ],
            "checks": [],
            "pass": True,
        }
        with patch("generate_sim_differences.git", return_value=json.dumps(result).encode()) as git:
            path, report = read_result({"mujoco": "checkout"}, "mujoco", "planar-cmd-vel")
        self.assertEqual(path, "test/results/planar-cmd-vel.json")
        self.assertEqual([row["id"] for row in report["laws"]],
                         ["straight position", "arc heading", "body_arc_angular_error_radps"])
        self.assertTrue(report["pass"])
        git.assert_called_once()

    def test_rejects_an_unpinned_helper_checkout(self):
        import generate_sim_differences as report

        with patch.object(report, "git", return_value=b"wrong-revision"), \
                patch.object(report, "isaac_normalized", side_effect=ValueError("read evidence before checking pin")):
            with self.assertRaisesRegex(ValueError, "pinned Gazebo"):
                report.render({"gazebo": report.Path(".")})

    def test_sample_clocks_are_not_compared(self):
        row = {"id": "sample_time · K=10000, x=0.36 m", "observed": 1.9, "pass": True}
        result = {"laws": [row], "checks": [], "pass": True}
        rows = measurement_table([result, None, dict(result, laws=[dict(row, observed=0.9)])])
        self.assertIn("| 1.9 ✓ | missing | 0.9 ✓ | — |", rows[2])

    def test_inventory_uses_engine_counterparts(self):
        import generate_sim_differences as report

        files = {"collision_import": "analytic-collision-import", "decomp_pocket": "convex-pocket",
                 "import_fidelity": "urdf-inertial-fidelity", "pallet_entry_map": "pallet-entry-map",
                 "real_asset_collision": "vendor-collision-inventory",
                 "urdf_mesh_collision_path": "urdf-mesh-collision"}
        tracked = {"isaac": set(), "gazebo": {f"test/results/{name}.json" for name in files.values()},
                   "mujoco": {"test/results/planar-cmd-vel.json", "test/.verify-collision-import.json"}}
        tracked["gazebo"].add("test/results/openbase-fixed-twist.json")
        rows = {row.split(" | ")[0][2:]: row for row in report.coverage_rows(tracked)}
        for item, name in files.items():
            self.assertIn(f"/test/results/{name}.json) | missing |", rows["verify_" + item])
        for item in report.OPENBASE_COMMANDS:
            self.assertIn("openbase-fixed-twist.json", rows[item])
            self.assertIn("planar-cmd-vel.json", rows[item])

    def test_inventory_distinguishes_recorded_source_partial_and_missing(self):
        import generate_sim_differences as report

        tracked = {engine: set() for engine in report.PINS}
        tracked["isaac"] = {
            "test/verify_collision_import.py", "test/.verify-collision-import.json",
            "src/script/velocity_test.py", "src/scene/warehouse_pushback.yaml",
            "src/script/cmd_vel_planar_standalone_l2.py",
        }
        tracked["gazebo"] = {"test/results/planar-cmd-vel.json"}
        rows = report.coverage_rows(tracked)
        self.assertEqual(len(rows), 12)
        for item, status in (("verify_collision_import", "Recorded"),
                             ("velocity_test", "Script only"),
                             ("warehouse_pushback", "Scene only")):
            self.assertIn("| missing | missing |", next(row for row in rows if item in row))
            self.assertIn(status, next(row for row in rows if item in row))
        self.assertIn("Partial", next(row for row in rows if "cmd_vel_planar_standalone_l2" in row))

    def test_d1_report_grades_both_lanes_at_all_stiffnesses(self):
        from pathlib import Path

        report = (Path(__file__).resolve().parents[1] / "doc/SIM_DIFFERENCES.md").read_text()
        rows = [line.split(" | ") for line in report.splitlines() if line.startswith("| backoff · ")]
        self.assertEqual(len(rows), 8)
        for lane in ("FF", "noFF"):
            for gain in ("10000", "100000", "1e+06", "1e+07"):
                key = f"| backoff · {lane}, K={gain},"
                row, = [row for row in rows if row[0].startswith(key)]
                self.assertEqual(row[2], "— N/A")
                self.assertTrue(row[3].endswith("✓"))
                self.assertTrue(row[4].endswith("✗" if gain == "1e+07" else "✓"))
        self.assertIn("| D1 | FAIL | PASS | FAIL |", report)

    def test_ordering_and_height_evidence(self):
        import generate_sim_differences as report

        snapshot = report.snapshot()
        self.assertIn("14 full trajectories and 30 CLI runs gave 8", snapshot)
        self.assertIn("Reverse name order gave a different trace in 24/24", snapshot)
        self.assertIn("−44.344 mm", snapshot)
        self.assertIn("Isaac data pending (paused) for the individual terms", snapshot)
        for path, sha in report.GAZEBO_EVIDENCE.items():
            self.assertIn(f"/blob/{sha}/{path}", snapshot)

    def test_records_may_have_an_explicit_verdict(self):
        self.assertEqual(summarize({"verdict": "ERROR", "pass": False}), "ERROR")


if __name__ == "__main__":
    unittest.main()
