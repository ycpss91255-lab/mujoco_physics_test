from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMAGE = (
    "ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2"
    "@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c"
)


def test_record_demo_default_image():
    script = (ROOT / "script/ci/record_demo.sh").read_text()
    assert "image=${MUJOCO_IMAGE:-" + IMAGE + "}" in script.splitlines()


def test_reproduce_image_export():
    guide = (ROOT / "doc/experiments/REPRODUCE.md").read_text()
    assert f"export MUJOCO_IMAGE={IMAGE}" in guide.splitlines()
