## Why

We have proven Kalshi demo order plumbing in Python, but strategy execution is not yet reproducible/retraceable for weather alpha. We need a minimal Zig core that is deterministic, testable, and fast enough to become the long-term hot path.

## What Changes

- Add a small Zig executable for weather decisioning from normalized market state.
- Add deterministic domain types and O(1) signal evaluation logic.
- Add orderbook normalization from Kalshi-like JSON snapshots to internal state.
- Add replay-friendly CLI mode that reads snapshot + observation and prints decision.
- Gate every layer with `zig test` before moving forward.

## Capabilities

### New Capabilities
- `zig-weather-core`: Deterministic weather edge evaluation in Zig.
- `zig-weather-replay-cli`: Reproducible command-line decision replay.

### Modified Capabilities
- None.

## Impact

- Adds a standalone Zig project under `zig_weather/`.
- No breaking changes to existing Python Kalshi demo CLI.
- Provides migration base for future Rust/Zig hot-path comparison.
