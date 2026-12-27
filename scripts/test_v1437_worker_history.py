#!/usr/bin/env python3
"""v14.37: Main worker history rows gain per-PID triples (RED first).

v14.36 rows carry totals + per-pool counts; v14.37 adds an additive
"rows": [[pid, pool_index, active], ...] field (presence = alive, stale
workers omitted) so the dashboard can draw one active-request mini-chart
per gunicorn PID (design:
docs/superpowers/specs/2026-12-27-workers-fullwidth-pid-charts-design.md).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))
        failures.append(name)


def load_module():
    spec = importlib.util.spec_from_file_location(
        "sf_metrics_history", ROOT / "app" / "metrics_history.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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

EXPECTED_TOTALS = {"expected": 18, "alive": 19, "busy": 3, "idle": 16,
                   "stale": 0, "peak_busy": 5}
# sorted pools: index 0 = :8810, index 1 = :8821; stale 4243 omitted.
EXPECTED_ROWS = [[4242, 0, 3], [4244, 1, 1]]


def main():
    src = (ROOT / "app" / "metrics_history.py").read_text(encoding="utf-8")
    check("main rows marker",
          "STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437" in src,
          "app/metrics_history.py lacks the v14.37 per-PID rows marker")

    mh = load_module()
    builder = getattr(mh, "worker_history_row", None)
    check("worker_history_row exists", callable(builder),
          "app/metrics_history.py has no worker_history_row")
    if callable(builder):
        row = builder(SNAP)
        check("row keys", set(row) == {"totals", "pools", "rows"}, set(row))
        check("rows exact", row.get("rows") == EXPECTED_ROWS, row.get("rows"))
        check("rows int triples",
              all(len(r) == 3 and all(isinstance(v, int) for v in r)
                  for r in row.get("rows") or []), row.get("rows"))
        check("stale pid omitted",
              all(r[0] != 4243 for r in row.get("rows") or []),
              row.get("rows"))
        check("pool_index points into sorted pools",
              all(0 <= r[1] < len(row["pools"]) for r in row["rows"]) and
              [row["pools"][r[1]]["pool"] for r in row["rows"]] ==
              ["127.0.0.1:8810", "127.0.0.1:8821"], row["pools"])
        check("totals unchanged", row.get("totals") == EXPECTED_TOTALS,
              row.get("totals"))
        check("pools sorted by pool",
              [p.get("pool") for p in row.get("pools", [])] ==
              ["127.0.0.1:8810", "127.0.0.1:8821"], row.get("pools"))
        check("no captured_at", "captured_at" not in row)
        check("no workers key in output", "workers" not in row)
        empty = builder({})
        check("empty snapshot rows", empty.get("rows") == [], empty)
        no_workers = builder({"totals": {}, "pools": []})
        check("snapshot without workers key -> rows []",
              no_workers.get("rows") == [], no_workers)

    cls = getattr(mh, "WorkerHistory", None)
    check("WorkerHistory exists", cls is not None,
          "app/metrics_history.py has no WorkerHistory class")
    if cls is not None:
        with tempfile.TemporaryDirectory(prefix="sf-v1437-main-") as tmp:
            path = Path(tmp) / "worker-history.jsonl"
            wh = cls(path, lambda: SNAP, lambda: 30, lambda: 60)
            check("sample_once True", wh.sample_once() is True, "sample_once")
            lines = path.read_text(encoding="utf-8").splitlines()
            check("exactly one line written", len(lines) == 1, lines)
            if lines:
                written = json.loads(lines[0])
                check("written row keys", set(written) == {"time", "workers"},
                      set(written))
                check("written rows",
                      written["workers"].get("rows") == EXPECTED_ROWS,
                      written)

    # Carried v14.36 endpoint contract: route still served, unchanged.
    main_src = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
    check("route still served", '@app.get("/workers-history.json"' in main_src)

    if failures:
        print(f"FAIL: v14.37 worker rows (Main) — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.37 worker rows (Main)")


if __name__ == "__main__":
    main()
