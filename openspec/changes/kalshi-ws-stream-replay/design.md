## Context

Kalshi docs provide a WS endpoint and subscription protocol. We need a thin integration layer with strict bounds and no strategy coupling.

## Decisions

1. Create `ws_stream.py` as a standalone module.
Rationale: isolate networking and replay mechanics from strategy/execution logic.

2. Implement bounded reconnect with exponential backoff in live streaming.
Rationale: self-healing for transient network failures without infinite loops.

3. Add replay loader that normalizes saved WS payloads into the same event shape as live stream.
Rationale: one data contract for test/replay/live.

4. Keep CLI surface minimal: single `stream` command, optional `--replay-file`.
Rationale: fast usage, low code.

## Risks / Trade-offs

- WS message formats can evolve; normalization must remain defensive.
- Replay correctness depends on capture quality.

## Migration Plan

1. Gate 1: core stream/replay module + unit tests.
2. Gate 2: CLI integration + CLI tests.
3. Gate 3: full regression + live demo smoke.
