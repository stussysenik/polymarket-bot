# Docs

## Architecture

- `kalshi_demo/`
  - `auth.py`: RSA-PSS signing headers
  - `payload.py`: validated order payload construction
  - `execution.py`: signed HTTP execution layer
  - `market_data.py`: open markets + snapshots
  - `analytics.py`: JSONL summaries/percentiles
  - `metrics_store.py`: DuckDB-backed query engine
  - `metrics_api.py`: FastAPI endpoints + dashboard data
  - `health.py`: SLO checks and health status
  - `guardrails.py`: gate decision evaluation
  - `terminal_view.py`: table + sparkline terminal rendering
  - `printer.py`: pretty/JSON output helpers
  - `cli.py`: command entrypoint
- `zig_weather/`
  - deterministic decision slice in Zig

## CLI reference

```bash
python3 -m kalshi_demo.cli markets --limit 10
python3 -m kalshi_demo.cli watch --limit 5 --interval 1.0
python3 -m kalshi_demo.cli stream --duration 10 --max-messages 20 --json
python3 -m kalshi_demo.cli stream --replay-file logs/kalshi_demo_events.jsonl --max-messages 20 --json
python3 -m kalshi_demo.cli order --ticker "<TICKER>" --yes-price 10 --count 1
python3 -m kalshi_demo.cli analytics --tail 30
python3 -m kalshi_demo.cli latency --runs 20
python3 -m kalshi_demo.cli soak --duration 900 --interval 30 --ticker "<TICKER>" --yes-price 10 --count 1 --execute
python3 -m kalshi_demo.cli speed --iterations 5
python3 -m kalshi_demo.cli slo --iterations 3 --json
python3 -m kalshi_demo.cli gate --mode hard --json
python3 -m kalshi_demo.cli gate --mode hard --viz
python3 -m kalshi_demo.cli dashboard --out logs/kalshi_demo_dashboard.html
python3 -m kalshi_demo.cli api --host 127.0.0.1 --port 8765
```

## Gate workflow

### Hard gate before execution

```bash
python3 -m kalshi_demo.cli gate --mode hard --json
```

Expected behavior:
- `allow=true` => execution can proceed
- `allow=false` => stop trading, inspect health and latency outliers

### Visual gate panel

```bash
python3 -m kalshi_demo.cli gate --mode hard --viz --viz-width 88 --spark-width 26
```

Shows:
- decision/mode/reason
- health status and triggered checks
- status timeline sparkline
- latency timeline sparkline

## Live dashboard

Start service:

```bash
python3 -m kalshi_demo.cli api --host 127.0.0.1 --port 8765
```

Open:
- `http://127.0.0.1:8765/`
- `http://127.0.0.1:8765/api/summary`
- `http://127.0.0.1:8765/api/dashboard-data`
- `http://127.0.0.1:8765/api/health`

If port is busy:

```bash
lsof -nP -iTCP:8765 -sTCP:LISTEN
kill <PID>
# or use another port
python3 -m kalshi_demo.cli api --port 8766
```

## Testing

```bash
python3 -m pytest tests -q
cd zig_weather && zig build test
```

## Secrets and runtime files

- Put credentials in `.env.local`:
  - `KALSHI_KEY_ID`
  - `KALSHI_KEY_FILE`
- Do not commit keys/logs.
- `.gitignore` excludes `.env*`, key files, and `logs/`.

## Production safety notes

- Demo success does not imply production readiness.
- Keep `gate --mode hard` enabled for all automated runs.
- Require passing soak + latency checks before strategy changes.
- Add replay validation on historical data before scaling live capital.
