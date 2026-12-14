#!/usr/bin/env python3
"""v14.28: Node HLS audio probe must never block channel starts or health.

Regression (v14.27 field failure on internet.c3box.tv): build_command ran a
blocking ffprobe (up to 8s timeout, 15s for YouTube) while AgentManager.start
held manager.lock. At boot _staggered_autostart starts every channel, so the
lock was held almost continuously for minutes. The public health handler needs
manager.lock (_node_card_delivery_counts, total_active_connections), so the
installer readiness curl (--max-time 2, 40 attempts) starved on every attempt
and the v14.27 node update rolled back even though all workers had started.

Fix contract: build_command only peeks the audio-codec cache (never probes,
never spawns subprocesses). A miss/stale entry spawns a daemon thread that
probes and fills the cache; the current start transcodes to AAC meanwhile
(the v14.27 safe default for unknown sources), and later starts use the
warmed codec. Unknown results stay cached for 1800s (was 300s) so dead
sources do not re-probe under starts every five minutes.

The peek/cached helpers are extracted from node_agent/app.py with ast and
executed directly against a fake manager, so the real shipped logic runs.
"""
from __future__ import annotations

import ast
import time
import types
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


tree = ast.parse(source)
manager_cls = next(
    (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and node.name == "AgentManager"),
    None,
)
methods = {}
if manager_cls is not None:
    for node in manager_cls.body:
        if isinstance(node, ast.FunctionDef):
            methods[node.name] = node


def method_source(name: str) -> str:
    node = methods.get(name)
    return ast.get_source_segment(source, node) or "" if node else ""


# --- source contracts -------------------------------------------------------
check("v14.28 marker is present", "STREAMFORGE_NODE_AUDIO_PROBE_BACKGROUND_V1428" in source)
check("peek helper exists", "peek_source_audio_codec" in methods)
check("background warm helper exists", "_warm_source_audio_codec_async" in methods)
check("blocking probe helper still exists for the warm thread", "probe_source_audio_codec" in methods)
check("cache helper still exists for the warm thread", "cached_source_audio_codec" in methods)

build_segment = method_source("build_command")
check("build_command extracts a segment", bool(build_segment))
check("build_command peeks instead of probing", "peek_source_audio_codec(" in build_segment)
check("build_command never calls the blocking cache/probe", "cached_source_audio_codec(" not in build_segment and "probe_source_audio_codec(" not in build_segment)
check("build_command spawns no subprocess", "subprocess.run(" not in build_segment and "subprocess.Popen(" not in build_segment)
check("build_command still gates on HLS copy mode", 'cfg.audio_codec == "copy" and cfg.output_type == "hls"' in build_segment)
check("build_command still routes audio through the v14.27 helper", "node_audio_encoder_args(cfg.audio_codec" in build_segment)

warm_segment = method_source("_warm_source_audio_codec_async")
check("warm helper runs the probe on a daemon thread", "threading.Thread" in warm_segment and "daemon=True" in warm_segment)
check("warm helper fills the cache via the cached probe", "cached_source_audio_codec(" in warm_segment)
check("v14.27 AAC transcode marker still present", "STREAMFORGE_NODE_HLS_AUDIO_AAC_TRANSCODE_V1427" in source)
check("v14.24 metrics visibility fix still present", "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in source)

# --- functional peek/cached semantics ---------------------------------------
namespace: dict[str, object] = {"time": time}
for name in ("peek_source_audio_codec", "cached_source_audio_codec"):
    segment = method_source(name)
    if segment:
        exec("from __future__ import annotations\n" + segment, namespace)

peek = namespace.get("peek_source_audio_codec")
cached = namespace.get("cached_source_audio_codec")
check("peek/cached helpers extracted", callable(peek) and callable(cached))

if callable(peek) and callable(cached):
    fake = types.SimpleNamespace(source_audio_codec_cache={})
    fake.peek_source_audio_codec = types.MethodType(peek, fake)
    fake.cached_source_audio_codec = types.MethodType(cached, fake)
    probes = {"count": 0}

    def fake_probe(target, youtube_live=False):
        probes["count"] += 1
        return "mp3"

    fake.probe_source_audio_codec = fake_probe
    key = "chan1:http://example.invalid/x.m3u8"
    now = time.monotonic()

    check("peek miss returns None", fake.peek_source_audio_codec(key) is None)
    fake.source_audio_codec_cache[key] = (now, "aac")
    check("peek fresh aac returns aac", fake.peek_source_audio_codec(key) == "aac")
    fake.source_audio_codec_cache[key] = (now, "")
    check("peek fresh unknown returns empty string", fake.peek_source_audio_codec(key) == "")
    fake.source_audio_codec_cache[key] = (now - 1799, "")
    check("peek unknown inside 1800s TTL still returns empty", fake.peek_source_audio_codec(key) == "")
    fake.source_audio_codec_cache[key] = (now - 1801, "")
    check("peek unknown past 1800s TTL returns None", fake.peek_source_audio_codec(key) is None)
    fake.source_audio_codec_cache[key] = (now - 3601, "aac")
    check("peek aac past 3600s TTL returns None", fake.peek_source_audio_codec(key) is None)

    fake.source_audio_codec_cache.clear()
    probes["count"] = 0
    first = fake.cached_source_audio_codec(key, "http://example.invalid/x.m3u8")
    second = fake.cached_source_audio_codec(key, "http://example.invalid/x.m3u8")
    check("cached probe returns probed codec twice", first == "mp3" and second == "mp3")
    check("cached probe probes only once inside TTL", probes["count"] == 1, f"count={probes['count']}")

if failures:
    print(f"FAIL: v14.28 non-blocking Node audio probe ({len(failures)} problem(s))")
    for item in failures:
        print(f" - {item}")
    raise SystemExit(1)
print("PASS: v14.28 Node audio probe is cache-peek in build_command and background-warm on a daemon thread")
