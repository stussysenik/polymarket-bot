## 1. Layer 1 - Guardrail Policy Core (Gate 1)

- [x] 1.1 Add guardrail decision model and evaluator wrapper
- [x] 1.2 Add unit tests for off/warn/hard policies across health statuses
- [x] 1.3 Run Gate 1 tests and fix failures before proceeding

## 2. Layer 2 - Gate Command (Gate 2)

- [x] 2.1 Add `gate` CLI command for policy decision output
- [x] 2.2 Add tests for gate JSON/text modes and validation
- [x] 2.3 Run Gate 2 tests and fix failures before proceeding

## 3. Layer 3 - Enforcement Integration (Gate 3)

- [x] 3.1 Add optional guardrail mode flags to `order` and `soak`
- [x] 3.2 Enforce hard-stop and warning behavior with deterministic logs
- [x] 3.3 Add tests for blocked and warned execution paths
- [x] 3.4 Run full test suite and live smoke checks
