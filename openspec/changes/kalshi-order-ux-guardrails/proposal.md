## Why

Order execution works, but operator UX is still easy to misuse: placeholder tickers produce opaque `404 market_not_found`, and successful orders dump large raw JSON by default.

## What Changes

- Add lightweight ticker preflight validation to `order` so bad/placeholder tickers fail with actionable guidance.
- Add a concise order receipt view for terminal readability.
- Keep an explicit `--json` mode for raw payload output.
- Preserve existing low-latency path and dependency footprint.

## Capabilities

### New Capabilities
- `order-ux-guardrails`: Safer and clearer order placement workflow.

### Modified Capabilities
- `order` CLI output and error messaging.

## Impact

- Small additions to CLI and market data wrappers.
- New focused tests for guardrails and rendering.
- No breaking changes to auth/signing/execution transport.
