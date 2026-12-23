import json
from pathlib import Path

import pytest

from tools.plot_results import charts, main

ROOT = Path(__file__).resolve().parents[2]


def read(relative):
    return json.loads((ROOT / relative).read_text())


def test_sag_uses_load_law_and_isaac_measurements():
    result = read("test/results/A-212.json")
    isaac = read("test/isaac_ref/A-212-sag.json")
    plot, = charts(result, isaac)
    assert plot.logarithmic
    assert plot.series[0].y[0] == pytest.approx(19.62)
    assert plot.series[1].y[0] == pytest.approx(isaac["points"][0]["droop_mm"])
    assert plot.series[2].y[0] == pytest.approx(19.62)


def test_visual_backoff_uses_real_timestamps_and_groups_stiffness():
    result = read("test/results/D1-viz.json")
    position, error, cube, velocity = charts(result)
    assert len(position.series) == 4
    first = result["measurements"]["frames"][0]
    assert position.series[0].x[0] == first["t_s"]
    assert position.series[0].y[0] == first["cmd_x_m"]
    assert error.series[0].y[0] == first["backoff_mm"]
    assert cube.series[0].y[0] == first["cube_x_m"]
    assert velocity.series[0].y[0] == first["cube_speed_mps"]


def test_trace_preserves_missing_values_and_derives_joint_error():
    result = {"item": "joint", "samples": [
        {"t_s": 0, "command_rad": 0, "actual_rad": 0},
        {"t_s": 1, "command_rad": 2, "actual_rad": 1},
        {"t_s": 2, "command_rad": 3},
    ]}
    position, error = charts(result)
    assert position.series[1].y == (0, 1, None)
    assert error.series[0].y == (0, 1, None)


def test_rejects_summary_without_time_series():
    with pytest.raises(ValueError, match="time series"):
        charts(read("test/results/94.json"))


def test_writes_png(tmp_path):
    pytest.importorskip("matplotlib")
    main([str(ROOT / "test/results/A-212.json"), "--out-dir", str(tmp_path)])
    assert (tmp_path / "A-212-droop.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_pocket_chart_uses_only_recorded_heights():
    result = read("test/results/decomp-pocket.json")
    plot, = charts(result)
    samples = result["samples"]
    assert [line.label for line in plot.series] == [
        "Single hull", "V-HACD (cap 8)", "V-HACD (cap 64)", "Pocket entry threshold",
    ]
    for index, line in enumerate(plot.series[:3]):
        assert line.x == tuple(row["t_s"] for row in samples)
        assert line.y == tuple(row["probe_z_m"][index] for row in samples)
    assert plot.series[3].y == (result["enter_z_threshold_m"],) * 2


def test_pallet_entry_map_plots_archived_open_counts_by_height():
    result = read("test/results/pallet-entry-map.json")
    isaac = read("test/isaac_ref/pallet-entry-map.json")
    plots = charts(result, isaac)
    assert [plot.name for plot in plots] == ["boundingCube", "convexHull", "convexDecomposition"]
    for plot, counts in zip(plots, [(0, 13), (13, 3), (68, 50)]):
        assert [sum(series.y) for series in plot.series] == list(counts)
        assert all(series.x == tuple(reversed(result["zs"])) for series in plot.series)


def test_render_applies_explicit_ticks_and_limits(monkeypatch, tmp_path):
    pytest.importorskip("matplotlib")
    from matplotlib.figure import Figure
    from tools.plot_results import Chart, Series, render

    saved = []
    monkeypatch.setattr(Figure, "savefig", lambda figure, *args, **kwargs: saved.append(figure.axes[0]))
    plot = Chart("cadence", "Sensors", "Hz", [Series("Measured", (1, 2, 4), (10, 10, 10))])
    render(plot, "Cadence", tmp_path / "cadence.png", xticks=(0, 1, 2, 4), ylim=(0, 11))
    assert list(saved[0].get_xticks()) == [0, 1, 2, 4]
    assert saved[0].get_ylim() == (0, 11)
