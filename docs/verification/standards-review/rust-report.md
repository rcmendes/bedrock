# Standards review: change on `feature` against `main`

## Report header

- **Scope**: the branch against the default branch (`git diff main...HEAD`) plus uncommitted changes (none: working tree clean, no untracked files). 3 files in scope: `src/lib.rs`, `src/intake.rs`, `src/warehouse.rs`. Skipped as generated or vendored: 0.
- **Context**: single repo, workspace level (no `contexts` in `layout.md`).
- **Languages and profiles applied**: Rust, preset `presets/rust.md` (no `standards` key, so the preset of each detected language). Design profiles: none (no `design` key; none suggested).
- **Languages skipped**: none. Missing standards files: none.
- **Findings removed by the decisions file**: 0 (`docs/agents/standards-decisions.md` does not exist).
- **Findings**: 11 (2 hard, 9 judgement).
- Run notes: `docs/agents/issue-tracker.md` is absent. The skill says to stop; this run continued because filing tickets is skipped. The review ran in this one agent instead of a sub-agent per group (single group: workspace + Rust).

## Structured list

| # | Rule id | File | Lines | Quoted lines | Severity | Profile |
|---|---------|------|-------|--------------|----------|---------|
| 1 | RS-05 | src/intake.rs | 10-22 | `pub enum ParseError {` ... `impl fmt::Display for ParseError {` (only `Debug`, `Display` are implemented; no `impl std::error::Error for ParseError`; it is the `Err` type of public `parse_line`) | hard | rust (preset) |
| 2 | RS-09 | src/warehouse.rs | 30-35 | `pub fn store(&mut self, qty: Quantity) -> Result<(), StockError> {` / `let used = self` / `.used` / `.checked_add(qty)` / `.ok_or(StockError::OverCapacity)?;` (public fn returning `Result`, no `# Errors` doc section) | hard | rust (preset) |
| 3 | RS-04 | src/warehouse.rs | 8-14 | `/// A storage site. \`used\` never exceeds \`capacity\`.` / `pub struct Warehouse {` / `pub capacity: Quantity,` / `pub used: Quantity,` | judgement | rust (preset) |
| 4 | RS-10 | src/warehouse.rs | 11-14 | `pub struct Warehouse {` / `pub capacity: Quantity,` / `pub used: Quantity,` / `}` | judgement | rust (preset) |
| 5 | RS-07 | src/intake.rs | 44-48 | `pub fn total_quantity(upload: &str) -> u32 {` / `upload` / `.lines()` / `.map(\|l\| l.split(',').nth(1).unwrap().trim().parse::<u32>().unwrap())` / `.sum()` | judgement | rust (preset) |
| 6 | RS-08 | src/intake.rs | 47 | `.map(\|l\| l.split(',').nth(1).unwrap().trim().parse::<u32>().unwrap())` (two unwraps on uploaded, outside data; no justification) | judgement | rust (preset) |
| 7 | RS-01 | src/intake.rs | 44-49 | `pub fn total_quantity(upload: &str) -> u32 {` ... `.sum()` (sums quantities, returns bare `u32` while the glossary's `Quantity` is the type for a count of units) | judgement | rust (preset) |
| 8 | RS-02 | src/warehouse.rs | 52 | `pub fn new(sku: Sku, quantity: Quantity, fragile: bool, refrigerated: bool) -> Self {` | judgement | rust (preset) |
| 9 | RS-18 | src/warehouse.rs | 62-64 | `pub fn get_sku(&self) -> &Sku {` / `&self.sku` | judgement | rust (preset) |
| 10 | RS-23 | src/warehouse.rs | 93-99 | `impl Deref for Label {` / `type Target = str;` / `fn deref(&self) -> &str {` / `&self.0` (`Label` is a text wrapper, not a smart pointer) | judgement | rust (preset) |
| 11 | RS-20 | src/warehouse.rs | 88-90 | `pub fn new(text: &str) -> Self {` / `Self(text.to_owned())` (borrows the argument then copies it internally) | judgement | rust (preset) |

## Ranked list

1. **RS-05 `ParseError` is not a `std::error::Error`** (src/intake.rs 10-22, hard). Ranks first: `hard`; one place; cheap fix (equal cost to #2, equal spread; no tiebreaker defined, placed first because it affects every caller using `?` or `Box<dyn Error>`). Recommended fix: add `impl std::error::Error for ParseError {}`; the type is already `Debug + Display` and `Send + Sync`.
2. **RS-09 `Warehouse::store` has no `# Errors` section** (src/warehouse.rs 30-35, hard). `hard`; one place; cheapest possible fix. Recommended fix: add a doc comment with `# Errors` saying it returns `StockError::OverCapacity` when the quantity would pass capacity (or overflow the count).
3. **RS-18 `get_sku` should be `sku`** (src/warehouse.rs 62-64, judgement). `judgement`; one place; a one-line rename. Recommended fix: rename `get_sku` to `sku` and update callers (public API change).
4. **RS-20 `Label::new` borrows then copies** (src/warehouse.rs 88-90, judgement). `judgement`; one place; signature-only change. Recommended fix: take `impl Into<String>` (or `String`) so callers that already own a `String` do not copy.
5. **RS-07 `total_quantity` panics on bad uploaded input** (src/intake.rs 44-48, judgement). `judgement`; one place; medium cost (changes the public signature and callers). Recommended fix: return `Result<Quantity, ParseError>`, reusing `parse_line`, and drop the `# Panics` section.
6. **RS-08 unexplained `unwrap` on outside data** (src/intake.rs 47, judgement). `judgement`; one place; its fix is the same as #5, so it costs nothing extra once #5 is done. Recommended fix: handle the missing field and the non-number with `?` / `ok_or`; resolved by the change in #5.
7. **RS-01 `total_quantity` returns bare `u32`** (src/intake.rs 44-49, judgement). `judgement`; one place; cheap if done together with #5. Recommended fix: return `Quantity` (or a `Result` of it) so a count of units cannot be confused with another `u32`.
8. **RS-23 `Label` implements `Deref<Target = str>`** (src/warehouse.rs 93-99, judgement). `judgement`; one place; medium (callers relying on `str` methods need `as_str()`). Recommended fix: remove the `Deref` impl and expose an `as_str()` method, or `AsRef<str>`.
9. **RS-02 two `bool` flags in `Shipment::new`** (src/warehouse.rs 52, judgement). `judgement`; one place; medium (new types and callers). Recommended fix: replace `fragile` and `refrigerated` with a small enum or a `Handling` struct that names each choice.
10. **RS-10 public fields on `Warehouse`** (src/warehouse.rs 11-14, judgement). `judgement`; one place; higher cost (accessors, callers). Recommended fix: make `capacity` and `used` private and expose `capacity()` and `used()` methods.
11. **RS-04 `Warehouse` invariant not protected** (src/warehouse.rs 8-14, judgement). `judgement`; one place; highest cost, and the same fix as #10 finishes it. Recommended fix: with the fields private (see #10), keep all changes to `used` inside `store`, which already validates, so `used <= capacity` cannot be broken from outside and `free` cannot underflow.

## Where the skill would have asked

- Step 5 Approval: a decision on each of the 11 numbers (approve, reject, "approve all" or "reject the rest"). Not asked in this run.
- For approved findings: one ticket each via `docs/agents/issue-tracker.md` (`create child`, then `set kind` to `agent`). Skipped; the file does not exist in this repo.
- For rejected findings: one batched question (Not now / Remember here / Never for this rule). Skipped; nothing written.
