## Why

Kalshi is a hard external constraint: transient API/network failures happen, and API payload contracts evolve. We need the order path to be self-healing on retryable failures and forward-compatible with order payload changes.

## What Changes

- Make order payload builder forward-compatible by removing deprecated/optional fields from baseline payload.
- Add bounded retry logic for transient transport failures and retryable HTTP statuses.
- Keep defaults lean and deterministic for CLI and soak runs.

## Capabilities

### New Capabilities
- `kalshi-order-retry`: bounded self-healing retries for transient order submission failures.

### Modified Capabilities
- `kalshi-order-payload`: baseline payload omits deprecated `type` field while preserving existing behavior.

## Impact

- Updates `kalshi_demo/payload.py`, `kalshi_demo/execution.py`, and related tests.
- No change to CLI surface required.
