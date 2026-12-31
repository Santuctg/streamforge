#!/usr/bin/env python3
"""v14.41: node Client-log fold must stay behavior-identical and stop being quadratic.

Operator report (2026-12-30): opening the Node panel Client log takes a very
long time. Root cause: `_node_fold_playback_session_rows` runs on every Client
log page load AND every /api/v1/logs query (Main's remote-node log fetch) over
the full ring buffer (NODE_EVENT_LOG_MAX = 100000 rows) with two quadratic
steps:

  1. `visible = [x for x in copied if x not in playback_rows]` — O(V^2)
     full-dict equality (details strings up to 8000 chars compared);
  2. the playback x candidate binding loop — O(P*V) with json.loads + three
     regexes per pair, recomputed for every pair (no memoization).

Measured on this machine (current code): 1k rows 1.1s, 2k 4.2s, 5k 26.6s,
10k 108.4s — a busy node reaches minutes.

Contract (STREAMFORGE_NODE_CLIENT_LOG_FOLD_FAST_V1441):
  * identical fold output — the characterization fixtures below pin the
    current behavior exactly (binding, SID collapse, unpaired/failed
    passthrough, newest-first order);
  * 10000 synthetic client rows fold in under 5 seconds (currently ~108s).
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "node_agent"))

import app  # noqa: E402

failures: list[str] = []

T0 = "2026-12-30T10:00:00+00:00"
T1 = "2026-12-30T10:05:00+00:00"
T2 = "2026-12-30T10:10:00+00:00"
T_OLD = "2026-12-28T10:00:00+00:00"
E_T2 = "1798625400.000000"
E_OLD = "1798452000.000000"


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))
        failures.append(name)


def row(scope, message, details, time_value, level="info", user=""):
    return {"time": time_value, "scope": scope, "level": level, "channel": "",
            "user": user, "message": message, "details": details}


def fold(rows):
    return app._node_fold_playback_session_rows([dict(item) for item in rows])


# --------------------------------------------------------------------------
# Characterization: these fixtures were generated from the CURRENT code and
# pin its exact output. The performance refactor must keep them byte-identical.
# --------------------------------------------------------------------------
def fixture_bind_preferred():
    playback = row("client", "playback session started",
                   f"user=alice; ip=1.1.1.1; client=VLC; channel=ch1; "
                   f"session_id=fp-A1; session_started_epoch={E_T2}", T2)
    catalogue = row("client", "catalogue served",
                    "user=alice; ip=1.1.1.1; client=VLC", T0, user="alice")
    login = row("client", "xtream client login",
                "user=alice; ip=1.1.1.1; client=VLC; session_id=fp-A1",
                T1, user="alice")
    health = row("system", "health ok", "", T0)
    expected_login = dict(login)
    expected_login.update({
        "_duration_session_id": "fp-A1",
        "_duration_generation_first_epoch": 1798625400.0,
        "_duration_attach_distance": 300.0,
    })
    return [playback, catalogue, login, health], \
        [expected_login, catalogue, health]


def fixture_unpaired_and_failed():
    playback = row("client", "playback session started",
                   f"user=bob; ip=2.2.2.2; client=Smarters; channel=ch2; "
                   f"session_id=fp-B1; session_started_epoch={E_T2}", T2)
    failed = row("client", "xtream client login failed",
                 "user=bob; ip=2.2.2.2; client=Smarters", T1,
                 level="error", user="bob")
    restart = row("system", "restart", "", T1)
    return [playback, failed, restart], [playback, failed, restart]


def fixture_sid_collapse():
    playlist = row("client", "client playlist requested",
                   "user=carol; ip=3.3.3.3; client=IPTV Smarters; "
                   "session_id=fp-C1", T2, user="carol")
    login = row("client", "xtream client login",
                "user=carol; ip=3.3.3.3; client=IPTV Smarters; "
                "session_id=fp-C1", T1, user="carol")
    web = row("client", "web player login",
              "user=carol; ip=3.3.3.3; client=Firefox; session_id=fp-C1",
              T0, user="carol")
    playback = row("client", "playback session started",
                   f"user=carol; ip=3.3.3.3; client=Firefox; channel=ch3; "
                   f"session_id=fp-C1; session_started_epoch={E_T2}", T2)
    expected_web = dict(web)
    expected_web.update({
        "_duration_session_id": "fp-C1",
        "_duration_generation_first_epoch": 1798625400.0,
        "_duration_attach_distance": 0.0,
    })
    return [playlist, login, web, playback], [expected_web]


def fixture_stale_and_order():
    playback = row("client", "playback session started",
                   f"user=dave; ip=4.4.4.4; client=VLC; channel=ch4; "
                   f"session_id=fp-D1; session_started_epoch={E_OLD}", T_OLD)
    login = row("client", "xtream client login",
                "user=dave; ip=4.4.4.4; client=VLC; session_id=fp-D1",
                T2, user="dave")
    web = row("client", "web player login",
              "user=erin; ip=5.5.5.5; client=Chrome", T1, user="erin")
    return [playback, login, web], [login, web, playback]


def test_characterization() -> None:
    for name, builder in (
        ("bind_preferred", fixture_bind_preferred),
        ("unpaired_and_failed", fixture_unpaired_and_failed),
        ("sid_collapse", fixture_sid_collapse),
        ("stale_and_order", fixture_stale_and_order),
    ):
        rows, expected = builder()
        out = fold(rows)
        check(f"characterization {name}", out == expected,
              f"got {json.dumps(out, sort_keys=True)[:400]}")


def synth_rows(n_client: int, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    users = [f"user{i:03d}" for i in range(200)]
    ips = [f"10.{i // 250}.{i % 250}.{(i * 7) % 250}" for i in range(500)]
    rows: list[dict] = []
    base = 1_700_000_000.0
    for i in range(n_client):
        user = rng.choice(users)
        ip = rng.choice(ips)
        sid = f"fp-{i:06d}-{rng.randint(1000, 9999)}"
        if rng.random() < 0.35:
            message = "playback session started"
            details = (f"user={user}; ip={ip}; client=VLC; channel=ch{i % 40}; "
                       f"session_id={sid}; session_started_epoch={base + i * 30:.6f}")
        else:
            message = rng.choice(["Xtream client login", "Client playlist requested",
                                  "Web player login", "Catalogue served"])
            details = f"user={user}; ip={ip}; client=VLC; session_id={sid}"
        rows.append({
            "time": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(base + i)),
            "scope": "client", "level": "info", "channel": "",
            "user": user, "message": message, "details": details,
        })
    for i in range(max(1, n_client // 3)):
        rows.append({
            "time": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(base + i)),
            "scope": "system", "level": "info", "channel": "",
            "user": "", "message": "Node health check ok", "details": "",
        })
    return rows


def test_perf() -> None:
    rows = synth_rows(10_000)
    started = time.perf_counter()
    out = app._node_fold_playback_session_rows(rows)
    elapsed = time.perf_counter() - started
    check("perf 10000 rows fold under 5s", elapsed < 5.0,
          f"took {elapsed:.1f}s (output {len(out)} rows)")
    print(f"       (fold of 10000 rows: {elapsed:.2f}s)")


def synth_mixed_ring() -> list[dict]:
    """Production-shaped CNBOX ring (logs page 2026-12-31): 99,228 activity/
    system rows + 98 client rows.  The client-row session helpers (4 regex +
    json per row) must not run over the non-client bulk — that regression made
    the Client log page take ~2s more than the Activity page on the node."""
    messages = [
        ("channel started", "key=sf-{n}; pid={p}; ffmpeg=-re -i rtsp://cam/stream"),
        ("channel stopped", "key=sf-{n}; reason=user_request"),
        ("health ok", ""),
    ]
    rows: list[dict] = []
    base = 1_700_000_000.0
    for i in range(99_228):
        msg, det = messages[i % len(messages)]
        details = det.format(n=i % 130, p=i)
        if i % 97 == 0:
            details = (details + "; blob=" + "x" * 4000)[:8000]
        rows.append({
            "time": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(base + i)),
            "scope": "activity" if i % 3 else "system", "level": "info",
            "channel": "sf-%d" % (i % 130), "user": "",
            "message": msg, "details": details,
        })
    rows.extend(r for r in synth_rows(98) if r["scope"] == "client")
    return rows


def test_perf_mixed_ring() -> None:
    rows = synth_mixed_ring()
    started = time.perf_counter()
    out = app._node_fold_playback_session_rows(rows)
    elapsed = time.perf_counter() - started
    check("perf production-shaped 100k ring folds under 0.7s", elapsed < 0.7,
          f"took {elapsed:.2f}s (output {len(out)} rows)")
    check("mixed ring keeps the non-client bulk", len(out) > 99_000,
          f"output {len(out)} rows")
    print(f"       (mixed-ring fold: {elapsed:.2f}s)")


def test_marker() -> None:
    source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
    check("STREAMFORGE_NODE_CLIENT_LOG_FOLD_FAST_V1441 marker present",
          "STREAMFORGE_NODE_CLIENT_LOG_FOLD_FAST_V1441" in source)


def main() -> None:
    test_characterization()
    test_perf()
    test_perf_mixed_ring()
    test_marker()
    if failures:
        print(f"FAIL: v14.41 node client log fold — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.41 node client log fold")


if __name__ == "__main__":
    main()
