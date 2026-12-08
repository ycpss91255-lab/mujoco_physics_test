import pytest

from src.script import exp_vlp16_lidar_cost as lidar


def test_rotary_batches_cover_all_1810_columns_without_overlap():
    batches = [lidar.column_slice(frame, 1810, 6) for frame in range(12)]
    expected = [301, 302, 302, 301, 302, 302]
    assert [batch.stop - batch.start for batch in batches] == expected * 2
    assert [column for batch in batches[:6] for column in range(batch.start, batch.stop)] == list(range(1810))


def test_staged_profile_produces_hit_bearing_sweeps():
    path = lidar.profile_path()
    if not path.is_file():
        pytest.skip("needs local models: staged vlp16.usda")
    pytest.importorskip("mujoco")
    profile = lidar.load_profile(path)
    assert (len(profile["elevation_deg"]), profile["columns"], profile["scan_hz"]) == (16, 1810, 10)
    static = lidar.run(profile, 1, 0, 12, paced=False, moving=False)
    moving = lidar.run(profile, 1, 0, 12, paced=False, moving=True)
    assert static["streams"][0]["distinct_scans"] == 1
    assert moving["streams"][0]["distinct_scans"] == 2
    assert all(0 < scan["hits"] <= 28960 for scan in moving["streams"][0]["scans"])
