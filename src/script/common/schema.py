"""Build and validate portable result envelopes."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile

SCHEMA = "physics_test.result.v1"


def run_env(versions, *, rendered=False, **extra):
    domain = os.getenv("ROS_DOMAIN_ID")
    values = dict(image=os.getenv("PHYSICS_IMAGE"), host=os.getenv("PHYSICS_HOST"),
                  gpu=os.getenv("PHYSICS_GPU"), ros_domain_id=int(domain) if domain else None,
                  gz_partition=os.getenv("GZ_PARTITION"), ros_partition=os.getenv("ROS_PARTITION"),
                  ros_automatic_discovery_range=os.getenv("ROS_AUTOMATIC_DISCOVERY_RANGE"),
                  renderer=os.getenv("PHYSICS_RENDERER") or ("unknown" if rendered else "none"))
    values.update(versions)
    values.update(extra)
    return {key: value for key, value in values.items() if value is not None}


def _passed(laws, checks):
    applicable = [entry["pass"] for entry in laws + checks if entry["pass"] is not None]
    return bool(applicable) and all(applicable)


def result(item, engine, version, driver, params, measurements, laws, checks,
           differences=(), artifacts=None, git_sha=None, image=None, *, rendered=False, environment=None):
    sha = git_sha or os.environ.get("PHYSICS_GIT_SHA")
    if sha is None:
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    metadata = run_env(version, rendered=rendered) if engine == "mujoco" else dict(version)
    if image:
        metadata["image"] = image
    metadata.update(environment or {})
    return {
        "schema": SCHEMA, "item": item, "engine": engine,
        "engine_version": version, "run_env": metadata,
        "driver": driver, "git_sha": sha,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(), "params": params,
        "measurements": measurements, "laws": laws, "checks": checks,
        "expected_engine_differences": list(differences), "pass": _passed(laws, checks),
        "artifacts": {"png": [], "mp4": None, "trace": None} | (artifacts or {}),
        "error": None,
    }


def validate(payload):
    objects = ("engine_version", "run_env", "params", "measurements", "artifacts")
    lists = ("laws", "checks", "expected_engine_differences")
    strings = ("item", "driver", "git_sha", "timestamp_utc")
    if (payload.get("schema") != SCHEMA
            or payload.get("engine") not in {"mujoco", "gazebo", "isaac"}
            or any(not isinstance(payload.get(key), dict) for key in objects)
            or any(not isinstance(payload.get(key), list) for key in lists)
            or any(not isinstance(payload.get(key), str) for key in strings)):
        raise ValueError("invalid result envelope")
    if payload["engine"] == "mujoco":
        versions = payload["engine_version"]
        if "mujoco" not in versions or not versions.items() <= payload["run_env"].items():
            raise ValueError("engine_version must match run_env")
        for key in ("mujoco", "renderer"):
            value = payload["run_env"].get(key)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"missing run_env.{key}")
    for entry in payload["laws"] + payload["checks"]:
        if (not isinstance(entry.get("id"), str)
                or (type(entry.get("pass")) is not bool
                    and not (entry.get("pass") is None and entry.get("status") == "N/A"))):
            raise ValueError("invalid law or check")
    if payload.get("pass") is not (_passed(payload["laws"], payload["checks"])
                                  and payload.get("error") is None):
        raise ValueError("invalid aggregate pass")
    json.dumps(payload, allow_nan=False)


def write(path, payload):
    validate(payload)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(payload, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.close()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
