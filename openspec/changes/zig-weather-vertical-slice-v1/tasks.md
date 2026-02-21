## 1. Layer 1 - Core O(1) Signal (Gate 1)

- [x] 1.1 Create `zig_weather` Zig project scaffold and build target
- [x] 1.2 Implement pure domain models and O(1) weather edge evaluator
- [x] 1.3 Add `zig test` unit coverage for boundary/invalid/edge cases
- [x] 1.4 Run Gate 1 tests and fix failures before proceeding

## 2. Layer 2 - Orderbook Normalization (Gate 2)

- [x] 2.1 Add Kalshi-like JSON snapshot parser to normalized market state
- [x] 2.2 Add parser tests with valid and malformed fixture inputs
- [x] 2.3 Run Gate 2 tests (including Gate 1 regressions) before proceeding

## 3. Layer 3 - Replay CLI + Regression (Gate 3)

- [x] 3.1 Add minimal CLI that reads snapshot file + observation and emits deterministic decision
- [x] 3.2 Add integration-style CLI tests for reproducible outputs
- [x] 3.3 Run full Zig test suite and close OpenSpec tasks
