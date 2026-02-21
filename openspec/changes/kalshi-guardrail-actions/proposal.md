## Why

SLO visibility exists, but actions are still manual. We need deterministic guardrail actions so CLI workflows can either warn or block execution based on health state.

## What Changes

- Add guardrail policy engine that converts health status into execution decisions.
- Add `gate` command for explicit pre-trade guardrail decision checks.
- Add optional SLO mode integration into `order` and `soak` commands (`off|warn|hard`).
- Add tests for policy, CLI command, and enforcement behavior.

## Capabilities

### New Capabilities
- `guardrail-policy`: map `healthy/degraded/critical` -> actionable decision.
- `guardrail-cli-gate`: quick terminal guardrail check with structured output.

### Modified Capabilities
- `kalshi-order`: optional pre-submit hard-stop gate.
- `kalshi-soak`: optional per-iteration hard-stop gate.

## Impact

- Adds `kalshi_demo/guardrails.py`.
- Updates `kalshi_demo/cli.py` and tests.
- No exchange API contract changes.
