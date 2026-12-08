# Round-3 physics re-verification (claude)

Date: 2026-12-08. Verifier: Claude. Scope: REVERIFY_R3.md with AREA = physics.

## What I checked against

**Fresh clones (main).** All are in [evidence/claude-rv/](evidence/claude-rv/).

| Repo | main | Note |
|---|---|---|
| `gazebo_physics_test` | 9a864b7 (merge of fix/physics-r3) | Frozen SHA 7445df7; only `doc/COMPARISON.md` changed after it |
| `mujoco_physics_test` | 7c955f0 (merge) | Frozen SHA 329cdeb; after it, only `tools/compare.py`, its test and COMPARISON changed |
| `gazebo` | e82deb3 | Simulator |
| `mujoco` | 2b781b2 | Simulator |
| `isaac_physics_test` | 30e8324 | Isaac reference |

**Images.** Both were built from the fresh simulator clones with `--target headless` and labelled `owner=claude-reverify`:
- `claude-reverify/gazebo:main-e82deb3`: gz-sim 8.11.0, gz-physics 7.6.0, dartsim.
- `claude-reverify/mujoco:main-2b781b2`: mujoco 3.12.0.

The committed results were recorded on older simulator SHAs (941f33f and 065da2a). These re-runs therefore also test whether the new simulator main regressed anything.

**Unit tests.**
- `gazebo_physics_test`: 85 passed.
- `mujoco_physics_test`: 94 passed. This includes the image-gated driver and render tests, run with `PHYSICS_IMAGE` set.
- CI on main is green for both PR #3 merges (`gh run list`).
- `laws.py` sha256 is `4f7c56c5…9596`. It is identical in both repos and in `shared/` (not retained). MuJoCo `ci.yaml` and Gazebo `test/laws.sha256` (used by `ci.yaml`) both pin that value.

**Full law suites at HEAD (both PASS, exit code 0).**
- MuJoCo `run_all` covered all 16 items. It ran with Pillow and imageio-ffmpeg in a disposable venv.
- Gazebo: I built the plugin first, then ran `run_all` for all 16 items. FFmpeg came from `jrottenberg/ffmpeg:7.1-ubuntu`, passed through `PHYSICS_FFMPEG`.

**Reproduction.** `tools/jdiff.py` compares every leaf of the committed JSON against the re-run.
- MuJoCo: 16/16 items, 0 differences.
- Gazebo: 0 numeric differences, except #94 (maximum relative difference 4e-9, floating-point noise).
- Gazebo A-219, A-227 and D2 re-runs carry a `solver_health` field that the committed JSON lacks. HEAD's schema is slightly ahead of the committed records, but every number is identical.

**No regression in the main flow:** every item PASSes on images built from the current simulator main, with bit-identical numbers.

## Findings from physics_claude.md (my round-2 report)

