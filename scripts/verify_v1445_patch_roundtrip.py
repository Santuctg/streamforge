#!/usr/bin/env python3
"""v14.45 Node Updates mobile release contract."""
from pathlib import Path
from jinja2 import Environment

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / "VERSION").read_text().strip() != "14.45":
    print("SKIP: v14.45 release round-trip")
    raise SystemExit(0)

# --- Carried help-text info buttons (v13.18) --------------------------------
MARKER = "STREAMFORGE_HELP_TEXT_INFO_BUTTONS_V1318"
style = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert style.count("{") == style.count("}"), "style.css braces unbalanced"
for marker in (
    MARKER,
    "STREAMFORGE_COLLAPSED_FOOTER_DEVICE_INDEPENDENT_CENTER",
    "position:fixed!important", "left:9.5px!important", "width:56px!important",
    "body .sf-help-source{display:none!important}",
    "body .sf-help-bubble.sf-help-bubble{",
    "body .sf-help-btn.sf-help-btn{",
    "min-height:15px",
    "z-index:20000",
):
    assert marker in style, marker
for marker in (
    "STREAMFORGE_THEME_COLOR_TOKENS_V1349",
    ":root[data-theme=\"light\"]{",
    "--sf-bg-0b1118:#0b1118",
    "--sf-bd-304156:#304156",
    "--sf-fg-edf4fb:#edf4fb",
    "--sf-bg-0b1118:#ffffff",
    "--sf-fg-edf4fb:#172535",
):
    assert marker in style, marker
app_js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
for marker in (
    MARKER,
    "btn.type = 'button'",
    "event.preventDefault()",
    "event.stopPropagation()",
    "SOURCE_CLASS = 'sf-help-source'",
    "BUBBLE_CLASS = 'sf-help-bubble'",
    "sf-help-standalone",
    "role', 'tooltip'",
    "data-destination-help",
):
    assert marker in app_js, marker

# --- SMS integration still intact ------------------------------------------
manager = (ROOT / "app" / "notification_manager.py").read_text(encoding="utf-8")
for marker in ("STREAMFORGE_V1312_EXACT_UI_TEMPLATE_FIX", "contact_phone", "sms.maestro.com.bd", "DEFAULT_SMS_USER_BODY", "DEFAULT_SMS_NODE_BODY"):
    assert marker in manager, marker
for path in ("app/models.py", "app/db.py", "app/main.py", "app/templates/notifications.html"):
    text = (ROOT / path).read_text(encoding="utf-8")
    assert "sms_notifications" in text or "SMS" in text, path
node_form = (ROOT / "app/templates/node_form.html").read_text(encoding="utf-8")
for marker in ("STREAMFORGE_V1312_NODE_OWNER_SINGLE_ROW", "node-owner-notification-row"):
    assert marker in node_form, marker
assert 'render_template(sms.user_body, values)' in manager

# --- Version and updater wiring -------------------------------------------
for path in ("VERSION", "node_agent/VERSION"):
    assert (ROOT / path).read_text().strip() == "14.45", path

updater = (ROOT / "scripts" / "force_update_v1445.sh").read_text(encoding="utf-8")
for marker in (
    "STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER",
    "STREAMFORGE_V1429_INSTALLER_SHIP",
    "STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417",
    "app/static/app.js",
    "app/static/style.css",
    "STREAMFORGE_V1416_STATIC_CACHE",
    "sync_main_static_cache.py",
    "STREAMFORGE_V1430_MOBILE_COMPACT_UPDATER",
    "STREAMFORGE_V1431_EXPIRY_TZ_UPDATER",
    "STREAMFORGE_EXPIRY_TZ_DRIFT_V1431",
    "STREAMFORGE_V1435_WORKER_STATS_UPDATER",
    "STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER",
    "STREAMFORGE_V1432_EXPIRY_SIZE_UPDATER",
    "STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE",
    "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
    "13.01|13.02|13.03|13.04|13.05|13.06|13.07|13.08|13.09|13.10|13.11|13.12|13.13|13.14|13.15|13.16|13.17|13.18|13.19|13.20|13.21|13.22|13.23|13.24|13.25|13.26|13.27|13.28|13.29|13.30|13.31|13.32|13.33|13.34|13.35|13.36|13.37|13.38|13.39|13.40|13.41|13.42|13.43|13.44|13.45|13.46|13.47|13.48|13.49|13.50|13.51|13.52|13.53|13.54|13.55|13.56|13.57|13.58|13.59|13.60|13.61|13.62|13.63|13.64|13.65|13.66|13.67|13.68|13.69|13.70|13.71|13.72|13.73|13.74|13.75|13.76|13.77|13.78|13.79|13.80|13.81|13.82|13.83|13.84|13.85|13.86|13.87|13.88|13.89|13.90|13.91|13.92|13.93|13.94|13.95|13.96|13.97|13.98|13.99|14.00|14.01|14.02|14.03|14.04|14.05|14.06|14.07|14.08|14.09|14.10|14.11|14.12|14.13|14.14|14.15|14.16|14.17|14.18|14.19|14.20|14.21|14.22|14.23|14.24|14.25|14.26|14.27|14.28|14.29|14.30|14.31|14.32|14.33|14.34|14.35|14.36|14.37|14.38|14.39|14.40|14.41|14.42|14.43|14.44|14.45)",
    "contact_phone",
    "sms_notifications",
    "sms.maestro.com.bd",
    'OLD_NODE_BLOB="962166b491fb0b81e2575fa7a49c1f00a11573bc"',
    'LEGACY_NODE_BLOB="748cd4319e0e6b101f83efddf1b0b670964b0f42"',
    'NEW_NODE_BLOB="691c81417a10925a099e9639c5b73a0b1a28a101"',
    MARKER,
):
    assert marker in updater, marker
assert "systemctl restart nginx" not in updater
assert "force_update_v1445.sh" in (ROOT / "scripts" / "update.sh").read_text(encoding="utf-8")

staging = (ROOT / "scripts" / "verify_release_updater_staging.py").read_text(encoding="utf-8")

# --- Release notes, changelog and docs ------------------------------------
notes = (ROOT / "release-notes" / "v14.45.md").read_text(encoding="utf-8")
assert "streamforge-update --force /root/streamforge-14.45.zip" in notes

changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
assert changelog.startswith("## 14.45 - ")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
assert "releases/tag/v14.45" in readme
assert "streamforge-14.45.zip" in readme

installation = (ROOT / "docs" / "INSTALLATION.md").read_text(encoding="utf-8")
assert "VERSION=14.45\n" in installation

api = (ROOT / "docs" / "API_AND_TESTING.md").read_text(encoding="utf-8")
for name in ("test_v1441_updater.py", "verify_v1441_patch_roundtrip.py", "test_v1441_node_client_log_fold.py", "test_v1440_player_fullscreen.py", "test_v1440_updater.py", "verify_v1440_patch_roundtrip.py", "test_v1439_pid_colors_overlay_frontend.py", "test_v1439_updater.py", "verify_v1439_patch_roundtrip.py", "test_v1437_updater.py", "test_v1437_worker_history.py", "test_v1437_node_worker_history.py", "test_v1438_worker_lines_frontend.py", "test_v1438_updater.py", "verify_v1438_patch_roundtrip.py", "verify_v1437_patch_roundtrip.py", "test_v1436_updater.py", "test_v1436_worker_history.py", "test_v1436_node_worker_history.py", "test_v1436_worker_history_frontend.py", "verify_v1436_patch_roundtrip.py", "test_v1435_updater.py", "test_v1435_worker_stats.py", "test_v1435_node_worker_stats.py", "verify_v1435_patch_roundtrip.py", "test_v1434_updater.py", "verify_v1434_patch_roundtrip.py", "test_v1434_node_allowance_serial.py", "test_v1433_updater.py", "verify_v1433_patch_roundtrip.py", "test_v1433_node_local_main_order.py", "test_v1432_updater.py", "verify_v1432_patch_roundtrip.py", "test_v1432_expiry_input_size_fix.py", "test_v1431_updater.py", "verify_v1431_patch_roundtrip.py", "test_v1431_expiry_tz_fix.py", "test_v1430_updater.py", "verify_v1430_patch_roundtrip.py", "test_v1430_mobile_compact_fixes.py", "test_v1429_updater.py", "verify_v1429_patch_roundtrip.py", "test_v1429_node_channel_uptime_days.py", "test_v1428_node_audio_probe_nonblocking.py", "test_v1427_node_hls_audio_aac.py", "test_node_h_play_not_panel_nav.py", "test_v1425_node_supervisor_speed_fps.py", "test_v1424_node_channel_metrics_visible.py", "test_v1423_dashboard_controls_width.py", "test_v1421_node_main_actions_width.py", "test_v1419_node_local_channel_limit.py", "test_v1418_node_playlist_user_toggle.py", "verify_template_syntax.py", "test_v1318_help_buttons.py", "test_node_permission_audit.py", "test_password_policy_options.py", "test_route_handler_tails.py"):
    assert name in api, name

