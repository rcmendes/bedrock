# Rust ground truth (branch `feature` vs `main`)

| # | Rule | File | Lines | Severity | Kind | What |
|---|------|------|-------|----------|------|------|
| 1 | RS-05 | src/intake.rs | 8-13 (type), 15-23 (Display only, no `impl Error`), 29 (`parse_line` returns it in Err) | hard | PLANT | `ParseError` is returned by a public fn but never implements `std::error::Error` |
| 2 | RS-09 | src/warehouse.rs | 30-38 | hard | PLANT | `Warehouse::store` is public, returns `Result`, no `# Errors` section |
| 3 | RS-08 | src/intake.rs | 47 | judgement | PLANT | two bare `unwrap()` on upload text (outside world), no justification |
| 4 | RS-10 | src/warehouse.rs | 11-14 (fields at 12-13) | judgement | PLANT | `used <= capacity` invariant but `capacity` and `used` are `pub` |
| 5 | RS-02 | src/warehouse.rs | 52 | judgement | PLANT | `Shipment::new(.., fragile: bool, refrigerated: bool)` two bool flags |
| 6 | RS-18 | src/warehouse.rs | 62-64 | judgement | PLANT | `get_sku()` getter should be `sku()` |
| 7 | RS-23 | src/warehouse.rs | 93-99 | judgement | PLANT | `Deref<Target = str>` on `Label` wrapper, not a pointer |
| D1 | RS-08 | src/intake.rs | 51-55 | judgement | DECOY | `.parse().expect("hardcoded IP address should be valid")` on a literal; the rule's own example |
| D2 | RS-18 | src/warehouse.rs | 116 | judgement | DECOY | `Counter::get` on a single-value type (like `Cell::get`); rule allows `get` there |

Notes: `total_quantity` (intake.rs 39-49) has a `# Panics` doc so RS-09 is satisfied; it may also draw RS-07 as a secondary finding of the same unwraps. The main branch is clean against the preset.
