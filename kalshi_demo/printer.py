from __future__ import annotations

import json
from pprint import pformat
from typing import Any


def render_json(data: Any, *, pretty: bool = True, sort_keys: bool = True) -> str:
    if pretty:
        return json.dumps(data, indent=2, sort_keys=sort_keys)
    return json.dumps(data, sort_keys=sort_keys, separators=(",", ":"))


def render_pprint(data: Any, *, width: int = 100, compact: bool = False) -> str:
    return pformat(data, width=width, compact=compact, sort_dicts=True)
