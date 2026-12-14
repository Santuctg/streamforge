#!/usr/bin/env python3
"""v14.23: Dashboard CONTROLS column fits all four action buttons.

The CONTROLS column (.dash-col-controls) was 140px wide with 10px side
padding = 120px of content, but the widest row (Stop + Restart + H + Info)
is 4 x 38px buttons + 3 x 8px gaps = 176px — a 56px overflow. v14.22's
min-width:38px stopped the buttons squishing, so instead they pushed past
the cell: the last (i) button hung 22px beyond the table edge and the cell
looked cut off. The column must now be 196px (176px content + 20px padding).

Asserts, against app/static/style.css:
 1. the v14.23 marker is present,
 2. the CONTROLS column width is exactly 196px,
 3. the v14.22 min-width:38px fix is still carried,
 4. the actions container keeps its 168px minimum,
 5. the column width sits on the base rule (not only inside a media query
    that never matches at desktop widths).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / "VERSION").read_text().strip() != "14.23":
    print("SKIP: v14.23 dashboard controls width contract")
    sys.exit(0)

css = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")

# 1. marker
assert "STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423" in css, (
    "style.css lacks the v14.23 controls-cell fit marker"
)

# 2. column width
assert ".dashboard-control-table col.dash-col-controls{width:196px}" in css, (
    "the CONTROLS column is not 196px; the four action buttons overflow the cell"
)

# 3. carried v14.22 fix
assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in css, (
    "style.css lost the v14.22 dashboard H-button min-width marker"
)
icon_rules = re.findall(r"\.channel-icon-button\{[^}]*\}", css)
assert icon_rules and any("min-width:38px" in r for r in icon_rules), (
    "base .channel-icon-button rule lacks min-width:38px; the H button squishes to ~12px"
)
assert "width:38px;min-width:38px" in css, (
    "the width:38px .channel-icon-button rule lost min-width:38px"
)

# 4. actions container minimum
assert ".dashboard-channel-actions{min-width:168px}" in css, (
    "dashboard-channel-actions min-width:168px contract changed"
)

# 5. the column width must be on the base rule, not only inside a media query
#    (an earlier attempt placed a fix only inside max-width blocks that never
#    match at desktop widths, so it silently did nothing).
def media_blocks(text: str) -> list[str]:
    """Return the raw bodies of every @media block (brace-depth parser)."""
    blocks: list[str] = []
    i = 0
    while True:
        start = text.find("@media", i)
        if start == -1:
            return blocks
        depth = 0
        j = text.find("{", start)
        if j == -1:
            return blocks
        k = j
        while k < len(text):
            if text[k] == "{":
                depth += 1
            elif text[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        blocks.append(text[j + 1 : k])
        i = k + 1

in_media = any(
    ".dashboard-control-table col.dash-col-controls{width:196px}" in block
    for block in media_blocks(css)
)
base_rule = ".dashboard-control-table col.dash-col-controls{width:196px}" in css
assert base_rule and not in_media, (
    "the 196px CONTROLS column width must sit on the base rule, "
    "not only inside a media query that never matches at desktop widths"
)

print("PASS: v14.23 dashboard CONTROLS column fits all four action buttons (196px)")
