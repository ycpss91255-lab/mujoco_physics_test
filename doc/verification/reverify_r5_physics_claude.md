# R5 physics re-verification (Claude)

I made fresh GitHub clones on 2026-12-08 and wrote nothing to GitHub. The scratch directory is
[evidence/claude-r5/](evidence/claude-r5/).

| Repository | Verified main SHA |
|---|---|
| gazebo_physics_test | `d5662f8fc5597dc556d67e1c8eaa4d32dbdf8eed` (merge of PR #6 `fix/cleanup-r5`) |
| mujoco_physics_test | `8ebea8128489c1233ff4a1380d9f5094a95eee30` (merge of PR #6 `fix/cleanup-r5`) |
| gazebo | `4f5bb783c0c41cfa233bec6954283f23aea5fc7d` |
| mujoco | `90801d5b27e3fbb60e2cb2e9fb5a6228e73019f7` |

I built the `headless` targets of gazebo and mujoco main with `TEST_TOOLS_IMAGE=scratch` and label `owner=claude-r5verify`:

- `claude-r5verify/gazebo:headless` (`sha256:7132458…`) runs Gazebo Sim 8.11.0, gz-physics 7.6.0 and DART.
- `claude-r5verify/mujoco:headless` (`sha256:95f66d4…`) runs MuJoCo 3.12.0.

I built the probe plugin inside the Gazebo image. The scratch mount supplied Pillow and FFmpeg. Afterwards I removed both images. No containers remain.

Frozen SHAs in `shared/` (not retained): Gazebo `689f4b4`, MuJoCo `132ccfe`. Both are ancestors on main. After the freeze, `test/results/` did not change in either repository (`git diff --stat <frozen> HEAD`). Gazebo changed only `doc/COMPARISON.md`. MuJoCo changed `doc/COMPARISON.md`, `tools/compare.py` and one unit test.

## Items

| Item | Status | Evidence |
|---|---|---|
| R5-1. Gazebo guide/REPRODUCE describes the shared B-218 rule | FIXED | The stale sentence in `gazebo_physics_test/doc/experiments/REPRODUCE.md` is gone: "max pitch through the first fall… 1.4° / 32.8°". Line 88 now states the shared rule. Tipping means absolute pitch >10° at first footprint loss (absolute centre separation >0.9 m), or the peak absolute pitch if the footprint never crosses that boundary. Event times are measured from carrier-motion start after warmup. This matches `laws.CarryTrace.observe` and `payload_regime`. A grep for the old wording over README.md, the three translated READMEs and all docs in both repos returned no hits. |
| R5-2a. One B-218 time origin (carrier motion start) in the shared event code | FIXED | `laws.CarryTrace` now takes `motion_start_s` and returns the normalized sample from `observe`. Gazebo `kinematic.carry_trace` passes `samples[0]` step·dt, the last settling sample. MuJoCo already used elapsed motion time. For every recorded event in each B-218 file I checked \|plate travel − v·t\| / (v·dt), using `plate_travel_m`, or center lag + payload travel for MuJoCo. Results: Gazebo law 168 events, max 0.000. MuJoCo law 181 events, max 0.343 (<1 step). Gazebo 1/60 s matched 70 events, max 0.000. MuJoCo matched 71 events, max 0.000. These hold for committed results and for my fresh reruns. Every `final_excursion.time_s` is 5.0 in both engines, versus 6 s (Gazebo) and 5 s (MuJoCo) in R4. |
| R5-2b. B-218 rerun in images built from gazebo/mujoco main | FIXED | Fresh law-lane B-218 in both images: all 63 pairs per engine have event times, `regime_pitch_deg` and the carried flag identical to the committed JSON. The same holds for all 30 pairs per engine in the 1/60 s Isaac-matched lane. Classification at μ=1 (velocity recipe), law lane: Gazebo 21 slide / 0 tip, MuJoCo 13 slide / 8 tip. Matched lane: Gazebo 10/0, MuJoCo 5/5. These are the same as R4. For every pair with a footprint-loss event, I recomputed `regime_pitch_deg` = \|pitch at footprint loss\|: 0 mismatches in 38 + 41 law pairs and 14 + 14 matched pairs. |
| R5-2c. COMPARISON roll-ups and matched tables identical | FIXED | In the committed files, the `## Roll-up` sections are byte-identical. All 15 per-item "Isaac-matched measurements" fragments are identical, 1,364 table lines in total (keyed by item ID, because the headings use different separators). Regenerating Gazebo's report with `--peer` at MuJoCo frozen `132ccfe` reproduces the committed `doc/COMPARISON.md` byte for byte. Regenerating MuJoCo's report with `--peer` at Gazebo frozen `689f4b4` differs only in the local SHA and hardware string. Regenerating both sides against the opposite current main gives identical roll-ups and 1,364 identical matched lines. The roll-up regenerated from my fresh 16-item results of both engines is also identical, after supplying the committed `B-220-teleport.json` (see N2). |
| R5-2d. `laws.py` identical; LAWS_READY_R5 | FIXED | Both `src/script/common/laws.py` files and `shared/laws.py` have SHA-256 `22e07df1b83b7c3f3d1497155c92b9c9b014957ee9fb1d7ff86a35c494580e6a`. That value matches `shared/LAWS_READY_R5`, Gazebo `test/laws.sha256` and the MuJoCo CI checksum step. The only change is the `motion_start_s` normalization; the event predicates are unchanged. |
| B-220 Bullet Featherstone pose-only teleport reproduces ~1.18 m | FIXED (reproduces) | `common.b220_teleport --configuration bullet-featherstone-1ms` in my main-built image. The static carrier moves the cube 1.1804027557 m: −1.083% against Isaac 1.193331 m, within 5%, and bit-identical to the committed value. Plate peak speed is 0, plate max position error 6.07e-8 m, cube peak speed 0.400007 m/s, final z 0.150 m. The probe sends only `WorldPoseCmd` for a static `teleport` carrier (`Probe.cc:225-226`, `l2.py:34-37`). The dynamic plate gives 1.679 m with a 58.8 m/s plate speed, matching the committed value. Control run `dart-1ms` in the same image: 2.97 µm static and 2.59 µm dynamic, matching the committed values. |
| Main flow: full 16-item law suites | FIXED (pass) | `run_all.py --out-dir` exited 0 in both images. Each wrote 16 JSONs with `pass: true`, including B-218, B-220, D1-viz, #209 and #94. Unit tests: Gazebo 99 passed. MuJoCo 89 passed and 2 skipped (run in the mujoco image with git available). GitHub CI is green on both main merge SHAs. |

## New problems

- N1 (minor, docs): MuJoCo's `doc/COMPARISON.md` cites its own revision as `b3b844a`, not the frozen `132ccfe` that Gazebo cites. MuJoCo results are unchanged between the two, so the data is consistent. Only the cited SHAs differ between the two reports.
- N2 (minor, reproducibility): the B-220 roll-up cell depends on `B-220-teleport.json` being present in Gazebo's results directory. `run_all.py` does not produce that file; it comes from the separate `common.b220_teleport` run. Without it, MuJoCo's generator silently falls back to "Gazebo differs — … negligible displacement", so the roll-ups diverge. A regeneration from a fresh `run_all.py` directory without the attempt file would therefore produce a different roll-up.
- N3 (observation): the B-220 roll-up now reports agreement through the alternate Bullet Featherstone engine at 1 ms. The DART law lane still moves the cube about 3 µm, and at Isaac's 60 Hz neither engine agrees. The cell mentions the 60 Hz case but not that the default DART lane differs. B220_ATTEMPT.md allowed this wording, so I am not counting it as a defect.

No item is STILL OPEN or REGRESSED.

## Evidence (scratch)

- `logs/gz-law.log` (not retained), [`logs/mj-law.log`](evidence/claude-r5/logs/mj-law.log), `logs/gz-matched.log` (not retained), [`logs/b220.log`](evidence/claude-r5/logs/b220.log), [`logs/b220-dart.log`](evidence/claude-r5/logs/b220-dart.log), `logs/*-build.log` (not retained)
- `out/gz-law/` (not retained), `out/mj-law/` (not retained), `out/gz-matched/B-218.json` (not retained), [`out/mj-matched/B-218.json`](evidence/claude-r5/out/mj-matched/B-218.json), `out/b220-bf1ms.json` (not retained) (and `-trace.json`), `out/b220-dart1ms.json` (not retained)
- Regenerated comparisons: `out/gz-COMP-frozen.md` (not retained), `out/gz-COMP-main.md` (not retained), `out/mj-COMP-frozen.md` (not retained), `out/mj-COMP-main.md` (not retained), `out/mj-COMP-fresh.md` (not retained)
- Check scripts: `out/origin.py` (not retained) (time origin and regimes), `out/matched.py` (not retained) (matched-table equality), `out/b218.py` (not retained)

## Archived evidence

- [`logs/mj-law.log`](evidence/claude-r5/logs/mj-law.log)
- [`logs/b220.log`](evidence/claude-r5/logs/b220.log)
- [`logs/b220-dart.log`](evidence/claude-r5/logs/b220-dart.log)
- [`out/mj-matched/B-218.json`](evidence/claude-r5/out/mj-matched/B-218.json)
