#!/usr/bin/env python3
"""v14.18: Node panel playlist users can be enabled and disabled.

The Node's Playlist users page has always *displayed* Enabled/Disabled in the
Access column, but nothing could ever flip it: the Add form had an Enabled
checkbox while the Edit form rendered `enabled_html = ""` and its POST never
wrote `current.enabled`. This contract exercises the real routes.

Auth note: the Node panel session is issued and authorized by the Main panel,
which no unit test can reach, so `require_node_panel_user` is stubbed to hand
back a fixed actor. Everything under test — the form, the edit POST, the
toggle route, the permission and read-only guards — is the production code.
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"  ok  {name}")
    else:
        failures.append(f"{name}{(' :: ' + detail) if detail else ''}")
        print(f" FAIL {name}{(' :: ' + detail) if detail else ''}")


# --- boot the Node app against throwaway state ------------------------------
state_dir = tempfile.mkdtemp(prefix="sf-v1418-toggle-")
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
for env_name in sorted(set(re.findall(r'getenv\("(STREAMFORGE_NODE_[A-Z_]*(?:ROOT|FILE|PATH|WEBROOT|DIR))"', source))):
    os.environ[env_name] = os.path.join(state_dir, env_name.lower())
os.environ["STREAMFORGE_GEOIP_SETTINGS_FILE"] = os.path.join(state_dir, "geo.json")
sys.path.insert(0, str(ROOT / "node_agent"))

import app as node  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

node.manager.independent_mode = True
# The Node's access middleware only admits requests on a configured Panel URL;
# without one every route answers 421 "Use a configured Node Panel/API URL".
node.manager.panel_urls = ["http://testserver/panel"]
# follow_redirects=False keeps a 303 a 303: with redirects followed, a correct
# RedirectResponse would arrive here as the 200 of the page it points at.
client = TestClient(node.app, follow_redirects=False)

PERMISSIONS = [
    "stream_users.view",
    "stream_users.create",
    "stream_users.edit",
    "stream_users.delete",
    "stream_users.playlist",
]
actor = node.PanelAccessUser(username="admin", permissions=list(PERMISSIONS))


def fake_require(request, permission="channels.view"):
    """Stand in for the Main-panel session gate.

    The real helper verifies a session cookie the Main panel issues, which no
    unit test can reach; everything else — including the permission check — is
    reproduced here so a missing permission still answers 403.
    """
    if permission and permission not in actor.permissions:
        raise node.HTTPException(403, "Permission denied")
    return actor


node.require_node_panel_user = fake_require


def make_user(token: str, username: str, *, source: str = "node_local", enabled: bool = True) -> node.NodeUserConfig:
    row = node.NodeUserConfig(
        source=source,
        name=username,
        username=username,
        # A literal hash: hashlib.scrypt is unavailable in this interpreter,
        # and password hashing is not what this contract exercises.
        password_hash="not-a-real-hash",
        token=token,
        enabled=enabled,
        max_connections=1,
        all_node_channels=True,
    )
    with node.manager.lock:
        node.manager.users[token] = row
        node.manager.save_users()
    return row


def edit_payload(username: str, *, enabled: bool) -> dict[str, str]:
    data = {"username": username, "name": username, "max_connections": "1", "user_type": "viewer"}
    if enabled:
        data["enabled"] = "on"
    return data


print("v14.18 Node playlist user enable/disable contract")

# 1. The release marker that ties this contract to the shipped updater.
check("toggle marker in node_agent/app.py", "STREAMFORGE_NODE_PLAYLIST_USER_TOGGLE_V1418" in source)

# 2. The Edit form carries an Enabled checkbox at all.
user = make_user("tok-edit", "editme")
page = client.get("/panel/users/tok-edit/edit")
check("edit form renders (200)", page.status_code == 200, str(page.status_code))
enabled_input = re.search(r'<input type="checkbox" name="enabled"[^>]*>', page.text)
check("edit form has an Enabled checkbox", enabled_input is not None)

# 3. That checkbox reflects the stored state instead of always being checked.
check(
    "checkbox is checked for an enabled user",
    bool(enabled_input) and "checked" in enabled_input.group(0),
    enabled_input.group(0) if enabled_input else "no checkbox",
)
disabled_user = make_user("tok-off", "disabledme", enabled=False)
off_page = client.get("/panel/users/tok-off/edit")
off_input = re.search(r'<input type="checkbox" name="enabled"[^>]*>', off_page.text)
check(
    "checkbox is unchecked for a disabled user",
    bool(off_input) and "checked" not in off_input.group(0),
    off_input.group(0) if off_input else "no checkbox",
)

# 4. Saving the Edit form without the box actually disables the user, and
#    ticking it again re-enables them (historically `current.enabled` was
#    never written, so the flag could never move after creation).
saved = client.post("/panel/users/tok-edit/edit", data=edit_payload("editme", enabled=False))
check("edit POST without the box disables (303)", saved.status_code == 303, str(saved.status_code))
check("user.enabled is False after unchecking", node.manager.users["tok-edit"].enabled is False)
saved_again = client.post("/panel/users/tok-edit/edit", data=edit_payload("editme", enabled=True))
check("edit POST with the box enables (303)", saved_again.status_code == 303, str(saved_again.status_code))
check("user.enabled is True after checking", node.manager.users["tok-edit"].enabled is True)

# 5. The Playlist users list offers a one-click Enable/Disable action.
listing = client.get("/panel/users")
check("list page renders (200)", listing.status_code == 200, str(listing.status_code))
check(
    "list has a toggle control for the node-local user",
    f'/panel/users/{user.token}/toggle' in listing.text,
)

# 6. The toggle route flips the flag.
toggled = client.post("/panel/users/tok-edit/toggle")
check("toggle POST answers (303)", toggled.status_code == 303, str(toggled.status_code))
check("toggle disabled the user", node.manager.users["tok-edit"].enabled is False)
toggled_back = client.post("/panel/users/tok-edit/toggle")
check("second toggle re-enables the user", node.manager.users["tok-edit"].enabled is True)

# 7. Disabling cuts live playback: active viewer sessions and connection
#    reservations for that token must be dropped immediately.
node.manager.viewer_sessions[("tok-edit", "dev1", "1.2.3.4", "agent")] = {"token": "tok-edit"}
node.manager.connection_reservations[("tok-edit", "dev1")] = 1.0
client.post("/panel/users/tok-edit/toggle")
check("disable cleared viewer sessions", all(key[0] != "tok-edit" for key in node.manager.viewer_sessions))
check(
    "disable cleared connection reservations",
    all(key[0] != "tok-edit" for key in node.manager.connection_reservations),
)

# 8. Main-synchronized users stay read-only on the Node, exactly like Edit.
make_user("tok-main", "mainuser", source="main_sync")
main_toggle = client.post("/panel/users/tok-main/toggle")
check("toggle rejects Main-synced users (409)", main_toggle.status_code == 409, str(main_toggle.status_code))
check("Main-synced user untouched", node.manager.users["tok-main"].enabled is True)

# 9. The toggle is gated by stream_users.edit, same as the Edit form.
state_before_denial = node.manager.users["tok-edit"].enabled
actor = node.PanelAccessUser(username="viewer_only", permissions=["stream_users.view"])
denied = client.post("/panel/users/tok-edit/toggle")
check("toggle without stream_users.edit is 403", denied.status_code == 403, str(denied.status_code))
check(
    "denied toggle left the user state untouched",
    node.manager.users["tok-edit"].enabled is state_before_denial,
)

if failures:
    print(f"FAIL: v14.18 Node playlist user toggle ({len(failures)} problem(s))")
    for item in failures:
        print(f"  - {item}")
    raise SystemExit(1)
print("PASS: v14.18 Node playlist users can be enabled/disabled from the list and the edit form")