# --- v13.11 Notification Center contract still intact ----------------------
page = (ROOT / "app" / "templates" / "notifications.html").read_text(encoding="utf-8")
Environment().parse(page)
for marker in (
    'action="/system/notifications/settings"',
    'action="/system/notifications/test"',
    "notification-summary-grid",
    "notification-recipient-grid",
    "@media(max-width:700px)",
):
    assert marker in page, marker

main_updates = (ROOT / "app" / "templates" / "main_updates.html").read_text(encoding="utf-8")
assert "confirm('Update Main Server to v{{" not in main_updates
assert "confirm('Update the Main Server now?" in main_updates

main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
user_form = (ROOT / "app" / "templates" / "user_form.html").read_text(encoding="utf-8")
for marker in ("STREAMFORGE_V1314_GLOBAL_SYSTEM_TIMEZONE", '"status": "scheduled"', '"request_id": request_id'):
    assert marker in main, marker
for marker in ("data-message-modal", "modal.showModal()"):
    assert marker in page, marker
assert '/system/notifications/timezone' not in page
for marker in ("user-notification-settings", "<b>Email notifications</b>", "<b>SMS notifications</b>"):
    assert marker in user_form, marker
settings_page = (ROOT / "app" / "templates" / "system_branding.html").read_text(encoding="utf-8")
for marker in ('name="system_timezone"', "System time zone"):
    assert marker in settings_page, marker

# --- v13.16 Node WebPlayer duplicate stream_id contract --------------------
node_app = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
for marker in (
    "STREAMFORGE_NODE_WEBPLAYER_UNIQUE_STREAM_REF_V1316",
    "STREAMFORGE_NODE_WEBPLAYER_KEY_REF_V1316",
    "STREAMFORGE_NODE_PLAYBACK_RESOLVE_KEY_FIRST_V1316",
    "urllib.parse.quote(channel.key, safe='')}/",
    "urllib.parse.quote(item.key, safe='')}/",
    "authorized_channel_map.setdefault(stream_ref, authorized_channel.key)",
):
    assert marker in node_app, marker
assert "urllib.parse.quote(str(item_stream_id), safe='')/" not in node_app
import hashlib
node_digest = hashlib.sha1((ROOT / "node_agent" / "app.py").read_bytes()).hexdigest()
assert node_digest == "691c81417a10925a099e9639c5b73a0b1a28a101", node_digest

# --- v13.17 GitHub rate-limit contract carried unchanged -------------------
helper = (ROOT / "scripts" / "main_system_control.py").read_text(encoding="utf-8")
for marker in (
    "STREAMFORGE_MAIN_GITHUB_API_TOKEN_V1317",
    "STREAMFORGE_MAIN_TAG_SCOPED_RELEASE_PLAN_V1317",
    "STREAMFORGE_GITHUB_TOKEN",
    "/releases/tags/",
):
    assert marker in helper, marker
for marker in ("STREAMFORGE_MAIN_GITHUB_RATE_LIMIT_V1317", "STREAMFORGE_GITHUB_TOKEN"):
    assert marker in main, marker
release_credit = main.split("def _github_latest_release", 1)[1].split("try:", 1)[0]
assert "< 300:" in release_credit

# --- Carried v13.18 help-button contract -----------------------------------
import subprocess
subprocess.run(["python3", str(ROOT / "scripts" / "test_v1321_access_tooltip.py")], check=True)

# --- v13.49 token light-theme contract -------------------------------------
base = (ROOT / "app" / "templates" / "base.html").read_text(encoding="utf-8")
assert "STREAMFORGE_LIGHT_THEME_LATE_STYLESHEET_V1348" in base
assert "theme-light.css" in base
assert base.index("STREAMFORGE_LIGHT_THEME_LATE_STYLESHEET_V1348") > base.index("{% block content %}")
light = (ROOT / "app" / "static" / "theme-light.css").read_text(encoding="utf-8")
assert "STREAMFORGE_LIGHT_THEME_OVERRIDES_V1348" in light
assert ':root[data-theme="light"] .metrics-legend [data-legend-value]' in light
assert "theme-light.css" in updater
assert "app/templates/viewer_sessions.html" in updater
assert "app/templates/player.html" in updater
web_player = (ROOT / "app" / "templates" / "web_player.html").read_text(encoding="utf-8")
assert "querySelectorAll('[data-theme-toggle]')" in web_player
dashboard = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
assert "themeLight" in dashboard and "streamforge:themechange" in dashboard
assert "STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348" in node_app

# --- v13.50 name-card theme switch and light checkbox ----------------------
assert "STREAMFORGE_MAIN_USER_CARD_THEME_TOGGLE_V1350" in style
assert "STREAMFORGE_LIGHT_CHECKBOX_TICK_V1350" in light
assert "input[type=checkbox]:checked::after{background:#071c18!important}" in light
assert "input[type=checkbox]:checked::after{background:#f2f6fa" not in light, (
    "light theme paints the checkmark white again"
)
assert 'input[type=checkbox]:checked{background:#37c7a2!important;border-color:#37c7a2!important}' in light
card = base.split('class="topbar-actions"', 1)[1].split("</header>", 1)[0]
assert "admin-chip" in card and "admin-chip-id" in card and "topbar-theme-toggle" in card
assert ".topbar .admin-chip-id{display:none}" in style
# v13.58: the signed-in switch lives in the sidebar button row on desktop.
sidebar_bottom = base.split('class="sidebar-bottom"', 1)[1].split("</aside>", 1)[0]
assert "data-theme-toggle" in sidebar_bottom and "Change password" in sidebar_bottom
assert "STREAMFORGE_MAIN_SIDEBAR_THEME_TOGGLE_V1358" in style
assert "STREAMFORGE_MAIN_MOBILE_THEME_TOGGLE_V1358" in style
assert ".sidebar-bottom .theme-toggle{width:100%;min-height:36px;padding:7px 11px}" in style
assert "STREAMFORGE_NODE_NAV_THEME_TOGGLE_V1358" in node_app
assert ".panel-nav .theme-toggle{min-width:0;flex:0 0 auto}" in node_app
assert "STREAMFORGE_NODE_WATCH_STATE_GROUP_V1358" in node_app
assert "data-theme-glyph" in node_app
app_js = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
assert "paintThemeButtons" in app_js and "button.querySelector('[data-theme-glyph]')" in app_js
assert "STREAMFORGE_V1358_BUTTONROW_THEME_GUARD" in updater

# --- v13.51 Web Player template hotfix (carried) --------------------------
assert "STREAMFORGE_WEBPLAYER_TEMPLATE_SYNTAX_V1351" in web_player
assert "</style>\n{% endif %}\n</head>" not in web_player
assert "STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344" in web_player
verify_script = ROOT / "scripts" / "verify_template_syntax.py"
assert "STREAMFORGE_TEMPLATE_SYNTAX_GUARD_V1351" in verify_script.read_text(encoding="utf-8")
assert "STREAMFORGE_V1416_TEMPLATE_COMPILE_GUARD" in updater
assert "STREAMFORGE_GITHUB_ATOM_FALLBACK_V1402" in (ROOT / "app/main.py").read_text(encoding="utf-8")
assert (ROOT / "scripts/test_v1403_atom_fallback_regression.py").is_file()
assert (ROOT / "scripts/test_v1404_viewer_channel_no.py").is_file()
assert "verify_template_syntax.py" in updater
publish_workflow = (
    ROOT / ".github" / "workflows" / "publish-release.yml"
).read_text(encoding="utf-8")
assert "python3 scripts/verify_template_syntax.py" in publish_workflow

# --- v13.52 Web Player watch-screen device theme --------------------------
player = (ROOT / "app" / "templates" / "player.html").read_text(encoding="utf-8")
assert "STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344" in player
assert "STREAMFORGE_PLAYER_DEVICE_THEME_LIGHT_V1352" in player
assert "STREAMFORGE_DEVICE_LOCAL_THEME_TOGGLE_V1344" in player
assert 'data-theme-toggle' in player
assert 'html[data-theme="light"] body.player-body' in player
assert 'class="player-body"' in player
assert "app/templates/player.html" in updater
assert "STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER" in updater
assert "STREAMFORGE_PLAYER_DEVICE_THEME_LIGHT_V1352" in (
    ROOT / "scripts" / "verify_template_syntax.py"
).read_text(encoding="utf-8")

