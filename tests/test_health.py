import unittest

from kalshi_demo.health import SLOThresholds, evaluate_health


class HealthTests(unittest.TestCase):
    def test_healthy_status_when_all_checks_pass(self) -> None:
        summary = {
            "event_count": 100,
            "error_count": 1,
            "latency_ms": {"p95": 500.0, "p99": 700.0},
        }
        speed = {
            "summary_ms": {"p95": 8.0},
            "status_timeline_ms": {"p95": 9.0},
        }
        out = evaluate_health(summary, speed)
        self.assertEqual(out["status"], "healthy")
        self.assertEqual(len(out["alerts"]), 0)

    def test_degraded_status_on_low_sample_size(self) -> None:
        summary = {
            "event_count": 5,
            "error_count": 0,
            "latency_ms": {"p95": 200.0, "p99": 300.0},
        }
        speed = {
            "summary_ms": {"p95": 5.0},
            "status_timeline_ms": {"p95": 6.0},
        }
        out = evaluate_health(summary, speed, thresholds=SLOThresholds(min_events=20))
        self.assertEqual(out["status"], "degraded")
        self.assertTrue(any(a["name"] == "min_events" for a in out["alerts"]))

    def test_critical_status_on_large_breach(self) -> None:
        summary = {
            "event_count": 100,
            "error_count": 45,
            "latency_ms": {"p95": 900.0, "p99": 2500.0},
        }
        speed = {
            "summary_ms": {"p95": 60.0},
            "status_timeline_ms": {"p95": 80.0},
        }
        out = evaluate_health(summary, speed)
        self.assertEqual(out["status"], "critical")
        critical = [a for a in out["alerts"] if a["severity"] == "critical"]
        self.assertGreaterEqual(len(critical), 1)

    def test_isolated_p99_spike_is_tolerated_when_outlier_rate_is_low(self) -> None:
        summary = {
            "event_count": 80,
            "error_count": 0,
            "latency_ms": {"p95": 500.0, "p99": 1100.0},
        }
        speed = {
            "summary_ms": {"p95": 4.0},
            "status_timeline_ms": {"p95": 5.0},
        }
        out = evaluate_health(
            summary,
            speed,
            thresholds=SLOThresholds(max_latency_outlier_rate_pct=5.0),
            latency_window={"sample_count": 50, "outlier_rate_pct": 2.0},
        )
        self.assertEqual(out["status"], "healthy")
        p99 = [c for c in out["checks"] if c["name"] == "latency_p99_ms"][0]
        self.assertEqual(p99["status"], "pass")

    def test_persistent_outliers_trigger_critical_status(self) -> None:
        summary = {
            "event_count": 100,
            "error_count": 0,
            "latency_ms": {"p95": 550.0, "p99": 1300.0},
        }
        speed = {
            "summary_ms": {"p95": 4.0},
            "status_timeline_ms": {"p95": 5.0},
        }
        out = evaluate_health(
            summary,
            speed,
            thresholds=SLOThresholds(max_latency_outlier_rate_pct=5.0),
            latency_window={"sample_count": 50, "outlier_rate_pct": 20.0},
        )
        self.assertEqual(out["status"], "critical")
        outlier = [c for c in out["checks"] if c["name"] == "latency_outlier_rate_pct"][
            0
        ]
        self.assertEqual(outlier["status"], "fail")
        self.assertEqual(outlier["severity"], "critical")


if __name__ == "__main__":
    unittest.main()
