# R14 independent verification of mujoco_physics_test

Target [8ccfb92609ee94fd8f9dbed936fb0a604312ddfe](https://github.com/ycpss91255-lab/mujoco_physics_test/tree/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe). Reference [isaac_physics_test](https://github.com/ycpss91255-lab/isaac_physics_test/tree/9c08bed35da18307bb1557cde6cfac1fe15c481d). Runtime host `core.cyc-nuc-004`.

## Cross-repository verdict

**Release verdict.** Both simulator checkouts built their stream stage. The default path downloaded the published rc2 images with the viewer override unset. Both release workflows require a live-producer browser gate. The release PR attachments encode at 60 fps. Source-level browser samples point to idle and small-motion intervals in warehouse recordings, with lower Gazebo message delivery during actuation. The separate viewer demo recipes still export at 24 fps.

The synchronized physics record distinguishes engine-specific law checks from effect agreement. Collision decomposition and fork insertion remain the highest-priority physics parity gap. Browser cadence, WebSocket cadence, canvas changes and encoded timestamps measure different parts of the path. A nominal 60 fps file can repeat frames.

## Ranked remaining work

1. Port the fork-insertion and collision-approximation acceptance scripts.
2. Add the missing Isaac clocks and aligned D1 and B-218 observables, then extend the common record with the MuJoCo ROS trace.
3. Run a representative law workload in CI and retain per-frame simulation timestamps.

## R11 findings on current main

FIXED means the named implementation or coverage gap has a current counterpart. Runtime sections specify what was demonstrated independently. STILL OPEN includes narrower implementations and evidence gaps. REGRESSED applies where a previously demonstrated outcome now fails.

| Finding from R11 | Disposition | R14 evidence and remaining work |
| --- | --- | --- |
| Published default viewer | FIXED | Fresh rc2 pull in the simulator README flow. The final v0.1.0 milestone is pending. |
| Real producer picture gate and mock-only concern | FIXED | Chromium is required by each release roll-up. Gazebo asserts live canvas motion. MuJoCo requires an uploaded real-stream PNG. |
| Release CI requires the exact published image | FIXED | The simulator visual CI scripts require the pinned image and inspect its registry manifest. |
| 60 fps video, including release-gate clips | STILL OPEN | Both current release PR attachments encode at 60 fps. The repository demo recipes still export fps=24 and demonstrate intentional producer stalls. Preserve original capture timestamps with every result attachment. |
| Warehouse example has no drive path | FIXED | Both simulator sources have a documented ROS drive lane and a warehouse motion test. The simulator and viewer reports include R14 canvas evidence. |
| Isaac B-218 pitch, D1 contact window, timed planar data | STILL OPEN | All three missing comparisons are explicit in the common record. Extend the Isaac probes to record the ported observables. |
| Collision approximation, pallet insertion and entry map | STILL OPEN | The three Isaac acceptance scripts have no same-purpose target workload in the audited source. Add a pocket obstruction, real insertion, and entry-clearance map. |
| C-221 articulation sweep | FIXED | Both targets now have a checked-in articulated-seam trial. The common record marks Gazebo informational, MuJoCo PASS and Isaac backend ERROR. |
| Planar /cmd_vel lane | FIXED | Both targets implement the ROS lane. Apply the scope qualification in the physics section for the floating-body/contact comparison. |
| Process evidence and closing issues | STILL OPEN | See the PR audit. Older PRs still contain gaps. Review attachment contents and commit boundaries before treating candidate signals as compliance. |
| D1/B-218 recorder and historically low-fps load/planar clips | FIXED | The recorder uses the simulation clock. The load and planar replacement attachments encode at 60 fps. See the clock evidence below. |
| D1-viz rendered clock and moving-window proof | STILL OPEN | The original short Gazebo clip retains many duplicate frames. Export simulation timestamps for each frame and check only the moving segments separately. |
| Physics CI scenarios, Model B and missing ADRs/glossary | STILL OPEN | Unit and compile checks do not exercise the law suite end-to-end. Add engine runtime trials, wheel slip and decision records. |
| Load-payload gap measurement | STILL OPEN | The shared record compares sag and measured or nominal load. Add a gap observable to the load benchmark. |
| Direct entry points for planar and load precision | FIXED | Direct script import fix landed. R14 ran both through python -m. |
| D1 high-gain relative residual | STILL OPEN | Report absolute and relative error and the paired-window uncertainty at high gain. |

[R11 Claude verdict](r11-claude.md) · [R11 Codex verdict](r11-codex.md)

## Law reruns and cross-engine agreement

The three `main` copies are byte-identical. SHA-256 `e61300eeef218fc3bd5a86b9794550424b4a6231b6dbe66706d8b3a82c3d31e2`. Each README links to all three records. The roll-up has 20 experiment rows and explicitly records law verdict, agreement, missing observations, and relevant solver or timestep hypotheses. The record still says MuJoCo planar ROS is N/A although the runner now exposes a ROS lane. It also lacks Isaac pitch for B-218, an equivalent contact-only steady window for D1, and a timed Isaac planar trajectory. The R14 MuJoCo 3.12.0 ROS rerun passed and recorded /cmd_vel as the source with a 0.007012265 m arc endpoint error. Add that trace to the shared row, then add the missing Isaac measurements with matched definitions. The peer comparison remains advisory on the audited main revisions. The blocking follow-ups were open during the audit.

[isaac](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/doc/SIM_DIFFERENCES.md) · [gazebo](https://github.com/ycpss91255-lab/gazebo_physics_test/blob/f2b1f7c91d9eefc5173d426e23237b3e9faf48be/doc/SIM_DIFFERENCES.md) · [mujoco](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/doc/SIM_DIFFERENCES.md)

| Item | Driver verdict | Independent recalculation of recognized gates |
| --- | --- | --- |
| A-212 | PASS | 12/12 independently recomputed, 0 disagreements |
| B-218 | PASS | 47/47 independently recomputed, 0 disagreements |
| D1 | PASS | 42/42 independently recomputed, 0 disagreements |
| planar-drive | PASS | 8/8 independently recomputed, 0 disagreements |
| A-212-load | PASS | 4/4 independently recomputed, 0 disagreements |

Independent checks from measured values give A-212 a log slope of -1.00000000 and maximum mg/k residual 2.37e-12 relative. B-218 brackets use the recorded final payload height and the Coulomb prediction at the carrier edge. μ=0.2, observed 1.922–1.974 m/s around 2.078 m/s by the 10% criterion; μ=0.5, observed 3.039–3.121 m/s around 3.285 m/s by the 10% criterion.

| Observable | R14 target | Isaac 6.2.0 |
| --- | ---: | ---: |
| A-212 sag at 1 MN/m (mm) | 0.09810000 | 0.03786683 |
| D1 10 kN/m cube travel (m) | 1.20903728 | 1.207127 |
| D1 10 kN/m paired contact back-off (mm) | 0.54562785 | unavailable |
| Planar arc endpoint error (m) | 0.007012265 | unavailable |
| Loaded sag at 100 kN/m (mm) | 0.99081000 | 0.992376 |
| B-218 carry/fail bracket, μ 0.2 (m/s) | 1.922–1.974 | 1.8–2.4 |
| B-218 carry/fail bracket, μ 0.5 (m/s) | 3.039–3.121 | 3.0–3.6 |
| B-218 carry/fail bracket, μ 1.0 (m/s) | 4.065–4.181 | 3.6–4.5 |

![A-212 sag against drive gain with Isaac and mg/k](evidence/r14-codex/a212-sag.svg)

| Item | Comparison with Isaac |
| --- | --- |
| A-212 | Isaac measured 0.03787 mm at 1 MN/m against the law prediction of 0.0981 mm. The comparison record grades Isaac FAIL and both targets PASS. |
| B-218 | Carry and fall agree in sliding lanes. At μ=1, the target ports differ in tipping versus sliding and Isaac has no angular record. |
| D1 | All engines push the cube. Isaac shows a different low-gain following lag and lacks the paired contact-only steady window. |
| Planar drive | Isaac provides a straight command path. Its timed endpoint is unavailable. Gazebo and MuJoCo evaluate their own trajectories. The ROS trials must be compared separately from position-servo or mocap trials. |
| A-212-load | Droop agrees within the 2% law. Target contact-force measurements and nominal Isaac weight use different observables. |

## Published law videos

The recorder uses the simulation clock. The static #209 clip holds a reference frame by design. All 33 encoded law clips average 60 fps. In the load clip, 0.5 s and 1.5 s of playback show 0.500/1.500 s in Gazebo and 0.517/1.517 s in MuJoCo. The 1.000 s delta agrees in both. Further windows remain unverified. The clock strips sample presentation times 0.5 and 1.5 seconds within each clip. The original D1-viz capture still needs separate moving-window evidence.

| Experiment | Encoded FPS | Seconds | Retained / encoded |
| --- | ---: | ---: | ---: |
| P0 | 60/1 | 4.200000 | 240 / 252 |
| A-212 | 60/1 | 0.900000 | 54 / 54 |
| A-227 | 60/1 | 1.800000 | 108 / 108 |
| A-216 | 60/1 | 7.500000 | 450 / 450 |
| A-219 | 60/1 | 2.416667 | 145 / 145 |
| A-189 | 60/1 | 0.700000 | 42 / 42 |
| B-215 | 60/1 | 6.000000 | 360 / 360 |
| B-218 | 60/1 | 6.150000 | 369 / 369 |
| B-220 | 60/1 | 14.000000 | 840 / 840 |
| C-221 | 60/1 | 16.500000 | 990 / 990 |
| C-229 | 60/1 | 2.500000 | 150 / 150 |
| D1 | 60/1 | 7.000000 | 420 / 420 |
| D2 | 60/1 | 7.000000 | 420 / 420 |
| D1-viz | 60/1 | 5.000000 | 300 / 300 |
| 209 | 60/1 | 6.000000 | 1 / 360 |
| 94 | 60/1 | 42.000000 | 2520 / 2520 |

![Clock at playback 0.5 and 1.5 seconds for PR 62](evidence/r14-codex/mujoco_physics_test-62-1-clock.png)

![Clock at playback 0.5 and 1.5 seconds for PR 62](evidence/r14-codex/mujoco_physics_test-62-2-clock.png)

![Clock at playback 0.5 and 1.5 seconds for PR 63](evidence/r14-codex/mujoco_physics_test-63-1-clock.png)

![Clock at playback 0.5 and 1.5 seconds for PR 63](evidence/r14-codex/mujoco_physics_test-63-2-clock.png)

## Published clip sampling

Average encoded FPS and duration come from ffprobe. Retained frames use FFmpeg mpdecimate over the entire clip. Compression, HUD changes, and intentional stalls affect the retained count. Playback clock alignment requires a visible clock or timestamp sidecar.

| Source PR | Encoded FPS | Seconds | Retained frames |
| --- | ---: | ---: | ---: |
| [#65 attachment 1](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/65) | 60/1 | 8.000 | 478 (59.8/s) |
| [#63 attachment 1](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/63) | 60/1 | 6.000 | 360 (60.0/s) |
| [#63 attachment 2](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/63) | 60/1 | 8.000 | 478 (59.8/s) |
| [#62 attachment 1](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/62) | 60/1 | 5.000 | 300 (60.0/s) |
| [#62 attachment 2](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/62) | 60/1 | 6.150 | 369 (60.0/s) |

![Published clip frame](evidence/r14-codex/mujoco_physics_test-62-1.png)

![Published clip frame](evidence/r14-codex/mujoco_physics_test-62-2.png)

![Published clip frame](evidence/r14-codex/mujoco_physics_test-63-1.png)

![Published clip frame](evidence/r14-codex/mujoco_physics_test-63-2.png)

![Published clip frame](evidence/r14-codex/mujoco_physics_test-65-1.png)

## Capability scope

The canonical comparison records the AS-IS engine-specific law gates separately from effect agreement. No independent Isaac runtime was available on the assigned targets. Isaac comparisons use the reference repository recordings and experiment source.

## Docker and organization base

| Repository | Dockerfile base | Stages in order |
| --- | --- | --- |
| isaac_physics_test | n/a | No repository-level Dockerfile |
| mujoco_physics_test | n/a | No repository-level Dockerfile |

Simulator images use ROS Jazzy and the engine vendor stack. Isaac uses NVIDIA Isaac Sim and a separate UID probe stage. Viewer stages layer service and browser build steps above their configured Node base. The vendored organization base supplies checkout configuration, the Docker wrapper and CI tooling where present.

## GitHub process audit

The table records closing references, commit and changed-file counts, detected added comment-like lines outside the vendored base, and evidence signals from the PR body. A count alone cannot establish minimal commits, one-event scope, inline playback or chart correctness. An attachment can be an image. Generated files and syntax can produce comment candidates.

| PR | State | Closing issues | Commits | Files | Comment candidates | Evidence signals |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [#11](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/11) | merged | 1 | 2 | 2 | 0 | table, chart candidate, TDD |
| [#13](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/13) | merged | 1 | 2 | 4 | 0 | attachment, table, chart candidate, TDD |
| [#15](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/15) | merged | 1 | 1 | 3 | 0 | attachment, table, chart candidate, TDD |
| [#17](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/17) | merged | 1 | 1 | 3 | 0 | attachment, table, chart candidate, TDD |
| [#19](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/19) | merged | 1 | 1 | 3 | 0 | attachment, table, chart candidate, TDD |
| [#21](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/21) | merged | 1 | 1 | 3 | 0 | attachment, table, chart candidate, TDD |
| [#23](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/23) | merged | 1 | 1 | 7 | 0 | attachment, table, chart candidate, TDD |
| [#25](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/25) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#27](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/27) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#29](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/29) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#31](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/31) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#33](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/33) | merged | 1 | 1 | 3 | 0 | attachment, table, chart candidate, TDD |
| [#35](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/35) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#37](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/37) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#39](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/39) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#41](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/41) | merged | 1 | 1 | 2 | 0 | attachment, table, chart candidate, TDD |
| [#43](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/43) | merged | 1 | 1 | 5 | 0 | attachment, table, chart candidate, TDD |
| [#45](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/45) | merged | 1 | 5 | 6 | 0 | attachment, table, chart candidate, TDD |
| [#47](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/47) | merged | 1 | 5 | 6 | 0 | attachment, table, chart candidate, TDD |
| [#49](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/49) | merged | 1 | 2 | 3 | 0 | attachment, table, chart candidate, TDD |
| [#51](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/51) | merged | 1 | 5 | 4 | 0 | attachment, table, TDD |
| [#53](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/53) | merged | 1 | 1 | 7 | 0 | — |
| [#55](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/55) | merged | 1 | 2 | 11 | 0 | table |
| [#61](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/61) | merged | 1 | 2 | 3 | 0 | table, TDD |
| [#62](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/62) | merged | 1 | 2 | 3 | 0 | attachment, table, TDD |
| [#63](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/63) | merged | 1 | 2 | 4 | 0 | attachment, table, TDD |
| [#64](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/64) | merged | 1 | 3 | 6 | 0 | table, TDD |
| [#65](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/65) | merged | 1 | 2 | 4 | 0 | attachment, table, TDD |
| [#69](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/69) | merged | 1 | 1 | 3 | 0 | TDD |
| [#70](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/70) | merged | 1 | 3 | 3 | 0 | table, TDD |
| [#71](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/71) | merged | 1 | 3 | 3 | 0 | attachment, table, TDD |
| [#73](https://github.com/ycpss91255-lab/mujoco_physics_test/pull/73) | open | 1 | 3 | 3 | 0 | table, TDD |

## Reference documentation sections

| Reference section | Target observation |
| --- | --- |
| README.md · isaac_physics_test | No same-title section |
| README.md · Prerequisites | PARTIAL · same heading exists |
| README.md · Repository Structure | No same-title section |
| README.md · Running Experiments | No same-title section |
| README.md · (or symlink into the workspace) | No same-title section |
| README.md · Example: run the sag sweep experiment | No same-title section |
| README.md · Example: generate the review PDF | No same-title section |
| README.md · ADRs | No same-title section |
| README.md · Related Repositories | No same-title section |
| README.md · License | PARTIAL · same heading exists |

## Reference source inventory

The inventory comes from the reference Git tree. Same-path or same-name candidates are marked PARTIAL unless demonstrated in the runtime section. An unmatched name is a source-search result and may have a semantic counterpart under another name. Binary visual assets are represented by their consuming source or documentation.

| Reference asset | Target source observation |
| --- | --- |
| [.github/workflows/ci.yaml](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/.github/workflows/ci.yaml) | PARTIAL · [.github/workflows/ci.yaml](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/.github/workflows/ci.yaml) |
| [LICENSE](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/LICENSE) | PARTIAL · [LICENSE](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/LICENSE) |
| [README.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/README.md) | PARTIAL · [README.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/README.md) |
| [doc/SIM_DIFFERENCES.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/doc/SIM_DIFFERENCES.md) | PARTIAL · [doc/SIM_DIFFERENCES.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/doc/SIM_DIFFERENCES.md) |
| [doc/experiments/REPRODUCE.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/doc/experiments/REPRODUCE.md) | PARTIAL · [doc/experiments/REPRODUCE.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/doc/experiments/REPRODUCE.md) |
| [doc/readme/README.ja.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/doc/readme/README.ja.md) | PARTIAL · [doc/readme/README.ja.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/doc/readme/README.ja.md) |
| [doc/readme/README.zh-CN.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/doc/readme/README.zh-CN.md) | PARTIAL · [doc/readme/README.zh-CN.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/doc/readme/README.zh-CN.md) |
| [doc/readme/README.zh-TW.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/doc/readme/README.zh-TW.md) | PARTIAL · [doc/readme/README.zh-TW.md](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/doc/readme/README.zh-TW.md) |
| [src/script/exp_drive_limits.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_drive_limits.py) | PARTIAL · [src/script/exp_drive_limits.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_drive_limits.py) |
| [src/script/exp_drive_precision_load.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_drive_precision_load.py) | PARTIAL · [src/script/exp_drive_precision_load.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_drive_precision_load.py) |
| [src/script/exp_l25_dynamic_interaction.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l25_dynamic_interaction.py) | PARTIAL · [src/script/exp_l25_dynamic_interaction.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l25_dynamic_interaction.py) |
| [src/script/exp_l25_sag_sweep.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l25_sag_sweep.py) | PARTIAL · [src/script/exp_l25_sag_sweep.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l25_sag_sweep.py) |
| [src/script/exp_l2_base_carries_arm.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l2_base_carries_arm.py) | PARTIAL · [src/script/exp_l2_base_carries_arm.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l2_base_carries_arm.py) |
| [src/script/exp_l2_carry_speed_limit.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l2_carry_speed_limit.py) | PARTIAL · [src/script/exp_l2_carry_speed_limit.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l2_carry_speed_limit.py) |
| [src/script/exp_l2_kinematic_substitution.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l2_kinematic_substitution.py) | PARTIAL · [src/script/exp_l2_kinematic_substitution.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l2_kinematic_substitution.py) |
| [src/script/exp_l2_loop_joint_boundary.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l2_loop_joint_boundary.py) | PARTIAL · [src/script/exp_l2_loop_joint_boundary.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l2_loop_joint_boundary.py) |
| [src/script/exp_l2_push_dynamic.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_l2_push_dynamic.py) | PARTIAL · [src/script/exp_l2_push_dynamic.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_l2_push_dynamic.py) |
| [src/script/exp_multijoint_sag.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_multijoint_sag.py) | PARTIAL · [src/script/exp_multijoint_sag.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_multijoint_sag.py) |
| [src/script/exp_revolute_gain_scaling.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_revolute_gain_scaling.py) | PARTIAL · [src/script/exp_revolute_gain_scaling.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_revolute_gain_scaling.py) |
| [src/script/exp_sag_livestream.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_sag_livestream.py) | PARTIAL · [src/script/exp_sag_livestream.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_sag_livestream.py) |
| [src/script/exp_traj_tracking.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_traj_tracking.py) | PARTIAL · [src/script/exp_traj_tracking.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_traj_tracking.py) |
| [src/script/exp_visual_metric_acceptance.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_visual_metric_acceptance.py) | PARTIAL · [src/script/exp_visual_metric_acceptance.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/src/script/exp_visual_metric_acceptance.py) |
| [test/.reval-6.2.0/209-visual-metric.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/209-visual-metric.json) | PARTIAL · [test/isaac_ref/209-visual-metric.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/209-visual-metric.json) |
| [test/.reval-6.2.0/94-modela-stability.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/94-modela-stability.json) | PARTIAL · [test/isaac_ref/94-modela-stability.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/94-modela-stability.json) |
| [test/.reval-6.2.0/A-189-gain.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/A-189-gain.json) | PARTIAL · [test/isaac_ref/A-189-gain.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/A-189-gain.json) |
| [test/.reval-6.2.0/A-212-sag.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/A-212-sag.json) | PARTIAL · [test/isaac_ref/A-212-sag.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/A-212-sag.json) |
| [test/.reval-6.2.0/A-216-tracking.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/A-216-tracking.json) | PARTIAL · [test/isaac_ref/A-216-tracking.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/A-216-tracking.json) |
| [test/.reval-6.2.0/A-219-limits.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/A-219-limits.json) | PARTIAL · [test/isaac_ref/A-219-limits.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/A-219-limits.json) |
| [test/.reval-6.2.0/A-227-multijoint.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/A-227-multijoint.json) | PARTIAL · [test/isaac_ref/A-227-multijoint.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/A-227-multijoint.json) |
| [test/.reval-6.2.0/B-215-hold.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/B-215-hold.json) | PARTIAL · [test/isaac_ref/B-215-hold.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/B-215-hold.json) |
| [test/.reval-6.2.0/B-218-carry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/B-218-carry.json) | PARTIAL · [test/isaac_ref/B-218-carry.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/B-218-carry.json) |
| [test/.reval-6.2.0/B-220-push.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/B-220-push.json) | PARTIAL · [test/isaac_ref/B-220-push.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/B-220-push.json) |
| [test/.reval-6.2.0/C-221-artic.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/C-221-artic.json) | PARTIAL · [test/isaac_ref/C-221-artic.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/C-221-artic.json) |
| [test/.reval-6.2.0/C-221-seam.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/C-221-seam.json) | PARTIAL · [test/isaac_ref/C-221-seam.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/C-221-seam.json) |
| [test/.reval-6.2.0/C-229-basecarry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/C-229-basecarry.json) | PARTIAL · [test/isaac_ref/C-229-basecarry.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/C-229-basecarry.json) |
| [test/.reval-6.2.0/D1-l25-push.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/D1-l25-push.json) | PARTIAL · [test/isaac_ref/D1-l25-push.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/D1-l25-push.json) |
| [test/.reval-6.2.0/D2-l25-carry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/D2-l25-carry.json) | PARTIAL · [test/isaac_ref/D2-l25-carry.json](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/test/isaac_ref/D2-l25-carry.json) |
| [tools/check_sim_differences.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/tools/check_sim_differences.py) | PARTIAL · [tools/check_sim_differences.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/tools/check_sim_differences.py) |
| [tools/generate_sim_differences.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/tools/generate_sim_differences.py) | PARTIAL · [tools/generate_sim_differences.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/tools/generate_sim_differences.py) |
| [tools/test_check_sim_differences.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/tools/test_check_sim_differences.py) | PARTIAL · [tools/test_check_sim_differences.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/tools/test_check_sim_differences.py) |
| [tools/test_generate_sim_differences.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/tools/test_generate_sim_differences.py) | PARTIAL · [tools/test_generate_sim_differences.py](https://github.com/ycpss91255-lab/mujoco_physics_test/blob/8ccfb92609ee94fd8f9dbed936fb0a604312ddfe/tools/test_generate_sim_differences.py) |
| [src/doc/CONTEXT.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/CONTEXT.md) | No direct filename counterpart |
| [src/doc/adr/0001-chassis-se2-slide-for-upper-layer-algorithm.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0001-chassis-se2-slide-for-upper-layer-algorithm.md) | No direct filename counterpart |
| [src/doc/adr/0002-cmd-vel-teleop-via-in-kit-script-editor.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0002-cmd-vel-teleop-via-in-kit-script-editor.md) | No direct filename counterpart |
| [src/doc/adr/0003-two-track-simulation-strategy.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0003-two-track-simulation-strategy.md) | No direct filename counterpart |
| [src/doc/adr/0004-model-a-hybrid-forklift-block-model.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0004-model-a-hybrid-forklift-block-model.md) | No direct filename counterpart |
| [src/doc/adr/0006-per-sensor-yaml-camera-config.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0006-per-sensor-yaml-camera-config.md) | No direct filename counterpart |
| [src/doc/adr/0008-l2-l3-physics-level-vocabulary-and-coexistence-rules.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0008-l2-l3-physics-level-vocabulary-and-coexistence-rules.md) | No direct filename counterpart |
| [src/doc/adr/0010-isaac-dev-kit-standardized-development-environment.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0010-isaac-dev-kit-standardized-development-environment.md) | No direct filename counterpart |
| [src/doc/adr/0021-physics-level-realization-on-articulation-models.md](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/doc/adr/0021-physics-level-realization-on-articulation-models.md) | No direct filename counterpart |
| [src/scene/warehouse_pushback.yaml](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/scene/warehouse_pushback.yaml) | No direct filename counterpart |
| [src/script/cmd_vel_planar_move.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/cmd_vel_planar_move.py) | No direct filename counterpart |
| [src/script/cmd_vel_planar_standalone.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/cmd_vel_planar_standalone.py) | No direct filename counterpart |
| [src/script/cmd_vel_planar_standalone_l2.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/cmd_vel_planar_standalone_l2.py) | No direct filename counterpart |
| [src/script/diag_graph_bridge.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/diag_graph_bridge.py) | No direct filename counterpart |
| [src/script/diag_usd_loop.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/diag_usd_loop.py) | No direct filename counterpart |
| [src/script/diagnose_inkit.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/diagnose_inkit.py) | No direct filename counterpart |
| [src/script/exp_modela_usd_stability.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/exp_modela_usd_stability.py) | No direct filename counterpart |
| [src/script/forklift_blocky_driver_wip.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/forklift_blocky_driver_wip.py) | No direct filename counterpart |
| [src/script/move_openbase_planar.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/move_openbase_planar.py) | No direct filename counterpart |
| [src/script/move_openbase_planar_standalone.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/move_openbase_planar_standalone.py) | No direct filename counterpart |
| [src/script/poc59_articulation_bypass_wip.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/poc59_articulation_bypass_wip.py) | No direct filename counterpart |
| [src/script/repro_artic_kinematic_loopjoint_sigsegv.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/repro_artic_kinematic_loopjoint_sigsegv.py) | No direct filename counterpart |
| [src/script/sim_version.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/sim_version.py) | No direct filename counterpart |
| [src/script/standalone_common.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/standalone_common.py) | No direct filename counterpart |
| [src/script/velocity_test.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/velocity_test.py) | No direct filename counterpart |
| [src/script/viz_render.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/src/script/viz_render.py) | No direct filename counterpart |
| [test/.drive-limits.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.drive-limits.json) | No direct filename counterpart |
| [test/.drive-precision-load.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.drive-precision-load.json) | No direct filename counterpart |
| [test/.l2-basecarry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l2-basecarry.json) | No direct filename counterpart |
| [test/.l2-carry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l2-carry.json) | No direct filename counterpart |
| [test/.l2-kinematic.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l2-kinematic.json) | No direct filename counterpart |
| [test/.l2-loopjoint.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l2-loopjoint.json) | No direct filename counterpart |
| [test/.l2-push.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l2-push.json) | No direct filename counterpart |
| [test/.l25-dynamic-carry-finedt.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l25-dynamic-carry-finedt.json) | No direct filename counterpart |
| [test/.l25-dynamic-carry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l25-dynamic-carry.json) | No direct filename counterpart |
| [test/.l25-dynamic-push.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l25-dynamic-push.json) | No direct filename counterpart |
| [test/.l25-viz-trace.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.l25-viz-trace.json) | No direct filename counterpart |
| [test/.modela-stability.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.modela-stability.json) | No direct filename counterpart |
| [test/.multijoint-sag.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.multijoint-sag.json) | No direct filename counterpart |
| [test/.o3dyn-pockets.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.o3dyn-pockets.json) | No direct filename counterpart |
| [test/.pallet-entry-map-boundingCube.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.pallet-entry-map-boundingCube.json) | No direct filename counterpart |
| [test/.pallet-entry-map-convexHull.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.pallet-entry-map-convexHull.json) | No direct filename counterpart |
| [test/.pallet-entry-map.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.pallet-entry-map.json) | No direct filename counterpart |
| [test/.proto/convert.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.proto/convert.json) | No direct filename counterpart |
| [test/.proto/proto_sag.usd](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.proto/proto_sag.usd) | No direct filename counterpart |
| [test/.proto/run.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.proto/run.json) | No direct filename counterpart |
| [test/.proto/run.log](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.proto/run.log) | No direct filename counterpart |
| [test/.prove-A-189-gain.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-A-189-gain.json) | No direct filename counterpart |
| [test/.prove-A-212-sag.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-A-212-sag.json) | No direct filename counterpart |
| [test/.prove-A-216-tracking.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-A-216-tracking.json) | No direct filename counterpart |
| [test/.prove-A-216-tracking.log](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-A-216-tracking.log) | No direct filename counterpart |
| [test/.prove-A-219-limits.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-A-219-limits.json) | No direct filename counterpart |
| [test/.prove-A-227-multijoint.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-A-227-multijoint.json) | No direct filename counterpart |
| [test/.prove-B-215-fixed.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-B-215-fixed.json) | No direct filename counterpart |
| [test/.prove-B-215-hold.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-B-215-hold.json) | No direct filename counterpart |
| [test/.prove-B-218-carry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-B-218-carry.json) | No direct filename counterpart |
| [test/.prove-B-220-push.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-B-220-push.json) | No direct filename counterpart |
| [test/.prove-C-221-seam.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-C-221-seam.json) | No direct filename counterpart |
| [test/.prove-C-229-basecarry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-C-229-basecarry.json) | No direct filename counterpart |
| [test/.prove-D1-l25-push.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-D1-l25-push.json) | No direct filename counterpart |
| [test/.prove-D2-l25-carry.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.prove-D2-l25-carry.json) | No direct filename counterpart |
| [test/.reval-6.2.0/184-precision-load.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/184-precision-load.json) | No direct filename counterpart |
| [test/.reval-6.2.0/803-repro-dynamic.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/803-repro-dynamic.json) | No direct filename counterpart |
| [test/.reval-6.2.0/803-repro-r1.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/803-repro-r1.json) | No direct filename counterpart |
| [test/.reval-6.2.0/803-repro-r2.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/803-repro-r2.json) | No direct filename counterpart |
| [test/.reval-6.2.0/803-repro-r3.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.reval-6.2.0/803-repro-r3.json) | No direct filename counterpart |
| [test/.revolute-gain-scaling.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.revolute-gain-scaling.json) | No direct filename counterpart |
| [test/.sag-live-l0-urdf.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l0-urdf.json) | No direct filename counterpart |
| [test/.sag-live-l0-urdf.log](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l0-urdf.log) | No direct filename counterpart |
| [test/.sag-live-l0-usd.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l0-usd.json) | No direct filename counterpart |
| [test/.sag-live-l2-urdf.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l2-urdf.json) | No direct filename counterpart |
| [test/.sag-live-l2-urdf.log](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l2-urdf.log) | No direct filename counterpart |
| [test/.sag-live-l2-usd.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l2-usd.json) | No direct filename counterpart |
| [test/.sag-live-l2-usd.log](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-live-l2-usd.log) | No direct filename counterpart |
| [test/.sag-sweep.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.sag-sweep.json) | No direct filename counterpart |
| [test/.traj-tracking.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.traj-tracking.json) | No direct filename counterpart |
| [test/.verify-collision-import.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-collision-import.json) | No direct filename counterpart |
| [test/.verify-decomp-pocket.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-decomp-pocket.json) | No direct filename counterpart |
| [test/.verify-import-fidelity.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-import-fidelity.json) | No direct filename counterpart |
| [test/.verify-real-asset-batch.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-real-asset-batch.json) | No direct filename counterpart |
| [test/.verify-real-asset-collision.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-real-asset-collision.json) | No direct filename counterpart |
| [test/.verify-real-pallet-insertion.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-real-pallet-insertion.json) | No direct filename counterpart |
| [test/.verify-urdf-mesh-collision.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.verify-urdf-mesh-collision.json) | No direct filename counterpart |
| [test/.visual-metric.json](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/.visual-metric.json) | No direct filename counterpart |
| [test/gen_review_pdf.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/gen_review_pdf.py) | No direct filename counterpart |
| [test/integration/test_openbase_l2_smoke.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/integration/test_openbase_l2_smoke.py) | No direct filename counterpart |
| [test/integration/test_openbase_l2_stability.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/integration/test_openbase_l2_stability.py) | No direct filename counterpart |
| [test/unit/pytest/test_render_settings.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/unit/pytest/test_render_settings.py) | No direct filename counterpart |
| [test/unit/pytest/test_sim_version.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/unit/pytest/test_sim_version.py) | No direct filename counterpart |
| [test/verify_collision_import.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_collision_import.py) | No direct filename counterpart |
| [test/verify_decomp_pocket.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_decomp_pocket.py) | No direct filename counterpart |
| [test/verify_import_fidelity.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_import_fidelity.py) | No direct filename counterpart |
| [test/verify_pallet_entry_map.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_pallet_entry_map.py) | No direct filename counterpart |
| [test/verify_real_asset_collision.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_real_asset_collision.py) | No direct filename counterpart |
| [test/verify_real_pallet_insertion.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_real_pallet_insertion.py) | No direct filename counterpart |
| [test/verify_urdf_mesh_collision_path.py](https://github.com/ycpss91255-lab/isaac_physics_test/blob/9c08bed35da18307bb1557cde6cfac1fe15c481d/test/verify_urdf_mesh_collision_path.py) | No direct filename counterpart |
