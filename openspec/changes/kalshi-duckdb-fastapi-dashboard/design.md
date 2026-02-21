## Context

Prompt focus: reproducibility + visual feedback + data completeness. Existing pipeline is append-only logs plus CLI/static dashboard output. This slice adds a proper local metrics API layer and live dashboard shell.

## Goals / Non-Goals

**Goals:**
- DuckDB as query engine over existing JSONL logs.
- FastAPI read-only endpoints.
- Carbon-inspired dashboard UI with trend charts.
- Keep server setup one command from CLI.

**Non-Goals:**
- No auth/multi-user API.
- No write endpoints.
- No strategy/risk logic changes.

## Decisions

1. Parse JSONL lines using DuckDB `read_csv` + `json_extract_string`.
Rationale: robust against sparse schemas and malformed lines.

2. Keep API stateless and read-through from file each request.
Rationale: correctness over caching complexity.

3. Serve dashboard shell from same FastAPI process.
Rationale: zero extra frontend build tooling.

## Risks / Trade-offs

- Large logs increase query latency -> mitigate with pagination/limits.
- No auth means local use only -> bind to localhost by default.

## Migration Plan

1. Add DuckDB query store + tests.
2. Add FastAPI app + endpoint/dashboard tests.
3. Wire CLI server command + smoke checks.
