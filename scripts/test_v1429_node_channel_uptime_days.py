#!/usr/bin/env python3
"""v14.29: Node panel Channels-page uptime refresh must show days.

Field report (2026-12-19): a channel up ~90 hours showed "90h 7m" with no
day part. Root cause: the Channels manage page status refresh
(setInterval refreshStatus, 3s) formats [data-channel-uptime] with its own
inline IIFE that stops at hours (`let h=Math.floor(m/60); return h+'h ...'`),
unlike the dashboard's formatDuration and the Python _human_duration, which
both divide by 86400. The server-rendered first paint shows "3d 18h 7m 0s"
but the first AJAX tick overwrites it with "90h 7m".

Fix contract: the refresh IIFE is day-aware (>=24h renders "Xd Yh Zm") while
keeping the existing sub-day formats ("45s", "59m 30s", "2h 5m") unchanged.

The test extracts the real shipped IIFE from node_agent/app.py and executes
it with node (available on this machine) against fixture uptimes, so the
shipped JavaScript itself is what is verified.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f" ok {name}")
    else:
        failures.append(f"{name}{(' :: ' + detail) if detail else ''}")
        print(f" FAIL {name}{(' :: ' + detail) if detail else ''}")


# --- source contracts -------------------------------------------------------
check("v14.29 marker is present", "STREAMFORGE_NODE_CHANNEL_UPTIME_DAYS_V1429" in source)
check(
    "refresh IIFE gained a day branch (>=24h renders days)",
    "if(h>=24)return Math.floor(h/24)+'d '" in source,
)
check(
    "server-side _human_duration still day-aware",
    "divmod(seconds, 86400)" in source,
)
check(
    "dashboard formatDuration still day-aware",
    "const d=Math.floor(s/86400)" in source,
)

# --- extract the shipped refresh IIFE ---------------------------------------
start_marker = "put(row,'[data-channel-uptime]',(()=>{"
start = source.find(start_marker)
check("refresh uptime assignment found", start != -1)
segment = ""
if start != -1:
    end = source.find("})());", start)
    check("refresh uptime assignment ends", end != -1)
    if end != -1:
        segment = source[start : end + len("})());")]

check("refresh segment extracted", bool(segment))

# --- run the real shipped JavaScript with node ------------------------------
node_bin = shutil.which("node")


def run_case(status: str, item: dict) -> str | None:
    if not node_bin or not segment:
        return None
    harness = (
        "let captured=null;\n"
        "const put=(row,selector,value)=>{captured=String(value);};\n"
        "const row=null;\n"
        f"const status={json.dumps(status)};\n"
        f"const item={json.dumps(item)};\n"
        f"{segment}\n"
        "process.stdout.write(String(captured));\n"
    )
    proc = subprocess.run(
        [node_bin, "-e", harness],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        print(f" node error: {proc.stderr.strip()}")
        return None
    return proc.stdout


if not node_bin:
    check("node runtime available", False, "node binary not found; cannot execute shipped JS")

if node_bin and segment:
    cases: list[tuple[str, str, dict, str]] = [
        # name, status, item, expected
        ("90h 7m shows days", "running", {"uptime_seconds": 90 * 3600 + 7 * 60}, "3d 18h 7m"),
        ("exactly 24h shows 1d", "running", {"uptime_seconds": 86400}, "1d 0h 0m"),
        ("2h 5m unchanged", "running", {"uptime_seconds": 2 * 3600 + 5 * 60}, "2h 5m"),
        ("59m 30s unchanged", "running", {"uptime_seconds": 59 * 60 + 30}, "59m 30s"),
        ("45s unchanged", "running", {"uptime_seconds": 45}, "45s"),
        ("zero is 0s", "down", {"uptime_seconds": 0}, "0s"),
        (
            "waiting uses waiting_seconds with days",
            "waiting",
            {"waiting_seconds": 50 * 3600 + 3 * 60},
            "2d 2h 3m",
        ),
    ]
    for name, status, item, expected in cases:
        got = run_case(status, item)
        check(name, got == expected, f"expected {expected!r}, got {got!r}")

if failures:
    print(f"FAIL: v14.29 Node channel uptime days ({len(failures)} problem(s))")
    for item in failures:
        print(f" - {item}")
    raise SystemExit(1)
print("PASS: v14.29 Node Channels-page uptime refresh renders day part after 24h")
