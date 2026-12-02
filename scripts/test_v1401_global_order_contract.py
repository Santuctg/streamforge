"""All Main ordering surfaces use the global order."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
s = (ROOT / "app/main.py").read_text(encoding="utf-8")
assert "ordered_globally(playlist_profile_channels(playlist))" in s
assert "ordered_globally(list(user.channels))" in s
prefetch = s.split("def _webplayer_prefetched_ordered_channels")[1].split("\ndef ")[0]
assert "playlist.channel_order" not in prefetch
assert "user.playlist_order" not in prefetch
assert prefetch.count("ordered_globally(channels)") >= 2
assert ".order_by(Channel.channel_no, Channel.name)" in s
print("PASS: global order contract")