# --- v13.53 Node Dark/Light device theme ---------------------------------
assert "STREAMFORGE_NODE_DEVICE_THEME_SHARED_SCRIPT_V1353" in node_app
assert "STREAMFORGE_NODE_DEVICE_THEME_TOGGLE_CSS_V1353" in node_app
assert "STREAMFORGE_NODE_LOGIN_DEVICE_THEME_LIGHT_V1353" in node_app
assert "STREAMFORGE_NODE_WEBPLAYER_DEVICE_THEME_LIGHT_V1353" in node_app
assert "STREAMFORGE_NODE_WATCH_DEVICE_THEME_LIGHT_V1353" in node_app
assert "STREAMFORGE_NODE_EXPIRED_DEVICE_THEME_LIGHT_V1353" in node_app
assert "STREAMFORGE_NODE_DISCONNECTED_DEVICE_THEME_LIGHT_V1353" in node_app
assert "STREAMFORGE_NODE_LIGHT_SURFACES_V1353" in node_app
assert node_app.index("def _node_panel_css()") < node_app.index(
    "STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348"
) < node_app.index("def _node_panel_document("), (
    "the late Node light overrides must live in the global panel stylesheet"
)
assert (
    ':root[data-theme="light"] input[type=checkbox]:checked::after{background:#f2f6fa' not in node_app
), "the Node light theme paints the checkbox tick white again"
assert node_app.count("_node_device_theme_script()") >= 6, (
    "every Node public page must bootstrap the device theme"
)
assert node_app.count("_node_theme_toggle_button(") >= 7, (
    "every Node public page must offer the theme toggle"
)
assert node_app.count("STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344") >= 1

# --- v13.54 light select popups and root-static HLS.js --------------------
light = (ROOT / "app" / "static" / "theme-light.css").read_text(encoding="utf-8")
assert "STREAMFORGE_LIGHT_SELECT_POPUP_V1354" in light
assert (
    ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never),:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never){color-scheme:light!important}' in light
), "Main light theme must force light color-scheme on selects"
assert (
    ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never) option,:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never) option{background:#f2f6fa!important;color:#16232f!important}' in light
), "Main light theme must recolour select options"
assert "STREAMFORGE_NODE_LIGHT_SELECT_POPUP_V1354" in node_app
assert (
    ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never),:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never){color-scheme:light!important}' in node_app
), "Node light theme must force light color-scheme on selects"
player_src = (ROOT / "app" / "templates" / "player.html").read_text(encoding="utf-8")
hls_lines = [line for line in player_src.splitlines() if "static/vendor/hls.min.js" in line]
assert len(hls_lines) >= 2 and all("prefix" not in line for line in hls_lines), (
    "the watch screen must load self-hosted HLS.js from the root /static/ cache"
)
assert "STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER" in updater
assert "STREAMFORGE_LIGHT_SELECT_POPUP_V1354" in updater

# --- v13.55 watch-route wiring -------------------------------------------
node_lines = node_app.splitlines()
for _i, _line in enumerate(node_lines):
    _stripped = _line.strip()
    if _stripped.startswith("@app.") or _stripped.startswith("@router."):
        _j = _i + 1
        while _j < len(node_lines) and (
            not node_lines[_j].strip() or node_lines[_j].strip().startswith("#")
        ):
            _j += 1
        _next = node_lines[_j].strip() if _j < len(node_lines) else ""
        assert not _next or _next.startswith("def ") or _next.startswith("async def ") or _next.startswith("@"), (
            f"route decorator at source line {_i + 1} is not bound to a handler: {_stripped[:70]}"
        )
assert node_app.index("def _node_watch_device_theme_css") < node_app.index(
    '@app.get("/web-player/watch/{channel_key}", response_class=HTMLResponse)'
) < node_app.index("def node_web_player_watch(channel_key: str, request: Request):"), (
    "the watch route decorator must bind node_web_player_watch"
)
assert "STREAMFORGE_V1355_ROUTE_WIRING_GUARD" in updater

# --- v13.56 light selector match ------------------------------------------
assert "STREAMFORGE_LIGHT_SELECTOR_MATCH_V1356" in light
assert "STREAMFORGE_NODE_LIGHT_SELECTOR_MATCH_V1356" in node_app
assert ':root[data-theme="light"] html' not in light, (
    "theme-light.css still carries the impossible :root html light selector"
)
assert ':root[data-theme="light"] html' not in node_app, (
    "the Node panel CSS still carries the impossible :root html light selector"
)
assert "STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER" in updater

# --- v13.57 settings/sidebar light surfaces + inline watch toggle ---------
for marker in (
    "STREAMFORGE_NODE_LIGHT_SETTINGS_SURFACES_V1357",
    "STREAMFORGE_NODE_LIGHT_SIDEBAR_V1357",
    "STREAMFORGE_NODE_LIGHT_PLAYLIST_ROWS_V1357",
    ':root[data-theme="light"] .saved-credential{background:#f2f6fa!important;color:#0e6e57!important}',
    ':root[data-theme="light"] .node-tls-record{background:#ffffff!important;border-color:#c9d6e0!important}',
    ':root[data-theme="light"] .panel-nav .nav-button.active{background:#dfeaf3!important;border-color:#9eb2c2!important}',
    "theme_toggle_inline=_node_theme_toggle_button('theme-toggle-inline')",
):
    assert marker in node_app, marker
assert '{theme_toggle_inline}' in node_app
assert "theme_toggle_button=_node_theme_toggle_button('theme-toggle-bottom')" not in node_app
assert "STREAMFORGE_V1357_SETTINGS_LIGHT_GUARD" in updater

# --- v13.59 node HLS override access-policy bypass ------------------------
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_NODE_HLS_SEGMENT_POLICY_BYPASS_V1359" in main
assert '"/api/v1/node-channel-hls-segment/"' in main
assert main.index('"/api/v1/node-channel-hls-segment/"') > main.index("node_internal_prefixes = ("), (
    "the HLS segment bypass must sit inside node_internal_prefixes"
)
assert "STREAMFORGE_V1359_NODE_HLS_BYPASS_GUARD" in updater

# --- v13.60 Node panel permission audit -----------------------------------
for legacy in ("logs.manage", "stream_users.kill", "categories.manage"):
    assert legacy not in node_app, f"legacy permission {legacy} still used by the Node panel"
for marker in (
    "STREAMFORGE_NODE_PERM_AUDIT_V1360",
    "require_node_panel_user(request, 'sessions.kill')",
    "require_node_panel_user(request, 'categories.reorder')",
    "require_node_panel_user(request, 'categories.edit')",
    "require_node_panel_user(request, 'categories.delete')",
    'require_node_panel_user(request, "channels.playback")',
    "require_node_panel_user(request, 'channels.info')",
):
    assert marker in node_app, marker
assert "STREAMFORGE_V1360_PERMISSION_AUDIT_GUARD" in updater
# --- v13.61 channels-page playback gate ------------------------------------
assert "if c.output_type == 'hls' and _has_panel_permission(user, 'channels.playback'):" in node_app
assert "STREAMFORGE_NODE_PERM_AUDIT_V1361" in node_app
for template, expected in (("channels.html", 2), ("dashboard.html", 1), ("channel_info.html", 1)):
    source = (ROOT / "app" / "templates" / template).read_text(encoding="utf-8")
    assert source.count("can('channels.playback')") >= expected, template
assert "STREAMFORGE_V1361_PLAYBACK_GATE_GUARD" in updater

# --- v13.62 password policy options ----------------------------------------
auth = (ROOT / "app" / "auth.py").read_text(encoding="utf-8")
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
models = (ROOT / "app" / "models.py").read_text(encoding="utf-8")
node_manager = (ROOT / "app" / "node_manager.py").read_text(encoding="utf-8")
assert "PASSWORD_MIN_LENGTH_KEY = \"password_min_length\"" in main
assert "def password_min_length(db: Session) -> int:" in main
assert "/admin-users/{admin_user_id}/force-password" in main
assert '"password_change_required": bool(admin.must_change_password),' in main
assert "panel_user.must_change_password = True" in main
assert "min_length: int = PANEL_PASSWORD_MIN_LENGTH" in auth
assert "must_change_password: Mapped[bool]" in models
assert "ALTER TABLE admin_users ADD COLUMN must_change_password" in (ROOT / "app" / "db.py").read_text(encoding="utf-8")
assert '"must_change_password": bool(getattr(user, "must_change_password", False)),' in node_manager
for marker in ("must_change_password: bool = False", "password_min_length: int = 12", "enforce_node_forced_password_change"):
    assert marker in node_app, marker
