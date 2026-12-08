# Physics verification verdict (claude)

Date: 2026-12-08. Verifier: Claude. I did not read other verdict files.

## What I verified against

**Fresh clones** (in [evidence/claude-phys/](evidence/claude-phys/)):
- `gazebo_physics_test` main 7a7be47
- `mujoco_physics_test` main 48435ab
- `isaac_physics_test` 30e8324
- `gazebo` main 941f33f
- `mujoco` main 065da2a

**Images.** The committed results were recorded with local images: `cyc/gazebo:test` and `cyc/mujoco-mujoco-scratch-b6b2e543b1e8:test`. I could not tie those images to main, so I built the `headless` stage from the fresh sim-repo clones:
- `claude-physverify/gazebo:main-941f33f` (gz-sim 8.11.0)
- `claude-physverify/mujoco:main-065da2a` (`/opt/mujoco-venv`, mujoco 3.12.0)

I built `physics_probe` from source inside the Gazebo image.

**Re-runs (all at HEAD):**
- every item in both engines in the law lane: MuJoCo `run_all` plus D1-viz, #209 and #94 with an `imageio-ffmpeg` venv; Gazebo `run_all`, all 16 items;
- the Isaac-matched lane: all MuJoCo items, and Gazebo A-212, A-227, A-216, A-219, B-218, B-220, C-221, C-229, D1, D2, #94, plus explicit-pd for A-212 and D1;
- three extra probes of my own:
  - MuJoCo B-218 at μ = 1 on a finer speed grid, with payload pitch traces;
  - Gazebo B-218 at μ = 1 on a finer speed grid;
  - an independent A-216 exact zero-order-hold reference, and D2 continuous and semi-implicit references, in my own code (no `laws.py`).

**Reproducibility.** I compared every numeric leaf of each re-run JSON with the committed JSON:
- MuJoCo: bit-identical for all 16 items. D1-viz PNGs and MP4 are byte-identical too.
- Gazebo: bit-identical for 15 items. D2 payload lag differs at about 1e-8 relative, which is floating-point noise.
- Isaac-matched records: bit-identical in both engines.

Some committed records predate HEAD in their schema: Gazebo `A-216.json` lacks 4 fields that HEAD now emits, and Gazebo `isaac-matched/A-212.json` has `largest_stable_stiffness = 1e6` where HEAD gives `None`. HEAD still reproduces the same numbers.

**`laws.py`.** Byte-identical in both repos and in `shared/laws.py` (sha256 3fb39f52…181b). I audited it line by line against PHYSICS_SPEC §6 for every item. Every tolerance matches the spec or is stricter (A-219 (f) uses 10 × 1.05 × 0.3). I found no loosening.

The one Isaac-specific rule is the 0.5 mm iteration rule. The spec states Isaac passes "on its 0.5 mm rule", and it never affects the ports. Several graders consume booleans or references computed by the drivers: `friction_monotonic`, `held_target`, `riding`, `stable`, the damping verdict, `expected_gap_px`, `peak_ref_rad`, `err_ref_max_mm` and `ref.rms_mrad`. I recomputed all of them from raw values and found them consistent.

**Isaac inputs.**
- Every `test/isaac_ref/*.json` in both repos is byte-identical (`cmp`) to `isaac_physics_test@30e8324` `test/.reval-6.2.0/*` or to the cited 6.0.1 `.prove-*` / `.l25-*` file.
- I recomputed all 3212 Isaac-matched deviation percentages printed in both COMPARISON.md files from their cells: 1510 in MuJoCo and 1702 in Gazebo. There are 0 arithmetic mismatches.
- The "Isaac artifact (implicit drive, dt = 1/60)" labels appear only where §0.1 and the per-item sections sanction them: A-212 a/b/d, A-219 held droop, D1, D2.
- B-218 at μ = 1 is not labelled an artifact; it is just "deviates". Correct.

## Per item × engine

Key: **Fid** = scene fidelity to the spec; **Repro** = my re-run against the committed JSON; **Law** = my own recomputation against PHYSICS_SPEC tolerances.

