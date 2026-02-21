## 1. Layer 1 - Formatting Primitives (Gate 1)

- [x] 1.1 Create terminal formatting module for headers, key/value cards, and simple table rendering
- [x] 1.2 Add deterministic formatter tests for alignment and field presence
- [x] 1.3 Run Layer 1 tests and fix failures before proceeding

## 2. Layer 2 - Market Ingestion + Snapshot (Gate 2)

- [x] 2.1 Implement open market fetch wrapper with normalized snapshot records
- [x] 2.2 Add tests for successful normalization and malformed payload handling
- [x] 2.3 Implement snapshot rendering helper that combines ingestion + formatter output
- [x] 2.4 Run Layer 2 tests (including Layer 1 regressions) before proceeding

## 3. Layer 3 - CLI Integration + Watch Loop (Gate 3)

- [x] 3.1 Convert CLI to subcommands (`order`, `markets`, `watch`) while preserving existing order behavior
- [x] 3.2 Add watch loop support with configurable interval and finite iterations for testability
- [x] 3.3 Add CLI tests for markets and watch commands with mocked dependencies
- [x] 3.4 Run full test suite and confirm all gates pass
