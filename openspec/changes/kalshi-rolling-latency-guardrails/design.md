## Context

Current health logic relies on global p95/p99 and can overreact to isolated outliers. We need low-overhead, deterministic checks based on recent behavior.

## Decisions

1. Add `latency_window(...)` query in metrics store.
Rationale: keep rolling-tail logic near telemetry source.

2. Add thresholds:
- `latency_window_size`
- `max_latency_outlier_rate_pct`
Rationale: tune sensitivity for different soak/trade environments.

3. Keep global p95/p99 checks, but make p99 check robust to isolated spikes using rolling outlier rate.
Rationale: preserve tail awareness without blocking on one-off blips.

## Risks / Trade-offs

- Slightly larger guardrail payloads.
- More threshold knobs require sane defaults.

## Migration Plan

1. Add store-level latency window metric + tests.
2. Integrate thresholds + health logic + CLI flags + tests.
3. Run regression and smoke, then mark slice complete.
