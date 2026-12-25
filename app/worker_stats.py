"""STREAMFORGE_MAIN_WORKER_STATS_V1435: per-Gunicorn-worker load counters.

Each Gunicorn worker keeps two in-process integers (in-flight requests, total
requests) bumped around every request by ``WorkerStatsMiddleware`` — two lock
operations per request, zero shared writes. A 2 s daemon loop writes this
worker's ~100-byte heartbeat into the shared stats dir (atomic replace),
scans the dir to refresh the cached aggregate, and tracks the peak concurrent
busy count in ``peak.json``. ``snapshot()`` serves the cached aggregate to
``/system-metrics.json``; dashboards never scan per request.

Design: docs/superpowers/specs/2026-12-26-workers-card-design.md
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any, Optional

# STREAMFORGE_MAIN_WORKER_STATS_V1435
STATS_DIR = Path(os.environ.get("STREAMFORGE_WORKER_STATS_DIR")
                 or "/var/lib/streamforge/worker-stats")
ALIVE_WINDOW_SECONDS = 10.0
CLEANUP_WINDOW_SECONDS = 60.0
TICK_SECONDS = 2.0
PEAK_FILENAME = "peak.json"

_lock = threading.Lock()
_active = 0
_total = 0
_aggregate: Optional[dict] = None
_stop = threading.Event()
_thread: Optional[threading.Thread] = None


def parse_pool_identity(argv) -> tuple:
    """Read --bind/--workers from a forked Gunicorn worker's argv.

    Returns (pool, expected); either may be None when unparsable, in which
    case the card shows alive-only counts for that pool.
    """
    pool = None
    expected = None
    args = list(argv or [])
    for i, arg in enumerate(args):
        if arg == "--bind" and i + 1 < len(args):
            pool = args[i + 1]
        elif str(arg).startswith("--bind="):
            pool = str(arg).split("=", 1)[1] or None
        elif arg == "--workers" and i + 1 < len(args):
            try:
                expected = int(args[i + 1])
            except (TypeError, ValueError):
                expected = None
        elif str(arg).startswith("--workers="):
            try:
                expected = int(str(arg).split("=", 1)[1])
            except (TypeError, ValueError):
                expected = None
    return pool, expected


def counters() -> tuple:
    with _lock:
        return _active, _total


def _atomic_write(path: Path, payload: dict) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    os.replace(tmp, path)


def _read_peak(stats_dir: Path) -> dict:
    try:
        raw = json.loads((stats_dir / PEAK_FILENAME).read_text(encoding="utf-8"))
        pools = {str(k): int(v) for k, v in dict(raw.get("pools") or {}).items()}
        return {"totals": int(raw.get("totals") or 0), "pools": pools}
    except Exception:
        return {"totals": 0, "pools": {}}


def aggregate(now: Optional[float] = None,
              stats_dir: Optional[Path] = None) -> dict:
    """Classify heartbeat files and refresh the peak high-water mark.

    alive = heartbeat within 10 s (busy = active > 0, idle = 0);
    stale = 10-60 s (worker died/restarting, counted separately);
    files >= 60 s are crash leftovers and get deleted. ``peak.json`` holds
    the maximum CONCURRENT fresh-busy workers seen since start (per pool and
    totals); a rare read-modify-write race may undercount by one sample —
    acceptable for an indicator.
    """
    now = time.time() if now is None else float(now)
    stats_dir = Path(stats_dir) if stats_dir is not None else STATS_DIR
    workers = []
    try:
        entries = list(stats_dir.glob("*.json"))
    except OSError:
        entries = []
    for path in entries:
        if path.name == PEAK_FILENAME:
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            updated_at = float(data.get("updated_at") or path.stat().st_mtime)
        except (OSError, ValueError):
            continue
        age = now - updated_at
        if age >= CLEANUP_WINDOW_SECONDS:
            try:
                path.unlink()
            except OSError:
                pass
            continue
        active = int(data.get("active") or 0)
        state = "stale" if age >= ALIVE_WINDOW_SECONDS else (
            "busy" if active > 0 else "idle")
        raw_expected = str(data.get("expected") if data.get("expected") is not None else "")
        workers.append({
            "pid": int(data.get("pid") or 0),
            "pool": str(data.get("pool") or ""),
            "expected": int(raw_expected) if raw_expected.isdigit() else None,
            "active": active,
            "total": int(data.get("total") or 0),
            "state": state,
        })

    pools_map = {}
    for w in workers:
        entry = pools_map.setdefault(w["pool"], {
            "pool": w["pool"], "expected": None,
            "alive": 0, "busy": 0, "idle": 0, "stale": 0,
        })
        if w["expected"] is not None:
            entry["expected"] = w["expected"]
        if w["state"] == "stale":
            entry["stale"] += 1
        else:
            entry["alive"] += 1
            entry[w["state"]] += 1
    pools = sorted(pools_map.values(), key=lambda item: item["pool"])
    totals = {
        "expected": sum(int(p["expected"] or 0) for p in pools),
        "alive": sum(p["alive"] for p in pools),
        "busy": sum(p["busy"] for p in pools),
        "idle": sum(p["idle"] for p in pools),
        "stale": sum(p["stale"] for p in pools),
    }

    peak = _read_peak(stats_dir)
    changed = False
    if totals["busy"] > peak["totals"]:
        peak["totals"] = totals["busy"]
        changed = True
    for p in pools:
        p["peak"] = int(peak["pools"].get(p["pool"], 0))
        if p["busy"] > p["peak"]:
            p["peak"] = p["busy"]
            peak["pools"][p["pool"]] = p["busy"]
            changed = True
    if changed:
        try:
            _atomic_write(stats_dir / PEAK_FILENAME, peak)
        except OSError:
            pass
    totals["peak_busy"] = int(peak["totals"])
    workers.sort(key=lambda w: (-w["active"], w["pid"]))
    return {"pools": pools, "totals": totals, "workers": workers,
            "captured_at": now}


def _self_payload(now: float, pool, expected) -> dict:
    active, total = counters()
    return {"pid": os.getpid(), "pool": pool or "", "expected": expected,
            "active": active, "total": total, "updated_at": round(now, 3)}


def _loop() -> None:
    global _aggregate
    pool, expected = parse_pool_identity(sys.argv)
    try:
        STATS_DIR.mkdir(parents=True, exist_ok=True)
    except OSError:
        # Unwritable stats dir (dev box, restricted install): disable
        # silently; dashboards render "starting…" instead of zeros.
        return
    own_path = STATS_DIR / f"{os.getpid()}.json"
    while not _stop.is_set():
        now = time.time()
        try:
            _atomic_write(own_path, _self_payload(now, pool, expected))
        except OSError:
            pass
        try:
            computed = aggregate(now=now, stats_dir=STATS_DIR)
        except Exception:
            computed = None
        if computed is not None:
            with _lock:
                _aggregate = computed
        _stop.wait(TICK_SECONDS)


def start() -> None:
    global _thread
    if _thread is not None and _thread.is_alive():
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, name="streamforge-worker-stats",
                               daemon=True)
    _thread.start()


def stop() -> None:
    _stop.set()


def snapshot() -> Optional[dict]:
    """Deep copy of the cached aggregate; None until the first tick."""
    with _lock:
        if _aggregate is None:
            return None
        return json.loads(json.dumps(_aggregate))


class WorkerStatsMiddleware:
    """STREAMFORGE_MAIN_WORKER_STATS_V1435: two integer ops per request."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        global _active, _total
        with _lock:
            _active += 1
            _total += 1
        try:
            await self.app(scope, receive, send)
        finally:
            with _lock:
                _active -= 1
