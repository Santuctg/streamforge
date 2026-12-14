#!/usr/bin/env python3
"""v14.25 supervisor Speed/FPS contract tests.

In dedicated-supervisor mode FFmpeg stdout goes to /dev/null (V115 crash
safety), so the ffmpeg progress pipe never reaches the Node Agent and
``speed_x`` stayed 0.0 (UI shows "—") for every channel. The supervisor
watcher must derive speed from HLS media-time production instead. FPS in
supervisor mode must come from the ffprobe metadata probe (also launched
for supervisor-started and adopted channels), with a stderr ``tbr``
fallback when the Video line carries no ``fps`` token.
"""
from __future__ import annotations

import ast
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
NODE_SRC = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")

MARKER = "STREAMFORGE_NODE_SUPERVISOR_SPEED_FPS_V1425"


def extract_helpers() -> dict[str, Any]:
    """Compile only the three playlist-clock helpers out of app.py."""
    tree = ast.parse(NODE_SRC)
    wanted = {
        "_parse_hls_playlist_segments",
        "_hls_media_clock_advance",
        "_hls_production_speed",
    }
    found: dict[str, ast.FunctionDef] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in wanted:
            found[node.name] = node
    assert set(found) == wanted, (
        "missing HLS media-clock helpers: "
        f"{sorted(wanted - set(found))}"
    )
    namespace: dict[str, Any] = {"Path": Path, "Any": Any}
    for name, fn in found.items():
        module = ast.Module(body=[fn], type_ignores=[])
        code = compile(module, str(ROOT / "node_agent" / "app.py"), "exec")
        exec(code, namespace)
        namespace[name] = namespace[name].__func__  # unwrap staticmethod
    return namespace


def function_source(name: str) -> str:
    tree = ast.parse(NODE_SRC)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            segment = ast.get_source_segment(NODE_SRC, node)
            assert segment is not None, name
            return segment
    raise AssertionError(f"function not found: {name}")


def write_playlist(path: Path, media_sequence: int, durations: list[float]) -> Path:
    lines = [
        "#EXTM3U",
        "#EXT-X-VERSION:3",
        f"#EXT-X-MEDIA-SEQUENCE:{media_sequence}",
        "#EXT-X-TARGETDURATION:2",
    ]
    for index, duration in enumerate(durations):
        lines.append(f"#EXTINF:{duration:.3f},")
        lines.append(f"segment_{media_sequence + index:06d}.ts")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> None:
    assert MARKER in NODE_SRC, "v14.25 marker missing from node_agent/app.py"

    helpers = extract_helpers()
    parse_segments = helpers["_parse_hls_playlist_segments"]
    advance_clock = helpers["_hls_media_clock_advance"]
    production_speed = helpers["_hls_production_speed"]

    with tempfile.TemporaryDirectory() as tmp:
        playlist = Path(tmp) / "index.m3u8"
        assert parse_segments(playlist) == [], "missing playlist must parse empty"

        state: dict[str, Any] = {"last_index": None, "media_seconds": 0.0}

        # First sighting only establishes the baseline index.
        write_playlist(playlist, 100, [1.0, 1.0, 2.0])
        segments = parse_segments(playlist)
        assert segments == [(100, 1.0), (101, 1.0), (102, 2.0)], segments
        advance_clock(state, segments)
        assert state["last_index"] == 102
        assert state["media_seconds"] == 0.0

        # Sliding window: entries 103+104 are new (2 media-seconds).
        write_playlist(playlist, 102, [2.0, 1.0, 1.0])
        segments = parse_segments(playlist)
        assert [i for i, _ in segments] == [102, 103, 104], segments
        advance_clock(state, segments)
        assert state["last_index"] == 104
        assert state["media_seconds"] == 2.0

        # One more new segment.
        write_playlist(playlist, 104, [1.0, 1.0])
        advance_clock(state, parse_segments(playlist))
        assert state["last_index"] == 105
        assert state["media_seconds"] == 3.0

        # Re-reading the same window must not double-count.
        advance_clock(state, parse_segments(playlist))
        assert state["media_seconds"] == 3.0

    # Speed = media seconds produced per wall second over the window.
    assert production_speed([]) is None
    assert production_speed([(0.0, 0.0)]) is None
    assert production_speed([(0.0, 0.0), (2.0, 2.0)]) is None  # span too short
    assert production_speed([(0.0, 0.0), (10.0, 10.0)]) == 1.0
    assert production_speed([(0.0, 0.0), (10.0, 5.0)]) == 0.5
    assert production_speed([(0.0, 5.0), (10.0, 5.0)]) == 0.0  # stalled

    # The supervisor watcher must feed the helpers and publish speed_x.
    watcher = function_source("watch_adopted_progress")
    assert "_parse_hls_playlist_segments" in watcher
    assert "_hls_media_clock_advance" in watcher
    assert "_hls_production_speed" in watcher
    assert "rt.speed_x" in watcher

    # Supervisor crash-safety from V115 stays: stdout is still /dev/null.
    assert "stdout=subprocess.DEVNULL" in NODE_SRC

    # probe_runtime_metadata must be launched for supervisor-started and
    # adopted channels on top of the plain (non-supervisor) launch.
    launches = NODE_SRC.count("target=self.probe_runtime_metadata")
    assert launches >= 3, f"probe_runtime_metadata launches: {launches}"

    # stderr Video-line FPS fallback via tbr when no fps token is present.
    assert "VIDEO_TBR_RE" in NODE_SRC
    reader = function_source("read_errors_file")
    assert "VIDEO_TBR_RE" in reader
    assert "tbr_match" in reader

    print(
        "PASS: v14.25 supervisor speed from HLS media clock, "
        "supervisor/adopted FPS probe launches, stderr tbr fallback"
    )


if __name__ == "__main__":
    main()
