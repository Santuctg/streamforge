#!/usr/bin/env python3
"""v14.37: Node worker history rows mirror Main's per-PID triples (RED first).

The Node copy of the row builder lives inside node_agent/app.py (the agent
ships standalone): `_node_worker_history_row` is extracted with `ast` and
executed against a stubbed namespace, so the real shipped code runs without
importing the whole agent module. Row output must stay byte-identical to
Main's `worker_history_row` (v14.36 parity convention).
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import subprocess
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
    "workers": [
        {"pid": 4242, "pool": "127.0.0.1:8810", "expected": True,
         "active": 3, "total": 4, "state": "busy"},
        {"pid": 4243, "pool": "127.0.0.1:8821", "expected": True,
         "active": 0, "total": 0, "state": "stale"},
        {"pid": 4244, "pool": "127.0.0.1:8821", "expected": True,
         "active": 1, "total": 2, "state": "idle"}],
    "captured_at": 123.0}

EXPECTED_ROWS = [[4242, 0, 3], [4244, 1, 1]]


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
    check("node rows marker",
          "STREAMFORGE_NODE_WORKER_PID_CHARTS_V1437" in source,
          "node_agent/app.py lacks the v14.37 node per-PID rows marker")

    holder = {"value": SNAP}
    ns = extract_block(holder)
    check("worker-history block extracted", ns is not None,
          "no _node_worker_history* functions / WORKER_HISTORY_FILE assign")
    if ns is not None:
        main_mh = load_main_builder()
        row_fn = ns.get("_node_worker_history_row")
        check("_node_worker_history_row exists", callable(row_fn))
        if callable(row_fn):
            check("rows exact", row_fn(SNAP).get("rows") == EXPECTED_ROWS,
                  row_fn(SNAP).get("rows"))
            check("row parity with Main",
                  row_fn(SNAP) == main_mh.worker_history_row(SNAP),
                  row_fn(SNAP))
            check("stale pid omitted",
                  all(r[0] != 4243 for r in row_fn(SNAP).get("rows") or []),
                  row_fn(SNAP).get("rows"))
            empty = row_fn({})
            check("empty snapshot rows", empty.get("rows") == [], empty)

        sample = ns.get("_node_worker_history_sample")
        check("_node_worker_history_sample exists", callable(sample))
        if callable(sample):
            with tempfile.TemporaryDirectory(prefix="sf-v1437-node-") as tmp:
                ns["WORKER_HISTORY_FILE"] = Path(tmp) / "worker-history.jsonl"
                holder["value"] = SNAP
                check("sample True", sample() is True, "sample")
                lines = ns["WORKER_HISTORY_FILE"].read_text(
                    encoding="utf-8").splitlines()
                check("exactly one line", len(lines) == 1, lines)
                if lines:
                    written = json.loads(lines[0])
                    check("written row keys", set(written) == {"time", "workers"},
                          set(written))
                    check("written rows",
                          written["workers"].get("rows") == EXPECTED_ROWS,
                          written)

    proc = subprocess.run([sys.executable, "-m", "py_compile",
                           "node_agent/app.py"],
                          cwd=ROOT, capture_output=True, text=True)
    check("py_compile node_agent/app.py", proc.returncode == 0,
          (proc.stderr or proc.stdout)[-400:])

    if failures:
        print(f"FAIL: v14.37 worker rows (Node) — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.37 worker rows (Node)")


if __name__ == "__main__":
    main()
