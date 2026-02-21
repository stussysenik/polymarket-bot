## 1. Layer 1 - Rolling Metrics (Gate 1)

- [x] 1.1 Add `latency_window(...)` to metrics store
- [x] 1.2 Add metrics-store tests for outlier count/rate and limits
- [x] 1.3 Run focused Gate 1 tests before proceeding

## 2. Layer 2 - Health + CLI Integration (Gate 2)

- [x] 2.1 Add threshold fields for rolling latency guardrails
- [x] 2.2 Integrate rolling checks into health/guardrails and `slo`/`gate` flags
- [x] 2.3 Add focused tests for isolated-vs-persistent outlier behavior
- [x] 2.4 Run focused Gate 2 tests before proceeding

## 3. Layer 3 - Regression + Smoke (Gate 3)

- [x] 3.1 Run full Python + Zig tests
- [x] 3.2 Run live `gate` smoke checks on current telemetry log
- [x] 3.3 Mark OpenSpec slice complete
