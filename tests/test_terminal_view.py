import unittest

from kalshi_demo.terminal_view import (
    format_order_receipt,
    render_guardrail_viz,
    render_header,
    render_kv_card,
    render_sparkline,
    render_table,
)


class TerminalViewTests(unittest.TestCase):
    def test_render_header_contains_title_and_subtitle(self) -> None:
        out = render_header("Kalshi Demo", subtitle="Telemetry", width=20)
        self.assertIn("Kalshi Demo", out)
        self.assertIn("Telemetry", out)
        self.assertGreaterEqual(out.count("\n"), 3)

    def test_render_kv_card_contains_all_rows(self) -> None:
        out = render_kv_card("Order", [("status", "resting"), ("ticker", "ABC-YES")])
        self.assertIn("Order", out)
        self.assertIn("status", out)
        self.assertIn("resting", out)
        self.assertIn("ticker", out)

    def test_render_table_aligns_columns(self) -> None:
        out = render_table(
            ["ticker", "yes_ask"],
            [["ABC-YES", 10], ["LONGER-TICKER", 25]],
        )
        lines = out.splitlines()
        self.assertIn("ticker", lines[0])
        self.assertIn("yes_ask", lines[0])
        self.assertIn("-+-", lines[1])
        self.assertIn("LONGER-TICKER", lines[3])

    def test_format_order_receipt_contains_key_fields(self) -> None:
        out = format_order_receipt(
            201,
            {
                "order": {
                    "order_id": "oid-1",
                    "ticker": "ABC-YES",
                    "side": "yes",
                    "yes_price": 10,
                    "status": "resting",
                }
            },
        )
        self.assertIn("Kalshi Order Receipt", out)
        self.assertIn("http_status", out)
        self.assertIn("201", out)
        self.assertIn("order_id", out)
        self.assertIn("oid-1", out)

    def test_render_sparkline_has_requested_width(self) -> None:
        out = render_sparkline([10.0, 20.0, 30.0], width=12)
        self.assertEqual(len(out), 12)

    def test_render_sparkline_empty_defaults(self) -> None:
        out = render_sparkline([], width=20)
        self.assertEqual(out, ".")

    def test_render_guardrail_viz_contains_decision_and_timelines(self) -> None:
        out = render_guardrail_viz(
            {
                "decision": {
                    "mode": "hard",
                    "allow": False,
                    "reason": "blocked:degraded",
                },
                "health": {
                    "status": "degraded",
                    "computed": {"error_rate_pct": 2.0},
                    "checks": [
                        {
                            "name": "latency_p95_ms",
                            "status": "pass",
                            "severity": "none",
                            "value": 500.0,
                            "threshold": 750.0,
                        }
                    ],
                },
                "summary": {
                    "event_count": 25,
                    "error_count": 1,
                    "latency_ms": {"p95": 500.0, "p99": 900.0, "max": 1200.0},
                },
                "latency_window": {
                    "window_size": 20,
                    "outlier_rate_pct": 5.0,
                    "outlier_count": 1,
                },
                "latency_timeline": [
                    {"latency_ms": 100.0},
                    {"latency_ms": 250.0},
                    {"latency_ms": 500.0},
                ],
                "status_timeline": [
                    {"count": 2, "ok_2xx": 2},
                    {"count": 2, "ok_2xx": 1},
                ],
            },
            width=60,
            spark_width=16,
        )
        self.assertIn("Kalshi Guardrail Viz", out)
        self.assertIn("blocked:degraded", out)
        self.assertIn("latency_spark[16]", out)
        self.assertIn("status_ok_spark[16]", out)


if __name__ == "__main__":
    unittest.main()
