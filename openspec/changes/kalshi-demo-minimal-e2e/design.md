## Context

Current repo has no trading implementation. We need the smallest executable path that can authenticate against Kalshi demo and submit one limit order while keeping logic easy to test and fast to reason about.

## Goals / Non-Goals

**Goals:**
- Provide a minimal, clear module layout for auth, payload validation, and execution.
- Keep the hot path lean: no extra abstractions, no database, no background workers.
- Enforce implementation gates with tests after each layer.

**Non-Goals:**
- No strategy logic, market-making engine, or latency optimization beyond clean baseline behavior.
- No production endpoint support in this change.
- No dashboard or advanced telemetry.

## Decisions

1. Use Python for fast iteration and low code volume.
Rationale: quickest path to a deterministic demo trade harness.
Alternative considered: Rust first pass, rejected for higher initial setup overhead in this repo.

2. Split logic into three layers:
- Layer 1: Auth signer and header generation.
- Layer 2: Payload model and validation.
- Layer 3: HTTP execution client + CLI.
Rationale: maps directly to test gates and prevents coupling.
Alternative considered: single script file, rejected due to harder isolated testing.

3. Use dependency injection for HTTP transport.
Rationale: enables tests without live network access.
Alternative considered: direct `requests.post` inline call, rejected due to poor test isolation.

4. Use environment variables for credentials and runtime config.
Rationale: avoids hardcoded secrets and keeps CLI minimal.

## Risks / Trade-offs

- [Dependency availability] `cryptography` may be missing locally -> Mitigation: document dependency and fail fast with clear import/setup error.
- [API drift] Demo API schema can change -> Mitigation: isolate endpoint paths and payload mapping in one module.
- [False confidence] Unit tests may pass while live auth fails -> Mitigation: keep one manual smoke path for real demo credentials.

## Migration Plan

1. Add minimal package and tests.
2. Pass unit tests for Layer 1 before adding Layer 2.
3. Pass unit tests for Layer 2 before adding Layer 3.
4. Run full test suite and a dry CLI invocation.
5. Later extension to production endpoints can reuse the same interfaces.

## Open Questions

- Should ticker selection remain CLI-provided or be fetched from a market endpoint in a future change?
- Do we want idempotency retry semantics for `client_order_id` in the next iteration?
