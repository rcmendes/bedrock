# standards-review on teramigo-api, inline, with the "Trim noise" step

Read-only run: nothing in teramigo-api was edited, no tickets filed, no approval questions answered (step 5 not run). Skill: the uncommitted working-tree `skills/standards-review/SKILL.md` with the trim step, plus `format.md` and `presets/rust.md`. No sub-agents: I read every Rust diff hunk myself, plus the surrounding code where a rule needed it (`encounter.rs` in full, `error.rs`, `outcome.rs`, the `Failure`/`domain_error!` macros, `Cargo.toml` of every crate).

## Scope

- Ref range `HEAD~3...HEAD`, reviewed at `ef0f9f9`. 23 files changed, 20 Rust files reviewed (572 added lines in the whole range). 3 non-Rust files not reviewed by language rules: `docs/errors.md`, `migrations/20261107000000_encounter_confirmed_at.sql`, `openapi.yaml`. No generated or vendored files in the list (`Cargo.lock` is not in the range).
- `docs/agents/layout.md` is missing: the fallback was used (one context at the repo root, presets for every detected language, no design profile). `docs/agents/issue-tracker.md` exists; tickets were not filed (stopped at the report). `docs/agents/standards-decisions.md` does not exist: 0 findings skipped as remembered rejections. No `GLOSSARY.md` at the repo root; the code's own terms (Encounter, Appointment, Practitioner, Practice) were used.
- Languages and profiles applied: Rust, preset `rust.md` (RS-01..RS-25). No design profile. Languages skipped: none among the reviewed files (YAML, SQL and Markdown have no preset and were not reviewed).
- Public-item rules (RS-05, RS-09, RS-10, RS-11, RS-12, RS-13, RS-15, RS-16), judged per crate under the clarified preset. The workspace is `members = ["crates/*"]` with `publish = false`, so no crate is published, but "public" also covers a workspace library crate other crates depend on:
  - `scheduling`, `practitioners`, `platform`, `publicpage`: lib crates; `app`, `financial`, `search` and `onboarding` depend on `scheduling` (and `app` on all four). Public-item rules apply to their `pub` items that cross a crate boundary.
  - `app`: has a lib target (`src/lib.rs`) and a `[[bin]]`; its only changes in range are under `crates/app/tests/` (integration tests). Public-item rules do not apply to test files.
  - Caveat: these crates are modules of one service (the manifest says the point is that "the compiler enforces the module graph"), so downstream consumption is internal. I applied the rules where another workspace crate does consume the item and kept the confidence at `medium` for that reason.

## Trimmed as noise

Trimmed as noise: 6 `low` findings dropped, none listed in the two lists below.

1. RS-02, `crates/app/tests/encounter_auto_close.rs:10`: `ended_slot(..., confirm: bool, hours: u8)` is a private test helper with a single `bool`; the rule is about several flags selecting behaviour in a function API.
2. RS-13, `crates/practitioners/src/domain/profile.rs:224`: new `Profession::Nutritionist` variant on an exhaustive enum; the crates are unpublished workspace modules and the exhaustive `match` in `publicpage` is wanted (the compiler finds every site).
3. RS-13, `crates/scheduling/src/domain/error.rs:41`: new `SchedulingError::EncounterNotRunning` variant; `web.rs` maps this enum exhaustively by design (`outcome.rs` says so).
4. RS-13, `crates/scheduling/src/domain/encounter.rs:19`: new public field `confirmed_at` on the exhaustive `Encounter` struct; same reason as above (the real issue with the field is RS-10, reported below).
5. RS-12, `crates/scheduling/src/application/ports.rs:190, 296, 298`: new methods on unsealed public port traits `EncounterUseCases` and `AgendaRepository`; these are hexagonal ports implemented only inside the workspace, not traits downstream crates must be kept from implementing.
6. RS-01, `crates/scheduling/src/domain/encounter.rs:41`: `confirm(self, start, end, now)` takes three bare `Instant`s that can be swapped silently; `Instant` is the codebase's shared domain alias for `DateTime<Utc>` and the rule targets bare `u64`, `f64` and `String`, not a project-wide time alias.

## Structured list

