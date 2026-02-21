from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List
from urllib.parse import quote

from .terminal_view import render_header, render_table

DEMO_BASE_URL = "https://demo-api.kalshi.co"
OPEN_MARKETS_PATH = "/trade-api/v2/markets?status=open&limit={limit}"
SINGLE_MARKET_PATH = "/trade-api/v2/markets/{ticker}"


class MarketDataError(RuntimeError):
    """Raised when market telemetry data cannot be fetched or normalized."""


@dataclass(frozen=True)
class MarketSnapshot:
    ticker: str
    title: str
    yes_ask: int
    no_ask: int
    close_time: str


Transport = Callable[[str, float], Dict[str, Any]]


def _default_transport(url: str, timeout: float) -> Dict[str, Any]:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise MarketDataError("market payload must be a JSON object.")
    return payload


def _normalize_market(raw: Dict[str, Any]) -> MarketSnapshot:
    ticker = str(raw.get("ticker", "")).strip()
    if not ticker:
        raise MarketDataError("market is missing ticker.")

    title = str(raw.get("title") or raw.get("yes_sub_title") or "").strip() or ticker

    def _int_or_zero(value: Any) -> int:
        try:
            return int(value)
        except Exception:
            return 0

    return MarketSnapshot(
        ticker=ticker,
        title=title,
        yes_ask=_int_or_zero(raw.get("yes_ask")),
        no_ask=_int_or_zero(raw.get("no_ask")),
        close_time=str(raw.get("close_time", "")),
    )


def fetch_open_markets(
    *,
    base_url: str = DEMO_BASE_URL,
    limit: int = 10,
    timeout: float = 5.0,
    transport: Transport = _default_transport,
) -> List[MarketSnapshot]:
    if limit <= 0:
        raise ValueError("limit must be > 0.")
    url = f"{base_url.rstrip('/')}{OPEN_MARKETS_PATH.format(limit=int(limit))}"

    try:
        payload = transport(url, timeout)
    except MarketDataError:
        raise
    except Exception as exc:
        raise MarketDataError(f"failed to fetch markets: {exc}") from exc

    markets = payload.get("markets")
    if not isinstance(markets, list):
        raise MarketDataError("market payload missing 'markets' list.")

    return [_normalize_market(m) for m in markets[:limit] if isinstance(m, dict)]


def fetch_market_by_ticker(
    *,
    ticker: str,
    base_url: str = DEMO_BASE_URL,
    timeout: float = 5.0,
    transport: Transport = _default_transport,
) -> MarketSnapshot:
    market_ticker = str(ticker).strip()
    if not market_ticker:
        raise ValueError("ticker must be a non-empty string.")

    encoded_ticker = quote(market_ticker, safe="")
    url = f"{base_url.rstrip('/')}{SINGLE_MARKET_PATH.format(ticker=encoded_ticker)}"
    try:
        payload = transport(url, timeout)
    except MarketDataError:
        raise
    except Exception as exc:
        raise MarketDataError(
            f"failed to fetch market '{market_ticker}': {exc}"
        ) from exc

    raw_market = payload.get("market")
    if isinstance(raw_market, dict):
        return _normalize_market(raw_market)
    if isinstance(payload, dict) and "ticker" in payload:
        return _normalize_market(payload)
    raise MarketDataError("market payload missing market object.")


def render_market_snapshot(
    markets: List[MarketSnapshot], generated_at: datetime | None = None
) -> str:
    ts = generated_at or datetime.now(timezone.utc)
    header = render_header("Kalshi Demo Telemetry", f"UTC {ts.isoformat()}", width=72)
    rows = [[m.ticker, m.title, m.yes_ask, m.no_ask, m.close_time] for m in markets]
    table = render_table(["ticker", "title", "yes_ask", "no_ask", "close_time"], rows)
    return f"{header}\n{table}"
