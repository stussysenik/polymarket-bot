from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Dict, Protocol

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
) -> Dict[str, Any]:
    headers = generate_auth_headers(key_id, private_key, "POST", path)
    url = _build_order_url(base_url, path)

    try:
        response = transport(url, payload, headers, timeout)
    except ExecutionError:
        raise
    except Exception as exc:
        raise ExecutionError(f"request failed: {exc}") from exc

    try:
        body = response.json()
    except Exception as exc:
        raise ExecutionError(f"invalid JSON response: {exc}") from exc

    return {"status_code": int(response.status_code), "body": body}
