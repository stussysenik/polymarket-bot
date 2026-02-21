## Context

Current code is Python execution + telemetry and is useful operationally, but not yet a deterministic strategy core. We need a tiny, auditable Zig layer that can be replayed from recorded snapshots.

## Goals / Non-Goals

**Goals:**
- Keep core logic compact and branch-light.
- Make strategy decisions reproducible from explicit inputs.
- Keep dependencies to Zig stdlib only.
- Preserve strict gate discipline with tests after each layer.

**Non-Goals:**
- No live FIX session in this change.
- No live NOAA polling in this change.
- No production order placement from Zig yet.

## Decisions

1. Create `DecisionInput -> Decision` pure function.
Rationale: deterministic, O(1), easy to test and replay.

2. Normalize Kalshi-like orderbook JSON into a compact struct.
Rationale: decouple network schema from strategy logic.

3. CLI accepts local JSON file + observation value.
Rationale: retraceable, reproducible, no network flakiness in gates.

4. Keep one binary (`superflower-weather`) and stdlib only.
Rationale: minimal build and operational simplicity.

## Risks / Trade-offs

- [Schema mismatch] Real payloads can drift -> Mitigation: strict parser errors + fixtures.
- [Over-simplified alpha] Initial signal is intentionally simple -> Mitigation: evolve after replay harness stabilizes.
- [No live execution] This slice stops at decision output -> Mitigation: next change wires execution adapter.

## Migration Plan

1. Scaffold Zig project + core domain/signal tests.
2. Add normalization parser + fixtures + parser tests.
3. Add CLI replay mode + integration tests.

## Open Questions

- Should we encode confidence tiers directly in the decision object now or in next change?
