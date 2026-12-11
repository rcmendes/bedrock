# standards-review on Orbit, with the "Trim noise" step

Read-only run; nothing in Orbit was edited, no tickets filed, no approval questions answered (step 5 not run).

## Scope

- Ref range `a570dac4c4a66739d22a675fba22897682ad7592...d33b4294c6813e7d70cd6da635ffd0bc69c9e393`, reviewed at d33b429. 34 files changed, 16 Rust files reviewed, 18 non-Rust files not reviewed by language rules (docs, CSS/JS/HTML assets, Cargo files). No generated or vendored files in the list.
- `docs/agents/layout.md` is missing: the fallback was used (one context at the repo root, presets for every detected language, no design profile).
- Glossary: `GLOSSARY.md` at the repo root read. `docs/agents/standards-decisions.md` does not exist: 0 findings skipped as remembered rejections. `docs/agents/issue-tracker.md` exists (tickets not filed; stopped at the report as instructed).
- Languages and profiles applied: Rust, preset `rust.md` (RS-01..RS-25). No design profile.
- Languages skipped: JavaScript (`src/board_view/assets/app.js`) has no preset or custom file; CSS and HTML are not code languages with a preset. Not reviewed.
- Review ran as two sub-agents (src: 11 files, tests: 5 files), since the group exceeds 10 files. The package is binary-only (`[[bin]]` only, no lib target), so the public-API rules (RS-05, RS-09, RS-11, RS-12, RS-13, RS-15, RS-16) were declared not applicable in the brief, per the preset's own "public" definition.
- Caveat: the tests sub-agent read the full diffs of `board_view`, `discovery`, `setup_conformance` but only skimmed the added bodies of `tests/policy.rs` and `tests/setup.rs`.

## Trimmed as noise

Trimmed as noise: 0. Nothing was dropped. Both findings are `medium` or `low`, which the skill says to keep; none was both high-confidence and clearly about a different kind of code.

## Structured list

| # | Rule | File | Lines | Quoted lines | Severity | Profile | Confidence |
|---|------|------|-------|--------------|----------|---------|-----------|
| 1 | RS-01 | src/board_view/plan.rs | 271-276 (constructions at 288, 293, 301, 312) | `/// `blocked`, `waiting` or `needs_human`.` / `pub kind: &'static str,` | judgement | Rust preset | medium |
| 2 | RS-02 | src/commands/init.rs | 658-667 | `fn visible_board_anchor(requested: &Path, explicit_target: bool) -> &Path {` | judgement | Rust preset | low |

## Ranked list

1. **RS-01, `Reason.kind` (src/board_view/plan.rs:271-276)** — judgement, one place; ranked first because it is the higher-confidence finding. The closed set `blocked | waiting | needs_human` is carried as a bare `&'static str`, compared and serialised by string, so a misspelt kind is not a type error. Confidence: medium. Recommended fix: replace `kind` with a small enum (serde-renamed to the same snake-case strings) so the JSON the board view consumes is unchanged.
2. **RS-02, `visible_board_anchor` (src/commands/init.rs:658-667)** — judgement, one place; a single `bool` selecting behaviour, called at four sites (two in the change, two in tests), so a weak breach (the rule targets several flags). Confidence: low. Recommended fix: if it grows a second flag, take an enum such as `Target::{Implicit, Explicit}`; otherwise leave it.

## Self-check

Scope was the ref range. Both findings quote real lines on changed code at d33b429 (line 274 `pub kind` and lines 658-667 confirmed by reading the file). No `off` rules, no skipped-language findings listed as findings, skipped languages listed above.

---

## Comparison with the earlier run (read only after writing the above)

Compared with `orbit-full-run.md` (4 findings: Reason.kind, CloseSweep tuples, FilePlan.link, FilePlan builder).

