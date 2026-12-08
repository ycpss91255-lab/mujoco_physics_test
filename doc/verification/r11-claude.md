# R11 independent verification against the Isaac repos: MuJoCo physics tests

The reference for this check is the Isaac repos themselves (isaac, omniverse_web_viewer, isaac_physics_test), not the earlier parity spec. This file holds the part of the verdict about this repo plus the cross-repo summary. Evidence is in [`evidence/r11-claude/`](evidence/r11-claude/).

## Cross-repo summary (R11, Claude verifier)

Reference: `ycpss91255-lab/isaac` @ fd987abf, `omniverse_web_viewer` @ 364b39a, `isaac_physics_test` @ 30e8324.
Targets at the time of the check: gazebo @ a06b061, mujoco @ b5acbc6, gazebo_web_viewer @ 81ab61c, mujoco_web_viewer @ 5542927, gazebo_physics_test @ b0af414, mujoco_physics_test @ ec197b7.
Hosts: core.cyc-nuc-001 (Gazebo), core.cyc-nuc-002 (MuJoCo). PRESENT means I ran it on a NUC. CODE means the code exists but I only read it. False PASS is treated as worse than false FAIL.

| Area | gazebo | mujoco | Verdict |
|---|---|---|---|
| README default flow (`just docker run -t stream -d` with no override) | FAIL | FAIL | Both pin `<engine>_web_viewer:0.1.0`, which is not on GHCR. Only `0.1.0-rc1` exists. |
| README flow with `*_VIEWER_IMAGE=…:0.1.0-rc1` (run, up, browser motion, stop) | PARTIAL: run, up and stop pass. The pendulum renders, but its swing is only a few pixels in the default view. With a GPU browser: rAF 60 fps, ffprobe 60/1, mpdecimate 23 distinct fps. Software GL: 8–11 fps | PASS | MuJoCo with a GPU browser: WebSocket ~58 Hz, rAF 58 fps, 38 distinct fps by mpdecimate. Software GL gives 23 distinct fps. |
| Example scenes incl. warehouse_pushback in the browser | PARTIAL: warehouse_pushback loads (DiffDrive on /cmd_vel) but was not captured in the browser. camera_bot NOT RUN | renders, static | The MuJoCo push-back robot has no actuators. |
| Physics laws re-run (A-212, B-218, D1, planar, load) | PASS, bit-identical to the committed results | PASS, bit-identical | Recomputed from the raw series. B-218 brackets are 3.7–6.25 % below √(2μgL) and pass only on the 10 % tolerance. |
| Effect consistency with Isaac | B-218, load, D1 push: yes. A-212, D1 back-off, planar: partial. D1 lag at k=1e4: no | same | The planar item has no `/cmd_vel` input in either repo. |
| 60 fps real-time videos | #52 PASS. #45, #47, D1-viz and `record_demo.sh` FAIL | #51 PASS. #45 (2× slow motion, no label), #47 and `record_demo.sh` FAIL | |
| Process rules (sims #8+, viewers #6+, physics #11+) | 2 PRs with no issue; #11 video 7 distinct fps | 2 PRs with no issue; #11 video 3.6 distinct fps | Viewers: 3 PRs with no issue. gazebo_physics_test #53 is a roll-up from an unmerged preview. No added code comments anywhere. |

Ranked gaps across repos (fix first at the top)
1. **Publish viewer `v0.1.0` or pin `0.1.0-rc1` in both sims' `script/hooks/post/run.sh`.** Add a CI step that runs `docker manifest inspect` on the pinned tag. Also, MuJoCo leaves the stream container running when the viewer pull fails.
2. **Re-record the screen PRs that are not 60 fps** (gazebo #11, mujoco #11, viewer evidence PRs, physics #45 and #47 in both repos). Make `record_demo.sh` in both physics repos produce 60 fps and fail when ffprobe ≠ 60/1.
3. **The planar chassis does not match Isaac's capability.** Add a live ROS 2 `/cmd_vel` lane with a per-step velocity overwrite on a free body in contact with the ground.
4. **Collision approximation and fork insertion are missing in both engines** (`verify_decomp_pocket`, `verify_real_pallet_insertion`, `verify_pallet_entry_map`). This is the largest untested difference for MuJoCo, whose meshes are convex only.
5. **Give the MuJoCo warehouse_pushback robot actuators wired to `/cmd_vel`.** Isaac's OpenBase is holonomic; Gazebo's robot is diff-drive.
6. **The C-221 artic variant is never run.**
7. **Frame has no `physics_step` or `stamp_estimated`.**
8. **The viewer release is not gated on a real-producer picture.** mujoco_web_viewer's e2e uses a mock server.
9. **Isaac CI and hygiene items are missing:**
   - `script/test`, the pre-push hook and scope groups
   - GUI runtime test
   - upstream tracking bot
   - release-tree check
   - UID matrix
   - linters
   - CONTRIBUTING and the PR template
10. **Docs:**
    - "Differences from official image" table
    - "Stopping a driver" section
    - cache table
    - physics ADRs and CONTEXT glossary
    - `curl` as a host prerequisite for the MuJoCo smoke scripts


## Physics re-run: mujoco_physics_test (Claude verifier, R11)

Host `cyc-nuc-002`. Clone `ycpss91255-lab/mujoco_physics_test@ec197b7` (main). Image built from `ycpss91255-lab/mujoco@b5acbc6` with the sim README flow (`./script/checkout_identity.sh isolate && just docker build -t test`), giving `<user>/mujoco-phys-mj-sim-375c06ee4510:test` (MuJoCo 3.12.0). Each item was run with REPRODUCE.md §1 `mj_run`, with only the label changed to `owner=verify-r11-claude`.

```bash
mj_run src/script/exp_l25_sag_sweep.py --out r11out/A-212.json                 # PASS, 1.3 s
mj_run src/script/exp_l2_carry_speed_limit.py --out r11out/B-218.json          # PASS, 8.4 s
mj_run src/script/exp_l25_dynamic_interaction.py --mode push --out r11out/D1.json  # PASS, 26 s
mj_run src/script/exp_planar_drive.py --out r11out/planar-drive.json            # ImportError: attempted relative import
mj_run src/script/exp_drive_precision_load.py --out r11out/A-212-load.json      # ImportError: attempted relative import
python -m src.script.exp_planar_drive --out r11out/planar-drive.json            # PASS (form used in PR #47)
python -m src.script.exp_drive_precision_load --out r11out/A-212-load.json      # PASS (form used in PR #45)
```

All five fresh `measurements` blocks were bit-identical to the committed results. For time series I called `common.drive_runs._hold` (A-212) and `common.interaction.trial` (D1) directly.

### Results vs Isaac

Isaac files are under `isaac_physics_test@30e8324/test/.reval-6.2.0/`. MuJoCo's D1 cube has 0.2 N·s/m damping, so its back-off prediction is (μmg + c·v)/k.

| Item | Isaac 6.2.0 (file · field) | MuJoCo (re-run) | Law prediction | My verdict | Effect consistent with Isaac? |
|---|---|---|---|---|---|
| A-212 droop k=5e3 … 1e6 | 19.43 / 9.63 / 0.856 / 0.118 / 0.0379 mm (`A-212-sag.json` · `points[].droop_mm`) | 19.620 / 9.810 / 0.9810 / 0.19620 / 0.09810 mm, slope −1.000 | mg/k | PASS | PARTIAL. Agrees at low k; Isaac undershoots 61 % at 1e6, MuJoCo does not. |
| A-212 damping control | spread 0.072 mm (`damping_control`) | spread 1.2e-12 mm | 0 | PASS | NO (Isaac artifact) |
| B-218 μ=0.2 | 1.8 / 2.4 m/s (`threshold_by_friction.mu_0.2`) | carried 1.922, fails 1.974 m/s | 2.078 m/s | PASS (monotone; bracket 6.25 % below v_c and excludes it; slip lag within 1.8 %) | YES (inside Isaac's bracket) |
| B-218 μ=0.5 | 3.0 / 3.6 m/s | 3.039 / 3.121 m/s | 3.285 m/s | PASS (6.25 % below; lag within 1.0 %) | YES |
| B-218 μ=1.0 | 3.6 / 4.5 m/s | 4.065 / 4.181 m/s (tip, pitch 45.5° at footprint loss) | 4.646 m/s (slide law n/a) | PASS (tip regime) | YES (inside Isaac's bracket) |
| B-218 teleport | no-drag per `drive_api` | supported excursion ≤ 9e-11 m; final −0.004 … −0.037 m | 0 | PASS | YES |
| D1 unloaded lag k=1e4…1e7 | 3.887 / 2.398 / 0.800 / 0.253 mm (`D1-l25-push.json` · `control_following_lag_mm`) | 8.000 / 2.530 / 0.800 / 0.253 mm | 2v√(m/k) | PASS | YES for k ≥ 1e5; NO at 1e4 (Isaac coarse-step artifact) |
| D1 contact back-off | 0 / 0.128 / 0.0151 / 0 mm (`contact_reaction_mm`) | 0.5456 / 0.05309 / 0.005245 / 0.000607 mm, slope −0.987 | 0.4985 / 0.04985 / 0.004985 / 0.000499 mm | PASS with caveat: +9.5 / +6.5 / +5.2 / **+21.8 %**. The per-step signal is noise-dominated at k ≥ 1e6 (see time series). The mean passes only through the repository's absolute 0.0002 mm allowance. | PARTIAL (same as Gazebo) |
| D1 cube pushed | ≈1.20 m | 1.209 / 1.214 / 1.215 / 1.217 m | ≈1.2 m | PASS | YES |
| Load precision (#184) | 0.9924 / 19.721 mm (`184-precision-load.json` · `points[].error_mm`) | 0.99081 / 19.8162 mm, contact force 98.100 N | 0.99081 / 19.8162 mm | PASS | YES. No payload-gap metric to compare with Isaac's −0.42 / −0.56 mm. |
| Planar chassis | no numeric record; velocity overwrite from `/cmd_vel` | Velocity overwrite (`data.qvel[:] = (vx, vy, wz)`) on x/y/yaw joints. Straight 2.000 m; arc final (0.91519, 1.41235) vs analytic (0.90930, 1.41615), error 7.01 mm (one Euler step, inside the 1 cm band) | analytic | PASS | PARTIAL. The mechanism matches Isaac's planar_move-style overwrite, but there is no ROS 2 `/cmd_vel` input. |

![A-212 droop vs k](evidence/r11-claude/A-212-droop-vs-k.png)
![A-212 time series](evidence/r11-claude/A-212-timeseries.png)
![B-218 slip vs speed](evidence/r11-claude/B-218-lag-vs-speed.png)
![D1 lag and back-off vs k](evidence/r11-claude/D1-vs-k.png)
![D1 back-off time series](evidence/r11-claude/D1-timeseries.png)
![Load precision time series](evidence/r11-claude/A-212-load-timeseries.png)
![Planar drive](evidence/r11-claude/planar-drive.png)

### Video checks

| Clip | avg_frame_rate | frames / duration | distinct | Real time? | Verdict |
|---|---|---|---|---|---|
| PR #51 A-212 | 60/1 | 54 / 0.9 s | 54 | yes, but only 0.9 s of the k = 5,000 case (other 4 stiffnesses not shown) | PASS (fps), coverage thin |
| PR #51 B-218 | 60/1 | 369 / 6.15 s | 369 | yes ([tile](evidence/r11-claude/video-B218-tile.png)) | PASS |
| PR #51 D1 | 60/1 | 420 / 7.0 s | 420 | yes ([tile](evidence/r11-claude/video-D1-realtime-tile.png)) | PASS |
| PR #51 D1-viz | 60/1 | 300 / 5.0 s | 300 | n/a | PASS |
| PR #45 load precision | **20/1** | 240 / 12.0 s | 240 | **no: 2× slow motion without a label.** The overlay advances 0.5 s per video second ([tile](evidence/r11-claude/video-pr45-load-halfspeed-tile.png)) | FAIL |
| PR #47 planar | **20/1** | 160 / 8.0 s | 160 | yes (x advances 0.5 m per second at 0.5 m/s) | FAIL (not 60 fps) |
| `script/ci/record_demo.sh D1` (re-run by me), which REPRODUCE §3 says the PR attaches | **8/1** | 32 / 4.0 s | 32 | no | FAIL |
| committed `test/results/artifacts/D1-viz.mp4` / `B-218.mp4` | **8/1** / **25/1** | 32 / 4 s; 500 / 20 s | 32 / 500 | no / unknown | FAIL |

### Gaps and fixes (most severe first)

1. **The documented demo recorder makes 8 fps video.** `script/ci/record_demo.sh D1` (REPRODUCE §3) still writes 32 frames at 8 fps, and the committed `D1-viz.mp4` (8 fps) and `B-218.mp4` (25 fps) are linked as evidence. Fix: route `record_demo.sh` through `tools/record_law_videos.py` (60 Hz), replace or delete the stale artifacts, and assert ffprobe 60/1 in the script.
2. **PR #45's load clip is 20 fps and 2× slow motion with no on-screen label.** PR #47's planar clip is 20 fps. Fix: re-record both at 60 fps real time and attach the ffprobe and mpdecimate table.
3. **The README/REPRODUCE invocation fails for the two newest items.** `exp_planar_drive.py` and `exp_drive_precision_load.py` use relative imports, so `mj_run src/script/<file>.py` raises ImportError, and neither item is in the REPRODUCE table. Fix: switch to absolute imports like the other drivers (or document `-m src.script.…`), add both rows to REPRODUCE §2, and add a test that runs each driver by path.
4. **D1 back-off at k ≥ 1e6 is noise-dominated per step (+22 % at 1e7).** It passes only via an absolute allowance. Fix: report the contact-force RMS next to the mean back-off, or tighten solref/solimp on the pusher so the steady contact force is smooth. Do not count it as an exact 1/k match.
5. **A-212 is effect-inconsistent with Isaac at high k** (Isaac −61 % plus damping dependence). Keep it explicitly as a difference.
6. **Planar has no `/cmd_vel` interface; load precision has no payload-gap metric.** Fix as for Gazebo: a ROS 2 `/cmd_vel` subscriber lane, and payload z minus platform top.


# Inventory: isaac_physics_test -> gazebo_physics_test, mujoco_physics_test (static read)

Reference: `isaac_physics_test` @ 30e8324. Targets:

- `gazebo_physics_test` @ b0af414: Harmonic, DART default, bullet-featherstone lane, gz-sim system plugin probe
- `mujoco_physics_test` @ ec197b7: mujoco 3.12

Status codes are as in inventory-sim.md: CODE means the code exists but I did not run it. "Ref" means the target holds a copy of the Isaac JSON under `test/isaac_ref/`.

## 1. Scripts (`src/script/`)

| Isaac file | What it is | gazebo_physics_test | mujoco_physics_test |
|---|---|---|---|
| exp_l25_sag_sweep.py | A-212 sag = mg/k sweep | CODE `exp_l25_sag_sweep.py`, `results/A-212.json`, ref | CODE (same names) |
| exp_multijoint_sag.py | A-227 additive 3-link sag | CODE, ref | CODE, ref |
| exp_traj_tracking.py | A-216 sine-tracking RMS ~1/k | CODE, ref | CODE, ref |
| exp_drive_limits.py | A-219 effort cap + hard position limit | CODE, ref | CODE, ref |
| exp_revolute_gain_scaling.py | A-189 deg->rad gain applied once | CODE, ref. The law is USD-specific; the target tests the analogue | CODE, ref |
| exp_l2_kinematic_substitution.py | B-215 kinematic hold | CODE, ref | CODE, ref |
| exp_l2_carry_speed_limit.py | B-218 friction carry per-tick limit, launch, teleport carries nothing | CODE, ref | CODE, ref |
| exp_l2_push_dynamic.py | B-220 kinematic pushes dynamic one-way | CODE, plus `common/b220_teleport.py` and `B-220-teleport.json` | CODE |
| exp_l2_loop_joint_boundary.py | C-221 rigid seam give + `artic` variant (SIGSEGV on 6.0.1, catchable on 6.2.0) | PARTIAL: `weld` seam only. The **artic variant is not exercised**; it is mentioned only in laws.py | PARTIAL: equality-weld only. `C-221-artic.json` ref is pinned but no artic run |
| exp_l2_base_carries_arm.py | C-229 negative result (hierarchy does not carry a floating articulation) | CODE, ref incl. `C-229-hierarchy-6.0.1.json` | CODE, ref `C-229-usd-child-6.0.1.json` |
| exp_l25_dynamic_interaction.py (`push`, `carry`, `viz`) | D1, D2, D1 viz | CODE (all 3 modes -> D1/D2/D1-viz results) | CODE |
| exp_visual_metric_acceptance.py | #209 rendered frame non-black + pose and bbox contract | CODE `results/209.json` | CODE |
| exp_modela_usd_stability.py | #94 Model A forklift 6 kinematic cubes | CODE `exp_modela_stability.py` | CODE |
| exp_drive_precision_load.py | #184 L3/L2.5 precision under external contact load | CODE `results/A-212-load.json` (k = 1e5, 5e3 at dt 1e-4) | CODE `A-212-load.json` |
| exp_sag_livestream.py | A-212 scene watched live over WebRTC | CODE `exp_sag_livestream.py` + `doc/experiments/SAG_LIVESTREAM.md` | CODE + `scenes/a212_livestream.xml` |
| cmd_vel_planar_move.py / cmd_vel_planar_standalone.py | Chassis SE(2) slide: per-step base velocity override from live ROS `/cmd_vel` (ADR-0001/0002) | **PARTIAL**: `exp_planar_drive.py` integrates a fixed twist profile through a prismatic-prismatic-revolute servo chain with gravity off. **No `/cmd_vel` subscription, no live teleop, no contact with ground or obstacles** | **PARTIAL**: same idea (slide-slide-hinge). No `/cmd_vel` |
| cmd_vel_planar_standalone_l2.py | L2 kinematic SE(2): integrate cmd_vel into pose, `set_world_pose` | PARTIAL (servo-chain pose tracking only) | PARTIAL |
| move_openbase_planar.py / move_openbase_planar_standalone.py | Fixed CMD_VX/VY/WZ velocity override on a dynamic base with collision | PARTIAL (no dynamic-body velocity-override variant; no ground contact) | PARTIAL |
| velocity_test.py | OpenBase rim joints in velocity drive (Model B wheel dynamics) | MISSING. `probe_velocity_semantics.py` (P0) probes joint velocity semantics, not wheeled locomotion | MISSING (same P0) |
| poc59_articulation_bypass_wip.py | PoC: velocity bypass on a full mecanum articulation | N/A-acc (WIP, PhysX dynamic_control specific) | N/A-acc |
| forklift_blocky_driver_wip.py | WIP Model A-hybrid forklift driver | N/A-acc (WIP fixture; #94 covers Model A stability) | N/A-acc |
| repro_artic_kinematic_loopjoint_sigsegv.py | PhysX crash reproducer | N/A-acc only if the **artic-variant law** (floating articulation welded to kinematic anchor) is run. Currently it is not, so the C-221 artic row is MISSING | same |
| diag_graph_bridge.py / diag_usd_loop.py / diagnose_inkit.py | Isaac crash bisection and in-kit diagnostics | N/A-acc (Kit/OmniGraph-specific debugging) | N/A-acc |
| sim_version.py | Records engine version in results | CODE `common/engine_version.py` | CODE |
| standalone_common.py / viz_render.py | Shared helpers, RTX render + MP4 | CODE `common/*`, `common/visual.py`, `record_law_videos.py` | CODE `common/render.py`, `tools/record_law_videos.py` |

## 2. Scene

| Isaac | gazebo_physics_test | mujoco_physics_test |
|---|---|---|
| `src/scene/warehouse_pushback.yaml`: openbase (holonomic) + push-back fixture + 3 pallets (variant color) + sensor list | MISSING in the physics repo. It lives in the sim repo (`gazebo/example/warehouse_pushback.yaml`) with a **diff-drive** robot on `/cmd_vel`, not holonomic; acceptable as a sim example | MISSING in the physics repo. The sim repo (`mujoco/example/warehouse_pushback.yaml`) robot is a **passive freejoint body with no actuators**, so it cannot be driven by `/cmd_vel` |

## 3. Tests and verification scripts (`test/`)

| Isaac | What | gazebo | mujoco |
|---|---|---|---|
| integration/test_openbase_l2_smoke.py | kinematic target writable on an articulation | PARTIAL `test/integration/test_l2_gazebo.py` | MISSING (no integration dir; unit only) |
| integration/test_openbase_l2_stability.py | 4-item L2 pose stability (tracking, z-drift, NaN, multi-target) | PARTIAL (B-215 + #94 cover pieces) | PARTIAL (same) |
| verify_collision_import.py / verify_import_fidelity.py / verify_urdf_mesh_collision_path.py | URDF->USD importer fidelity (collision boxes, inertia, mesh approx) | N/A-acc: asset conversion is a separate layer by decision | N/A-acc |
| verify_decomp_pocket.py | Convex decomposition keeps a functional pocket (probe enters slot) | **MISSING**, N/A rejected: an engine-side collision behaviour | **MISSING**, N/A rejected: MuJoCo makes every mesh convex, so this is the most relevant engine difference and is untested |
| verify_pallet_entry_map.py / verify_real_pallet_insertion.py / verify_real_asset_collision.py | Fork tunnel raycast map; fork insertion depth vs collider approximation on a real pallet | **MISSING** (N/A rejected: core forklift contact use case) | **MISSING** (same) |
| gen_review_pdf.py | Consolidated review document (table per experiment, JSON sha256, command) | PARTIAL: `doc/COMPARISON.md` + `doc/experiments/charts/*.md` (no per-item sha/command page) | PARTIAL (same) |
| unit/pytest/test_render_settings.py (listed in README; absent from tree) | — | n/a | n/a |
| Result data: `.prove-*`, `.reval-6.2.0/*`, `.l2-*`, `.l25-*`, `.sag-*`, `.drive-*` | Isaac numbers | CODE copies in `test/isaac_ref/` (17 files + SHA) | CODE (18 files + SHA) |
| `.o3dyn-pockets`, `.pallet-entry-map*`, `.verify-*`, `.proto/*`, `.sag-live-*`, `.revolute-gain-scaling` | collision/import/proto data | MISSING (follows from the missing verify scripts) | MISSING |

## 4. Docs

| Isaac | gazebo | mujoco |
|---|---|---|
| README (+zh-TW/zh-CN/ja), repo structure, running experiments | CODE | CODE |
| `SOURCE.md` (provenance) | PARTIAL (`test/isaac_ref/SHA`) | PARTIAL |
| `doc/experiments/REPRODUCE.md` §1 env spin-up, §2 table, D-region conclusion, §3 visual confirm D1 | CODE (per-item sections + Isaac-matched lane) | CODE |
| ADRs 0001 SE(2) slide, 0002 cmd_vel teleop, 0003 two-track, 0004 Model A-hybrid, 0006 per-sensor yaml, 0008 L2/L3 vocabulary, 0010 devkit, 0021 physics levels on articulations | **MISSING** (no ADR dir; vocabulary used implicitly in laws.py) | **MISSING** |
| `src/doc/CONTEXT.md` (glossary: Model A/B, L2/L2.5/L3) | MISSING | MISSING |
| Target additions | `doc/COMPARISON.md`, charts per item, `VIDEOS.md`, Isaac-matched lanes (explicit-pd / native-spring), physics probe plugin | same, minus the plugin |

## 5. CI

| Isaac | gazebo | mujoco |
|---|---|---|
| py-compile + ci-rollup | CODE + unit (laws sha256 check) + plugin-build + commit-attribution | CODE + unit + commit-attribution |
| (no experiment run in CI) | no experiment run in CI | no experiment run in CI |

## Ranked gaps (physics)

1. **The planar chassis is not the Isaac capability.** Isaac drives OpenBase from live ROS `/cmd_vel`, as a per-step velocity override on a dynamic body with contact and as an L2 kinematic pose integration. Both targets only servo a gravity-free P-P-R joint chain along a scripted twist.
   Fix: add `exp_planar_cmd_vel.py` per engine with two lanes. (a) velocity override on a free dynamic base resting on the ground (gz `VelocityControl`/`PlanarMove`-style system; mujoco `qvel` write each step). (b) kinematic pose integration. Subscribe `/cmd_vel` through the sim repo's ROS bridge. Record tracking error vs integrated twist, plus z-drift while in contact.
2. **No collision-approximation and fork-insertion experiments.** These are `verify_decomp_pocket`, `verify_real_pallet_insertion` and `verify_pallet_entry_map`. For MuJoCo (convex-only meshes) this is the largest uncharacterised difference from Isaac.
   Fix: port with a primitive U-channel and pallet mesh. Report probe entry depth for hull vs decomposition (gz: mesh collider in DART/bullet; mj: convex hull vs multi-geom decomposition).
3. **The C-221 artic variant is not run.** Fix: build a floating multibody welded to a kinematic anchor in each engine and record whether it crashes, raises, or reports give.
4. **No `warehouse_pushback` physics scene.** The MuJoCo sim example robot has no actuators. Fix: give the mujoco robot wheel or planar actuators wired to `/cmd_vel`, and add a pushback-contact experiment (robot pushes pallets into the fixture).
5. **ADRs and CONTEXT glossary missing.** Fix: port ADR-0001/0002/0003/0004/0008/0021 as engine-specific notes (what L2/L2.5/L3 map to: gz kinematic link / joint servo; mj mocap / position actuator).
6. **Model B wheel dynamics (`velocity_test.py`) missing.** Fix: a velocity-driven wheel joint experiment (rim speed vs commanded, slip).
7. **mujoco has no integration tests.** Fix: add an integration test that runs one experiment end to end in the sim container in CI.
8. **No experiment runs in CI** for any of the three repos. Fix: run at least A-212 and B-215 in CI (cheap) to catch regressions in results.


## Process rules on recent PRs (step 4)

Range: sims #8 onward, viewers #6 onward, physics #11 onward (all states). Sources: `gh pr list --json closingIssuesReferences,body`, `gh api pulls/N/commits`, `gh pr diff` filtered for added comment lines in code files (md/json/yaml/sdf/xml/evidence excluded, shebang/SPDX excluded). Videos downloaded from the PR bodies and checked on cyc-nuc-001 with `ffprobe` (`avg_frame_rate`) and `ffmpeg -vf mpdecimate` (default thresholds).

| Repo | PR | Linked issue | Commits | Added code comments | Video on PR | 60 fps proof | Tables + charts | Verdict |
|---|---|---|---:|---:|---|---|---|---|
| gazebo | #8 archive verification | none | 1 | 0 | n/a (docs) | n/a | n/a | FAIL: no issue |
| gazebo | #9 verify viewer RC1 | none | 2 | 0 | yes | none | n/a | FAIL: no issue |
| gazebo | #11 warehouse push-back | #10 | 2 | 0 | yes | **no**: measured 25/1, 84 distinct frames in 12.0 s = **7.0 distinct fps** | n/a | FAIL: video not 60 fps |
| gazebo | #13 viewer fps probe | #12 | 6 | 0 | yes | 60/1, 502 distinct / 10 s = 50.2 fps (PR reports the same) | yes | PASS |
| mujoco | #8 archive verification | none | 1 | 0 | n/a (docs) | n/a | n/a | FAIL: no issue |
| mujoco | #9 verify viewer RC1 | none | 2 | 0 | yes | none | n/a | FAIL: no issue |
| mujoco | #11 warehouse push-back | #10 | 4 | 0 | yes | **no**: measured 24/1, 46 distinct frames in 12.75 s = **3.6 distinct fps** | n/a | FAIL: video not 60 fps |
| mujoco | #13 viewer fps probe | #12 | 6 | 0 | yes (2 clips) | 60/1; 46.6 distinct fps default (clip 1), lossless clip 3.1 default / 57.2 zero-threshold (explained in PR) | yes | PASS |
| gazebo_web_viewer | #6 license | none | 1 | 0 | n/a (license) | n/a | n/a | FAIL: no issue |
| gazebo_web_viewer | #7 verification evidence | none | 1 | 0 | yes | **no**: 24/1, 36 distinct / 9.96 s = 3.6 fps | n/a | FAIL: no issue, video not 60 fps |
| mujoco_web_viewer | #6 verification archive | none | 1 | 0 | yes | **no**: 24/1, 61 distinct / 9.96 s = 6.1 fps | n/a | FAIL: no issue, video not 60 fps |
| gazebo_physics_test | #11..#43 (17 per-item doc PRs) | each one | 1-2 | 0 | yes (pre-R10 clips) | none in body | table + charts yes | PARTIAL: clips predate the 60 fps rule, superseded by #52 |
| gazebo_physics_test | #45 load precision | #44 | 4 | 0 | yes | none in body | yes | PARTIAL: no fps proof |
| gazebo_physics_test | #47 planar chassis | #46 | 4 | 0 | yes | none in body | yes | PARTIAL: no fps proof |
| gazebo_physics_test | #49 A-212 live viewer | #48 | 2 | 0 | yes (12 s) | none in body | chart yes | PARTIAL: no fps proof |
| gazebo_physics_test | #52 60 fps law clips | #51 | 7 | 0 | yes | yes | yes | PASS |
| gazebo_physics_test | #53 "sync COMMISON roll-up" | #50 | 1 | 0 | none | none | **no table/chart in body** | FAIL: roll-up rewrite (+1167/-1203) outside a milestone PR, body says the comparison was synced from an unmerged MuJoCo merge preview ("final comparison pending"), typo in title |
| mujoco_physics_test | #11..#43 (17 per-item doc PRs) | each one | 1-2 | 0 | yes (pre-R10 clips) | none in body | yes | PARTIAL: superseded by #51 |
| mujoco_physics_test | #45 load precision | #44 | 5 | 0 | yes | none in body | yes | PARTIAL: no fps proof |
| mujoco_physics_test | #47 planar chassis | #46 | 5 | 0 | yes | none in body | yes | PARTIAL: no fps proof |
| mujoco_physics_test | #49 A-212 stream | #48 | 2 | 0 | yes | none in body | yes | PARTIAL: no fps proof |
| mujoco_physics_test | #51 60 fps law clips | #50 | 5 | 0 | yes | yes | yes | PASS |

Findings
- No PR in range added code comments; commits are small, test-first (`test:` then `feat:`/`fix:`), with TDD logs in the bodies.
- 7 PRs have no linked issue (gazebo #8 #9, mujoco #8 #9, gazebo_web_viewer #6 #7, mujoco_web_viewer #6).
- The screen-related warehouse push-back PRs (gazebo #11, mujoco #11) and the viewer evidence PRs carry 24-25 fps clips with 3.6-7 distinct frames/s. They break the 60 fps real-time rule and should be re-recorded with the #13 probe method.
- gazebo_physics_test #53 is a 1-commit roll-up rewrite of the comparison, copied from an unmerged MuJoCo merge preview, with no table or chart in the body: it violates "only milestone PRs aggregate" and "physics PRs carry tables + charts".


## Evidence


Other files: 
