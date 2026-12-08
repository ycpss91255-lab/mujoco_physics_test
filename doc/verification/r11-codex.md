# R11 independent verification of mujoco_physics_test

Target revision [`ec197b7eb9366f5f508b9b8c5e27ce6e8becab39`](https://github.com/ycpss91255-lab/mujoco_physics_test/commit/ec197b7eb9366f5f508b9b8c5e27ce6e8becab39). Reference revision [`30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f`](https://github.com/ycpss91255-lab/isaac_physics_test/commit/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f) in `isaac_physics_test`.

PRESENT means demonstrated in this round. PARTIAL covers a reduced counterpart or one identified by source inspection with execution pending. MISSING means the audited surface has no identified counterpart. N/A gives the reason the reference behavior does not transfer.

## Cross-repository summary

Both simulator main checkouts built their stream stages on core.cyc-nuc-003 and both published RC1 viewers rendered moving pendulums. Both loaded camera_bot and warehouse_pushback. The Gazebo probe captured the transition from connected to rendered. The MuJoCo example canvases were stable after settling during the short capture. Warehouse interaction and sensor parity remain partial.
A-212, B-218, D1, planar drive and loaded precision passed their target law checks on both engines. The μ=1 Coulomb slide-law check is N/A because tipping can occur. A-212 high-stiffness sag diverged from Isaac, B-218 lacks an Isaac pitch comparison, and D1 contact-only back-off is unavailable on a like-for-like Isaac lane. Planar tracking has no timed Isaac trace. Load precision agreed to within 0.5% at both gains.
All 33 linked law-video entries reported a nominal 60 fps. Gazebo D1-viz retained 92 of 300 frames under duplicate filtering. The two #209 clips intentionally hold a static scene. FPS metadata and duplicate filtering leave exact simulation-clock alignment open where matching telemetry is absent.
P1. Add per-example state and canvas checks for the pinned viewer image and an actuation test for warehouse_pushback. P2. Capture aligned Isaac B-218 pitch, D1 loaded/unloaded traces, and a timed planar trajectory. P3. Put a closing issue reference and evidence checklist in each PR.

## Acceptance reruns

MuJoCo 3.12.0 on core.cyc-nuc-003 using the stream image built during R11. Ran planar and precision via `python -m src.script.exp_planar_drive` and `python -m src.script.exp_drive_precision_load`. Repeated all five items on core.cyc-nuc-004 in Python 3.12 with the MuJoCo 3.12.0 wheel. All five verdicts reproduced. A-212, B-218, and planar measurements were exactly equal across hosts. Running those modules as script paths raised a relative-import error. Isaac effect comparisons use the committed 6.2.0 recordings at the reference revision above. Acceptance on an engine law lane and agreement with Isaac are distinct measurements.

| Item | Law verdict | Independent checks |
| --- | --- | --- |
| A-212 | PASS | 12/12 numeric or required-value gates recalculated, 0 disagreements; remainder checked against driver verdict |
| B-218 | PASS | 26/48 numeric or required-value gates recalculated, 0 disagreements; remainder checked against driver verdict |
| D1 | PASS | 42/42 numeric or required-value gates recalculated, 0 disagreements; remainder checked against driver verdict |
| planar-drive | PASS | 8/8 numeric or required-value gates recalculated, 0 disagreements; remainder checked against driver verdict |
| #184 | PASS | 4/4 numeric or required-value gates recalculated, 0 disagreements; remainder checked against driver verdict |

### A-212 stiffness and damping

| Stiffness (N/m) | Target sag (mm) | Isaac sag (mm) | Relative difference |
| --- | --- | --- | --- |
| 5000 | 19.62000 | 19.43232 | +0.97% |
| 10000 | 9.81000 | 9.63019 | +1.87% |
| 100000 | 0.98100 | 0.85645 | +14.54% |
| 500000 | 0.19620 | 0.11753 | +66.94% |
| 1000000 | 0.09810 | 0.03787 | +159.07% |

PARTIAL. Both sag curves decrease with stiffness. At 1 MN/m the target settles at 0.09810 mm versus 0.03787 mm in Isaac, about 159% higher. Isaac records damping dependence with a spread of 0.07161 mm. Target damping control is near the numerical floor.

![A-212 settled sag on logarithmic axes](evidence/r11-codex/A-212-sag.svg)

### B-218 carry and loss of support

| Friction | Target bracket (m/s) | Isaac bracket (m/s) |
| --- | --- | --- |
| 0.2 | 1.922–1.974 | 1.800–2.400 |
| 0.5 | 3.039–3.121 | 3.000–3.600 |
| 1.0 | 4.065–4.181 | 3.600–4.500 |

PARTIAL. The target bracket overlaps the pinned Isaac bracket in all three friction cases. The Isaac trace gives coarse support-loss brackets and no pitch or teleport control. The law-lane pitch classification and supported-phase teleport bound have no directly comparable Isaac observation.

### D1, planar chassis and supported load

| Metric | Target rerun | Isaac 6.2.0 | Effect consistency |
| --- | --- | --- | --- |
| D1 10 kN/m cube travel | 1.209037 m | 1.207127 m | PARTIAL · travel agrees, low-gain drive lag and contact-backoff definitions differ |
| D1 10 kN/m contact-only steady back-off | 0.545628 mm | No equivalent paired steady window | PARTIAL · do not compare with peak contact lag |
| Planar body arc final error | 0.007012265 m | No timed baseline | N/A · reference provides 0.5 m/s command, full endpoint record unavailable |
| Loaded 100 kN/m sag | 0.990810 mm | 0.992376 mm | PRESENT · within 0.2% |
| Loaded 5 kN/m sag | 19.816200 mm | 19.721407 mm | PRESENT · within 0.5% |
| Loaded sag ratio | 20.00000 | 19.87293 | PRESENT · close to stiffness ratio 20 |

## Published recordings

Audited the linked law recordings with ffprobe and FFmpeg mpdecimate. FPS is encoded average frame rate. Retained frames are across the full clip and may include changing HUD text. The audit does not prove exact frame-to-simulation timestamp alignment. The #209 clip is an intentional static hold.

| Clip | FPS | Seconds | Retained / encoded |
| --- | --- | --- | --- |
| P0 | 60/1 | 4.200000 | 240/252 (57.1/s) |
| A-212 | 60/1 | 0.900000 | 54/54 (60.0/s) |
| A-227 | 60/1 | 1.800000 | 108/108 (60.0/s) |
| A-216 | 60/1 | 7.500000 | 450/450 (60.0/s) |
| A-219 | 60/1 | 2.416667 | 145/145 (60.0/s) |
| A-189 | 60/1 | 0.700000 | 42/42 (60.0/s) |
| B-215 | 60/1 | 6.000000 | 360/360 (60.0/s) |
| B-218 | 60/1 | 6.150000 | 369/369 (60.0/s) |
| B-220 | 60/1 | 14.000000 | 840/840 (60.0/s) |
| C-221 | 60/1 | 16.500000 | 990/990 (60.0/s) |
| C-229 | 60/1 | 2.500000 | 150/150 (60.0/s) |
| D1 | 60/1 | 7.000000 | 420/420 (60.0/s) |
| D2 | 60/1 | 7.000000 | 420/420 (60.0/s) |
| D1-viz | 60/1 | 5.000000 | 300/300 (60.0/s) |
| 209 | 60/1 | 6.000000 | 1/360 (0.2/s) |
| 94 | 60/1 | 42.000000 | 2520/2520 (60.0/s) |

### Real-time playback spot checks

At the sampled points, the simulation clock advanced by the same amount as video playback. Each pair is within a single segment. This spot check leaves unsampled intervals and other clips unverified.

| Clip | Playback seek times (s) | Clock in frame (s) | Elapsed simulation (s) |
| --- | --- | --- | --- |
| A-212 | 0.150 → 0.650 | 0.151 → 0.651 | 0.500 |
| B-218 | 2.800 → 3.300 | 0.400 → 0.900 (motion, second segment) | 0.500 |
| D1 | 2.000 → 3.000 | 2.000 → 3.000 | 1.000 |

![Clock readouts for A-212, B-218 and D1 in table order](evidence/r11-codex/mujoco-clocks.png)

These frames are sampled from the published law videos.

![mujoco A 212](evidence/r11-codex/mujoco-A-212.png)

![mujoco B 218](evidence/r11-codex/mujoco-B-218.png)

![mujoco D1 viz](evidence/r11-codex/mujoco-D1-viz.png)

![mujoco D1](evidence/r11-codex/mujoco-D1.png)

## Reference inventory

This lists every tracked Isaac physics script, scene, test and source/documentation artifact. A matching result identifier indicates trace coverage only. Format-specific imports need a target-native fixture before any physics-equivalence claim.

| Isaac item | Target counterpart |
| --- | --- |
| [`README.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/README.md) | PARTIAL · `README.md` · related reference/reproduction material |
| [`SOURCE.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/SOURCE.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`doc/experiments/REPRODUCE.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/doc/experiments/REPRODUCE.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`doc/readme/README.ja.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/doc/readme/README.ja.md) | PARTIAL · `doc/readme/README.ja.md` · related reference/reproduction material |
| [`doc/readme/README.zh-CN.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/doc/readme/README.zh-CN.md) | PARTIAL · `doc/readme/README.zh-CN.md` · related reference/reproduction material |
| [`doc/readme/README.zh-TW.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/doc/readme/README.zh-TW.md) | PARTIAL · `doc/readme/README.zh-TW.md` · related reference/reproduction material |
| [`src/doc/CONTEXT.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/CONTEXT.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0001-chassis-se2-slide-for-upper-layer-algorithm.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0001-chassis-se2-slide-for-upper-layer-algorithm.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0002-cmd-vel-teleop-via-in-kit-script-editor.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0002-cmd-vel-teleop-via-in-kit-script-editor.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0003-two-track-simulation-strategy.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0003-two-track-simulation-strategy.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0004-model-a-hybrid-forklift-block-model.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0004-model-a-hybrid-forklift-block-model.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0006-per-sensor-yaml-camera-config.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0006-per-sensor-yaml-camera-config.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0008-l2-l3-physics-level-vocabulary-and-coexistence-rules.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0008-l2-l3-physics-level-vocabulary-and-coexistence-rules.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0010-isaac-dev-kit-standardized-development-environment.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0010-isaac-dev-kit-standardized-development-environment.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/doc/adr/0021-physics-level-realization-on-articulation-models.md`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/doc/adr/0021-physics-level-realization-on-articulation-models.md) | PARTIAL · `doc/experiments/REPRODUCE.md` · related reference/reproduction material |
| [`src/scene/warehouse_pushback.yaml`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/scene/warehouse_pushback.yaml) | PRESENT · [example/warehouse_pushback.yaml](https://github.com/ycpss91255-lab/mujoco/blob/b5acbc66766dd43759eeb5574cecff10a71dcff1/example/warehouse_pushback.yaml) rendered. Push-back actuation remains partial. |
| [`src/script/cmd_vel_planar_move.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_move.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`src/script/cmd_vel_planar_standalone.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_standalone.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`src/script/cmd_vel_planar_standalone_l2.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/cmd_vel_planar_standalone_l2.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`src/script/diag_graph_bridge.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/diag_graph_bridge.py) | N/A · Kit/OmniGraph or PhysX-specific diagnostic/repro. Target-native solver and bridge diagnostics remain separate. |
| [`src/script/diag_usd_loop.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/diag_usd_loop.py) | N/A · Kit/OmniGraph or PhysX-specific diagnostic/repro. Target-native solver and bridge diagnostics remain separate. |
| [`src/script/diagnose_inkit.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/diagnose_inkit.py) | N/A · Kit/OmniGraph or PhysX-specific diagnostic/repro. Target-native solver and bridge diagnostics remain separate. |
| [`src/script/exp_drive_limits.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_drive_limits.py) | PARTIAL · `src/script/exp_drive_limits.py` |
| [`src/script/exp_drive_precision_load.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_drive_precision_load.py) | PRESENT · `src/script/exp_drive_precision_load.py` |
| [`src/script/exp_l25_dynamic_interaction.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l25_dynamic_interaction.py) | PRESENT · `src/script/exp_l25_dynamic_interaction.py` |
| [`src/script/exp_l25_sag_sweep.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l25_sag_sweep.py) | PRESENT · `src/script/exp_l25_sag_sweep.py` |
| [`src/script/exp_l2_base_carries_arm.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l2_base_carries_arm.py) | PARTIAL · `src/script/exp_l2_base_carries_arm.py` |
| [`src/script/exp_l2_carry_speed_limit.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l2_carry_speed_limit.py) | PRESENT · `src/script/exp_l2_carry_speed_limit.py` |
| [`src/script/exp_l2_kinematic_substitution.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l2_kinematic_substitution.py) | PARTIAL · `src/script/exp_l2_kinematic_substitution.py` |
| [`src/script/exp_l2_loop_joint_boundary.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l2_loop_joint_boundary.py) | PARTIAL · `src/script/exp_l2_loop_joint_boundary.py` |
| [`src/script/exp_l2_push_dynamic.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_l2_push_dynamic.py) | PARTIAL · `src/script/exp_l2_push_dynamic.py` |
| [`src/script/exp_modela_usd_stability.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_modela_usd_stability.py) | PARTIAL · `src/script/exp_modela_stability.py` |
| [`src/script/exp_multijoint_sag.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_multijoint_sag.py) | PARTIAL · `src/script/exp_multijoint_sag.py` |
| [`src/script/exp_revolute_gain_scaling.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_revolute_gain_scaling.py) | PARTIAL · `src/script/exp_revolute_gain_scaling.py` |
| [`src/script/exp_sag_livestream.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_sag_livestream.py) | PARTIAL · `src/script/exp_sag_livestream.py` |
| [`src/script/exp_traj_tracking.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_traj_tracking.py) | PARTIAL · `src/script/exp_traj_tracking.py` |
| [`src/script/exp_visual_metric_acceptance.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/exp_visual_metric_acceptance.py) | PARTIAL · `src/script/exp_visual_metric_acceptance.py` |
| [`src/script/forklift_blocky_driver_wip.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/forklift_blocky_driver_wip.py) | PARTIAL · `src/script/exp_modela_stability.py` · primitive stability analog; interactive WIP workflow has no equivalent |
| [`src/script/move_openbase_planar.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/move_openbase_planar.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`src/script/move_openbase_planar_standalone.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/move_openbase_planar_standalone.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`src/script/poc59_articulation_bypass_wip.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/poc59_articulation_bypass_wip.py) | N/A · Kit/OmniGraph or PhysX-specific diagnostic/repro. Target-native solver and bridge diagnostics remain separate. |
| [`src/script/repro_artic_kinematic_loopjoint_sigsegv.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/repro_artic_kinematic_loopjoint_sigsegv.py) | N/A · Kit/OmniGraph or PhysX-specific diagnostic/repro. Target-native solver and bridge diagnostics remain separate. |
| [`src/script/sim_version.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/sim_version.py) | PARTIAL · `src/script/common/schema.py` |
| [`src/script/standalone_common.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/standalone_common.py) | PARTIAL · `src/script/common` |
| [`src/script/velocity_test.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/velocity_test.py) | PARTIAL · `src/script/probe_velocity_semantics.py` |
| [`src/script/viz_render.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/src/script/viz_render.py) | PARTIAL · `src/script/exp_l25_dynamic_interaction.py` |
| [`test/.drive-limits.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.drive-limits.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.drive-precision-load.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.drive-precision-load.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l2-basecarry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-basecarry.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l2-carry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-carry.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l2-kinematic.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-kinematic.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l2-loopjoint.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-loopjoint.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l2-push.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l2-push.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l25-dynamic-carry-finedt.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-dynamic-carry-finedt.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l25-dynamic-carry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-dynamic-carry.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l25-dynamic-push.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-dynamic-push.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.l25-viz-trace.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.l25-viz-trace.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.modela-stability.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.modela-stability.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.multijoint-sag.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.multijoint-sag.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.o3dyn-pockets.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.o3dyn-pockets.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.pallet-entry-map-boundingCube.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.pallet-entry-map-boundingCube.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.pallet-entry-map-convexHull.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.pallet-entry-map-convexHull.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.pallet-entry-map.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.pallet-entry-map.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.proto/convert.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.proto/convert.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.proto/proto_sag.usd`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.proto/proto_sag.usd) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.proto/run.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.proto/run.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.proto/run.log`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.proto/run.log) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.prove-A-189-gain.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-A-189-gain.json) | PARTIAL · `test/isaac_ref/A-189-gain.json` · pinned trace |
| [`test/.prove-A-212-sag.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-A-212-sag.json) | PARTIAL · `test/isaac_ref/A-212-sag.json` · pinned trace |
| [`test/.prove-A-216-tracking.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-A-216-tracking.json) | PARTIAL · `test/isaac_ref/A-216-tracking.json` · pinned trace |
| [`test/.prove-A-216-tracking.log`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-A-216-tracking.log) | MISSING · no equivalent checked-in operator log identified |
| [`test/.prove-A-219-limits.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-A-219-limits.json) | PARTIAL · `test/isaac_ref/A-219-limits.json` · pinned trace |
| [`test/.prove-A-227-multijoint.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-A-227-multijoint.json) | PARTIAL · `test/isaac_ref/A-227-multijoint.json` · pinned trace |
| [`test/.prove-B-215-fixed.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-B-215-fixed.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.prove-B-215-hold.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-B-215-hold.json) | PARTIAL · `test/isaac_ref/B-215-hold.json` · pinned trace |
| [`test/.prove-B-218-carry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-B-218-carry.json) | PARTIAL · `test/isaac_ref/B-218-carry.json` · pinned trace |
| [`test/.prove-B-220-push.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-B-220-push.json) | PARTIAL · `test/isaac_ref/B-220-push.json` · pinned trace |
| [`test/.prove-C-221-seam.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-C-221-seam.json) | PARTIAL · `test/isaac_ref/C-221-seam.json` · pinned trace |
| [`test/.prove-C-229-basecarry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-C-229-basecarry.json) | PARTIAL · `test/isaac_ref/C-229-basecarry.json` · pinned trace |
| [`test/.prove-D1-l25-push.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-D1-l25-push.json) | PARTIAL · `test/isaac_ref/D1-l25-push.json` · pinned trace |
| [`test/.prove-D2-l25-carry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.prove-D2-l25-carry.json) | PARTIAL · `test/isaac_ref/D2-l25-carry.json` · pinned trace |
| [`test/.reval-6.2.0/184-precision-load.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/184-precision-load.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.reval-6.2.0/209-visual-metric.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/209-visual-metric.json) | PARTIAL · `test/isaac_ref/209-visual-metric.json` · pinned trace |
| [`test/.reval-6.2.0/803-repro-dynamic.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/803-repro-dynamic.json) | N/A · specific upstream PhysX articulation repro. Target joint-boundary behavior is covered separately. |
| [`test/.reval-6.2.0/803-repro-r1.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/803-repro-r1.json) | N/A · specific upstream PhysX articulation repro. Target joint-boundary behavior is covered separately. |
| [`test/.reval-6.2.0/803-repro-r2.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/803-repro-r2.json) | N/A · specific upstream PhysX articulation repro. Target joint-boundary behavior is covered separately. |
| [`test/.reval-6.2.0/803-repro-r3.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/803-repro-r3.json) | N/A · specific upstream PhysX articulation repro. Target joint-boundary behavior is covered separately. |
| [`test/.reval-6.2.0/94-modela-stability.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/94-modela-stability.json) | PARTIAL · `test/isaac_ref/94-modela-stability.json` · pinned trace |
| [`test/.reval-6.2.0/A-189-gain.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-189-gain.json) | PARTIAL · `test/isaac_ref/A-189-gain.json` · pinned trace |
| [`test/.reval-6.2.0/A-212-sag.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-212-sag.json) | PARTIAL · `test/isaac_ref/A-212-sag.json` · pinned trace |
| [`test/.reval-6.2.0/A-216-tracking.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-216-tracking.json) | PARTIAL · `test/isaac_ref/A-216-tracking.json` · pinned trace |
| [`test/.reval-6.2.0/A-219-limits.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-219-limits.json) | PARTIAL · `test/isaac_ref/A-219-limits.json` · pinned trace |
| [`test/.reval-6.2.0/A-227-multijoint.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/A-227-multijoint.json) | PARTIAL · `test/isaac_ref/A-227-multijoint.json` · pinned trace |
| [`test/.reval-6.2.0/B-215-hold.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-215-hold.json) | PARTIAL · `test/isaac_ref/B-215-hold.json` · pinned trace |
| [`test/.reval-6.2.0/B-218-carry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-218-carry.json) | PARTIAL · `test/isaac_ref/B-218-carry.json` · pinned trace |
| [`test/.reval-6.2.0/B-220-push.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/B-220-push.json) | PARTIAL · `test/isaac_ref/B-220-push.json` · pinned trace |
| [`test/.reval-6.2.0/C-221-artic.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-221-artic.json) | N/A · specific upstream PhysX articulation repro. Target joint-boundary behavior is covered separately. |
| [`test/.reval-6.2.0/C-221-seam.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-221-seam.json) | PARTIAL · `test/isaac_ref/C-221-seam.json` · pinned trace |
| [`test/.reval-6.2.0/C-229-basecarry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/C-229-basecarry.json) | PARTIAL · `test/isaac_ref/C-229-basecarry.json` · pinned trace |
| [`test/.reval-6.2.0/D1-l25-push.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D1-l25-push.json) | PARTIAL · `test/isaac_ref/D1-l25-push.json` · pinned trace |
| [`test/.reval-6.2.0/D2-l25-carry.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/D2-l25-carry.json) | PARTIAL · `test/isaac_ref/D2-l25-carry.json` · pinned trace |
| [`test/.reval-6.2.0/visual_metric_frame.png`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.reval-6.2.0/visual_metric_frame.png) | PARTIAL · `doc/experiments/VIDEOS.md` · target visual artifacts |
| [`test/.revolute-gain-scaling.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.revolute-gain-scaling.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.sag-live-l0-urdf.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l0-urdf.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.sag-live-l0-urdf.log`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l0-urdf.log) | MISSING · no equivalent checked-in operator log identified |
| [`test/.sag-live-l0-usd.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l0-usd.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.sag-live-l2-urdf.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l2-urdf.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.sag-live-l2-urdf.log`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l2-urdf.log) | MISSING · no equivalent checked-in operator log identified |
| [`test/.sag-live-l2-usd.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l2-usd.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.sag-live-l2-usd.log`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-live-l2-usd.log) | MISSING · no equivalent checked-in operator log identified |
| [`test/.sag-sweep.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.sag-sweep.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.traj-tracking.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.traj-tracking.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/.verify-collision-import.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-collision-import.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.verify-decomp-pocket.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-decomp-pocket.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.verify-import-fidelity.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-import-fidelity.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.verify-real-asset-batch.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-real-asset-batch.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.verify-real-asset-collision.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-real-asset-collision.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.verify-real-pallet-insertion.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-real-pallet-insertion.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.verify-urdf-mesh-collision.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.verify-urdf-mesh-collision.json) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/.visual-metric.json`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/.visual-metric.json) | PARTIAL · `test/results/` · experiment evidence family; separate source lane or file match unavailable |
| [`test/gen_review_pdf.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/gen_review_pdf.py) | MISSING · no analogous target entry point identified |
| [`test/integration/test_openbase_l2_smoke.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/integration/test_openbase_l2_smoke.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`test/integration/test_openbase_l2_stability.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/integration/test_openbase_l2_stability.py) | PARTIAL · `src/script/exp_planar_drive.py` · primitive/twist surrogate demonstrated. Isaac in-Kit and OpenBase authoring paths are engine-specific. |
| [`test/unit/pytest/test_render_settings.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/unit/pytest/test_render_settings.py) | PARTIAL · `src/script/exp_l25_dynamic_interaction.py` · related helper; no one-to-one test |
| [`test/unit/pytest/test_sim_version.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/unit/pytest/test_sim_version.py) | PARTIAL · `src/script/common/schema.py` · related helper; no one-to-one test |
| [`test/verify_collision_import.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_collision_import.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/verify_decomp_pocket.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_decomp_pocket.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/verify_import_fidelity.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_import_fidelity.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/verify_pallet_entry_map.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_pallet_entry_map.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/verify_real_asset_collision.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_real_asset_collision.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/verify_real_pallet_insertion.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_real_pallet_insertion.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/verify_urdf_mesh_collision_path.py`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/verify_urdf_mesh_collision_path.py) | MISSING · no identified target-native import fidelity, collision or pocket validation harness. USD/PhysX repro detail is engine-specific. |
| [`test/visual_metric_frame.png`](https://github.com/ycpss91255-lab/isaac_physics_test/blob/30e83246d4ae3f4180a3a04cd5131c16c0aa5f4f/test/visual_metric_frame.png) | PARTIAL · `doc/experiments/VIDEOS.md` · target visual artifacts |

## Ranked fixes

1. Add aligned contact windows for D1, extend Isaac B-218 to record pitch and support-loss events, and add a timed planar trajectory.
2. Pair D1-viz media with simulation timestamps and review the moving intervals independently of the HUD.
3. Add a target-native importer acceptance lane for primitive/asset collision and pallet insertion, then link its numeric evidence and video on the PR.

## PR process audit

Available PRs numbered 11 and above at the start of verification. The title and issue link identify the declared event. One commit is the clearest minimum. Review each multi-commit or multi-topic row before accepting scope. The comment scan covers added standalone comment lines in source diffs. Inline comments and docstrings need review. Attachment links are evidence cues. Video and chart format were checked separately where reported below.

| PR / declared event | Issue evidence | Commits | Code comments | Evidence on PR |
| --- | --- | --- | --- | --- |
| [#11](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/11) Add a physics results plotting tool | #10 | 2 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#13](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/13) Document A-212 physics charts and results | #12 | 2 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#15](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/15) Document A-227 physics charts and results | #14 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#17](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/17) Document A-216 physics charts and results | #16 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#19](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/19) Document A-219 physics charts and results | #18 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#21](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/21) Document A-189 physics charts and results | #20 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#23](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/23) Document C-229 physics charts and results | #22 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#25](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/25) Document D1 physics charts and results | #24 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#27](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/27) Document D2 physics charts and results | #26 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#29](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/29) Document D1-viz physics charts and results | #28 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#31](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/31) Document P0 physics charts and results | #30 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#33](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/33) Document B-215 physics charts and results | #32 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#35](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/35) Document B-218 physics charts and results | #34 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#37](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/37) Document B-220 physics charts and results | #36 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#39](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/39) Document C-221 physics charts and results | #38 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#41](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/41) Document #209 physics charts and results | #40 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#43](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/43) Document #94 physics charts and results | #42 | 1 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#45](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/45) Measure lift precision under an external contact load | #44 | 5 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#47](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/47) Verify planar chassis control against twist integration | #46 | 5 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#49](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/49) Stream A-212 drive sag into the web viewer | #48 | 2 | 0 added comment candidates | video or attachment link / body/comment table / chart path or reference |
| [#51](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/51) Record MuJoCo law experiment clips at 60 fps | #50 | 5 | 0 added comment candidates | video or attachment link / body/comment table |
