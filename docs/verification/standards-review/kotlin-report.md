# Standards review: kotlin scratch repo

## Report header

- **Scope**: the change (`git diff main...HEAD` on branch `feature`; working tree clean, no untracked files). 5 files in scope, 0 skipped as generated or vendored.
  - `src/main/kotlin/shop/adapters/web/OrderController.kt`
  - `src/main/kotlin/shop/application/PaymentService.kt`
  - `src/main/kotlin/shop/application/PlaceOrderService.kt`
  - `src/main/kotlin/shop/domain/Invoice.kt`
  - `src/main/kotlin/shop/domain/Order.kt`
- **Context**: single repo, workspace level. `layout.md` has no `standards` key, so the preset of every detected language applies; it has `design: [ddd, hexagonal]`, so both profiles apply to every file in scope.
- **Languages and profiles applied**: kotlin (preset `presets/kotlin.md`, KT-01..KT-23); design profiles `ddd` (DDD-01..DDD-07) and `hexagonal` (HEX-01..HEX-07). No `off` rules.
- **Languages skipped**: none. No missing standards files.
- **Remembered rejections removed**: 0 (`docs/agents/standards-decisions.md` does not exist).
- **Glossary used**: `GLOSSARY.md` (Order, Line, Invoice).
- **Process notes**: `docs/agents/issue-tracker.md` is missing; the skill says to stop, but this run proceeded to the lists as instructed. Facts were read by the reviewer directly rather than by per-group sub-agents (5 small files, one language).

## Structured list

13 findings: 2 hard, 11 judgement.

| # | Rule id | File | Lines | Quoted lines | Severity | Profile |
|---|---------|------|-------|--------------|----------|---------|
| 1 | HEX-02 | src/main/kotlin/shop/domain/Invoice.kt | 4 | `import shop.adapters.persistence.InMemoryOrderRepository` | hard | design: hexagonal |
| 2 | KT-09 | src/main/kotlin/shop/adapters/web/OrderController.kt | 14 | `val region = System.getenv("SHOP_REGION")` | hard | kotlin |
| 3 | DDD-01 | src/main/kotlin/shop/domain/Order.kt | 30 | `var status: OrderStatus = OrderStatus.OPEN` | judgement | design: ddd |
| 4 | DDD-01 | src/main/kotlin/shop/application/PaymentService.kt | 32 | `order.status = OrderStatus.PAID` | judgement | design: ddd |
| 5 | DDD-04 | src/main/kotlin/shop/domain/Invoice.kt | 14, 26 | `class InsufficientPaymentException(id: InvoiceId) : RuntimeException(...)` / `if (payment.cents < amount.cents) throw InsufficientPaymentException(id)` | judgement | design: ddd |
| 6 | DDD-04 | src/main/kotlin/shop/application/PaymentService.kt | 30-31 | `fun markPaid(id: OrderId): Boolean {` / `val order = orders.find(id) ?: return false` | judgement | design: ddd |
| 7 | KT-17 | src/main/kotlin/shop/application/PaymentService.kt | 23-28 | `try { raw.toLong() } catch (e: NumberFormatException) { null }` | judgement | kotlin |
| 8 | KT-02 | src/main/kotlin/shop/application/PaymentService.kt | 16 | `fun pendingIds(): MutableList<OrderId> = pending` | judgement | kotlin |
| 9 | KT-19 | src/main/kotlin/shop/application/PaymentService.kt | 10 | `lateinit var lastPaid: Order` | judgement | kotlin |
| 10 | KT-22 | src/main/kotlin/shop/application/PaymentService.kt | 18 | `fun scheduleRetry(id: OrderId, delayMs: Long) {` | judgement | kotlin |
| 11 | KT-05 | src/main/kotlin/shop/domain/Invoice.kt | 30-31 | `fun summary(detailed: Boolean): String =` / `if (detailed) "Invoice ${id.value} for order ..." else "Invoice ${id.value}"` | judgement | kotlin |
| 12 | HEX-05 | src/main/kotlin/shop/adapters/web/OrderController.kt | 27 | `if (lines.sumOf { it.unitPrice.cents * it.quantity } > 1_000_000) return "422 order exceeds the credit limit"` | judgement | design: hexagonal |
| 13 | DDD-03 | src/main/kotlin/shop/domain/Order.kt | 13 | `data class Line(val sku: String, val quantity: Int, val unitPrice: Money) {` | judgement | design: ddd |

## Ranked list

1. **HEX-02, Invoice.kt:4** (hard, 1 place). Ranks first: hard, and the cheapest fix; the inward dependency rule is broken by the domain itself. The import is also unused. **Fix**: delete the import; if the domain needs persistence, depend on the `OrderRepository` port in the application package, not the adapter.
2. **KT-09, OrderController.kt:14** (hard, 1 place). Hard, one place, trivial cost. **Fix**: declare the type explicitly, `val region: String? = System.getenv("SHOP_REGION")`, and handle the null where `region` is printed (line 29).
3. **DDD-01, Order.kt:30 and PaymentService.kt:32** (judgement, 2 places, grouped: same fix). Spread of two, and it is the root cause of a bypassed invariant: `markPaid` sets `PAID` directly instead of going through `Order.pay()`. **Fix**: make `status` `private set` and have `markPaid` call `order.pay()`.
4. **DDD-04, Invoice.kt:14,26 and PaymentService.kt:30-31** (judgement, 2 places, grouped: same fix). Spread of two, higher cost than the singles below because callers change. **Fix**: return a sealed outcome (`Paid | InsufficientPayment`, `Paid | NotFound | AlreadyPaid | Cancelled`) instead of throwing or returning `Boolean`, and update the callers to an exhaustive `when`. `Order.pay(): PayResult` already shows the shape.
5. **KT-17, PaymentService.kt:23-28** (judgement, 1 place). Single place, cheapest of the rest. **Fix**: replace the `try`/`catch` with `raw.toLongOrNull()`.
6. **KT-02, PaymentService.kt:16** (judgement, 1 place). Single place, one-line change. **Fix**: return `List<OrderId>` (a copy with `toList()` if callers must not see later changes).
7. **KT-19, PaymentService.kt:10** (judgement, 1 place). Single place; cost depends on who reads `lastPaid`. **Fix**: remove the property, or initialise it where declared (nullable `Order?` set in `markPaid`), since this is not injection or test setup.
8. **KT-22, PaymentService.kt:18** (judgement, 1 place). Single place, small signature change. **Fix**: take a `kotlin.time.Duration` instead of `delayMs: Long` and adjust the `require` message.
9. **KT-05, Invoice.kt:30-31** (judgement, 1 place). Single place; splitting needs call sites checked. **Fix**: replace `summary(detailed: Boolean)` with two named functions (for example `summary()` and `detailedSummary()`) or an enum of modes.
10. **HEX-05, OrderController.kt:27** (judgement, 1 place). Single place, moderate cost: a new outcome is needed. **Fix**: move the credit limit check into `PlaceOrderService` or the domain, returning a new `PlaceResult` variant, and let the controller only map it to a `422`.
11. **DDD-03, Order.kt:13** (judgement, 1 place). Single place but the highest cost: touches `Line`, the DTO mapping and tests. **Fix**: introduce a validated `Sku` value class (private constructor, factory returning `Parsed`) and use it in `Line`.

## Approval

The skill would ask here for an approve or reject decision on each of numbers 1-11, then file one ticket per approved number, and ask one batched question for the rejected ones (not now / remember here / never for this rule). Skipped in this run.
