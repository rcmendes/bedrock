# Standards review: Orbit real-repo run (agent-judged)

Run on 2026-12-11. The review range was pinned after the fact to `a570dac4c4a66739d22a675fba22897682ad7592...d33b4294c6813e7d70cd6da635ffd0bc69c9e393`, the `HEAD~15...HEAD` range that matches the recorded 34 changed files and 16 reviewed Rust files. **Every finding here was judged by the reviewing agent, not by a person; a person still needs to check them.** This run shows what the agent reported on one real repository; precision on real repositories remains the open question. The planted runs show detectability, not precision.

## Original run

- Scope: 34 files changed, 16 Rust files reviewed.
- Findings: 10 findings (0 hard, 10 judgement), grouped into 6 ranked numbers.
- About half looked like noise from applying public-API rules to an application crate: RS-13 in 4 places, RS-09 in 2 places, and RS-10 on a serde configuration struct.
- Three RS-01 findings looked like true breaches to the reviewing agent:
  - `src/board_view/plan.rs:272`: stringly-typed `Reason.kind`.
  - `src/board_view/plan.rs:491`: a refusal selected by message text.
  - `src/ops.rs:905`: positional `String` pairs in `CloseSweep`.

## Focused rerun after the public-item clarification

The rerun used the same pinned range. All three cited RS-01 locations are in the diff, and the rerun confirmed the same 34 changed files and 16 Rust files (1,850 Rust insertions, 142 deletions).

The Orbit package has one explicit `[[bin]]` target, an implicit `src/lib.rs` used by that binary and its tests, no `[lib]` section, no workspace members depending on the lib target, and distribution through npm/installers rather than evidence of crates.io consumers. Under the clarified preset this is an internal `lib.rs`, so public-item rules do not apply.

- RS-13: no longer reported.
- RS-09: no longer reported.
- No additional formal findings were substantiated in this focused pass. The three RS-01 candidates remain agent-judged candidates for a person to check.

The rerun did not file tickets and did not ask the approval questions.
