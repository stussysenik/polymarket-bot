## 1. Layer 1 - Analytics Primitives (Gate 1)

- [x] 1.1 Add JSONL append/load helpers and deterministic summary reducer
- [x] 1.2 Add unit tests for summary metrics and malformed event handling
- [x] 1.3 Run tests and fix failures before proceeding

## 2. Layer 2 - CLI Analytics View (Gate 2)

- [x] 2.1 Add `analytics` CLI command for KPI + latest events
- [x] 2.2 Add optional event logging to `order` command
- [x] 2.3 Add CLI tests for analytics rendering and order logging
- [x] 2.4 Run tests and fix failures before proceeding

## 3. Layer 3 - Latency + Soak Feedback Loop (Gate 3)

- [x] 3.1 Add `latency` CLI command for endpoint probe stats
- [x] 3.2 Add `soak` CLI command for duration-based repeated attempts
- [x] 3.3 Add tests for latency/soak behavior with mocked dependencies
- [x] 3.4 Run full test suite and perform live smoke checks
