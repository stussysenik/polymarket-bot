import argparse
import tempfile
import unittest

from kalshi_demo import cli
from kalshi_demo.analytics import load_events
from kalshi_demo.market_data import MarketDataError, MarketSnapshot


class CliTests(unittest.TestCase):
    def test_markets_command_prints_snapshot(self) -> None:
        printed = []

        def fake_fetcher(*, base_url, limit, timeout):
            self.assertEqual(base_url, "https://demo-api.kalshi.co")
            self.assertEqual(limit, 2)
            self.assertEqual(timeout, 3.0)
            return [
                MarketSnapshot(
                    ticker="ABC-YES",
                    title="Will ABC happen?",
                    yes_ask=12,
                    no_ask=88,
                    close_time="2026-02-22T00:00:00Z",
                )
            ]

        def fake_renderer(markets):
            self.assertEqual(len(markets), 1)
            return "SNAPSHOT"

        args = argparse.Namespace(
            base_url="https://demo-api.kalshi.co", limit=2, timeout=3.0
        )
        code = cli._run_markets(
            args,
            printer=printed.append,
            fetcher=fake_fetcher,
            renderer=fake_renderer,
        )
        self.assertEqual(code, 0)
        self.assertEqual(printed, ["SNAPSHOT"])

    def test_watch_command_runs_finite_iterations(self) -> None:
        printed = []
        sleep_calls = []

        def fake_fetcher(*, base_url, limit, timeout):
            return [
                MarketSnapshot(
                    ticker="ABC-YES",
                    title="Will ABC happen?",
                    yes_ask=12,
                    no_ask=88,
                    close_time="2026-02-22T00:00:00Z",
                )
            ]

        def fake_renderer(_markets):
            return "FRAME"

        args = argparse.Namespace(
            base_url="https://demo-api.kalshi.co",
            limit=1,
            timeout=2.0,
            interval=0.1,
            iterations=2,
        )
        code = cli._run_watch(
            args,
            printer=printed.append,
            fetcher=fake_fetcher,
            renderer=fake_renderer,
            sleeper=sleep_calls.append,
        )
        self.assertEqual(code, 0)
        self.assertEqual(printed, ["FRAME", "FRAME"])
        self.assertEqual(sleep_calls, [0.1])

    def test_stream_replay_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(
            base_url="https://demo-api.kalshi.co",
            channels=["ticker"],
            tickers=[],
            duration=5.0,
            max_messages=2,
            reconnect_attempts=1,
            reconnect_backoff=0.1,
            recv_timeout=1.0,
            replay_file="replay.jsonl",
            log_file="",
            json_output=True,
        )
        code = cli._run_stream(
            args,
            printer=printed.append,
            replay_loader=lambda _path, limit: [
                {
                    "ts": "2026-02-21T00:00:00Z",
                    "type": "ticker",
                    "market_ticker": "ABC-YES",
                    "yes_bid": 10,
                    "yes_ask": 90,
                }
            ][:limit],
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn('"mode": "replay"', printed[0])
        self.assertIn('"count": 1', printed[0])

    def test_stream_live_requires_env_keys(self) -> None:
        printed = []
        args = argparse.Namespace(
            base_url="https://demo-api.kalshi.co",
            channels=["ticker"],
            tickers=[],
            duration=5.0,
            max_messages=2,
            reconnect_attempts=1,
            reconnect_backoff=0.1,
            recv_timeout=1.0,
            replay_file="",
            log_file="",
            json_output=False,
        )
        code = cli._run_stream(args, env={}, printer=printed.append)
        self.assertEqual(code, 2)
        self.assertIn("must be set", printed[0])

    def test_stream_live_invokes_runner(self) -> None:
        printed = []
        called = {}
        args = argparse.Namespace(
            base_url="https://demo-api.kalshi.co",
            channels=["ticker"],
            tickers=["ABC-YES"],
            duration=3.0,
            max_messages=5,
            reconnect_attempts=2,
            reconnect_backoff=0.2,
            recv_timeout=0.5,
            replay_file="",
            log_file="",
            json_output=False,
        )

        def fake_ws_url_builder(base_url):
            self.assertEqual(base_url, "https://demo-api.kalshi.co")
            return "wss://demo-api.kalshi.co/trade-api/ws/v2"

        def fake_ws_headers_builder(key_id, private_key):
            self.assertEqual(key_id, "id")
            self.assertIsNotNone(private_key)
            return {"KALSHI-ACCESS-KEY": "id"}

        def fake_subscribe_builder(*, channels, market_tickers):
            self.assertEqual(channels, ["ticker"])
            self.assertEqual(market_tickers, ["ABC-YES"])
            return {"id": 1, "cmd": "subscribe", "params": {"channels": channels}}

        def fake_live_runner(**kwargs):
            called.update(kwargs)
            return [
                {
                    "ts": "2026-02-21T00:00:00Z",
                    "type": "ticker",
                    "market_ticker": "ABC-YES",
                    "yes_bid": 12,
                    "yes_ask": 88,
                }
            ]

        code = cli._run_stream(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            key_loader=lambda _path: object(),
            ws_url_builder=fake_ws_url_builder,
            ws_headers_builder=fake_ws_headers_builder,
            subscribe_builder=fake_subscribe_builder,
            live_runner=fake_live_runner,
        )
        self.assertEqual(code, 0)
        self.assertEqual(called["duration_s"], 3.0)
        self.assertEqual(called["max_messages"], 5)
        self.assertIn("Kalshi WS Stream", printed[0])

    def test_legacy_flags_default_to_order_subcommand(self) -> None:
        normalized = cli._normalize_legacy_args(
            ["--ticker", "ABC", "--yes-price", "10"]
        )
        self.assertEqual(normalized[0], "order")

    def test_order_preflight_failure_short_circuits_execution(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="REAL_TICKER",
            count=1,
            yes_price=10,
            client_order_id=None,
            base_url="https://demo-api.kalshi.co",
            skip_preflight=False,
            json_output=False,
            log_file="",
        )

        def failing_lookup(*, ticker, base_url, timeout):
            self.assertEqual(ticker, "REAL_TICKER")
            raise MarketDataError("market not found")

        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            market_lookup=failing_lookup,
            key_loader=lambda _path: self.fail("key loader should not be called"),
            payload_builder=lambda **_kwargs: self.fail(
                "payload builder should not be called"
            ),
            submitter=lambda **_kwargs: self.fail("submitter should not be called"),
        )

        self.assertEqual(code, 1)
        self.assertIn("ticker preflight failed", printed[0])
        self.assertIn("markets --limit 10", printed[1])

    def test_order_default_mode_prints_compact_receipt(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            client_order_id="cid-1",
            base_url="https://demo-api.kalshi.co",
            skip_preflight=False,
            json_output=False,
            log_file="",
        )

        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            market_lookup=lambda **_kwargs: MarketSnapshot(
                ticker="ABC-YES",
                title="Will ABC happen?",
                yes_ask=10,
                no_ask=90,
                close_time="2026-02-22T00:00:00Z",
            ),
            key_loader=lambda _path: object(),
            payload_builder=lambda **_kwargs: {"ticker": "ABC-YES"},
            submitter=lambda **_kwargs: {
                "status_code": 201,
                "body": {
                    "order": {
                        "order_id": "oid-1",
                        "ticker": "ABC-YES",
                        "side": "yes",
                        "yes_price": 10,
                        "status": "resting",
                    }
                },
            },
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn("Kalshi Order Receipt", printed[0])
        self.assertIn("oid-1", printed[0])

    def test_order_json_mode_prints_raw_response(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            client_order_id="cid-1",
            base_url="https://demo-api.kalshi.co",
            skip_preflight=False,
            json_output=True,
            log_file="",
        )

        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            market_lookup=lambda **_kwargs: MarketSnapshot(
                ticker="ABC-YES",
                title="Will ABC happen?",
                yes_ask=10,
                no_ask=90,
                close_time="2026-02-22T00:00:00Z",
            ),
            key_loader=lambda _path: object(),
            payload_builder=lambda **_kwargs: {"ticker": "ABC-YES"},
            submitter=lambda **_kwargs: {"status_code": 201, "body": {"ok": True}},
        )
        self.assertEqual(code, 0)
        self.assertEqual(printed[0], "Status: 201")
        self.assertIn('"ok": true', printed[1])
        self.assertIn("\n", printed[1])

    def test_order_json_mode_compact_flag_prints_single_line(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            client_order_id="cid-1",
            base_url="https://demo-api.kalshi.co",
            skip_preflight=False,
            json_output=True,
            compact_json=True,
            log_file="",
        )

        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            market_lookup=lambda **_kwargs: MarketSnapshot(
                ticker="ABC-YES",
                title="Will ABC happen?",
                yes_ask=10,
                no_ask=90,
                close_time="2026-02-22T00:00:00Z",
            ),
            key_loader=lambda _path: object(),
            payload_builder=lambda **_kwargs: {"ticker": "ABC-YES"},
            submitter=lambda **_kwargs: {"status_code": 201, "body": {"ok": True}},
        )
        self.assertEqual(code, 0)
        self.assertEqual(printed[0], "Status: 201")
        self.assertEqual(printed[1], '{"ok":true}')
        self.assertNotIn("\n", printed[1])

    def test_order_skip_preflight_bypasses_market_lookup(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="PLACEHOLDER",
            count=1,
            yes_price=10,
            client_order_id="cid-1",
            base_url="https://demo-api.kalshi.co",
            skip_preflight=True,
            json_output=True,
            log_file="",
        )

        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            market_lookup=lambda **_kwargs: self.fail(
                "market lookup should not be called"
            ),
            key_loader=lambda _path: object(),
            payload_builder=lambda **_kwargs: {"ticker": "PLACEHOLDER"},
            submitter=lambda **_kwargs: {"status_code": 201, "body": {"ok": True}},
        )
        self.assertEqual(code, 0)

    def test_order_logs_event_on_success(self) -> None:
        printed = []
        with tempfile.TemporaryDirectory() as tmp:
            log_path = f"{tmp}/events.jsonl"
            args = argparse.Namespace(
                ticker="ABC-YES",
                count=1,
                yes_price=10,
                client_order_id="cid-1",
                base_url="https://demo-api.kalshi.co",
                skip_preflight=False,
                json_output=True,
                log_file=log_path,
            )

            code = cli._run_order(
                args,
                env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
                printer=printed.append,
                market_lookup=lambda **_kwargs: MarketSnapshot(
                    ticker="ABC-YES",
                    title="Will ABC happen?",
                    yes_ask=10,
                    no_ask=90,
                    close_time="2026-02-22T00:00:00Z",
                ),
                key_loader=lambda _path: object(),
                payload_builder=lambda **_kwargs: {"ticker": "ABC-YES"},
                submitter=lambda **_kwargs: {"status_code": 201, "body": {"ok": True}},
            )
            self.assertEqual(code, 0)
            events = load_events(log_path)
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["kind"], "order")
            self.assertEqual(events[0]["status_code"], 201)

    def test_order_guardrail_hard_blocks_submission(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            client_order_id="cid-1",
            base_url="https://demo-api.kalshi.co",
            skip_preflight=True,
            json_output=True,
            log_file="",
            guardrail_mode="hard",
        )
        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            key_loader=lambda _path: self.fail("key loader should not be called"),
            payload_builder=lambda **_kwargs: self.fail(
                "payload builder should not be called"
            ),
            submitter=lambda **_kwargs: self.fail("submitter should not be called"),
            guardrail_evaluator=lambda **_kwargs: {
                "decision": {"allow": False, "reason": "blocked:critical"},
                "health": {"status": "critical"},
            },
        )
        self.assertEqual(code, 3)
        self.assertIn("Guardrail block", printed[0])

    def test_order_guardrail_warn_allows_submission(self) -> None:
        printed = []
        args = argparse.Namespace(
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            client_order_id="cid-1",
            base_url="https://demo-api.kalshi.co",
            skip_preflight=True,
            json_output=True,
            log_file="",
            guardrail_mode="warn",
        )
        code = cli._run_order(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            key_loader=lambda _path: object(),
            payload_builder=lambda **_kwargs: {"ticker": "ABC-YES"},
            submitter=lambda **_kwargs: {"status_code": 201, "body": {"ok": True}},
            guardrail_evaluator=lambda **_kwargs: {
                "decision": {"allow": True, "reason": "warning_only:degraded"},
                "health": {"status": "degraded"},
            },
        )
        self.assertEqual(code, 0)
        self.assertIn("Guardrail warning", printed[0])

    def test_analytics_command_prints_summary(self) -> None:
        printed = []
        args = argparse.Namespace(log_file="events.jsonl", tail=1, json_output=False)

        code = cli._run_analytics(
            args,
            printer=printed.append,
            loader=lambda _path: [
                {
                    "ts": "2026-02-21T00:00:00Z",
                    "kind": "order",
                    "ticker": "ABC-YES",
                    "status_code": 201,
                    "submit_ms": 123.4,
                }
            ],
        )
        self.assertEqual(code, 0)
        output = "\n".join(printed)
        self.assertIn("Kalshi Demo Analytics", output)
        self.assertIn("events", output)
        self.assertIn("recent_events", output)

    def test_analytics_command_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(log_file="events.jsonl", tail=0, json_output=True)
        code = cli._run_analytics(
            args,
            printer=printed.append,
            loader=lambda _path: [],
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn('"summary"', printed[0])

    def test_analytics_command_json_mode_compact_flag(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            tail=0,
            json_output=True,
            compact_json=True,
        )
        code = cli._run_analytics(
            args,
            printer=printed.append,
            loader=lambda _path: [],
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertNotIn("\n", printed[0])
        self.assertIn('"summary"', printed[0])

    def test_latency_command_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(
            base_url="https://demo-api.kalshi.co",
            paths=["/health"],
            runs=2,
            timeout=1.0,
            log_file="",
            json_output=True,
        )
        call_count = {"n": 0}

        def fake_prober(_url, _timeout):
            call_count["n"] += 1
            return {"status_code": 200, "latency_ms": 25.0, "error": ""}

        code = cli._run_latency(args, printer=printed.append, prober=fake_prober)
        self.assertEqual(code, 0)
        self.assertEqual(call_count["n"], 2)
        self.assertEqual(len(printed), 1)
        self.assertIn('"per_endpoint"', printed[0])

    def test_soak_execute_requires_env_keys(self) -> None:
        printed = []
        args = argparse.Namespace(
            duration=1.0,
            interval=0.1,
            limit=1,
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            execute=True,
            base_url="https://demo-api.kalshi.co",
            timeout=1.0,
            log_file="",
            json_output=True,
        )
        code = cli._run_soak(args, env={}, printer=printed.append)
        self.assertEqual(code, 2)
        self.assertIn("must be set", printed[0])

    def test_soak_dry_run_json_summary(self) -> None:
        printed = []
        args = argparse.Namespace(
            duration=0.001,
            interval=0.5,
            limit=1,
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            execute=False,
            base_url="https://demo-api.kalshi.co",
            timeout=1.0,
            log_file="",
            json_output=True,
        )
        code = cli._run_soak(args, printer=printed.append, sleeper=lambda _s: None)
        self.assertEqual(code, 0)
        self.assertGreaterEqual(len(printed), 1)
        self.assertIn('"attempts"', printed[-1])

    def test_soak_execute_guardrail_hard_blocks_orders(self) -> None:
        printed = []
        args = argparse.Namespace(
            duration=0.001,
            interval=0.5,
            limit=1,
            ticker="ABC-YES",
            count=1,
            yes_price=10,
            execute=True,
            base_url="https://demo-api.kalshi.co",
            timeout=1.0,
            log_file="",
            json_output=True,
            guardrail_mode="hard",
        )
        code = cli._run_soak(
            args,
            env={"KALSHI_KEY_ID": "id", "KALSHI_KEY_FILE": "/tmp/key.pem"},
            printer=printed.append,
            key_loader=lambda _path: object(),
            submitter=lambda **_kwargs: self.fail("submitter should not be called"),
            sleeper=lambda _s: None,
            guardrail_evaluator=lambda **_kwargs: {
                "decision": {"allow": False, "reason": "blocked:critical"},
                "health": {"status": "critical"},
            },
        )
        self.assertEqual(code, 0)
        self.assertTrue(any("guardrail_block" in line for line in printed))

    def test_dashboard_command_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            out="logs/dashboard.html",
            title="Test Dash",
            max_points=20,
            json_output=True,
        )
        code = cli._run_dashboard(
            args,
            printer=printed.append,
            loader=lambda _path: [{"status_code": 201, "submit_ms": 100.0}],
            writer=lambda events, out, title, max_points: {
                "summary": {
                    "event_count": len(events),
                    "error_count": 0,
                    "latency_ms": {"p95": 100.0},
                }
            },
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn('"out"', printed[0])
        self.assertIn('"events"', printed[0])

    def test_dashboard_command_rejects_invalid_points(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            out="logs/dashboard.html",
            title="Test Dash",
            max_points=0,
            json_output=False,
        )
        code = cli._run_dashboard(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("max-points", printed[0])

    def test_api_command_invokes_runner(self) -> None:
        printed = []
        called = {}
        args = argparse.Namespace(
            log_file="events.jsonl",
            host="127.0.0.1",
            port=8765,
            reload=False,
        )

        def fake_runner(app, **kwargs):
            called["app"] = app
            called["kwargs"] = kwargs

        code = cli._run_api(
            args,
            printer=printed.append,
            app_factory=lambda log_file: {"log_file": log_file},
            runner=fake_runner,
        )
        self.assertEqual(code, 0)
        self.assertIn("serving_api=http://127.0.0.1:8765", printed[0])
        self.assertEqual(called["app"]["log_file"], "events.jsonl")
        self.assertEqual(called["kwargs"]["host"], "127.0.0.1")
        self.assertEqual(called["kwargs"]["port"], 8765)

    def test_api_command_rejects_invalid_port(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            host="127.0.0.1",
            port=70000,
            reload=False,
        )
        code = cli._run_api(args, printer=printed.append, runner=lambda *_a, **_k: None)
        self.assertEqual(code, 1)
        self.assertIn("port must be in [1, 65535]", printed[0])

    def test_speed_command_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            json_output=True,
        )

        class _Store:
            def __init__(self, _log_file):
                pass

            def inference_speed(self, *, iterations, timeline_limit, recent_limit):
                self.captured = (iterations, timeline_limit, recent_limit)
                return {"iterations": iterations, "summary_ms": {"p50": 1.0}}

        code = cli._run_speed(args, printer=printed.append, store_factory=_Store)
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn('"iterations": 2', printed[0])

    def test_speed_command_json_mode_compact_flag(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            json_output=True,
            compact_json=True,
        )

        class _Store:
            def __init__(self, _log_file):
                pass

            def inference_speed(self, *, iterations, timeline_limit, recent_limit):
                return {"iterations": iterations, "summary_ms": {"p50": 1.0}}

        code = cli._run_speed(args, printer=printed.append, store_factory=_Store)
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertEqual(printed[0], '{"iterations":2,"summary_ms":{"p50":1.0}}')
        self.assertNotIn("\n", printed[0])

    def test_speed_command_rejects_invalid_iterations(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            iterations=0,
            timeline_limit=10,
            recent_limit=5,
            json_output=False,
        )
        code = cli._run_speed(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("iterations must be > 0", printed[0])

    def test_slo_command_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=10.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=True,
        )

        class _Store:
            def __init__(self, _path):
                pass

            def summary(self):
                return {
                    "event_count": 10,
                    "error_count": 0,
                    "latency_ms": {"p95": 100.0, "p99": 150.0},
                }

            def inference_speed(self, *, iterations, timeline_limit, recent_limit):
                return {
                    "iterations": iterations,
                    "summary_ms": {"p95": 2.0},
                    "status_timeline_ms": {"p95": 3.0},
                }

        code = cli._run_slo(args, printer=printed.append, store_factory=_Store)
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn('"health"', printed[0])
        self.assertIn('"summary"', printed[0])

    def test_slo_command_rejects_invalid_threshold(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=0.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=False,
        )
        code = cli._run_slo(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("max-error-rate-pct must be > 0", printed[0])

    def test_slo_command_rejects_invalid_latency_window_size(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=5.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            latency_window_size=0,
            max_latency_outlier_rate_pct=5.0,
            json_output=False,
        )
        code = cli._run_slo(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("latency-window-size must be > 0", printed[0])

    def test_gate_command_json_mode(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            mode="hard",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=5.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=True,
        )
        code = cli._run_gate(
            args,
            printer=printed.append,
            evaluator=lambda **_kwargs: {
                "decision": {
                    "mode": "hard",
                    "allow": False,
                    "reason": "blocked:critical",
                },
                "health": {"status": "critical", "checks": []},
            },
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertIn('"decision"', printed[0])
        self.assertIn('"health"', printed[0])

    def test_gate_command_viz_mode_uses_renderer(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            mode="hard",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=5.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=False,
            viz=True,
            viz_width=80,
            spark_width=20,
        )
        code = cli._run_gate(
            args,
            printer=printed.append,
            evaluator=lambda **_kwargs: {
                "decision": {
                    "mode": "hard",
                    "allow": False,
                    "reason": "blocked:critical",
                },
                "health": {"status": "critical", "checks": []},
                "summary": {"event_count": 10, "error_count": 1},
                "latency_window": {"window_size": 10, "outlier_rate_pct": 10.0},
                "latency_timeline": [{"latency_ms": 100.0}],
                "status_timeline": [{"count": 1, "ok_2xx": 1}],
            },
            viz_renderer=lambda payload, width, spark_width: (
                f"VIZ width={width} spark={spark_width} "
                f"allow={payload.get('decision', {}).get('allow')}"
            ),
        )
        self.assertEqual(code, 0)
        self.assertEqual(printed, ["VIZ width=80 spark=20 allow=False"])

    def test_gate_command_json_mode_compact_flag(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            mode="hard",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=5.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=True,
            compact_json=True,
        )
        code = cli._run_gate(
            args,
            printer=printed.append,
            evaluator=lambda **_kwargs: {
                "decision": {
                    "mode": "hard",
                    "allow": False,
                    "reason": "blocked:critical",
                },
                "health": {"status": "critical", "checks": []},
            },
        )
        self.assertEqual(code, 0)
        self.assertEqual(len(printed), 1)
        self.assertNotIn("\n", printed[0])
        self.assertIn('"decision"', printed[0])
        self.assertIn('"health"', printed[0])

    def test_gate_command_rejects_invalid_threshold(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            mode="warn",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=0.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=False,
        )
        code = cli._run_gate(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("max-error-rate-pct must be > 0", printed[0])

    def test_gate_command_rejects_invalid_viz_width(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            mode="warn",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=5.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            json_output=False,
            viz_width=0,
            spark_width=20,
        )
        code = cli._run_gate(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("viz-width must be > 0", printed[0])

    def test_gate_command_rejects_invalid_latency_window_size(self) -> None:
        printed = []
        args = argparse.Namespace(
            log_file="events.jsonl",
            mode="warn",
            iterations=2,
            timeline_limit=10,
            recent_limit=5,
            min_events=1,
            max_error_rate_pct=5.0,
            max_latency_p95_ms=1000.0,
            max_latency_p99_ms=1500.0,
            max_speed_summary_p95_ms=20.0,
            max_speed_timeline_p95_ms=20.0,
            latency_window_size=0,
            max_latency_outlier_rate_pct=5.0,
            json_output=False,
        )
        code = cli._run_gate(args, printer=printed.append)
        self.assertEqual(code, 1)
        self.assertIn("latency-window-size must be > 0", printed[0])


if __name__ == "__main__":
    unittest.main()
