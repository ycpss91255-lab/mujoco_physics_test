# Reproduce physics acceptance

## 1. Environment

Use the MuJoCo simulator image with `/opt/mujoco-venv/bin/python` and bindings 3.12.0. The round-two measurements used the locally built `cyc/mujoco-mujoco-scratch-b6b2e543b1e8:test` image with ID
`sha256:d238b47fe07d1fc15b350235ddb7b48ce00ae233c83e85a5fb01daf7a412d939`
on Linux x86-64, AMD Ryzen 9 5950X. The scenes run CPU-only through the raw MuJoCo API.

From the repository root, define a wrapper. Replace `MUJOCO_IMAGE` with your local tag if needed. With a rootless daemon that maps container UID 0 to your host UID, export `DOCKER_RUN_USER=0:0` for a writable bind mount.

```bash
export MUJOCO_IMAGE=cyc/mujoco-mujoco-scratch-b6b2e543b1e8:test
mj_run() {
  docker run --rm --label owner=mujoco_physics_test \
    --user "${DOCKER_RUN_USER:-$(id -u):$(id -g)}" \
    -e PHYSICS_IMAGE="$MUJOCO_IMAGE" -e PHYSICS_GIT_SHA="$(git rev-parse HEAD)" \
    -e MUJOCO_GL=egl -e PYTHONDONTWRITEBYTECODE=1 \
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
| P0 | `mj_run src/script/probe_velocity_semantics.py --out test/results/P0.json` | Velocity-bearing payload travel at μ = 0.5 is 0.9743 m at 0.5 m/s and 3.2703 m at 1.8 m/s. Teleport motion while supported is below 5% of plate travel. | [JSON](../../test/results/P0.json) |
| A-212 | `mj_run src/script/exp_l25_sag_sweep.py --out test/results/A-212.json` | Droop 19.620 / 9.810 / 0.9810 / 0.1962 / 0.09810 mm. Damping spread 1.17×10⁻¹² mm. | [JSON](../../test/results/A-212.json) |
| A-227 | `mj_run src/script/exp_multijoint_sag.py --out test/results/A-227.json` | Sag 29.43 / 19.62 / 9.81 mm. Tip 58.86 mm. Held-joint peaks 44.22 and 29.13 mm. | [JSON](../../test/results/A-227.json) |
| A-216 | `mj_run src/script/exp_traj_tracking.py --out test/results/A-216.json` | RMS 31.010 / 9.798 / 3.028 mrad versus the ODE's 31.064 / 9.853 / 3.084 mrad. Repeat spreads zero. | [JSON](../../test/results/A-216.json) |
| A-219 | `mj_run src/script/exp_drive_limits.py --out test/results/A-219.json` | Applied effort 98.10 / 98.10 / 49.05 N. Tuned overshoot 0.284 mm. Default-limit overshoot 624.49 mm. | [JSON](../../test/results/A-219.json) |
| A-189 | `mj_run src/script/exp_revolute_gain_scaling.py --out test/results/A-189.json` | Effective gains 800 and 180 on hinge and slide. Authored ±180° compiles to ±π rad. | [JSON](../../test/results/A-189.json) |
| B-215 | `mj_run src/script/exp_l2_kinematic_substitution.py --out test/results/B-215.json` | Four shapes each stay below 0.692 μm position error under contact. Teleport position error is zero. | [JSON](../../test/results/B-215.json) |
| B-218 | `mj_run src/script/exp_l2_carry_speed_limit.py --out test/results/B-218.json` | Carried/failed brackets 1.870–1.974 / 3.000–3.121 / 3.949–4.181 m/s for μ = 0.2 / 0.5 / 1.0. Supported teleport displacement is below 10⁻¹⁰ m. Maximum full-travel fraction 1.23%. | [JSON](../../test/results/B-218.json), [MP4](../../test/results/artifacts/B-218.mp4) |
| B-220 | `mj_run src/script/exp_l2_push_dynamic.py --out test/results/B-220.json` | Velocity-bearing displacement 1.2183 m and peak speed 0.4516 m/s. Teleport displacement 1.2067 m. | [JSON](../../test/results/B-220.json) |

| C-221 | `mj_run src/script/exp_l2_loop_joint_boundary.py --out test/results/C-221.json` | Tree give ≈ 0. Default equality-weld give 0.370 mm, stiff equality-weld give 0.405 μm. Spring give 0.981 / 9.81 / 98.1 mm. | [JSON](../../test/results/C-221.json) |
| C-229 | `mj_run src/script/exp_l2_base_carries_arm.py --out test/results/C-229.json` | At a = 5 m/s² the acceleration peaks are 3.969 and 0.400 mrad. An unjointed arm has zero horizontal follow. The nested free joint fails compilation. | [JSON](../../test/results/C-229.json) |
| D1 | `mj_run src/script/exp_l25_dynamic_interaction.py --mode push --out test/results/D1.json` | noFF ramp lag 8.000 / 2.530 / 0.800 / 0.253 mm. Contact adds 0.546 to 0.000607 mm across the sweep. | [JSON](../../test/results/D1.json) |
| D2 | `mj_run src/script/exp_l25_dynamic_interaction.py --mode carry --out test/results/D2.json` | Maximum absolute delivery lag < 0.001 mm. Peak noFF carrier error falls from 37.44 to 1.186 mm. With FF it falls from 0.157 to 0.000178 mm. | [JSON](../../test/results/D2.json) |
| D1 viz | `mj_run src/script/exp_l25_dynamic_interaction.py --mode viz --out test/results/D1-viz.json` | 32 frames per gain at 960×540, with a side-by-side video and a per-frame trace. | [JSON](../../test/results/D1-viz.json), [MP4](../../test/results/artifacts/D1-viz.mp4) |
| #209 | `mj_run src/script/exp_visual_metric_acceptance.py --out test/results/209.json` | 148 boxes, 2 lights, 1 camera, 5 materials. Mean luminance 88.75. | [JSON](../../test/results/209.json), [PNG](../../test/results/artifacts/209-frame.png) |
| #94 | `mj_run src/script/exp_modela_stability.py --out test/results/94.json` | Primitive chassis track error 0.117 μm. The assumed 15 kg pallet moves 4.762 m and all bodies settle. | [JSON](../../test/results/94.json) |

Run the law suite with `mj_run src/script/run_all.py --out-dir test/results`. PNG output requires Pillow and video output also requires imageio-ffmpeg. For a disposable container with both dependencies, use the script in §3.

### Isaac-matched lane

Add `--isaac-matched` to a driver and write to a separate output path. Run all numeric references with `mj_run src/script/run_all.py --out-dir test/results --isaac-matched`. The suite writes informational records under `test/results/isaac-matched` and leaves the law acceptance gate in the main results. The pinned JSON supplies scene inputs and solver cadence. The original Figure #94 USD is unavailable, so that row uses the documented primitive analog and its 15 kg pallet. MuJoCo's native velocity clamp is unavailable. The B-215 proxy counts samples while the pusher is above the body and clear of the floor, as in the Isaac driver. The coarse-step cases that trigger a solver reset are marked unstable by gain.

Regenerate the three-engine report from a committed Gazebo checkout with `python3 tools/compare.py --peer /path/to/gazebo_physics_test/test/results --hardware 'Linux x86-64, AMD Ryzen 9 5950X'`. Add `--peer-sha SHA` to cite an exported result directory. Convert one Isaac result with `python3 tools/isaac_adapter.py A-212 --out /tmp/isaac-A-212.json`.


### Contact and joint-limit settings

- B-215 samples the analytic free-joint trajectory with a 1 ms tangent-velocity step. The finite step contributes to the measured pose error.
- B-218 uses pyramidal friction and plate `solimp="0.99 0.9999 0.001"`, combined with the cube's default impedance. The stiffer contact approximates the Coulomb slip model more closely. The default-impedance control at μ = 1 and 3.949 m/s slips 0.87835 m versus 0.79475 m predicted (+10.52%). The boundary check applies the spec's inequalities to the largest carried and smallest failed speeds.
- B-220 uses plate `solref="0.004 2"`, `solimp="0.95 0.99 0.001"`, priority 1 for plate contacts, and friction 0.5. The velocity-bearing sweep passes the 20 mm displacement tolerance and measures 18.3 mm above the ideal displacement.
- A-219 uses a 0.1 ms step for the tuned upper limit, with `solreflimit="0.0002 1"` and `solimplimit="0.99 0.9999 0.001"`. The default-limit measurement uses 1 ms. MuJoCo has no native joint-speed limit.

### B-218 teleport phase boundary

Both engines apply the strict 5% bound to the maximum horizontal excursion while the payload footprint remains fully supported by the plate. The denominator is total commanded plate travel. The payload full-travel displacement and fraction remain available for comparison with the earlier gate.

The Gazebo μ = 0.5, 0.6 m/s trace records essentially zero translation and pitch at first overhang. The cube pitches −0.135° with edge contact at 2.700 s, moves −11.8 mm and pitches −7.0° by 2.800 s, then stops at −249 mm after landing. Removing the floor reproduces the edge-motion samples and leaves the cube drifting backward in free fall. The plate reports zero speed throughout. [Gazebo trace with and without the floor](../../test/results/artifacts/gazebo-teleport-trace.json)

### Isaac reference artifacts

The pinned Isaac JSON is the measurement source. The A-212 high-stiffness undershoot and damping-dependent sag, and the A-219 held-load droop, are classified as implicit-drive artifacts at 1/60 s by PHYSICS_SPEC §0.1. The A-216 Isaac lane uses overdamped per-degree storage and a coarse step. A-219 Isaac effort is a joint reaction, so applied drive force is undetermined. B-218 Isaac has no teleport control. See the per-law breakdown and deviations in the [comparison](../COMPARISON.md).

## 3. Result video

Run `script/ci/record_demo.sh D1` with the same image and user mapping. A temporary runtime venv adds Pillow and imageio-ffmpeg to the pinned MuJoCo Python environment. EGL renders k = 10⁴ and 10⁶ N/m side by side with a green command-reference marker and a HUD showing time, command x, actual x, back-off, cube x and cube speed. Steady frames before contact use the ramp law. Steady contact frames include the cube reaction. The pixel gap comes from segmenting the marker in the original image and a second render aligned with the actual plate face. PNGs use 960×540 per lane and the gap measurement uses 2× supersampling.

The PR attachment is `.demo-artifacts/demo.mp4`. Use `script/ci/record_demo.sh B-218` for the earlier carry video at 0.9 and 1.1 times the predicted critical speed and its teleport control.
