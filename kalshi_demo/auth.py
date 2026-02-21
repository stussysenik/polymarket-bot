from __future__ import annotations

import base64
import time
from typing import Dict, Optional

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey


def load_private_key(key_file_path: str) -> RSAPrivateKey:
    with open(key_file_path, "rb") as key_file:
        key_bytes = key_file.read()
    key = serialization.load_pem_private_key(key_bytes, password=None)
    if not isinstance(key, RSAPrivateKey):
        raise TypeError("Expected an RSA private key.")
    return key


def sign_request(private_key: RSAPrivateKey, message: str) -> bytes:
    return private_key.sign(
        message.encode("utf-8"),
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.DIGEST_LENGTH,
        ),
        hashes.SHA256(),
    )


def generate_auth_headers(
    key_id: str,
    private_key: RSAPrivateKey,
    method: str,
    path: str,
    timestamp_ms: Optional[int] = None,
) -> Dict[str, str]:
    if not key_id.strip():
        raise ValueError("key_id is required.")
    path = path.split("?", 1)[0]
    if not path.startswith("/"):
        raise ValueError("path must start with '/'.")

    method = method.upper()
    timestamp = str(
        int(time.time() * 1000) if timestamp_ms is None else int(timestamp_ms)
    )
    message = f"{timestamp}{method}{path}"
    signature = sign_request(private_key, message)

    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-SIGNATURE": base64.b64encode(signature).decode("ascii"),
        "KALSHI-ACCESS-TIMESTAMP": timestamp,
        "Content-Type": "application/json",
    }
