import unittest
from datetime import datetime, timezone

from kalshi_demo.market_data import (
    MarketDataError,
    fetch_market_by_ticker,
    fetch_open_markets,
    render_market_snapshot,
)


class MarketDataTests(unittest.TestCase):
    def test_fetch_open_markets_normalizes_rows(self) -> None:
        def fake_transport(_url, _timeout):
            return {
                "markets": [
                    {
                        "ticker": "ABC-YES",
                        "title": "Will ABC happen?",
                        "yes_ask": 12,
                        "no_ask": 88,
                        "close_time": "2026-02-22T00:00:00Z",
                    }
                ]
            }

        markets = fetch_open_markets(limit=1, transport=fake_transport)
        self.assertEqual(len(markets), 1)
        self.assertEqual(markets[0].ticker, "ABC-YES")
        self.assertEqual(markets[0].yes_ask, 12)

    def test_fetch_open_markets_rejects_malformed_payload(self) -> None:
        def fake_transport(_url, _timeout):
            return {"foo": "bar"}

        with self.assertRaises(MarketDataError):
            fetch_open_markets(limit=1, transport=fake_transport)

    def test_fetch_market_by_ticker_accepts_market_object_payload(self) -> None:
        def fake_transport(_url, _timeout):
            return {
                "market": {
                    "ticker": "ABC-YES",
                    "title": "Will ABC happen?",
                    "yes_ask": 12,
                    "no_ask": 88,
                    "close_time": "2026-02-22T00:00:00Z",
                }
            }

        market = fetch_market_by_ticker(ticker="ABC-YES", transport=fake_transport)
        self.assertEqual(market.ticker, "ABC-YES")

    def test_fetch_market_by_ticker_rejects_missing_market(self) -> None:
        def fake_transport(_url, _timeout):
            return {"foo": "bar"}

        with self.assertRaises(MarketDataError):
            fetch_market_by_ticker(ticker="ABC-YES", transport=fake_transport)

    def test_render_market_snapshot_contains_core_fields(self) -> None:
        def fake_transport(_url, _timeout):
            return {
                "markets": [
                    {
                        "ticker": "ABC-YES",
                        "title": "Will ABC happen?",
                        "yes_ask": 12,
                        "no_ask": 88,
                        "close_time": "2026-02-22T00:00:00Z",
                    }
                ]
            }

        markets = fetch_open_markets(limit=1, transport=fake_transport)
        out = render_market_snapshot(
            markets, generated_at=datetime(2026, 2, 21, 0, 0, 0, tzinfo=timezone.utc)
        )
        self.assertIn("Kalshi Demo Telemetry", out)
        self.assertIn("ABC-YES", out)
        self.assertIn("yes_ask", out)


if __name__ == "__main__":
    unittest.main()
