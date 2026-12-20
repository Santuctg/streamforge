#!/usr/bin/env python3
"""v14.32 expiry/time inputs must render at the same size as sibling fields.

The v14.30 anti-zoom rule pinned these three fields at font-size:16px while
every sibling input renders at 11px (measured in WebKit at a 390px iPhone
viewport), so on the phone the Node expiry box looked much bigger than its
neighbours - the user's screenshot complaint. iOS also draws the value inside
::-webkit-datetime-edit, which needs its own left-align.

Contract: the shipped rules carry the v14.32 marker (and keep the v14.30
markers the updater gates on), keep the phone padding + left align, add the
::-webkit-datetime-edit left-align/font-inherit, and must NOT contain
font-size:16px anywhere.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

CASES = {
    "app/templates/node_form.html": (
        '@media(max-width:760px){.node-expiry-section input[type="datetime-local"]{padding-top:0;padding-bottom:0;text-align:left}'
        '.node-expiry-section input[type="datetime-local"]::-webkit-datetime-edit{text-align:left;font-size:inherit}}',
    ),
    "app/templates/user_form.html": (
        '@media(max-width:760px){input[type="datetime-local"]{padding-top:0;padding-bottom:0;text-align:left}'
        'input[type="datetime-local"]::-webkit-datetime-edit{text-align:left;font-size:inherit}}',
    ),
    "app/templates/backups.html": (
        'input[type="time"]{padding-top:0;padding-bottom:0;text-align:left}'
        'input[type="time"]::-webkit-datetime-edit{text-align:left;font-size:inherit}',
    ),
}

# The staged updater still gates on the v14.30 markers; they must survive the
# v14.32 comment rewrite.
V1430_MARKERS = {
    "app/templates/node_form.html": "STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900",
    "app/templates/user_form.html": "STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900",
    "app/templates/backups.html": "STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900",
}

for path, rules in CASES.items():
    text = (ROOT / path).read_text(encoding="utf-8")
    assert "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432" in text, f"{path}: missing v14.32 marker"
    assert V1430_MARKERS[path] in text, f"{path}: lost the v14.30 updater gate marker"
    for rule in rules:
        assert rule in text, f"{path}: missing shipped rule {rule!r}"
    # Check the live CSS only - comments may mention the old value in prose.
    css_only = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    assert "font-size:16px" not in css_only, f"{path}: still pins 16px (bigger than sibling inputs)"

print("PASS: v14.32 expiry/time inputs match sibling fields (no 16px override, iOS datetime-edit left-aligned)")
