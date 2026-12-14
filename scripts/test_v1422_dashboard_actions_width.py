#!/usr/bin/env python3
"""v14.22 Dashboard channel actions (H/R/S) width contract test.

The Dashboard channel table's actions cell (`.dashboard-controls-cell`) is
140px wide with 10px side padding = 120px content. The actions container
(`.dashboard-channel-actions`) has `min-width:128px`, which exceeds the 120px
content box, so the container overflows the cell. The three icon buttons
(HTTP/Restart/Stop) are flex children with `flex:0 1 auto` and no `min-width`,
so the browser shrinks them to fit the 128px container: the H button (narrowest
content, ~17px of glyph) absorbed all the shrinkage and collapsed to a measured
12.32px wide while R and S kept their 38px.

Root cause: only `.channel-info-button.icon-only` carried `min-width:38px`.
`.channel-icon-button` (the class shared by H/R/S) had no minimum, so the flex
algorithm was free to shrink it below its `width:38px`.

The fix adds `min-width:38px` to the base `.channel-icon-button` rules in
`app/static/style.css` (the `width:40px;height:34px` rule and the
`width:38px;height:38px` rule) so no button can shrink below 38px regardless
of container width.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def media_blocks(css: str) -> dict[str, str]:
    """Extract @media blocks keyed by their condition, using brace-depth parsing."""
    blocks: dict[str, str] = {}
    i = 0
    n = len(css)
    while i < n:
        at = css.find("@media", i)
        if at < 0:
            break
        brace = css.find("{", at)
        if brace < 0:
            break
        cond = css[at + 6 : brace].strip()
        depth = 1
        j = brace + 1
        while j < n and depth > 0:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        blocks[cond] = css[brace + 1 : j - 1]
        i = j
    return blocks


def main() -> None:
    css = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")

    # 0. The release marker must ship so the staged updater can grep for it.
    assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in css, (
        "style.css lacks the v14.22 dashboard H-button min-width marker"
    )

    # 1. The base .channel-icon-button rule must carry min-width:38px so the
    #    H button cannot shrink below 38px when the actions container is
    #    narrower than its min-width:128px.
    base_rules = re.findall(r"\.channel-icon-button\{[^}]*\}", css)
    assert base_rules, "no base .channel-icon-button rule found"
    has_min_width = any("min-width:38px" in rule for rule in base_rules)
    assert has_min_width, (
        "base .channel-icon-button rule lacks min-width:38px; "
        "the H button shrinks to ~12px when the actions container overflows"
    )

    # 2. The min-width must be on the base rule (not only inside a max-width
    #    media query that does not apply at desktop widths).
    blocks = media_blocks(css)
    in_media = set()
    for _cond, body in blocks.items():
        for m in re.finditer(r"\.channel-icon-button\{[^}]*\}", body):
            in_media.add(m.group(0))
    base_only = [r for r in base_rules if r not in in_media]
    assert base_only, "no base .channel-icon-button rule outside media queries"
    assert any("min-width:38px" in r for r in base_only), (
        "min-width:38px is only inside a media query, not on the base rule"
    )

    # 3. Both base rules that set the button width must carry the minimum: the
    #    40x34 control-table rule and the 38x38 dashboard rule.
    width_40 = [r for r in base_only if "width:40px" in r]
    width_38 = [r for r in base_only if "width:38px" in r]
    assert width_40 and all("min-width:38px" in r for r in width_40), (
        "the width:40px .channel-icon-button rule lost min-width:38px"
    )
    assert width_38 and all("min-width:38px" in r for r in width_38), (
        "the width:38px .channel-icon-button rule lost min-width:38px"
    )

    # 4. The actions container must keep min-width:168px (three 38px buttons
    #    + two 8px gaps = 130px, plus room for the label text).
    assert ".dashboard-channel-actions{min-width:168px}" in css, (
        "dashboard-channel-actions min-width:168px contract changed"
    )

    # 5. v14.23: the CONTROLS column must be wide enough for the widest button
    # row: 4 buttons x 38px + 3 gaps x 8px = 176px of content, plus 10px side
    # padding = 196px. At 140px the row overflowed the cell by 16px and the
    # last (i) button hung 22px past the table edge.
    assert ".dashboard-control-table col.dash-col-controls{width:196px}" in css, (
        "dash-col-controls must be 196px to fit 4x38px buttons + 3x8px gaps + 20px padding"
    )
    assert "STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423" in css, (
        "style.css lacks the v14.23 controls-cell fit marker"
    )

    print("PASS: v14.22 dashboard channel actions width contract")


if __name__ == "__main__":
    main()
