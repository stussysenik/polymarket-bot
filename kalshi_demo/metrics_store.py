from __future__ import annotations

import os
import time
from statistics import mean, median
from typing import Any, Dict, List, Mapping, Sequence

import duckdb


class DuckDBMetricsStore:
    def __init__(self, log_file: str) -> None:
        self.log_file = log_file

    def summary(self) -> Dict[str, Any]:
        events = self._events()
        if not events:
            return {
                "event_count": 0,
                "error_count": 0,
                "latest_ts": "",
                "status_counts": {},
                "kind_counts": {},
                "latency_ms": {},
            }

        status_counts: Dict[int, int] = {}
        kind_counts: Dict[str, int] = {}
        latencies: List[float] = []
        latest_ts = ""
        error_count = 0

        for row in events:
            kind = str(row.get("kind") or "unknown")
            kind_counts[kind] = kind_counts.get(kind, 0) + 1

            ts = str(row.get("ts") or "")
            if ts and (not latest_ts or ts > latest_ts):
                latest_ts = ts

            status_code = row.get("status_code")
            if status_code is not None:
                status = int(status_code)
                status_counts[status] = status_counts.get(status, 0) + 1

            if str(row.get("error") or "").strip():
                error_count += 1

            latency = row.get("latency_ms")
            if latency is not None and float(latency) >= 0:
                latencies.append(float(latency))

        latencies.sort()
        return {
            "event_count": len(events),
            "error_count": error_count,
            "latest_ts": latest_ts,
            "status_counts": status_counts,
            "kind_counts": kind_counts,
            "latency_ms": _latency_stats(latencies),
        }

    def status_timeline(self, *, limit: int = 500) -> List[Dict[str, Any]]:
        if limit <= 0:
            return []
        rows = self._query(
            """
            WITH events AS (
                SELECT
                    TRY_CAST(ts AS TIMESTAMP) AS ts,
                    status_code
                FROM (
                    {events_query}
                )
            )
            SELECT
                STRFTIME(DATE_TRUNC('minute', ts), '%Y-%m-%dT%H:%M:00+00:00') AS ts,
                COUNT(*) AS count,
                SUM(CASE WHEN status_code BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS ok_2xx,
                SUM(CASE WHEN status_code BETWEEN 400 AND 599 THEN 1 ELSE 0 END) AS err_4xx_5xx,
                SUM(CASE WHEN status_code IS NULL OR status_code = 0 THEN 1 ELSE 0 END) AS unknown
            FROM events
            WHERE ts IS NOT NULL
            GROUP BY 1
            ORDER BY 1
            """,
        )
        if len(rows) <= limit:
            return rows
        return _downsample(rows, limit=limit)

    def latency_timeline(self, *, limit: int = 500) -> List[Dict[str, Any]]:
        if limit <= 0:
            return []
        rows = self._query(
            """
            WITH events AS (
                SELECT
                    TRY_CAST(ts AS TIMESTAMP) AS ts,
                    latency_ms
                FROM (
                    {events_query}
                )
            )
            SELECT
                STRFTIME(ts, '%Y-%m-%dT%H:%M:%S+00:00') AS ts,
                ROUND(latency_ms, 3) AS latency_ms
            FROM events
            WHERE ts IS NOT NULL AND latency_ms IS NOT NULL AND latency_ms >= 0
            ORDER BY ts
            """,
        )
        if len(rows) <= limit:
            return rows
        return _downsample(rows, limit=limit)

    def recent(self, *, limit: int = 100) -> List[Dict[str, Any]]:
        if limit <= 0:
            return []
        rows = self._query(
            """
            WITH events AS (
                SELECT
                    ts,
                    kind,
                    ticker,
                    status_code,
                    latency_ms,
                    error,
                    TRY_CAST(ts AS TIMESTAMP) AS ts_sort
                FROM (
                    {events_query}
                )
            )
            SELECT
                COALESCE(ts, '') AS ts,
                COALESCE(kind, '') AS kind,
                COALESCE(ticker, '') AS ticker,
                status_code,
                ROUND(latency_ms, 3) AS latency_ms,
                COALESCE(error, '') AS error
            FROM events
            ORDER BY ts_sort DESC NULLS LAST
            LIMIT ?
            """,
            [int(limit)],
        )
        return rows

    def ticker_performance(self, *, limit: int = 50) -> List[Dict[str, Any]]:
        if limit <= 0:
            return []
        return self._query(
            """
            WITH events AS (
                SELECT
                    COALESCE(ticker, 'UNKNOWN') AS ticker,
                    status_code,
                    latency_ms
                FROM (
                    {events_query}
                )
            )
            SELECT
                ticker,
                COUNT(*) AS events,
                SUM(CASE WHEN status_code = 201 THEN 1 ELSE 0 END) AS accepted_201,
                SUM(CASE WHEN status_code BETWEEN 400 AND 599 THEN 1 ELSE 0 END) AS errors_4xx_5xx,
                ROUND(
                    100.0 * SUM(CASE WHEN status_code = 201 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
                    3
                ) AS accept_rate_pct,
                ROUND(MEDIAN(latency_ms), 3) AS latency_p50_ms,
                ROUND(QUANTILE_CONT(latency_ms, 0.95), 3) AS latency_p95_ms
            FROM events
            GROUP BY ticker
            ORDER BY events DESC, ticker ASC
            LIMIT ?
            """,
            [int(limit)],
        )

    def latency_buckets(
        self,
        *,
        bounds_ms: Sequence[float] = (100.0, 250.0, 500.0, 750.0, 1000.0),
    ) -> List[Dict[str, Any]]:
        clean_bounds = [float(b) for b in bounds_ms if float(b) > 0]
        clean_bounds = sorted(set(clean_bounds))
        if not clean_bounds:
            raise ValueError("bounds_ms must contain positive values.")

        counts: Dict[str, int] = {}
        labels = _bucket_labels(clean_bounds)
        for label in labels:
            counts[label] = 0

        for event in self._events():
            latency = event.get("latency_ms")
            if latency is None:
                continue
            val = float(latency)
            if val < 0:
                continue
            label = _bucket_for_latency(val, clean_bounds)
            counts[label] = counts.get(label, 0) + 1

        return [{"bucket": label, "count": counts.get(label, 0)} for label in labels]

    def latency_window(
        self,
        *,
        window_size: int = 50,
        outlier_threshold_ms: float = 1000.0,
    ) -> Dict[str, Any]:
        if window_size <= 0:
            raise ValueError("window_size must be > 0.")
        if outlier_threshold_ms <= 0:
            raise ValueError("outlier_threshold_ms must be > 0.")

        rows = self._query(
            """
            WITH events AS (
                SELECT
                    TRY_CAST(ts AS TIMESTAMP) AS ts_sort,
                    latency_ms
                FROM (
                    {events_query}
                )
            )
            SELECT
                ROUND(latency_ms, 3) AS latency_ms
            FROM events
            WHERE latency_ms IS NOT NULL AND latency_ms >= 0
            ORDER BY ts_sort DESC NULLS LAST
            LIMIT ?
            """,
            [int(window_size)],
        )

        latencies: List[float] = []
        for row in rows:
            value = row.get("latency_ms")
            if value is None:
                continue
            latencies.append(float(value))
        latencies.sort()

        sample_count = len(latencies)
        outlier_count = sum(1 for value in latencies if value > outlier_threshold_ms)
        outlier_rate_pct = (
            (100.0 * outlier_count / sample_count) if sample_count > 0 else 0.0
        )

        return {
            "window_size": int(window_size),
            "sample_count": sample_count,
            "outlier_threshold_ms": round(float(outlier_threshold_ms), 3),
            "outlier_count": outlier_count,
            "outlier_rate_pct": round(outlier_rate_pct, 3),
            "latency_ms": _latency_stats(latencies),
        }

    def inference_speed(
        self,
        *,
        iterations: int = 10,
        timeline_limit: int = 500,
        recent_limit: int = 100,
    ) -> Dict[str, Any]:
        if iterations <= 0:
            raise ValueError("iterations must be > 0.")
        if timeline_limit <= 0:
            raise ValueError("timeline_limit must be > 0.")
        if recent_limit <= 0:
            raise ValueError("recent_limit must be > 0.")

        runs = {
            "summary_ms": [],
            "status_timeline_ms": [],
            "latency_timeline_ms": [],
            "recent_ms": [],
            "ticker_performance_ms": [],
        }

        total_started = time.perf_counter()
        for _ in range(iterations):
            t0 = time.perf_counter()
            _ = self.summary()
            runs["summary_ms"].append((time.perf_counter() - t0) * 1000.0)

            t0 = time.perf_counter()
            _ = self.status_timeline(limit=timeline_limit)
            runs["status_timeline_ms"].append((time.perf_counter() - t0) * 1000.0)

            t0 = time.perf_counter()
            _ = self.latency_timeline(limit=timeline_limit)
            runs["latency_timeline_ms"].append((time.perf_counter() - t0) * 1000.0)

            t0 = time.perf_counter()
            _ = self.recent(limit=recent_limit)
            runs["recent_ms"].append((time.perf_counter() - t0) * 1000.0)

            t0 = time.perf_counter()
            _ = self.ticker_performance(limit=recent_limit)
            runs["ticker_performance_ms"].append((time.perf_counter() - t0) * 1000.0)

        out = {"iterations": int(iterations)}
        for key, values in runs.items():
            out[key] = _latency_stats(sorted(values))
        out["total_ms"] = round((time.perf_counter() - total_started) * 1000.0, 3)
        return out

    def _events(self) -> List[Dict[str, Any]]:
        return self._query(
            """
            SELECT
                ts,
                kind,
                ticker,
                status_code,
                latency_ms,
                error
            FROM (
                {events_query}
            )
            """,
        )

    def _query(
        self,
        sql_with_placeholder: str,
        extra_params: Sequence[Any] | None = None,
    ) -> List[Dict[str, Any]]:
        if not self.log_file.strip() or not os.path.exists(self.log_file):
            return []

        events_query = """
            SELECT
                json_extract_string(raw, '$.ts') AS ts,
                json_extract_string(raw, '$.kind') AS kind,
                json_extract_string(raw, '$.ticker') AS ticker,
                TRY_CAST(json_extract_string(raw, '$.status_code') AS INTEGER) AS status_code,
                COALESCE(
                    TRY_CAST(json_extract_string(raw, '$.latency_ms') AS DOUBLE),
                    TRY_CAST(json_extract_string(raw, '$.submit_ms') AS DOUBLE),
                    TRY_CAST(json_extract_string(raw, '$.total_ms') AS DOUBLE)
                ) AS latency_ms,
                json_extract_string(raw, '$.error') AS error
            FROM read_csv(?, delim='\\n', header=false, columns={'raw':'VARCHAR'})
            WHERE TRIM(raw) <> '' AND json_valid(raw)
        """

        sql = sql_with_placeholder.format(events_query=events_query)
        params: List[Any] = [self.log_file]
        if extra_params:
            params.extend(list(extra_params))

        with duckdb.connect(database=":memory:") as con:
            result = con.execute(sql, params)
            cols = [c[0] for c in result.description]
            out = []
            for row in result.fetchall():
                out.append({cols[i]: row[i] for i in range(len(cols))})
            return out


