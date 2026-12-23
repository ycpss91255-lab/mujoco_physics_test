# R14 independent verification of the rc2 candidate: mujoco_physics_test

Independent Claude verification of the rc2 candidate against the Isaac repos themselves (isaac, omniverse_web_viewer, isaac_physics_test). This file holds the part of the verdict about this repo plus the cross-repo summary. Evidence: [`evidence/r14-claude/`](evidence/r14-claude/).

**MuJoCo main re-read as of `d466391`**. The R14 results below retain their original pins. Later findings use this cutoff.

## mujoco_physics_test (8ccfb92, core.cyc-nuc-002)

Re-run in the stream-stage image built from mujoco main 334778f. Of the seven results with baselines at `8ccfb92`, six have identical measurement blocks. C-221-artic differs in 16 values by at most 1.08 × 10⁻¹⁹, within [cmp.py](evidence/r14-claude/cmp.py) tolerance. All seven match on checks and verdicts. The files differ in `timestamp_utc`, `image` and `git_sha`. The direct planar re-run also adds `params.command_source="direct"`. The separate ROS trace had no baseline at that revision. In the seven archived result JSONs with a non-null `image`, the tag from `phys.sh` and `phys2.sh` was neutralised after the run to `local/mujoco-r14:stream`.

| Item | R14 verdict |
|---|---|
| A-212 | PASS, sag = mg/k, log slope −1.0000 (Isaac −1.156) |
| B-218 | PASS; μ=0.2 bracket 1.922–1.974 m/s vs 2.078, μ=0.5 3.039–3.121 vs 3.285 (5–7.5 % low, passes on the 10 % rule); μ=1 tipping regime |
| D1 | PASS 42/42 at `8ccfb92` with lags 8 / 2.53 / 0.8 / 0.253 mm. On main, two back-off laws fail under #119 (gap 25). |
| A-212-load | PASS |
| C-221 / C-221-artic (#64) | PASS; follow ratio 1.000, seam give 0.65 mm (Isaac ERROR) |
| planar ROS lane (#65) | PASS, `command_source=/cmd_vel` |
| entry points (#61) | FIXED: file-path and `-m` invocations work |

| Clip | ffprobe | `mpdecimate=hi=0:lo=0:frac=0` kept | exact distinct |
|---|---|---:|---:|
| load.mp4 | 768×432, 60/1, 6.000 s, 360 | 360 | 360 |
| planar.mp4 | 60/1, 8.000 s, 480 | 480 | 480 |
| demo-D1.mp4 (`record_demo.sh D1`) | 60/1, 5.000 s, 300 | 300 | 300 |
| demo-B218.mp4 (`record_demo.sh B-218`) | 60/1, 6.150 s, 369 | 369 | 369 |

Clips are rendered at one frame per 1/60 s of simulated time; the HUD text changes every frame, so every frame is distinct by construction.

[Decoded frame hashes](evidence/r14-claude/frame-md5.csv) cover all four archived clips. Default `mpdecimate` retained 479 planar frames. The zero thresholds retain all 480.

### Findings at 8ccfb92 and subsequent fixes

1. REPRODUCE §3 video commands fail as written: `mj_run -m … --video` stops with `ModuleNotFoundError: imageio_ffmpeg` (`load-m.log`). They work in a venv with Pillow and imageio-ffmpeg.
2. Planar `/cmd_vel` is PARTIAL against Isaac: `src/script/common/planar_ros.py` publishes and subscribes in the same process (one message per segment), then overwrites velocity on a three-joint chain whose floor has collisions off (`contype=0`), so straight-line error is 0 by construction. Isaac's `cmd_vel_planar_standalone_l2.py` subscribes to an external 10 Hz publisher. OpenBase ROS Twist #128 (`e49ea40`) remains PARTIAL with gravity off, no ground contact and one in-process relay.
3. D1 pairing **FIXED** by #173 (`21cf32e`). Isaac coverage is **PARTIAL** because four MuJoCo cells still say `missing` without a reason.
4. **FIXED** by [#110](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/110) (`4a2050c`). The user-prefixed image tag at `8ccfb92` was replaced by a neutral `local/` tag in [REPRODUCE.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/f4d99b9/doc/experiments/REPRODUCE.md#L13).
5. **FIXED** for #64 by [#117](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/117) (`2ccfa85`, closes #108). The C-221-artic video has ffprobe proof at 60 fps and `mpdecimate=hi=0:lo=0:frac=0` retained 1,320/1,320 frames.
6. Open at `8ccfb92`, the A-212 time series was **FIXED** by [#123](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/123) (`3310170`). At `d466391`, all five [A-212 points](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/d466391/test/results/A-212.json) have `time_series` and none of the eight [D1 points](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/d466391/test/results/D1.json) do. The D1 time series is **STILL OPEN**.

![A-212 sag vs stiffness with law and Isaac; planar ROS lane trajectories](evidence/r14-claude/physics-rerun.png)

![record_demo D1 frame at 2.5 s](evidence/r14-claude/demo-D1-frame.png)

Chart script: [`mjchart.py`](evidence/r14-claude/mjchart.py). Videos: [`demo-D1.mp4`](evidence/r14-claude/demo-D1.mp4), [`demo-B218.mp4`](evidence/r14-claude/demo-B218.mp4), [`load.mp4`](evidence/r14-claude/load.mp4), [`planar.mp4`](evidence/r14-claude/planar.mp4). Data: [`video-fps.txt`](evidence/r14-claude/video-fps.txt), [`A-212.json`](evidence/r14-claude/A-212.json), [`B-218.json`](evidence/r14-claude/B-218.json), [`D1.json`](evidence/r14-claude/D1.json), [`C-221-artic.json`](evidence/r14-claude/C-221-artic.json), [`planar-ros.json`](evidence/r14-claude/planar-ros.json), [`load-m.log`](evidence/r14-claude/load-m.log).

## Cross-repo summary (R14, Claude verifier)

Reference: `isaac` @ fd987ab, `omniverse_web_viewer` @ 364b39a, `isaac_physics_test` @ 9c08bed (main, includes the shared difference record).
Targets (main at the time of the check): gazebo @ f7f9055, mujoco @ 334778f, gazebo_web_viewer @ 1d594ee (= tag `v0.1.0-rc2`), mujoco_web_viewer @ 2d1aee5 (= tag `v0.1.0-rc2`), gazebo_physics_test @ f2b1f7c, mujoco_physics_test @ 8ccfb92.
Hosts: core.cyc-nuc-001 (Gazebo), core.cyc-nuc-002 (MuJoCo). Browser: Playwright Chromium, headed on Xvfb, hardware WebGL through `/dev/dri` (plus a SwiftShader lane on MuJoCo). PRESENT/FIXED means I ran it on a NUC unless marked "source read". False PASS is treated as worse than false FAIL.

| Area | gazebo | mujoco | Verdict |
|---|---|---|---|
| Default flow, no viewer override (rc2 removed first, real pull) | PASS: digest `sha256:705cca7a…` (label rev 1d594ee) | PASS: digest `sha256:46232ddd…` (label rev 2d1aee5) | `just docker run -t stream -d`, up, browser motion, warehouse_pushback driven by `/cmd_vel`, `just docker stop` leaves nothing |
| Viewer pull failure | FIXED: rc 1, both images named, no container left | FIXED: rc 1, stream stopped (Exited 143); the stopped container stays until `just docker stop` | |
| Pendulum framing | FIXED: swing clearly visible | FIXED | |
| warehouse_pushback driven by `/cmd_vel` | FIXED: robot y −1.150 → −0.080 m, pallet_0 +0.140 m | FIXED: robot 2.847 m, floor pallet x 1.45 → 3.425 m; requires `MJ_IO_PLUGIN=mjviz.ros:setup_ros`, documented only in `example/README.md` | |
| Physics re-run (A-212, B-218, D1, load, planar `/cmd_vel`, C-221 artic) | PASS, measurement blocks bit-identical to committed | PASS, six exact measurement matches and C-221-artic within tolerance | B-218 carried/failed brackets sit below √(2μgL) = 2.078 / 3.285 m/s: Gazebo [1.974, 2.026] and [3.039, 3.121] (2.5–7.5 % low), MuJoCo [1.922, 1.974] and [3.039, 3.121] (5–7.5 % low); both pass only on the 10 % tolerance |
| `record_demo` 60 fps | FIXED: 60/1, every frame distinct | FIXED; REPRODUCE §3 `--video` commands fail without `imageio_ffmpeg` in the image | |
| Low distinct-fps clips | static/slow scene + mpdecimate threshold, **not dropped frames** | same, with hardware WebGL; **SwiftShader does drop frames** (31–42 rAF/s vs 58 states/s) | see "Low distinct-frame clips" below |
| SIM_DIFFERENCES.md | byte-identical in all three repos (sha256 `e61300ee…`), 101 pinned links resolve | | Re-read below confirms planar PASS and required sync. D1 pairing FIXED by #173. Coverage PARTIAL with four unexplained MuJoCo omissions. |
| Process (36 PRs since R11) | all linked to an issue, noreply author/committer, 0 added code comments | same | FIXED for #64 by #117 (C-221-artic, 60 fps, 1,320/1,320 retained) |

### Low distinct-frame clips: verdict with source-level evidence

Method (both engines): a Playwright init script runs before page scripts, forces `preserveDrawingBuffer`, hashes a downsampled canvas readback inside every `requestAnimationFrame` callback and logs rAF timestamps; it wraps `WebSocket` and counts messages whose pose/qpos payload changed (Gazebo: protobuf header removed before hashing). In parallel x11grab records lossless 60 fps; exact per-frame `framemd5` and `mpdecimate` are binned per window.

Gazebo warehouse_pushback, README drive (live, rc2):

| Window | rAF/s | WS msgs/s | pose changes/s | distinct canvas/s | lossless changed/s | mpdecimate/s |
|---|---:|---:|---:|---:|---:|---:|
| idle before command | 60 | 54 | 0 | 0 | 0 | 0–2 |
| driving | 54–62 | 44–56 | 40–54 | 34–52 | 40–54 | 28–46 |
| pushing pallets | 60 | 48–58 | 44–56 | 0–8 (half-res) | 24–46 | 0 |
| idle after zero Twist | 60 | ~54 | 0 | 0 | 0 | 0 |
| whole clip | 59.6 | 53.4 | 24.1 | 8.9 | 19.1 | 6.1 |

MuJoCo warehouse_pushback, hardware WebGL:

| Window | rAF/s | WS msgs/s | distinct canvas/s | lossless distinct/s | mpdecimate/s |
|---|---:|---:|---:|---:|---:|
| idle start | 59.9 | 58.3 | 0.0 | 0.7 | 0.4 |
| driving | 60.0 | 58.4 | 58.0 | 58.2 | 43.8 |
| idle end | 59.9 | 58.5 | 0.4 | 0.0 | 0.0 |
| whole clip | 59.9 | 58.4 | 18.0 | 18.0 | 13.5 |

- **warehouse_pushback, Gazebo 11.0 and MuJoCo 17.3 distinct/s: static scene, not dropped frames.** The published clips binned per 0.5–1 s show 0 before the command, 34–60 while driving and 0 after the stop (gazebo #32: 0 for 2 s, 12/60/56/56/34, then 0 for 5.5 s; mujoco #33 per second 1, 0, 18, 36, 36, 37, 18). In the live runs the canvas changes at the source state rate whenever the state changes. In Gazebo the pallet push itself is a few pixels at the default camera distance, so `mpdecimate` drops it (0/s) while exact hashes still change 24–46/s.
- **Viewer release-gate clips (gazebo_web_viewer #14 40.7/s, mujoco_web_viewer #12 16.2/s): mpdecimate threshold artifact on a small or decaying pendulum swing.** Live with the same rc2 images: Gazebo 56.8 distinct canvas renders/s (WS 58.3/s, rAF 60.0/s, lossless 55.2/s); MuJoCo canvas changes 57–58/s throughout while the mean per-pixel change falls from 0.214 to 0.027 and mpdecimate falls from 45.4 to 11.4/s. All 360 frames of the mujoco #12 clip are exactly distinct.
- The renderer ceiling is the WebSocket state rate (about 54–58/s), not 60.
- **Dropped frames do occur with software WebGL**: MuJoCo with SwiftShader managed 42 rAF/s without the probe (31–36 with it) against 58 states/s. The mujoco #33 evidence was recorded on llvmpipe.
- Physics law clips: every frame is distinct because the on-screen telemetry text changes every frame, so the distinct-frame metric cannot detect a frozen scene there. Measure on a crop without the HUD.

### SIM_DIFFERENCES.md (shared record) state

**Original R14 snapshot at `8ccfb92`**

- Merged in all three repos (gazebo_physics_test #69–#71, mujoco_physics_test #69–#71, isaac_physics_test #43–#45); byte-identical (sha256 `e61300eeef218fc3bd5a86b9794550424b4a6231b6dbe66706d8b3a82c3d31e2`); README and COMPARISON link the three copies; all 101 pinned evidence links resolve; `tools/check_sim_differences.py` passes in all three.
- At R14, index pairing mixed Gazebo’s interleaved lanes with MuJoCo’s grouped lanes. For example, `control_lag_1` paired Gazebo 10 kN/m FF with MuJoCo 100 kN/m noFF.
- The original record omitted several Isaac experiments. The later coverage table and Model A section are assessed below.

**Cross-repo re-read (gazebo_physics_test cea6e90, mujoco_physics_test a5496fa, isaac_physics_test 64f540e):** the record was updated while this verification ran (R15B/R16 PRs). The three copies are again byte-identical (sha256 `78710a2711e26beede43737d8f944bf86d17eb7c03fbf01c9c0cadc9350789a3`); `sim-differences-sync` is now in `ci-rollup` `needs` in all three repos (enforced); the `planar-cmd-vel` row now carries MuJoCo PASS from a MuJoCo ROS trace (e2b94c3). The MuJoCo copy at `f4d99b9` still has this hash and its CI workflow still requires sync.

**MuJoCo [shared record at d466391](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/d466391/doc/SIM_DIFFERENCES.md)** after #176 (`d2b351d`) has SHA-256 `6fb7c45ab69419492cdde4a95812941a04ce652f305eb584875c832ff2fdc02f`. The CI rollup still requires sync.

- **FIXED** by #173 (`21cf32e`, merged as `60821ec`). All 24 D1 rows for `control_lag`, `backoff` and `cube_travel` now match by quantity, FF/noFF lane, stiffness K and damping D. No indexed rows remain.
- **PARTIAL**. The “Additional Isaac experiment coverage” table now lists the previously omitted collision, insertion, wheel, planar and warehouse cases. MuJoCo records `verify_collision_import` (#93), `verify_import_fidelity` (#95), `verify_decomp_pocket` (#97), `verify_real_pallet_insertion` (#101) and `velocity_test` (#152, modified damping). The three `cmd_vel_planar_*` rows are partial. The MuJoCo cells for `verify_pallet_entry_map`, `verify_real_asset_collision`, `verify_urdf_mesh_collision_path` and `warehouse_pushback` say `missing` without a reason. Model A primitive stability has its own #94 section. #87 added staged Model A trials at the cutoff.

### Safety finding: default ROS/Gazebo isolation

On both NUCs, `/cmd_vel` traffic crossed between unrelated stacks on the shared subnet. On core.cyc-nuc-001 the warehouse robot had already been driven (y = −0.086 m, pallet_0 at 0.634 m) before I published anything; on core.cyc-nuc-002 a foreign `ros_gz_bridge` subscriber appeared on `/cmd_vel`, so my first 6 s publish on domain 0 probably reached another machine's Gazebo robot. Source: both sims run the container on the host network (`setup.toml` `[network] mode = "host"`, gazebo line 133, mujoco line 35), and no file in either repo sets a default `ROS_DOMAIN_ID`, `ROS_AUTOMATIC_DISCOVERY_RANGE` or `GZ_PARTITION` (in the running stream containers they were unset/0, SUBNET and unset). gazebo `README.md:51` asks for a distinct partition and domain only for multiple instances; the mujoco ROS example uses a fixed `ROS_DOMAIN_ID=37`. `checkout_identity.sh isolate` only isolates image and project names. Any warehouse evidence recorded on this shared network around the same time (including other verifiers' runs) may have been driven by a foreign publisher and should be cross-checked. After setting a private domain and partition no foreign motion appeared. Fix: have `isolate` write a unique `ROS_DOMAIN_ID`/`GZ_PARTITION` (or `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`) into `.env.local`, and say so in the quick start and in the example drive commands.

### R11 gaps, re-checked

Statuses describe the pinned R14 revisions unless a later fix is cited.

| # | R11 gap | Status | Evidence |
|---|---|---|---|
| 1 | Default viewer pin not published | FIXED (rc2; final `v0.1.0` still not cut) | default-flow runs |
| 2 | Failed viewer pull leaves the sim running | FIXED | rollback logs |
| 3 | GPU/WebGL and host `curl` undocumented | FIXED (gazebo README 88–90, mujoco README 10–12) | source read |
| 4 | Pendulum motion barely visible | FIXED | pendulum clips |
| 5 | Warehouse robot not drivable / 24 fps clips | FIXED (MuJoCo needs the IO-plugin line) | warehouse clips |
| 6 | `record_demo` and #45/#47 clips not 60 fps | FIXED | physics video table |
| 7 | MuJoCo experiment ImportError | FIXED; REPRODUCE §3 `--video` still fails (`imageio_ffmpeg`) | mujoco physics logs |
| 8 | Planar chassis without ROS `/cmd_vel` | PARTIAL: Gazebo body hangs 25 mm above the ground with gravity off (no contact); MuJoCo publishes and subscribes in one process on a P-P-R chain with floor collision off. Isaac drops OpenBase onto the ground and is driven by an external 10 Hz publisher. OpenBase ROS Twist #128 (`e49ea40`) remains PARTIAL with gravity off, no ground contact and one in-process relay. | source read + re-run |
| 9 | C-221 artic never run | FIXED (Gazebo informational, MuJoCo PASS, Isaac ERROR) | re-run |
| 10 | Frame lacks `physics_step`/`stamp_estimated` | MuJoCo FIXED; Gazebo PARTIAL: fields exist, but sensor frames always carry `physics_step=None`, no in-repo loop passes a step, and untimed readers without a step are accepted (Isaac raises, `output_hub.py:142-143`) | source read |
| 11 | Viewer release not gated on a real producer | FIXED: gazebo `chromium-e2e --require-live-picture` with real `gz sim` producer gates `publish-image`; mujoco builds a real stream image, but pinned to mujoco 065da2a (parity-r2), not current main | source read |
| 12 | `script/test`, pre-push, scope groups, GUI runtime test, upstream tracking bot, release-tree check, UID matrix, linters, CONTRIBUTING/PR template/dependabot | STILL OPEN (out of R12 scope) | source read |
| 13 | Docs: differences from official image, stopping a driver, cache table, physics ADRs/CONTEXT | STILL OPEN | source read |
| 14 | Docker `base` UID-probe stage | STILL OPEN | Dockerfile |
| 15 | Viewer tag-shape check, changed-scope selection, release-blocked report | STILL OPEN | workflows |
| 16 | Viewer status-transition e2e | PRESENT (gazebo `mock.mjs` stalled→ended, mujoco `scene.mjs` stalled) | source read |
| 17 | mujoco_web_viewer arm64 runtime | PRESENT, and already present at R11 (f16d2ce): the R11 Claude claim was a false FAIL | workflow |
| 18 | Collision approximation / fork insertion experiments | **PARTIAL**. MuJoCo covers URDF collision import, import fidelity, pocket decomposition and fork insertion through EUR pallet collider variants. Pallet entry map, real-asset collision and URDF mesh collision path remain missing. | #93 (`d7cf978`), #95 (`909c971`), #97 (`2a811ad`), #101 (`2153aaf`) |
| 19 | A-212/D1 time series in result JSON; load `payload_gap` metric; experiments in CI; mujoco integration tests; Model B wheel | A-212 time series **FIXED** by #123 (`3310170`). Model B wheel **PARTIAL** under #152 (`0522654`). The fixed-control analog lowers the wheel damping to 1,000 N·m·s/rad because the converted Isaac gain of 57,295.78 N·m·s/rad makes MuJoCo fail with a "Nan, Inf or huge value in QACC" error. Isaac has no wheel-speed number because its drive was inert on the staged USD, which has only base_link. D1 time series, payload gap, experiments in CI and integration tests **STILL OPEN**. | [150.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/d466391/test/results/150.json), `A-212.json`, `D1.json`, ci.yaml |
| 20 | Codex: Isaac B-218 pitch, aligned D1 traces, timed planar trajectory | STILL OPEN (no new Isaac runs) | isaac_physics_test |
| 21 | Process: PRs without issue, non-60 fps screen PRs | FIXED for the audited PRs, including #64 after #117 | PR audit and #117 ffprobe proof |
| 22 | Codex: host override, two isolated instances and stop in the published-image integration job | STILL OPEN: `stream_visual_e2e.sh` runs one instance with the pinned image | source read |
| 23 | Codex: per-example canvas/state checks in CI (camera_bot, warehouse actuation) | STILL OPEN: CI visual e2e uses the pendulum only; warehouse actuation checked only in PR evidence and here | source read |
| 24 | Codex: D1-viz media paired with simulation timestamps | PARTIAL: law clips now render one frame per 1/60 s of simulated time with an on-screen sim-time HUD; no separate timestamp track | physics clips |
| 25 | MuJoCo D1 back-off excess at K = 10⁷ | Explanation and grading **FIXED** by #119 (`90d37c1`). Plate friction adds downward load and increases floor drag. With `condim=1` the error drops to 0.10%. On main, `backoff_3` and `backoff_7` both **FAIL** at about 0.000607 mm, outside the ±15% interval [0.000423725, 0.000573275] mm. | [D1.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/d466391/test/results/D1.json) laws and `measurements.backoff_investigation` |
| 26 | Claude: PR #52 cites Harmonic "8.15.0" | not a repo defect; repo docs and results say gz-sim 8.11.0 (re-run: 8.11.0 / gz-physics 7.6.0) | result JSON |
| 27 | Claude: MuJoCo viewer checker floor texture and one 404 per page load | STILL OPEN: no viewer code change since R11 except the release gate (no builtin-texture support in `apps/`/`packages/`); not re-checked visually | git log, source read |

No gap was found REGRESSED.

Ranked R14 follow-ups, with the shared record updated after re-reading main
1. Default ROS/Gazebo isolation (cross-host `/cmd_vel` leakage) in both sims.
2. Document reasons for the four `missing` MuJoCo cells in the shared record. D1 pairing is **FIXED** by #173.
3. Planar `/cmd_vel` lanes in contact with the ground and driven by an external publisher, like Isaac.
4. Gazebo `Frame.physics_step` filled from the simulation iteration.
5. MuJoCo: document `MJ_IO_PLUGIN=mjviz.ros:setup_ros` in the top-level README; ship `imageio_ffmpeg` (or document the venv) for REPRODUCE §3.
6. Gazebo warehouse_pushback default camera framing (the push is a few pixels).
7. mujoco_web_viewer real-producer gate pinned to an old simulator commit.
8. The CI, hygiene and documentation items in #12–#15 still need review. For #19, the D1 time series, payload-gap metric, experiments in CI and MuJoCo integration tests are **STILL OPEN**. The A-212 time series was **FIXED** by #123 (`3310170`). Model B wheel is **PARTIAL** under #152 (fixed control with modified damping).