| Earlier finding | This run | Notes |
|---|---|---|
| #1 RS-01/RS-04 `Reason.kind` (plan.rs:272) | **Kept** (RS-01, medium) | Trim did not touch it. |
| #2 RS-01 `CloseSweep` tuples (ops.rs:905) | **Absent, not by trim** | The src reviewer never reported it, so it was not in the pool the trim step saw ("Trimmed as noise: 0"). This is a recall miss of the reviewer, not a wrong trim. Judged real by the earlier run. |
| #3 RS-02 `FilePlan.link` (setup.rs:247) | Absent, not by trim | Same: never reported. Earlier run called it borderline. |
| #4 RS-03 `FilePlan` (setup.rs:239) | Absent, not by trim | Same: never reported. Earlier run called it leaning noise (private plain-data struct), exactly the kind the trim step targets, but the reviewer did not raise it, so the step had nothing to trim. |
| (new) RS-02 `visible_board_anchor` (init.rs:658) | **Kept** (low) | The earlier run considered and rejected it (single bool, rule targets several). Kept here because the skill keeps `low`; arguably noise. |

Answer: no finding was wrongly trimmed, because the trim step removed nothing (0 trimmed). But no trimming was demonstrated either: the one noise-leaning candidate from the earlier run (FilePlan, RS-03) was never produced, and a real finding (CloseSweep) was lost upstream of the trim. So this run does not show the trim step removing noise, and it shows reviewer recall on the sub-agent path is lower than the inline path (2 findings vs 4; src reviewer ran 6 tool calls, tests reviewer 4 and skimmed two files).

Corrections to this run's own notes: the scope section said the package has no lib target. `src/lib.rs` does exist (auto-detected internal library target, per the earlier run), so the accurate statement is "internal lib target, not downstream-facing"; the public-API rules were still correctly treated as not applicable under the preset's definition of "public", and I did not verify `publish` intent beyond that.

To test the trim step properly, re-run with the reviewer brief encouraging recall (or inline review) so that a FilePlan-type finding is produced and the step can be seen to drop or keep it.

---

# Inline re-run (better recall)

