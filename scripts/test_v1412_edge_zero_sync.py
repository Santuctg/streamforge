"""STREAMFORGE_V1412_EDGE_ZERO_SYNC_CONTRACT: Web Player (Main + Node) must join
at the live edge using seconds-based sync (liveSyncDuration) instead of a whole
segment behind (liveSyncDurationCount) — so a channel that takes 1 minute to
load still starts at the live edge, regardless of segment length."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
player = (ROOT / "app/templates/player.html").read_text(encoding="utf-8")
node = (ROOT / "node_agent/app.py").read_text(encoding="utf-8")

checks = []


def check(name, ok):
    checks.append((name, ok))
    assert ok, name


check("no segment-count sync left in player.html", "liveSyncDurationCount" not in player)
check("no segment-count sync left in node player scripts", "liveSyncDurationCount" not in node)
check("main marker present (3 configs)", player.count("STREAMFORGE_MAIN_WEBPLAYER_EDGE_ZERO_SYNC_V1412") == 3)
check("node marker present (web player cfg + preview)", node.count("STREAMFORGE_NODE_WEBPLAYER_EDGE_ZERO_SYNC_V1412") >= 3)
check("main stable sync 2s", "liveSyncDuration: 2," in player)
check("main 1s sync configs", player.count("liveSyncDuration: 1,") >= 2)
check("node stable sync 2s", "liveSyncDuration:2," in node)
check("node 1s sync configs", node.count("liveSyncDuration:1,") >= 2)
check("catch-up rates kept (main)", "maxLiveSyncPlaybackRate: 1.05" in player and "maxLiveSyncPlaybackRate: 1.08" in player)
check("catch-up rates kept (node)", "maxLiveSyncPlaybackRate:1.05" in node and "maxLiveSyncPlaybackRate:1.08" in node)
check("v14.11 no-force-seek still holds", "liveMaxLatencyDurationCount" not in player and "liveMaxLatencyDurationCount" not in node)

print("PASS: v14.12 live-edge seconds-sync contract")
