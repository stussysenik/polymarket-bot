## Why

Operators need a fast, readable, terminal-first view of decision state and latency behavior. Raw JSON is precise but slow to scan under live trading pressure.

## What Changes

- Add ASCII sparkline/timeline rendering for latency and status mix.
- Add a compact guardrail visualization panel for decision + health checks.
- Add CLI integration via `gate --viz` controls.

## Capabilities

### New Capabilities
- `gate-viz`: terminal wrapper for decision, health summary, and latency timeline.

### Modified Capabilities
- `kalshi-gate`: optional visualization mode while preserving current JSON/text outputs.

## Impact

- Updates `kalshi_demo/terminal_view.py`, `kalshi_demo/cli.py`, `kalshi_demo/guardrails.py`.
- Adds tests for rendering and CLI integration.
