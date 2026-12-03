"""STREAMFORGE_V1409_NODE_PLAYLIST_DISPLAY_NUM_CONTRACT: Node viewer playlist
numbering must use the Node display number (local 1..N, Main = Channel No. + N),
not the raw Main Channel No. — otherwise a Node-local #1 and a Main Channel
No. 1 both surface as channel 1 in player apps."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
node = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")

checks = []


def check(name, ok):
    checks.append((name, ok))
    assert ok, name


check("display num marker present (3 sites)", node.count("STREAMFORGE_NODE_PLAYLIST_DISPLAY_NUM_V1409") == 3)
check("xtream get_live_streams num uses stream_id", '"num": int(getattr(channel, "stream_id", 0) or index)' in node)
check("get.php tvg-chno uses stream_id", 'tvg-chno="{getattr(channel, "stream_id", 0) or _node_stream_id(channel)}"' in node)
check("token playlist tvg-chno uses stream_id", node.count('tvg-chno="{getattr(channel, "stream_id", 0) or _node_stream_id(channel)}"') == 2)
check("raw channel_no num removed from xtream payload", '"num": int(getattr(channel, "channel_no", 0) or index)' not in node)
check("raw channel_no tvg-chno removed from m3u playlists", node.count('tvg-chno="{getattr(channel, "channel_no", 0) or _node_stream_id(channel)}"') == 0)
check("effective channels refresh stream_id from display ids", "'stream_id': display_ids.get(resolved_key, item.stream_id)" in node)
check("display ids keep local 1..N and main offset rule", "result[key] = base + local_count" in node)

print("PASS: v14.09 Node viewer playlist display-number contract")
