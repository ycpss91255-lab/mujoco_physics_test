import io
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError

from check_sim_differences import check


class SyncTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.report = Path(directory.name) / "SIM_DIFFERENCES.md"
        self.report.write_bytes(b"one\ntwo\n")

    def run_check(self, fetch):
        output = io.StringIO()
        with redirect_stderr(output):
            status = check("isaac_physics_test", self.report, fetch)
        return status, output.getvalue()

    def test_matches_both_peer_main_branches(self):
        urls = []

        def fetch(url):
            urls.append(url)
            return self.report.read_bytes()

        self.assertEqual(self.run_check(fetch), (0, ""))
        self.assertEqual(urls, [
            f"https://raw.githubusercontent.com/ycpss91255-lab/{peer}/main/doc/SIM_DIFFERENCES.md"
            for peer in ("mujoco_physics_test", "gazebo_physics_test")
        ])

    def test_reports_both_peers_and_first_differing_line(self):
        def fetch(url):
            return b"one\nnew\nthird\n" if "mujoco" in url else b"one\ntwo"

        status, output = self.run_check(fetch)
        self.assertEqual(status, 1)
        self.assertIn("mujoco_physics_test: first differing line 2", output)
        self.assertIn("gazebo_physics_test: first differing line 2", output)

    def test_reports_missing_peer_and_continues(self):
        def fetch(url):
            if "mujoco" in url:
                raise HTTPError(url, 404, "Not Found", None, None)
            return b"one\n"

        status, output = self.run_check(fetch)
        self.assertEqual(status, 1)
        self.assertIn("mujoco_physics_test: could not fetch", output)
        self.assertIn("gazebo_physics_test: first differing line 2", output)

    def test_missing_local_report_fails(self):
        self.report.unlink()
        status, output = self.run_check(lambda url: self.fail("unexpected fetch"))
        self.assertEqual(status, 1)
        self.assertIn("isaac_physics_test: could not read", output)


if __name__ == "__main__":
    unittest.main()
