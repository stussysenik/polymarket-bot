from __future__ import annotations

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

from .health import SLOThresholds, evaluate_health
from .metrics_store import DuckDBMetricsStore


def create_metrics_app(
    *,
    log_file: str = "logs/kalshi_demo_events.jsonl",
    title: str = "Kalshi Demo Metrics API",
) -> FastAPI:
    app = FastAPI(title=title)
    store = DuckDBMetricsStore(log_file)

    @app.get("/health")
    def health() -> dict:
        return {"ok": True, "log_file": log_file}

    @app.get("/api/summary")
    def summary() -> dict:
        return store.summary()

    @app.get("/api/status-timeline")
    def status_timeline(limit: int = Query(default=500, ge=1, le=5000)) -> list[dict]:
        return store.status_timeline(limit=limit)

    @app.get("/api/latency-timeline")
    def latency_timeline(limit: int = Query(default=500, ge=1, le=5000)) -> list[dict]:
        return store.latency_timeline(limit=limit)

    @app.get("/api/recent")
    def recent(limit: int = Query(default=100, ge=1, le=1000)) -> list[dict]:
        return store.recent(limit=limit)

    @app.get("/api/ticker-performance")
    def ticker_performance(limit: int = Query(default=50, ge=1, le=1000)) -> list[dict]:
        return store.ticker_performance(limit=limit)

    @app.get("/api/latency-buckets")
    def latency_buckets() -> list[dict]:
        return store.latency_buckets()

    @app.get("/api/inference-speed")
    def inference_speed(
        iterations: int = Query(default=5, ge=1, le=100),
        timeline_limit: int = Query(default=500, ge=1, le=5000),
        recent_limit: int = Query(default=100, ge=1, le=1000),
    ) -> dict:
        return store.inference_speed(
            iterations=iterations,
            timeline_limit=timeline_limit,
            recent_limit=recent_limit,
        )

    @app.get("/api/health")
    def health_state(
        iterations: int = Query(default=3, ge=1, le=100),
        timeline_limit: int = Query(default=500, ge=1, le=5000),
        recent_limit: int = Query(default=100, ge=1, le=1000),
        min_events: int = Query(default=20, ge=1, le=1000000),
        max_error_rate_pct: float = Query(default=5.0, gt=0.0, le=100.0),
        max_latency_p95_ms: float = Query(default=750.0, gt=0.0, le=100000.0),
        max_latency_p99_ms: float = Query(default=1000.0, gt=0.0, le=100000.0),
        max_speed_summary_p95_ms: float = Query(default=20.0, gt=0.0, le=100000.0),
        max_speed_timeline_p95_ms: float = Query(default=20.0, gt=0.0, le=100000.0),
    ) -> dict:
        thresholds = SLOThresholds(
            min_events=min_events,
            max_error_rate_pct=max_error_rate_pct,
            max_latency_p95_ms=max_latency_p95_ms,
            max_latency_p99_ms=max_latency_p99_ms,
            max_speed_summary_p95_ms=max_speed_summary_p95_ms,
            max_speed_timeline_p95_ms=max_speed_timeline_p95_ms,
        )
        summary_payload = store.summary()
        speed_payload = store.inference_speed(
            iterations=iterations,
            timeline_limit=timeline_limit,
            recent_limit=recent_limit,
        )
        return evaluate_health(summary_payload, speed_payload, thresholds=thresholds)

    @app.get("/api/dashboard-data")
    def dashboard_data(
        status_limit: int = Query(default=500, ge=1, le=5000),
        latency_limit: int = Query(default=500, ge=1, le=5000),
        recent_limit: int = Query(default=50, ge=1, le=500),
        ticker_limit: int = Query(default=25, ge=1, le=500),
        speed_iterations: int = Query(default=3, ge=1, le=50),
        min_events: int = Query(default=20, ge=1, le=1000000),
        max_error_rate_pct: float = Query(default=5.0, gt=0.0, le=100.0),
        max_latency_p95_ms: float = Query(default=750.0, gt=0.0, le=100000.0),
        max_latency_p99_ms: float = Query(default=1000.0, gt=0.0, le=100000.0),
        max_speed_summary_p95_ms: float = Query(default=20.0, gt=0.0, le=100000.0),
        max_speed_timeline_p95_ms: float = Query(default=20.0, gt=0.0, le=100000.0),
    ) -> dict:
        thresholds = SLOThresholds(
            min_events=min_events,
            max_error_rate_pct=max_error_rate_pct,
            max_latency_p95_ms=max_latency_p95_ms,
            max_latency_p99_ms=max_latency_p99_ms,
            max_speed_summary_p95_ms=max_speed_summary_p95_ms,
            max_speed_timeline_p95_ms=max_speed_timeline_p95_ms,
        )
        summary_payload = store.summary()
        speed_payload = store.inference_speed(
            iterations=speed_iterations,
            timeline_limit=status_limit,
            recent_limit=recent_limit,
        )
        return {
            "summary": summary_payload,
            "status_timeline": store.status_timeline(limit=status_limit),
            "latency_timeline": store.latency_timeline(limit=latency_limit),
            "recent": store.recent(limit=recent_limit),
            "ticker_performance": store.ticker_performance(limit=ticker_limit),
            "latency_buckets": store.latency_buckets(),
            "inference_speed": speed_payload,
            "health": evaluate_health(
                summary_payload, speed_payload, thresholds=thresholds
            ),
        }

    @app.get("/", response_class=HTMLResponse)
    def dashboard() -> str:
        return _dashboard_html()

    return app