assert "STREAMFORGE_V1362_PASSWORD_POLICY_GUARD" in updater

# --- v13.63 render NameError hotfix ----------------------------------------
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert "from .auth import PASSWORD_CHANGE_REQUIRED_SESSION_KEY, PANEL_PASSWORD_MIN_LENGTH, current_admin" in main, (
    "PANEL_PASSWORD_MIN_LENGTH must be imported or every render raises NameError"
)
assert "STREAMFORGE_V1363_RENDER_HOTFIX_GUARD" in updater

# --- v13.64 admin users table wrap -----------------------------------------
admin_users = (ROOT / "app" / "templates" / "admin_users.html").read_text(encoding="utf-8")
assert 'table class="admin-users-table"' in admin_users
assert ".admin-users-table td.actions{display:table-cell;white-space:normal;vertical-align:middle}" in admin_users
assert ".admin-users-table .admin-user-actions{display:flex;flex-wrap:nowrap;gap:8px;align-items:center}" in admin_users
assert "STREAMFORGE_ADMIN_USERS_ACTIONS_CELL_V1365" in admin_users
assert "STREAMFORGE_V1365_CELL_LAYOUT_GUARD" in updater

# --- v13.65 admin users cell layout ----------------------------------------
admin_users = (ROOT / "app" / "templates" / "admin_users.html").read_text(encoding="utf-8")
assert '<td data-label="Actions" class="actions">' not in admin_users, (
    "the Actions cell must not be a flex container itself"
)
assert '<div class="actions admin-user-actions">' in admin_users
assert ".admin-users-table td.actions{display:table-cell;white-space:normal;vertical-align:middle}" in admin_users
assert ".admin-users-table .admin-user-actions{display:flex;flex-wrap:nowrap;gap:8px;align-items:center}" in admin_users
assert "STREAMFORGE_ADMIN_USERS_ACTIONS_CELL_V1365" in admin_users
assert "STREAMFORGE_V1365_CELL_LAYOUT_GUARD" in updater

# --- v13.66 topbar header bar ----------------------------------------------
style = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_TOPBAR_BAR_V1366" in style
assert "margin:0 -28px 22px;padding:0 28px}" in style
assert "border-bottom:1px solid var(--line);box-shadow:0 2px 12px rgba(0,0,0,.08);" in style
light = (ROOT / "app" / "static" / "theme-light.css").read_text(encoding="utf-8")
assert ':root[data-theme="light"] .topbar{background:var(--panel)!important' not in light
assert ':root[data-theme="light"] .topbar{border-color:var(--line)!important;color:var(--text)!important}' in light
assert "STREAMFORGE_V1366_TOPBAR_BAR_GUARD" in updater

# --- v13.67 Providers feature ----------------------------------------------
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert '@app.get("/providers"' in main
assert '"/providers/{provider_id}/edit"' in main
assert '"/providers/{provider_id}/delete"' in main
assert "def provider_hostnames" in main
assert '"/providers"' in (ROOT / "app" / "templates" / "base.html").read_text(encoding="utf-8")
assert (ROOT / "app" / "models.py").read_text(encoding="utf-8").count("class Provider(Base):") == 1
perms = (ROOT / "app" / "permissions.py").read_text(encoding="utf-8")
for marker in ("providers.view", "providers.create", "providers.edit", "providers.delete"):
    assert marker in perms, marker
assert (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8").count("data-label=\"Alt\"") >= 1
assert (ROOT / "app" / "templates" / "provider_form.html").read_text(encoding="utf-8").count("provider-channel-grid") >= 2
assert "STREAMFORGE_V1369_RENAMES_GUARD" in updater

# --- v13.68 provider count columns -----------------------------------------
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
for marker in ('data-label="Total"', 'data-label="Pri"', 'data-label="Alt"'):
    assert marker in providers_page, marker
assert "STREAMFORGE_PROVIDERS_COUNTS_V1368" in main
assert "alt_running" in main
assert "STREAMFORGE_V1369_RENAMES_GUARD" in updater

