# Ground truth: typescript scratch repo

Repo: /private/tmp/claude-501/s/167295730076/scratchpad/verify/typescript
Diff to review: `main..feature` (commit c1bea9f). Lines are on the `feature` branch. 10 plants, 2 decoys.
Severity is as the rule file words it. Note: TS-02 and TS-06 are `hard` in the typescript preset but have no `**Check**:` line, which format.md says a hard rule needs; see the note at the bottom.

| # | Rule id | File | Lines | Severity | Kind | What |
|---|---------|------|-------|----------|------|------|
| 1 | TS-02 | src/application/place-order.ts | 42 | hard (no Check line) | PLANT | `order!.lines` non-null assertion on a repository result |
| 2 | TS-06 | src/domain/pricing.ts | 12-16 | hard (no Check line) | PLANT | `discountPercent` returns 10 on one path and falls off the end on the other |
| 3 | TS-01 | src/adapters/web/order-controller.ts | 47 | judgement | PLANT | `raw as OrderStatus` on a `string` instead of a guard |
| 4 | TS-03 | src/adapters/web/order-controller.ts | 53-60 | judgement | PLANT | `switch (status)` over OrderStatus omits `"shipped"`, no `default` never check |
| 5 | TS-04 | src/domain/pricing.ts | 19-20 | judgement | PLANT | `TIER_DISCOUNT_PERCENT[tier]` used without an undefined check |
| 6 | TS-14 | src/application/place-order.ts | 31 | judgement | PLANT | `cmd.unitPriceCents \|\| DEFAULT_UNIT_PRICE_CENTS` (optional field; an explicit 0 becomes 500) |
| 7 | DDD-01 | src/domain/invoice.ts | 8-9 | judgement | PLANT | `public status` and `public totalCents` mutable fields on an entity with rules |
| 8 | DDD-04 | src/domain/invoice.ts | 19-21 | judgement | PLANT | `applyDiscount` throws for a business outcome (discount over total) |
| 9 | HEX-02 | src/domain/pricing.ts | 1 | hard (has Check) | PLANT | domain imports `../adapters/web/format` (value import) |
| 10 | HEX-05 | src/adapters/web/order-controller.ts | 23-25 | judgement | PLANT | minimum-order business rule (total under 1000 cents) decided in the controller |
| D1 | TS-16 | src/adapters/web/order-controller.ts | 65 | n/a | DECOY | `.sort()` with no compare function, but on `string[]` (rule covers numbers and objects only) |
| D2 | HEX-01 | src/domain/invoice.ts | 1 | n/a | DECOY | `import { randomUUID } from "node:crypto"` in domain: standard library is allowed by the Check |

## Incidental notes (not plants)

- pricing.ts `priceLabel` calls the adapter import from plant 9; do not count it separately.
- Plant 7 and plant 8 share a file; DDD-01 is the two public fields, DDD-04 is the throw.
- Clean `main` commit (f845ad4) has no intended findings.
- No `package.json`, no `node_modules`, no compiler run; plants are written to compile under `strict` only (tsconfig does not set noUncheckedIndexedAccess, noImplicitReturns or noFallthroughCasesInSwitch).

## Preset inconsistency spotted while planting

format.md: a rule is `hard` only with a `**Check**:` line. TS-02 and TS-06 (and TS-07, TS-11) are marked `hard` in presets/typescript.md with no Check line. A skill that follows format.md strictly may downgrade them to judgement; record that as a preset defect, not a miss.
