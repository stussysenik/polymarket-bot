import json
import tempfile
import unittest

from fastapi.testclient import TestClient

from kalshi_demo.metrics_api import create_metrics_app


class MetricsAPITests(unittest.TestCase):
    def _write_log(self) -> str:
        with tempfile.NamedTemporaryFile("w+", suffix=".jsonl", delete=False) as handle:
            handle.write(
                json.dumps(
                    {
                        "ts": "2026-02-21T13:50:00+00:00",
                        "kind": "order",
                        "ticker": "ABC-YES",
                        "status_code": 201,
                        "submit_ms": 550.0,
                    }
                )
                + "\n"
            )
            handle.write(
                json.dumps(
                    {
                        "ts": "2026-02-21T13:51:00+00:00",
                        "kind": "latency",
                        "status_code": 200,
                        "latency_ms": 90.0,
                    }
                )
                + "\n"
            )
            handle.flush()
            return handle.name

    def test_health_and_summary_endpoints(self) -> None:
        log_path = self._write_log()
        client = TestClient(create_metrics_app(log_file=log_path))

        health = client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertTrue(health.json()["ok"])

        summary = client.get("/api/summary")
        self.assertEqual(summary.status_code, 200)
        payload = summary.json()
        self.assertEqual(payload["event_count"], 2)
        self.assertEqual(payload["status_counts"]["201"], 1)

    def test_dashboard_data_and_root_page(self) -> None:
        log_path = self._write_log()
        client = TestClient(create_metrics_app(log_file=log_path))

        data = client.get(
            "/api/dashboard-data?status_limit=10&latency_limit=10&recent_limit=5&ticker_limit=5&speed_iterations=2"
        )
        self.assertEqual(data.status_code, 200)
        body = data.json()
        self.assertIn("summary", body)
        self.assertIn("status_timeline", body)
        self.assertIn("latency_timeline", body)
        self.assertIn("recent", body)
        self.assertIn("ticker_performance", body)
        self.assertIn("latency_buckets", body)
        self.assertIn("inference_speed", body)
        self.assertIn("health", body)
        self.assertEqual(body["inference_speed"]["iterations"], 2)
        self.assertIn("status", body["health"])
        self.assertIn("checks", body["health"])

        page = client.get("/")
        self.assertEqual(page.status_code, 200)
        text = page.text
        self.assertIn("Kalshi Metrics Dashboard", text)
        self.assertIn("carbon-components.min.css", text)
        self.assertIn("/api/dashboard-data", text)
        self.assertIn("Ticker Performance", text)
        self.assertIn("Inference Speed", text)
        self.assertIn("SLO Checks", text)
        self.assertIn("healthBanner", text)

    def test_new_metrics_endpoints(self) -> None:
        log_path = self._write_log()
        client = TestClient(create_metrics_app(log_file=log_path))

        perf = client.get("/api/ticker-performance?limit=10")
        self.assertEqual(perf.status_code, 200)
        perf_body = perf.json()
        self.assertGreaterEqual(len(perf_body), 1)
        self.assertIn("ticker", perf_body[0])

        buckets = client.get("/api/latency-buckets")
        self.assertEqual(buckets.status_code, 200)
        bucket_body = buckets.json()
        self.assertGreaterEqual(len(bucket_body), 1)
        self.assertIn("bucket", bucket_body[0])

        speed = client.get(
            "/api/inference-speed?iterations=2&timeline_limit=10&recent_limit=5"
        )
        self.assertEqual(speed.status_code, 200)
        speed_body = speed.json()
        self.assertEqual(speed_body["iterations"], 2)
        self.assertIn("summary_ms", speed_body)

        health = client.get(
            "/api/health?iterations=2&timeline_limit=10&recent_limit=5&min_events=1"
        )
        self.assertEqual(health.status_code, 200)
        health_body = health.json()
        self.assertIn("status", health_body)
        self.assertIn("alerts", health_body)
        self.assertIn("checks", health_body)


if __name__ == "__main__":
    unittest.main()
