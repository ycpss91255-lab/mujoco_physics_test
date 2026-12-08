# Reproduce round-one physics acceptance

## 1. Environment

Use the MuJoCo simulator image with `/opt/mujoco-venv/bin/python` and bindings 3.12.0. The measurements used the locally built `mujoco:parity-r1-679669` image with ID
`sha256:c537ec4bc1c32bcf4fee6e0dbd4aa637552398194a1bca09e89c06a28852756d`
on Linux x86-64, AMD Ryzen 9 5950X. The scenes run CPU-only through the raw MuJoCo API.

From the repository root, define a wrapper. Replace `MUJOCO_IMAGE` with your local tag if needed. With a rootless daemon that maps container UID 0 to your host UID, export `DOCKER_RUN_USER=0:0` for a writable bind mount.

```bash
export MUJOCO_IMAGE=mujoco:parity-r1-679669
mj_run() {
  docker run --rm --label owner=mujoco_physics_test \
    --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
    -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
    -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$PWD:/work" -w /work --entrypoint /opt/mujoco-venv/bin/python \
    "$MUJOCO_IMAGE" "$@"
}
mj_run -c 'import mujoco; print(mujoco.__version__)'
```

Bodies and joints are generated inline. All scenes use gravity −9.81 m/s² and `implicitfast`. Velocity-bearing L2 writes the joint state each step. The teleport control writes mocap poses. Carry results sample the last moving step.

## 2. Acceptance experiments

Each row runs the indicated driver and emits one `physics_test.result.v1` document. The script exits with status 1 if any applicable criterion fails. The numbers below are from the committed MuJoCo result files.

| Item | Command | Measured | Evidence |
|---|---|---|---|
| P0 | `mj_run src/script/probe_velocity_semantics.py --out test/results/P0.json` | Velocity-bearing payload travel at μ = 0.5 is 0.9743 m at 0.5 m/s and 3.2703 m at 1.8 m/s. All teleport cases carry less than 5% of plate travel. | [JSON](../../test/results/P0.json) |
| A-212 | `mj_run src/script/exp_l25_sag_sweep.py --out test/results/A-212.json` | Droop 19.620 / 9.810 / 0.9810 / 0.1962 / 0.09810 mm. Damping spread 1.17×10⁻¹² mm. | [JSON](../../test/results/A-212.json) |
| A-227 | `mj_run src/script/exp_multijoint_sag.py --out test/results/A-227.json` | Sag 29.43 / 19.62 / 9.81 mm. Tip 58.86 mm. Held-joint peaks 44.22 and 29.13 mm. | [JSON](../../test/results/A-227.json) |
| A-216 | `mj_run src/script/exp_traj_tracking.py --out test/results/A-216.json` | RMS 31.010 / 9.798 / 3.028 mrad versus the ODE's 31.064 / 9.853 / 3.084 mrad. Repeat spreads zero. | [JSON](../../test/results/A-216.json) |
| A-219 | `mj_run src/script/exp_drive_limits.py --out test/results/A-219.json` | Applied effort 98.10 / 98.10 / 49.05 N. Tuned overshoot 0.284 mm. Default-limit overshoot 624.49 mm. | [JSON](../../test/results/A-219.json) |
| A-189 | `mj_run src/script/exp_revolute_gain_scaling.py --out test/results/A-189.json` | Effective gains 800 and 180 on hinge and slide. Authored ±180° compiles to ±π rad. | [JSON](../../test/results/A-189.json) |
| B-215 | `mj_run src/script/exp_l2_kinematic_substitution.py --out test/results/B-215.json` | Four shapes each stay below 0.692 μm position error under contact. Teleport position error is zero. | [JSON](../../test/results/B-215.json) |
| B-218 | `mj_run src/script/exp_l2_carry_speed_limit.py --out test/results/B-218.json` | Carried/failed brackets 1.870–1.974 / 3.000–3.121 / 3.949–4.181 m/s for μ = 0.2 / 0.5 / 1.0. Maximum absolute teleport travel fraction 1.23%. | [JSON](../../test/results/B-218.json), [MP4](../../test/results/artifacts/B-218.mp4) |
| B-220 | `mj_run src/script/exp_l2_push_dynamic.py --out test/results/B-220.json` | Velocity-bearing displacement 1.2183 m and peak speed 0.4516 m/s. Teleport displacement 1.2067 m. | [JSON](../../test/results/B-220.json) |

Run the suite with `mj_run src/script/run_all.py --out-dir test/results`. Regenerate the two-engine report with `python3 tools/compare.py --hardware 'Linux x86-64, AMD Ryzen 9 5950X'`. Convert one Isaac result with `python3 tools/isaac_adapter.py A-212 --out /tmp/isaac-A-212.json`.

### Contact and joint-limit settings

- B-215 samples the analytic free-joint trajectory with a 1 ms tangent-velocity step. The finite step contributes to the measured pose error.
- B-218 uses pyramidal friction and plate `solimp="0.99 0.9999 0.001"`, combined with the cube's default impedance. The stiffer contact approximates the Coulomb slip model more closely. The default-impedance control at μ = 1 and 3.949 m/s slips 0.87835 m versus 0.79475 m predicted (+10.52%). The boundary check applies the spec's inequalities to the largest carried and smallest failed speeds.
- B-220 uses plate `solref="0.004 2"`, `solimp="0.95 0.99 0.001"`, priority 1 for plate contacts, and friction 0.5. The velocity-bearing sweep passes the 20 mm displacement tolerance and measures 18.3 mm above the ideal displacement.
- A-219 uses a 0.1 ms step for the tuned upper limit, with `solreflimit="0.0002 1"` and `solimplimit="0.99 0.9999 0.001"`. The default-limit measurement uses 1 ms. MuJoCo has no native joint-speed limit.

### Isaac reference artifacts

The pinned Isaac JSON is the measurement source. The A-212 high-stiffness undershoot and damping-dependent sag, and the A-219 held-load droop, are classified as implicit-drive artifacts at 1/60 s by PHYSICS_SPEC §0.1. The A-216 Isaac lane uses overdamped per-degree storage and a coarse step. A-219 Isaac effort is a joint reaction, so applied drive force is undetermined. B-218 Isaac has no teleport control. See the per-law breakdown and deviations in the [comparison](../COMPARISON.md).

## 3. B-218 result video

Run `script/ci/record_demo.sh` with the same image and user mapping. The script creates a temporary runtime venv with `--system-site-packages` for Pillow and imageio-ffmpeg. It runs the simulation and EGL renderer using the image's pinned MuJoCo Python. The resulting `.demo-artifacts/demo.mp4` shows μ = 0.5 at 0.9 and 1.1 times the predicted critical speed, followed by the teleport control. The camera tracks the plate so payload slip stays visible. For a PR, attach the video inline.
