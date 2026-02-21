from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Mapping


@dataclass(frozen=True)
class SLOThresholds:
    min_events: int = 20
    max_error_rate_pct: float = 5.0
    max_latency_p95_ms: float = 750.0
    max_latency_p99_ms: float = 1000.0
    latency_window_size: int = 50
    max_latency_outlier_rate_pct: float = 5.0
    max_speed_summary_p95_ms: float = 20.0
    max_speed_timeline_p95_ms: float = 20.0


def evaluate_health(
    summary: Mapping[str, Any],
    inference_speed: Mapping[str, Any],
    *,
    thresholds: SLOThresholds = SLOThresholds(),
    latency_window: Mapping[str, Any] | None = None,
) -> Dict[str, Any]:
    event_count = int(_to_float(summary.get("event_count"), default=0.0))
    error_count = int(_to_float(summary.get("error_count"), default=0.0))
    error_rate_pct = (100.0 * error_count / event_count) if event_count > 0 else 100.0

    latency = (
        summary.get("latency_ms")
        if isinstance(summary.get("latency_ms"), Mapping)
        else {}
    )
    speed_summary = (
        inference_speed.get("summary_ms")
        if isinstance(inference_speed.get("summary_ms"), Mapping)
        else {}
    )
    speed_timeline = (
        inference_speed.get("status_timeline_ms")
        if isinstance(inference_speed.get("status_timeline_ms"), Mapping)
        else {}
    )
    if latency_window is None:
        candidate = summary.get("latency_window")
        latency_window = candidate if isinstance(candidate, Mapping) else {}
    rolling_window = latency_window if isinstance(latency_window, Mapping) else {}
    outlier_rate_pct = _to_float(rolling_window.get("outlier_rate_pct"), default=0.0)
    rolling_sample_count = int(
        _to_float(rolling_window.get("sample_count"), default=0.0)
    )
    if outlier_rate_pct is None:
        outlier_rate_pct = 0.0

    checks = [
        _check_min(
            "min_events",
            value=float(event_count),
            threshold=float(thresholds.min_events),
            message="enough sample size",
        ),
        _check_max(
            "error_rate_pct",
            value=error_rate_pct,
            threshold=float(thresholds.max_error_rate_pct),
            message="error rate guardrail",
        ),
        _check_max(
            "latency_p95_ms",
            value=_to_float(latency.get("p95")),
            threshold=float(thresholds.max_latency_p95_ms),
            message="market latency p95 guardrail",
        ),
        _check_latency_p99(
            "latency_p99_ms",
            value=_to_float(latency.get("p99")),
            threshold=float(thresholds.max_latency_p99_ms),
            message="market latency p99 guardrail",
            outlier_rate_pct=outlier_rate_pct,
            outlier_rate_threshold=float(thresholds.max_latency_outlier_rate_pct),
            sample_count=rolling_sample_count,
        ),
        _check_max(
            "latency_outlier_rate_pct",
            value=outlier_rate_pct,
            threshold=float(thresholds.max_latency_outlier_rate_pct),
            message=(
                "rolling latency outlier rate guardrail "
                f"(window={int(thresholds.latency_window_size)})"
            ),
        ),
        _check_max(
            "speed_summary_p95_ms",
            value=_to_float(speed_summary.get("p95")),
            threshold=float(thresholds.max_speed_summary_p95_ms),
            message="summary query speed p95 guardrail",
        ),
        _check_max(
            "speed_status_timeline_p95_ms",
            value=_to_float(speed_timeline.get("p95")),
            threshold=float(thresholds.max_speed_timeline_p95_ms),
            message="status timeline query speed p95 guardrail",
        ),
    ]

    alerts = [c for c in checks if c["status"] != "pass"]
    status = "healthy"
    if any(c["severity"] == "critical" for c in alerts):
        status = "critical"
    elif alerts:
        status = "degraded"

    return {
        "status": status,
        "alerts": alerts,
        "checks": checks,
        "thresholds": asdict(thresholds),
        "computed": {
            "event_count": event_count,
            "error_count": error_count,
            "error_rate_pct": round(error_rate_pct, 3),
            "latency_window_size": int(thresholds.latency_window_size),
            "latency_window_samples": rolling_sample_count,
            "latency_outlier_rate_pct": round(float(outlier_rate_pct), 3),
        },
    }


def _check_min(
    name: str, *, value: float, threshold: float, message: str
) -> Dict[str, Any]:
    if value >= threshold:
        return {
            "name": name,
            "status": "pass",
            "severity": "none",
            "value": round(value, 3),
            "threshold": round(threshold, 3),
            "message": message,
        }
    # low sample size is degraded, not critical
    return {
        "name": name,
        "status": "fail",
        "severity": "warning",
        "value": round(value, 3),
        "threshold": round(threshold, 3),
        "message": message,
    }


def _check_max(
    name: str, *, value: float | None, threshold: float, message: str
) -> Dict[str, Any]:
    if value is None:
        return {
            "name": name,
            "status": "fail",
            "severity": "warning",
            "value": None,
            "threshold": round(threshold, 3),
            "message": f"{message} (missing value)",
        }
    if value <= threshold:
        return {
            "name": name,
            "status": "pass",
            "severity": "none",
            "value": round(value, 3),
            "threshold": round(threshold, 3),
            "message": message,
        }
    severity = "critical" if value >= threshold * 2 else "warning"
    return {
        "name": name,
        "status": "fail",
        "severity": severity,
        "value": round(value, 3),
        "threshold": round(threshold, 3),
        "message": message,
    }


def _check_latency_p99(
    name: str,
    *,
    value: float | None,
    threshold: float,
    message: str,
    outlier_rate_pct: float | None,
    outlier_rate_threshold: float,
    sample_count: int,
) -> Dict[str, Any]:
    if value is None:
        return {
            "name": name,
            "status": "fail",
            "severity": "warning",
            "value": None,
            "threshold": round(threshold, 3),
            "message": f"{message} (missing value)",
        }
    if value <= threshold:
        return {
            "name": name,
            "status": "pass",
            "severity": "none",
            "value": round(value, 3),
            "threshold": round(threshold, 3),
            "message": message,
        }

    # Isolated p99 spikes are tolerated when rolling-window outlier pressure stays low.
    if (
        sample_count > 0
        and outlier_rate_pct is not None
        and outlier_rate_pct <= outlier_rate_threshold
    ):
        return {
            "name": name,
            "status": "pass",
            "severity": "none",
            "value": round(value, 3),
            "threshold": round(threshold, 3),
            "message": f"{message} (isolated tail within rolling threshold)",
        }

    severity = "critical" if value >= threshold * 2 else "warning"
    return {
        "name": name,
        "status": "fail",
        "severity": severity,
        "value": round(value, 3),
        "threshold": round(threshold, 3),
        "message": message,
    }


def _to_float(value: Any, *, default: float | None = None) -> float | None:
    try:
        if value is None:
            return default
        return float(value)
    except Exception:
        return default