| # | Rule | File | Lines | Quoted lines | Severity | Profile | Confidence |
|---|------|------|-------|--------------|----------|---------|-----------|
| 1 | RS-05 | crates/scheduling/src/domain/encounter.rs | 41 | `pub fn confirm(self, start: Instant, end: Instant, now: Instant) -> Result<Self, SchedulingError> {` | hard | Rust preset | medium |
| 2 | RS-05 | crates/scheduling/src/application/ports.rs | 190 | `async fn confirm_encounter(&self, tx: &mut Tx, id: AppointmentId) -> Outcome<Appointment, SchedulingError>;` | hard | Rust preset | medium |
| 3 | RS-09 | crates/scheduling/src/domain/encounter.rs | 39-41 | `/// Confirms an open Encounter during its Appointment's slot (`start <= now < end`). Idempotent: the first` / `/// instant stays.` / `pub fn confirm(self, ...) -> Result<Self, SchedulingError> {` | judgement | Rust preset | medium |
| 4 | RS-09 | crates/scheduling/src/application/ports.rs | 189-190 | `/// The Practitioner's claim that the running Encounter is happening. Idempotent.` / `async fn confirm_encounter(...) -> Outcome<Appointment, SchedulingError>;` | judgement | Rust preset | medium |
| 5 | RS-10 | crates/scheduling/src/domain/encounter.rs | 12-19 | `pub struct Encounter {` ... `/// The Practitioner's claim that it is happening; set only while the Appointment's slot runs.` / `pub confirmed_at: Option<Instant>,` | judgement | Rust preset | medium |
| 6 | RS-04 | crates/scheduling/src/domain/encounter.rs | 12-19 | same lines as row 5 | judgement | Rust preset | medium |

## Ranked list

1. **RS-05 (rows 1-2): `SchedulingError` has no `Display` or `std::error::Error` impl, and the change adds two public functions that return it in `Err`** (`Encounter::confirm`, `EncounterUseCases::confirm_encounter`). `hard` ranks first; two places in the change (the type itself is used far more widely, outside this scope). Cost: small, one impl for the type fixes every place. Confidence medium, because the project deliberately maps domain errors to wire codes through `ToApiError` and never prints them, and the type was not added by this change; the breach is literal but the project made a choice. Recommended fix: give `SchedulingError` a `Display` and `Error` impl (a derive crate or a short manual impl), or have the project record an `off` override for RS-05 with that reason.
2. **RS-09 (rows 3-4): the two new public fallible functions have no `# Errors` section.** Judgement, two places, cheapest fix. `confirm` can fail two ways (`EncounterNotOpen`, `EncounterNotRunning`) that the one-line doc does not name. Confidence medium: `close`, `undo` and nearly every neighbouring fallible function have the same gap, so this is the codebase's convention rather than a slip of this change. Recommended fix: add `# Errors` naming `EncounterNotOpen` and `EncounterNotRunning` on `confirm`, and the refusals on `confirm_encounter`.
3. **RS-10 and RS-04 (rows 5-6), one number: `Encounter` is a public struct with public fields, and the change adds another (`confirmed_at`).** Judgement, one place. `Encounter` has real invariants (`from_persisted` ensures outcome and `closed_at` go together and that it cannot close before it opened; `confirmed_at` is documented as "set only while the slot runs"), yet any caller can write the fields directly and skip `confirm`, `close` and `undo`. Ranked last: one place, and the fix touches every struct-literal and field access across crates. Confidence medium: the change follows the existing shape of the struct, and the type is `Copy` plain data in a unpublished workspace. Recommended fix: make the fields private with accessor methods, keeping `from_persisted` and the transition methods as the only way in.

## Considered but not reported

