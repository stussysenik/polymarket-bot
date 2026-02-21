## 1. Layer 1 - Parser + Rendering Hooks (Gate 1)

- [x] 1.1 Add `--compact-json` to JSON-enabled command parsers
- [x] 1.2 Add centralized helper in CLI to choose pretty/compact render mode
- [x] 1.3 Run focused CLI tests before proceeding

## 2. Layer 2 - Command Output Integration (Gate 2)

- [x] 2.1 Wire all JSON output paths to honor `--compact-json`
- [x] 2.2 Add tests for representative commands (`order`, `gate`, `analytics`, `speed`)
- [x] 2.3 Run gate tests and fix failures before proceeding

## 3. Layer 3 - Regression + Smoke (Gate 3)

- [x] 3.1 Run full test suite (Python + Zig)
- [x] 3.2 Run live smoke checks for pretty vs compact JSON outputs
- [x] 3.3 Mark OpenSpec tasks complete
