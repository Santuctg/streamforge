#!/usr/bin/env python3
"""v14.35: Workers card contract — Main worker stats (RED first).

The Overview Workers card shows per-Gunicorn-pool busy/idle/stale counts and
an expandable per-worker active-request table. Data source:
``app/worker_stats.py`` — an ASGI middleware keeps two in-process counters
(zero shared writes per request) and a 2 s loop writes one ~100-byte
heartbeat per worker into a shared stats dir; ``aggregate()`` classifies the
files (fresh-busy / fresh-idle / stale, 10 s alive window, 60 s cleanup) and
tracks the peak concurrent-busy high-water mark in ``peak.json``.

The module is imported directly from its file path so the test runs under
system Python 3.9 without importing the app package.
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "app" / "worker_stats.py"

failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))
        failures.append(name)


def main():
    if not MODULE_PATH.is_file():
        print(f"FAIL: {MODULE_PATH.relative_to(ROOT)} missing (RED)")
        raise SystemExit(1)
    spec = importlib.util.spec_from_file_location("sf_worker_stats", MODULE_PATH)
    ws = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ws)

    # 1. pool identity (a gunicorn worker is a fork of its master, so argv
    #    still carries --bind/--workers).
    print("parse_pool_identity")
    check("long --bind/--workers form",
          ws.parse_pool_identity(["gunicorn", "--bind", "127.0.0.1:8811",
                                  "--workers", "23", "app.main:app"]) == ("127.0.0.1:8811", 23))
    check("--bind=/--workers= form",
          ws.parse_pool_identity(["gunicorn", "--bind=127.0.0.1:8800",
                                  "--workers=1", "app.main:app"]) == ("127.0.0.1:8800", 1))
    check("no bind/workers -> (None, None)",
          ws.parse_pool_identity(["python", "app.py"]) == (None, None))
    check("non-numeric workers -> expected None",
          ws.parse_pool_identity(["gunicorn", "--bind", "127.0.0.1:8821",
                                  "--workers", "abc"])[1] is None)

    # 2. aggregate classification
    print("aggregate")
    now = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)

        def put(pid, active, age, pool="127.0.0.1:8811", expected=23):
            payload = {"pid": pid, "pool": pool, "expected": expected,
                       "active": active, "total": 100, "updated_at": now - age}
            (d / f"{pid}.json").write_text(json.dumps(payload), encoding="utf-8")

        put(101, 3, 0)    # fresh busy
        put(102, 0, 1)    # fresh idle
        put(103, 2, 30)   # stale (10-60 s)
        put(104, 1, 90)   # expired -> deleted, never counted
        (d / "peak.json").write_text(json.dumps({"totals": 0, "pools": {}}), encoding="utf-8")

        agg = ws.aggregate(now=now, stats_dir=d)
        states = {w["pid"]: w["state"] for w in agg["workers"]}
        check("fresh active>0 is busy", states.get(101) == "busy", states)
        check("fresh active==0 is idle", states.get(102) == "idle", states)
        check("30 s old is stale", states.get(103) == "stale", states)
        check("90 s old not listed", 104 not in states, states)
        check("expired file deleted", not (d / "104.json").exists())
        check("peak.json never a worker row", len(agg["workers"]) == 3, agg["workers"])

        t = agg["totals"]
        check("totals.alive", t["alive"] == 2, t)
        check("totals.busy", t["busy"] == 1, t)
        check("totals.idle", t["idle"] == 1, t)
        check("totals.stale", t["stale"] == 1, t)
        check("totals.expected from pool --workers", t["expected"] == 23, t)
        check("one pool entry", len(agg["pools"]) == 1, agg["pools"])
        p0 = agg["pools"][0]
        check("pool counts", p0["alive"] == 2 and p0["busy"] == 1
              and p0["idle"] == 1 and p0["stale"] == 1 and p0["expected"] == 23, p0)
        check("pool carries peak", "peak" in p0, p0)

        # peak = max CONCURRENT fresh-busy since start; survives a later drop
        put(105, 1, 0)
        agg2 = ws.aggregate(now=now + 1, stats_dir=d)
        peak1 = json.loads((d / "peak.json").read_text(encoding="utf-8"))
        check("peak rises to 2", peak1.get("totals") == 2, peak1)
        check("agg2 reports peak_busy 2", agg2["totals"]["peak_busy"] == 2, agg2["totals"])
        (d / "105.json").unlink()
        agg3 = ws.aggregate(now=now + 2, stats_dir=d)
        peak2 = json.loads((d / "peak.json").read_text(encoding="utf-8"))
        check("peak holds at 2 after drop", peak2.get("totals") == 2, peak2)
        check("current busy back to 1", agg3["totals"]["busy"] == 1, agg3["totals"])

    # 3. middleware in-flight counter
    print("middleware")

    async def scenario():
        seen = {}

        async def fake_send(message):
            return None

        async def inner(scope, receive, send):
            if scope.get("type") == "http":
                seen["during"] = ws.counters()
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b""})

        wrapped = ws.WorkerStatsMiddleware(inner)
        before = ws.counters()
        await wrapped({"type": "http", "method": "GET", "path": "/"}, None, fake_send)
        seen["after"] = ws.counters()
        await wrapped({"type": "lifespan"}, None, fake_send)
        seen["lifespan"] = ws.counters()
        return before, seen

    before, seen = asyncio.run(scenario())
    check("idle before request", before[0] == 0, before)
    check("active=1 during request", seen["during"][0] == 1, seen)
    check("active back to 0", seen["after"][0] == 0, seen)
    check("total counted once", seen["after"][1] == 1, seen)
    check("non-http scope not counted", seen["lifespan"] == (0, 1), seen)

    # 4. snapshot is None until the first background tick
    print("snapshot")
    check("no loop started -> snapshot() is None", ws.snapshot() is None)

    # 5. UI wiring markers
    print("UI markers")
    dash = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
    js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
    sm = (ROOT / "app" / "system_metrics.py").read_text(encoding="utf-8")
    main_py = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
    for marker in ("STREAMFORGE_MAIN_WORKERS_CARD_V1435", "data-workers-card",
                   "data-workers-summary", "data-workers-rows"):
        check(f"dashboard.html has {marker}", marker in dash)
    for marker in ("STREAMFORGE_MAIN_WORKERS_RENDER_V1435", "data-workers-rows"):
        check(f"app.js has {marker}", marker in js)
    check("system_metrics exposes workers key", '"workers"' in sm and "worker_stats" in sm)
    check("main.py imports WorkerStatsMiddleware",
          "from .worker_stats import WorkerStatsMiddleware" in main_py)
    check("main.py registers WorkerStatsMiddleware", "app.add_middleware(WorkerStatsMiddleware)" in main_py)
    check("main.py starts the stats loop", "worker_stats.start()" in main_py)

    if failures:
        raise SystemExit(f"{len(failures)} failure(s)")
    print("PASS: v14.35 workers card (Main)")


if __name__ == "__main__":
    main()
