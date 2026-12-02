"""Legacy order editors are read-only views of the global order."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
main = (ROOT / "app/main.py").read_text(encoding="utf-8")
playlist_order = (ROOT / "app/templates/playlist_order.html").read_text(encoding="utf-8")
category_channels = (ROOT / "app/templates/category_channels.html").read_text(encoding="utf-8")
user_form = (ROOT / "app/templates/user_form.html").read_text(encoding="utf-8")

failures: list[str] = []

# The sync call is gone (the def itself may remain defined but unused).
call_sites = [
    line for line in main.splitlines()
    if "sync_main_channel_catalogue_order(" in line and not line.lstrip().startswith("def ")
]
if call_sites:
    failures.append(f"app/main.py still calls sync_main_channel_catalogue_order(: {call_sites[0].strip()!r}")

# No attribute assignments to user.playlist_order remain.
if "user.playlist_order =" in main:
    failures.append("app/main.py still contains 'user.playlist_order =' assignments")

# playlist_order.html explains the global order and shows the read-only list.
if "Channel order is global (Channel No.)" not in playlist_order:
    failures.append("playlist_order.html missing 'Channel order is global (Channel No.)' text")
if "global-channel-list" not in playlist_order:
    failures.append("playlist_order.html missing global-channel-list")

# category_channels.html and user_form.html use the read-only list pattern.
for name, text in (("category_channels.html", category_channels), ("user_form.html", user_form)):
    if "global-channel-list" not in text:
        failures.append(f"{name} missing global-channel-list")

# All three templates receive ordered_channels= from their render paths.
if '"ordered_channels": ordered_playlist_channels(playlist)' not in main:
    failures.append("playlist_hierarchy_context does not pass ordered_channels=")
lines = main.splitlines()
for template in ("playlist_order.html", "category_channels.html", "user_form.html"):
    if template == "playlist_order.html":
        continue  # checked via playlist_hierarchy_context above
    hits = [index for index, line in enumerate(lines) if f'"{template}"' in line]
    if not hits:
        failures.append(f"no render call found for {template}")
        continue
    for index in hits:
        window = "\n".join(lines[index:index + 20])
        if "ordered_channels=" not in window:
            failures.append(f"render of {template} (line {index + 1}) does not pass ordered_channels=")

if failures:
    for failure in failures:
        print(f"FAIL: {failure}")
    raise SystemExit(1)
print("PASS: legacy order editors are read-only views of the global order")
