import tempfile
import unittest

from kalshi_demo.analytics import append_event, load_events, summarize_events


class AnalyticsTests(unittest.TestCase):
    def test_append_and_load_events_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = f"{tmp}/events.jsonl"
            append_event(path, {"kind": "order", "status_code": 201, "submit_ms": 12.5})
            append_event(path, {"kind": "order", "status_code": 404, "error": "nope"})

            events = load_events(path)
            self.assertEqual(len(events), 2)
            self.assertEqual(events[0]["kind"], "order")
            self.assertEqual(events[1]["status_code"], 404)

    def test_load_events_ignores_malformed_lines(self) -> None:
        with tempfile.NamedTemporaryFile("w+", suffix=".jsonl") as handle:
            handle.write('{"kind":"order","status_code":201}\n')
            handle.write("not-json\n")
            handle.write('["not-an-object"]\n')
            handle.flush()

            events = load_events(handle.name)
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["status_code"], 201)

    def test_summarize_events_builds_counts_and_latency_stats(self) -> None:
        summary = summarize_events(
            [
                {
                    "kind": "order",
                    "status_code": 201,
                    "submit_ms": 120.0,
                    "ts": "2026-01-01T00:00:00Z",
                },
                {
                    "kind": "order",
                    "status_code": 201,
                    "submit_ms": 300.0,
                    "ts": "2026-01-01T00:01:00Z",
                },
                {
                    "kind": "latency",
                    "status_code": 200,
                    "latency_ms": 80.0,
                    "ts": "2026-01-01T00:02:00Z",
                },
                {"kind": "order", "status_code": 500, "error": "server"},
            ]
        )
        self.assertEqual(summary["event_count"], 4)
        self.assertEqual(summary["kind_counts"]["order"], 3)
        self.assertEqual(summary["status_counts"][201], 2)
        self.assertEqual(summary["status_counts"][500], 1)
        self.assertEqual(summary["error_count"], 1)
        self.assertEqual(summary["latest_ts"], "2026-01-01T00:02:00Z")
        self.assertEqual(summary["latency_ms"]["min"], 80.0)
        self.assertEqual(summary["latency_ms"]["max"], 300.0)


if __name__ == "__main__":
    unittest.main()
