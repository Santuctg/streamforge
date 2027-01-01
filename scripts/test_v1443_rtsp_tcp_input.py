#!/usr/bin/env python3
"""v14.43: RTSP inputs must read over TCP by default.

STREAMFORGE_V1443_RTSP_TCP_INPUT_V1: FFmpeg's default RTSP transport is UDP.
On lossy paths (Main -> 192.168.8.6 measured 22 decode errors / 30s over UDP
vs 0 over TCP) the copy-mode encoder publishes damaged H.264, strict player
decoders crash with PIPELINE_ERROR_DECODE and viewers see pause-play loops.
Every input-argument builder funnels through build_input_args(), so RTSP gets
``-rtsp_transport tcp`` there. A channel URL may opt out per source with the
existing IPTV suffix syntax: ``rtsp://host/1|transport=udp``.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Bind every path the Main app touches to a scratch directory before anything
# imports app.db (the engine captures STREAMFORGE_DATABASE_URL at import).
_workdir = Path(tempfile.mkdtemp(prefix="sf-v1443-"))
os.environ.update(
    STREAMFORGE_DATABASE_URL=f"sqlite:///{_workdir}/t.db",
    STREAMFORGE_HLS_ROOT=f"{_workdir}/h",
    STREAMFORGE_LOGO_ROOT=f"{_workdir}/logo",
    STREAMFORGE_NODE_LOGO_ROOT=f"{_workdir}/nodelogo",
    STREAMFORGE_PANEL_LOGIN_GUARD_DB=f"{_workdir}/guard.sqlite3",
    STREAMFORGE_XTREAM_GUARD_DB=f"{_workdir}/xtream.sqlite3",
    STREAMFORGE_SECRET_KEY="x" * 64,
    STREAMFORGE_ADMIN_USER="admin",
    STREAMFORGE_ADMIN_PASSWORD="ChangeMe123!",
)
os.environ.pop("STREAMFORGE_ALLOW_LOCAL_FILE_SOURCES", None)
os.environ.pop("STREAMFORGE_SOURCE_SCHEME_ALLOWLIST", None)

from app import input_options as io  # noqa: E402


def check_rtsp_defaults_to_tcp() -> None:
    args = io.build_input_args("rtsp://192.168.8.6/2")
    assert args[:3] == ["-rtsp_transport", "tcp", "-i"], args
    assert args[-1] == "rtsp://192.168.8.6/2", args


def check_rtsps_defaults_to_tcp() -> None:
    # rtsps:// is also an RTSP input (TLS control channel; media still rides
    # the same RTSP lower transport, so the UDP-loss exposure is identical).
    args = io.build_input_args("rtsps://cam/1")
    assert args[:3] == ["-rtsp_transport", "tcp", "-i"], args
    assert args[-1] == "rtsps://cam/1", args


def check_rtsp_explicit_udp_opt_out() -> None:
    args = io.build_input_args("rtsp://cam/1|transport=udp")
    assert args[:3] == ["-rtsp_transport", "udp", "-i"], args
    assert args[-1] == "rtsp://cam/1", args


def check_non_rtsp_untouched() -> None:
    for target in (
        "http://h/a.m3u8",
        "https://cdn.example/live/key/index.m3u8",
        "udp://@239.0.0.1:1234",
        "rtmp://live.example/app/key",
        "panel.example/streams/1.m3u8",
        "http://h/a.m3u8|User-Agent=VLC&Referer=http://h/",
    ):
        args = io.build_input_args(target)
        assert "-rtsp_transport" not in args, (target, args)
        assert args[-2] == "-i", (target, args)
        assert args[-1].split("|", 1)[0] == target.split("|", 1)[0], (target, args)


def check_bad_transport_falls_back_to_tcp() -> None:
    args = io.build_input_args("rtsp://cam/1|transport=quic")
    assert args[:3] == ["-rtsp_transport", "tcp", "-i"], args


def main() -> None:
    check_rtsp_defaults_to_tcp()
    check_rtsps_defaults_to_tcp()
    check_rtsp_explicit_udp_opt_out()
    check_non_rtsp_untouched()
    check_bad_transport_falls_back_to_tcp()
    print("PASS: v14.43 RTSP inputs read over TCP (rtsps, udp opt-out, others untouched)")


if __name__ == "__main__":
    main()
