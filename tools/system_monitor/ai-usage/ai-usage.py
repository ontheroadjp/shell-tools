#!/usr/bin/env python3
"""Show Claude, Codex and agy usage limits and local reset times."""
from __future__ import annotations

import json
import os
import re
import select
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

TIMEOUT = 15
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
REQUESTS = (
    {"id": 1, "method": "initialize",
     "params": {"clientInfo": {"name": "ai-usage", "version": "1"}}},
    {"method": "initialized"},
    {"id": 2, "method": "account/rateLimits/read"},
)
COMMANDS = {
    "Claude": ["claude", "-p", "/usage", "--output-format", "json", "--no-session-persistence"],
    "Codex": ["codex", "app-server"],
    "agy": ["agy", "usage", "--json"],
}


@dataclass(frozen=True)
class Usage:
    service: str
    group: str | None
    window: str
    used: float
    reset: datetime | None


def number(value: object, maximum: float = 100) -> float:
    if type(value) not in (int, float) or not 0 <= value <= maximum:
        raise ValueError
    return float(value)


def claude_date(text: str, now: datetime) -> datetime:
    match = re.fullmatch(
        r"([A-Z][a-z]{2}) (\d{1,2}), (?:(\d{4}), )?(\d{1,2})(?::(\d\d))?(am|pm) \(([^()]+)\)",
        text.strip(),
    )
    if not match:
        raise ValueError
    month, day, year, hour, minute, period, zone = match.groups()
    if not 1 <= int(hour) <= 12:
        raise ValueError
    local = now.astimezone(ZoneInfo(zone))
    hours = int(hour) % 12 + (12 if period == "pm" else 0)
    # Cached usage can show a just-passed reset, even across New Year.
    resets = []
    for candidate in ([int(year)] if year else [local.year - 1, local.year, local.year + 1]):
        try:
            reset = datetime(candidate, MONTHS.index(month) + 1, int(day),
                             hours, int(minute or 0), tzinfo=local.tzinfo)
        except ValueError:
            continue  # February 29 only exists in leap years.
        resets.append(reset)
    return min(resets, key=lambda reset: abs(reset - now))


def claude(data: dict) -> list[Usage]:
    rows = []
    now = datetime.now(timezone.utc)
    for line in data["result"].splitlines():
        match = re.match(r"Current (session|week \(([^()]+)\)): (.*)", line.strip())
        if not match:
            continue
        _, model, details = match.groups()
        amount = re.match(r"(\d+(?:\.\d+)?)% used\b", details)
        if not amount or (model and not model.isprintable()):
            raise ValueError
        window = "5h" if not model else "Weekly"
        if model and model != "all models":
            window += f" ({model})"
        _, marker, date = details.partition("resets")
        rows.append(Usage("Claude", None, window, number(float(amount[1])),
                          claude_date(date, now) if marker else None))
    return rows


def codex(data: dict) -> list[Usage]:
    limits = data["result"]["rateLimits"]
    rows = []
    for key in ("primary", "secondary"):
        item = limits[key]
        if item is None:
            continue
        minutes = item["windowDurationMins"]
        if type(minutes) is not int or minutes <= 0:
            raise ValueError
        window = f"{minutes / 1440:g}d" if minutes % 1440 == 0 else f"{minutes / 60:g}h"
        stamp = item.get("resetsAt")
        if stamp is not None and type(stamp) is not int:
            raise ValueError
        reset = datetime.fromtimestamp(stamp, timezone.utc) if stamp is not None else None
        rows.append(Usage("Codex", None, "Weekly" if minutes == 10080 else window,
                          number(item["usedPercent"]), reset))
    return rows


def agy(data: dict) -> list[Usage]:
    rows = []
    for group in data["command"]["data"]["groups"]:
        name = group["name"]
        if not name or not name.isprintable() or not group["buckets"]:
            raise ValueError
        for bucket in group["buckets"]:
            window = {"weekly": "Weekly", "5h": "5h"}[bucket["window"]]
            used = (1 - number(bucket["remaining_fraction"], 1)) * 100
            date = bucket.get("reset_time")
            reset = datetime.fromisoformat(date.replace("Z", "+00:00")) if date is not None else None
            if reset and not reset.tzinfo:
                raise ValueError
            rows.append(Usage("agy", name, window, used, reset))
    return rows


def read_response(process: subprocess.Popen[bytes], deadline: float) -> dict:
    assert process.stdout
    # Codex needs stdin open until id 2, so communicate() would close it too early.
    if process.stdin:
        for request in REQUESTS:
            process.stdin.write(json.dumps(request).encode() + b"\n")
        process.stdin.flush()
    buffer = bytearray()
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not select.select([process.stdout], [], [], remaining)[0]:
            raise TimeoutError
        chunk = os.read(process.stdout.fileno(), 65536)
        if not chunk:
            if process.wait(timeout=max(0, deadline - time.monotonic())) or process.stdin:
                raise RuntimeError
            return json.loads(buffer)
        buffer.extend(chunk)
        if process.stdin:
            while b"\n" in buffer:
                line, _, buffer = buffer.partition(b"\n")
                message = json.loads(line)
                if message.get("id") == 2:
                    if "error" in message:
                        raise RuntimeError
                    return message


def fetch(service: str) -> list[Usage] | str:
    deadline = time.monotonic() + TIMEOUT
    try:
        with subprocess.Popen(
            COMMANDS[service], start_new_session=True,
            stdin=subprocess.PIPE if service == "Codex" else subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ) as process:
            try:
                data = read_response(process, deadline)
            finally:
                # Include helpers that may still hold a pipe open after the CLI exits.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass  # The process group has already exited.
        rows = {"Claude": claude, "Codex": codex, "agy": agy}[service](data)
        return rows or "Invalid response"
    except FileNotFoundError:
        return "Not installed"
    except (TimeoutError, subprocess.TimeoutExpired):
        return "Timeout"
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError, RecursionError):
        return "Invalid response"
    except (OSError, RuntimeError):
        return "Request failed"


def main() -> int:
    if sys.argv[1:]:
        help_requested = sys.argv[1:] == ["--help"]
        print("Usage: ai-usage [--help]", file=sys.stdout if help_requested else sys.stderr)
        if help_requested:
            print(__doc__)
        return 0 if help_requested else 2

    table = [("Service", "Window", "Used", f"Resets ({datetime.now().astimezone():%Z})")]
    status = 0
    with ThreadPoolExecutor(max_workers=len(COMMANDS)) as pool:
        for service, result in zip(COMMANDS, pool.map(fetch, COMMANDS)):
            if isinstance(result, str):
                table.append((service, "-", "-", result))
                status = 1
                continue
            for row in result:
                label = f"{service} ({row.group})" if row.group else row.service
                date = row.reset.astimezone().strftime("%Y-%m-%d %H:%M") if row.reset else "-"
                table.append((label, row.window, f"{row.used:.1f}%", date))
    a, b, c, _ = (max(map(len, column)) for column in zip(*table))
    for label, window, used, date in table:
        print(f"{label:<{a}}  {window:<{b}}  {used:>{c}}  {date}")
    return status


if __name__ == "__main__":
    sys.exit(main())
