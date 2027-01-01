#!/usr/bin/env python3
"""v14.44 updater: opt-in channel-supervisor restart for command-changing releases.

The V1416 policy (never restart the channel supervisor) keeps running channels
alive across ordinary deploys — origin FFmpeg processes are the supervisor's
children, so a panel restart never disturbs them. But a release that changes
origin command lines (v14.43 added -rtsp_transport tcp) only applies to
channels spawned after a supervisor restart. The updater therefore exposes
STREAMFORGE_RESTART_SUPERVISOR=1 as an explicit opt-in; the default deploy
path must stay supervisor-free.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
version = (ROOT / "VERSION").read_text().strip()
compact = version.replace(".", "")
updater = ROOT / "scripts" / f"force_update_v{compact}.sh"
assert updater.is_file(), updater
text = updater.read_text(encoding="utf-8")


def check_supervisor_restart_is_optin():
    # The opt-in block: env flag + test-mode guard + try-restart (no-op when
    # the unit is absent, e.g. node-role installs).
    assert (
        'if [[ "${STREAMFORGE_RESTART_SUPERVISOR:-0}" == 1 && "$TEST" != 1 ]]; then'
        in text
    ), "opt-in guard missing"
    assert "systemctl try-restart streamforge-channel-supervisor || true" in text, (
        "try-restart line missing"
    )
    # Default policy stays: no unconditional supervisor restart anywhere.
    assert re.search(r"systemctl[ \t]+restart[ \t]+streamforge-channel-supervisor", text) is None, (
        "updater must never restart the channel supervisor without the opt-in flag"
    )
    # The V1416 zero-downtime policy comment stays carried.
    assert (
        "STREAMFORGE_V1416_RESTART_MAIN_WORKERS: never restart Nginx or supervisor."
        in text
    ), "V1416 zero-downtime policy comment missing"


check_supervisor_restart_is_optin()
print(
    "PASS: v14.44 updater restarts the channel supervisor only with "
    "STREAMFORGE_RESTART_SUPERVISOR=1 (V1416 zero-downtime default kept)"
)
