"""v14.04 contract: viewer-facing playlist numbers use Channel No."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")

# Main Xtream num + both M3U builders carry the operator Channel No.
main = read("app/main.py")
assert '"num": int(channel.channel_no or (len(items) + 1))' in main
assert main.count('tvg-chno="{channel.channel_no or public_numbers[channel.id]}"') == 2
# Node Xtream num + both M3U builders
# STREAMFORGE_NODE_PLAYLIST_DISPLAY_NUM_V1409: the Node viewer numbering moved
# from the raw Channel No. to the Node display number (local 1..N, Main =
# Channel No. + N); stream_id carries exactly that value.
node = read("node_agent/app.py")
assert '"num": int(getattr(channel, "stream_id", 0) or index)' in node
assert node.count('tvg-chno="{getattr(channel, "stream_id", 0) or _node_stream_id(channel)}"') == 2
print("PASS: v14.04 viewer channel number contract")
