import asyncio
import json
import tempfile
import unittest

from kalshi_demo.ws_stream import (
    WSStreamError,
    build_subscribe_command,
    build_ws_url,
    load_replay_events,
    normalize_ws_message,
    stream_live_events,
)


class _FakeWebSocket:
    def __init__(self, messages):
        self._messages = list(messages)
        self.sent = []

    async def send(self, message):
        self.sent.append(message)

    async def recv(self):
        if not self._messages:
            await asyncio.sleep(1)
            return ""
        return self._messages.pop(0)


class _FakeConnection:
    def __init__(self, ws):
        self._ws = ws

    async def __aenter__(self):
        return self._ws

    async def __aexit__(self, exc_type, exc, tb):
        return False


class WSStreamTests(unittest.TestCase):
    def test_build_ws_url_from_base(self) -> None:
        self.assertEqual(
            build_ws_url("https://demo-api.kalshi.co"),
            "wss://demo-api.kalshi.co/trade-api/ws/v2",
        )
        self.assertEqual(
            build_ws_url("wss://demo-api.kalshi.co/trade-api/ws/v2"),
            "wss://demo-api.kalshi.co/trade-api/ws/v2",
        )
        self.assertEqual(
            build_ws_url("demo-api.kalshi.co"),
            "wss://demo-api.kalshi.co/trade-api/ws/v2",
        )

    def test_build_subscribe_command_variants(self) -> None:
        cmd = build_subscribe_command(
            channels=["ticker"],
            market_tickers=["KXTEST-YES"],
            request_id=99,
        )
        self.assertEqual(cmd["id"], 99)
        self.assertEqual(cmd["cmd"], "subscribe")
        self.assertEqual(cmd["params"]["channels"], ["ticker"])
        self.assertEqual(cmd["params"]["market_ticker"], "KXTEST-YES")

        cmd_many = build_subscribe_command(
            channels=["ticker"],
            market_tickers=["A", "B"],
        )
        self.assertEqual(cmd_many["params"]["market_tickers"], ["A", "B"])

    def test_normalize_ws_message_extracts_core_fields(self) -> None:
        payload = {
            "type": "ticker",
            "sid": 1,
            "seq": 7,
            "msg": {
                "market_ticker": "KXTEST-YES",
                "yes_bid": 42,
                "yes_ask": 58,
                "time": "2026-02-21T00:00:00Z",
            },
        }
        event = normalize_ws_message(payload)
        self.assertEqual(event["type"], "ticker")
        self.assertEqual(event["market_ticker"], "KXTEST-YES")
        self.assertEqual(event["yes_bid"], 42)
        self.assertEqual(event["yes_ask"], 58)
        self.assertEqual(event["seq"], 7)

    def test_load_replay_events_reads_raw_payloads(self) -> None:
        lines = [
            json.dumps(
                {
                    "ts": "2026-02-21T01:00:00Z",
                    "raw": {
                        "type": "ticker",
                        "msg": {"market_ticker": "KX1", "yes_bid": 10},
                    },
                }
            ),
            json.dumps({"kind": "latency", "latency_ms": 100.0}),
            "not-json",
            json.dumps(
                {
                    "type": "ticker",
                    "msg": {"market_ticker": "KX2", "yes_bid": 20},
                }
            ),
        ]
        with tempfile.NamedTemporaryFile("w", delete=False) as fh:
            for line in lines:
                fh.write(line + "\n")
            path = fh.name

        events = load_replay_events(path, limit=2)
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["market_ticker"], "KX1")
        self.assertEqual(events[1]["market_ticker"], "KX2")

    def test_stream_live_events_reconnects_and_collects(self) -> None:
        attempts = {"n": 0}
        sleeps = []
        ws_holder = {}

        async def fake_sleep(delay):
            sleeps.append(delay)

        def fake_connect(_url, additional_headers):
            self.assertIn("KALSHI-ACCESS-KEY", additional_headers)
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise OSError("temporary")
            ws = _FakeWebSocket(
                [
                    json.dumps(
                        {
                            "type": "ticker",
                            "msg": {
                                "market_ticker": "KXTEST-YES",
                                "yes_bid": 11,
                                "yes_ask": 89,
                            },
                        }
                    )
                ]
            )
            ws_holder["ws"] = ws
            return _FakeConnection(ws)

        events = asyncio.run(
            stream_live_events(
                ws_url="wss://demo-api.kalshi.co/trade-api/ws/v2",
                headers={
                    "KALSHI-ACCESS-KEY": "k",
                    "KALSHI-ACCESS-SIGNATURE": "s",
                    "KALSHI-ACCESS-TIMESTAMP": "t",
                },
                subscribe_command=build_subscribe_command(
                    channels=["ticker"], market_tickers=["KXTEST-YES"]
                ),
                duration_s=1.0,
                max_messages=1,
                reconnect_attempts=2,
                reconnect_backoff_s=0.01,
                recv_timeout_s=0.2,
                connect_fn=fake_connect,
                sleep_fn=fake_sleep,
            )
        )

        self.assertEqual(attempts["n"], 2)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["market_ticker"], "KXTEST-YES")
        self.assertTrue(sleeps)
        sent = ws_holder["ws"].sent
        self.assertEqual(len(sent), 1)
        self.assertIn('"cmd": "subscribe"', sent[0])

    def test_stream_live_events_fails_after_retries(self) -> None:
        async def fake_sleep(_delay):
            return None

        def failing_connect(_url, additional_headers):
            raise OSError("down")

        with self.assertRaises(WSStreamError):
            asyncio.run(
                stream_live_events(
                    ws_url="wss://demo-api.kalshi.co/trade-api/ws/v2",
                    headers={
                        "KALSHI-ACCESS-KEY": "k",
                        "KALSHI-ACCESS-SIGNATURE": "s",
                        "KALSHI-ACCESS-TIMESTAMP": "t",
                    },
                    subscribe_command=build_subscribe_command(channels=["ticker"]),
                    duration_s=0.5,
                    max_messages=1,
                    reconnect_attempts=1,
                    reconnect_backoff_s=0.0,
                    recv_timeout_s=0.1,
                    connect_fn=failing_connect,
                    sleep_fn=fake_sleep,
                )
            )


if __name__ == "__main__":
    unittest.main()
