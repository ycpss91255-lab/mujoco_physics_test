#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
image=${MUJOCO_IMAGE:-mujoco:parity-r1-679669}
mkdir -p .demo-artifacts
docker run --rm --label owner=mujoco_physics_test \
  --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
  -e MUJOCO_GL=egl -e PHYSICS_IMAGE="$image" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -v "$PWD:/work" -w /work --entrypoint bash "$image" -ec '
    /opt/mujoco-venv/bin/python -m venv --system-site-packages /tmp/physics-video
    /tmp/physics-video/bin/pip -q install Pillow imageio-ffmpeg
    PYTHONPATH=/tmp/physics-video/lib/python3.12/site-packages /opt/mujoco-venv/bin/python \
      -m src.script.common.render --out .demo-artifacts/demo.mp4
  '
