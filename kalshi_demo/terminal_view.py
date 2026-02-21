from __future__ import annotations

from typing import Any, Iterable, List, Mapping, Sequence, Tuple


def render_header(title: str, subtitle: str = "", width: int = 72) -> str:
    line = "=" * max(10, width)
    title_line = f" {title.strip()} ".center(len(line), "=")
    if subtitle.strip():
        return f"{line}\n{title_line}\n{subtitle.strip()}\n{line}"
    return f"{line}\n{title_line}\n{line}"


def render_kv_card(title: str, rows: Sequence[Tuple[str, object]]) -> str:
    key_width = max((len(str(k)) for k, _ in rows), default=3)
    value_width = max((len(str(v)) for _, v in rows), default=5)
    inner_width = key_width + value_width + 7
    top = "+" + "-" * inner_width + "+"
    body: List[str] = [top, f"| {title.ljust(inner_width - 2)} |", top]
    for key, value in rows:
        body.append(
            f"| {str(key).ljust(key_width)} | {str(value).ljust(value_width)} |"
        )
    body.append(top)
    return "\n".join(body)


def render_table(columns: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    str_rows = [[str(cell) for cell in row] for row in rows]
    widths = [len(c) for c in columns]
    for row in str_rows:
        for idx, cell in enumerate(row):
            if idx < len(widths):
                widths[idx] = max(widths[idx], len(cell))

    def fmt_line(cells: Sequence[str]) -> str:
        padded = [cells[i].ljust(widths[i]) for i in range(len(widths))]
        return " | ".join(padded)

    divider = "-+-".join("-" * w for w in widths)
    lines = [fmt_line([str(c) for c in columns]), divider]
    for row in str_rows:
        normalized = row + [""] * (len(widths) - len(row))
        lines.append(fmt_line(normalized[: len(widths)]))
    return "\n".join(lines)


def format_order_receipt(status_code: int, body: Mapping[str, Any]) -> str:
    rows: List[Tuple[str, object]] = [("http_status", status_code)]
    order = body.get("order")
    if isinstance(order, Mapping):
        for key in (
            "order_id",
            "ticker",
            "side",
            "yes_price",
            "initial_count",
            "remaining_count",
            "status",
            "client_order_id",
        ):
            if key in order:
                rows.append((key, order[key]))
    else:
        rows.append(("response_type", "non-order"))
    return render_kv_card("Kalshi Order Receipt", rows)


def render_sparkline(values: Sequence[float], *, width: int = 48) -> str:
    if width <= 0:
        return ""
    clean = [float(v) for v in values]
    if not clean:
        return "." * min(width, 1)

    sampled = _resample_series(clean, width)
    lo = min(sampled)
    hi = max(sampled)
    charset = ".-:=+*#%@"
    if hi <= lo:
        return "=" * len(sampled)

    span = hi - lo
    steps = len(charset) - 1
    out: List[str] = []
    for value in sampled:
        idx = int(round(((value - lo) / span) * steps))
        idx = max(0, min(steps, idx))
        out.append(charset[idx])
    return "".join(out)


def render_guardrail_viz(
    payload: Mapping[str, Any], *, width: int = 72, spark_width: int = 48
) -> str:
    decision = payload.get("decision", {})
    health = payload.get("health", {})
    summary = payload.get("summary", {})
    latency = summary.get("latency_ms", {}) if isinstance(summary, Mapping) else {}
    computed = health.get("computed", {}) if isinstance(health, Mapping) else {}
    latency_window = payload.get("latency_window", {})

    latency_timeline = payload.get("latency_timeline", [])
    status_timeline = payload.get("status_timeline", [])
    lat_values = [
        float(row.get("latency_ms"))
        for row in latency_timeline
        if isinstance(row, Mapping) and row.get("latency_ms") is not None
    ]
    ok_rate_values = []
    for row in status_timeline:
        if not isinstance(row, Mapping):
            continue
        count = float(row.get("count") or 0.0)
        ok_2xx = float(row.get("ok_2xx") or 0.0)
        if count <= 0:
            ok_rate_values.append(0.0)
        else:
            ok_rate_values.append((100.0 * ok_2xx) / count)

    lines = [
        render_header(
            "Kalshi Guardrail Viz",
            (
                f"mode={decision.get('mode')} allow={decision.get('allow')} "
                f"status={health.get('status')}"
            ),
            width=width,
        ),
        f"reason={decision.get('reason', '')}",
        (
            f"events={summary.get('event_count', 0)} "
            f"errors={summary.get('error_count', 0)} "
            f"error_rate_pct={computed.get('error_rate_pct', '')}"
        ),
        (
            f"latency_p95_ms={(latency or {}).get('p95', '')} "
            f"latency_p99_ms={(latency or {}).get('p99', '')} "
            f"latency_max_ms={(latency or {}).get('max', '')}"
        ),
        (
            f"window={latency_window.get('window_size', '')} "
            f"outlier_rate_pct={latency_window.get('outlier_rate_pct', '')} "
            f"outlier_count={latency_window.get('outlier_count', '')}"
        ),
        f"latency_spark[{spark_width}] {render_sparkline(lat_values, width=spark_width)}",
        f"status_ok_spark[{spark_width}] {render_sparkline(ok_rate_values, width=spark_width)}",
        (f"timeline_points latency={len(lat_values)} status={len(ok_rate_values)}"),
    ]

    checks = health.get("checks", []) if isinstance(health, Mapping) else []
    if checks:
        rows = [
            [
                c.get("name", ""),
                c.get("status", ""),
                c.get("severity", ""),
                c.get("value", ""),
                c.get("threshold", ""),
            ]
            for c in checks
            if isinstance(c, Mapping)
        ]
        lines.append(
            render_table(["check", "status", "severity", "value", "threshold"], rows)
        )
    return "\n".join(lines)


def _resample_series(values: Sequence[float], width: int) -> List[float]:
    if width <= 0:
        return []
    if not values:
        return []
    if width == 1:
        return [float(values[-1])]
    if len(values) == 1:
        return [float(values[0])] * width

    last = len(values) - 1
    out: List[float] = []
    for i in range(width):
        pos = (i / float(width - 1)) * last
        idx = int(round(pos))
        idx = max(0, min(last, idx))
        out.append(float(values[idx]))
    return out
