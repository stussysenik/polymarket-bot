## Context

Prompt priorities are data completeness, traceability, and readable visualization. We already have append-only logs and summaries. This change adds a deterministic report layer directly from those logs.

## Goals / Non-Goals

**Goals:**
- Zero-build local dashboard output (`dashboard.html`).
- Keep dependencies minimal.
- Recompute all KPIs directly from raw JSONL.
- Provide status and latency trend charts.

**Non-Goals:**
- No live streaming web app in this change.
- No auth/multi-user backend.
- No production execution changes.

## Decisions

1. Single-file HTML output with embedded JSON payload.
Rationale: portable artifact, simple archival.

2. Chart.js via CDN for charts.
Rationale: minimal code, fast time-to-value.

3. Keep style aligned to clarity-first data UI inspired by IBM/Czech guidance.
Rationale: dense but readable analytics.

## Risks / Trade-offs

- CDN dependency for charts when offline -> dashboard still renders KPI tables without charts if blocked.
- HTML size grows with event history -> cap plotted points in reducer.

## Migration Plan

1. Add reducers + unit tests.
2. Add HTML renderer + tests.
3. Wire CLI command + integration tests + smoke run.
