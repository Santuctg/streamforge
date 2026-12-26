#!/usr/bin/env python3
"""v14.35: Workers card contract — Node worker stats (RED first).

The Node Dashboard Workers card shows the node's Gunicorn pools (control +
public gateway) as busy/total with a per-pool line merged with the public
gateway ready state. The node copy of the worker-stats block lives inside
node_agent/app.py (the agent ships standalone), functions prefixed
``worker_stats_*``, constants ``WORKER_STATS_*``/``_ws_*``, class
``WorkerStatsMiddleware``. The block is extracted with ``ast`` and executed
against a stubbed namespace, so the real shipped code runs without importing
the whole agent module.
"""
from __future__ import annotations

import ast
import asyncio
import json
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / "node_agent" / "app.py"

failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))
        failures.append(name)


def extract_stats_block():
    tree = ast.parse(AGENT.read_text(encoding="utf-8"))
    nodes = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("worker_stats_"):
            nodes.append(node)
        elif isinstance(node, ast.ClassDef) and node.name == "WorkerStatsMiddleware":
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            names = {t.id for t in node.targets if isinstance(t, ast.Name)}
            if any(n.startswith("WORKER_STATS_") or n.startswith("_ws_") for n in names):
                nodes.append(node)
    if not nodes:
        return None
    module = ast.Module(body=nodes, type_ignores=[])
    ns = {"json": json, "os": __import__("os"), "sys": sys, "time": time,
          "threading": threading, "Path": Path, "Optional": Optional, "Any": Any}
    exec(compile(module, str(AGENT), "exec"), ns)
    return ns


def main():
    if not AGENT.is_file():
        print("FAIL: node_agent/app.py missing (RED)")
        raise SystemExit(1)
    source = AGENT.read_text(encoding="utf-8")

    # 1. wiring markers
    print("wiring markers")
    for marker in ("STREAMFORGE_NODE_WORKER_STATS_V1435",
                   "STREAMFORGE_NODE_WORKERS_STATUS_V1435",
                   "STREAMFORGE_NODE_WORKERS_CARD_V1435",
                   "STREAMFORGE_NODE_WORKERS_RENDER_V1435"):
        check(f"node_agent/app.py has {marker}", marker in source)
    check("middleware registered", "app.add_middleware(WorkerStatsMiddleware" in source)
    check("stats loop started in lifespan", "worker_stats_start()" in source)
    check("status.json serves workers", '"workers": worker_stats_snapshot()' in source)
    # The Node service runs as User=streamforge-node and cannot create
    # /var/lib/streamforge/... — a wrong default makes mkdir raise OSError,
    # the loop silently returns and status.json serves workers:null forever.
    check("stats dir default is the Node state dir",
          '"/var/lib/streamforge-node/worker-stats"' in source
          and 'or "/var/lib/streamforge/worker-stats"' not in source,
          "WORKER_STATS_DIR default must be /var/lib/streamforge-node/worker-stats")

    ns = extract_stats_block()
    if ns is None:
        check("worker_stats_* block extractable", False, "no matching nodes")
        raise SystemExit(f"{len(failures)} failure(s)")

    # 2. pool identity (same contract as Main)
    print("worker_stats_parse_pool")
    check("long --bind/--workers form",
          ns["worker_stats_parse_pool"](["gunicorn", "--bind", "127.0.0.1:8821",
                                         "--workers", "18", "node_agent.app:app"])
          == ("127.0.0.1:8821", 18))
    check("--bind=/--workers= form",
          ns["worker_stats_parse_pool"](["gunicorn", "--bind=127.0.0.1:8800",
                                         "--workers=1", "x:app"]) == ("127.0.0.1:8800", 1))
    check("no bind/workers -> (None, None)",
          ns["worker_stats_parse_pool"](["python", "app.py"]) == (None, None))

    # 3. aggregate classification + peak
    print("worker_stats_aggregate")
    now = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)

        def put(pid, active, age, pool="127.0.0.1:8821", expected=18):
            payload = {"pid": pid, "pool": pool, "expected": expected,
                       "active": active, "total": 50, "updated_at": now - age}
            (d / f"{pid}.json").write_text(json.dumps(payload), encoding="utf-8")

        put(201, 2, 0)
        put(202, 0, 1)
        put(203, 1, 30)
        put(204, 1, 90)
        agg = ns["worker_stats_aggregate"](now=now, stats_dir=d)
        states = {w["pid"]: w["state"] for w in agg["workers"]}
        check("fresh busy", states.get(201) == "busy", states)
        check("fresh idle", states.get(202) == "idle", states)
        check("stale", states.get(203) == "stale", states)
        check("expired removed + deleted",
              204 not in states and not (d / "204.json").exists(), states)
        t = agg["totals"]
        check("totals", t["alive"] == 2 and t["busy"] == 1 and t["idle"] == 1
              and t["stale"] == 1 and t["expected"] == 18, t)
        put(205, 1, 0)
        ns["worker_stats_aggregate"](now=now + 1, stats_dir=d)
        peak = json.loads((d / "peak.json").read_text(encoding="utf-8"))
        check("peak reaches 2", peak.get("totals") == 2, peak)

    # 4. middleware in-flight counter
    print("WorkerStatsMiddleware")

    async def scenario():
        seen = {}

        async def fake_send(message):
            return None

        async def inner(scope, receive, send):
            seen["during"] = ns["worker_stats_counters"]()
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b""})

        wrapped = ns["WorkerStatsMiddleware"](inner)
        await wrapped({"type": "http", "method": "GET", "path": "/"}, None, fake_send)
        seen["after"] = ns["worker_stats_counters"]()
        return seen

    seen = asyncio.run(scenario())
    check("active during request", seen["during"][0] == 1, seen)
    check("released after request", seen["after"] == (0, 1), seen)

    if failures:
        raise SystemExit(f"{len(failures)} failure(s)")
    print("PASS: v14.35 workers card (Node)")


if __name__ == "__main__":
    main()