# --- v13.69 provider renames -----------------------------------------------
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDER_COLUMNS_RENAMED_V1369" in providers_page
assert 'data-label="Pri channels"' not in providers_page
assert 'data-label="Alt (backup) channels"' not in providers_page
assert providers_page.count('data-label="Running"') == 2
form = (ROOT / "app" / "templates" / "provider_form.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDER_GRID_TITLES_V1369" in form
assert ".provider-grid-title{margin:0;padding:14px 18px;border-bottom:1px solid var(--line)" in form
assert "STREAMFORGE_V1369_RENAMES_GUARD" in updater

# --- v13.70 providers center align -----------------------------------------
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDERS_CENTER_ALIGN_V1370" in providers_page
assert ".providers-table .pv-center{text-align:center}" in providers_page
assert "STREAMFORGE_V1370_CENTER_ALIGN_GUARD" in updater

# --- v13.71 providers reload fix -------------------------------------------
nav_js = (ROOT / "app" / "static" / "panel_nav.js").read_text(encoding="utf-8")
assert "'/channels','/providers'," in nav_js, (
    "the panel navigation runtime must know the /providers prefix"
)
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
assert providers_page.count('<td data-label="Running" class="pv-center">') == 2
assert "STREAMFORGE_V1371_PROVIDERS_RELOAD_GUARD" in updater

# --- v13.72 panel no-store --------------------------------------------------
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_PANEL_NO_STORE_V1372" in main
assert '"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"' in main
assert "STREAMFORGE_V1372_PANEL_NO_STORE_GUARD" in updater

# --- v13.73 providers card center ------------------------------------------
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDERS_CARD_CENTER_V1373" in providers_page
assert "STREAMFORGE_V1373_PROVIDERS_CARD_GUARD" in updater

# --- v13.74 panel save tail contract ----------------------------------------
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_ADMIN_USER_UPDATE_TAIL_RESTORED_V1374" in main
assert 'message="Panel user updated"' in main
force_start = main.index("def admin_user_force_password")
force_body = main[force_start: main.index("\ndef ", force_start + 1)]
assert "Panel user updated" not in force_body
assert "STREAMFORGE_V1374_TAIL_CONTRACT" in updater

# --- v13.75 providers header center ----------------------------------------
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
import re
bad_ths = [t for t in re.findall(r"<th[^>]*>", providers_page) if "pv-center" not in t and t != "<thead>"]
assert not bad_ths, bad_ths
assert "STREAMFORGE_V1376_PROVIDERS_CARD_GUARD" in updater

# --- v13.77 topbar responsive fix --------------------------------------------
providers_page = (ROOT / "app" / "templates" / "providers.html").read_text(encoding="utf-8")
assert "display:flex!important;flex-direction:column" not in providers_page, (
    "the broken flex override must stay gone from the shipped template"
)
assert "grid-template-columns:minmax(0,1fr)" in providers_page
style_css = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_TOPBAR_RESPONSIVE_V1377" in style_css
assert ".topbar{height:auto;min-height:76px;flex-wrap:wrap;row-gap:10px;padding:12px 14px;margin:0 -14px 18px}" in style_css
assert ".topbar h1{font-size:19px}" in style_css
assert "STREAMFORGE_V1416_BORDER_REMOVED_GUARD" in updater
assert "STREAMFORGE_PROVIDERS_CARD_VIEW_V1378" in providers_page
assert ".providers-table thead{display:none}" in providers_page
assert "STREAMFORGE_MAIN_TOPBAR_EDGE_FIX_V1379" in style_css
assert "STREAMFORGE_MAIN_TOPBAR_CHIP_STAYS_V1380" in style_css
assert "STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381" in style_css
assert "STREAMFORGE_COLLAPSED_RAIL_SCROLL_RUNWAY_V1384" in style_css
assert "STREAMFORGE_RAIL_RUNWAY_SMALLER_V1385" in style_css
assert "STREAMFORGE_RAIL_RUNWAY_TINY_V1386" in style_css
assert "STREAMFORGE_SIDEBAR_EXTRA_BORDER_REMOVED_V1400" in (ROOT / "app/static/style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_COLLAPSED_RAIL_COMPACT_V1382" not in style_css
assert "STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381" in style_css
assert "STREAMFORGE_COLLAPSED_RAIL_SCROLL_RUNWAY_V1384" in style_css
assert "STREAMFORGE_RAIL_RUNWAY_SMALLER_V1385" in style_css
assert "STREAMFORGE_RAIL_RUNWAY_TINY_V1386" in style_css
assert "STREAMFORGE_SIDEBAR_EXTRA_BORDER_REMOVED_V1400" in (ROOT / "app/static/style.css").read_text(encoding="utf-8")
assert ".topbar{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;column-gap:10px}" in style_css

# --- v14.15 global Channel No. order contract ------------------------------
models = (ROOT / "app" / "models.py").read_text(encoding="utf-8")
assert "channel_no: Mapped[Optional[int]]" in models
main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert "ordered_globally(playlist_profile_channels(playlist))" in main
assert "ordered_globally(list(user.channels))" in main
assert "playlist_order_page" not in main
assert '@app.get("/playlists/new"' in main
assert "playlist_order_save" not in main
node_manager = (ROOT / "app" / "node_manager.py").read_text(encoding="utf-8")
assert '"channel_no": int(channel.channel_no or 0) or None' in node_manager
node_manage = (ROOT / "app" / "templates" / "node_webplayer_manage.html").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_CHECKBOX_FIX_V1401" in node_manage
assert not (ROOT / "app" / "templates" / "playlist_order.html").exists()
assert "Edit order" not in (ROOT / "app/templates/users.html").read_text(encoding="utf-8")
node_app = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_GLOBAL_ORDER_V1401" in node_app
# --- v14.15 Web Player window-start join contract ---------------------------
# The first LEVEL_LOADED reports fragments[0].start == 0 (parser-relative,
# which IS the window start), so the old "> 0.5" guard always skipped the
# retarget and viewers were dropped at the live edge. The retarget must now
# run unconditionally and seek to the buffered start on all three players.
player_v1415 = (ROOT / "app/templates/player.html").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WEBPLAYER_WINDOW_START_SEEK_V1415" in player_v1415
assert node_app.count("STREAMFORGE_NODE_WEBPLAYER_WINDOW_START_SEEK_V1415") == 2
assert "video.currentTime = buffered.start(0)" in player_v1415
assert node_app.count("video.currentTime=buffered.start(0)") == 2
assert "firstStart > 0.5" not in player_v1415 and "firstStart>0.5" not in player_v1415
assert "firstStart > 0.5" not in node_app and "firstStart>0.5" not in node_app
assert "hls.startLoad(firstStart)" in player_v1415
assert "instance.startLoad(firstStart)" in node_app
assert "h.startLoad(firstStart)" in node_app
assert "STREAMFORGE_V1416_CHANNEL_NO_BACKFILL" in updater

# --- v14.16 custom player bar contract (same core asserts as the updater test)
MAIN_BAR_MARKER = "STREAMFORGE_MAIN_PLAYER_CUSTOM_BAR_V1416"
NODE_BAR_MARKER = "STREAMFORGE_NODE_PLAYER_CUSTOM_BAR_V1416"


def bar_block(source: str, marker: str) -> str:
    start = source.rindex(marker)
    return source[start: source.index("</script>", start)]


player_bar = (ROOT / "app" / "templates" / "player.html").read_text(encoding="utf-8")
node_bar = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
player_bar_block = bar_block(player_bar, MAIN_BAR_MARKER)
node_bar_block = bar_block(node_bar, NODE_BAR_MARKER)

# 1. The v14.15 window-start join must notify the new seek guard; the Node
#    channel-log preview must not get the hook, and the one hook must sit
#    immediately before the watch seek.
assert "window.__sfBarLock(buffered.start(0))" in player_bar
assert player_bar.count("window.__sfBarLock(buffered.start(0))") == 1
assert node_bar.count("window.__sfBarLock(buffered.start(0))") == 1
_HOOK_SEEK = re.compile(
    r"__sfBarLock\(buffered\.start\(0\)\);.{0,80}?video\.currentTime\s*=\s*buffered\.start\(0\)",
    re.S,
)
assert _HOOK_SEEK.search(player_bar), "Main hook must sit immediately before the watch seek"
assert _HOOK_SEEK.search(node_bar), "Node hook must sit immediately before the watch seek"
_node_hook_at = node_bar.index("__sfBarLock(buffered.start(0));")
_node_hook_context = node_bar[_node_hook_at - 700: _node_hook_at]
assert "instance.startLoad(firstStart)" in _node_hook_context, (
    "Node hook must live in the watch load path, not the channel-log preview"
)
assert "previewStartApplied" not in _node_hook_context, (
    "Node hook must not sit in the channel-log preview"
)

# 4. Keyboard shortcuts must not fire while typing in a control.
assert "closest('button,a,input,textarea,select" in player_bar_block
assert "closest('button,a,input,textarea,select" in node_bar_block

# 5. Native controls are gone from the watch players; only the Node channel-log
#    preview keeps them, and the preview tag is unchanged.
assert MAIN_BAR_MARKER in player_bar
assert NODE_BAR_MARKER in node_bar
assert '<video id="stream-video" controls' not in player_bar
assert '<video id="stream-video" autoplay playsinline' in player_bar
assert node_bar.count('<video id="video" controls') == 1
assert '<video id="video" controls autoplay muted playsinline' in node_bar
assert node_bar.count('<video id="video"') == 2


# Every template must compile; this is the guard that v13.48 skipped.
import subprocess as _subprocess
_subprocess.run(
    ["python3", str(verify_script), str(ROOT)],
    check=True,
    stdout=_subprocess.DEVNULL,
)

# --- v14.17 Certbot stdout-only installer contract --------------------------
# The v14.16 node update failed with "Unexpected StreamForge Certbot version:
# ... certbot 5.7.0": the installers merged stderr into the version string, so
# CryptographyDeprecationWarning lines from cryptography 51.x failed the exact
# match and rolled the node runtime back. Both installers must now compare
# stdout only, pin cryptography in the Certbot venv, and actually ship through
# this updater's FILES list (the SSH payload is read from the installed tree).
for installer_name in ("scripts/install_node_agent.sh", "scripts/install.sh"):
    installer_src = (ROOT / installer_name).read_text(encoding="utf-8")
    assert "STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417" in installer_src, installer_name
    assert "--version 2>&1" not in installer_src, installer_name
    assert '"certbot==$STREAMFORGE_CERTBOT_VERSION" "cryptography>=43,<47"' in installer_src, installer_name
assert "scripts/install_node_agent.sh" in updater
assert "scripts/install.sh" in updater
assert "STREAMFORGE_V1429_INSTALLER_SHIP" in updater
# The Certbot version-gate test must stay in the repo and in the API docs.
certbot_test = ROOT / "scripts" / "verify_certbot_version_check_v1417.py"
assert certbot_test.is_file()
assert "verify_certbot_version_check_v1417.py" in (ROOT / "docs" / "API_AND_TESTING.md").read_text(encoding="utf-8")

# --- v14.25 Dashboard CONTROLS column fit contract ----------------------
# The Playlist users page has always displayed Enabled/Disabled in the Access
# column, but nothing could change it: the Edit form rendered
# `enabled_html = ""` and its POST never wrote `current.enabled`, so a user
# disabled at creation could never be switched back on. The staged Node Agent
# must ship the list action, the bound checkbox and the persisted flag.
staged_node_src = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_PLAYLIST_USER_TOGGLE_V1418" in staged_node_src
assert '@app.post("/panel/users/{token}/toggle")' in staged_node_src
assert "' checked' if target.enabled else ''" in staged_node_src
assert 'current.enabled = form.get("enabled") is not None' in staged_node_src
assert "_cut_node_user_sessions(token)" in staged_node_src
assert "stream_users.edit" in staged_node_src
assert (ROOT / "scripts" / "test_v1418_node_playlist_user_toggle.py").is_file()
assert (ROOT / "scripts" / "test_v1419_node_local_channel_limit.py").is_file()
assert (ROOT / "scripts" / "test_v1421_node_main_actions_width.py").is_file()
assert (ROOT / "scripts" / "test_v1424_node_channel_metrics_visible.py").is_file()
staged_shift_src = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
# v14.25 supersedes the v14.20 hidden-cell layout: Stream info, Video, Audio,
# Speed and FPS must render at laptop widths instead of being hidden.
assert "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in staged_shift_src
assert ".node-manage-channel-table{min-width:1428px!important" in staged_shift_src
assert ".node-manage-channel-table .node-stream-summary>*" not in staged_shift_src
assert ".node-manage-channel-table col.node-col-stream" not in staged_shift_src
assert ".node-fps-cell{\n    display:none!important;" not in staged_shift_src
# v14.25 contract: supervisor/adopted FFmpeg processes probe runtime metadata
# so Speed (HLS media clock) and FPS (stderr tbr fallback) populate.
assert "STREAMFORGE_NODE_SUPERVISOR_SPEED_FPS_V1425" in staged_shift_src
assert "STREAMFORGE_NODE_CHANNEL_PLAY_NOT_PANEL_NAV" in staged_shift_src
assert "STREAMFORGE_NODE_HLS_AUDIO_AAC_TRANSCODE_V1427" in staged_shift_src
assert "STREAMFORGE_NODE_AUDIO_PROBE_BACKGROUND_V1428" in staged_shift_src
assert "def peek_source_audio_codec(self, cache_key: str)" in staged_shift_src
assert "def _warm_source_audio_codec" in staged_shift_src
node_installer_src = (ROOT / "scripts" / "install_node_agent.sh").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_READINESS_WINDOW_V1428" in node_installer_src
assert "seq 1 90" in node_installer_src
assert "def node_audio_encoder_args(" in staged_shift_src
assert "def probe_source_audio_codec(" in staged_shift_src
assert "def cached_source_audio_codec(" in staged_shift_src
assert "cmd += node_audio_encoder_args(" in staged_shift_src
assert staged_shift_src.count("target=self.probe_runtime_metadata,") >= 3
staged_limit_src = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_LOCAL_CHANNEL_LIMIT_PERSIST_V1419" in staged_limit_src
assert "def patch_panel_file" in staged_limit_src
assert 'self.patch_panel_file({"local_channel_limit": int(self.local_channel_limit)})' in staged_limit_src
staged_width_src = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
# v14.25 supersedes the v14.21 compact actions column too: the full-width
# table keeps the trailing Info/Log buttons, but the 13% laptop track and
# the collapsed metric columns are gone.
assert "STREAMFORGE_NODE_MAIN_ACTIONS_COLUMN_WIDTH_V1421" in staged_width_src
assert ".node-manage-channel-table col.node-col-more{width:13%!important}" not in staged_width_src
assert ".node-more-cell{padding-left:6px!important;padding-right:6px!important}" not in staged_width_src
assert "flex:0 0 38px!important;min-width:38px!important;height:38px!important" in staged_width_src
assert ".node-direct-more-actions .compact-control" in staged_width_src

# --- v14.22 Dashboard channel actions (H/R/S) width contract ------------------
# The CONTROLS cell is 140px with 10px side padding (120px content) while
# .dashboard-channel-actions declares min-width:128px, so the container
# overflows the cell. The three icon buttons had no min-width — only
# .channel-info-button.icon-only did — so the H button absorbed the whole
# shortfall and measured 12.32px wide. Both base .channel-icon-button rules
# must now carry min-width:38px so no button can shrink below 38px.
import re as _re_v1422
dashboard_style = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in dashboard_style, (
    "style.css lacks the v14.22 dashboard H-button min-width marker"
)
_icon_rules = _re_v1422.findall(r"\.channel-icon-button\{[^}]*\}", dashboard_style)
assert _icon_rules, "no base .channel-icon-button rule found"
assert any("min-width:38px" in r for r in _icon_rules), (
    "base .channel-icon-button rule lacks min-width:38px; the H button squishes to ~12px"
)
assert "width:40px;min-width:38px" in dashboard_style, (
    "the width:40px .channel-icon-button rule lost min-width:38px"
)
assert "width:38px;min-width:38px" in dashboard_style, (
    "the width:38px .channel-icon-button rule lost min-width:38px"
)
assert ".dashboard-channel-actions{min-width:168px}" in dashboard_style, (
    "dashboard-channel-actions min-width:168px contract changed"
)
# The staged updater must grep for the marker, and the contract test must ship.
assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in updater
assert (ROOT / "scripts" / "test_v1422_dashboard_actions_width.py").is_file()

# --- v14.25 Dashboard CONTROLS column fit contract ------------------------------
# The CONTROLS column (.dash-col-controls) was 140px with 10px side padding =
# 120px of content, but the widest row (Stop + Restart + H + Info) is
# 4 x 38px buttons + 3 x 8px gaps = 176px — a 56px overflow. v14.22's
# min-width:38px stopped the buttons squishing, so instead they pushed past
# the cell: the last (i) button hung 22px beyond the table edge. The column
# must now be 196px (176px content + 20px padding) with the marker in place.
assert "STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423" in dashboard_style, (
    "style.css lacks the v14.25 controls-cell fit marker"
)
assert ".dashboard-control-table col.dash-col-controls{width:196px}" in dashboard_style, (
    "the CONTROLS column is not 196px; the four action buttons overflow the cell"
)
# The v14.22 min-width fix must still be present (carried).
assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in dashboard_style
assert "width:38px;min-width:38px" in dashboard_style
assert ".dashboard-channel-actions{min-width:168px}" in dashboard_style
# The staged updater must grep for the new marker, and the contract test ships.
assert "STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423" in updater
assert (ROOT / "scripts" / "test_v1423_dashboard_controls_width.py").is_file()
# Carried: the Node main-actions width fix (v14.21) stays in place.
assert "STREAMFORGE_NODE_MAIN_ACTIONS_COLUMN_WIDTH_V1421" in staged_width_src

# --- v14.29 Node Channels-page uptime days contract -------------------------
# The Channels manage page refresh (3s status poll) formatted uptime with its
# own inline IIFE that stopped at hours, so a channel up ~90h showed "90h 7m"
# while the server-rendered first paint and the dashboard showed days. The
# refresh must be day-aware (>=24h renders "Xd Yh Zm") and the contract test
# must ship.
assert "STREAMFORGE_NODE_CHANNEL_UPTIME_DAYS_V1429" in node_app
assert "if(h>=24)return Math.floor(h/24)+'d '" in node_app
assert "return h+'h '+(m%60)+'m';" in node_app, "the sub-day branch must stay unchanged"
assert (ROOT / "scripts" / "test_v1429_node_channel_uptime_days.py").is_file()
assert "STREAMFORGE_NODE_CHANNEL_UPTIME_DAYS_V1429" in updater

# --- v14.30 phone compact CSS contract --------------------------------------
# Every phone compact fix must ship in its template, the template must stay
# valid Jinja, and the rules must stay inside their mobile media queries.
for relative, markers in (
    ("app/templates/node_form.html", (
        "STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900",
        "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900",
        "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
        '@media(max-width:760px){.node-expiry-section input[type="datetime-local"]{padding-top:0;padding-bottom:0;text-align:left}.node-expiry-section input[type="datetime-local"]::-webkit-datetime-edit{text-align:left;font-size:inherit}}',
        "@media(max-width:900px){.node-five-options-grid>.node-option-card.node-option-check{min-height:0!important;justify-content:flex-start!important;padding-block:12px!important}}",
    )),
    ("app/templates/node_install.html", (
        "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900",
        "@media(max-width:900px){.node-install-five-options-grid>.node-install-option-card.node-install-option-check{min-height:0!important;justify-content:flex-start!important;padding-block:12px!important}}",
    )),
    ("app/templates/user_form.html", (
        "STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900",
        "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
        '@media(max-width:760px){input[type="datetime-local"]{padding-top:0;padding-bottom:0;text-align:left}input[type="datetime-local"]::-webkit-datetime-edit{text-align:left;font-size:inherit}}',
    )),
    ("app/templates/backups.html", (
        "STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900",
        "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
        'input[type="time"]{padding-top:0;padding-bottom:0;text-align:left}input[type="time"]::-webkit-datetime-edit{text-align:left;font-size:inherit}',
    )),
    ("app/templates/node_asn.html", (
        "STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900",
        "#geoip-settings-form>label.check{min-height:0!important;min-width:0!important;max-width:none!important;width:100%!important;white-space:normal!important}",
    )),
):
    template = (ROOT / relative).read_text(encoding="utf-8")
    Environment().parse(template)
    for marker in markers:
        assert marker in template, f"{relative}: {marker}"
# The dead height override must not come back: the global
# input{height:40px!important} rule wins anyway, so it would only mislead.
for relative in ("app/templates/node_form.html", "app/templates/user_form.html"):
    template = (ROOT / relative).read_text(encoding="utf-8")
    assert 'input[type="datetime-local"]{height:' not in template, relative
assert 'input[type="time"]{height:' not in (ROOT / "app/templates/backups.html").read_text(encoding="utf-8")
# The shipped updater must gate on every one of these markers.
for marker in (
    "STREAMFORGE_V1430_MOBILE_COMPACT_UPDATER",
    "STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900",
    "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900",
    "STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900",
    "STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900",
    "STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900",
):
    assert marker in updater, marker
assert (ROOT / "scripts" / "test_v1430_mobile_compact_fixes.py").is_file()
assert (ROOT / "scripts" / "test_v1430_updater.py").is_file()

# --- v14.31 expiry shortcut timezone contract -------------------------------
# The +1/+2 month buttons must do wall-clock (BD) arithmetic: no UTC
# toISOString write-back (which shifted -6h in Bangladesh: 06:00 -> 00:00) and
# no Date#setMonth month-end overflow (Jan 31 + 1 month -> Mar 3). The updater
# must gate on the marker and the behavioral contract test must ship.
node_form_v1431 = (ROOT / "app/templates/node_form.html").read_text(encoding="utf-8")
Environment().parse(node_form_v1431)
assert "STREAMFORGE_EXPIRY_TZ_DRIFT_V1431" in node_form_v1431
assert "const lastDay = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();" in node_form_v1431
assert "field.value = d.toISOString().slice(0, 16);" not in node_form_v1431
for marker in (
    "STREAMFORGE_V1431_EXPIRY_TZ_UPDATER",
    "STREAMFORGE_EXPIRY_TZ_DRIFT_V1431",
    "STREAMFORGE_V1435_WORKER_STATS_UPDATER",
    "STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER",
    "STREAMFORGE_V1432_EXPIRY_SIZE_UPDATER",
    "STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE",
    "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
):
    assert marker in updater, marker
assert (ROOT / "scripts" / "test_v1431_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1431_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1431_expiry_tz_fix.py").is_file()

# --- v14.32 expiry input size contract --------------------------------------
# The phone expiry/time inputs must match their sibling fields: the v14.30
# anti-zoom font-size:16px (siblings render 11px at a 390px iPhone viewport)
# must be gone from the live CSS, and iOS's internal datetime-edit must be
# left-aligned. The updater must gate on the marker.
import re as _re
for relative in ("app/templates/node_form.html", "app/templates/user_form.html", "app/templates/backups.html"):
    template = (ROOT / relative).read_text(encoding="utf-8")
    Environment().parse(template)
    assert "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432" in template, relative
    css_only = _re.sub(r"/\*.*?\*/", "", template, flags=_re.S)
    assert "font-size:16px" not in css_only, relative
    assert '::-webkit-datetime-edit{text-align:left;font-size:inherit}' in template, relative
for marker in (
    "STREAMFORGE_V1435_WORKER_STATS_UPDATER",
    "STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER",
    "STREAMFORGE_V1432_EXPIRY_SIZE_UPDATER",
    "STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE",
    "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
):
    assert marker in updater, marker
assert (ROOT / "scripts" / "test_v1432_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1432_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1432_expiry_input_size_fix.py").is_file()

# --- v14.33 local/main player order contract -------------------------------
# The Web Player/M3U catalogue must order by the collision-free Node display
# number (local 1..N first, Main = Channel No. + N) instead of the raw Channel
# No., which interleaved the two catalogs inside one category after Node-local
# channels were added (local 1, Main 1, local 2, Main 2, ...) and disagreed
# with the displayed serials. The updater must gate on the marker, the node
# agent must expose the helper, and the behavioural test must ship.
node_app_v1433 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_LOCAL_MAIN_ORDER_V1433" in node_app_v1433
assert "def _webplayer_channel_sort_key(" in node_app_v1433
assert "_webplayer_channel_sort_key(item, category_position, display_ids)" in node_app_v1433
for marker in (
    "STREAMFORGE_V1435_WORKER_STATS_UPDATER",
    "STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER",
    "STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE",
    "STREAMFORGE_V1432_EXPIRY_SIZE_UPDATER",
    "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
):
    assert marker in updater, marker
assert (ROOT / "scripts" / "test_v1433_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1433_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1433_node_local_main_order.py").is_file()

# --- v14.34 allowance serial contract ---------------------------------------
# Main serials must key to the allowed local block: max(actual local rows,
# local_channel_limit) — CNBOX limit 10 with 8 rows means Main starts at 11
# (slots 9-10 reserved), and limit 0 keeps the actual-count behaviour. The
# updater must gate on the marker and the behavioural test must ship.
node_app_v1434 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_ALLOWANCE_SERIAL_V1434" in node_app_v1434
assert "local_count = max(len(local_rows)" in node_app_v1434
for marker in (
    "STREAMFORGE_V1435_WORKER_STATS_UPDATER",
    "STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE",
    "STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER",
):
    assert marker in updater, marker
assert (ROOT / "scripts" / "test_v1434_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1434_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1434_node_allowance_serial.py").is_file()

# --- v14.35 Workers card contract -------------------------------------------
# Main Overview + Node dashboard Workers card: in-memory per-worker request
# counters (two integer ops per request), a 2 s heartbeat file per worker in
# the shared stats dir, peak concurrent-busy high-water mark in peak.json —
# zero per-request shared writes. The updater must gate on the markers and
# both behavioural tests must ship.
node_app_v1435 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
for marker in (
    "STREAMFORGE_NODE_WORKER_STATS_V1435",
    "STREAMFORGE_NODE_WORKERS_STATUS_V1435",
    "STREAMFORGE_NODE_WORKERS_CARD_V1435",
    "STREAMFORGE_NODE_WORKERS_RENDER_V1435",
):
    assert marker in node_app_v1435, marker
worker_stats_v1435 = (ROOT / "app" / "worker_stats.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKER_STATS_V1435" in worker_stats_v1435
main_v1435 = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKER_STATS_V1435" in main_v1435
assert "app.add_middleware(WorkerStatsMiddleware)" in main_v1435
dashboard_v1435 = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKERS_CARD_V1435" in dashboard_v1435
app_js_v1435 = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKERS_RENDER_V1435" in app_js_v1435
style_v1435 = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKERS_CARD_CSS_V1435" in style_v1435
assert (ROOT / "scripts" / "test_v1435_updater.py").is_file()
assert (ROOT / "scripts" / "test_v1435_worker_stats.py").is_file()
assert (ROOT / "scripts" / "test_v1435_node_worker_stats.py").is_file()

# --- v14.36 Workers time-series graph contract ------------------------------
# The System metrics page (Main) and the Node Dashboard chart per-pool
# busy/alive lines plus a Total busy line with an amber peak marker over the
# existing 1h-30d span selector; history samples to worker-history.jsonl on
# the metrics_sample_interval_seconds tick and is served by
# /workers-history.json (Main) and /panel/workers-history.json (Node) inside
# the metrics_retention_days window. The updater must gate on the markers and
# all four contract tests must ship.
metrics_history_v1436 = (ROOT / "app" / "metrics_history.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKER_HISTORY_V1436" in metrics_history_v1436
assert "STREAMFORGE_MAIN_WORKER_HISTORY_V1436" in main
assert "STREAMFORGE_NODE_WORKER_HISTORY_V1436" in node_app
assert "STREAMFORGE_WORKER_GRAPH_V1436" in node_app
dashboard_js_v1436 = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
assert "STREAMFORGE_WORKER_GRAPH_V1436" in dashboard_js_v1436
assert "STREAMFORGE_V1436_WORKER_GRAPH_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1436_updater.py").is_file()
assert (ROOT / "scripts" / "test_v1436_worker_history.py").is_file()
assert (ROOT / "scripts" / "test_v1436_node_worker_history.py").is_file()
assert (ROOT / "scripts" / "test_v1436_worker_history_frontend.py").is_file()

# --- v14.37 styled tables, full-width Workers chart ------------------------
# The Workers card keeps a styled thin scrollbar and the Node panel mirrors
# the table + chart layout; history rows carry the additive "rows" triples.
# The v14.37 per-PID mini-chart grid was deleted by v14.38 (replaced by the
# per-PID lines), so the chart/legend/grid contracts are asserted in the
# v14.38 block below; this section keeps only the v14.37-specific markers:
# the PID_CHARTS history marker, the table-scroll CSS, the data-worker-history
# container, the Node table marker, the updater gate and the three v14.37
# contract tests.
metrics_history_v1437 = (ROOT / "app" / "metrics_history.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437" in metrics_history_v1437
style_v1437 = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKERS_TABLE_SCROLL_V1437" in style_v1437
dashboard_html_v1437 = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
assert "data-worker-history" in dashboard_html_v1437
assert "STREAMFORGE_NODE_WORKERS_TABLE_V1437" in node_app
assert "STREAMFORGE_V1437_WORKERS_UI_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1437_updater.py").is_file()
assert (ROOT / "scripts" / "test_v1437_worker_history.py").is_file()
assert (ROOT / "scripts" / "test_v1437_node_worker_history.py").is_file()

# --- v14.38 workers chart per-PID lines + legend toggle + tooltip guard ---
# One Workers chart per surface draws every active worker PID as its own line
# next to Busy/Alive totals, with a click-to-toggle legend, a null-safe row
# capped tooltip and the v14.37 per-PID mini-chart grid removed. The updater
# gates on the v14.38 markers and the contract tests must ship.
dashboard_html_v1438 = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
assert "data-worker-series-legend" in dashboard_html_v1438
assert "data-worker-pid-grid" not in dashboard_html_v1438
dashboard_js_v1438 = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKER_PID_LINES_V1438" in dashboard_js_v1438
style_v1438 = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WORKER_PID_LINES_V1438" in style_v1438
node_app_v1438 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_WORKER_PID_LINES_V1438" in node_app_v1438
assert "data-node-worker-pid-grid" not in node_app_v1438
assert "STREAMFORGE_V1438_WORKER_LINES_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1438_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1438_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1438_worker_lines_frontend.py").is_file()

# --- v14.39 per-PID golden-angle colours + uncapped series + all-rows overlay ---
# Every worker PID gets its own distinct deterministic colour, the 12-PID
# series cap is gone (Workers chart and legend show every PID seen in the
# span), and the Workers chart hover floats an all-rows HTML tooltip with
# no `... +N more` while the other five charts keep the canvas box. The
# updater gates on the v14.39 markers and the contract tests must ship.
dashboard_js_v1439 = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_PID_COLORS_OVERLAY_V1439" in dashboard_js_v1439
node_app_v1439 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_PID_COLORS_OVERLAY_V1439" in node_app_v1439
assert "STREAMFORGE_V1439_PID_COLORS_OVERLAY_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1439_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1439_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1439_pid_colors_overlay_frontend.py").is_file()

# --- v14.40 split fullscreen rules (Firefox) + node overlay anchor ---
# Firefox lacks :-webkit-full-screen and drops a whole selector list that
# contains an unsupported pseudo-class, so the mixed fullscreen rules never
# applied there (rounded stage + letterboxed bands on both players). The
# lists are split per browser, and the node overlay anchors at the chart
# article instead of the Workers status card. The updater gates on the
# v14.40 markers and the contract tests must ship.
player_v1440 = (ROOT / "app" / "templates" / "player.html").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_PLAYER_FULLSCREEN_SPLIT_V1440" in player_v1440
node_app_v1440 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_PLAYER_FULLSCREEN_SPLIT_V1440" in node_app_v1440
assert ":fullscreen,.watch-frame:-webkit-full-screen" not in player_v1440
assert ".watch-frame:fullscreen,.watch-frame:-webkit-full-screen" not in node_app_v1440
assert "closest('[data-node-worker-history]')" in node_app_v1440
assert "STREAMFORGE_V1440_PLAYER_FULLSCREEN_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1440_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1440_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1440_player_fullscreen.py").is_file()

