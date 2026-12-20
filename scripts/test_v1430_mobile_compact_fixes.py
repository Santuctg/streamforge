#!/usr/bin/env python3
"""v14.30 phone-compact CSS contract tests (expiry inputs, option cards)."""
from __future__ import annotations

from pathlib import Path

from jinja2 import Environment

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / "VERSION").read_text(encoding="utf-8").strip() != "14.30":
    print("SKIP: v14.30 mobile compact test superseded by later release")
    raise SystemExit(0)


def template(relative: str) -> str:
    text = (ROOT / relative).read_text(encoding="utf-8")
    Environment().parse(text)  # the template must still be valid Jinja
    return text


# 1. Node edit form: expiry input left-aligned at 16px on phones only, and the
#    option-check cards drop the desktop-only 126px centering in the
#    single-column phone layout.
node_form = template("app/templates/node_form.html")
assert "STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900" in node_form
assert (
    '@media(max-width:760px){.node-expiry-section input[type="datetime-local"]'
    "{padding-top:0;padding-bottom:0;text-align:left;font-size:16px}}"
) in node_form
assert "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900" in node_form
assert (
    "@media(max-width:900px){.node-five-options-grid>.node-option-card.node-option-check"
    "{min-height:0!important;justify-content:flex-start!important;padding-block:12px!important}}"
) in node_form
# The desktop rules themselves must stay untouched (v2300 vertical centering).
assert "min-height:126px!important;" in node_form
assert "justify-content:center!important;" in node_form

# 2. Auto-install form: the identical v2300 check-card pattern gets the same
#    phone fix (this template was never in the updater FILES before v14.30).
node_install = template("app/templates/node_install.html")
assert "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900" in node_install
assert (
    "@media(max-width:900px){.node-install-five-options-grid>.node-install-option-card"
    ".node-install-option-check{min-height:0!important;justify-content:flex-start!important;"
    "padding-block:12px!important}}"
) in node_install
assert "min-height:126px!important;" in node_install

# 3. User edit form: the Expiry (UTC) datetime input gets the same phone fix.
user_form = template("app/templates/user_form.html")
assert "STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900" in user_form
assert (
    '@media(max-width:760px){input[type="datetime-local"]'
    "{padding-top:0;padding-bottom:0;text-align:left;font-size:16px}}"
) in user_form

# 4. Backups: both schedule time inputs get the phone fix.
backups = template("app/templates/backups.html")
assert "STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900" in backups
assert 'input[type="time"]{padding-top:0;padding-bottom:0;text-align:left;font-size:16px}' in backups

# 5. Node GeoIP/ASN: the 72px nowrap check rows compact and wrap on phones.
node_asn = template("app/templates/node_asn.html")
assert "STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900" in node_asn
assert (
    "#geoip-settings-form>label.check{min-height:0!important;min-width:0!important;"
    "max-width:none!important;width:100%!important;white-space:normal!important}"
) in node_asn
# The desktop row rules must stay (nowrap + fixed height on wide screens).
assert 'label.check span{display:block;white-space:nowrap!important;' in node_asn

# 6. The dead height override must not come back anywhere: the global
#    input{height:40px!important} rule in style.css outranks it, so a
#    non-important height:44px would silently do nothing and mislead.
for relative in ("app/templates/node_form.html", "app/templates/user_form.html"):
    assert 'input[type="datetime-local"]{height:' not in template(relative), relative
assert 'input[type="time"]{height:' not in backups

# 7. Every fix must be inside a mobile media query (desktop unchanged).
for relative, breakpoints in (
    ("app/templates/node_form.html", ("@media(max-width:760px)", "@media(max-width:900px)")),
    ("app/templates/node_install.html", ("@media(max-width:900px)",)),
    ("app/templates/user_form.html", ("@media(max-width:760px)",)),
    ("app/templates/backups.html", ("@media(max-width:760px)",)),
    ("app/templates/node_asn.html", ("@media(max-width:760px)",)),
):
    text = template(relative)
    for marker in (
        "STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900",
        "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900",
        "STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900",
        "STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900",
        "STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900",
    ):
        if marker in text:
            # The marker comment sits directly above its media query.
            index = text.index(marker)
            assert any(breakpoint in text[index:index + 400] for breakpoint in breakpoints), (
                f"{relative}: {marker} not followed by a mobile media query"
            )

print("PASS: v14.30 phone compact CSS contract (5 templates, mobile-only, desktop rules intact)")