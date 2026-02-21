from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable, Dict, Mapping, Sequence
from urllib.parse import urlparse

from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey

from .auth import generate_auth_headers
from .market_data import DEMO_BASE_URL

WS_PATH = "/trade-api/ws/v2"


class WSStreamError(RuntimeError):
    """Raised when WS stream setup or collection fails."""


def build_ws_auth_headers(key_id: str, private_key: RSAPrivateKey) -> Dict[str, str]:
    return generate_auth_headers(key_id, private_key, "GET", WS_PATH)


def _to_int_or_none(value: Any) -> int | None:
    try:
        return int(value)
    except Exception:
        return None


def build_ws_url(base_url: str = DEMO_BASE_URL) -> str:
    raw = str(base_url or "").strip()
    if not raw:
        raise ValueError("base_url is required.")

    parsed = urlparse(raw)
    scheme = parsed.scheme.lower()

    if scheme in ("ws", "wss") and parsed.netloc:
        if parsed.path == WS_PATH:
            return f"{scheme}://{parsed.netloc}{WS_PATH}"
        return f"{scheme}://{parsed.netloc}{WS_PATH}"

    if scheme in ("http", "https") and parsed.netloc:
        ws_scheme = "wss" if scheme == "https" else "ws"
        return f"{ws_scheme}://{parsed.netloc}{WS_PATH}"

    if "://" not in raw and "/" not in raw:
        return f"wss://{raw}{WS_PATH}"

    raise ValueError("base_url must be a host or an http(s)/ws(s) URL.")


def build_subscribe_command(
    *,
    channels: Sequence[str],
    market_tickers: Sequence[str] | None = None,
    request_id: int = 1,
) -> Dict[str, Any]:
    cleaned_channels = [c.strip() for c in channels if str(c).strip()]
    if not cleaned_channels:
        raise ValueError("at least one channel is required.")

    params: Dict[str, Any] = {"channels": cleaned_channels}

    tickers = [t.strip() for t in (market_tickers or []) if str(t).strip()]
    if len(tickers) == 1:
        params["market_ticker"] = tickers[0]
    elif len(tickers) > 1:
        params["market_tickers"] = tickers

    return {"id": int(request_id), "cmd": "subscribe", "params": params}


def parse_ws_message(raw_text: str) -> Dict[str, Any]:
    try:
        payload = json.loads(raw_text)
    except Exception as exc:
        raise ValueError(f"invalid ws json: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("ws payload must be a JSON object.")
    return payload


def normalize_ws_message(payload: Mapping[str, Any]) -> Dict[str, Any]:
    msg = payload.get("msg")
    msg_obj = msg if isinstance(msg, Mapping) else {}

    event: Dict[str, Any] = {
        "type": str(payload.get("type", "")),
        "sid": payload.get("sid"),
        "seq": payload.get("seq"),
        "market_ticker": str(
            msg_obj.get("market_ticker") or msg_obj.get("ticker") or ""
        ),
        "yes_bid": _to_int_or_none(msg_obj.get("yes_bid")),
        "yes_ask": _to_int_or_none(msg_obj.get("yes_ask")),
        "no_bid": _to_int_or_none(msg_obj.get("no_bid")),
        "no_ask": _to_int_or_none(msg_obj.get("no_ask")),
        "price": _to_int_or_none(msg_obj.get("price")),
        "count": _to_int_or_none(msg_obj.get("count")),
        "time": str(msg_obj.get("time") or ""),
        "raw": dict(payload),
    }
    return event


async def stream_live_events(
    *,
    ws_url: str,
    headers: Mapping[str, str],
    subscribe_command: Mapping[str, Any],
    duration_s: float = 30.0,
    max_messages: int = 100,
    reconnect_attempts: int = 3,
    reconnect_backoff_s: float = 0.5,
    recv_timeout_s: float = 1.0,
    connect_fn: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], Awaitable[None]] = asyncio.sleep,
    now_fn: Callable[[], float] = time.monotonic,
) -> list[Dict[str, Any]]:
    if duration_s <= 0:
        raise ValueError("duration_s must be > 0.")
    if max_messages <= 0:
        raise ValueError("max_messages must be > 0.")
    if reconnect_attempts < 0:
        raise ValueError("reconnect_attempts must be >= 0.")
    if reconnect_backoff_s < 0:
        raise ValueError("reconnect_backoff_s must be >= 0.")
    if recv_timeout_s <= 0:
        raise ValueError("recv_timeout_s must be > 0.")

    if connect_fn is None:
        import websockets

        connect_fn = websockets.connect

    deadline = now_fn() + float(duration_s)
    events: list[Dict[str, Any]] = []
    attempt = 0

    while len(events) < max_messages and now_fn() < deadline:
        try:
            async with connect_fn(ws_url, additional_headers=dict(headers)) as ws:
                await ws.send(json.dumps(subscribe_command))

                while len(events) < max_messages and now_fn() < deadline:
                    remaining = max(0.0, deadline - now_fn())
                    if remaining <= 0:
                        break
                    timeout = min(float(recv_timeout_s), remaining)
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=timeout)
                    except asyncio.TimeoutError:
                        continue

                    try:
                        payload = parse_ws_message(raw)
                    except ValueError:
                        continue

                    event = normalize_ws_message(payload)
                    event["ts"] = datetime.now(timezone.utc).isoformat()
                    events.append(event)

                return events

        except Exception as exc:
            if attempt >= reconnect_attempts:
                raise WSStreamError(f"stream failed after retries: {exc}") from exc
            backoff = float(reconnect_backoff_s) * (2**attempt)
            if backoff > 0:
                await sleep_fn(backoff)
            attempt += 1

    return events


def run_live_events(**kwargs: Any) -> list[Dict[str, Any]]:
    return asyncio.run(stream_live_events(**kwargs))


def load_replay_events(replay_file: str, *, limit: int = 0) -> list[Dict[str, Any]]:
    replay_path = str(replay_file or "").strip()
    if not replay_path:
        raise ValueError("replay_file is required.")
    if limit < 0:
        raise ValueError("limit must be >= 0.")

    events: list[Dict[str, Any]] = []
    with open(replay_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                parsed = json.loads(line)
            except Exception:
                continue
            if not isinstance(parsed, dict):
                continue

            raw_payload = parsed.get("raw")
            if isinstance(raw_payload, dict):
                payload = raw_payload
            else:
                payload = parsed
            if not isinstance(payload, dict):
                continue
            if "type" not in payload and "msg" not in payload:
                continue

            event = normalize_ws_message(payload)
            event["ts"] = str(
                parsed.get("ts") or datetime.now(timezone.utc).isoformat()
            )
            events.append(event)

            if limit and len(events) >= limit:
                break

    return events