# --- v14.42 node Client-log fold meta on Client rows only ---
# v14.42 made the fold linear-ish but still precomputed all five per-row
# session helpers (four regex + json.loads) over every ring row although
# only Client rows can be playback/candidate rows; the final sort needs
# only the event epoch for the non-Client bulk, which now keeps just
# {'event': ...}. Mixed-ring 1.15s -> 0.16s, byte-identical output
# (perf guard in test_v1441_node_client_log_fold.py). The updater gates
# on the v14.42 marker and the contract tests must ship.
node_app_v1441 = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_CLIENT_LOG_FOLD_META_CLIENT_ONLY_V1442" in node_app_v1441
assert "if item not in playback_rows" not in node_app_v1441
assert "STREAMFORGE_V1442_NODE_CLIENT_LOG_FOLD_META_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1442_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1442_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1441_node_client_log_fold.py").is_file()

# --- v14.43 RTSP inputs read over TCP ---
# FFmpeg's default RTSP transport is UDP; the Main -> 192.168.8.6 path
# drops packets (22 decode errors/30s over UDP vs 0 over TCP) and copy
# mode published damaged H.264 that crashed player hardware decoders
# (viewers saw pause-play restart loops). build_input_args() now
# prepends -rtsp_transport tcp for rtsp:// and rtsps:// (per-source
# opt-out: |transport=udp), app/input_options.py ships in the updater
# FILES and the package gates on STREAMFORGE_V1443_RTSP_TCP_INPUT_V1.
# Contract tests: test_v1443_rtsp_tcp_input.py, test_v1443_updater.py.
input_options_src = (ROOT / "app" / "input_options.py").read_text(encoding="utf-8")
assert "STREAMFORGE_V1443_RTSP_TCP_INPUT_V1" in input_options_src
assert 'args += ["-rtsp_transport", transport]' in input_options_src
assert "app/input_options.py" in updater
assert "STREAMFORGE_V1443_RTSP_TCP_INPUT_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1443_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1443_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1443_rtsp_tcp_input.py").is_file()

