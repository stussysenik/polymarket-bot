from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Dict, Protocol, Tuple

from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey

from .auth import generate_auth_headers

DEMO_BASE_URL = "https://demo-api.kalshi.co"
ORDER_PATH = "/trade-api/v2/portfolio/orders"


class ExecutionError(RuntimeError):
    """Raised when order submission fails."""


class ResponseLike(Protocol):
    status_code: int

    def json(self) -> Dict[str, Any]: ...


Transport = Callable[[str, Dict[str, object], Dict[str, str], float], ResponseLike]


@dataclass
class _URLLibResponse:
    status_code: int
    body_text: str

    def json(self) -> Dict[str, Any]:
        parsed = json.loads(self.body_text)
        if not isinstance(parsed, dict):
            raise ValueError("Response JSON must be an object.")
        return parsed


def _default_transport(
    url: str,
    payload: Dict[str, object],
    headers: Dict[str, str],
    timeout: float,
) -> ResponseLike:
    request = urllib.request.Request(
        url=url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return _URLLibResponse(
                status_code=response.getcode(),
                body_text=response.read().decode("utf-8"),
            )
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8")
        return _URLLibResponse(status_code=err.code, body_text=body)
    except Exception as exc:
        raise ExecutionError(f"request failed: {exc}") from exc


def _build_order_url(base_url: str, signed_path: str) -> str:
    base = base_url.rstrip("/")
    api_prefix = "/trade-api/v2"

    # Backward compatibility for callers passing base_url with /trade-api/v2.
    if base.endswith(api_prefix) and signed_path.startswith(f"{api_prefix}/"):
        return f"{base}{signed_path[len(api_prefix) :]}"
    return f"{base}{signed_path}"


def submit_demo_order(
    key_id: str,
    private_key: RSAPrivateKey,
    payload: Dict[str, object],
    *,
    base_url: str = DEMO_BASE_URL,
    path: str = ORDER_PATH,
    timeout: float = 5.0,
    transport: Transport = _default_transport,
    max_retries: int = 2,
    retry_backoff_seconds: float = 0.1,
    retry_status_codes: Tuple[int, ...] = (429, 500, 502, 503, 504),
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Dict[str, Any]:
    if max_retries < 0:
        raise ValueError("max_retries must be >= 0.")
    if retry_backoff_seconds < 0:
        raise ValueError("retry_backoff_seconds must be >= 0.")

    headers = generate_auth_headers(key_id, private_key, "POST", path)
    url = _build_order_url(base_url, path)

    attempt = 0
    while True:
        try:
            response = transport(url, payload, headers, timeout)
        except ExecutionError:
            if attempt < max_retries:
                if retry_backoff_seconds > 0:
                    sleep_fn(retry_backoff_seconds * (2**attempt))
                attempt += 1
                continue
            raise
        except Exception as exc:
            if attempt < max_retries:
                if retry_backoff_seconds > 0:
                    sleep_fn(retry_backoff_seconds * (2**attempt))
                attempt += 1
                continue
            raise ExecutionError(f"request failed: {exc}") from exc

        try:
            body = response.json()
        except Exception as exc:
            raise ExecutionError(f"invalid JSON response: {exc}") from exc

        status_code = int(response.status_code)
        if status_code in retry_status_codes and attempt < max_retries:
            if retry_backoff_seconds > 0:
                sleep_fn(retry_backoff_seconds * (2**attempt))
            attempt += 1
            continue

        return {"status_code": status_code, "body": body}
