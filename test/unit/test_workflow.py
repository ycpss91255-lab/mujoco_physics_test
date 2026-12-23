from pathlib import Path
import subprocess

import pytest
import yaml


@pytest.fixture
def workflow():
    return yaml.safe_load(Path(".github/workflows/ci.yaml").read_text())


def test_required_jobs_and_triggers(workflow):
    triggers = workflow[True]  # PyYAML follows YAML 1.1 for the unquoted 'on' key.
    assert triggers["push"] == {"branches": ["main"]}
    assert triggers["pull_request"] is None
    assert triggers["merge_group"] == {"types": ["checks_requested"]}
    rollup = workflow["jobs"]["ci-rollup"]
    assert rollup["if"] == "always()"
    assert set(rollup["needs"]) == {"unit", "py-compile", "commit-attribution", "sim-differences-sync", "model-free-physics"}


@pytest.mark.parametrize(("results", "status"), [
    ("success success success success success", 0),
    ("success success success success", 1),
    ("success success success success failure", 1),
    ("success success success success skipped", 1),
    ("success success success success cancelled", 1),
    ("", 1),
])
def test_rollup_executes(workflow, results, status):
    check = workflow["jobs"]["ci-rollup"]["steps"][-1]["run"]
    assert subprocess.run(["bash", "-c", check], env={"RESULTS": results}).returncode == status


def test_shared_law_pin(workflow):
    job = workflow["jobs"]["unit"]
    check = next(step["run"] for step in job["steps"] if step.get("name") == "Verify shared laws")
    subprocess.run(["bash", "-c", check], check=True)