- `Encounter::confirm` accepting `start`/`end` from the caller instead of the Appointment: design choice, no loaded rule (RS-01 trimmed above).
- `close_encounter` in `appointment_service.rs` has 7 parameters: RS-03 is about constructing a type, not function arity; `too_many_arguments` is explicitly allowed in the workspace's Clippy config.
- RS-20: `close_encounter` takes `appointment: Appointment` and `open: Encounter` by value; both are consumed (`close(self)`, `with_encounter`), so by-value is right. `close_confirmed(&self, practitioner: TenantScope, ...)` takes a `Copy` type.
- RS-07/RS-08: no new non-test `unwrap`/`expect` in the added code; `unwrap`/`expect` in the new tests are exempt. `close_confirmed_ended` logs and skips a failing Encounter instead of returning an error, and `open_due_encounters` logs a failed practitioner and goes on: that is a design decision about the sweep, not an RS-07 breach (no function here panics on recoverable failure).
- RS-06: the one new error message, `"this appointment is not running now"`, is lowercase and has no trailing punctuation.
- RS-15/RS-16: no new public type; `Profession`, `Encounter` already derive `Debug`, `Clone`, `PartialEq`, `Eq`.
- RS-21: `Profession::of(kind: &str, other: Option<&str>, council: Option<&CouncilInput>)` takes borrowed forms already; only a new match arm was added.
- RS-01 on `Profession::of(kind: &str, ...)`, the string-keyed `"nutritionist"` arm: the constructor validates the string into a typed enum at the boundary, which is the rule's remedy, not a breach. Same for the `confirmed_at: Option<String>` field in `wire.rs` (a wire DTO, ISO text by contract).
- RS-01 on the bare `&str` ids in the test helpers (`ended_slot`, `appoint`): test code.
- RS-24/RS-25: no `unsafe` (the workspace sets `unsafe_code = "forbid"`) and no `Drop` impls in the change.
- Not covered by any loaded rule, noted for a human: the doc comment `/// The Appointments joined with their Encounter; ...` in `crates/scheduling/src/adapter/db/agenda.rs:35` now sits above the two new `const`s (lines 36-38) instead of above `with_encounters` (line 40), so the function lost its doc. Looks like a real slip, but no `RS-*` rule covers misplaced docs.
- Not covered by any rule: the new SQL is built with `format!` from `const` fragments through `AssertSqlSafe`; the fragments are constants and the only dynamic value is bound as `$1`, so it looks safe, but this is a security question for a security review, not this preset.

## Self-check

The scope was the change (`HEAD~3...HEAD`) and `all` was not used. Every finding quotes real lines from files at `ef0f9f9` that the change added or modified, names a rule id that exists in `rust.md`, and none comes from an `off` rule or a skipped language. No decisions-file entries existed. The ranked list is ordered `hard` first, then spread, then cost. The 6 trimmed findings are named once in the "Trimmed as noise" line and in neither list. Nothing was written to teramigo-api, the decisions file or a custom standards file.

## Honest assessment

**Did the trim drop only noise?** Mostly yes. Five of the six trimmed findings (the three RS-13, the RS-12 and the RS-02 test-helper `bool`) are rules aimed at a different kind of code than the one flagged: published-API stability rules on unpublished workspace modules whose exhaustive matches are intentional, and a "several flags" rule on one `bool` in a private test helper. I would drop those again.

**Did it drop anything that looks real?** One, arguably: the RS-01 finding on `Encounter::confirm(self, start, end, now)`. Three same-typed `Instant` arguments in a row can be swapped without a compile error, and a swap there would turn a validation into a silent wrong answer (the tests happen to guard it). I rated it `low` because the rule is written for bare primitives and `Instant` is a project-wide domain alias, but a reviewer who reads RS-01 as "same-typed values that mean different things" would keep it. It was the judgement call that the trim step made for me, and the one a person should overrule if they disagree.

**How the trim behaved on the survivors:** nothing the skill's own typical cases describe (construction rule on a plain-data struct, argument rule on a single `bool`, public-API rule on an internal target) leaked through to the ranked list except in the form of three `medium` findings that sit close to that line: RS-05, RS-09 and RS-10 all hinge on whether "public" applies to unpublished workspace modules. I kept them because the clarified preset says a workspace lib crate with dependents counts, but each one is partly a question about the project's conventions rather than a clear defect. The trim removed the noisiest category (RS-13 and RS-12 on the same module boundary) cleanly; the same applicability question could just as well have trimmed the three survivors.

**What a person should verify:**
1. Whether the project wants public-item rules on its own context crates at all. If not, rows 1-6 (RS-05, RS-09, RS-10, RS-04) all go; the project would record that once in a custom standards file or `layout.md` rather than reject findings one by one.
2. RS-05: confirm that `SchedulingError`, `ProfileError` and the other `ToApiError` domain errors really have no `Display`/`Error` impl (I found none in `crates/scheduling` and `crates/practitioners`, and the `domain_error!` macro only adds `From<_> for Failure<_>`), including through any derive I may not have seen.
3. The trimmed RS-01 on `Encounter::confirm` (see above).
4. The misplaced doc comment in `agenda.rs:35`, which no rule caught.
5. Limits of this run: it was a single reviewer reading 20 files inline, and the rule-by-rule sweep of the 10 scheduling files relied on the diff plus targeted reads of `encounter.rs`, `error.rs` and `outcome.rs`; I did not open the unchanged remainder of `services.rs` or `appointment_service.rs`, so a breach that sits only in unchanged lines is out of scope by design, and a breach in a changed line that I judged not to be a breach would only show up in "Considered but not reported".
