# polymarket-bot

Lean, testable prediction-market trading workspace focused on Kalshi demo execution, telemetry, guardrails, and fast iteration.

## What is shipped

- `kalshi_demo/`: Python execution + telemetry pipeline
  - Authenticated order placement (RSA-PSS)
  - Market polling and terminal tables
  - JSONL event logging
  - Analytics, latency probes, soak testing
  - DuckDB-backed metrics API + local dashboard
  - SLO + guardrail gate with terminal visualization
- `zig_weather/`: Zig vertical slice for deterministic weather decision logic
- `openspec/changes/`: gated slice history (`/opsx:new` -> `/opsx:apply` workflow)
- `tests/`: unit + integration tests for CLI/modules

## Quick start

```bash
cd /Users/senik/Desktop/polymarket-bot
python3 -m pip install -r requirements.txt 2>/dev/null || true

# load demo credentials
set -a; source .env.local; set +a

# list markets
python3 -m kalshi_demo.cli markets --limit 10

# place one demo order
python3 -m kalshi_demo.cli order --ticker "<REAL_TICKER>" --yes-price 10 --count 1

# run hard gate check (JSON)
python3 -m kalshi_demo.cli gate --mode hard --json

# run hard gate check (terminal visualization)
python3 -m kalshi_demo.cli gate --mode hard --viz

# serve live dashboard
python3 -m kalshi_demo.cli api --host 127.0.0.1 --port 8765
```

## CLI surface

- `order`: place demo order
- `markets`: fetch open markets
- `watch`: terminal market watch loop
- `stream`: Kalshi WebSocket live stream or replay
- `analytics`: summarize JSONL events
- `latency`: endpoint latency probes
- `soak`: repeated dry-run/execute loop
- `dashboard`: write static HTML dashboard
- `api`: serve live dashboard + API
- `speed`: metrics-query speed benchmark
- `slo`: health evaluation against thresholds
- `gate`: guardrail decision (`off|warn|hard`), optional `--viz`

## Testing

```bash
python3 -m pytest tests -q
cd zig_weather && zig build test
```

## Gated workflow

For each slice:

1. Create spec slice (`/opsx:new`)
2. Implement minimal code
3. Run unit/integration tests
4. Run gate checks (`slo`/`gate`)
5. Only then start next slice (`/opsx:apply`)

## Notes

- Secrets are expected in `.env.local` and ignored by git.
- `logs/` is runtime-only and ignored by git.
