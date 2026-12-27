#!/usr/bin/env python3
"""v14.36: worker-history contracts — Main sampler, row schema and endpoint (RED first).

The System metrics page gains a Workers chart fed by an Approach-A history
file: a compact sampler appends {"time", "workers"} rows to
/var/lib/streamforge/worker-history.jsonl on the existing metrics sample
interval and retention settings, and GET /workers-history.json serves
span-clamped windows with the same response shape as /metrics-history.json.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import time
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
    "workers": [{"pid": 1}], "captured_at": 123.0}

EXPECTED_TOTALS = {"expected": 18, "alive": 19, "busy": 3, "idle": 16,
                   "stale": 0, "peak_busy": 5}


def main():
    mh = load_module()

    # --- 1. worker_history_row schema -------------------------------------
    builder = getattr(mh, "worker_history_row", None)
    check("worker_history_row exists", callable(builder),
          "app/metrics_history.py has no worker_history_row")
    if callable(builder):
        row = builder(SNAP)
        check("totals passthrough", row.get("totals") == EXPECTED_TOTALS,
              row.get("totals"))
        check("pools sorted by pool",
              [p.get("pool") for p in row.get("pools", [])] ==
              ["127.0.0.1:8810", "127.0.0.1:8821"], row.get("pools"))
        if row.get("pools"):
            check("pool keys", set(row["pools"][0]) ==
                  {"pool", "expected", "alive", "busy", "idle"},
                  set(row["pools"][0]))
            check("expected None -> 0", row["pools"][0].get("expected") == 0,
                  row["pools"][0])
        check("no per-worker list", "workers" not in row)
        check("no captured_at", "captured_at" not in row)
        check("row keys", set(row) == {"totals", "pools", "rows"}, set(row))
        empty = builder({})
        check("empty snapshot totals zero",
              bool(empty.get("totals")) and
              all(v == 0 for v in empty["totals"].values()), empty)
        check("empty snapshot pools empty", empty.get("pools") == [], empty)

    # --- 2. WorkerHistory.sample_once --------------------------------------
    cls = getattr(mh, "WorkerHistory", None)
    check("WorkerHistory exists", cls is not None,
          "app/metrics_history.py has no WorkerHistory class")
    if cls is not None:
        with tempfile.TemporaryDirectory(prefix="sf-v1436-main-") as tmp:
            path = Path(tmp) / "worker-history.jsonl"
            wh = cls(path, lambda: SNAP, lambda: 30, lambda: 60)
            result = wh.sample_once()
            check("sample_once True", result is True, result)
            lines = (path.read_text(encoding="utf-8").splitlines()
                     if path.exists() else [])
            check("exactly one line written", len(lines) == 1, lines)
            if lines:
                row = json.loads(lines[0])
                check("row keys time+workers", set(row) == {"time", "workers"},
                      set(row))
                check("row busy", row["workers"]["totals"]["busy"] == 3, row)

        with tempfile.TemporaryDirectory(prefix="sf-v1436-none-") as tmp:
            path = Path(tmp) / "worker-history.jsonl"
            wh = cls(path, lambda: None, lambda: 30, lambda: 60)
            result = wh.sample_once()
            check("sample_once False when snapshot None", result is False,
                  result)
            check("no row written when snapshot None",
                  not path.exists() or path.read_text(encoding="utf-8") == "",
                  path.read_text(encoding="utf-8") if path.exists() else "")

        # prune: 40-day-old row dropped, fresh kept
        with tempfile.TemporaryDirectory(prefix="sf-v1436-prune-") as tmp:
            path = Path(tmp) / "worker-history.jsonl"
            now = int(time.time())
            old = {"time": now - 40 * 86400, "workers": {"totals": {}, "pools": []}}
            fresh = {"time": now, "workers": {"totals": {}, "pools": []}}
            path.write_text(json.dumps(old) + "\n" + json.dumps(fresh) + "\n",
                            encoding="utf-8")
            wh = cls(path, lambda: None, lambda: 30, lambda: 60)
            wh.prune()
            rows = [json.loads(line) for line in
                    path.read_text(encoding="utf-8").splitlines() if line]
            check("prune keeps only fresh rows",
                  len(rows) == 1 and rows[0]["time"] == fresh["time"], rows)

        # read_since window
        with tempfile.TemporaryDirectory(prefix="sf-v1436-since-") as tmp:
            path = Path(tmp) / "worker-history.jsonl"
            now = int(time.time())
            rows = [{"time": now - 100}, {"time": now - 50}, {"time": now}]
            path.write_text("".join(json.dumps(r) + "\n" for r in rows),
                            encoding="utf-8")
            wh = cls(path, lambda: None, lambda: 30, lambda: 60)
            got = wh.read_since(now - 60)
            check("read_since window", len(got) == 2, got)

    # --- 3. app/main.py source contracts -----------------------------------
    main_src = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
    route = '@app.get("/workers-history.json"'
    check("route decorator", route in main_src)
    idx = main_src.find(route)
    if idx >= 0:
        block = "\n".join(main_src[idx:].splitlines()[:15])
        for token in (
            'permission_required("system_metrics.view")',
            "current_admin",
            "METRICS_DEFAULT_SPAN_HOURS_KEY",
            "cutoff = int(time.time()) - selected_hours * 3600",
            "worker_history.read_since",
        ):
            check(f"endpoint block: {token}", token in block, block)
    check("lifespan start", "worker_history.start()" in main_src)
    check("lifespan stop", "worker_history.stop()" in main_src)
    check("settings-save prune", "worker_history.prune()" in main_src)
    check("history file path",
          'Path("/var/lib/streamforge/worker-history.jsonl")' in main_src)
    check("WorkerHistory import", "WorkerHistory" in main_src)
    check("snapshot source", "worker_stats.snapshot" in main_src)
    check("marker", "STREAMFORGE_MAIN_WORKER_HISTORY_V1436" in main_src)

    if failures:
        print(f"FAIL: v14.36 worker history (Main) — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.36 worker history (Main)")


if __name__ == "__main__":
    main()
