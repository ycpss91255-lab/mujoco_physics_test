# R6 physics re-verification (Claude)

Fresh GitHub clones on 2026-12-08, scratch [evidence/claude-r6/](evidence/claude-r6/). Nothing written to GitHub.

| Repository | Verified main SHA |
|---|---|
| gazebo_physics_test | `a40797f39344fe22a63a4f454eb611403a8f2e1e` (merge of PR #7 `fix/cleanup-r6`) |
| mujoco_physics_test | `224441e61ce3251fa9d1129bf4236aed57ac94b5` (merge of PR #7 `fix/cleanup-r6`) |
| gazebo | `4f5bb783c0c41cfa233bec6954283f23aea5fc7d` |

Image: `claude-r6verify/gazebo:headless` (`sha256:ef3b850e…`, `--target headless`, `TEST_TOOLS_IMAGE=scratch`, label `owner=claude-r6verify`), Gazebo Sim 8.11.0 / gz-physics 7.6.0. Removed afterwards; no containers or images with that label remain.

Frozen evidence revisions cited by the R6 reports: Gazebo `d746657`, MuJoCo `bea1736` (the `fix:` commits on each branch). `git diff --stat <frozen> HEAD -- test/results` is empty in both repos.

| Item | Status | Evidence |
|---|---|---|
| 1. (N2) gazebo `run_all.py` produces `B-220-teleport.json` | FIXED | `run_all.py` now calls `b220_teleport.record(directory / "B-220-teleport.json")` after B-220 (law lane only, not `--isaac-matched`). In a scratch copy, inside the main-built image: plugin built, then `python3 src/script/run_all.py --item B-220 --out-dir out/b220` exited 0 ("B-220: PASS"), ran all 10 configurations and wrote both `B-220.json` and `B-220-teleport.json`. Every lane's `cube_displacement_m` in all 10 configurations is bit-identical to committed `test/results/B-220-teleport.json`: bullet-featherstone-1ms static 1.1804027557 m (−1.083% vs Isaac), dart-1ms static 2.9699e-6 m, dynamic 2.5865e-6 m. Log: [`logs/gz-b220-runall.log`](evidence/claude-r6/logs/gz-b220-runall.log). Output: `gz-run/out/b220/` (not retained). |
| 2. (N2) compare tools fail loudly when a required peer artifact is missing | FIXED | The `is_file()` fallbacks are gone (Gazebo `tools/compare.py` render, MuJoCo `tools/compare.py` main). In scratch copies I moved `test/results/B-220-teleport.json` out of the Gazebo results. Gazebo `tools/compare.py --peer <mujoco bea1736>/test/results` exited 1 with `FileNotFoundError …/B-220-teleport.json`. MuJoCo `tools/compare.py --peer <gazebo-without-teleport>/test/results` exited 1 with the same error. Neither wrote its `--out` file. With the default `--out`, `doc/COMPARISON.md` stayed unmodified (git status shows only my deletion), because the read happens before `write_text`. Logs: [`logs/gz-miss.log`](evidence/claude-r6/logs/gz-miss.log), [`logs/mj-miss.log`](evidence/claude-r6/logs/mj-miss.log). New unit tests cover this: `test_render_rejects_missing_b220_teleport` and `test_main_rejects_peer_missing_b220_teleport`. |
| 3. (N3) B-220 roll-up cell states both facts | FIXED | Committed in both reports: "Gazebo Bullet Featherstone static pose-only teleport matches Isaac displacement within 5% at 1 ms. The default DART pose-only lane moves the cube ~3 µm (engine/solver dependent). The 60 Hz trials do not agree." The ~3 µm value is computed from `dart-1ms` static (2.97 µm), not hard-coded. |
| 4a. COMPARISON roll-ups byte-identical | FIXED | The `## Roll-up` sections in the two committed `doc/COMPARISON.md` files are byte-identical: 20 lines, 2109 chars, sha256 `d1609204e72f…a534`. Regenerating Gazebo from main with `--peer` = MuJoCo `bea1736` reproduces the committed file byte for byte. Regenerating MuJoCo from `bea1736` tools with `--peer` = Gazebo `d746657` (`--hardware "AMD Ryzen 9 5950X, x86-64 Linux"`) also reproduces its committed file byte for byte. Regenerated from main, it differs only in the self-SHA line (224441e instead of bea1736). |
| 4b. `laws.py` identical | FIXED | Both `src/script/common/laws.py` files have sha256 `22e07df1b83b…580e6a`. That matches Gazebo `test/laws.sha256`, the MuJoCo CI check and `shared/LAWS_READY_R5`. laws.py is unchanged in R6. |
| 4c. (N1) frozen SHAs consistent | FIXED | Gazebo header: "MuJoCo peer revision `bea1736…`". MuJoCo header: its own line cites `bea1736…` and the Gazebo line cites `d746657…`. Both reports therefore cite the same MuJoCo SHA, and `test/results` is identical between those SHAs and main. Gazebo's report has no self-SHA header line, only per-recording revisions. Note: `codex-handoff/shared/` (not retained) has no `*_R6_FROZEN` marker. |
| 5a. Unit tests | FIXED (pass) | Fresh clones on host Python 3.14, pytest 8.3.5. Gazebo (`PYTHONPATH=src/script`): 104 passed. MuJoCo: 90 passed, 2 skipped. Working trees stayed clean. |
| 5b. CI on main | FIXED (green) | Gazebo run 47984870377 on `a40797f` is success (py-compile, unit, plugin-build, commit-attribution, ci-rollup). MuJoCo run 47984614708 on `224441e` is success (py-compile, unit, commit-attribution, ci-rollup). |

No item is STILL OPEN or REGRESSED.

## Observations (not defects)

- The DART sentence is appended only when a `dart-1ms` trial is present (`if dart:`). If an evidence file lacks that trial, the sentence is dropped silently. If the file has no lane within 5%, the cell uses the generic law text. Both cases are data-driven, not a missing-file fallback.
- On this rootless Docker host the image user (uid 1000) cannot write the bind mount, so I ran the container with `-u 0`. This is environment-specific; the REPRODUCE recipe is not affected.

## Evidence (scratch)

- `logs/gz-build.log` (not retained), [`logs/gz-b220-runall.log`](evidence/claude-r6/logs/gz-b220-runall.log), [`logs/gz-miss.log`](evidence/claude-r6/logs/gz-miss.log), [`logs/mj-miss.log`](evidence/claude-r6/logs/mj-miss.log)
- `gz-run/out/b220/B-220.json`, `gz-run/out/b220/B-220-teleport.json`
- `out/gz-COMP.md` (not retained), `out/mj-COMP.md` (not retained) (from main), `out/mj-COMP-frozen.md` (not retained) (from bea1736)
- Frozen checkouts: `gz-base` (d746657), `mj-base` (bea1736). Missing-artifact copies: `gz-miss`, `mj-miss`.

## Archived evidence

- [`logs/mj-miss.log`](evidence/claude-r6/logs/mj-miss.log)
- [`logs/gz-miss.log`](evidence/claude-r6/logs/gz-miss.log)
- [`logs/gz-b220-runall.log`](evidence/claude-r6/logs/gz-b220-runall.log)
