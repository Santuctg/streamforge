#!/usr/bin/env python3
"""v14.20: hidden secondary columns must stay inside their table row.

Symptom (user screenshot, Node panel Channels page at a laptop viewport):
the table ends with an empty, header-less strip and the per-row actions
button (⋮) floats inside it, separated from Controls by a stray divider.

Root cause: between 901px and 1500px the secondary cells
(`node-stream-summary`, `node-codec`, `node-speed-cell`, `node-fps-cell`) are
hidden with `display:none`. A `display:none` cell is not generated at all, so
the remaining cells of the row are laid out against the *next* column: the
trailing `node-more-cell` shifts left into the collapsed `node-col-stream`
track (0px wide, its content overflowing) while `col.node-col-more` (5%) keeps
its track with no cell in it — the empty strip.

Contract: those cells must remain table-cells (zero width, content hidden)
so every row keeps one cell per column, and the colgroup tracks must still
collapse.

Auth note: the Node panel session is issued by the Main panel, which no unit
test can reach, so `require_node_panel_user` is stubbed with a permission-aware
actor. The page under test is production code.
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
current_node_source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
if "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in current_node_source:
    print("SKIP: v14.20 hidden-cell layout superseded by v14.24 visible metric columns")
    raise SystemExit(0)

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"  ok  {name}")
    else:
        failures.append(f"{name}{(' :: ' + detail) if detail else ''}")
        print(f" FAIL {name}{(' :: ' + detail) if detail else ''}")


# --- boot the Node app against throwaway state --------------------------
state_dir = tempfile.mkdtemp(prefix="sf-v1420-colshift-")
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
for env_name in sorted(set(re.findall(r'getenv\("(STREAMFORGE_NODE_[A-Z_]*(?:ROOT|FILE|PATH|WEBROOT|DIR))"', source))):
    os.environ[env_name] = os.path.join(state_dir, env_name.lower())
os.environ["STREAMFORGE_GEOIP_SETTINGS_FILE"] = os.path.join(state_dir, "geo.json")
sys.path.insert(0, str(ROOT / "node_agent"))

import app as node  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

node.NODE_CHANNEL_OWNER = True
client = TestClient(node.app, follow_redirects=False)

PERMISSIONS = ["channels.view", "channels.create", "channels.edit", "channels.start",
               "channels.stop", "channels.restart", "channels.playback"]
actor = node.PanelAccessUser(username="admin", permissions=list(PERMISSIONS))


def fake_require(request, permission="channels.view"):
    if permission and permission not in actor.permissions:
        raise node.HTTPException(403, "Permission denied")
    return actor


node.require_node_panel_user = fake_require

now = time.time()
for index, (key, name, owner) in enumerate([
    ("ch-one", "Sports 1", "local"),
    ("ch-two", "T sports L - Sports 1", "main"),
], start=1):
    cfg = node.ChannelConfig(
        key=key, name=name, slug=key, input_url="rtmp://example.com/live/stream",
        video_codec="h264", video_bitrate="2500k", audio_codec="aac", audio_bitrate="128k",
        fps=25, output_type="hls", catalog_owner=owner, channel_no=index, display_id=index,
    )
    rt = node.Runtime(cfg)
    rt.status = "running"
    rt.desired_running = True
    rt.started_at = now - 2100
    rt.updated_at = now
    rt.bitrate_kbps = 4141
    rt.speed_x = 0.56
    rt.live_width = 1920
    rt.live_height = 1080
    rt.live_fps = 25.0
    node.manager.channels[key] = rt

node.manager.local_channel_limit = 3
node.manager.panel_urls = ["http://testserver/panel"]

page = client.get("/panel/manage/channels")
if page.status_code != 200:
    raise SystemExit(f"channels page answered {page.status_code}")
html = page.text

CELL_CLASSES = ("node-stream-summary", "node-codec", "node-speed-cell", "node-fps-cell")


def rules(body: str) -> list[tuple[str, str]]:
    return [(sel.strip(), decl.strip()) for sel, decl in re.findall(r"([^{}]+)\{([^{}]*)\}", body)]


def is_cell_rule(selector: str) -> bool:
    """True when the selector targets the cell itself, not its children."""
    for part in (p.strip() for p in selector.split(",")):
        for cls in CELL_CLASSES:
            if part.endswith("." + cls):
                return True
    return False


# Blocks whose *condition* carries both bounds of the laptop range.
laptop_blocks = []
start = 0
while True:
    index = html.find("@media", start)
    if index < 0:
        break
    brace = html.find("{", index)
    depth, cursor = 0, brace
    while cursor < len(html):
        if html[cursor] == "{":
            depth += 1
        elif html[cursor] == "}":
            depth -= 1
            if depth == 0:
                break
        cursor += 1
    condition = html[index:brace]
    if "min-width:901px" in condition and "max-width:1500px" in condition:
        laptop_blocks.append(html[brace + 1:cursor])
    start = cursor + 1

check("page carries a 901-1500px laptop media block", bool(laptop_blocks), str(len(laptop_blocks)))

cell_rules = [(sel, decl) for block in laptop_blocks for sel, decl in rules(block) if is_cell_rule(sel)]
check("secondary cells are addressed in that block", bool(cell_rules), str(len(cell_rules)))

shifted = [sel for sel, decl in cell_rules if re.search(r"display\s*:\s*none", decl)]
check(
    "no hidden cell is removed from the row with display:none",
    not shifted,
    "; ".join(shifted),
)

zeroed = [sel for sel, decl in cell_rules if re.search(r"padding\s*:\s*0", decl)]
check(
    "hidden cells are zero-padded instead of removed",
    len(zeroed) == len(cell_rules),
    f"{len(zeroed)}/{len(cell_rules)}",
)

child_rules = [
    sel for block in laptop_blocks for sel, decl in rules(block)
    if re.search(r">\s*\*", sel) and re.search(r"display\s*:\s*none", decl)
    and any(cls in sel for cls in CELL_CLASSES)
]
check("hidden cells keep their children out of view", bool(child_rules), str(child_rules))

collapsed = [
    sel for block in laptop_blocks for sel, decl in rules(block)
    if "col.node-col-stream" in sel and re.search(r"width\s*:\s*0", decl)
]
check("colgroup tracks for hidden columns still collapse", bool(collapsed))

# The trailing actions cell must stay mapped to its own (last) column: in the
# markup it has to follow the FPS cell of the same row.
rows = re.findall(r"<tr\b.*?</tr>", html, flags=re.S)
data_rows = [r for r in rows if 'class="node-more-cell"' in r]
check("every channel row still renders its actions cell", bool(data_rows), f"{len(data_rows)}/{len(rows)}")
ordered = [
    r for r in data_rows
    if re.search(r'class="[^"]*\bnode-fps-cell\b', r)
    and re.search(r'class="[^"]*\bnode-fps-cell\b', r).start() < r.find('class="node-more-cell"')
]
check(
    "actions cell follows the FPS cell inside each row",
    len(ordered) == len(data_rows) and bool(data_rows),
    f"{len(ordered)}/{len(data_rows)}",
)

check(
    "STREAMFORGE_NODE_HIDDEN_CELLS_STAY_IN_ROW_V1420 marker present",
    "STREAMFORGE_NODE_HIDDEN_CELLS_STAY_IN_ROW_V1420" in source,
)

if failures:
    print(f"FAIL: v14.20 Node channel hidden-cell column shift ({len(failures)} problem(s))")
    for item in failures:
        print(f"  - {item}")
    raise SystemExit(1)
print("PASS: v14.20 hidden secondary cells stay in their row, no empty strip, actions cell keeps its column")
