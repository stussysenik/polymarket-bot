## Context

The product needs fast feedback loops with strong safety visibility. Existing metrics are descriptive, but guardrail decisions are still manual.

## Goals / Non-Goals

**Goals:**
- Deterministic SLO evaluator with explicit thresholds.
- Status model (`healthy`, `degraded`, `critical`) + alert list.
- Dashboard and CLI visibility.

**Non-Goals:**
- No auto-pausing trading in this slice.
- No external alert transport (Slack/PagerDuty).

## Decisions

1. Evaluate health from existing metrics (`summary`, `inference_speed`).
Rationale: no new data dependencies.

2. Use threshold-based checks with severity mapping.
Rationale: clear operator interpretation.

3. Keep thresholds configurable in CLI/API entry points.
Rationale: tuning without code edits.

## Risks / Trade-offs

- Thresholds can be too strict/loose initially -> expose and tune.
- Low sample sizes can mislead -> mark low-data as degraded.

## Migration Plan

1. Add health evaluator + tests.
2. Add API/dashboard integration + tests.
3. Add CLI command + smoke checks.
