#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
image=${MUJOCO_IMAGE:?Set MUJOCO_IMAGE to the pinned simulator image tag}
docker run --rm --label "owner=${PHYSICS_CONTAINER_OWNER:-mujoco_physics_test}" \
  --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
  -e MUJOCO_GL=egl -e PYTHONDONTWRITEBYTECODE=1 \
  -e PHYSICS_IMAGE="$image" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
  -v "$PWD:/work" -w /work --entrypoint bash "$image" -euc '
    python=/opt/mujoco-venv/bin/python
    runtime=$(mktemp -d)
    trap '\''rm -rf "$runtime"'\'' EXIT
    "$python" -m venv "$runtime"
    "$runtime/bin/python" -m pip --disable-pip-version-check install --quiet --no-cache-dir \
      Pillow==11.3.0 imageio-ffmpeg==0.6.0
    packages=$("$runtime/bin/python" -c "import sysconfig; print(sysconfig.get_path(\"purelib\"))")
    PYTHONPATH="$packages${PYTHONPATH:+:$PYTHONPATH}" "$python" "$@"
  ' bash "$@"
