import unittest

from kalshi_demo.guardrails import decide_action, evaluate_guardrails
from kalshi_demo.health import SLOThresholds


class GuardrailTests(unittest.TestCase):
    def test_decide_action_modes(self) -> None:
        self.assertTrue(decide_action(mode="off", health_status="critical").allow)
        self.assertTrue(decide_action(mode="warn", health_status="degraded").allow)
        self.assertTrue(decide_action(mode="hard", health_status="healthy").allow)
        blocked = decide_action(mode="hard", health_status="critical")
        self.assertFalse(blocked.allow)
        self.assertIn("blocked", blocked.reason)

    def test_decide_action_rejects_bad_mode(self) -> None:
        with self.assertRaises(ValueError):
            decide_action(mode="bad", health_status="healthy")

    def test_evaluate_guardrails_returns_health_and_decision(self) -> None:
        class _Store:
            def __init__(self, _path):
                pass

            def summary(self):
                return {
                    "event_count": 10,
                    "error_count": 0,
                    "latency_ms": {"p95": 100.0, "p99": 110.0},
                }

            def latency_window(self, *, window_size, outlier_threshold_ms):
                self.window = (window_size, outlier_threshold_ms)
                return {
                    "window_size": window_size,
                    "sample_count": 10,
                    "outlier_threshold_ms": outlier_threshold_ms,
                    "outlier_count": 0,
                    "outlier_rate_pct": 0.0,
                }

            def inference_speed(self, *, iterations, timeline_limit, recent_limit):
                self.captured = (iterations, timeline_limit, recent_limit)
                return {
                    "iterations": iterations,
                    "summary_ms": {"p95": 1.0},
                    "status_timeline_ms": {"p95": 1.0},
                }

            def status_timeline(self, *, limit):
                self.status_limit = limit
                return [{"ts": "2026-02-21T13:50:00+00:00", "count": 1, "ok_2xx": 1}]

            def latency_timeline(self, *, limit):
                self.latency_limit = limit
                return [{"ts": "2026-02-21T13:50:00+00:00", "latency_ms": 100.0}]

        payload = evaluate_guardrails(
            log_file="events.jsonl",
            mode="hard",
            iterations=2,
            timeline_limit=20,
            recent_limit=10,
            thresholds=SLOThresholds(min_events=1),
            store_factory=_Store,
        )
        self.assertIn("decision", payload)
        self.assertIn("health", payload)
        self.assertIn("summary", payload)
        self.assertIn("speed", payload)
        self.assertIn("latency_window", payload)
        self.assertIn("status_timeline", payload)
        self.assertIn("latency_timeline", payload)
        self.assertEqual(payload["latency_window"]["outlier_rate_pct"], 0.0)
        self.assertEqual(len(payload["status_timeline"]), 1)
        self.assertEqual(len(payload["latency_timeline"]), 1)
        self.assertTrue(payload["decision"]["allow"])


if __name__ == "__main__":
    unittest.main()
