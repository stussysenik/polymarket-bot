## 1. Layer 1 - Stream Core (Gate 1)

- [x] 1.1 Add `ws_stream.py` with URL builder, subscribe command builder, live stream loop, and replay loader
- [x] 1.2 Add focused unit tests for normalization, replay loading, and reconnect behavior
- [x] 1.3 Run focused Gate 1 tests before proceeding

## 2. Layer 2 - CLI Integration (Gate 2)

- [x] 2.1 Add `stream` CLI command (live + replay)
- [x] 2.2 Add focused CLI tests for stream command
- [x] 2.3 Run focused Gate 2 tests before proceeding

## 3. Layer 3 - Regression + Live Smoke (Gate 3)

- [x] 3.1 Run full Python + Zig tests
- [x] 3.2 Run live `stream` smoke against Kalshi demo WS
- [x] 3.3 Mark OpenSpec slice complete
