## Context

Operators need both human-readable and machine-friendly output. Current behavior is optimized for readability.

## Goals / Non-Goals

**Goals:**
- Keep pretty JSON as default.
- Add explicit compact mode via flag.
- Preserve deterministic key ordering.

**Non-Goals:**
- No global config file for output mode.
- No change to non-JSON table/card rendering.

## Decisions

1. Add `--compact-json` only on commands that support `--json`.
Rationale: keep flags explicit and local.

2. `--compact-json` only affects JSON rendering paths.
Rationale: avoid surprising behavior.

## Risks / Trade-offs

- Slightly larger parser surface.
- Need tests across representative commands.

## Migration Plan

1. Add flag to parsers + render helper use.
2. Add CLI tests for compact mode.
3. Run full regression and smoke checks.
