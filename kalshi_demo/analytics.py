from __future__ import annotations

import json
import math
import os
from collections import Counter
from statistics import mean, median
from typing import Any, Dict, Iterable, List, Mapping, Sequence


def append_event(log_path: str, event: Mapping[str, Any]) -> None:
    if not log_path.strip():
        raise ValueError("log_path is required.")
    parent = os.path.dirname(log_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(dict(event), sort_keys=True))
        handle.write("\n")


def load_events(log_path: str) -> List[Dict[str, Any]]:
    if not log_path.strip():
        raise ValueError("log_path is required.")
    if not os.path.exists(log_path):
        return []

    events: List[Dict[str, Any]] = []
    with open(log_path, "r", encoding="utf-8") as handle:
        for line in handle:
            raw = line.strip()
            if not raw:
                continue
            try:
                parsed = json.loads(raw)
            except Exception:
                continue
            if isinstance(parsed, dict):
                events.append(parsed)
    return events


def summarize_events(events: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    status_counts: Counter[int] = Counter()
    kind_counts: Counter[str] = Counter()
    error_count = 0
    latencies: List[float] = []
    latest_ts = ""

    for event in events:
        kind = str(event.get("kind", "unknown"))
        kind_counts[kind] += 1

        ts = str(event.get("ts", "")).strip()
        if ts and (not latest_ts or ts > latest_ts):
            latest_ts = ts

        status_code = event.get("status_code")
        try:
            if status_code is not None:
                status_counts[int(status_code)] += 1
        except Exception:
            pass

        if event.get("error"):
            error_count += 1

        latency = _first_numeric(event, ("latency_ms", "submit_ms", "total_ms"))
        if latency is not None and math.isfinite(latency) and latency >= 0:
            latencies.append(float(latency))

    latencies.sort()
    return {
        "event_count": len(events),
        "kind_counts": dict(kind_counts),
        "status_counts": dict(status_counts),
        "error_count": error_count,
        "latest_ts": latest_ts,
        "latency_ms": _latency_stats(latencies),
    }


def _first_numeric(event: Mapping[str, Any], keys: Iterable[str]) -> float | None:
    for key in keys:
        value = event.get(key)
        if value is None:
            continue
        try:
            return float(value)
        except Exception:
            continue
    return None


def _latency_stats(latencies: Sequence[float]) -> Dict[str, float]:
    if not latencies:
        return {}
    return {
        "min": round(float(min(latencies)), 3),
        "p50": round(float(median(latencies)), 3),
        "p95": round(_percentile(latencies, 95.0), 3),
        "max": round(float(max(latencies)), 3),
        "mean": round(float(mean(latencies)), 3),
    }


def _percentile(values: Sequence[float], percentile: float) -> float:
    if not values:
        raise ValueError("values must not be empty")
    if percentile <= 0:
        return float(values[0])
    if percentile >= 100:
        return float(values[-1])
    idx = int(round((len(values) - 1) * (percentile / 100.0)))
    return float(values[idx])
