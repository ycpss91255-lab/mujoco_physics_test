#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
image=${MUJOCO_IMAGE:-mujoco:parity-r1-679669}
mode=${1:-B-218}
case "$mode" in
  B-218)
    command=(-m src.script.common.render --out .demo-artifacts/demo.mp4)
    ;;
  D1)
    command=(src/script/exp_l25_dynamic_interaction.py --mode viz --out .demo-artifacts/D1-viz.json)
    ;;
  *)
    printf 'Usage: %s [B-218|D1]\n' "$0" >&2
    exit 2
    ;;
esac

mkdir -p .demo-artifacts
docker run --rm --name "mj-physics-demo-$BASHPID" --label owner=mujoco_physics_test \
  --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
  -e MUJOCO_GL=egl -e PHYSICS_IMAGE="$image" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -v "$PWD:/work" -w /work --entrypoint bash "$image" -ec '
    mode=$1
    shift
    /opt/mujoco-venv/bin/python -m venv --system-site-packages /tmp/physics-video
    /tmp/physics-video/bin/pip -q install Pillow imageio-ffmpeg
    PYTHONPATH=/tmp/physics-video/lib/python3.12/site-packages /opt/mujoco-venv/bin/python "$@"
    if [[ "$mode" == D1 ]]; then
      cp .demo-artifacts/artifacts/D1-viz.mp4 .demo-artifacts/demo.mp4
    fi
  ' bash "$mode" "${command[@]}"
