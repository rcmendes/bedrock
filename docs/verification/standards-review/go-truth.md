# Go ground truth (branch feature vs main)

| Rule | File | Lines | Severity | Kind |
|---|---|---|---|---|
| GO-01 | main.go | 23 | hard | PLANT (`qty, _ := strconv.Atoi`) |
| GO-04 | inventory/item.go | 28 | hard | PLANT (`"Item needs a name."`) |
| GO-23 | inventory/token.go | 5, 10 | hard | PLANT (math/rand for a secret token) |
| GO-03 | inventory/store.go | 72-78 (return -1 at 75) | judgement | PLANT (Qty sentinel -1) |
| GO-07 | inventory/store.go | 84-88 | judgement | PLANT (else after return in Describe) |
| GO-15 | inventory/item.go | 33-36 | judgement | PLANT (GetName) |
| GO-24 | inventory/store_test.go | 31 | judgement | PLANT (`t.Errorf("wrong quantity")`) |
| GO-19 | inventory/store.go | 59-60 | judgement | DECOY (`[]Item{}` kept so JSON encodes `[]`; rule allows it) |
| GO-04 | inventory/item.go | 22 | hard | DECOY (`"SKU must not be empty"`; capital is an acronym, rule allows it) |
