# Kotlin planted ground truth (commit on `feature`, base `main`)

Repo: /private/tmp/claude-501/s/167295730076/scratchpad/verify/kotlin
Paths under src/main/kotlin/shop/. Line numbers are in the `feature` tip.

| Rule | File | Lines | Severity | Kind | What |
|---|---|---|---|---|---|
| KT-09 | adapters/web/OrderController.kt | 14 | hard (as the preset states it; NOTE the rule has no `**Check**:` line, which format.md requires for hard) | PLANT | `val region = System.getenv(...)` class-level property, inferred platform type `String!` |
| KT-02 | application/PaymentService.kt | 16 | judgement | PLANT | public `pendingIds(): MutableList<OrderId> = pending` returns the internal mutable list, no copy |
| KT-19 | application/PaymentService.kt | 10 | judgement | PLANT | `lateinit var lastPaid: Order` in a service, not DI or test setup (assigned in `markPaid`) |
| KT-22 | application/PaymentService.kt | 18 | judgement | PLANT | `scheduleRetry(id, delayMs: Long)` bare Long duration |
| KT-17 | application/PaymentService.kt | 23-28 | judgement | PLANT | `try { raw.toLong() } catch (NumberFormatException) { null }` instead of `toLongOrNull()` |
| KT-05 | domain/Invoice.kt | 30 | judgement | PLANT | `fun summary(detailed: Boolean)` Boolean mode flag (no call sites) |
| DDD-01 | domain/Order.kt | 30 (usage PaymentService.kt:32) | judgement | PLANT | `var status` lost `private set`; `order.status = OrderStatus.PAID` set from a service |
| DDD-04 | domain/Invoice.kt | 26 | judgement | PLANT | `Invoice.pay` throws `InsufficientPaymentException` for a normal business outcome |
| HEX-02 | domain/Invoice.kt | 4 | hard | PLANT | domain imports `shop.adapters.persistence.InMemoryOrderRepository` (import is unused) |
| HEX-05 | adapters/web/OrderController.kt | 27 | judgement | PLANT | controller applies a credit-limit rule (sum > 1_000_000 rejects the order) |
| KT-01 | application/PlaceOrderService.kt | 22 | (judgement) | DECOY | `val results = mutableListOf<...>()` is mutated via `results.add`; rule allows "unless it is mutated" |
| HEX-01 | domain/Invoice.kt | 3 | (hard) | DECOY | `import java.time.Instant`: standard library, allowed by the HEX-01 check |

Non-findings on purpose (mutated, private): Order.kt:28 `lineItems`, PaymentService.kt:8 `pending`, InMemoryOrderRepository `store`.
Totals: 10 plants (6 Kotlin, 2 ddd, 2 hexagonal), 2 decoys. The `main` commit is intended clean.