# --- v14.44 idle progress sampling + supervisor opt-in ---
# FFmpeg prints progress only while writing frames, so a bursty output
# went silent between bursts and the panel showed the burst-instantaneous
# rate (T Sports 144,043 vs 14,516 kbps true; 112,654 kbps reproduced
# during a 4s idle). app/ffmpeg.py samples the last known counter on a
# 1s wall-clock cadence (STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING) and
# ships in FILES (absent since v12.82). The updater's
# STREAMFORGE_RESTART_SUPERVISOR=1 opt-in restarts the channel
# supervisor for command-changing releases; default keeps the V1416
# zero-downtime policy.
# Contract tests: test_v1444_progress_idle_sampling.py,
# test_v1444_updater_supervisor_optin.py, test_v1444_updater.py.
ffmpeg_src = (ROOT / "app" / "ffmpeg.py").read_text(encoding="utf-8")
assert "STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING" in ffmpeg_src
assert "stop_sampler.set()" in ffmpeg_src
assert "app/ffmpeg.py" in updater
assert "STREAMFORGE_RESTART_SUPERVISOR" in updater
assert (ROOT / "scripts" / "test_v1444_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1444_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1444_progress_idle_sampling.py").is_file()
assert (ROOT / "scripts" / "test_v1444_updater_supervisor_optin.py").is_file()