| Item | Eng | Fid | Repro | Law (mine) | Agrees w/ Isaac? | Evidence | Notes |
|---|---|---|---|---|---|---|---|
| P0 | MJ | OK | bit-exact | PASS | n/a (Isaac has no P0) | v-lane travel within −0.08..+0.02% of plate − v²/2μg; teleport supported excursion ≤ 7e-11 m | — |
| P0 | GZ | Partial | bit-exact | PASS | n/a | +0.03% on all 4; teleport 0 | Probes only G2 (pose+velocity overwrite) and teleport. The G1 servo chain used by C-221, C-229 and #94 was never P0-probed, although §0.3 requires "each recipe" |
| A-212 | MJ | OK | bit-exact | PASS | **partly**. Same at k ≤ 1e4; Isaac undershoots at high k and is damping-dependent. The "implicit drive" label is plausible but not proven: GZ native implicit spring at dt = 1/60 gives exactly mg/k | droop = mg/k to 1e-12; slope −1.0000; spread 1.2e-12 mm | — |
| A-212 | GZ | OK | bit-exact | PASS | partly (as MJ) | identical; explicit PD form confirmed in `Probe.cc` (law lane `implicit_mass=0`) | Isaac LS slope is −1.156 (spec says −1.33; see Disagreements) |
| A-227 | MJ | OK | bit-exact | PASS | yes | sags 29.43 / 19.62 / 9.81, ratio 1.000, peaks 44.2 / 29.1 mm, residual 1e-13 | Isaac also passes |
| A-227 | GZ | OK | bit-exact | PASS | yes | ratio 1.000, peaks 44.3 / 29.3 mm | — |
| A-216 | MJ | OK | bit-exact | PASS | qualitative yes (c, d, e); scaling differs by design | RMS 31.010 / 9.798 / 3.028 vs my exact-ZOH reference 31.0638 / 9.8531 / 3.0836 (−0.2 / −0.6 / −1.8%); slopes −0.500 / −0.510 | My reference equals the repo reference to 6 digits |
| A-216 | GZ | OK | bit-exact (numbers) | PASS | same | 31.008 / 9.797 / 3.028; repeat spread 0 | — |
| A-219 | MJ | OK | bit-exact | PASS (velocity N/A, valid) | Isaac FAIL on (a) and 1.05× (sanctioned) | held 0.981 mm, 98.10 N; stall −2.000207 m at 49.05 N; limit settled +0.006 mm, peak 0.284 mm; iterations spread 0 | — |
| A-219 | GZ | OK | bit-exact | PASS (iterations N/A, valid) | same | stall −2.000000; velocity 0.30000001 vs 76.3 m/s; overshoot 6e-8 mm | "Applied" force is the plugin clamp, not an engine read-back. Spec-allowed; the stall proves that DART clips |
| A-189 | MJ | OK | bit-exact | PASS | yes (own convention) | `gainprm` / `biasprm` = config; `jnt_range` ±π; K_eff/K − 1 ≤ 1e-13 | — |
| A-189 | GZ | OK | bit-exact | PASS | yes | K_eff ratio 1 ± 2e-9 | Static part reads back the JSON it wrote, which is tautological but spec-allowed; the dynamic part is the real proof |
| B-215 | MJ | OK | bit-exact | PASS | yes (teleport: pusher falls, as Isaac); velocity lane carries the pusher, a spec-expected difference | pos err 6.91e-7 m (< 1e-6), angle 7.8e-8°; contacts 5957–5979 | Error is 1000× the spec's expected < 1e-9 m. Cause: the analytic start-of-step velocity is integrated over dt (≈ ½·a·dt²) |
| B-215 | GZ | Deviates (G2 instead of the spec-primary G1) | bit-exact | PASS | same | pos err 1.4e-10 m | Recipe choice is justified in COMPARISON "B-220 recipe investigation" (G1 servo: plate error 2.0e-4 m) |
| B-218 | MJ | Partial (plate `solimp` stiffened; default fails (b) at +10.5% per REPRODUCE) | bit-exact | **FAIL at μ = 1.0 in substance** (PASS at μ = 0.2 / 0.5; PASS on the spec's own grid only) | partially | Committed μ = 1 bracket: carried 0.85·vc, failed 0.90·vc, with `failed ≥ 0.9·vc` passing by equality. My finer grid, same code and settings: 0.86 C (lag 0.931 vs 0.814 pred, **+14.4%**), 0.87 C (+13.9%), 0.88 F, 0.89 F, **0.895 C**, 0.90 F. Max \|pitch\|: 39° at 0.85·vc, 95° at 0.86·vc, 1.3° at μ = 0.5 / 0.9·vc | At μ = 1 the payload tumbles; it does not slide. The boundary is non-monotonic and (b) fails between grid points. Teleport supported excursion ≤ 9e-11 m: PASS |
| B-218 | GZ | Deviates (G2) | bit-exact | PASS | partially (Isaac μ = 1 slip −10..−15%; GZ −0.25%) | brackets [0.95, 1.0] / [0.913, 0.95] / [0.90, 0.95]·vc; all slips within −0.8..+0.5%. My μ = 1 fine grid: 0.86–0.92 C (−0.24..+0.46%), 0.97 / 0.99 F, monotonic | Teleport supported excursion 0 (≤ readout resolution); full-travel −8.3% is informational per maintainer clarification (a) |
| B-220 | MJ | OK (plate solref / solimp tuned) | bit-exact | PASS | yes (velocity and teleport both push) | v-lane: err 4.5e-10, disp 1.2159 (+16 mm = coasting after the impulsive stop, v²/2μg = 16.3 mm), peak 0.458; teleport disp 1.2067; fixed axes 0 | (f) is evaluated: `plate_fixed_axes_max_error` = 0 |
| B-220 | GZ | Deviates (G2) | bit-exact | PASS (judged subset) | **NO for the teleport lane** | v-lane disp 1.2161, peak 0.4000; **teleport lane disp 2.97e-6 m, cube peak speed 0.0098 m/s (= g·dt), 1001 contact frames**: the static teleported plate sweeps through the cube without pushing it | Isaac teleport pushes 1.193 m, MuJoCo 1.207 m, and spec §0.3 says overlap pushing works under teleport. Not a law FAIL (spec judges the teleport lane only on a / b / e), but the roll-up line "All engines show the law" is wrong |
| C-221 | MJ | OK | bit-exact | PASS | yes | tree give 1e-16; loop default 3.67e-4 (ratio 1.008), stiff 4.0e-7; spring 0.981 / 9.81 / 98.1 mm | — |
| C-221 | GZ | OK | bit-exact | PASS (resolution-limited) | yes | loop and tree give exactly 0, follow 1.000000000; spring = mg/k | "0" is bounded by gz-sim's pose-publication tolerance: Physics.cc 8.11 L399-403 skips ECM pose updates under 1e-6. So the static give is only known to be ≲ 1e-6 m. dartsim does use WeldJointConstraint (plugin symbols); a hard Dantzig weld is consistent with ≈ 0 |
| C-229 | MJ | OK, with recipe augmentation | bit-exact | PASS | yes (follow 1, ∝ a; Isaac absolute peak unexplained) | peaks within 0.05% of my analytic mLa/(K+mgL); ratio 2.49998 | State overwrite alone hides base acceleration, so the code adds `qfrc_applied = (M+m)·a` (`coexistence.py`). That is reasonable but changes the spec recipe; document it in REPRODUCE |
| C-229 | GZ | OK | bit-exact | PASS | yes; teleport frame-carry lane = 1.0 (spec-expected gz behavior) | peaks equal the reference to 1e-6; ride 8e-7 m | — |
| D1 | MJ | OK | bit-exact | PASS | **partly**. Ramp law agrees at k ≥ 1e6. Isaac lag at 1e4 / 1e5 (−51 / −5%) and its inert FF differ; the stated dt-regime reason fits ωₙ·dt = 1.7–5 at 1/60 s | noFF lag = 2v√(m/k) to 1e-12; FF 1e-12; back-off +9.5 / +6.5 / +5.2 / **+21.8%** | The 1e7 point passes only through the spec's 2e-4 mm floor; slope −0.987 |
| D1 | GZ | OK | bit-exact | PASS | partly (as MJ) | back-off = μmg/k to 1e-5; slope −1.000002 | — |
| D2 | MJ | OK | bit-exact | PASS | **NO**. Isaac's payload slips 154–204 mm at k ≥ 1e5; MJ / GZ deliver with lag < 1e-3 mm. Isaac's own fine-dt control (dt = 1/240: 0.0008 / 18.7 / 151.5 / 243.7 mm) supports "dt artifact" at 1e5, only partly at 1e6, and not at 1e7 (slip grows). The label rests on the ports, not on Isaac evidence | lag ≤ 1.8e-7 mm; noFF error within 0.03% of the reference; FF −3.8 / −3.0 / +1.8 / **+9.4%** | The 1e7 FF point sits near the ±10% edge |
| D2 | GZ | OK | ~exact (1e-8) | PASS | **NO** (as MJ) | FF −6.19% at every k | My own semi-implicit-Euler sim of the explicit PD reproduces Gazebo exactly (0.152873 mm), and my continuous ODE gives 0.16296. So −6.2% is the discretization of the explicit drive at ωₙ·dt ≈ 0.07, not a defect |
| D1-viz | MJ | Partial | byte-identical PNG / MP4 | PASS numerically | n/a | all 64 frames pass thresholds; 56 steady frames ≤ 1.4% off the law; gap 1.18–1.38 px vs 1.15–1.32 expected at 1e4; < 0.15 px at 1e6 | Gap is measured as marker-at-cmd minus marker re-rendered at actual. That is not the plate-face colour segmentation that spec (c) asks for |
| D1-viz | GZ | OK | bit-exact | PASS numerically | n/a | real plate / marker segmentation; but at 1e6 it measures 0.64–0.74 px vs 0.13 expected (≈ 0.6 px bias); only 12 / 64 frames (pre-contact) are law-checked; min channel std 10.88 (limit 10) | — |
| #209 | MJ | OK | bit-exact | PASS | yes | 148 / 2 / 1 / 5; pose and dim error 0; NDC inside; luminance 88.7, non-black 0.599 | I viewed the frame: correct scene, black sky, minor shadow acne |
| #209 | GZ | OK (dome mapped to ambient, counted as a light) | bit-exact | PASS | yes | luminance 162, non-black 1.0 | I viewed the frame: correct scene |
| #94 | MJ | OK | bit-exact | PASS | yes | track 1.17e-7 m, 4.5e-7°; pallet 4.76 m; all settle < 2e-10 m/s | — |
| #94 | GZ | OK (G1 chassis) | bit-exact | PASS, with caveat | yes | graded on joint-space error 5.5e-12 m; the chassis link world-pose error is **1.13e-6 m (> 1e-6)** | The repo attributes the link-pose excess to ECM quantization. I verified the 1e-6 pose-update tolerance in gz-sim 8.11 Physics.cc, so the joint-space metric is the honest one; the docs should say why |

**Visual checks I did myself** (ffmpeg crops and zooms of D1 frame 20 / 06 at k = 1e4 vs 1e6, both engines):
- The 8 mm gap at 1e4 is about 1.3 px at 960 × 540. Even at 6× zoom it is a 0–1 px sliver, barely different from 1e6.
- So "visible gap at 1e4, none at 1e6" is met numerically but is not perceptible in the video.

## Disagreements with the spec or with the repos' reports

1. **B-218 μ = 1.0 is a bad acceptance point, and MuJoCo only passes it by grid placement.**
   - A cube has half-width b = 0.1 and COM height h = 0.1, so μ = 1 = b/h is exactly the tipping threshold.
   - MuJoCo's payload pitches 39–95° at 0.85–0.86·vc. Its failure set is non-monotonic (0.88 / 0.89 fail, 0.895 carried), and its carried slip is +14% at 0.86·vc.
   - The spec attributes Isaac's −10..−15% at μ = 1 to "a PhysX friction-patch artifact". μ = b/h makes this point ill-conditioned: MuJoCo tumbles and DART does not (my fine grid: −0.24% slips, monotonic). The pinned Isaac B-218 JSON has no orientation data, so Isaac's cause is unresolved.
   - The MuJoCo report says "PASS". I consider MuJoCo B-218 a FAIL at μ = 1 in substance.
2. **B-220, Gazebo teleport lane:** no push at all (3 µm). Both repos' roll-up says "All engines show the law". It should say "Gazebo static-model teleport does not push (DART). Isaac and MuJoCo do."
3. **Gazebo L2 recipe.** The spec makes G1 primary and G2 the cross-check. Gazebo uses G2 for P0, B-215, B-218 and B-220 and G1 for C-221, C-229 and #94. Its own trial shows G1 failing the B-220 plate error (2.0e-4 m), which the spec says to report as a finding. COMPARISON documents this; REPRODUCE does not state it as a spec deviation. And G1 was never P0-probed.
4. **A-212 artifact attribution.** Gazebo's native-spring matched record uses DART's implicit spring and damper at dt = 1/60. It gives exactly mg/k: 0.0981 mm at 1e6, against Isaac's 0.0379 mm, and is damping-independent. "Implicit drive at dt = 1/60" alone therefore does not explain Isaac's undershoot. The cause is PhysX-specific, perhaps TGS drive handling. The label wording in §0.1 / COMPARISON should say "PhysX drive artifact".
5. **Spec numeric slips.**
   - Isaac A-212 log-log slope is −1.156 (least squares) or −1.178 (end-to-end), not −1.33. Isaac still fails (b).
   - The spec expects DART loop-weld give of 1e-6..1e-4. DART reads exactly 0: a hard Dantzig weld, at gz readout resolution.
   - The spec expects MuJoCo state-overwrite pose error < 1e-9. The repo gets 6.9e-7 because of its velocity choice.
6. **Effective carry length.** Both engines fail at ≈ 0.95·vc for μ = 0.5 and 1.0, which corresponds to L ≈ 1.0 m (COM over the trailing edge), not the spec's 1.1 m. It is still within ±10%, but the "slack" in L = 1.1 is not physical.
7. **D1-viz gap.** MuJoCo's gap measurement is not plate-face segmentation. Gazebo's segmentation has a ≈ 0.6 px floor. Neither image shows a humanly visible gap; the spec's camera framing cannot show 8 mm.
8. **COMPARISON Isaac-matched tables print diverged runs as deviations.** Examples:
   - Gazebo explicit PD at k ≥ 1e5 reads −33.33 mm droop and 166.7 mm drift.
   - In Gazebo's COMPARISON, MuJoCo at 1e6 reads 299.67 mm and 1.13e8 drift, while MuJoCo's own COMPARISON shows N/A.
   - A note under the A-212 matched table says "The explicit proportional drive reproduces mg/k under each damping factor", directly beside explicit-PD values of −33.33 mm.
9. **Gazebo legacy `test/results/isaac-matched/*.json` (top level)** uses the plugin's `implicit_mass` force: (k(q*−q−dt·v) + d(v*−v)) / (1 + dt(d + dt·k)/M). That formula omits gravity and load from the implicit solve, so static droop is biased by 1 + dt·d/M + dt²k/M. At k = 5000 that is 1.884, giving 36.97 mm vs the exact 19.62 mm (I recomputed the factor exactly). COMPARISON correctly uses `native-spring` / `explicit-pd`, but the biased files remain committed and are described only as an "earlier approximation".

10. **Gazebo D1-viz MP4 path can go stale.** The Gazebo image has no ffmpeg (`which ffmpeg` → none). My fresh-image re-run therefore did not regenerate `D1-side-by-side.mp4` (not retained) (its mtime is from the clone, 09:31; the PNGs and GIF are from the run, 09:41). Yet the JSON still points `mp4` at the old file, because the driver only checks `mp4.exists()`. Delete the old MP4 before encoding, or record `mp4: null` when no encoder ran.

## Ranked real problems and concrete fixes

1. **MuJoCo B-218 μ = 1.0 law not demonstrated (false PASS risk).** Pick one fix and record the choice in the spec:
   - (a) Add the fine grid {0.86..0.89}·vc (or 0.01 steps) and report the item as FAIL at μ = 1, with the tipping evidence (pitch trace); or
   - (b) amend the spec so the μ = 1 point uses a payload with b/h > 1 (e.g. 0.3 × 0.3 × 0.1 m slab), or drop μ = 1, and re-run all three engines; and
   - in both cases, record max payload pitch per case and treat "carried" with \|pitch\| > 10° as not a Coulomb slide.
2. **Gazebo B-220 teleport does not push.** Fixes:
   - Report it in the B-220 notes and the roll-up as an engine deviation.
   - Investigate a non-static, kinematically commanded teleport body (non-static model + WorldPoseCmd with zero velocity cmd), which would be the PhysX `setGlobalPose` analog. Keep the static version as evidence.
   - Spec: state that DART static-model teleports do not resolve overlap.
3. **Gazebo recipe deviation (G2 primary, G1 un-probed).** Fixes:
   - Add a G1 servo lane to P0 (it is what C-221, C-229 and #94 rely on), with the same ±10% / 5% gates.
   - State the G1→G2 switch and its evidence in REPRODUCE §P0 / B-215 / B-218 / B-220.
4. **Readout-resolution blind spots in Gazebo.** gz-sim publishes link pose and velocity only when they change by more than 1e-6. Fixes:
   - State this in REPRODUCE.
   - Grade static gives (C-221) and tracking (#94) from joint coordinates or a physics-side read-back, not ECM `WorldPose`.
   - Mark C-221 static give as "< 1e-6 (resolution)" rather than 0.
5. **D1-viz evidence quality.** Fixes:
   - MuJoCo: measure the gap by segmenting the plate face and the marker in the same image, as spec (c) says.
   - Gazebo: law-check contact frames too, not just the 12 pre-contact frames, and report the ≈ 0.6 px segmentation floor.
   - Both: add a zoomed inset (e.g. 8× crop around the marker) so the 1e4 gap is actually visible.
6. **Comparison hygiene.** Fixes:
   - Print "unstable / diverged" instead of numbers for diverged Isaac-matched runs, in both COMPARISONs.
   - Fix the contradictory explicit-PD sentence.
   - Delete the biased top-level Gazebo `isaac-matched/*.json` legacy records, or label the bias. The plugin's `implicit_mass` path should add the gravity/load term (+dt·(d + dt·k)·g·M_eff/M) or be removed.
7. **Minor.**
   - MuJoCo B-215: use the finite-difference velocity (q(t+dt) − q(t))/dt in the overwrite so pose error drops to about 1e-10 (it now sits at 69% of the threshold).
   - MuJoCo D1 k = 1e7 back-off (+21.8%) and D2 FF k = 1e7 (+9.4%) sit at the tolerance edge. Consider a finer dt or document the margin.
   - Re-record the Gazebo `A-216.json` and `isaac-matched/A-212.json` at HEAD so their schema matches the code.
   - Document in MuJoCo REPRODUCE that C-229 adds a generalized feed-forward force to the state-overwrite base.

## Appendix: reproducible evidence for my own probes

Run each from a fresh clone at the SHAs above. Images: MuJoCo is `docker build --target headless --build-arg TEST_TOOLS_IMAGE=<test-tools tag> -t claude-physverify/mujoco:main-065da2a .` in `mujoco@065da2a`; Gazebo is the same in `gazebo@941f33f`. Probe scripts are mounted read-only at /probe.

### A. MuJoCo B-218, μ = 1 fine grid and pitch (`mujoco_physics_test@48435ab` mounted at /work)

```bash
docker run --rm --user 0:0 -v "$PWD:/work" -v "$PROBE:/probe:ro" -w /work --entrypoint /opt/mujoco-venv/bin/python claude-physverify/mujoco:main-065da2a /probe/mj_b218.py   # then mj_b218b.py
```
```python
import sys, math
sys.path.insert(0, "/work/src/script")
from common import contact_runs as cr, laws
vc = laws.critical_speed(1.0, 1.1)
print("vc", vc, "0.9vc", 0.9*vc)
for f in (0.86, 0.87, 0.88, 0.89, 0.895, 0.9):
    r = cr.carry_trial(1.0, f*vc, "velocity", plate_impedance=cr.CARRY_SOLIMP)
    print(f"f={f} v={f*vc:.4f} carried={r['payload_carried']} z={r['payload_final_z_m']:.3f} lag={r['lag_m']:.4f} slip_pred={r['predicted_slip_m']:.4f}")
# trace pitch for 0.9 vc
import mujoco, numpy as np
rows=[]
def frame(tick, model, data):
    c = model.body("cube").id
    q = data.xquat[c]; pitch = math.degrees(2*math.atan2(q[2], q[0]))
    rows.append((tick, float(data.xpos[c,0]), float(data.xpos[c,2]), pitch))
r = cr.carry_trial(1.0, 0.9*vc, "velocity", plate_impedance=cr.CARRY_SOLIMP, frame=frame)
for t,x,z,p in rows[:40:2]: print(f"t={t/1000:.3f}s x={x:.4f} z={z:.4f} pitch={p:.2f}")
# elliptic/default compare at same speed: default impedance
r2 = cr.carry_trial(1.0, 0.9*vc, "velocity")
print("default impedance 0.9vc carried", r2['payload_carried'], r2['lag_m'])
print("check failed>=0.9*pred exact:", 0.9*vc, round(vc*0.9,9), (vc*0.9) >= 0.9*vc)
```
```python
import sys, math
sys.path.insert(0, "/work/src/script")
from common import contact_runs as cr, laws
for mu,f in ((1.0,0.6),(1.0,0.85),(1.0,0.86),(1.0,0.895),(0.5,0.9),(0.5,0.95),(0.2,0.9)):
    vc = laws.critical_speed(mu, 1.1); pk=[0]
    def frame(t, model, data):
        q = data.xquat[model.body("cube").id]
        pk[0] = max(pk[0], abs(math.degrees(2*math.atan2(q[2], q[0]))))
    r = cr.carry_trial(mu, f*vc, "velocity", plate_impedance=cr.CARRY_SOLIMP, frame=frame)
    print(f"mu={mu} f={f} carried={r['payload_carried']} lag={r['lag_m']:.4f} pred={r['predicted_slip_m']:.4f} max|pitch|(every 40 ms)={pk[0]:.1f} deg")
```
Output (mj_b218.py; pitch trace abridged to every 2nd printed row):
```
vc 4.6456431201718456 0.9vc 4.181078808154661
f=0.86 v=3.9953 carried=True z=0.800 lag=0.9311 slip_pred=0.8136
f=0.87 v=4.0417 carried=True z=0.800 lag=0.9480 slip_pred=0.8326
f=0.88 v=4.0882 carried=False z=0.100 lag=15.0020 slip_pred=0.8518
f=0.89 v=4.1346 carried=False z=0.100 lag=16.5629 slip_pred=0.8713
f=0.895 v=4.1579 carried=True z=0.800 lag=0.8334 slip_pred=0.8811
f=0.9 v=4.1811 carried=False z=0.100 lag=17.0921 slip_pred=0.8910
t=0.000s x=0.0002 z=0.8001 pitch=-0.01
t=0.160s x=0.1342 z=0.8065 pitch=-1.65
t=0.320s x=0.5275 z=0.8231 pitch=-14.51
t=0.480s x=1.1154 z=0.8414 pitch=-43.74
t=0.720s x=2.0222 z=0.8075 pitch=-85.52
t=0.960s x=2.9038 z=0.6983 pitch=-153.21
t=1.200s x=3.7786 z=0.1169 pitch=-173.97
t=1.440s x=3.8133 z=0.0999 pitch=-180.00
default impedance 0.9vc carried False 16.694311978850386
```
Output (mj_b218b.py):
```
mu=1.0 f=0.6 carried=True lag=0.3785 pred=0.3960 max|pitch|(every 40 ms)=5.4 deg
mu=1.0 f=0.85 carried=True lag=0.7214 pred=0.7947 max|pitch|(every 40 ms)=39.0 deg
mu=1.0 f=0.86 carried=True lag=0.9311 pred=0.8136 max|pitch|(every 40 ms)=95.2 deg
mu=1.0 f=0.895 carried=True lag=0.8334 pred=0.8811 max|pitch|(every 40 ms)=38.7 deg
mu=0.5 f=0.9 carried=True lag=0.8991 pred=0.8910 max|pitch|(every 40 ms)=1.3 deg
mu=0.5 f=0.95 carried=False lag=13.0961 pred=0.9927 max|pitch|(every 40 ms)=91.0 deg
mu=0.2 f=0.9 carried=True lag=0.9070 pred=0.8910 max|pitch|(every 40 ms)=0.1 deg
```

### B. Gazebo B-218, μ = 1 fine grid (`gazebo_physics_test@7a7be47` at /work, plugin built into /work/build)

```bash
docker run --rm --user 0:0 -v "$PWD:/work" -v "$PROBE:/probe:ro" -w /work --entrypoint bash claude-physverify/gazebo:main-941f33f -ec 'source /opt/ros/jazzy/setup.bash; python3 /probe/gz_b218.py'
```
```python
import sys
sys.path.insert(0, "/work/src/script")
from common import kinematic, laws
vc = laws.critical_speed(1.0, 1.1)
fs = (0.86, 0.87, 0.88, 0.89, 0.92, 0.97, 0.99)
rows = kinematic.carry_measure([("velocity", 1.0, f*vc) for f in fs], 1, 5)
for f, r in zip(fs, rows):
    print(f"f={f} carried={r['payload_carried']} lag={r['lag_m']:.4f} pred={r['predicted_slip_m']:.4f} rel={r['lag_m']/r['predicted_slip_m']-1:+.4f}")
```
```
f=0.86 carried=True lag=0.8116 pred=0.8136 rel=-0.0025
f=0.87 carried=True lag=0.8306 pred=0.8326 rel=-0.0024
f=0.88 carried=True lag=0.8498 pred=0.8518 rel=-0.0024
f=0.89 carried=True lag=0.8692 pred=0.8713 rel=-0.0024
f=0.92 carried=True lag=0.9353 pred=0.9310 rel=+0.0046
f=0.97 carried=False lag=19.6990 pred=1.0350 rel=+18.0330
f=0.99 carried=False lag=20.8909 pred=1.0781 rel=+18.3773
```

### C. Independent references (plain python3, no repo code)

A-216, exact ZOH (matrix exponential) of I·θ'' + D·θ' + K·θ = K·r, same command sequence. Output: `500 31.06375 / 44.27388`, `5000 9.85308 / 13.96868`, `50000 3.08359 / 4.36427` (RMS / max, mrad).
```python
import math
def mexp(A,t):
    # 2x2 exp via Taylor with scaling-squaring
    s=0; n=max(abs(x) for r in A for x in r)*t
    while n>0.5: n/=2; s+=1
    M=[[A[0][0]*t/2**s,A[0][1]*t/2**s],[A[1][0]*t/2**s,A[1][1]*t/2**s]]
    E=[[1,0],[0,1]]; T=[[1,0],[0,1]]
    for k in range(1,20):
        T=[[sum(T[i][l]*M[l][j] for l in range(2))/k for j in range(2)] for i in range(2)]
        E=[[E[i][j]+T[i][j] for j in range(2)] for i in range(2)]
    for _ in range(s): E=[[sum(E[i][l]*E[l][j] for l in range(2)) for j in range(2)] for i in range(2)]
    return E
for K in (500,5000,50000):
    I=0.1; D=2*math.sqrt(K*I); dt=1e-4
    A=[[0,1],[-K/I,-D/I]]; E=mexp(A,dt)
    # ZOH input: x' = A x + b r, b=[0,K/I]; equilibrium for constant r is x=[r,0]
    # exact: x_{n+1} = E (x_n - [r,0]) + [r,0]
    x=[0.0,0.0]; cmd=[0.5]*30000+[0.0]*5000+[0.5*math.sin(math.pi*i*dt) for i in range(40000)]
    errs=[]
    for i,r in enumerate(cmd):
        y=[x[0]-r,x[1]]; x=[E[0][0]*y[0]+E[0][1]*y[1]+r, E[1][0]*y[0]+E[1][1]*y[1]]
        if i>=35000: errs.append(r-x[0])
    rms=math.sqrt(sum(e*e for e in errs)/len(errs))*1000
    print(K, 'rms_mrad %.5f max %.5f'%(rms, max(map(abs,errs))*1000))
```
D2, carrier error with m_eff = 2 kg and d = 2√(k·1). Output: k = 1e4 FF semi-implicit 0.152873 (equals Gazebo exactly), continuous 0.162964 (equals the repo reference); noFF 37.4205 / 37.4279. k = 1e5: FF 0.0152873 / 0.0162964. k = 1e6: FF 0.00152873 / 0.00162964.
```python
import math
def prof(t):
    t=min(max(t,0),5)
    if t<=2.5: return .75*t*t/2,.75*t
    r=5-t; return 4.6875-.75*r*r/2,.75*r
def semi(k,dt,ff,m=2.0,ms=1.0,T=7):
    d=2*math.sqrt(k*ms); x=v=0; mx=0; n=round(T/dt); tmx=0
    for i in range(n):
        t=i*dt-1; xs,vs=prof(t)
        F=k*(xs-x)+d*((vs if ff else 0)-v)
        v+=dt*F/m; x+=dt*v
        xe,_=prof((i+1)*dt-1)
        if abs(xe-x)>mx: mx=abs(xe-x); tmx=(i+1)*dt-1
    return mx*1000,tmx
def cont(k,ff,m=2.0,ms=1.0,h=None):
    # continuous error ODE: m e''+d e'+k e = m a + (d v if noFF), RK4 with forcing piecewise per substep
    d=2*math.sqrt(k*ms); h=h or 0.02/math.sqrt(k/m); e=w=0; t=0; mx=0; tmx=0
    def f(t,e,w):
        a=.75 if 0<t<2.5 else -.75 if 2.5<=t<5 else 0
        _,vs=prof(t); return w,(m*a+(0 if ff else d*vs)-d*w-k*e)/m
    while t<5.5:
        k1=f(t,e,w);k2=f(t+h/2,e+h/2*k1[0],w+h/2*k1[1]);k3=f(t+h/2,e+h/2*k2[0],w+h/2*k2[1]);k4=f(t+h,e+h*k3[0],w+h*k3[1])
        e+=h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); w+=h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); t+=h
        if abs(e)>mx: mx=abs(e); tmx=t
    return mx*1000,tmx
for k in (1e4,1e5,1e6):
    dt=min(1e-3,0.1/math.sqrt(k))
    print(f"k={k:.0e} FF semi={semi(k,dt,True)} cont={cont(k,True)} | noFF semi={semi(k,dt,False)} cont={cont(k,False)}")
```

### D. Re-run diff

`tools/jdiff.py <committed results dir> <rerun dir>` compares every numeric leaf. It ignores timestamp, git_sha, image, engine_version, artifacts and driver, plus path-like strings. Result: MuJoCo 16/16 with 0 diffs, isaac-matched 14/14 with 0 diffs. Gazebo has 0 numeric diffs except D2 (max relative 1.9e-8) and field additions in A-216; isaac-matched 11 + 2 have 0 numeric diffs.

### E. Visual extraction

I used `jrottenberg/ffmpeg:7.1-ubuntu` to extract and view frames:
- Gazebo `D1-side-by-side.mp4` (not retained) (1280×360, 32 frames) at 1.5 s and 3.0 s: HUD, green marker and plate are present, and the cube is pushed. The gap is not discernible.
- MuJoCo `D1-viz.mp4` (not retained) (1920×540, 32 frames) at 2.5 s: same.
- MuJoCo `B-218.mp4` (not retained) (640×360, 375 frames) at frames 30, 120, 200, 300 and 370: "Below critical 2.96 m/s, payload on plate" (0.9·vc, μ = 0.5); "Above critical 3.61 m/s, payload off plate"; "Teleport control 1.80 m/s, payload off plate" (the cube is left behind and falls). This matches the claim.
- I also viewed the D1 PNGs at 6× crop (k = 1e4 vs 1e6) and both #209 frames.

Isaac-cell provenance: 2156 Isaac cells in the two matched tables; 2126 appear verbatim (5 significant figures) in the pinned JSON. The other 30 are adapter-derived quantities: log-log slope, settled = −sag, step→seconds, ζ = 7.5694, ratios.

## Archived evidence

- [`mj-runall.log`](evidence/claude-phys/mj-runall.log)
- [`mj-matched.log`](evidence/claude-phys/mj-matched.log)
- [`mj-viz.log`](evidence/claude-phys/mj-viz.log)
- [`frames/v_mjd1.png`](evidence/claude-phys/frames/v_mjd1.png)
- [`frames/mj-zoom.png`](evidence/claude-phys/frames/mj-zoom.png)
- [`frames/mj-1e4-20.png`](evidence/claude-phys/frames/mj-1e4-20.png)
- [`frames/mj-1e6-20.png`](evidence/claude-phys/frames/mj-1e6-20.png)
- [`frames/v_mjb218_strip.png`](evidence/claude-phys/frames/v_mjb218_strip.png)
- [`frames/mjd1.mp4`](evidence/claude-phys/frames/mjd1.mp4)
