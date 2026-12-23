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
MUJOCO_IMAGE="$image" script/ci/mj_run.sh -m tools.record_law_videos --out-dir .demo-artifacts "$item"
mv ".demo-artifacts/$item.mp4" .demo-artifacts/demo.mp4
