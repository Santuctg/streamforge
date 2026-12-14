#!/usr/bin/env python3
"""v14.19: the Node-local channel limit must reach the panel-serving process.

Main's Node form publishes `local_channel_limit`, the Node renders
"Add local channel" only when that allowance is positive (or the Node runs in
Independent mode), and `/api/v1/mode/sync` is where the value arrives.

Root cause under test: the installed Node runs STREAMFORGE_NODE_MODE=control
with the dedicated channel supervisor enabled (the default), so
`NODE_CHANNEL_OWNER` is False in the serving process. `sync_mode` forwards the
payload to the supervisor and then re-reads panel.json — but the supervisor only
ever held the new limit in memory and never wrote it to panel.json, while the
control process never executes the assignment at all. The panel therefore keeps
limit 0 forever, `can_add` stays false and the button never appears, no matter
how the allowance is set on Main.

Auth note: the Node panel session is issued by the Main panel, which no unit
test can reach, so `require_node_panel_user` is stubbed with a permission-aware
actor. The rendering, persistence and capacity code under test is production
code.
"""
from __future__ import annotations

import json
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
state_dir = tempfile.mkdtemp(prefix="sf-v1419-limit-")
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
for env_name in sorted(set(re.findall(r'getenv\("(STREAMFORGE_NODE_[A-Z_]*(?:ROOT|FILE|PATH|WEBROOT|DIR))"', source))):
    os.environ[env_name] = os.path.join(state_dir, env_name.lower())
os.environ["STREAMFORGE_GEOIP_SETTINGS_FILE"] = os.path.join(state_dir, "geo.json")
sys.path.insert(0, str(ROOT / "node_agent"))

import app as node  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

# The serving process is not the channel owner while the dedicated supervisor
# is enabled; run sync_mode here as the owner does so the persistence contract
# itself is what fails, not the RPC plumbing.
node.NODE_CHANNEL_OWNER = True

client = TestClient(node.app, follow_redirects=False)

PERMISSIONS = ["channels.view", "channels.create", "channels.edit"]
actor = node.PanelAccessUser(username="admin", permissions=list(PERMISSIONS))


def fake_require(request, permission="channels.view"):
    """Stand in for the Main-panel session gate, permission check included."""
    if permission and permission not in actor.permissions:
        raise node.HTTPException(403, "Permission denied")
    return actor


node.require_node_panel_user = fake_require


def render_channels() -> str:
    # load_access() may refresh aliases; the access middleware needs one.
    node.manager.panel_urls = ["http://testserver/panel"]
    response = client.get("/panel/manage/channels")
    if response.status_code != 200:
        raise AssertionError(f"channels page answered {response.status_code}")
    return response.text


# 1. The allowance Main publishes must land in the file the other Node
#    processes read. Without it the value lives in one process's memory only.
payload = node.ModeSyncPayload(
    independent_mode=False,
    desired_channel_keys=[],
    local_channel_limit=5,
    total_max_connections=0,
    categories=[],
)
node.manager.independent_mode = False
node.manager.sync_mode(payload)
try:
    panel_doc = json.loads(node.PANEL_FILE.read_text(encoding="utf-8"))
except (OSError, ValueError):
    # A missing panel.json is itself the defect: nothing ever wrote the field.
    panel_doc = {}
check(
    "mode sync persists local_channel_limit to panel.json",
    panel_doc.get("local_channel_limit") == 5,
    repr(panel_doc.get("local_channel_limit")),
)

# 2. A process that never saw the sync (the panel-serving control worker) must
#    recover the allowance through the same reload it performs after the
#    supervisor RPC and at startup: load_access() + load_users() (the latter is
#    what reads panel.json).
node.manager.local_channel_limit = 0
node.manager.load_access()
node.manager.load_users()
check(
    "panel process learns the allowance from panel.json",
    int(node.manager.local_channel_limit or 0) == 5,
    repr(node.manager.local_channel_limit),
)

# 3. With the allowance known, the page offers the button and shows the count.
page = render_channels()
check("channels page offers Add local channel", "Add local channel" in page)
check("allowance text shows the live count", "0 / 5" in page)

# 4. Capacity agrees with the rendered allowance: a fresh node under a positive
#    allowance is allowed to create, which is what the button promises.
try:
    node.enforce_local_channel_capacity()
    capacity_ok, capacity_detail = True, ""
except ValueError as exc:  # pragma: no cover - reported below
    capacity_ok, capacity_detail = False, str(exc)
check("capacity check accepts a fresh node under the allowance", capacity_ok, capacity_detail)

# 5. Regression guards: the two gates that must keep working unchanged.
node.manager.local_channel_limit = 0
node.manager.independent_mode = False
page = render_channels()
check(
    "no Add link while the Main Panel allows nothing",
    "Add local channel" not in page,
)
check(
    "page still explains creation is disabled",
    "creation disabled by Main Panel" in page,
)

node.manager.independent_mode = True
page = render_channels()
check("Independent mode still offers Add local channel", "Add local channel" in page)
node.manager.independent_mode = False

# 6. The permission gate: no channels.create, no button, even with an allowance.
node.manager.local_channel_limit = 5
actor = node.PanelAccessUser(username="viewer", permissions=["channels.view"])
page = render_channels()
check(
    "without channels.create the button stays hidden",
    "Add local channel" not in page,
)
actor = node.PanelAccessUser(username="admin", permissions=list(PERMISSIONS))

# 7. Marker so the release contract can find the change.
check(
    "STREAMFORGE_NODE_LOCAL_CHANNEL_LIMIT_PERSIST_V1419 marker present",
    "STREAMFORGE_NODE_LOCAL_CHANNEL_LIMIT_PERSIST_V1419" in source,
)

if failures:
    print(f"FAIL: v14.19 Node-local channel limit propagation ({len(failures)} problem(s))")
    for item in failures:
        print(f"  - {item}")
    raise SystemExit(1)
print("PASS: v14.19 Node-local channel limit reaches the panel process and unlocks Add local channel")
