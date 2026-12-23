import json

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


def test_cadence_marks_measurements_above_target(tmp_path, monkeypatch):
    pytest.importorskip("matplotlib")
    from matplotlib.figure import Figure
    from tools.vlp16_lidar_evidence import summarize, write_json

    saved = []
    monkeypatch.setattr(Figure, "savefig", lambda figure, *args, **kwargs: saved.append(figure.axes[0]))
    for count in lidar.ARMS:
        trial = dict(run_env=dict(mujoco="3.12", renderer="none", load_1min_before=count, load_1min_after=count),
                     profile={}, sensors=count, app_wall_hz=60,
                     real_time_factor=1, active_cpu_ms_per_frame=1, process_cpu_cores=1, peak_rss_mib=60,
                     ray_cpu_ms_per_sensor_scan=5,
                     streams=[dict(scan_wall_hz=10, distinct_wall_hz=10, distinct_scans=100)] * count)
        for repeat in range(3):
            write_json(tmp_path / f"run-{repeat}-{count}.json", trial)
    write_json(tmp_path / "static-control.json", trial)
    summarize(tmp_path, tmp_path / "result.json", tmp_path)
    payload = json.loads((tmp_path / "result.json").read_text())
    assert payload["run_env"] == dict(mujoco="3.12", renderer="none", load_1min_before=0, load_1min_after=4)
    assert all("run_env" not in trial for trial in [*payload["runs"], payload["static_control"]])
    target, measured = saved[-1].lines
    assert target.get_label() == "10 Hz target"
    assert target.get_linestyle() == "--"
    assert measured.get_marker() == "o"
    assert list(measured.get_xdata()) == [1, 2, 4]


def test_record_renders_snapshots_after_paced_run(monkeypatch, tmp_path):
    np = pytest.importorskip("numpy")
    pytest.importorskip("matplotlib")
    pytest.importorskip("PIL")
    from contextlib import contextmanager
    from tools import vlp16_lidar_evidence as evidence

    frames = []
    monkeypatch.setattr(evidence, "load_profile", lambda path: dict(scan_hz=10, columns=1810,
                                                                   elevation_deg=range(16)))

    @contextmanager
    def encoder(path, size):
        yield frames.append

    def run(profile, sensors, warmup, count, capture):
        ranges = np.ones((4, 1810, 16), dtype="<f4")
        capture(0, ranges)
        ranges.fill(10)
        capture(1, ranges)
        assert len(frames) == 0
        return {"wall_s": 1, "run_env": {"mujoco": "3.12", "renderer": "none"}}

    monkeypatch.setattr(evidence, "encoder", encoder)
    monkeypatch.setattr(evidence, "run", run)
    evidence.record(tmp_path / "capture.mp4", 1)
    assert len(frames) == 2
    pixel = 3 * (110 * evidence.SIZE[0] + 110)
    assert frames[0][pixel:pixel + 3] != frames[1][pixel:pixel + 3]
