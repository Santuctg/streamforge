#!/usr/bin/env python3
"""v14.21: Main channel Info/Log direct actions buttons must fit their column."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
if "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in source:
    print("SKIP: v14.21 compact-actions layout superseded by v14.24 full-width visible metrics")
    raise SystemExit(0)

failures: list[str] = []

def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"  ok  {name}")
    else:
        failures.append(f"{name}{(' :: ' + detail) if detail else ''}")
        print(f" FAIL {name}{(' :: ' + detail) if detail else ''}")

# Extract the whole 901-1500px media block (brace-counted: nested rules end early
# for a naive [^}]+ regex).
def media_blocks(src: str, header: str) -> list[str]:
    """Return every media block body for `header` (brace-counted; nested rules
    end a naive [^}]+ regex early, and this header appears more than once)."""
    blocks: list[str] = []
    idx = 0
    while True:
        start = src.find(header, idx)
        if start < 0:
            return blocks
        i = src.find("{", start)
        if i < 0:
            return blocks
        depth = 0
        end = -1
        for j in range(i, len(src)):
            if src[j] == "{":
                depth += 1
            elif src[j] == "}":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        if end < 0:
            return blocks
        blocks.append(src[i + 1 : end])
        idx = end + 1

blocks = media_blocks(source, "@media (min-width:901px) and (max-width:1500px)")
check("found 901-1500px media block", bool(blocks), str(len(blocks)))
# The colgroup width rules live in the block that defines the col width rule
# (the earlier block only mentions col.node-col-more inside a comment).
media_block_text = next(
    (b for b in blocks if re.search(r"col\.node-col-more\{width:", b)), ""
)

# Check col.node-col-more width in that block. Geometry: the narrowest laptop
# viewport (901px) gives the table ~775px; the cell must hold two fixed 38px
# buttons + a 7px gap (83px) plus 6px side padding each edge = 95px, i.e.
# 95/775 = 12.3% of the table.
col_more_match = re.search(r'\.node-col-more\{width:([\d.]+)%!important\}', media_block_text)
check("col.node-col-more is defined in laptop media block", bool(col_more_match))
if col_more_match:
    w = float(col_more_match.group(1))
    check(
        "col.node-col-more width >= 12.3% (95px content box at the 901px minimum)",
        w >= 12.3,
        f"{w}%"
    )

# The actions cell must also shed its default 10px side padding at laptop
# widths, otherwise the two buttons have only cellWidth-20px to live in.
pad_match = re.search(
    r"\.node-more-cell\{padding-left:6px!important;padding-right:6px!important\}",
    media_block_text,
)
check(
    "actions cell side padding reduced to 6px in laptop media block",
    bool(pad_match),
)

# Check .node-direct-more-actions .compact-control flex-shrink or min-width
btn_css = re.search(r'\.node-direct-more-actions \.compact-control\{[^}]*\}', source)
check("found .node-direct-more-actions .compact-control rule", bool(btn_css))
if btn_css:
    rule = btn_css.group(0)
    check(
        "direct action buttons do not shrink below 38px (flex-shrink:0 or min-width:38px)",
        "flex:0 0 38px" in rule or "min-width:38px" in rule or "flex-shrink:0" in rule,
        rule
    )

if failures:
    print(f"FAIL: v14.21 Node main actions column width ({len(failures)} problem(s))")
    for item in failures:
        print(f"  - {item}")
    raise SystemExit(1)
print("PASS: v14.21 Main channel direct actions (Info/Log) buttons fit their column without squishing or overlapping")