def _latency_stats(values: Sequence[float]) -> Dict[str, float]:
    if not values:
        return {}
    return {
        "min": round(min(values), 3),
        "p50": round(median(values), 3),
        "p95": round(_percentile(values, 95.0), 3),
        "p99": round(_percentile(values, 99.0), 3),
        "max": round(max(values), 3),
        "mean": round(mean(values), 3),
    }


def _bucket_labels(bounds: Sequence[float]) -> List[str]:
    labels = [f"<= {int(bounds[0])}ms"]
    for i in range(1, len(bounds)):
        labels.append(f"{int(bounds[i - 1]) + 1}-{int(bounds[i])}ms")
    labels.append(f"> {int(bounds[-1])}ms")
    return labels


def _bucket_for_latency(value: float, bounds: Sequence[float]) -> str:
    if value <= bounds[0]:
        return f"<= {int(bounds[0])}ms"
    for i in range(1, len(bounds)):
        lo = bounds[i - 1]
        hi = bounds[i]
        if lo < value <= hi:
            return f"{int(lo) + 1}-{int(hi)}ms"
    return f"> {int(bounds[-1])}ms"


def _percentile(values: Sequence[float], p: float) -> float:
    if not values:
        raise ValueError("values must not be empty")
    if p <= 0:
        return float(values[0])
    if p >= 100:
        return float(values[-1])
    idx = int(round((len(values) - 1) * (p / 100.0)))
    return float(values[idx])


def _downsample(
    rows: Sequence[Mapping[str, Any]], *, limit: int
) -> List[Dict[str, Any]]:
    if limit <= 0:
        return []
    if len(rows) <= limit:
        return [dict(r) for r in rows]
    step = len(rows) / float(limit)
    out: List[Dict[str, Any]] = []
    i = 0.0
    seen = set()
    while int(i) < len(rows):
        idx = int(i)
        if idx not in seen:
            out.append(dict(rows[idx]))
            seen.add(idx)
        i += step
    if dict(rows[-1]) not in out:
        out.append(dict(rows[-1]))
    return out[:limit]
