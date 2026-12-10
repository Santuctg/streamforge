"""STREAMFORGE_V1413_START_AT_WINDOW_START_CONTRACT: Web Player (Main + Node)
must begin playback at the oldest available content of the playlist window —
whatever the join time, the viewer starts from the beginning of the loaded
stream instead of being dropped at the live edge."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
player = (ROOT / "app/templates/player.html").read_text(encoding="utf-8")
node = (ROOT / "node_agent/app.py").read_text(encoding="utf-8")

checks = []


def check(name, ok):
    checks.append((name, ok))
    assert ok, name


check("main window-start marker", "STREAMFORGE_MAIN_WEBPLAYER_START_AT_WINDOW_START_V1413" in player)
check("node window-start markers (web player + preview)", node.count("STREAMFORGE_NODE_WEBPLAYER_START_AT_WINDOW_START_V1413") == 2)
check("main LEVEL_LOADED retarget", "hls.on(Hls.Events.LEVEL_LOADED" in player and "hls.startLoad(firstStart)" in player)
check("node web player LEVEL_LOADED retarget", "instance.startLoad(firstStart)" in node)
check("node preview LEVEL_LOADED retarget", "h.startLoad(firstStart)" in node)
check("retarget guarded once per load (main)", "startAtWindowStartApplied" in player)
check("explicit window-start seek (main v14.15)", "STREAMFORGE_MAIN_WEBPLAYER_WINDOW_START_SEEK_V1415" in player and "video.currentTime = buffered.start(0)" in player)
check("explicit window-start seek (node v14.15)", node.count("STREAMFORGE_NODE_WEBPLAYER_WINDOW_START_SEEK_V1415") == 2 and "video.currentTime=buffered.start(0)" in node)
check("v14.15 unconditional retarget (no >0.5 guard)", "firstStart > 0.5" not in player and "firstStart>0.5" not in player and "firstStart > 0.5" not in node and "firstStart>0.5" not in node)
check("v14.15 buffered-start seek uses FRAG_BUFFERED fallback", player.count("FRAG_BUFFERED") >= 1 and node.count("FRAG_BUFFERED") >= 2)
check("retarget guarded once per load (node)", node.count("startAtWindowStartApplied") >= 2 and "previewStartApplied" in node)
check("v14.12 seconds-sync kept", "liveSyncDuration" in player and "liveSyncDuration" in node)
check("v14.11 no-force-seek kept", "liveMaxLatencyDurationCount" not in player and "liveMaxLatencyDurationCount" not in node)
check("gentle catch-up kept", "maxLiveSyncPlaybackRate" in player and "maxLiveSyncPlaybackRate" in node)

print("PASS: v14.13 start-at-window-start contract")
