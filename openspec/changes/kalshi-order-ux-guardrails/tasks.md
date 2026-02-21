## 1. Layer 1 - Ticker Preflight (Gate 1)

- [x] 1.1 Add market lookup wrapper for a specific ticker
- [x] 1.2 Integrate preflight validation into `order` with clear guidance on failure
- [x] 1.3 Add unit tests for preflight success/failure and run Gate 1 tests

## 2. Layer 2 - Readable Order Receipt (Gate 2)

- [x] 2.1 Add deterministic receipt formatter for key execution fields
- [x] 2.2 Add `--json` and `--skip-preflight` flags to `order`
- [x] 2.3 Add CLI tests for receipt mode vs raw JSON mode and run Gate 2 tests

## 3. Layer 3 - Regression + Spec Close (Gate 3)

- [x] 3.1 Run full test suite
- [x] 3.2 Mark tasks complete and ensure change docs reflect shipped behavior
