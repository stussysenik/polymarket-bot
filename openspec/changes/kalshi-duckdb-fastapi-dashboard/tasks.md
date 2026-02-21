## 1. Layer 1 - DuckDB Metrics Store (Gate 1)

- [x] 1.1 Add JSONL -> DuckDB metrics store helpers (summary/timelines/recent)
- [x] 1.2 Add unit tests for count/latency/status reducers via DuckDB queries
- [x] 1.3 Run Gate 1 tests and fix failures before proceeding

## 2. Layer 2 - FastAPI + Carbon Dashboard (Gate 2)

- [x] 2.1 Add FastAPI app with read-only metrics endpoints
- [x] 2.2 Add Carbon-style dashboard page consuming API data
- [x] 2.3 Add endpoint tests using FastAPI test client
- [x] 2.4 Run Gate 2 tests and fix failures before proceeding

## 3. Layer 3 - CLI Run Command + Smoke (Gate 3)

- [x] 3.1 Add `api` CLI command to launch server with log path/host/port flags
- [x] 3.2 Add CLI tests for runner wiring and arg handling
- [x] 3.3 Run full test suite and live smoke probe (`curl` endpoints)