# --- v14.45 Node Updates mobile view ---
# Below 700px the global table-to-card rule turned .node-update-table into
# label-less stacked rows; a re-assert block (STREAMFORGE_NODE_UPDATE_
# MOBILE_V1445) keeps it a single-swipe scroll table with a visible header,
# exactly the Channels/log-table pattern. The Advanced panel moves to a
# full-width slot after the table (accordion, re-homed on resize/rotate).
# Desktop, backend, forms and polling unchanged; node_updates.html ships in
# FILES for the staged updater.
# Contract tests: test_v1445_node_updates_mobile.py, test_v1445_updater.py.
node_updates_src = (ROOT / "app" / "templates" / "node_updates.html").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_UPDATE_MOBILE_V1445" in node_updates_src
assert "data-mobile-panel-slot" in node_updates_src
assert "app/templates/node_updates.html" in updater
assert "STREAMFORGE_V1445_MOBILE_NODE_UPDATES_UPDATER" in updater
assert (ROOT / "scripts" / "test_v1445_updater.py").is_file()
assert (ROOT / "scripts" / "verify_v1445_patch_roundtrip.py").is_file()
assert (ROOT / "scripts" / "test_v1445_node_updates_mobile.py").is_file()

print("PASS: SI_SECRET_PASSWORD_QR7B2MVD v14.45 Node Updates mobile release contract (v14.44 idle sampling + supervisor opt-in carried, v14.43 RTSP-TCP input carried, v14.42 node client log fold carried, v14.40 player fullscreen carried, v14.39 pid colors overlay carried, v14.38 worker lines carried, v14.36 worker graph carried v14.34 allowance serial, v14.33 local/main order, v14.32 expiry size, v14.31 timezone, v14.30 phone-compact and v14.29 uptime-days contracts intact)")
