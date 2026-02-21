## Why

We now persist trading telemetry and can generate static HTML snapshots, but we still need a queryable local metrics API and a live dashboard UI for rapid debugging loops.

## What Changes

- Add DuckDB-backed read-only metrics store over JSONL telemetry.
- Add FastAPI service exposing summary, timeseries, and recent event endpoints.
- Add Carbon-style dashboard page served by FastAPI.
- Add CLI command to run the API server.
- Add tests per layer and gate progression.

## Capabilities

### New Capabilities
- `metrics-duckdb-store`: SQL analytics over JSONL event logs.
- `metrics-fastapi-read-api`: Read-only local API for summary and trends.
- `metrics-carbon-dashboard-live`: Browser dashboard pulling from API endpoints.

### Modified Capabilities
- `kalshi-demo-cli`: add `api` subcommand.

## Impact

- Adds `kalshi_demo/metrics_store.py` and `kalshi_demo/metrics_api.py`.
- Extends CLI surface.
- No changes to trade execution path.
