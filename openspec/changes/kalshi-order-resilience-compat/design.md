## Context

The current execution path is single-shot: one transport error or retryable API response can fail the order attempt. Also, payload currently sends `type` despite API compatibility paths where this field is no longer needed.

## Decisions

1. Remove `type` from `build_limit_yes_order_payload` output.
Rationale: minimize payload surface and align with forward-compatible API shape.

2. Add bounded retry loop in `submit_demo_order` for retryable outcomes:
- transport exceptions (`ExecutionError` from transport path)
- HTTP status `429` and `5xx`
Rationale: self-healing without unbounded latency.

3. Keep retries configurable via function parameters with safe defaults:
- `max_retries=2`
- `retry_backoff_seconds=0.1`
Rationale: lean defaults, deterministic behavior, no CLI bloat.

## Risks / Trade-offs

- Retries add small latency under failure conditions.
- Excessive retries could hide persistent failures; bounded count avoids this.

## Migration Plan

1. Update payload output and tests.
2. Add retry logic and tests for status + transport retry paths.
3. Run focused tests, full regression, and a live API smoke script.
