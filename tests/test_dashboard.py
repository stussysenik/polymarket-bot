import tempfile
import unittest

from kalshi_demo.dashboard import (
    build_dashboard_data,
    reduce_latency_timeline,
    reduce_status_buckets,
    reduce_status_timeline,
    render_dashboard_html,
    write_dashboard_html,
)


class DashboardReducerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.events = [
            {
                "ts": "2026-02-21T13:50:01+00:00",
                "kind": "order",
                "status_code": 201,
                "submit_ms": 550.2,
            },
            {
                "ts": "2026-02-21T13:50:35+00:00",
                "kind": "latency",
                "status_code": 200,
                "latency_ms": 85.9,
            },
            {
                "ts": "2026-02-21T13:51:10+00:00",
                "kind": "order",
                "status_code": 404,
                "submit_ms": 621.0,
            },
            {
                "ts": "bad-ts",
                "kind": "order",
                "status_code": 500,
                "submit_ms": 700.0,
            },
            {
                "ts": "2026-02-21T13:52:10+00:00",
                "kind": "soak",
                "status_code": 0,
                "submit_ms": 0.0,
            },
        ]

    def test_reduce_status_buckets(self) -> None:
        buckets = reduce_status_buckets(self.events)
        self.assertEqual(buckets["2xx"], 2)
        self.assertEqual(buckets["4xx"], 1)
        self.assertEqual(buckets["5xx"], 1)
        self.assertEqual(buckets["0"], 1)

    def test_reduce_status_timeline_aggregates_by_minute(self) -> None:
        timeline = reduce_status_timeline(self.events)
        self.assertEqual(len(timeline), 3)
        first = timeline[0]
        self.assertEqual(first["count"], 2)
        self.assertEqual(first["ok_2xx"], 2)

    def test_reduce_latency_timeline_skips_bad_ts(self) -> None:
        timeline = reduce_latency_timeline(self.events)
        self.assertEqual(len(timeline), 4)
        self.assertEqual(timeline[0]["latency_ms"], 550.2)

    def test_build_dashboard_data_contains_expected_sections(self) -> None:
        data = build_dashboard_data(self.events, max_points=2)
        self.assertIn("summary", data)
        self.assertIn("status_buckets", data)
        self.assertIn("status_timeline", data)
        self.assertIn("latency_timeline", data)
        self.assertLessEqual(len(data["status_timeline"]), 2)
        self.assertLessEqual(len(data["latency_timeline"]), 2)

    def test_render_dashboard_html_contains_core_markers(self) -> None:
        data = build_dashboard_data(self.events, max_points=5)
        out = render_dashboard_html(data, title="Test Dashboard")
        self.assertIn("<title>Test Dashboard</title>", out)
        self.assertIn('id="statusMixChart"', out)
        self.assertIn('id="latencyTrendChart"', out)
        self.assertIn('id="dashboard-payload"', out)
        self.assertIn("chart.js", out.lower())

    def test_write_dashboard_html_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = f"{tmp}/dashboard.html"
            data = write_dashboard_html(self.events, out_path, max_points=3)
            self.assertIn("summary", data)
            with open(out_path, "r", encoding="utf-8") as handle:
                html_text = handle.read()
            self.assertIn("Kalshi Demo Analytics Dashboard", html_text)
            self.assertIn("dashboard-payload", html_text)


if __name__ == "__main__":
    unittest.main()
