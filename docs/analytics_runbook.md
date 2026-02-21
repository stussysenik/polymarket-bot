# Kalshi Demo Analytics Runbook

## 1) Data location

- Default event log: `logs/kalshi_demo_events.jsonl`
- Format: one JSON object per line (append-only)

## 2) Core commands

- Run reproducible API smoke matrix (public + signed + negative cases):
  - `set -a; source .env.local; set +a`
  - `scripts/kalshi_api_matrix.sh`
  - Output artifact: `logs/api_matrix_<UTC>.txt`
- Run live WebSocket stream smoke:
  - `set -a; source .env.local; set +a`
  - `python3 -m kalshi_demo.cli stream --duration 10 --max-messages 20 --json`
- Replay captured stream events:
  - `python3 -m kalshi_demo.cli stream --replay-file logs/kalshi_demo_events.jsonl --max-messages 20 --json`
- Probe endpoint latency:
  - `python3 -m kalshi_demo.cli latency --runs 20`
- Run 15-minute dry-run soak:
  - `python3 -m kalshi_demo.cli soak --duration 900 --interval 30 --ticker "<TICKER>"`
- Run 15-minute execute soak (demo trading):
  - `set -a; source .env.local; set +a`
  - `python3 -m kalshi_demo.cli soak --duration 900 --interval 30 --ticker "<TICKER>" --yes-price 10 --count 1 --execute`
- View KPIs and recent events:
  - `python3 -m kalshi_demo.cli analytics --tail 30`
- Export machine-readable analytics:
  - `python3 -m kalshi_demo.cli analytics --tail 100 --json`
  - Note: `--json` outputs are pretty-printed (multiline, sorted keys) by default.
- Generate local HTML dashboard:
  - `python3 -m kalshi_demo.cli dashboard --out logs/kalshi_demo_dashboard.html`
  - `open logs/kalshi_demo_dashboard.html`
- Run live local API dashboard:
  - `python3 -m kalshi_demo.cli api --host 127.0.0.1 --port 8765`
  - Open `http://127.0.0.1:8765`
  - JSON endpoints:
    - `http://127.0.0.1:8765/api/summary`
    - `http://127.0.0.1:8765/api/dashboard-data`
    - `http://127.0.0.1:8765/api/ticker-performance`
    - `http://127.0.0.1:8765/api/latency-buckets`
    - `http://127.0.0.1:8765/api/inference-speed`
    - `http://127.0.0.1:8765/api/health`
- Run CLI inference-speed probe:
  - `python3 -m kalshi_demo.cli speed --iterations 5 --timeline-limit 200 --recent-limit 50`
- Run CLI SLO guardrail check:
  - `python3 -m kalshi_demo.cli slo --iterations 3 --timeline-limit 200 --recent-limit 50`
- Run guardrail action decision (pre-trade gate):
  - `python3 -m kalshi_demo.cli gate --mode hard --json`
- Enforce guardrails on order execution:
  - Hard-stop mode:
    - `python3 -m kalshi_demo.cli order --ticker "<TICKER>" --yes-price 10 --count 1 --guardrail-mode hard`
  - Warning mode:
    - `python3 -m kalshi_demo.cli order --ticker "<TICKER>" --yes-price 10 --count 1 --guardrail-mode warn`

## 3) Fast analysis from JSONL

- Last 20 lines:
  - `tail -n 20 logs/kalshi_demo_events.jsonl`
- Status code counts:
  - `python3 - <<'PY'\nimport json\nfrom collections import Counter\nc=Counter()\nfor line in open('logs/kalshi_demo_events.jsonl'):\n    e=json.loads(line)\n    c[e.get('status_code', 'none')] += 1\nprint(dict(c))\nPY`

## 4) Visual dashboard stack (lean)

Phase A (already shipped):
- CLI tables for latency/soak/analytics.
- Single-file HTML dashboard artifact from JSONL logs.
- Live FastAPI dashboard + DuckDB query backend.
- Inference-speed profiling and per-ticker/latency-bucket metrics.
- SLO health status (`healthy/degraded/critical`) with alert checks.
- Automatic guardrail actions (`off|warn|hard`) with optional execution blocking.

Phase B (next):
- Query engine: DuckDB reading JSONL.
- API: FastAPI (read-only metrics endpoints).
- UI: React + Carbon Design System components + `@carbon/charts`.

## 5) Czech + IBM design direction

- Czech gov style:
  - Consistent templates/layouts, plain language, strict accessibility.
- IBM style:
  - IBM Plex typography, dense but readable information hierarchy, clarity-first charts.

References:
- https://designsystem.gov.cz/zaciname/o-design-systemu.html
- https://designsystem.gov.cz/pravidla/pro-koho-je-design-system-povinny.html
- https://www.dia.gov.cz/cs/nase-cinnosti/na-cem-pracujeme/design-system
- https://carbondesignsystem.com/designing/design-resources/
- https://www.ibm.com/design/language/data-visualization/charts/
