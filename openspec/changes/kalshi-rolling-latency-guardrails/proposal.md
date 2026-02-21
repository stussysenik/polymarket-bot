## Why

Single-point latency spikes can trigger noisy p99 failures and block hard-mode trading even when the tail risk is not persistent. We need rolling-window outlier checks that are robust to isolated blips but strict on sustained degradation.

## What Changes

- Add rolling-window latency metrics from telemetry.
- Add configurable outlier-rate thresholds for SLO/gate checks.
- Make p99 guardrail robust by conditioning on rolling outlier persistence.

## Capabilities

### New Capabilities
- `latency-window-metrics`: compute recent latency tail statistics and outlier rate.
- `rolling-tail-guardrail`: enforce rolling outlier-rate threshold in health evaluation.

### Modified Capabilities
- `kalshi-slo`: accepts rolling-window tuning flags.
- `kalshi-gate`: includes rolling-window checks in decision payload.

## Impact

- Updates `kalshi_demo/metrics_store.py`, `kalshi_demo/health.py`, `kalshi_demo/guardrails.py`, `kalshi_demo/cli.py`.
- Adds/updates unit tests.
