## 1. Layer 1 - Health Evaluator (Gate 1)

- [x] 1.1 Add SLO threshold model and health evaluator logic
- [x] 1.2 Add unit tests for healthy/degraded/critical cases
- [x] 1.3 Run Gate 1 tests and fix failures before proceeding

## 2. Layer 2 - API + Dashboard Health (Gate 2)

- [x] 2.1 Add `/api/health` endpoint and include health payload in dashboard-data
- [x] 2.2 Add dashboard health banner and SLO check table
- [x] 2.3 Add API tests for health payload/fields
- [x] 2.4 Run Gate 2 tests and fix failures before proceeding

## 3. Layer 3 - CLI SLO Command + Smoke (Gate 3)

- [x] 3.1 Add `slo` CLI command with configurable thresholds
- [x] 3.2 Add CLI tests for status output and validation
- [x] 3.3 Run full test suite and live smoke checks
