#!/usr/bin/env python3
"""v14.40: player fullscreen rules must apply in Firefox (RED first).

Firefox does not implement the :-webkit-full-screen pseudo-class, and CSS
selector lists are NOT forgiving: one unsupported selector invalidates the
whole list. `.watch-frame:fullscreen,.watch-frame:-webkit-full-screen{...}`
was therefore silently dropped in Firefox — the fullscreen stage kept its
20px border-radius and the inline 68vh..82vh video box (letterboxed bands
left/right/bottom) while Chrome/Safari applied the same rule (operator
report 2026-12-29: rounded corner persists in Firefox, Chrome fine, on
BOTH the Main player page and the Node player).

Contract: in both mirrors every selector list that carries
`:-webkit-full-screen` must be split from the standard `:fullscreen`
selectors into its own rule, so the standardized rules parse everywhere
and the WebKit-prefixed ones keep working in Chrome/Safari.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER_HTML = ROOT / "app" / "templates" / "player.html"
NODE_PY = ROOT / "node_agent" / "app.py"

failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))
        failures.append(name)


def style_lines(path):
    """Lines that declare a watch-frame fullscreen rule."""
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if "watch-frame" in line and "full-screen" in line.replace(
                ":fullscreen", "full-screen"):
            out.append((n, line))
    return out


def main():
    for label, path in (("main", PLAYER_HTML), ("node", NODE_PY)):
        check(f"{label} player file present", path.is_file(), str(path))
        if not path.is_file():
            continue
        lines = style_lines(path)

        # 1. No selector list may mix :fullscreen with :-webkit-full-screen:
        #    Firefox drops the whole list when it hits the unsupported pseudo.
        mixed = [(n, ln) for n, ln in lines
                 if ":fullscreen" in ln and ":-webkit-full-screen" in ln]
        check(f"{label} no selector list mixes :fullscreen with "
              f":-webkit-full-screen",
              not mixed,
              f"line {mixed[0][0]}: {mixed[0][1].strip()[:120]}"
              if mixed else "")

        # 2. The standard :fullscreen rules exist as their own lines.
        frame_rules = [ln for _, ln in lines
                       if ".watch-frame:fullscreen" in ln
                       and ":-webkit-full-screen" not in ln]
        check(f"{label} split .watch-frame:fullscreen rule resets radius",
              any("border-radius:0" in ln for ln in frame_rules),
              str(frame_rules)[:200])
        video_rules = [ln for _, ln in lines
                       if ".watch-frame:fullscreen video" in ln
                       and ":-webkit-full-screen" not in ln]
        check(f"{label} split .watch-frame:fullscreen video rule fills stage",
              any("height:100%" in ln and "min-height:0" in ln
                  for ln in video_rules),
              str(video_rules)[:200])

        # 3. The WebKit-prefixed variants survive as their own rules
        #    (Chrome/Safari must keep the same behavior).
        webkit_rules = [ln for _, ln in lines if ":-webkit-full-screen" in ln]
        check(f"{label} split :-webkit-full-screen rules kept",
              len(webkit_rules) >= 2, str(webkit_rules)[:200])

    if failures:
        print(f"FAIL: v14.40 player fullscreen — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.40 player fullscreen")


if __name__ == "__main__":
    main()
