#!/usr/bin/env python3
"""v14.25: Node HLS relay transcodes non-AAC copy-mode audio to AAC.

Regression: channels whose source audio is MP3/MP2/AC3 were relayed with
``-c:a copy``, so the TS segments carried ``mp4a.6B``/AC-3 audio. Chrome's
Media Source Extensions cannot decode MP3-in-MP4 ( ``MediaSource.isTypeSupported('audio/mp4; codecs="mp4a.6B"') === false`` ), so hls.js died and the
picture froze even though video metadata arrived. Firefox accepts MP3, which
is why the same channels played there. AAC sources were unaffected.

Fix contract: in copy mode with HLS output, probe the source audio codec and
transcode to AAC unless the source already is AAC. Unknown probe results also
transcode (safe default). Non-HLS outputs and explicit audio-codec choices
are untouched.

The helper under test is extracted from node_agent/app.py with ``ast`` and
executed directly, so the real shipped function is exercised without
importing the whole agent module.
"""
from __future__ import annotations

import ast
import sys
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
helper_node = next(
    (
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "node_audio_encoder_args"
    ),
    None,
)
check("node_audio_encoder_args helper exists", helper_node is not None)

helper = None
if helper_node is not None:
    segment = ast.get_source_segment(source, helper_node) or ""
    namespace: dict[str, object] = {}
    exec("from __future__ import annotations\n" + segment, namespace)
    helper = namespace.get("node_audio_encoder_args")


def args_for(audio_codec, output_type, source_codec, bitrate="128k"):
    return list(helper(audio_codec, output_type, source_codec, bitrate))


def codec_of(args):
    if "-c:a" in args:
        return args[args.index("-c:a") + 1]
    return None


def bitrate_of(args):
    if "-b:a" in args:
        return args[args.index("-b:a") + 1]
    return None


if helper is not None:
    cases = [
        # (name, audio_codec, output, source, expected codec, expected bitrate or None)
        ("copy HLS MP3 -> AAC transcode", "copy", "hls", "mp3", "aac", "128k"),
        ("copy HLS MP2 -> AAC transcode", "copy", "hls", "mp2", "aac", "128k"),
        ("copy HLS AC3 -> AAC transcode", "copy", "hls", "ac3", "aac", "128k"),
        ("copy HLS EAC3 -> AAC transcode", "copy", "hls", "eac3", "aac", "128k"),
        ("copy HLS opus -> AAC transcode", "copy", "hls", "opus", "aac", "128k"),
        ("copy HLS AAC stays copy", "copy", "hls", "aac", "copy", None),
        ("copy HLS AAC uppercase stays copy", "copy", "HLS", "AAC", "copy", None),
        ("copy HLS unknown source -> AAC transcode", "copy", "hls", "", "aac", "128k"),
        ("copy HLS None source -> AAC transcode", "copy", "hls", None, "aac", "128k"),
        ("copy UDP MP3 untouched", "copy", "udp", "mp3", "copy", None),
        ("copy SRT MP3 untouched", "copy", "srt", "mp3", "copy", None),
        ("copy HTTP_POST MP3 untouched", "copy", "http_post", "mp3", "copy", None),
        ("explicit aac respected", "aac", "hls", "mp3", "aac", "128k"),
        ("explicit libmp3lame respected", "libmp3lame", "hls", "aac", "libmp3lame", "128k"),
        ("explicit ac3 respected", "ac3", "hls", "aac", "ac3", "128k"),
        ("explicit mp2 respected", "mp2", "hls", "aac", "mp2", "128k"),
    ]
    for name, audio_codec, output, source_codec, expected, expected_bitrate in cases:
        got = args_for(audio_codec, output, source_codec)
        check(name, codec_of(got) == expected, f"got {got!r}, want codec {expected!r}")
        if expected_bitrate is not None:
            check(f"{name} (bitrate)", bitrate_of(got) == expected_bitrate, f"got {got!r}")

    fallback = args_for("copy", "hls", "mp3", bitrate="")
    check(
        "copy HLS MP3 empty bitrate falls back to 128k",
        codec_of(fallback) == "aac" and bitrate_of(fallback) == "128k",
        repr(fallback),
    )
    custom = args_for("copy", "hls", "mp3", bitrate="160k")
    check(
        "copy HLS MP3 uses configured bitrate",
        codec_of(custom) == "aac" and bitrate_of(custom) == "160k",
        repr(custom),
    )

check("v14.27 marker is present", "STREAMFORGE_NODE_HLS_AUDIO_AAC_TRANSCODE_V1427" in source)
check(
    "build_command routes audio args through the helper",
    "node_audio_encoder_args(cfg.audio_codec" in source,
)
check("source audio codec probe exists", "def probe_source_audio_codec" in source)
check("probe selects first audio stream codec_name", "stream=codec_name" in source and "-select_streams" in source)
check("probe results are cached per channel start", "source_audio_codec_cache" in source)
check("build_command probes only for HLS copy mode", 'cfg.audio_codec == "copy" and cfg.output_type == "hls"' in source)
check(
    "v14.24 metrics visibility fix still present",
    "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in source,
)

if failures:
    print(f"FAIL: v14.27 Node HLS audio AAC transcode ({len(failures)} problem(s))")
    for item in failures:
        print(f" - {item}")
    raise SystemExit(1)
print("PASS: v14.27 Node HLS copy-mode relay transcodes non-AAC audio to AAC for browser MSE playback")
