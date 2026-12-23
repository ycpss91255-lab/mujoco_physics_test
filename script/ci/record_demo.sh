#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
image=${MUJOCO_IMAGE:-ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c}
mode=${1:-B-218}
case "$mode" in
  B-218)
    item=B-218
    ;;
  D1)
    item=D1-viz
    ;;
  *)
    printf 'Usage: %s [B-218|D1]\n' "$0" >&2
    exit 2
    ;;
esac

mkdir -p .demo-artifacts
docker run --rm --name "mj-physics-demo-$BASHPID" --label "owner=${PHYSICS_CONTAINER_OWNER:-mujoco_physics_test}" \
  --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
  -e MUJOCO_GL=egl -e PHYSICS_IMAGE="$image" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -v "$PWD:/work" -w /work --entrypoint bash "$image" -ec '
    /opt/mujoco-venv/bin/python -m venv --system-site-packages /tmp/physics-video
    /tmp/physics-video/bin/pip -q install Pillow imageio-ffmpeg
    PYTHONPATH=/tmp/physics-video/lib/python3.12/site-packages /opt/mujoco-venv/bin/python -m tools.record_law_videos --out-dir .demo-artifacts "$1"
    mv ".demo-artifacts/$1.mp4" .demo-artifacts/demo.mp4
  ' bash "$item"
