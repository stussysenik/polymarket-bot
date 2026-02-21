## Why

The order executor works, but operational visibility is weak from terminal output. We need a fast, readable CLI view for open markets and execution state so decisions can be made without opening the web UI.

## What Changes

- Add terminal visualization helpers for compact status cards and table views.
- Add market data wrappers for fetching open demo markets and creating printable snapshots.
- Extend CLI with telemetry subcommands (`markets`, `watch`) while preserving existing order flow.
- Add layer-gated tests for formatter, market ingestion, and CLI command behavior.

## Capabilities

### New Capabilities
- `terminal-market-telemetry`: Render readable market snapshots and watch updates directly in the terminal.

### Modified Capabilities
- None.

## Impact

- New modules for terminal formatting and market reads.
- CLI behavior expands to multi-command mode.
- No breaking API changes for existing order submission path.
