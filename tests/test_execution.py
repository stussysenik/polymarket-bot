import unittest

from cryptography.hazmat.primitives.asymmetric import rsa

from kalshi_demo.execution import ExecutionError, submit_demo_order


class _FakeResponse:
    def __init__(self, status_code, body=None, json_error=None):
        self.status_code = status_code
        self._body = body
        self._json_error = json_error

    def json(self):
        if self._json_error:
            raise self._json_error
        return self._body


class ExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.payload = {
            "action": "buy",
            "client_order_id": "snowball-001",
            "count": 1,
            "side": "yes",
            "ticker": "KXINFLA-26FEB-T2.99",
            "type": "limit",
            "yes_price": 10,
        }

    def test_submit_demo_order_success(self) -> None:
        def fake_transport(url, payload, headers, timeout):
            self.assertTrue(url.endswith("/trade-api/v2/portfolio/orders"))
            self.assertEqual(payload["ticker"], "KXINFLA-26FEB-T2.99")
            self.assertIn("KALSHI-ACCESS-KEY", headers)
            self.assertGreater(timeout, 0)
            return _FakeResponse(status_code=201, body={"order": {"id": "abc"}})

        result = submit_demo_order(
            key_id="demo-key-id",
            private_key=self.private_key,
            payload=self.payload,
            transport=fake_transport,
        )

        self.assertEqual(result["status_code"], 201)
        self.assertEqual(result["body"], {"order": {"id": "abc"}})

    def test_submit_demo_order_transport_error(self) -> None:
        def fake_transport(_url, _payload, _headers, _timeout):
            raise RuntimeError("network down")

        with self.assertRaises(ExecutionError):
            submit_demo_order(
                key_id="demo-key-id",
                private_key=self.private_key,
                payload=self.payload,
                transport=fake_transport,
            )

    def test_submit_demo_order_legacy_base_url_without_duplicate_path(self) -> None:
        def fake_transport(url, _payload, _headers, _timeout):
            self.assertEqual(
                url, "https://demo-api.kalshi.co/trade-api/v2/portfolio/orders"
            )
            return _FakeResponse(status_code=201, body={"ok": True})

        result = submit_demo_order(
            key_id="demo-key-id",
            private_key=self.private_key,
            payload=self.payload,
            base_url="https://demo-api.kalshi.co/trade-api/v2",
            transport=fake_transport,
        )
        self.assertEqual(result["status_code"], 201)

    def test_submit_demo_order_non_json_error(self) -> None:
        def fake_transport(_url, _payload, _headers, _timeout):
            return _FakeResponse(status_code=500, json_error=ValueError("not json"))

        with self.assertRaises(ExecutionError):
            submit_demo_order(
                key_id="demo-key-id",
                private_key=self.private_key,
                payload=self.payload,
                transport=fake_transport,
            )


if __name__ == "__main__":
    unittest.main()
