## Why

We have strong telemetry and inference-speed profiling, but no explicit SLO guardrails or structured alerting. We need deterministic health evaluation so operators can quickly decide whether to trust signals.

## What Changes

- Add health/SLO evaluator for error rate, latency, and inference-speed thresholds.
- Add API health endpoint and dashboard health banner/check table.
- Add CLI `slo` command to run guardrail checks from terminal.
- Add tests for health logic, API output, and CLI behavior.

## Capabilities

### New Capabilities
- `health-slo-evaluator`: structured SLO checks and alert generation.
- `health-api-endpoint`: machine-readable health status and alert payload.
- `health-cli-check`: terminal guardrail checks before/while trading.

### Modified Capabilities
- `metrics-fastapi-read-api`: includes health state in dashboard payload.
- `metrics-dashboard-live`: health banner + SLO table.

## Impact

- Adds `kalshi_demo/health.py`.
- Updates `kalshi_demo/metrics_api.py` and `kalshi_demo/cli.py`.
- No execution-path trade logic changes.
