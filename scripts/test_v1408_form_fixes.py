"""STREAMFORGE_V1408_FORM_FIXES_CONTRACT: channel editor form fixes.

- The failback checkbox must stay a small square (the compact-row field sizing
  used to stretch it into a tall green pill).
- Name, Channel No. and Slug share one grid row on desktop widths.
- The leftover "Custom playlist hierarchy" order note is gone from the
  playlist form.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
style = (ROOT / "app/static/style.css").read_text(encoding="utf-8")
node = (ROOT / "node_agent/app.py").read_text(encoding="utf-8")
form = (ROOT / "app/templates/channel_form.html").read_text(encoding="utf-8")
playlist_form = (ROOT / "app/templates/playlist_form.html").read_text(encoding="utf-8")

checks = []


def check(name, ok):
    checks.append((name, ok))
    assert ok, name


check("main square tick marker", "STREAMFORGE_FAILBACK_SQUARE_TICK_V1408" in style)
check("main one-line identity marker", "STREAMFORGE_IDENTITY_ONE_LINE_V1408" in style)
check("square tick rule sized 16x16", "width:16px!important;\n  height:16px!important;\n  min-height:16px!important;\n  padding:0!important;\n  flex:0 0 auto!important;" in style)
check("identity rule spans 4 columns", "grid-column:span 4;" in style)
check("identity rule desktop only", "@media(min-width:981px){\n  .channel-editor-form .form-grid>label:has(>input[name=\"name\"])," in style)
check("node square tick marker", "STREAMFORGE_FAILBACK_SQUARE_TICK_V1408" in node)
check("failback checkbox still in channel form", 'name="failback_enabled"' in form)
check("playlist hierarchy note removed", "Custom playlist hierarchy" not in playlist_form)
check("playlist note css classes unused in templates", "playlist-global-order-note" not in playlist_form)

print("PASS: v14.08 channel form fixes (square failback tick, one-line identity row, order note removed)")
