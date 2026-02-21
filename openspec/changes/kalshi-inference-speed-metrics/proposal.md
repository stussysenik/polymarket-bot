## Why

We have telemetry, DuckDB analytics, and a live dashboard, but we still need explicit inference-speed checks and higher-signal strategy metrics (per-ticker acceptance quality and latency distribution).

## What Changes

- Extend DuckDB metrics store with per-ticker performance table and latency bucket distribution.
- Add store-level inference speed benchmark helper for repeated query timing.
- Expose new API endpoints and dashboard panels for these metrics.
- Add CLI command for quick local speed checks.

## Capabilities

### New Capabilities
- `metrics-ticker-performance`: per-ticker acceptance/error/latency summary.
- `metrics-latency-buckets`: latency histogram buckets for slowness visibility.
- `metrics-inference-speed-check`: repeated query timing profile.

### Modified Capabilities
- `metrics-fastapi-read-api`: includes speed + performance endpoints.
- `kalshi-demo-cli`: adds `speed` command.

## Impact

- Updates `kalshi_demo/metrics_store.py`, `kalshi_demo/metrics_api.py`, `kalshi_demo/cli.py`.
- Adds tests for metrics/store/API/CLI speed features.
- Keeps execution path unchanged.
