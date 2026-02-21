## Context

The bot now emits rich structured telemetry and guardrail data. Operators need scan-friendly output in terminal without manual `jq` piping.

## Goals / Non-Goals

**Goals:**
- Readable output by default for structured payloads.
- Deterministic key ordering for diffability.
- Minimal code and zero dependency overhead.

**Non-Goals:**
- No colorized rich UI framework in this slice.
- No log storage format changes.

## Decisions

1. Use stdlib `json.dumps(indent=2, sort_keys=True)` for JSON mode.
Rationale: valid JSON + readable + deterministic.

2. Provide optional `pprint` renderer for non-JSON object dumps.
Rationale: developer ergonomics and parity with user expectation.

3. Keep existing human table/card outputs untouched.
Rationale: preserve current operational UX.

## Risks / Trade-offs

- Larger output size in terminal.
- Scripts relying on single-line JSON may need adjustment.

## Migration Plan

1. Add printer utility + tests.
2. Wire CLI JSON paths to printer utility.
3. Run full suite + smoke output checks.
