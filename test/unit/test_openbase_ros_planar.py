import hashlib
import json
import sys

import pytest

from src.script import exp_planar_drive as planar


def test_openbase_commands_are_world_frame_and_include_stop():
    cases = getattr(planar, "OPENBASE_CASES", {})
    assert cases.get("world_translation") == (False, ((4, (0.5, 0, 0)),))
    assert cases["world_lateral_yaw"] == (
        False, ((4, (0.5, 0.2, 0.5)), (1, (0, 0, 0))),
    )


def test_openbase_lane_uses_staged_model_and_ros(tmp_path, monkeypatch):
    try:
        path = planar.openbase_model_path()
    except FileNotFoundError as error:
        pytest.skip(str(error))
    pytest.importorskip("rclpy")
    out = tmp_path / "result.json"
    monkeypatch.setattr(sys, "argv", ["exp_planar_drive", "--openbase", "--ros", "--out", str(out)])
    monkeypatch.setenv("PHYSICS_IMAGE", "openbase-test-image")
    assert planar.main() == 0
    result = json.loads(out.read_text())
    assert result["run_env"]["image"] == "openbase-test-image"
    assert isinstance(result["run_env"]["ros_domain_id"], int)
    assert result["params"].get("model_sha256") == hashlib.sha256(path.read_bytes()).hexdigest()
    rows = result["measurements"]["cases"]
    assert all(row["base_mass_kg"] == pytest.approx(0.07862944645) for row in rows)
    assert all(row["mesh_count"] >= 3 for row in rows)
    assert result["pass"]
    row = rows[-1]
    samples = [sample for sample in result["measurements"]["frames"] if sample["case"] == row["case"]]
    assert len(samples) == 300
    assert row["final_pose"] == pytest.approx([2, 0.8, 2], abs=1e-6)
    assert samples[239]["cmd_wz_radps"] == 0.5
    for sample in samples[240:]:
        assert (sample["cmd_vx_mps"], sample["cmd_vy_mps"], sample["cmd_wz_radps"]) == (0, 0, 0)
        assert (sample["vx_mps"], sample["vy_mps"], sample["wz_radps"]) == pytest.approx((0, 0, 0))
