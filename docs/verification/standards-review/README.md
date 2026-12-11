# standards-review verification

Run on 2026-12-11. One run per language on a scratch repo with planted violations. The `ddd` and `hexagonal` profiles were run only in the Kotlin and TypeScript repos. A real-repo Rust run against Orbit followed; its findings are agent-judged and recorded in `orbit-report.md`.

## Method

One agent planted violations (and decoys the rules allow) from the rule files and wrote an answer key outside the repo (`<language>-truth.md`). Another agent applied `skills/standards-review/SKILL.md` to the change without seeing the key (`<language>-report.md`). Both used the same model family and the same rule text, so this shows the rules are detectable, not that the review catches everything in real code.

## Results

| Language | Plants | Found | Missed | Decoys flagged | Unplanted findings |
|---|---|---|---|---|---|
| Go | 7 | 7 | none | none (2 decoys) | 0 |
| Kotlin | 10 (6 language, 2 ddd, 2 hexagonal) | 10 | none | none (2 decoys) | 2: DDD-03 and a second place for DDD-04 |
| TypeScript | 10 (6 language, 2 ddd, 2 hexagonal) | 10 | none | none (2 decoys) | 2: DDD-03 and a second place for DDD-04 |
| Rust | 7 | 7 | none | none (2 decoys) | 4: RS-04 and RS-07 (overlaps the planters predicted), RS-01 and RS-20 (unexplained) |

Totals: 34 plants found, 8 decoys not flagged, 8 unplanted findings. None of the unplanted findings was judged, so some may be real breaches.

## Real repository

The Orbit run is in `orbit-report.md`: the original agent-judged findings, the public-API clarification, and the pinned rerun that no longer reported RS-13 or RS-09.

## Not tried

- `ddd` and `hexagonal` on Go and Rust.
- Real projects other than Orbit.

## Caveats

- The scratch repos were not kept; only the answer keys and reports are here.
- The severities in the answer keys are as of the run. GO-17, GO-23, KT-09 and RS-09 were later downgraded to `judgement`.
- The planters wrongly called TS-02, TS-06 and KT-09 defects for lacking a `Check` line; only design profiles need one.
