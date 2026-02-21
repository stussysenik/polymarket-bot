## Why

We can place demo orders and watch markets, but we do not persist enough telemetry for post-run analysis. We need reproducible analytics, endpoint latency checks, and a simple soak runner to validate behavior over time.

## What Changes

- Add JSONL analytics logging primitives and deterministic summaries.
- Extend CLI with `analytics` command for KPI + recent event views.
- Add `latency` command to probe endpoint stability and timing percentiles.
- Add `soak` command for repeated demo-order attempts with feedback logging.
- Keep implementation lean and stdlib-first.

## Capabilities

### New Capabilities
- `demo-analytics-log`: Persist per-attempt telemetry and inspect later.
- `demo-latency-probe`: Measure endpoint latency and status distribution.
- `demo-soak-loop`: Run time-boxed repeated trading attempts with summaries.

### Modified Capabilities
- `kalshi-order`: Optional analytics event logging per order.

## Impact

- Adds `kalshi_demo/analytics.py`.
- Expands CLI with three subcommands.
- Adds tests for analytics and new CLI flows.
