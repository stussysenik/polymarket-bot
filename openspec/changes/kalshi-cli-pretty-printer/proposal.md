## Why

JSON output currently appears mostly single-line, which is hard to scan during rapid operations. We need consistent human-readable pretty printing for all CLI machine-output paths.

## What Changes

- Add a dedicated pretty-printer utility for deterministic JSON/pprint rendering.
- Standardize CLI output formatting in `--json` and structured command outputs.
- Add tests to lock formatting behavior and prevent regressions.

## Capabilities

### New Capabilities
- `cli-pretty-printer`: one place to render structured payloads in readable format.

### Modified Capabilities
- `kalshi-demo-cli`: JSON outputs become consistently pretty-formatted by default.

## Impact

- Adds `kalshi_demo/printer.py`.
- Updates `kalshi_demo/cli.py` output paths.
- No changes to execution logic or network behavior.
