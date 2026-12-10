"""STREAMFORGE_V1411_NO_FORCE_LIVE_SEEK_CONTRACT: Web Player (Main + Node) must
not force-seek to the live edge when latency exceeds a segment budget —
copy-mode long-GOP sources produce long segments, and the hard
liveMaxLatencyDurationCount seek made playback suddenly jump forward. Without
the cap, gentle maxLiveSyncPlaybackRate catch-up keeps latency bounded smoothly."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
player = (ROOT / "app/templates/player.html").read_text(encoding="utf-8")
node = (ROOT / "node_agent/app.py").read_text(encoding="utf-8")

checks = []


def check(name, ok):
    checks.append((name, ok))
    assert ok, name


check("no liveMaxLatencyDurationCount anywhere in player templates", "liveMaxLatencyDurationCount" not in player)
check("no liveMaxLatencyDurationCount in node player scripts", "liveMaxLatencyDurationCount" not in node)
check("main no-force-seek marker (or v14.12 successor)", "STREAMFORGE_MAIN_WEBPLAYER_NO_FORCE_LIVE_SEEK_V1411" in player or "STREAMFORGE_MAIN_WEBPLAYER_EDGE_ZERO_SYNC_V1412" in player)
check("node no-force-seek marker (or v14.12 successor)", "STREAMFORGE_NODE_WEBPLAYER_NO_FORCE_LIVE_SEEK_V1411" in node or "STREAMFORGE_NODE_WEBPLAYER_EDGE_ZERO_SYNC_V1412" in node)
check("main stable catch-up rate", "maxLiveSyncPlaybackRate: 1.05" in player)
check("main default catch-up rate", player.count("maxLiveSyncPlaybackRate: 1.08") >= 2)
check("node stable catch-up rate", "maxLiveSyncPlaybackRate:1.05" in node)
check("node default catch-up rate", node.count("maxLiveSyncPlaybackRate:1.08") >= 2)
check("main liveSync seconds present", "liveSyncDuration:" in player)
check("node liveSync seconds present", "liveSyncDuration:" in node)

print("PASS: v14.11 no-force-live-seek Web Player contract")
