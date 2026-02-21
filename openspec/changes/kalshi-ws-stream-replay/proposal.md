## Why

REST polling is useful but not enough for real-time market reaction. We need first-class WebSocket ingestion and a deterministic replay path so strategy behavior can be tested and reproduced exactly.

## What Changes

- Add a minimal Kalshi WebSocket stream module (connect, subscribe, receive, reconnect).
- Add replay loader to play back recorded WS messages from JSONL.
- Add a CLI `stream` command supporting both live and replay modes.

## Capabilities

### New Capabilities
- `kalshi-ws-live-stream`: authenticated stream ingestion from Kalshi WS.
- `kalshi-ws-replay`: deterministic replay of saved WS payloads.

### Modified Capabilities
- `kalshi-cli`: new `stream` command for live/replay operations.

## Impact

- Adds `kalshi_demo/ws_stream.py`.
- Updates `kalshi_demo/cli.py` and tests.
- Adds dedicated stream/replay unit tests.
