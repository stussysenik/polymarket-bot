from __future__ import annotations

import html
import json
import os
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Sequence

from .analytics import summarize_events


def build_dashboard_data(
    events: Sequence[Mapping[str, Any]],
    *,
    max_points: int = 400,
) -> Dict[str, Any]:
    return {
        "summary": summarize_events(events),
        "status_buckets": reduce_status_buckets(events),
        "status_timeline": reduce_status_timeline(events, max_points=max_points),
        "latency_timeline": reduce_latency_timeline(events, max_points=max_points),
    }


def render_dashboard_html(
    data: Mapping[str, Any],
    *,
    title: str = "Kalshi Demo Analytics Dashboard",
    generated_at: datetime | None = None,
) -> str:
    ts = (generated_at or datetime.now(timezone.utc)).isoformat()
    safe_title = html.escape(title)
    payload = json.dumps(data, separators=(",", ":"), sort_keys=True)
    payload_html = html.escape(payload)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{safe_title}</title>
  <style>
    :root {{
      --bg: #f4f4f4;
      --panel: #ffffff;
      --ink: #161616;
      --muted: #525252;
      --line: #dde1e6;
      --accent: #0f62fe;
      --danger: #da1e28;
      --ok: #198038;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
      background: radial-gradient(circle at 10% 0%, #eef4ff 0%, var(--bg) 55%);
      color: var(--ink);
    }}
    .wrap {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
    .head {{
      display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
      margin-bottom: 14px;
    }}
    h1 {{ margin: 0; font-size: 1.4rem; letter-spacing: 0.01em; }}
    .sub {{ color: var(--muted); font-size: 0.9rem; }}
    .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 12px; }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      min-height: 86px;
    }}
    .label {{ color: var(--muted); font-size: 0.82rem; margin-bottom: 8px; }}
    .val {{ font-size: 1.35rem; font-weight: 700; }}
    .charts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
    }}
    .panel h2 {{ font-size: 1rem; margin: 0 0 8px 0; }}
    .table {{
      margin-top: 12px;
      width: 100%;
      border-collapse: collapse;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      font-size: 0.85rem;
    }}
    .table th, .table td {{
      border-bottom: 1px solid var(--line);
      padding: 8px;
      text-align: left;
      white-space: nowrap;
    }}
    .table th {{
      background: #f8f9fa;
      color: var(--muted);
      font-weight: 600;
    }}
    @media (max-width: 960px) {{
      .grid {{ grid-template-columns: repeat(2, 1fr); }}
      .charts {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <h1>{safe_title}</h1>
      <div class="sub">Generated UTC {html.escape(ts)}</div>
    </div>
    <div class="grid">
      <div class="card"><div class="label">Events</div><div class="val" id="kpi-events">-</div></div>
      <div class="card"><div class="label">Errors</div><div class="val" id="kpi-errors">-</div></div>
      <div class="card"><div class="label">P50 Latency (ms)</div><div class="val" id="kpi-p50">-</div></div>
      <div class="card"><div class="label">P95 Latency (ms)</div><div class="val" id="kpi-p95">-</div></div>
    </div>
    <div class="charts">
      <div class="panel">
        <h2>Status Mix</h2>
        <canvas id="statusMixChart" height="220"></canvas>
      </div>
      <div class="panel">
        <h2>Latency Trend</h2>
        <canvas id="latencyTrendChart" height="220"></canvas>
      </div>
    </div>
    <table class="table" id="timelineTable">
      <thead>
        <tr>
          <th>timestamp</th>
          <th>event_count</th>
          <th>ok_2xx</th>
          <th>err_4xx_5xx</th>
          <th>unknown</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
  </div>

  <script id="dashboard-payload" type="application/json">{payload_html}</script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <script>
    (function() {{
      const raw = document.getElementById('dashboard-payload').textContent || '{{}}';
      const data = JSON.parse(raw);
      const summary = data.summary || {{}};
      const latency = summary.latency_ms || {{}};
      const buckets = data.status_buckets || {{}};
      const latencyTimeline = data.latency_timeline || [];
      const statusTimeline = data.status_timeline || [];

      const setText = (id, value) => {{
        const node = document.getElementById(id);
        if (node) node.textContent = value ?? '-';
      }};
      setText('kpi-events', summary.event_count ?? 0);
      setText('kpi-errors', summary.error_count ?? 0);
      setText('kpi-p50', latency.p50 ?? '-');
      setText('kpi-p95', latency.p95 ?? '-');

      const tableBody = document.querySelector('#timelineTable tbody');
      if (tableBody) {{
        tableBody.innerHTML = statusTimeline.map((row) =>
          `<tr><td>${{row.ts || ''}}</td><td>${{row.count || 0}}</td><td>${{row.ok_2xx || 0}}</td><td>${{row.err_4xx_5xx || 0}}</td><td>${{row.unknown || 0}}</td></tr>`
        ).join('');
      }}

      if (window.Chart) {{
        new Chart(document.getElementById('statusMixChart'), {{
          type: 'doughnut',
          data: {{
            labels: Object.keys(buckets),
            datasets: [{{
              label: 'status buckets',
              data: Object.values(buckets),
              backgroundColor: ['#0f62fe','#198038','#da1e28','#8a3ffc','#697077','#9f1853'],
            }}]
          }},
          options: {{ responsive: true, plugins: {{ legend: {{ position: 'bottom' }} }} }}
        }});

        new Chart(document.getElementById('latencyTrendChart'), {{
          type: 'line',
          data: {{
            labels: latencyTimeline.map((x) => x.ts),
            datasets: [{{
              label: 'latency (ms)',
              data: latencyTimeline.map((x) => x.latency_ms),
              borderColor: '#0f62fe',
              backgroundColor: 'rgba(15,98,254,0.2)',
              tension: 0.2,
              pointRadius: 1.5
            }}]
          }},
          options: {{ responsive: true, scales: {{ y: {{ beginAtZero: true }} }} }}
        }});
      }}
    }})();
  </script>
</body>
</html>
"""


def write_dashboard_html(
    events: Sequence[Mapping[str, Any]],
    out_path: str,
    *,
    title: str = "Kalshi Demo Analytics Dashboard",
    max_points: int = 400,
) -> Dict[str, Any]:
    if not out_path.strip():
        raise ValueError("out_path is required.")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    data = build_dashboard_data(events, max_points=max_points)
    html_text = render_dashboard_html(data, title=title)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(html_text)
    return data


def reduce_status_buckets(events: Sequence[Mapping[str, Any]]) -> Dict[str, int]:
    buckets: Counter[str] = Counter()
    for event in events:
        status = _to_int(event.get("status_code"))
        if status is None:
            buckets["unknown"] += 1
        elif 200 <= status <= 299:
            buckets["2xx"] += 1
        elif 400 <= status <= 499:
            buckets["4xx"] += 1
        elif 500 <= status <= 599:
            buckets["5xx"] += 1
        elif status == 0:
            buckets["0"] += 1
        else:
            buckets["other"] += 1
    return dict(buckets)


def reduce_status_timeline(
    events: Sequence[Mapping[str, Any]],
    *,
    max_points: int = 400,
) -> List[Dict[str, Any]]:
    aggregated: Dict[str, Dict[str, int]] = {}
    for event in events:
        ts = _parse_ts(event.get("ts"))
        if ts is None:
            continue
        key = _minute_key(ts)
        row = aggregated.setdefault(
            key,
            {"count": 0, "ok_2xx": 0, "err_4xx_5xx": 0, "unknown": 0},
        )
        row["count"] += 1
        status = _to_int(event.get("status_code"))
        if status is None:
            row["unknown"] += 1
        elif 200 <= status <= 299:
            row["ok_2xx"] += 1
        elif 400 <= status <= 599:
            row["err_4xx_5xx"] += 1
        elif status == 0:
            row["unknown"] += 1

    keys = sorted(aggregated.keys())
    timeline = [{"ts": key, **aggregated[key]} for key in keys]
    return _downsample_rows(timeline, max_points=max_points)


def reduce_latency_timeline(
    events: Sequence[Mapping[str, Any]],
    *,
    max_points: int = 400,
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for event in events:
        ts = _parse_ts(event.get("ts"))
        if ts is None:
            continue
        latency = _first_numeric(event, ("latency_ms", "submit_ms", "total_ms"))
        if latency is None or latency < 0:
            continue
        rows.append({"ts": ts.isoformat(), "latency_ms": round(float(latency), 3)})

    rows.sort(key=lambda item: item["ts"])
    return _downsample_rows(rows, max_points=max_points)


def _downsample_rows(
    rows: Sequence[Dict[str, Any]], *, max_points: int
) -> List[Dict[str, Any]]:
    if max_points <= 0:
        return []
    if len(rows) <= max_points:
        return list(rows)

    step = len(rows) / float(max_points)
    out: List[Dict[str, Any]] = []
    i = 0.0
    seen = set()
    while int(i) < len(rows):
        idx = int(i)
        if idx not in seen:
            out.append(rows[idx])
            seen.add(idx)
        i += step
    if rows[-1] not in out:
        out.append(rows[-1])
    return out[:max_points]


def _parse_ts(value: Any) -> datetime | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except Exception:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _minute_key(dt: datetime) -> str:
    return dt.replace(second=0, microsecond=0).isoformat()


def _to_int(value: Any) -> int | None:
    try:
        return int(value)
    except Exception:
        return None


def _first_numeric(event: Mapping[str, Any], keys: Iterable[str]) -> float | None:
    for key in keys:
        if key not in event:
            continue
        try:
            return float(event[key])
        except Exception:
            continue
    return None
