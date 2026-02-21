## Why

We now persist trading/latency telemetry in JSONL, but review still depends on terminal output. We need a lightweight visual dashboard that is reproducible from raw logs and trivial to run locally.

## What Changes

- Add analytics timeseries reducers for status and latency from JSONL events.
- Add HTML dashboard renderer (single-file output, no frontend build step).
- Add `dashboard` CLI subcommand to generate dashboard artifacts.
- Add tests for reducer correctness, HTML output markers, and CLI integration.

## Capabilities

### New Capabilities
- `telemetry-dashboard-html`: Generate local visual analytics from event logs.

### Modified Capabilities
- `kalshi-demo-cli`: New `dashboard` subcommand.

## Impact

- Adds `kalshi_demo/dashboard.py`.
- Extends CLI help/commands.
- No changes to order execution path.
