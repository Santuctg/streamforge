#!/usr/bin/env python3
"""Node Channels H (play) button must stay outside panel-nav rewriting.

Regression: the Node fixed-address-bar script rewrote the H link
(/panel/channels/{key}/play, target=_blank) into an internal panel link
(href=<canonical root>, data-streamforge-nav-url=<play route>). Its click
handler then saved the play route into the shared
streamforge_node_panel_route cookie, so reloading or pressing Back in the
Channels tab served the bare player page instead of Channels. The play
link must keep its real href and never enter nav patching.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODE = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")

MARKER = "STREAMFORGE_NODE_CHANNEL_PLAY_NOT_PANEL_NAV"

# The H play link itself is unchanged: real panel play route, new tab.
assert "/panel/channels/{escaped_key}/play" in NODE
assert 'aria-label="Play HLS preview"' in NODE

# patch() must skip channel play routes before marking the link as a
# panel-nav link, so href/navUrl/cookie are never touched by the nav code.
assert MARKER in NODE
guard = "x.split('?')[0].endsWith('/play'))return"
assert guard in NODE
assert "x.startsWith(base+'/channels/')" in NODE
guard_at = NODE.index(guard)
mark_at = NODE.index("a.dataset.streamforgeNavUrl=x")
assert guard_at < mark_at, "play-route guard must run before navUrl is set"

print("PASS: Node H play link stays a plain external link (no nav rewrite, no route-cookie write)")
