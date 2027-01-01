#!/usr/bin/env python3
"""v14.45 Node Updates mobile contract: scroll-table re-assert + Advanced slot."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
template = (ROOT / "app/templates/node_updates.html").read_text(encoding="utf-8")

errors: list[str] = []


def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


# STREAMFORGE_V1445_HISTORARY_CARRY_FORWARD:
# v14.45's mobile Node Updates layout is a permanent compatibility contract.
# Later releases keep the scroll table, the mobile Advanced slot and the
# v12.58-v12.60 update-center structure.
require("STREAMFORGE_NODE_UPDATE_MOBILE_V1445" in template, "v14.45 mobile marker missing")

# Task 1: the table must stay a scroll table — the global <=700px
# table-to-card rule converts it into label-less stacked rows because its
# tds carry no data-label (same re-assert pattern Channels/log-table use).
require(
    ".node-update-table{display:table!important" in template,
    "node-update-table display:table re-assert missing",
)
require(
    ".node-update-table thead{display:table-header-group!important}" in template,
    "thead re-show missing",
)
require(
    ".node-update-table tbody{display:table-row-group!important}" in template,
    "tbody re-assert missing",
)
require(
    re.search(r"\.node-update-table tbody tr td::before\{content:none!important", template)
    is not None,
    "td::before label gutter kill missing",
)
require(
    ".node-update-table tbody tr td{" in template and "display:table-cell!important" in template,
    "td table-cell re-assert missing",
)
require("min-width:980px!important" in template, "single-scroll min-width missing")

# Pre-existing contracts must stay (full checks live in the v1258-60 tests).
for marker in (
    "STREAMFORGE_NODE_UPDATE_CENTER_CLEANUP_V1258",
    "STREAMFORGE_NODE_UPDATE_UI_SPACING_V1259",
    "STREAMFORGE_NODE_INLINE_UPDATE_LOG_V1260",
):
    require(marker in template, f"{marker} missing")

# Task 2: mobile Advanced slot (A2) — the panel moves full-width below the
# table on phones; the grid keeps its identity so polling still finds it.
require("data-mobile-panel-slot" in template, "mobile panel slot missing")
require(template.count("data-mobile-panel-slot") >= 2, "slot must be referenced in markup and JS")
require("data-advanced-grid" in template, "advanced grid data attribute missing")
require("matchMedia('(max-width:760px)')" in template, "mobile matchMedia check missing")
require("advancedGrids" in template, "grid map missing")
require(
    re.search(r"closeOtherRows|others\.forEach|forEach\(.*setAdvanced\(other", template)
    is not None,
    "mobile accordion (close other panels) missing",
)
require(
    re.search(r"mobileQuery\.addEventListener\('change'|matchMedia\(.*\)\.addEventListener", template)
    is not None,
    "resize/rotate re-home listener missing",
)
require(
    re.search(
        r"advancedGrids\.get\([^)]+\)\?\.querySelectorAll\('\[data-node-inline-update-trigger\] button'\)",
        template,
    )
    is not None,
    "inline-update buttons must be queried via the grid map",
)

if errors:
    for error in errors:
        print(f"FAIL: {error}")
    sys.exit(1)

print("PASS: v14.45 node updates mobile contract (scroll table re-assert)")