Same scope, skill and rules as above, but this session read the diffs itself (all 11 src files and the test diffs, `git diff` at d33b429) instead of delegating to sub-agents. The skill allows inline review; the first run used two sub-agents and missed findings. Same exclusions: public-API rules (RS-05, RS-09, RS-11, RS-12, RS-13, RS-15, RS-16) do not apply, since the package ships as binaries and `src/lib.rs` is internal. Tests (tests/*.rs) read for the rules other than RS-08; `tests/policy.rs` and `tests/setup.rs` were skimmed by function and assertion shape rather than line by line, and nothing was found in any test file. 0 findings dropped as remembered rejections (no decisions file).

## Candidates raised, before the trim step

| # | Rule | Where | Confidence |
|---|------|-------|-----------|
| a | RS-01 | `Reason.kind: &'static str`, src/board_view/plan.rs:271-276 (built at 288, 293, 301, 312; compared at 356) | medium |
| b | RS-01 | `CloseSweep.closed` / `.suggested` as `Vec<(String, String)>`, src/ops.rs:905, 908 (destructured positionally as `(parent, trigger)` in src/commands/batch.rs `sweep` and src/mutation.rs `persist_close_sweep`) | medium |
| c | RS-02 | `visible_board_anchor(requested, explicit_target: bool)`, src/commands/init.rs:658-667 | low |
| d | RS-02 | `FilePlan.link: Option<PathBuf>` picks symlink vs file (`Action::Created if file.link.is_some()`), src/setup.rs:247 | high that it is noise |
| e | RS-03 | `FilePlan` gained `link`, forcing `link: None` into 10 existing struct literals, src/setup.rs:239 | high that it is noise |
| f | RS-04 / RS-10 | `ClosePolicy` has `pub` fields and its type keys are normalized in `Policy::from_config`, src/policy.rs:85 | high that it is noise |

## Trimmed as noise

Trimmed as noise: 3.
- RS-02, src/setup.rs:247 (`FilePlan.link`): an argument rule applied to a struct field, not a function argument.
- RS-03, src/setup.rs:239 (`FilePlan`): a construction/builder rule on a private plain-data struct inside the setup planner.
- RS-04 and RS-10, src/policy.rs:85 (`ClosePolicy`): field-privacy and invariant rules on a passive serde config struct of an internal target; its normalization is enforced where the Board loads it.

## Structured list

| # | Rule | File | Lines | Quoted lines | Severity | Profile | Confidence |
|---|------|------|-------|--------------|----------|---------|-----------|
| 1 | RS-01 | src/board_view/plan.rs | 271-276 | `/// `blocked`, `waiting` or `needs_human`.` / `pub kind: &'static str,` | judgement | Rust preset | medium |
| 2 | RS-01 | src/ops.rs | 905, 908 | `pub closed: Vec<(String, String)>,` / `pub suggested: Vec<(String, String)>,` | judgement | Rust preset | medium |
| 3 | RS-02 | src/commands/init.rs | 658-667 | `fn visible_board_anchor(requested: &Path, explicit_target: bool) -> &Path {` | judgement | Rust preset | low |

## Ranked list

All three are judgement, so spread decides, then cost.

1. **RS-01, `Reason.kind` (src/board_view/plan.rs:271-276)**: one type, four construction sites and a string comparison (`plan.rs:356`) that would silently change behaviour on a typo. Cheap fix. Confidence: medium. Fix: make `kind` a small enum serialised to the same snake-case strings; compare variants at 356.
2. **RS-01, `CloseSweep.closed`/`.suggested` (src/ops.rs:905, 908)**: two fields, two consumers destructuring `(parent, trigger)` by position; swapping them compiles. Cheap fix. Confidence: medium. Fix: replace the tuple with a struct that names `parent` and `trigger` (a full id newtype is out of scope, ids are `String` across the codebase).
3. **RS-02, `visible_board_anchor` (src/commands/init.rs:658-667)**: one place, a single `bool`; the rule targets several flags, so this is a weak breach. Confidence: low. Fix: an `Implicit`/`Explicit` enum if a second flag appears; otherwise leave it.

## Comparison of the three runs

| Finding | Earlier inline run | First run (sub-agents) | This inline run |
|---|---|---|---|
| `Reason.kind` (plan.rs:272) | reported (RS-01/RS-04) | kept, medium | kept, medium |
| `CloseSweep` tuples (ops.rs:905) | reported, real | not raised | kept, medium |
| `FilePlan.link` RS-02 (setup.rs:247) | reported, borderline | not raised | trimmed as noise |
| `FilePlan` RS-03 (setup.rs:239) | reported, leaning noise | not raised | trimmed as noise |
| `visible_board_anchor` RS-02 | considered, not reported | kept, low | kept, low |
| `ClosePolicy` RS-04/RS-10 | considered, not reported | not raised | trimmed as noise |

- **The trim worked as intended.** It removed the two findings the earlier run called leaning-noise and borderline (both `FilePlan`) plus one the earlier run also rejected (`ClosePolicy`), each under the skill's own examples (a construction rule on a private plain-data struct, an argument rule on a field).
- **No real finding was wrongly trimmed.** `Reason.kind` and `CloseSweep` both survived, with medium confidence.
- **The low-confidence kept finding.** `visible_board_anchor` is kept because the skill keeps `low`; the earlier run rejected it as a single-flag case, so it is the remaining likely-noise row.
- **The first run's recall gap was the sub-agent path.** With the same rules and trim step, reading inline recovered `CloseSweep`. The sub-agent briefs did not stop it, but those reviewers returned shallower coverage (6 and 4 tool calls).
- **Caveat.** One reviewer, one pass, model judgement; the trim calls in section "Trimmed as noise" are mine and unlabelled by a person.
