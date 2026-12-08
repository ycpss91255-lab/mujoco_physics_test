# R4 physics re-verification

Fresh GitHub main checkouts, with no remote writes.

| Repository | Verified main SHA |
|---|---|
| gazebo_physics_test | `0705776215b3476afc91fe5d04a7837e0174ed5f` |
| mujoco_physics_test | `7216817ac888e5f779851f66cfa98d638b689e4e` |
| gazebo | `106ecb69adda1fc9dc96f21f47e99090251d7eab` |
| mujoco | `dc6384750a6086186e1cbcfbcbd5ecf079073e00` |

I built the simulator mains' `headless` Docker targets and replayed the physics drivers in them with Pillow and FFmpeg supplied from the scratch mount. Gazebo reported Sim 8.11.0, gz-physics 7.6.0 and DART. MuJoCo reported 3.12.0. The local image manifest digests were `sha256:ec18b2006b9ffc7b8288bdc8ce6fc02684aec7c283b2d0d36ac2f5f70e6c4ffd` (Gazebo) and `sha256:bdb82775e5f2f86bdc6cb7407a3145871931aa4fa12c06886e51592a66f7e0ad` (MuJoCo). Isaac evidence comes from the pinned 6.0.1 visual trace. I reran its grader locally.

| Finding | Now | Evidence |
|---|---|---|
| N1. Isaac D1-viz uses the physical law verdict | FIXED | Regrading the pinned trace in each checkout returned 64 passing sample-time checks and 12 failing steady pre-contact lag checks. Contact lag, calibrated pixel gap and full-frame statistics returned N/A with specific missing-data reasons. Both generated roll-ups report Isaac FAIL. Replacing the sampled poses with the ramp-law prediction made all applicable checks pass. |
| N2. Shared B-218 regime and events | FIXED | Both drivers feed pose and contact into `laws.CarryTrace`. The shared grader takes the absolute pitch at first nominal footprint loss (center lag >0.9 m in magnitude), or the peak if the footprint never crosses that boundary. Tipping requires >10°. Both traces record footprint loss, loss of established top contact, first fall below 0.79 m and final excursion. Reruns at μ=1: Gazebo law 21 slide / 0 tip; MuJoCo law 13 slide / 8 tip. At 1/60 s in the matched lane, Gazebo gave 10 slide / 0 tip and MuJoCo gave 5 slide / 5 tip. At 4.5 m/s their measured regime pitches were 0.0004° and 15.28423°, respectively. Isaac's orientation verdict is N/A because the pinned trace has no pitch. |
| N3. Gazebo samples the Isaac D1-viz steps | FIXED | In both the fresh replay and the committed result, all 32 frames per gain at 10⁴ and 10⁶ N/m matched Isaac step by step. `physics_step`, `sample_id` and the step recovered from `sensor_stamp_ns` gave the same sequence, starting 60, 74, 87 and ending 479. |
| N4. D1 back-off expectation comes from the law | FIXED | Both graders derive their bounds from `push_backoff_mm` in the shared law file. For the first case, the rerun accepted Gazebo 0.490493 mm inside [0.416925, 0.564075] mm and MuJoCo 0.545628 mm inside [0.423725, 0.573275] mm. Setting the engine-provided prediction to 999 mm left grading unchanged. Setting the measured back-off to 999 mm failed the check with the original bounds. |
| MuJoCo A-212 comparison prose | FIXED | Regeneration from current main reports mg/k at the law-test step. The law replay at k=10⁶ N/m and Δt≈0.316 ms returned 0.0981 mm at all four damping factors. At the Isaac-matched Δt=1/60 s, the generator describes the 0.25×, 0.5× and 1× cases as unstable. The matched replay flags all three unstable, and only the 2× case settles to 0.0981 mm. |
| Gazebo A-219, A-227 and D2 solver health | FIXED | All three committed JSONs carry solver-health fields in both matched drive lanes. Fresh runs reproduced the committed ok/unstable counts for every file. Native-spring has 2, 6 and 8 ok entries, respectively. Explicit PD has 1, 4 and 8 unstable entries, respectively. |
| N5. COMPARISON roll-up and per-item matched tables | FIXED | The two committed roll-ups and all 15 per-item matched tables are byte-identical as Markdown fragments. I ran both generators against the opposite current-main `test/results` directory and repeated the comparison. All 16 roll-up entries and 1,364 matched Markdown table lines again match. |
| Shared `laws.py` | FIXED | Both files have SHA-256 `b352ef659ad555abc3829b642a4e0dbeeecb5bd938dfab6cd3a828a225a81710`. |
| Main flow and full 16-item law suite | FIXED | Both standard `run_all.py` law runs exited 0. Each wrote 16 JSON records with `pass: true`, including D1-viz, #209 and #94. |

## New problems

- The Gazebo B-218 reproduction guide still says the μ=1 classification uses maximum pitch through the first fall. Its next paragraph gives the implemented footprint-loss rule. The stale description can lead readers to infer a tip verdict from a pitch measured later in the same trial. See `gazebo_physics_test/doc/experiments/REPRODUCE.md:86`.
- B-218 `travel_history` timestamps have different origins. Gazebo retains the simulator clock with its 1 s warmup, while MuJoCo starts its event clock at the start of motion. For example, `final_excursion.time_s` is 6 s in Gazebo and 5 s in MuJoCo for the matched 5 s motion. The shared event predicates and classifications still apply in both engines.

## Evidence files

The scratch directory contains `gz-law.log` (not retained), [`mj-law.log`](evidence/codex-r4/mj-law.log), `gz-matched.log` (not retained), `health-native.log` (not retained), `health-explicit.log` (not retained), [`audit.log`](evidence/codex-r4/audit.log) and [`audit-runs.log`](evidence/codex-r4/audit-runs.log). Fresh JSON outputs are in `gz-law/` (not retained), `mj-law/` (not retained), `gz-matched/` (not retained) and `mj-matched/` (not retained). The independently generated comparisons are `gz-COMPARISON.md` and `mj-COMPARISON.md`.

## Archived evidence

- [`mj-law.log`](evidence/codex-r4/mj-law.log)
- [`mj-matched.log`](evidence/codex-r4/mj-matched.log)
- [`mj-a212-matched.log`](evidence/codex-r4/mj-a212-matched.log)
- [`audit.log`](evidence/codex-r4/audit.log)
- [`audit-runs.log`](evidence/codex-r4/audit-runs.log)
- [`compare.log`](evidence/codex-r4/compare.log)
- [`mj-law/artifacts/209-frame.png`](evidence/codex-r4/mj-law/artifacts/209-frame.png)
