import json
import tempfile
import unittest

from kalshi_demo.metrics_store import DuckDBMetricsStore


class MetricsStoreTests(unittest.TestCase):
    def _write_log(self, lines):
        handle = tempfile.NamedTemporaryFile("w+", suffix=".jsonl", delete=False)
        for item in lines:
            if isinstance(item, dict):
                handle.write(json.dumps(item))
            else:
                handle.write(str(item))
            handle.write("\n")
        handle.flush()
        return handle

    def test_summary_counts_and_latency(self) -> None:
        handle = self._write_log(
            [
                {
                    "ts": "2026-02-21T13:50:00+00:00",
                    "kind": "order",
                    "status_code": 201,
                    "submit_ms": 550.1,
                },
                {
                    "ts": "2026-02-21T13:51:00+00:00",
                    "kind": "soak",
                    "status_code": 404,
                    "submit_ms": 620.5,
                    "error": "market_not_found",
                },
                {
                    "ts": "2026-02-21T13:52:00+00:00",
                    "kind": "latency",
                    "status_code": 200,
                    "latency_ms": 85.0,
                },
                "not-json",
            ]
        )
        store = DuckDBMetricsStore(handle.name)
        summary = store.summary()

        self.assertEqual(summary["event_count"], 3)
        self.assertEqual(summary["error_count"], 1)
        self.assertEqual(summary["status_counts"][201], 1)
        self.assertEqual(summary["status_counts"][404], 1)
        self.assertEqual(summary["kind_counts"]["soak"], 1)
        self.assertEqual(summary["latency_ms"]["min"], 85.0)
        self.assertEqual(summary["latency_ms"]["max"], 620.5)

    def test_status_timeline_aggregates_by_minute(self) -> None:
        handle = self._write_log(
            [
                {"ts": "2026-02-21T13:50:01+00:00", "status_code": 201},
                {"ts": "2026-02-21T13:50:40+00:00", "status_code": 200},
                {"ts": "2026-02-21T13:51:05+00:00", "status_code": 500},
            ]
        )
        store = DuckDBMetricsStore(handle.name)
        timeline = store.status_timeline(limit=10)
        self.assertEqual(len(timeline), 2)
        self.assertEqual(timeline[0]["count"], 2)
        self.assertEqual(timeline[0]["ok_2xx"], 2)
        self.assertEqual(timeline[1]["err_4xx_5xx"], 1)

    def test_latency_timeline_and_recent(self) -> None:
        handle = self._write_log(
            [
                {
                    "ts": "2026-02-21T13:50:01+00:00",
                    "kind": "order",
                    "ticker": "ABC-YES",
                    "status_code": 201,
                    "submit_ms": 600.0,
                },
                {
                    "ts": "2026-02-21T13:50:31+00:00",
                    "kind": "latency",
                    "status_code": 200,
                    "latency_ms": 90.1,
                },
            ]
        )
        store = DuckDBMetricsStore(handle.name)
        latency = store.latency_timeline(limit=10)
        recent = store.recent(limit=5)

        self.assertEqual(len(latency), 2)
        self.assertEqual(latency[0]["latency_ms"], 600.0)
        self.assertEqual(len(recent), 2)
        self.assertEqual(recent[0]["ts"], "2026-02-21T13:50:31+00:00")

    def test_missing_file_returns_empty(self) -> None:
        store = DuckDBMetricsStore("/tmp/does-not-exist-xyz.jsonl")
        self.assertEqual(store.summary()["event_count"], 0)
        self.assertEqual(store.status_timeline(limit=10), [])
        self.assertEqual(store.latency_timeline(limit=10), [])
        self.assertEqual(store.recent(limit=10), [])

    def test_ticker_performance_and_latency_buckets(self) -> None:
        handle = self._write_log(
            [
                {
                    "ts": "2026-02-21T13:50:00+00:00",
                    "ticker": "AAA-YES",
                    "status_code": 201,
                    "submit_ms": 90.0,
                },
                {
                    "ts": "2026-02-21T13:51:00+00:00",
                    "ticker": "AAA-YES",
                    "status_code": 500,
                    "submit_ms": 650.0,
                },
                {
                    "ts": "2026-02-21T13:52:00+00:00",
                    "ticker": "BBB-YES",
                    "status_code": 201,
                    "submit_ms": 1200.0,
                },
            ]
        )
        store = DuckDBMetricsStore(handle.name)
        perf = store.ticker_performance(limit=10)
        self.assertEqual(perf[0]["ticker"], "AAA-YES")
        self.assertEqual(perf[0]["events"], 2)
        self.assertEqual(perf[0]["accepted_201"], 1)
        self.assertEqual(perf[0]["errors_4xx_5xx"], 1)
        self.assertEqual(perf[1]["ticker"], "BBB-YES")

        buckets = store.latency_buckets(bounds_ms=(100, 250, 500, 1000))
        bucket_map = {row["bucket"]: row["count"] for row in buckets}
        self.assertEqual(bucket_map["<= 100ms"], 1)
        self.assertEqual(bucket_map["501-1000ms"], 1)
        self.assertEqual(bucket_map["> 1000ms"], 1)

    def test_inference_speed_shape(self) -> None:
        handle = self._write_log(
            [
                {
                    "ts": "2026-02-21T13:50:00+00:00",
                    "ticker": "AAA-YES",
                    "status_code": 201,
                    "submit_ms": 100.0,
                }
            ]
        )
        store = DuckDBMetricsStore(handle.name)
        speed = store.inference_speed(iterations=2, timeline_limit=10, recent_limit=10)
        self.assertEqual(speed["iterations"], 2)
        self.assertIn("summary_ms", speed)
        self.assertIn("status_timeline_ms", speed)
        self.assertIn("ticker_performance_ms", speed)
        self.assertGreaterEqual(speed["summary_ms"]["min"], 0.0)
        self.assertGreaterEqual(speed["total_ms"], 0.0)

    def test_latency_window_reports_outlier_rate_on_recent_samples(self) -> None:
        handle = self._write_log(
            [
                {"ts": "2026-02-21T13:50:00+00:00", "latency_ms": 100.0},
                {"ts": "2026-02-21T13:51:00+00:00", "latency_ms": 200.0},
                {"ts": "2026-02-21T13:52:00+00:00", "latency_ms": 1100.0},
                {"ts": "2026-02-21T13:53:00+00:00", "latency_ms": 1200.0},
            ]
        )
        store = DuckDBMetricsStore(handle.name)
        window = store.latency_window(window_size=3, outlier_threshold_ms=1000.0)
        self.assertEqual(window["window_size"], 3)
        self.assertEqual(window["sample_count"], 3)
        self.assertEqual(window["outlier_count"], 2)
        self.assertAlmostEqual(window["outlier_rate_pct"], 66.667, places=3)
        self.assertEqual(window["latency_ms"]["p50"], 1100.0)

    def test_latency_window_validates_inputs(self) -> None:
        handle = self._write_log(
            [{"ts": "2026-02-21T13:50:00+00:00", "latency_ms": 100.0}]
        )
        store = DuckDBMetricsStore(handle.name)
        with self.assertRaises(ValueError):
            _ = store.latency_window(window_size=0, outlier_threshold_ms=1000.0)
        with self.assertRaises(ValueError):
            _ = store.latency_window(window_size=10, outlier_threshold_ms=0)


if __name__ == "__main__":
    unittest.main()
