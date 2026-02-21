## Context

Operators need fast yes/no answers before sending orders. Existing `slo` checks are descriptive but not action-enforcing.

## Goals / Non-Goals

**Goals:**
- Deterministic guardrail decision model (`off`, `warn`, `hard`).
- Reusable evaluator for manual check and auto-enforcement.
- Minimal additional code and low runtime overhead.

**Non-Goals:**
- No external alerting transport.
- No background scheduler for guardrail checks.

## Decisions

1. `hard` blocks non-healthy states.
Rationale: strict safety mode.

2. `warn` never blocks, but prints actionable warnings.
Rationale: support exploratory sessions.

3. `gate` command returns current health + decision payload.
Rationale: easy scripting and preflight checks.

## Risks / Trade-offs

- Guardrail checks add extra local query calls.
- Threshold tuning remains operator responsibility.

## Migration Plan

1. Add guardrail policy/evaluator + tests.
2. Add `gate` CLI command + tests.
3. Integrate enforcement into `order`/`soak` + tests + smoke.
