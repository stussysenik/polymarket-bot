import unittest

from kalshi_demo.payload import PayloadValidationError, build_limit_yes_order_payload


class PayloadTests(unittest.TestCase):
    def test_build_limit_yes_order_payload_returns_expected_fields(self) -> None:
        payload = build_limit_yes_order_payload(
            ticker="KXINFLA-26FEB-T2.99",
            count=1,
            yes_price=10,
            client_order_id="snowball-001",
        )

        self.assertEqual(payload["action"], "buy")
        self.assertEqual(payload["client_order_id"], "snowball-001")
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["side"], "yes")
        self.assertEqual(payload["ticker"], "KXINFLA-26FEB-T2.99")
        self.assertEqual(payload["type"], "limit")
        self.assertEqual(payload["yes_price"], 10)

    def test_build_limit_yes_order_payload_rejects_invalid_input(self) -> None:
        with self.assertRaises(PayloadValidationError):
            build_limit_yes_order_payload(
                ticker=" ",
                count=1,
                yes_price=10,
                client_order_id="snowball-001",
            )

        with self.assertRaises(PayloadValidationError):
            build_limit_yes_order_payload(
                ticker="KXINFLA-26FEB-T2.99",
                count=0,
                yes_price=10,
                client_order_id="snowball-001",
            )

        with self.assertRaises(PayloadValidationError):
            build_limit_yes_order_payload(
                ticker="KXINFLA-26FEB-T2.99",
                count=1,
                yes_price=0,
                client_order_id="snowball-001",
            )


if __name__ == "__main__":
    unittest.main()
