## 1. Layer 1 - Payload Compatibility (Gate 1)

- [x] 1.1 Remove deprecated `type` from baseline order payload
- [x] 1.2 Update payload tests
- [x] 1.3 Run focused Gate 1 tests before proceeding

## 2. Layer 2 - Execution Self-Healing (Gate 2)

- [x] 2.1 Add bounded retry behavior for transient failures (429/5xx/transport)
- [x] 2.2 Add execution tests for retry success/failure behavior
- [x] 2.3 Run focused Gate 2 tests before proceeding

## 3. Layer 3 - Regression + Smoke (Gate 3)

- [x] 3.1 Run full Python + Zig tests
- [x] 3.2 Run API smoke matrix script against demo env
- [x] 3.3 Mark OpenSpec slice complete
