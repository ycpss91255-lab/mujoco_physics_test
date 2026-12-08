import json
from datetime import datetime, timezone

import pytest

from src.script.common.engine_version import engine_version
from src.script.common.schema import result, validate, write


def test_engine_version():
    assert engine_version(type("Engine", (), {"__version__": "3.12.0"})) == {"mujoco": "3.12.0"}


def test_result_roundtrip(tmp_path):
    payload = result("P0", "mujoco", {"mujoco": "3.12.0"}, "probe.py",
                     {}, {}, [], [{"id": "ok", "pass": True}])
    out = tmp_path / "result.json"
    write(out, payload)
    assert json.loads(out.read_text()) == payload
    assert datetime.fromisoformat(payload["timestamp_utc"]).tzinfo == timezone.utc
    with pytest.raises(ValueError):
        validate(dict(payload, **{"pass": False}))
    with pytest.raises(ValueError):
        write(out, dict(payload, measurements={"value": float("nan")}))
    assert json.loads(out.read_text()) == payload
