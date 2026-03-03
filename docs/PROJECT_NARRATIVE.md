# Project Narrative & Proof

Generated: 2026-03-03

## User Journey
1. Discover the project value in the repository overview and launch instructions.
2. Run or open the build artifact for polymarket-bot and interact with the primary experience.
3. Observe output/behavior through the documented flow and visual/code evidence below.
4. Reuse or extend the project by following the repository structure and stack notes.

## Design Methodology
- Iterative implementation with working increments preserved in Git history.
- Show-don't-tell documentation style: direct assets and source excerpts instead of abstract claims.
- Traceability from concept to implementation through concrete files and modules.

## Progress
- Latest commit: 4ffb1d3 (2026-02-21) - feat(stream): add Kalshi websocket live stream and replay harness
- Total commits: 8
- Current status: repository has baseline narrative + proof documentation and CI doc validation.

## Tech Stack
- Detected stack: GitHub Actions, Python

## Main Key Concepts
- Key module area: `.claude`
- Key module area: `docs`
- Key module area: `kalshi_demo`
- Key module area: `openspec`
- Key module area: `scripts`
- Key module area: `tests`

## What I'm Bringing to the Table
- End-to-end ownership: from concept framing to implementation and quality gates.
- Engineering rigor: repeatable workflows, versioned progress, and implementation-first evidence.
- Product clarity: user-centered framing with explicit journey and value articulation.

## Show Don't Tell: Screenshots
![Code excerpt screenshot](assets/code-excerpt-screenshot.txt.png)

## Show Don't Tell: Code Excerpt
Source: `kalshi_demo/__init__.py`

```py
"""Minimal Kalshi demo order execution package."""
from .auth import generate_auth_headers, load_private_key
from .execution import ExecutionError, submit_demo_order
from .market_data import MarketDataError, fetch_open_markets, render_market_snapshot
from .payload import PayloadValidationError, build_limit_yes_order_payload
from .ws_stream import (
    WSStreamError,
    build_subscribe_command,
    build_ws_auth_headers,
    build_ws_url,
    load_replay_events,
    run_live_events,
)
__all__ = [
    "ExecutionError",
    "MarketDataError",
    "PayloadValidationError",
    "WSStreamError",
    "build_limit_yes_order_payload",
    "build_subscribe_command",
    "build_ws_auth_headers",
    "build_ws_url",
    "fetch_open_markets",
    "generate_auth_headers",
    "load_replay_events",
    "load_private_key",
    "render_market_snapshot",
    "run_live_events",
    "submit_demo_order",
]
```
