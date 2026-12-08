#!/bin/bash
cd ~/verify-r14-claude/mujoco_physics_test
export MUJOCO_IMAGE=$(docker images --format '{{.Repository}}:{{.Tag}}' | grep 'mujoco-mujoco-96c6d219a6fb:stream' | head -1)
mj_run() {
  docker run --rm --label owner=claude-r14-mujoco \
    --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
    -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
    -e MUJOCO_GL=egl -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$PWD:/work" -w /work --entrypoint /opt/mujoco-venv/bin/python \
    "$MUJOCO_IMAGE" "$@"
}
O=r14out; mkdir -p $O
mj_run -c 'import mujoco; print(mujoco.__version__)' > $O/version.log 2>&1
run() { n=$1; shift; s=$(date +%s); mj_run "$@" > $O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s"; }
run A-212 src/script/exp_l25_sag_sweep.py --out $O/A-212.json
run B-218 src/script/exp_l2_carry_speed_limit.py --out $O/B-218.json
run D1 src/script/exp_l25_dynamic_interaction.py --mode push --out $O/D1.json
run C-221 src/script/exp_l2_loop_joint_boundary.py --out $O/C-221.json
run C-221-artic src/script/exp_l2_loop_joint_boundary.py --artic --out $O/C-221-artic.json
run load-m -m src.script.exp_drive_precision_load --out $O/A-212-load.json --video $O/load.mp4
run planar-m -m src.script.exp_planar_drive --out $O/planar-drive.json --video $O/planar.mp4
run load-path src/script/exp_drive_precision_load.py --out $O/A-212-load-path.json
run planar-path src/script/exp_planar_drive.py --out $O/planar-drive-path.json
echo ALLDONE
