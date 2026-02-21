## Context

Prompt requirements emphasize real outcomes, data completeness, and readability. Current output is mostly ephemeral terminal text. We need minimal durable telemetry and repeatable performance checks.

## Goals / Non-Goals

**Goals:**
- Append-only JSONL event logging (auditable, grep-friendly).
- Deterministic KPI summary from logs.
- Built-in endpoint probe and soak loop for feedback.
- Keep code small and testable.

**Non-Goals:**
- No external dashboard server in this change.
- No production trading guarantees or strategy optimization.
- No schema migration engine.

## Decisions

1. JSONL for raw telemetry.
Rationale: append-only, portable, easy to parse with Python, DuckDB, or jq.

2. Analytics summary computed on read.
Rationale: avoid pre-aggregation complexity; preserve raw truth.

3. `soak` defaults to safe behavior unless explicitly executing orders.
Rationale: avoid accidental high-volume live activity.

4. `latency` and `soak` share the same event schema where possible.
Rationale: one analytics path, fewer moving parts.

## Risks / Trade-offs

- Logs can grow large over time -> rotate by date externally.
- Demo latency differs from production -> treat as pipeline validation, not alpha proof.
- Short soak does not guarantee production reliability -> run longer burn-in cycles.

## Migration Plan

1. Add analytics primitives + tests.
2. Wire order logging + analytics command + tests.
3. Add latency + soak commands + tests + live smoke.
