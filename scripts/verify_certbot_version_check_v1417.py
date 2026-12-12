#!/usr/bin/env python3
"""v14.17 Certbot version check must compare stdout only (stderr isolation).

Regression: cryptography 51.x emits CryptographyDeprecationWarning lines on
stderr when Certbot imports its DSA helpers.  The installers captured
`certbot --version 2>&1` and exact-matched the merged string against
"certbot 5.7.0", so any stderr noise failed the install and rolled the node
runtime back (observed on a v14.16 node update, 2026-12-12).

Contract: for both live installers, running ensure_streamforge_certbot()
against a Certbot that writes warnings to stderr and the version line to
stdout must succeed and report the clean version line; stderr must never be
part of the comparison.
"""
from __future__ import annotations

import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLERS = ("scripts/install_node_agent.sh", "scripts/install.sh")

FAKE_CERTBOT = """#!/bin/sh
# Simulates Certbot 5.7.0 under cryptography 51.x: import-time warnings on
# stderr, version line on stdout.
echo "/opt/streamforge-certbot/lib/python3.12/site-packages/acme/crypto_util.py:80: CryptographyDeprecationWarning: DSA is deprecated and support will be removed in a future release. Use a more modern signature algorithm." >&2
echo "/opt/streamforge-certbot/lib/python3.12/site-packages/certbot/crypto_util.py:25: CryptographyDeprecationWarning: DSA is deprecated and support will be removed in a future release." >&2
echo "certbot 5.7.0"
"""


def extract_function(source: str, name: str) -> str:
    match = re.search(rf"^{name}\(\)\{{.*?^\}}", source, re.S | re.M)
    assert match, f"{name}() not found"
    return match.group(0)


def run_check(installer: str) -> subprocess.CompletedProcess:
    source = (ROOT / installer).read_text(encoding="utf-8")
    func = extract_function(source, "ensure_streamforge_certbot")
    with tempfile.TemporaryDirectory(prefix="sf-certbot-check-") as tmp:
        venv = Path(tmp) / "venv"
        (venv / "bin").mkdir(parents=True)
        certbot = venv / "bin" / "certbot"
        certbot.write_text(FAKE_CERTBOT, encoding="utf-8")
        certbot.chmod(certbot.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        harness = (
            f'STREAMFORGE_CERTBOT_VENV="{venv}"\n'
            "STREAMFORGE_CERTBOT_VERSION=5.7.0\n"
            f"{func}\n"
            "ensure_streamforge_certbot\n"
        )
        return subprocess.run(
            ["bash", "-c", harness],
            capture_output=True,
            text=True,
            timeout=60,
        )


errors = []
for installer in INSTALLERS:
    result = run_check(installer)
    if result.returncode != 0:
        errors.append(
            f"{installer}: exit {result.returncode} on warning-polluted stderr: "
            f"{(result.stderr or result.stdout).strip()[:200]}"
        )
        continue
    if "StreamForge isolated Certbot ready: certbot 5.7.0" not in result.stdout:
        errors.append(f"{installer}: unexpected success output: {result.stdout.strip()[:200]}")
    # The strict comparison must not merge stderr at all.
    source = (ROOT / installer).read_text(encoding="utf-8")
    if re.search(r'--version 2>&1"\s*\|\|', source):
        errors.append(f"{installer}: strict version check still merges stderr (2>&1)")
    # The Certbot venv must pin cryptography the same way requirements.txt
    # does (>=43,<47): 51.x deprecates DSA at Certbot import time and a
    # future cryptography will remove it outright, breaking Certbot import.
    if '"certbot==$STREAMFORGE_CERTBOT_VERSION" "cryptography>=43,<47"' not in source:
        errors.append(f"{installer}: certbot venv pip install must pin cryptography>=43,<47")

if errors:
    raise SystemExit("FAIL: v14.17 certbot version check contract: " + "; ".join(errors))
print("PASS: SI_SECRET_PASSWORD_9K2M4XQ7 certbot version checks compare stdout only; stderr warnings cannot fail the install")
