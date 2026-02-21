## Context

The project must stay lean while proving deterministic behavior and practical speed. We need measurable, repeatable query timings and richer strategy-facing analytics from existing logs.

## Goals / Non-Goals

**Goals:**
- Add per-ticker metrics useful for strategy triage.
- Add latency bucket analytics.
- Add reproducible speed probe from local data.
- Keep tests deterministic and lightweight.

**Non-Goals:**
- No hard real-time guarantees.
- No optimization beyond local query profiling.
- No changes to trading order logic.

## Decisions

1. Speed probes benchmark existing store methods (`summary`, `timeline`, `recent`).
Rationale: direct signal on analytics inference path.

2. Use coarse latency buckets to avoid overfitting noise.
Rationale: clearer operational decisions.

3. Keep speed tests with generous thresholds + deterministic fixture size.
Rationale: avoid flaky CI/runtime behavior.

## Risks / Trade-offs

- Benchmarks vary by machine load -> expose metrics, avoid strict production claims.
- More endpoints increase payload size -> keep limits configurable.

## Migration Plan

1. Add store metrics + speed probe + tests.
2. Add API/dashboard support + tests.
3. Add CLI speed command + tests + live smoke.
