#!/bin/bash
cd ~/verify-r14-claude/mujoco_physics_test
export MUJOCO_IMAGE=$(docker images --format '{{.Repository}}:{{.Tag}}' | grep 'mujoco-mujoco-96c6d219a6fb:stream' | head -1)
O=r14out
mj_run() { docker run --rm --label owner=claude-r14-mujoco --user "$(id -u):$(id -g)" -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" -e MUJOCO_GL=egl -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD:/work" -w /work --entrypoint /opt/mujoco-venv/bin/python "$MUJOCO_IMAGE" "$@"; }
run() { n=$1; shift; s=$(date +%s); "$@" > $O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s"; }
run load-m-novideo mj_run -m src.script.exp_drive_precision_load --out $O/A-212-load.json
run planar-m-novideo mj_run -m src.script.exp_planar_drive --out $O/planar-drive.json
vid() { docker run --rm --label owner=claude-r14-mujoco --user "$(id -u):$(id -g)" -e HOME=/tmp -e MUJOCO_GL=egl -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" -v "$PWD:/work" -w /work --entrypoint bash "$MUJOCO_IMAGE" -ec '/opt/mujoco-venv/bin/python -m venv --system-site-packages /tmp/v; /tmp/v/bin/pip -q install Pillow imageio-ffmpeg; PYTHONPATH=/tmp/v/lib/python3.12/site-packages /opt/mujoco-venv/bin/python "$@"' bash "$@"; }
run load-video vid -m src.script.exp_drive_precision_load --out $O/A-212-load-v.json --video $O/load.mp4
run planar-video vid -m src.script.exp_planar_drive --out $O/planar-drive-v.json --video $O/planar.mp4
run planar-ros docker run --rm --label owner=claude-r14-mujoco --user "$(id -u):$(id -g)" -e HOME=/tmp -e ROS_DOMAIN_ID=81 -v "$PWD:/work" -w /work --entrypoint bash "$MUJOCO_IMAGE" -c 'source /opt/ros/jazzy/setup.bash; /opt/mujoco-venv/bin/python -m src.script.exp_planar_drive --ros --out r14out/planar-ros.json'
export PHYSICS_CONTAINER_OWNER=claude-r14-mujoco
run demo-D1 bash script/ci/record_demo.sh D1
cp .demo-artifacts/demo.mp4 $O/demo-D1.mp4
run demo-B218 bash script/ci/record_demo.sh B-218
cp .demo-artifacts/demo.mp4 $O/demo-B218.mp4
echo ALLDONE
