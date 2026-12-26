#!/usr/bin/env python3
"""v14.36: worker-history contracts — Node sampler, row parity and endpoint (RED first).

The Node copy of the Approach-A history lives inside node_agent/app.py (the
agent ships standalone): functions prefixed ``_node_worker_history``,
constant ``WORKER_HISTORY_FILE``, flag ``_worker_history_warned``. The block
is extracted with ``ast`` and executed against a stubbed namespace, so the
real shipped code runs without importing the whole agent module. Row output
must stay byte-identical to Main's ``worker_history_row``.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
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


def load_main_builder():
    spec = importlib.util.spec_from_file_location(
        "sf_metrics_history", ROOT / "app" / "metrics_history.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeManager:
    def __init__(self):
        self.log_calls = []

    def log(self, message, **kw):
        self.log_calls.append((message, kw))


SNAP = {"pools": [
    {"pool": "127.0.0.1:8821", "expected": 18, "alive": 18, "busy": 2,
     "idle": 16, "stale": 0, "peak": 5},
    {"pool": "127.0.0.1:8810", "expected": None, "alive": 1, "busy": 1,
     "idle": 0, "stale": 0, "peak": 1}],
    "totals": {"expected": 18, "alive": 19, "busy": 3, "idle": 16,
               "stale": 0, "peak_busy": 5},
    "workers": [{"pid": 1}], "captured_at": 123.0}


def extract_block(snapshot_holder):
    tree = ast.parse(AGENT.read_text(encoding="utf-8"))
    nodes = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and \
                node.name.startswith("_node_worker_history"):
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            names = {t.id for t in node.targets if isinstance(t, ast.Name)}
            if any(n in ("WORKER_HISTORY_FILE", "_worker_history_warned") for n in names):
                nodes.append(node)
    if not nodes:
        return None
    module = ast.Module(body=nodes, type_ignores=[])
    ns = {"json": json, "os": os, "sys": sys, "time": time,
          "threading": threading, "Path": Path, "Optional": Optional, "Any": Any,
          "worker_stats_snapshot": lambda: snapshot_holder["value"],
          "_node_operations_settings": lambda: {"metrics_sample_interval_seconds": 60,
                                                "metrics_retention_days": 30},
          "manager": FakeManager()}
    exec(compile(module, str(AGENT), "exec"), ns)
    return ns


def main():
    source = AGENT.read_text(encoding="utf-8")
    holder = {"value": SNAP}
    ns = extract_block(holder)
    check("worker-history block extracted", ns is not None,
          "no _node_worker_history* functions / WORKER_HISTORY_FILE assign")

    # --- 1. file path contract (v14.35 stats-dir bug class) ----------------
    if ns is not None:
        default_path = str(ns.get("WORKER_HISTORY_FILE", ""))
        check("default path is the Node state root",
              default_path.endswith("/var/lib/streamforge-node/worker-history.jsonl"),
              default_path)
        check("env override name present",
              "STREAMFORGE_NODE_WORKER_HISTORY_FILE" in source)

        # --- 2. row parity with Main ---------------------------------------
        main_mh = load_main_builder()
        row_fn = ns.get("_node_worker_history_row")
        check("_node_worker_history_row exists", callable(row_fn))
        if callable(row_fn):
            check("row parity with Main",
                  row_fn(SNAP) == main_mh.worker_history_row(SNAP),
                  row_fn(SNAP))

        # --- 3. sample writes one valid line / None snapshot writes none ----
        sample = ns.get("_node_worker_history_sample")
        check("_node_worker_history_sample exists", callable(sample))
        if callable(sample):
            with tempfile.TemporaryDirectory(prefix="sf-v1436-node-") as tmp:
                ns["WORKER_HISTORY_FILE"] = Path(tmp) / "worker-history.jsonl"
                holder["value"] = SNAP
                result = sample()
                check("sample True", result is True, result)
                path = ns["WORKER_HISTORY_FILE"]
                lines = (path.read_text(encoding="utf-8").splitlines()
                         if path.exists() else [])
                check("exactly one line", len(lines) == 1, lines)
                if lines:
                    row = json.loads(lines[0])
                    check("row keys time+workers", set(row) == {"time", "workers"},
                          set(row))
                    check("row busy", row["workers"]["totals"]["busy"] == 3, row)
                holder["value"] = None
                result = sample()
                check("sample False when snapshot None", result is False, result)
                check("no extra line when snapshot None",
                      len(ns["WORKER_HISTORY_FILE"].read_text(
                          encoding="utf-8").splitlines()) == 1)

        # --- 4. prune -------------------------------------------------------
        prune = ns.get("_node_worker_history_prune")
        check("_node_worker_history_prune exists", callable(prune))
        if callable(prune):
            with tempfile.TemporaryDirectory(prefix="sf-v1436-np-") as tmp:
                ns["WORKER_HISTORY_FILE"] = Path(tmp) / "worker-history.jsonl"
                now = int(time.time())
                old = {"time": now - 40 * 86400, "workers": {"totals": {}, "pools": []}}
                fresh = {"time": now, "workers": {"totals": {}, "pools": []}}
                ns["WORKER_HISTORY_FILE"].write_text(
                    json.dumps(old) + "\n" + json.dumps(fresh) + "\n",
                    encoding="utf-8")
                prune()
                rows = [json.loads(line) for line in ns["WORKER_HISTORY_FILE"]
                        .read_text(encoding="utf-8").splitlines() if line]
                check("prune keeps only fresh rows",
                      len(rows) == 1 and rows[0]["time"] == fresh["time"], rows)

        # --- 5. warn-once on write failure ---------------------------------
        if callable(sample):
            with tempfile.TemporaryDirectory(prefix="sf-v1436-warn-") as tmp:
                holder["value"] = SNAP
                ns["WORKER_HISTORY_FILE"] = Path(tmp)  # directory: append -> OSError
                ns["_worker_history_warned"] = False
                manager = ns["manager"]
                manager.log_calls.clear()
                result = sample()
                check("sample False on write failure", result is False, result)
                check("warning logged once", len(manager.log_calls) == 1,
                      manager.log_calls)
                result = sample()
                check("second failure does not re-log",
                      result is False and len(manager.log_calls) == 1,
                      manager.log_calls)

        # --- 6. loop wires sample + prune + settings ------------------------
        loop = None
        tree = ast.parse(source)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == "_node_worker_history_loop":
                loop = node
        check("_node_worker_history_loop exists", loop is not None)
        if loop is not None:
            called = {n.func.id for n in ast.walk(loop)
                      if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            check("loop calls sample", "_node_worker_history_sample" in called, called)
            check("loop calls prune", "_node_worker_history_prune" in called, called)
            check("loop reads settings", "_node_operations_settings" in called, called)

    # --- 7. endpoint + thread source contracts -----------------------------
    check("route decorator", '@app.get("/panel/workers-history.json")' in source)
    idx = source.find('@app.get("/panel/workers-history.json")')
    if idx >= 0:
        block = "\n".join(source[idx:].splitlines()[:15])
        check("panel permission", 'require_node_panel_user(request, "channels.view")' in block,
              block)
        check("rows source", "_node_worker_history_rows" in block, block)
    check("thread start", "target=_node_worker_history_loop" in source)
    check("marker", "STREAMFORGE_NODE_WORKER_HISTORY_V1436" in source)

    if failures:
        print(f"FAIL: v14.36 worker history (Node) — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.36 worker history (Node)")


if __name__ == "__main__":
    main()
