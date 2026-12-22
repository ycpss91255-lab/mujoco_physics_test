import json
from pathlib import Path
import re

import pytest

from src.script.common.schema import SCHEMA, result, run_env, validate, write


ENV_KEY = re.compile(
    r"run_env(?:ironment)?|workstation|location|video_requested|rendering|(?:ros_)?domain_id|(?:gz_|ros_)?partition|"
    r"ros_(?:automatic_discovery_range|discovery_range|localhost_only)|(?:docker_|container_)?image(?:_id|_tag)?|"
    r"host(?:name)?|cpu(?:_count)?|gpu(?:_name)?|(?:gl_)?renderer(?:_query|_used)?|"
    r"python|numpy|jax|thread_limits|(?:mjx_)?backend|mujoco|vhacdx|gz_sim|gz_physics|isaac_sim|(?:\w+_)?version[s]?",
    re.I,
)


def assert_separate(data):
    if isinstance(data, dict):
        for key, value in data.items():
            assert not ENV_KEY.fullmatch(key), key
            assert key != "mjx" or isinstance(value, dict)
            assert_separate(value)
    elif isinstance(data, list):
        for value in data:
            assert_separate(value)


@pytest.mark.parametrize("path", sorted(Path("test/results").rglob("*.json")), ids=str)
def test_committed_environment_is_separate(path):
    data = json.loads(path.read_text())
    env = data.pop("run_env", None) if isinstance(data, dict) else None
    if isinstance(data, dict) and data.get("schema") == SCHEMA:
        assert "engine_version" in data
        versions = data.pop("engine_version")
        assert versions["mujoco"] == env["mujoco"]
        assert versions.items() <= env.items()
    assert_separate(data)
    if path.name not in {"privacy-local-paths.json", "gazebo-teleport-trace.json"}:
        assert isinstance(env, dict)
        assert None not in env.values()
        for key in ("mujoco", "renderer"):
            assert isinstance(env.get(key), str) and env[key].strip()


def test_producer_environment(monkeypatch, tmp_path):
    for key, value in {"PHYSICS_HOST": "lab", "PHYSICS_IMAGE": "sim", "PHYSICS_GPU": "gpu",
                       "PHYSICS_RENDERER": "Mesa", "ROS_DOMAIN_ID": "37", "GZ_PARTITION": "trial"}.items():
        monkeypatch.setenv(key, value)
    payload = result("P0", "mujoco", {"mujoco": "4.1"}, "probe", {}, {}, [], [])
    path = tmp_path / "result.json"
    write(path, payload)
    data = json.loads(path.read_text())
    assert "run_env" in data
    env = data.pop("run_env")
    assert dict(mujoco="4.1", renderer="Mesa", gpu="gpu", host="lab", image="sim",
                ros_domain_id=37, gz_partition="trial").items() <= env.items()
    assert data.pop("engine_version") == {"mujoco": env["mujoco"]}
    assert_separate(data)


def test_version_must_match_environment():
    payload = result("P0", "mujoco", {"mujoco": "4.1"}, "probe", {}, {}, [], [])
    payload["engine_version"] = {"mujoco": "different"}
    with pytest.raises(ValueError, match="engine_version"):
        validate(payload)


def test_domain_id_is_numeric(monkeypatch):
    monkeypatch.setenv("ROS_DOMAIN_ID", "126")
    assert run_env({})["ros_domain_id"] == 126


def test_comparison_ignores_environment():
    from tools.compare import _grades, _matched_measurements

    for directory, compare in [("", _grades), ("isaac-matched", _matched_measurements)]:
        data = json.loads((Path("test/results") / directory / "A-212.json").read_text())
        expected = compare(data)
        data["run_env"] = {"mujoco": "different", "renderer": "other", "host": "lab"}
        assert compare(data) == expected
