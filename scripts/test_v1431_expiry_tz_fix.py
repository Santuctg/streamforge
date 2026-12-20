#!/usr/bin/env python3
"""v14.31 expiry +1/+2 month shortcut: wall-clock (BD) arithmetic, no UTC drift.

The old shortcut parsed the datetime-local value as browser-local time and wrote
back with Date#toISOString() (UTC), so in Bangladesh (UTC+6) every click shifted
the expiry 6 hours earlier (2026-12-18T06:00 +1 month -> 2027-01-18T00:00).
setMonth() also overflowed month-end dates (Jan 31 + 1 month -> Mar 3).

Extracts the REAL IIFE from node_form.html and runs it under node with a stub
DOM in two timezones; the wall-clock result must be identical in both.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from jinja2 import Environment

ROOT = Path(__file__).resolve().parents[1]

node_form = (ROOT / "app/templates/node_form.html").read_text(encoding="utf-8")
Environment().parse(node_form)  # the template must still be valid Jinja

# Extract the real shortcut IIFE — not a copy — so the test exercises shipped code.
block = re.search(
    r"// STREAMFORGE_NODE_SUBSCRIPTION_EXPIRY_V2400_JS\s*\(\(\) => \{.*?\}\)\(\);",
    node_form,
    re.S,
)
assert block, "expiry shortcut IIFE not found in node_form.html"
script = block.group(0)

node = shutil.which("node") or "/Users/Santu/.local/node/bin/node"
if not (Path(node).exists() or shutil.which(node)):
    print("SKIP: node runtime not available for expiry TZ test")
    raise SystemExit(0)

RUNNER = """
const src = require('fs').readFileSync(0, 'utf8');
const field = { value: process.argv[2] };
const clicks = {};
const buttons = ['+1 month', '+2 months', 'clear'].map((o) => ({
  dataset: { offset: o },
  addEventListener: (ev, fn) => { clicks[o] = fn; }
}));
global.document = {
  querySelector: () => field,
  querySelectorAll: () => buttons
};
eval(src);
clicks[process.argv[3]]();
process.stdout.write(String(field.value));
"""


def click(base: str, offset: str, tz: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(RUNNER)
        runner = f.name
    try:
        env = dict(os.environ, TZ=tz)
        out = subprocess.run(
            [node, runner, base, offset],
            input=script,
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
        )
        assert out.returncode == 0, f"node failed: {out.stderr}"
        return out.stdout
    finally:
        os.unlink(runner)


# 1. The reported bug: +1 month must keep 06:00 in Bangladesh time.
assert click("2026-12-18T06:00", "+1 month", "Asia/Dhaka") == "2027-01-18T06:00"

# 2. TZ-independence: a non-BD browser must produce the same wall-clock value.
assert click("2026-12-18T06:00", "+1 month", "America/New_York") == "2027-01-18T06:00"

# 3. +2 months from December crosses the year boundary correctly.
assert click("2026-12-18T06:00", "+2 months", "Asia/Dhaka") == "2027-02-18T06:00"

# 4. Month-end overflow: Jan 31 + 1 month clamps to Feb's last day.
assert click("2027-01-31T06:00", "+1 month", "Asia/Dhaka") == "2027-02-28T06:00"

# 5. clear empties the field (unchanged behaviour).
assert click("2026-12-18T06:00", "clear", "Asia/Dhaka") == ""

# 6. The fix must be present (marker above the rewritten shortcut IIFE).
assert "STREAMFORGE_EXPIRY_TZ_DRIFT_V1431" in node_form, "v14.31 TZ-drift fix marker missing"

print("PASS: v14.31 expiry shortcut is wall-clock (BD) arithmetic in all timezones")
