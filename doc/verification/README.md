# Independent verification

These historical verdicts cover the MuJoCo physics test suite and its cross-engine comparisons. Later rounds record the disposition of earlier findings.

| Round | Verifier | Date | Items | Verdict summary | Round file |
|---|---|---|---|---|---|
| R2 | Claude | 2026-12-08 | 16 law items, Isaac-matched replay, B-218, D1-viz | Measurements reproduced. Flagged B-218 tipping and weak visual gap evidence. | [Verdict](physics_claude.md) |
| R2 | Codex | 2026-12-08 | 16 law items, matched comparisons, raw probes, render audit | Law measurements reproduced. Flagged comparison and grading gaps. | [Verdict](physics_codex.md) |
| R3 | Claude | 2026-12-08 | AM-1–AM-9, both law suites, D1-viz, comparison reports | Both law suites reproduced. The inset revealed the gap. Five new issues were reported. | [Verdict](reverify_physics_claude.md) |
| R4 | Codex | 2026-12-08 | R3 N1–N5, A-212, solver health, shared laws, 16 law items | Prior findings fixed. B-218 time origins still differed. | [Verdict](reverify_r4_physics_codex.md) |
| R5 | Claude | 2026-12-08 | B-218 timing, comparison tables, shared laws, B-220, 16 law items | Requested checks passed. Three B-220 and comparison findings were recorded. | [Verdict](reverify_r5_physics_claude.md) |
| R6 | Claude | 2026-12-08 | B-220 generation and missing input, roll-up, frozen SHAs, unit tests, CI | All tracked fixes verified. MuJoCo main CI was green. | [Verdict](reverify_r6_physics_claude.md) |
| R6 | Codex | 2026-12-08 | B-220 generation and missing input, roll-up, frozen SHAs, unit tests, CI | Confirmed all fixes, including exact roll-up reproduction and green main CI. | [Verdict](reverify_r6_physics_codex.md) |