| Finding | Original verdict | Now | Evidence |
|---|---|---|---|
| 1. MuJoCo B-218 μ = 1 passes only by grid placement; payload tumbles | FAIL in substance | **FIXED** (per AM-1) | Payload is 0.2 × 0.2 m in both engines, so μ_tip = 1. `_carry` now marks `critical_speed_mu_1.0` N/A and classifies each μ = 1 run as slide or tip by pitch. The fine grid is `carry_speeds` (0.025·v_c steps); μ = 0.2 / 0.5 bracket widths are 2.5% of v_c (≤ 5%). Finer grid I ran myself (0.005·v_c), MuJoCo: carried→fell between 0.940 and 0.945·v_c at both μ = 0.2 and 0.5, inside the repo brackets [0.925, 0.95]; slips +0.4 to +1.7%. Gazebo: μ = 0.2 between 0.950 and 0.955 (repo [0.95, 0.975]); μ = 0.5 between 0.940 and 0.945 (repo [0.925, 0.95]); slips −0.1 to −0.5%; monotonic. My own on-plate pitch trace reproduces the MuJoCo pitch numbers (e.g. 39.04° vs 39.06° at 0.85·v_c). The regime windows differ between engines; see new problem N2 |
| 2. Gazebo B-220 teleport lane does not push; roll-up says "all engines show the law" | Roll-up wrong | **FIXED** (documented as an engine difference) | The roll-up now reads "Gazebo differs — Isaac and MuJoCo push by pose teleport…". The AM-3 bounded attempt is `nonstatic_teleport`: a 1e6 kg non-static link, pose command at t, zero velocity command (`Probe.cc` sample = time, so rate = 0). Cube travel 2.97e-6 m, 0.1 m overlap, recorded contact-normal impulse 4.907 N·s. Caveat: the impulse is a sum of \|n·F\| with no direction, so it does not show *why* no push results |
| 3. Gazebo uses G2 in place of the spec-primary G1; G1 never P0-probed | Deviation | **FIXED** | AM-2 accepts G2. P0 now carries a `servo_control` G1 lane; its travel values equal the G2 lane (e.g. 0.93654 m vs predicted 0.93629 m). C-221 and #94 use the joint servo and record joint tracking: `anchor_joint_track_max_m` = 5e-13; #94 `track_pos_max_m` = 5.5e-12 from DART generalized coordinates. REPRODUCE §P0 states the G1→G2 rule and the 0.202 mm G1 error. Damping pairs (`damping_control`) exist for B-215 (0.5 /s), B-218 and B-220 (0.2 /s) |
| 4. Gazebo readback blind spots (1e-6 m pose publication floor) | Doc gap | **FIXED** | REPRODUCE documents the floor. Results carry `"< 1e-6 m (readback floor)"` (C-221 static/motion give, B-215, B-220, #94 z drift). #94 is graded on joint coordinates; the link-pose value 1.13e-6 m is kept as `link_pose_track_pos_max_m` |
| 5. D1-viz evidence quality (MuJoCo gap not segmented; Gazebo 0.6 px floor; gap invisible to the eye) | Partial | **FIXED** | **MuJoCo:** a 330×180 inset camera ("gap") is segmented by colour in one render per physics sample (`visual_runs.py` L118-127). Measured gap 13–14 px at 1e4 (prediction 13.8–14.8) and 1 px at 1e6 (prediction 1.38). **Gazebo:** a close-up camera gives 13 px at 1e4 (12.95–13.74) and 1 px at 1e6 (1.29–1.30). Shared `_viz` derives the gap from the two edges, requires `t = sample_id·dt`, and grades all steady frames (t ≥ 0.5 s outside the 1.9–2.5 s contact transient), including contact frames. I extracted frame 20 from both **regenerated** MP4s (1920×540 side-by-side, native resolution, not downscaled). The 1e4 gap is visible to the eye; at 1e6 the plate is flush. Caveat: MuJoCo meets AM-7 **only in the inset**; the main 960×540 view still shows no gap |
| 6a. COMPARISON matched tables print diverged runs as deviations | Hygiene | **FIXED** | Both COMPARISONs move unstable cases to a diagnostic column with the raw value (e.g. "Gazebo explicit PD unstable / diverged (raw −33.33416)"). Gazebo explicit A-216 (1.6e9 mrad) is flagged `unstable` in `isaac-matched/explicit-pd/A-216.json` |
| 6b. Contradictory sentence "The explicit proportional drive reproduces mg/k under each damping factor" | Hygiene | **STILL OPEN** (MuJoCo repo) | `mujoco_physics_test/doc/COMPARISON.md` lines 53 and 113 still say it, directly under tables showing Gazebo explicit PD unstable for k ≥ 1e5. It is gone from the Gazebo COMPARISON |
| 6c. Legacy biased `implicit_mass` top-level Gazebo matched records | Hygiene | **FIXED** | Top-level `isaac-matched/` (not retained) now holds only non-drive items. Drive items live in `native-spring/` (not retained) and `explicit-pd/` (not retained). `cli.matched_variant` defaults to `native-spring` for both `run_all` and the per-driver CLI. The `implicit_mass` denominator is unreachable from the CLIs (explicit-pd sets it to 0; native replaces it with SDF dynamics) |
| 7a. MuJoCo B-215 pose error 6.9e-7 m (69% of the gate) | Minor | **FIXED** | Maximum position error is now 3.7e-11 m (finite-difference velocity) |
| 7b. MuJoCo D1 1e7 back-off (+22%) and D2 FF 1e7 (+9.4%) at the tolerance edge | Minor | **FIXED** (documented) | REPRODUCE "Contact and joint-limit settings" states both margins |
| 7c. Gazebo committed schema behind HEAD | Minor | **STILL OPEN** (cosmetic) | The A-216 and matched A-212 issues are resolved. The committed A-219, A-227 and D2 lack the `solver_health` field that HEAD emits; the numbers are identical |
| 7d. MuJoCo C-229 adds (M+m)·a feed-forward, undocumented | Minor | **FIXED** | Documented in REPRODUCE |
| Disagreement 4: A-212 "implicit drive" artifact label | Unproven label | **FIXED** | Roll-up: "Hypothesis: PhysX-specific drive behavior. DART implicit spring at 1/60 s gives mg/k." No "Isaac artifact" label remains in either COMPARISON (grep) |
| Disagreement 5: spec numeric slips (slope −1.33, etc.) | Spec | **FIXED** | AM-9 records −1.156; REPRODUCE cites −1.156 |
| Disagreement 6: effective carry length 1.0 m vs 1.1 m | Doc | **FIXED** (documented) | The MuJoCo REPRODUCE explains 0.9 m (full-footprint loss), 1.0 m (trailing edge under the centre) and 1.1 m (separation). Both engines record the four events |
| Disagreement 10: Gazebo D1-viz MP4 can go stale | Bug | **FIXED** | `encode_video` unlinks the old file first. I deleted the MP4 and re-ran: a new MP4 was written (10:32). I then re-ran `--mode viz` with no encoder: `mp4: null`, and `laws.grade` returns `incomplete_evidence: video required` → FAIL |
| D2 "Isaac artifact" label not supported by Isaac evidence | Label | **FIXED** | Roll-up: "differs — Isaac payload slips at high gain. Its finer step reduces slip at k=1e5, with substantial slip still measured at higher gain." This matches the 1/240 s data (18.7 / 151.5 / 243.7 mm) |

## Findings from physics_codex.md

| Finding | Original verdict | Now | Evidence |
|---|---|---|---|
| 1. Gazebo B-220 teleport disagrees with Isaac; roll-up wrong | No | **FIXED** (engine difference recorded) | Same as my row 2. The B-220 teleport law checks were not silently expanded. `_push` still grades displacement only for velocity lanes and Isaac |
| 2. Gazebo L2 recipe G2 vs G1; damping omitted in law scenes | Deviation | **FIXED** for AM-2 scope; residual noted | G2 is accepted by AM-2. Damping pairs exist for B-215, B-218 and B-220. Residual (not an AM-2 requirement): the Gazebo D1 / D1-viz law lane still uses cube damping 0 versus the spec's 0.2 N·s/m (`D1.json` params `cube_damping_N_s_per_m: 0`). The predictions use the same 0, so the result is self-consistent |
| 3. Gazebo #94 incompatible link vs joint readback (1.13e-6 m) | Qualified | **FIXED** (per AM-4) | Graded on DART generalized x, y, yaw (`tracking_source`); the link-pose value is kept as a diagnostic; REPRODUCE explains the floor. No backend full-precision link transform was added; AM-4 does not require one |
| 4a. Diverged matched values used as deviations; no solver-health flag | Problem | **FIXED** | Per-case `solver_health` in both repos. Diverged values appear only in diagnostics (A-212 table, both COMPARISONs) |
| 4b. Matched A-212 drops 0.25/0.5/1/2× droop rows (label mismatch); Gazebo used MuJoCo's corrupted spread (420229.6) | Problem | **FIXED** | Rows are keyed `damping=0.25×, k=1e+06` (Gazebo) and `[0.25×,1e+06]` (MuJoCo). 420229.6 now appears only in the diagnostic column |
| 4c. Native drive should be the default matched Gazebo drive | Problem | **FIXED** | `matched_variant` defaults to `native-spring` |
| 4d. MuJoCo matched D1-viz lane missing | Missing | **FIXED** | `mujoco_physics_test/test/results/isaac-matched/D1-viz.json` uses Isaac's sample steps 60, 74, 87, … exactly. The Gazebo matched D1-viz is misaligned; see new problem N3 |
| 5. D1-viz weaker than claimed (timestamps, segmentation, steady windows) | Qualified | **FIXED** (law lane) | Same as my row 5. Each frame carries `sample_id` and `sample_dt_s`, and the grader checks `t_s = sample_id·dt`. Steady window is derived by the grader. The historical Isaac gap is treated as unavailable |
| 6a. Gazebo A-219 force is the clipped command | Inferred | **FIXED** (AM-9) | `effort_source = free_travel_acceleration`, derived by `infer_drive_effort` over 899–999 trace samples. Values 49.05000000000044 and 98.10000000000001 N are trace-derived, not the clamp. MuJoCo uses `qfrc_actuator` |
| 6b. Graders accept missing inputs (`_probe` P0 gate, `_push` fixed axes, `_dynamic_carry` riding boolean, `_viz` trusts producer, `_visual` empty parts, truncated suites in `_weld` / `_poses`) | False-PASS risk | **FIXED** (one residual: new problem N4) | `_coverage` requires every prescribed case key. P0 teleport now uses full travel (`teleport_check(payload_travel_m, …)`). `_push` requires `plate_lock_error_m` / angle (Gazebo) or `plate_fixed_axes_max_error` (MuJoCo). Riding is `final_z > 0.45`. `_visual` requires named parts. **My mutation run** deleted the first, then the last, row of every prescribed list in all 16 committed results of both repos: P0 pairs, A-212 points and damping points, A-227, A-216, A-219 caps, A-189 cases and dynamic, B-215 lanes and shapes, B-218 pairs and teleport, B-220 lanes, C-221 lanes, C-229 revolute / accel / hierarchy, D1 / D2 points, D1-viz frames, #209 parts, #94 bodies. **Every deletion gives FAIL** (`incomplete_evidence`); every unmutated file regrades PASS |
| 7. B-218 boundary semantics (events; bracket below prediction) | Doc | **FIXED** (documented); one residual | All four events are recorded per row in both engines, with bracket width ≤ 5%. The bracket may still lie entirely below v_c; the spec allows it and Codex marked it as optional. Residual: the engines define the events differently; see new problem N2 |
| Minor: MuJoCo P0 teleport predictor should be 0 | Minor | **FIXED** | `predicted_payload_travel_m = 0` on teleport rows. The legacy `predicted_slip_m` field is still present but unused by the grader |

## Required re-runs (REVERIFY_R3 "must re-run at least")

- **B-218 (both engines, fine grid, regime).**
  - Re-run from fresh images: bit-identical in both engines; law PASS in both.
  - My finer independent grid confirms the sliding brackets and the slip law (row 1).
  - Regime: MuJoCo genuinely tips while still carried at μ = 1. Pitch on the plate is 17–39° at 0.75–0.85·v_c and 103° at 0.875·v_c. Gazebo's on-plate pitch is about 0° up to 0.90·v_c and 7° at 0.93·v_c.
  - The roll-up's qualitative claim stands. The per-run labels are not comparable across engines (N2).
- **B-220 incl. teleport lanes.**
  - Re-run bit-identical.
  - MuJoCo teleport pushes 1.2067 m; Gazebo static and non-static teleport push 2.97e-6 m; Gazebo velocity lane 1.21611 m.
  - Recorded as an engine difference.
- **P0.**
  - MuJoCo and Gazebo re-runs are bit-identical and PASS.
  - The P0 teleport gate is full travel: Gazebo maximum 1.03%, MuJoCo maximum 2.54% (both < 5%).
  - The B-218 supported-phase gate no longer leaks into P0 (`_probe`).
- **D1-viz.**
  - I looked at the PNGs and at frames from both regenerated MP4s. The k = 1e4 gap is visible and ≥ 10 px: 13 px in the Gazebo close-up and 14 px in the MuJoCo inset. k = 1e6 is flush (1 px).
  - The MuJoCo main view alone does not show it.
- **#94.**
  - Re-run PASS in both engines.
  - Gazebo joint-space tracking 5.49e-12 m (link-pose diagnostic 1.13e-6 m); MuJoCo 1.17e-7 m.
  - Re-run numbers within 4e-9 relative of the committed values.
- **A-212 matched lane health flags (re-run from fresh images).**
  - Commands: Gazebo `run_all --isaac-matched --item A-212` (defaults to native) and `--matched-drive explicit-pd`; MuJoCo `exp_l25_sag_sweep.py --isaac-matched`.
  - All three outputs match the committed `native-spring/` (not retained), `explicit-pd/` (not retained) and `isaac-matched/A-212.json` with 0 differences.
  - Fresh flags:
    - Gazebo native spring: all cases `ok`, droop 19.62 / 9.81 / 0.981 / 0.1962 / 0.0981 mm (mg/k), and 0.0981 mm at every damping factor. This is the evidence behind the A-212 hypothesis wording.
    - Gazebo explicit PD: `unstable` at k ≥ 1e5 (raw 154.58, −33.33, −33.33 mm) and in all damping controls.
    - MuJoCo at dt = 1/60: `unstable` at 1e6 for damping 0.25 / 0.5 / 1× (raw 1341.6 / 420229.7 / 299.7 mm) and `ok` at 2× (0.0981).
  - All unstable values appear only in the diagnostic columns of both COMPARISONs.
- **laws.py mutation.** Done (Codex row 6b). Every row deletion → FAIL.
- **COMPARISON roll-ups.**
  - `diff` of the `## Roll-up` sections of both files: **identical**.
  - Format is AM-8: `Item | Isaac law | Gazebo law | MuJoCo law | Behavioral agreement with Isaac`.
  - Agreement text gives reasons; there is no "Isaac artifact" label anywhere.
  - Known differs / partials are stated as AM-8 lists them: B-220 Gazebo, D2, A-212 hypothesis, D1 partial, B-218 μ = 1 regime.
  - One wrong cell: N1.

## New problems found

- **N1 (medium): the roll-up shows "Isaac law PASS" for D1-viz, but the Isaac trace fails the D1-viz ramp-lag law, and the cell is not graded by `laws.grade`. It is in both COMPARISONs.**
  - Both `compare.py` files grade Isaac D1-viz with a custom routine:
    - Gazebo: `tools/isaac_round_two.py::viz_checks`.
    - MuJoCo: `tools/compare.py::_isaac_viz`, and `_grades` returns `recorded` for Isaac D1-viz.
  - That routine checks only "32 nonblack frames" and marks the gap N/A. It bypasses AM-5 `_coverage` (which requires mp4, frame geometry and the time grid) and the trace-lag check.
  - The Isaac 6.0.1 trace does contain cmd / actual.
    - At k = 1e4 its steady pre-contact lag is 4.98 mm against 2v√(m/k) = 8.0 mm (−38%).
    - At 1e6 it is 0.001 mm against 0.8 mm.
    - These predictions assume the D1 scene (1 kg slider, noFF, 0.4 m/s). The 6.0.1 JSON does not record mass or FF, but the 1e6 point cannot be reconciled with any plausible mass.
  - So the law as graded for the ports (3% trace lag) does not hold for Isaac. This is consistent with Isaac D1 being FAIL on `control_lag`.
  - The cell should be FAIL (trace lag) or N/A (no images or gap), not PASS. The agreement text is fine.
- **N2 (low–medium): B-218 regime detector and carry events are defined differently in the two engines, so the per-run slide/tip labels are not comparable.**
  - Pitch window:
    - MuJoCo `contact_runs.py` accumulates `max_abs_supported_pitch_deg` until z ≤ 0.45 m, which includes the rotation while tumbling off the edge.
    - Gazebo `kinematic.py` stops at z < 0.79 m.
  - `first_fall`: MuJoCo = z ≤ 0.45; Gazebo = z < 0.79.
  - `top_contact_loss`: MuJoCo = first loss after footprint loss; Gazebo = last contact sample. In Gazebo, `first_fall` therefore precedes `top_contact_loss` (e.g. lag 1.046 vs 1.075 m).
  - Recomputing the μ = 1 regime from the pitch at the shared `full_footprint_loss` event:
    - MuJoCo's "tip" labels at ≥ 1.0·v_c (pitch at the event 1–10°) become "slide".
    - Gazebo's three "tip" labels at 0.95–0.975·v_c (event pitch 0.0°) become "slide".
    - MuJoCo's real tipping at 0.775–0.975·v_c survives.
  - AM-1 ("detector classifies the regime per run… from the same trace") is met per engine but not identically across engines. The roll-up's qualitative sentence survives.
  - Not law-affecting: the regime rows always pass.
- **N3 (low, informational lane): the Gazebo Isaac-matched D1-viz samples the wrong physics steps, and both COMPARISONs print deviations between non-corresponding samples.**
  - Gazebo `isaac-matched/D1-viz.json` uses `sample_id` 1, 10, 19, 29, … (t = 0.017, 0.167, …). Isaac uses steps 60, 74, 87, 101, … (the warmup is included).
  - The tables therefore show `frames[k=10000, frame 5].t_s` 0.8 vs 2.133 (−62.5%), `cmd_x_m` −30.9%, and `cube_speed` +12333%.
  - MuJoCo's matched lane is aligned.
  - This violates AM-6 "full case keys" in spirit; there is no pass/fail.
- **N4 (low): `_dynamic_push` (D1) still takes `cube.predicted_backoff_mm` from the producer.**
  - The shared grader has `push_backoff_mm` but does not use it for D1.
  - As a result the engines are graded against different references: Gazebo 0.4905 mm (damping 0); MuJoCo 0.4985 mm (damping 0.2). Both are self-consistent.
  - This is a partial AM-5 gap ("producer-supplied … estimates"). Non-blocking.
- **N5 (cosmetic): the per-item Isaac-matched tables differ between the two COMPARISONs.**
  - Examples: Gazebo's file shows `damping_control.fixed_stiffness` and `droop_spread_mm` for MuJoCo as unstable, whereas MuJoCo's file shows `fixed_stiffness` 1e+06 (+0.0%). `loglog_slope` health is listed differently. Gazebo's file shows "—" with no diagnostic for MuJoCo / explicit `loglog_slope`.
  - MuJoCo's COMPARISON cites its own revision ab74c48 (post-freeze compare-tool fix). Gazebo's cites MuJoCo peer 329cdeb.
  - Only the roll-ups were required to be identical, and they are.

## Bottom line

Every round-2 finding in both verdict files is FIXED or documented per AM-1..AM-9, except:
- my 6b (the stale explicit-PD sentence in the MuJoCo COMPARISON);
- my 7c (cosmetic schema lag in three committed Gazebo JSONs).

Nothing regressed on the new simulator main, and both law suites reproduce bit-for-bit.

New: the roll-up's Isaac D1-viz PASS is unsupported (N1). Also new: the B-218 regime and event definitions are not identical across engines (N2), and the Gazebo matched D1-viz is misaligned (N3). N4 and N5 are minor.

## Archived evidence

- [`mj_runall.log`](evidence/claude-rv/mj_runall.log)
- [`frames/mj_mp4_20.png`](evidence/claude-rv/frames/mj_mp4_20.png)
