## Context

We already compute health and gate decisions. We need a view layer that is quick to read in terminal sessions without introducing UI framework overhead.

## Decisions

1. ASCII-only sparkline renderer.
Rationale: portable across terminals and safe in logs.

2. `gate --viz` instead of a new command.
Rationale: minimal surface area and low code volume.

3. Include recent timelines in guardrail payload (`latency_timeline`, `status_timeline`) with existing `timeline_limit` cap.
Rationale: one payload powers JSON and terminal rendering.

## Risks / Trade-offs

- Larger JSON payload for `gate --json` when timelines are included.
- Visualization is summary-oriented, not a full TUI.

## Migration Plan

1. Add render primitives and unit tests.
2. Wire timelines + `gate --viz` CLI path with tests.
3. Run regression and live smoke checks, then mark complete.
