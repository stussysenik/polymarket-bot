import base64
import tempfile
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from kalshi_demo.auth import generate_auth_headers, load_private_key


class AuthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def test_load_private_key_reads_pem_file(self) -> None:
        pem = self.private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )

        with tempfile.NamedTemporaryFile("wb", suffix=".pem") as handle:
            handle.write(pem)
            handle.flush()
            loaded = load_private_key(handle.name)
            self.assertIsNotNone(loaded)

    def test_generate_headers_includes_required_fields(self) -> None:
        headers = generate_auth_headers(
            key_id="demo-key-id",
            private_key=self.private_key,
            method="post",
            path="/trade-api/v2/portfolio/orders",
            timestamp_ms=1730000000123,
        )

        self.assertEqual(headers["KALSHI-ACCESS-KEY"], "demo-key-id")
        self.assertEqual(headers["KALSHI-ACCESS-TIMESTAMP"], "1730000000123")
        self.assertTrue(headers["KALSHI-ACCESS-TIMESTAMP"].isdigit())
        self.assertEqual(headers["Content-Type"], "application/json")

    def test_signature_is_base64_encoded_bytes(self) -> None:
        headers = generate_auth_headers(
            key_id="demo-key-id",
            private_key=self.private_key,
            method="POST",
            path="/trade-api/v2/portfolio/orders",
            timestamp_ms=1730000000123,
        )
        signature_bytes = base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"])
        self.assertIsInstance(signature_bytes, bytes)
        self.assertGreater(len(signature_bytes), 0)


if __name__ == "__main__":
    unittest.main()
