"""Order-option removal contract: no channel-order UI anywhere.

The owner removed every channel-order option (Main + Node). Ordering is
global via Channel No.; playlists/users/categories only pick membership.
"""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
failures = []

def check(label, condition):
    if not condition:
        failures.append(label)

main = (ROOT / "app/main.py").read_text(encoding="utf-8")
check("playlist_order_page removed", "playlist_order_page" not in main)
check("playlist_order_save removed", "playlist_order_save" not in main)
check("playlist_hierarchy_context removed", "playlist_hierarchy_context" not in main)
check("playlist create GET route kept", '@app.get("/playlists/new"' in main)
check("no ordered_channels render args", "ordered_channels=ordered_globally" not in main)

for tpl in ("playlist_order.html",):
    check(f"{tpl} deleted", not (ROOT / "app/templates" / tpl).exists())

cat = (ROOT / "app/templates/category_channels.html").read_text(encoding="utf-8")
check("category order panel removed", "Channel order</h3>" not in cat)
check("category global-channel-list removed", "global-channel-list" not in cat)

user_form = (ROOT / "app/templates/user_form.html").read_text(encoding="utf-8")
check("user order panel removed", "Playlist channel order" not in user_form)
check("user global-channel-list removed", "global-channel-list" not in user_form)
check("user legacy order attr removed", "data-playlist-order-form" not in user_form)

users = (ROOT / "app/templates/users.html").read_text(encoding="utf-8")
check("users Edit order removed", "Edit order" not in users)

pf = (ROOT / "app/templates/playlist_form.html").read_text(encoding="utf-8")
check("playlist Edit hierarchy removed", "Edit hierarchy" not in pf)

node = (ROOT / "node_agent/app.py").read_text(encoding="utf-8")
check("node order page fn removed", "_panel_playlist_order_page" not in node)
check("node Edit order link removed", "Edit order" not in node)

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    raise SystemExit(1)
print("PASS: all channel-order options removed from Main and Node")
