## Context

The current workflow requires manually copying an active ticker from market listings. This is error-prone, especially when users try placeholders like `REAL_TICKER`. Also, order success output is noisy for terminal-driven operation.

## Goals / Non-Goals

**Goals:**
- Detect obviously bad tickers before attempting signed order submit.
- Return clear remediation text (example live ticker guidance).
- Render compact success output by default while keeping raw JSON optional.
- Keep the change minimal and testable in small gates.

**Non-Goals:**
- No strategy logic or auto-trading.
- No websocket or full-screen TUI changes.
- No API contract changes for execution transport.

## Decisions

1. Add a `fetch_market` wrapper for `/trade-api/v2/markets/{ticker}`.
Rationale: exact validation with minimal payload and code.

2. Add CLI flag `--json` for `order`.
Rationale: default human-readable output for operators, machine-readable mode on demand.

3. Add `format_order_receipt` helper for deterministic terminal output.
Rationale: keeps CLI thin and output testable.

## Risks / Trade-offs

- [Extra roundtrip] Validation adds one request before submit -> Mitigation: support `--skip-preflight` escape hatch.
- [API shape drift] Market lookup schema can vary -> Mitigation: only validate existence + ticker field.

## Migration Plan

1. Implement preflight market lookup and tests.
2. Implement receipt formatting and tests.
3. Wire CLI flags and run full suite.

## Open Questions

- Should we add an optional `--auto-ticker` mode in a later change?
