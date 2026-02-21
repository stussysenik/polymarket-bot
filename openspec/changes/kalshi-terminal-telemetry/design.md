## Context

Execution is already functional for authenticated order submission. The next step is operator visibility in terminal: quick, readable market snapshots and a lightweight watch loop for live monitoring.

## Goals / Non-Goals

**Goals:**
- Keep visualization text-first and deterministic.
- Add market telemetry without introducing heavy UI dependencies.
- Preserve existing order command behavior.
- Gate implementation with tests after each layer.

**Non-Goals:**
- No full-screen TUI framework or websocket streaming in this change.
- No strategy/risk engine or PnL accounting.
- No persistent storage.

## Decisions

1. Use plain text renderers with optional ANSI accents.
Rationale: zero extra dependency cost, works over SSH/headless sessions.
Alternative: `rich`/`textual`, deferred to keep runtime lean.

2. Add a small market API wrapper (`fetch_open_markets`) using stdlib HTTP.
Rationale: aligns with current transport style and keeps modules cohesive.

3. Move CLI to subcommands:
- `order` for existing trade placement
- `markets` for one-shot telemetry
- `watch` for periodic telemetry prints
Rationale: clearer operator UX while keeping one binary entrypoint.

4. Add explicit watch iteration limit for deterministic tests.
Rationale: avoids infinite-loop tests and keeps gating fast.

## Risks / Trade-offs

- [Output clutter] Frequent watch updates can spam terminals -> Mitigation: support configurable interval and iteration count.
- [Schema drift] Market payload fields can vary -> Mitigation: normalize defensively with defaults and explicit errors.
- [Readability variance] ANSI support differs by terminal -> Mitigation: plain text remains primary output.

## Migration Plan

1. Implement renderer primitives with tests.
2. Implement market ingestion with tests.
3. Integrate CLI subcommands and watch flow with tests.
4. Run full suite and verify existing order path still works.

## Open Questions

- Should watch mode support compact single-line updates in a future change?
- Should we add orderbook depth telemetry next or keep to market list snapshots first?
