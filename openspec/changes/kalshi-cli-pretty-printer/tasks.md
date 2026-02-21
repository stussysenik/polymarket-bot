## 1. Layer 1 - Printer Utility (Gate 1)

- [x] 1.1 Add pretty-printer helper module for JSON and pprint styles
- [x] 1.2 Add unit tests for deterministic formatting
- [x] 1.3 Run Gate 1 tests and fix failures before proceeding

## 2. Layer 2 - CLI Integration (Gate 2)

- [x] 2.1 Route CLI structured outputs through printer helper
- [x] 2.2 Add/adjust CLI tests for multiline pretty JSON output
- [x] 2.3 Run Gate 2 tests and fix failures before proceeding

## 3. Layer 3 - Regression + Smoke (Gate 3)

- [x] 3.1 Run full test suite (Python + Zig)
- [x] 3.2 Run live CLI smoke checks for `gate`, `slo`, `analytics`, `speed` JSON output
- [x] 3.3 Mark OpenSpec tasks complete
