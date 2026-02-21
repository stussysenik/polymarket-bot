from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict

from .health import SLOThresholds, evaluate_health
from .metrics_store import DuckDBMetricsStore


@dataclass(frozen=True)
class GuardrailDecision:
    mode: str
    status: str
    allow: bool
    reason: str


def decide_action(*, mode: str, health_status: str) -> GuardrailDecision:
    policy = str(mode or "off").strip().lower()
    status = str(health_status or "unknown").strip().lower()

    if policy == "off":
        return GuardrailDecision(
            mode="off",
            status=status,
            allow=True,
            reason="guardrails disabled",
        )

    if policy == "warn":
        if status == "healthy":
            return GuardrailDecision(
                mode="warn",
                status=status,
                allow=True,
                reason="healthy",
            )
        return GuardrailDecision(
            mode="warn",
            status=status,
            allow=True,
            reason=f"warning_only:{status}",
        )

    if policy == "hard":
        if status == "healthy":
            return GuardrailDecision(
                mode="hard",
                status=status,
                allow=True,
                reason="healthy",
            )
        return GuardrailDecision(
            mode="hard",
            status=status,
            allow=False,
            reason=f"blocked:{status}",
        )

    raise ValueError("mode must be one of off|warn|hard")


def evaluate_guardrails(
    *,
    log_file: str,
    mode: str,
    iterations: int = 2,
    timeline_limit: int = 200,
    recent_limit: int = 50,
    thresholds: SLOThresholds = SLOThresholds(),
    store_factory=DuckDBMetricsStore,
) -> Dict[str, Any]:
    store = store_factory(log_file)
    summary = store.summary()
    latency_window: Dict[str, Any] = {}
    if hasattr(store, "latency_window"):
        latency_window = store.latency_window(
            window_size=int(thresholds.latency_window_size),
            outlier_threshold_ms=float(thresholds.max_latency_p99_ms),
        )
    status_timeline = (
        store.status_timeline(limit=timeline_limit)
        if hasattr(store, "status_timeline")
        else []
    )
    latency_timeline = (
        store.latency_timeline(limit=timeline_limit)
        if hasattr(store, "latency_timeline")
        else []
    )
    speed = store.inference_speed(
        iterations=iterations,
        timeline_limit=timeline_limit,
        recent_limit=recent_limit,
    )
    health = evaluate_health(
        summary,
        speed,
        thresholds=thresholds,
        latency_window=latency_window,
    )
    decision = decide_action(mode=mode, health_status=str(health.get("status", "")))
    return {
        "decision": asdict(decision),
        "health": health,
        "summary": summary,
        "speed": speed,
        "latency_window": latency_window,
        "status_timeline": status_timeline,
        "latency_timeline": latency_timeline,
    }
