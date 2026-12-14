#!/usr/bin/env python3
"""v14.24: Node Channels keeps all metric columns visible at laptop widths.

Regression: the 901-1500px media queries hid Stream info, Video, Audio,
Speed and FPS (zero-size cells, hidden children, collapsed colgroup tracks),
so running channels showed no resolution/codec/speed/FPS on laptop screens.
The columns must stay rendered; the full 1428px table scrolls inside its
wrapper instead of disappearing or widening the page.

Source-contract test (no app import): inspects the CSS in node_agent/app.py.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f" ok {name}")
    else:
        failures.append(f"{name}{(' :: ' + detail) if detail else ''}")
        print(f" FAIL {name}{(' :: ' + detail) if detail else ''}")


METRIC_CLASSES = (
    "node-stream-summary", "node-codec", "node-speed-cell", "node-fps-cell",
)
METRIC_COLS = ("stream", "video", "audio", "speed", "fps")


def laptop_media_blocks(body: str) -> list[str]:
    blocks: list[str] = []
    start = 0
    while True:
        index = body.find("@media", start)
        if index < 0:
            break
        brace = body.find("{", index)
        if brace < 0:
            break
        depth, cursor = 0, brace
        while cursor < len(body):
            if body[cursor] == "{":
                depth += 1
            elif body[cursor] == "}":
                depth -= 1
                if depth == 0:
                    break
            cursor += 1
        condition = body[index:brace]
        if "min-width:901px" in condition and "max-width:1500px" in condition:
            blocks.append(body[brace + 1:cursor])
        start = cursor + 1
    return blocks


blocks = laptop_media_blocks(source)
check("page carries a 901-1500px laptop media block", len(blocks) >= 1, str(len(blocks)))
laptop_css = "\n".join(blocks)
rules = re.findall(r"([^{}]+)\{([^{}]*)\}", laptop_css)

HIDING = (
    (re.compile(r"display\s*:\s*none"), "display:none"),
    (re.compile(r"font-size\s*:\s*0"), "font-size:0"),
    (re.compile(r"line-height\s*:\s*0"), "line-height:0"),
    (re.compile(r"padding\s*:\s*0(?:px)?\s*!important"), "padding:0"),
    (re.compile(r"visibility\s*:\s*collapse"), "visibility:collapse"),
    (re.compile(r"width\s*:\s*0(?:px)?\s*!important"), "width:0"),
)

for selector, declaration in rules:
    if ".node-manage-channel-table" not in selector:
        continue
    if any(cls in selector for cls in METRIC_CLASSES):
        for pattern, label in HIDING:
            check(
                f"laptop rule does not hide {selector.strip()[:60]} ({label})",
                not pattern.search(declaration),
                declaration.strip()[:120],
            )

for col in METRIC_COLS:
    check(
        f"laptop CSS does not collapse col.node-col-{col}",
        not any(
            f"col.node-col-{col}" in selector
            and (
                re.search(r"visibility\s*:\s*collapse", declaration)
                or re.search(r"width\s*:\s*0(?:px)?\s*!important", declaration)
            )
            for selector, declaration in rules
        ),
    )

check(
    "laptop CSS never collapses the manage table to min-width:0",
    not any(
        ".node-manage-channel-table" in selector
        and re.search(r"min-width\s*:\s*0(?:px)?\s*!important", declaration)
        for selector, declaration in rules
    ),
)
check(
    "laptop CSS never disables the metric table's horizontal overflow",
    not any(
        ".node-channel-table-wrap" in selector
        and re.search(r"overflow-x\s*:\s*hidden", declaration)
        for selector, declaration in rules
    ),
)
check(
    "base Node channel table retains the full 1428px metric layout",
    bool(re.search(r"\.node-channel-control-table\{[^}]*min-width:1428px!important", source)),
)
check(
    "base table wrapper supports horizontal scrolling",
    bool(re.search(r"\.node-channel-table-wrap\{[^}]*overflow-x:auto", source)),
)
check(
    "v14.24 visibility regression marker is present",
    "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in source,
)
for cls in METRIC_CLASSES:
    check(
        f"row markup still renders {cls}",
        f'class="{"node-mono " if cls.endswith("cell") else ""}{cls}' in source
        or f'class="{cls}' in source,
    )

if failures:
    print(f"FAIL: v14.24 Node Channels metric columns visible ({len(failures)} problem(s))")
    for item in failures:
        print(f" - {item}")
    raise SystemExit(1)
print("PASS: v14.24 Node Channels keeps Stream info, Video, Audio, Speed and FPS visible with in-table scrolling")
