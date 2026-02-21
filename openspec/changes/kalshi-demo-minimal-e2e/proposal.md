## Why

We need a deterministic way to place a Kalshi demo order end-to-end without manual clicking so we can validate auth, payload correctness, and order routing before adding strategy logic. Building this now gives a fast, safe path to prove execution behavior with fake funds.

## What Changes

- Add a minimal Python execution path that signs Kalshi demo API requests and submits a single limit order payload.
- Add strict input validation and deterministic payload builders to reduce runtime ambiguity.
- Add layered tests that gate progress: auth/signing first, payload construction second, HTTP execution wrapper third.
- Add a small CLI entrypoint for repeatable local execution.

## Capabilities

### New Capabilities
- `kalshi-demo-order-execution`: Generate authenticated Kalshi demo requests and submit a validated limit order via a minimal CLI.

### Modified Capabilities
- None.

## Impact

- New code under a small Python module plus tests.
- New runtime dependency on `cryptography` for RSA-PSS signing.
- No production trading impact; scope is demo-only.
