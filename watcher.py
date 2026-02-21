#!/usr/bin/env python3
"""
Project Superflower — Real-time change watcher.

Uses pure stdlib (os.scandir recursive polling) to monitor the project
for file creates, modifications, and deletes. Logs every event to both
stdout and logs/watcher_events.jsonl with timestamps.

Ignores: .git, __pycache__, .zig-cache, zig-out, .DS_Store, logs/, .env.local, key.txt

Run:  python3 watcher.py
Stop: Ctrl+C (or kill the process)
"""

import os
import sys
import json
import time
import signal
import hashlib
from datetime import datetime, timezone
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
POLL_INTERVAL = 1.0  # seconds
LOG_DIR = ROOT / "logs"
LOG_FILE = LOG_DIR / "watcher_events.jsonl"

IGNORE_DIRS = {".git", "__pycache__", ".zig-cache", "zig-out", "node_modules", ".venv", "venv", "logs"}
IGNORE_FILES = {".DS_Store", ".env.local", "key.txt"}

# ── State ─────────────────────────────────────────────────────────────
file_state: dict[str, tuple[float, int]] = {}  # path → (mtime, size)
running = True


def should_ignore(path: Path) -> bool:
    parts = path.relative_to(ROOT).parts
    for part in parts:
        if part in IGNORE_DIRS:
            return True
    if path.name in IGNORE_FILES:
        return True
    return False


def scan_tree() -> dict[str, tuple[float, int]]:
    """Walk the project tree, return {relpath: (mtime, size)}."""
    snapshot = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dp = Path(dirpath)
        # Prune ignored dirs in-place
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for f in filenames:
            fp = dp / f
            if should_ignore(fp):
                continue
            try:
                st = fp.stat()
                relpath = str(fp.relative_to(ROOT))
                snapshot[relpath] = (st.st_mtime, st.st_size)
            except (OSError, ValueError):
                pass
    return snapshot


def emit(kind: str, path: str, detail: str = ""):
    """Print and log a watcher event."""
    now = datetime.now(timezone.utc)
    ts = now.strftime("%H:%M:%S")
    ts_iso = now.isoformat()

    # Color codes
    colors = {
        "CREATED":  "\033[92m",  # green
        "MODIFIED": "\033[93m",  # yellow
        "DELETED":  "\033[91m",  # red
    }
    reset = "\033[0m"
    color = colors.get(kind, "")

    line = f"  {color}[{ts}] {kind:8s}{reset}  {path}"
    if detail:
        line += f"  ({detail})"
    print(line, flush=True)

    # Append to JSONL log
    event = {"ts": ts_iso, "kind": kind.lower(), "path": path}
    if detail:
        event["detail"] = detail
    try:
        LOG_DIR.mkdir(exist_ok=True)
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(event) + "\n")
    except OSError:
        pass


def fmt_size(size: int) -> str:
    if size < 1024:
        return f"{size}B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f}KB"
    else:
        return f"{size / (1024 * 1024):.1f}MB"


def diff_snapshots(old: dict, new: dict):
    """Compare two snapshots, emit events for differences."""
    old_keys = set(old.keys())
    new_keys = set(new.keys())

    for path in sorted(new_keys - old_keys):
        _, size = new[path]
        emit("CREATED", path, fmt_size(size))

    for path in sorted(old_keys - new_keys):
        emit("DELETED", path)

    for path in sorted(old_keys & new_keys):
        old_mtime, old_size = old[path]
        new_mtime, new_size = new[path]
        if new_mtime != old_mtime or new_size != old_size:
            delta = new_size - old_size
            sign = "+" if delta >= 0 else ""
            emit("MODIFIED", path, f"{fmt_size(new_size)}, {sign}{delta}B")


def handle_signal(sig, frame):
    global running
    running = False


def main():
    global file_state

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    print()
    print("  \033[1m\033[96m⚡ SUPERFLOWER WATCHER\033[0m")
    print("  \033[90m─────────────────────────────────────────\033[0m")
    print(f"  \033[90mRoot:     {ROOT}\033[0m")
    print(f"  \033[90mLog:      {LOG_FILE}\033[0m")
    print(f"  \033[90mPolling:  {POLL_INTERVAL}s\033[0m")
    print(f"  \033[90mStarted:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\033[0m")
    print("  \033[90m─────────────────────────────────────────\033[0m")
    print("  \033[90mWatching for changes... (Ctrl+C to stop)\033[0m")
    print()

    # Initial scan
    file_state = scan_tree()
    file_count = len(file_state)
    print(f"  \033[90m  Tracking {file_count} files across project\033[0m")
    print()

    while running:
        time.sleep(POLL_INTERVAL)
        new_state = scan_tree()
        diff_snapshots(file_state, new_state)
        file_state = new_state

    # Graceful shutdown
    print()
    print("  \033[90m  Watcher stopped.\033[0m")
    print()


if __name__ == "__main__":
    main()
