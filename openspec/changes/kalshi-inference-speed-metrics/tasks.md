## 1. Layer 1 - Store Metrics + Speed Probe (Gate 1)

- [x] 1.1 Add per-ticker performance and latency-bucket reducers to DuckDB store
- [x] 1.2 Add inference-speed probe helper for repeated query timing
- [x] 1.3 Add unit tests for new reducers and speed probe output shape
- [x] 1.4 Run Gate 1 tests and fix failures before proceeding

## 2. Layer 2 - API + Dashboard Panels (Gate 2)

- [x] 2.1 Add API endpoints for ticker performance, latency buckets, and speed probe
- [x] 2.2 Add dashboard panels for these metrics
- [x] 2.3 Add API tests for new endpoints and payload fields
- [x] 2.4 Run Gate 2 tests and fix failures before proceeding

## 3. Layer 3 - CLI Speed Command + Smoke (Gate 3)

- [x] 3.1 Add `speed` CLI command to run local inference-speed checks
- [x] 3.2 Add CLI tests for output and arg validation
- [x] 3.3 Run full test suite and live smoke checks
