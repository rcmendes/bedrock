# Standards review: change on `feature` against `main`

- **Scope**: the change, `git diff main...HEAD`, no uncommitted changes. 5 files: `inventory/item.go`, `inventory/store.go`, `inventory/store_test.go`, `inventory/token.go`, `main.go`. 0 generated or vendored files skipped.
- **Languages and profiles applied**: go (preset `presets/go.md`, no `standards` key so the preset applies). No `design` key, so no design profile.
- **Languages skipped**: none. (`go.mod`, `GLOSSARY.md` and `docs/agents/layout.md` are not in the diff.)
- **Decisions file** (`docs/agents/standards-decisions.md`): does not exist; 0 findings removed.
- **Notes**: `docs/agents/issue-tracker.md` is missing. The skill says to stop; this run continued because the caller asked for the lists only. The review was done inline, not through sub-agents (this reviewer is itself a sub-agent). Only the lines added or changed by the diff were treated as in scope for findings.
- **Findings**: 7 (3 hard, 4 judgement).

## Structured list

| # | Rule id | File | Lines | Quoted lines | Severity | Profile |
|---|---------|------|-------|--------------|----------|---------|
| a | GO-04 | inventory/item.go | 28 | `return errors.New("Item needs a name.")` | hard | go |
| b | GO-01 | main.go | 23 | `qty, _ := strconv.Atoi(args[2])` | hard | go |
| c | GO-23 | inventory/token.go | 5, 10 | `"math/rand"` / `return fmt.Sprintf("%016x", rand.Uint64())` | hard | go |
| d | GO-24 | inventory/store_test.go | 30-32 | `if s.Qty("b2") != 7 {` / `t.Errorf("wrong quantity")` | judgement | go |
| e | GO-07 | inventory/store.go | 84-88 | `if it.Qty == 0 {` / `return it.Label() + ": out of stock"` / `} else {` / `return it.Label() + ": in stock"` | judgement | go |
| f | GO-15 | inventory/item.go | 33-36 | `// GetName returns the name of the item.` / `func (i Item) GetName() string {` / `return i.Name` | judgement | go |
| g | GO-03 | inventory/store.go | 71-78 | `// Qty returns the quantity held for a SKU, or -1 when the SKU is unknown.` / `func (s *Store) Qty(sku string) int {` / `return -1` | judgement | go |

How each breaks its rule:
- a: the message starts with a capital and ends with a full stop.
- b: the `strconv.Atoi` error is discarded with `_`, so a bad quantity silently becomes 0 (the change removed a check that existed before).
- c: a receipt token described as a secret is generated with `math/rand`.
- d: the failure message gives neither the call and input nor the got and want values.
- e: an `else` follows a branch that ends in `return`.
- f: a getter carries a `Get` prefix.
- g: absence is reported with the in-band sentinel `-1` instead of an `ok` or `error` result.

Checked and not flagged: `item.go:22` "SKU must not be empty" (leading acronym, allowed by GO-04); `store.go:60` `[]Item{}` (the comment says a non-nil empty value matters for JSON, the GO-19 exception, and GO-19 does not apply); `store.go:62-65` the `Find` error is checked and handled by `continue`, not discarded.

## Ranked list

Spread is 1 place for every rule, so ranking falls to severity, then cost.

1. **GO-04**, `inventory/item.go:28`. Hard; one place; cheapest fix (one string). Recommended fix: change the message to start lowercase and drop the full stop, for example `"item needs a name"`.
2. **GO-01**, `main.go:23`. Hard; one place; a few lines to fix. Recommended fix: restore the error check on `strconv.Atoi` and return a wrapped `parse quantity` error, as the code did before this change.
3. **GO-23**, `inventory/token.go:5,10`. Hard; one place; slightly more work than the others because `crypto/rand` has no `Uint64` helper. Recommended fix: fill 8 random bytes with `crypto/rand.Read` (or use `rand.Text`) and format those, returning or handling the read error.
4. **GO-24**, `inventory/store_test.go:30-32`. Judgement; one place; a one-line message change. Recommended fix: assign the result to `got`, compare with a `want`, and report `Qty(b2) = %d, want %d`.
5. **GO-07**, `inventory/store.go:84-88`. Judgement; one place; small restructure. Recommended fix: drop the `else` and return the "in stock" line after the `if`, or flip the structure to handle the error first and return early.
6. **GO-15**, `inventory/item.go:33-36`. Judgement; one place; a rename plus a check of callers. Recommended fix: rename `GetName` to `Name`; the exported `Name` field blocks it, so either drop the method or unexport the field.
7. **GO-03**, `inventory/store.go:71-78`. Judgement; one place; widest fix because the signature and callers change. Recommended fix: return `(int, bool)` or `(int, error)` so absence is an explicit result, and update the test.

## Approval

The skill would ask here for a decision on each of the 7 numbers (approve or reject), then file tickets for the approved ones through `docs/agents/issue-tracker.md` and ask one batched question for the rejected ones. Skipped in this run.
