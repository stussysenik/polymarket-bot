from __future__ import annotations

from typing import Dict


class PayloadValidationError(ValueError):
    """Raised when order payload input fails validation."""


def build_limit_yes_order_payload(
    ticker: str,
    count: int,
    yes_price: int,
    client_order_id: str,
) -> Dict[str, object]:
    ticker = ticker.strip()
    client_order_id = client_order_id.strip()

    if not ticker:
        raise PayloadValidationError("ticker is required.")
    if not client_order_id:
        raise PayloadValidationError("client_order_id is required.")
    if not isinstance(count, int) or count <= 0:
        raise PayloadValidationError("count must be a positive integer.")
    if not isinstance(yes_price, int) or yes_price < 1 or yes_price > 99:
        raise PayloadValidationError("yes_price must be an integer in [1, 99].")

    return {
        "action": "buy",
        "client_order_id": client_order_id,
        "count": count,
        "side": "yes",
        "ticker": ticker,
        "type": "limit",
        "yes_price": yes_price,
    }
