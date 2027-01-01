#!/usr/bin/env python3
"""v14.44 progress sampler: idle periods keep the bitrate window honest.

FFmpeg prints progress only while it writes frames, so a bursty output (HLS
consumer bursts, then idle) went silent between bursts. size_samples then
held burst-only timestamps and the panel displayed the burst-instantaneous
rate (measured ~10x the rolling average on sf-1: 144,043 vs 14,516 kbps)
and kept that stale value all through the idle gap. The sampler must record
the last known output counter on a wall-clock cadence even when FFmpeg
prints nothing, so idle gaps enter the window.
"""
from __future__ import annotations

import os
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
work = tempfile.TemporaryDirectory(prefix="sf-progress-sampler-")
d = Path(work.name)
os.environ.update(
    STREAMFORGE_DATABASE_URL=f"sqlite:///{d}/test.db",
    STREAMFORGE_HLS_ROOT=str(d / "hls"),
    STREAMFORGE_LOGO_ROOT=str(d / "logos"),
    STREAMFORGE_NODE_LOGO_ROOT=str(d / "node-logos"),
)

from app.ffmpeg import StreamManager  # noqa: E402


class FakeStdout:
    """Iterates the scripted lines and flags exhaustion for poll()."""

    def __init__(self, gen):
        self._gen = gen
        self.done = False

    def __iter__(self):
        return self

    def __next__(self):
        try:
            return next(self._gen)
        except StopIteration:
            self.done = True
            raise


class FakeProcess:
    def __init__(self, gen):
        self.stdout = FakeStdout(gen)
        # No /proc entry for this pid -> _process_write_counter returns None,
        # so total_size from the scripted lines is the only counter source.
        self.pid = 999999

    def poll(self):
        return 0 if self.stdout.done else None


def _line(key, value):
    return f"{key}={value}\n"


def check_idle_samples_pull_bitrate_to_window_average():
    def script():
        yield _line("total_size", "0")
        yield _line("speed", "1.00")
        yield _line("progress", "continue")  # first sample (0 bytes)
        yield _line("total_size", "10000000")
        yield _line("progress", "continue")  # burst lands (0.05s in)
        time.sleep(0.7)  # burst window: 10 MB in ~0.75s -> ~106,000 kbps
        yield _line("total_size", "10000000")
        yield _line("progress", "continue")
        time.sleep(4.0)  # idle: FFmpeg prints nothing at all
        yield _line("total_size", "10000000")
        yield _line("progress", "continue")

    mgr = StreamManager()
    mgr._last_db_metric_write[1] = time.monotonic()  # keep the 15s DB gate shut
    process = FakeProcess(script())
    t0 = time.monotonic()
    reader = threading.Thread(target=mgr._read_progress, args=(1, process), daemon=True)
    reader.start()

    # Wait until the burst-instantaneous value has been published.
    burst_seen = False
    while time.monotonic() - t0 < 3.0:
        with mgr._lock:
            metrics = mgr._live_metrics.get(1)
        if metrics and metrics["bitrate_kbps"] > 50_000:
            burst_seen = True
            break
        time.sleep(0.05)
    assert burst_seen, "burst-instantaneous bitrate was never published"

    # Deep into the silent idle gap (final scripted line lands at ~4.75s).
    while time.monotonic() - t0 < 4.3:
        time.sleep(0.05)
    with mgr._lock:
        metrics = dict(mgr._live_metrics[1])
    idle_bitrate = metrics["bitrate_kbps"]
    idle_age = metrics["updated_monotonic"] - t0
    # Without idle sampling the window is stuck on burst-only timestamps:
    # ~106,000 kbps last touched at t~0.75s.
    assert idle_bitrate < 30_000, (
        f"idle bitrate still shows the burst-instantaneous rate: {idle_bitrate} kbps"
    )
    assert idle_age > 3.0, f"metrics went stale during idle: last publish {idle_age:.2f}s ago"

    reader.join(timeout=10)
    assert not reader.is_alive(), "reader did not finish with the scripted stdout"

    # The sampler must stop once the reader exits (no zombie publishing into
    # a future channel with the same id).
    time.sleep(1.2)
    with mgr._lock:
        settled = mgr._live_metrics[1]["updated_monotonic"]
    time.sleep(2.5)
    with mgr._lock:
        after = mgr._live_metrics[1]["updated_monotonic"]
    assert after == settled, "sampler kept publishing after the reader exited"


check_idle_samples_pull_bitrate_to_window_average()
print(
    "PASS: v14.44 progress sampler records idle periods (rolling-average "
    "bitrate during silent gaps, fresh metrics, stops with the reader)"
)
