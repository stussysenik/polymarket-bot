## Why

Pretty JSON is now default and great for humans, but scripting workflows often need compact single-line JSON. We need an explicit compact mode without losing readability defaults.

## What Changes

- Add `--compact-json` flag to structured-output CLI commands.
- Route JSON rendering through existing printer helper with mode control.
- Add tests for compact output behavior and regression safety.

## Capabilities

### New Capabilities
- `cli-json-mode-toggle`: per-command choice between pretty and compact JSON.

### Modified Capabilities
- `kalshi-demo-cli`: `--json` remains pretty by default, optional compact mode for scripts.

## Impact

- Updates `kalshi_demo/cli.py` and tests.
- No changes to execution/risk logic.