def _dashboard_html() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Kalshi Metrics Dashboard</title>
  <link rel="stylesheet" href="https://unpkg.com/carbon-components/css/carbon-components.min.css">
  <style>
    body {
      margin: 0;
      background: #f4f4f4;
      color: #161616;
      font-family: "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
    }
    .shell { max-width: 1280px; margin: 0 auto; padding: 24px; }
    .hero { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 16px; }
    .hero h1 { margin: 0; font-size: 1.5rem; }
    .muted { color: #525252; font-size: 0.9rem; }
    .health-banner {
      border: 1px solid #dde1e6;
      border-left-width: 6px;
      border-radius: 4px;
      background: #fff;
      padding: 10px 12px;
      margin-bottom: 12px;
      font-size: 0.92rem;
    }
    .health-healthy { border-left-color: #198038; }
    .health-degraded { border-left-color: #f1c21b; }
    .health-critical { border-left-color: #da1e28; }
    .kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 12px; }
    .kpi { background: #fff; border: 1px solid #dde1e6; padding: 14px; border-radius: 4px; }
    .kpi .label { color: #525252; font-size: 0.8rem; margin-bottom: 6px; }
    .kpi .value { font-size: 1.4rem; font-weight: 600; }
    .charts { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
    .panel { background: #fff; border: 1px solid #dde1e6; border-radius: 4px; padding: 12px; }
    .panel h2 { margin: 0 0 8px 0; font-size: 1rem; }
    .mini-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
    .table-wrap { background: #fff; border: 1px solid #dde1e6; border-radius: 4px; padding: 12px; overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    th, td { text-align: left; border-bottom: 1px solid #e0e0e0; padding: 8px; white-space: nowrap; }
    th { color: #525252; font-weight: 600; }
    @media (max-width: 980px) {
      .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .charts { grid-template-columns: 1fr; }
      .mini-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <div class="hero">
      <h1>Kalshi Metrics Dashboard</h1>
      <div class="muted" id="generatedAt">loading...</div>
    </div>
    <div id="healthBanner" class="health-banner">Health: loading...</div>

    <div class="kpis">
      <div class="kpi"><div class="label">Events</div><div class="value" id="kpiEvents">-</div></div>
      <div class="kpi"><div class="label">Errors</div><div class="value" id="kpiErrors">-</div></div>
      <div class="kpi"><div class="label">P50 Latency (ms)</div><div class="value" id="kpiP50">-</div></div>
      <div class="kpi"><div class="label">P95 Latency (ms)</div><div class="value" id="kpiP95">-</div></div>
    </div>

    <div class="charts">
      <div class="panel">
        <h2>Status Timeline</h2>
        <canvas id="statusChart" height="220"></canvas>
      </div>
      <div class="panel">
        <h2>Latency Timeline</h2>
        <canvas id="latencyChart" height="220"></canvas>
      </div>
    </div>

    <div class="mini-grid">
      <div class="panel">
        <h2>Inference Speed (ms)</h2>
        <table>
          <thead><tr><th>probe</th><th>p50</th><th>p95</th><th>max</th></tr></thead>
          <tbody id="speedBody"></tbody>
        </table>
      </div>
      <div class="panel">
        <h2>Latency Buckets</h2>
        <table>
          <thead><tr><th>bucket</th><th>count</th></tr></thead>
          <tbody id="bucketBody"></tbody>
        </table>
      </div>
    </div>
    <div class="table-wrap">
      <h2 style="margin-top:0;font-size:1rem;">SLO Checks</h2>
      <table>
        <thead>
          <tr>
            <th>check</th>
            <th>status</th>
            <th>severity</th>
            <th>value</th>
            <th>threshold</th>
            <th>message</th>
          </tr>
        </thead>
        <tbody id="sloBody"></tbody>
      </table>
    </div>

    <div class="table-wrap">
      <h2 style="margin-top:0;font-size:1rem;">Ticker Performance</h2>
      <table>
        <thead>
          <tr>
            <th>ticker</th>
            <th>events</th>
            <th>accepted_201</th>
            <th>errors_4xx_5xx</th>
            <th>accept_rate_pct</th>
            <th>latency_p50_ms</th>
            <th>latency_p95_ms</th>
          </tr>
        </thead>
        <tbody id="tickerBody"></tbody>
      </table>
    </div>

    <div class="table-wrap">
      <h2 style="margin-top:0;font-size:1rem;">Recent Events</h2>
      <table>
        <thead>
          <tr>
            <th>ts</th>
            <th>kind</th>
            <th>ticker</th>
            <th>status</th>
            <th>latency_ms</th>
            <th>error</th>
          </tr>
        </thead>
        <tbody id="recentBody"></tbody>
      </table>
    </div>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <script>
    const format = (v) => (v === null || v === undefined || v === '' ? '-' : String(v));
    function render(data) {
      const summary = data.summary || {};
      const latency = summary.latency_ms || {};
      const statusTimeline = data.status_timeline || [];
      const latencyTimeline = data.latency_timeline || [];
      const recent = data.recent || [];
      const tickerPerformance = data.ticker_performance || [];
      const latencyBuckets = data.latency_buckets || [];
      const inferenceSpeed = data.inference_speed || {};
      const health = data.health || {};

      document.getElementById('generatedAt').textContent = 'UTC ' + new Date().toISOString();
      document.getElementById('kpiEvents').textContent = format(summary.event_count || 0);
      document.getElementById('kpiErrors').textContent = format(summary.error_count || 0);
      document.getElementById('kpiP50').textContent = format(latency.p50);
      document.getElementById('kpiP95').textContent = format(latency.p95);
      const banner = document.getElementById('healthBanner');
      const healthStatus = format(health.status || 'unknown');
      banner.textContent = `Health: ${healthStatus} | Alerts: ${(health.alerts || []).length}`;
      banner.className = 'health-banner health-' + healthStatus;

      const recentBody = document.getElementById('recentBody');
      recentBody.innerHTML = recent.map((r) =>
        `<tr><td>${format(r.ts)}</td><td>${format(r.kind)}</td><td>${format(r.ticker)}</td><td>${format(r.status_code)}</td><td>${format(r.latency_ms)}</td><td>${format(r.error)}</td></tr>`
      ).join('');

      const tickerBody = document.getElementById('tickerBody');
      tickerBody.innerHTML = tickerPerformance.map((r) =>
        `<tr><td>${format(r.ticker)}</td><td>${format(r.events)}</td><td>${format(r.accepted_201)}</td><td>${format(r.errors_4xx_5xx)}</td><td>${format(r.accept_rate_pct)}</td><td>${format(r.latency_p50_ms)}</td><td>${format(r.latency_p95_ms)}</td></tr>`
      ).join('');

      const bucketBody = document.getElementById('bucketBody');
      bucketBody.innerHTML = latencyBuckets.map((r) =>
        `<tr><td>${format(r.bucket)}</td><td>${format(r.count)}</td></tr>`
      ).join('');

      const speedBody = document.getElementById('speedBody');
      const speedKeys = ['summary_ms','status_timeline_ms','latency_timeline_ms','recent_ms','ticker_performance_ms'];
      speedBody.innerHTML = speedKeys.map((k) => {
        const row = inferenceSpeed[k] || {};
        return `<tr><td>${k}</td><td>${format(row.p50)}</td><td>${format(row.p95)}</td><td>${format(row.max)}</td></tr>`;
      }).join('');

      const sloBody = document.getElementById('sloBody');
      sloBody.innerHTML = (health.checks || []).map((c) =>
        `<tr><td>${format(c.name)}</td><td>${format(c.status)}</td><td>${format(c.severity)}</td><td>${format(c.value)}</td><td>${format(c.threshold)}</td><td>${format(c.message)}</td></tr>`
      ).join('');

      if (window.Chart) {
        new Chart(document.getElementById('statusChart'), {
          type: 'line',
          data: {
            labels: statusTimeline.map(x => x.ts),
            datasets: [
              { label: 'ok_2xx', data: statusTimeline.map(x => x.ok_2xx || 0), borderColor: '#198038', tension: 0.2, pointRadius: 1.5 },
              { label: 'err_4xx_5xx', data: statusTimeline.map(x => x.err_4xx_5xx || 0), borderColor: '#da1e28', tension: 0.2, pointRadius: 1.5 },
              { label: 'unknown', data: statusTimeline.map(x => x.unknown || 0), borderColor: '#697077', tension: 0.2, pointRadius: 1.5 }
            ]
          },
          options: { responsive: true, maintainAspectRatio: false }
        });

        new Chart(document.getElementById('latencyChart'), {
          type: 'line',
          data: {
            labels: latencyTimeline.map(x => x.ts),
            datasets: [
              { label: 'latency_ms', data: latencyTimeline.map(x => x.latency_ms || 0), borderColor: '#0f62fe', tension: 0.2, pointRadius: 1.5 }
            ]
          },
          options: { responsive: true, maintainAspectRatio: false }
        });
      }
    }

    fetch('/api/dashboard-data?status_limit=500&latency_limit=500&recent_limit=50&ticker_limit=25&speed_iterations=3')
      .then((r) => r.json())
      .then((data) => render(data))
      .catch((err) => {
        document.getElementById('generatedAt').textContent = 'load error: ' + err;
      });
  </script>
</body>
</html>
"""
