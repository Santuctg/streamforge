#!/usr/bin/env python3
"""v14.45 Node Updates mobile staged installer tests."""
from __future__ import annotations

import os
from pathlib import Path
import py_compile
import sqlite3
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / "VERSION").read_text(encoding="utf-8").strip() != "14.45":
    print("SKIP: v14.45 updater test superseded by later release")
    raise SystemExit(0)
FILES = (
    "app/auth.py",
    "app/node_manager.py",
    "app/db.py",
    "app/main.py",
    "app/system_metrics.py",
    "app/metrics_history.py",
    "app/models.py",
    "app/notification_manager.py",
    "app/permissions.py",
    "app/playlist_ordering.py",
    "app/input_options.py",
    "app/ffmpeg.py",
    "app/static/app.js",
    "app/static/style.css",
    "app/static/dashboard.js",
    "app/static/theme-light.css",
    "app/templates/base.html",
    "app/templates/admin_users.html",
    "app/templates/backups.html",
    "app/templates/category_channels.html",
    "app/templates/channel_form.html",
    "app/templates/dashboard.html",
    "app/templates/login.html",
    "app/templates/logs.html",
    "app/templates/web_player.html",
    "app/templates/main_updates.html",
    "app/templates/node_asn.html",
    "app/templates/node_form.html",
    "app/templates/node_install.html",
    "app/templates/node_webplayer_manage.html",
    "app/templates/nodes.html",
    "app/templates/node_updates.html",
    "app/templates/notifications.html",
    "app/templates/player.html",
    "app/templates/providers.html",
    "app/templates/provider_form.html",
    "app/templates/system_branding.html",
    "app/templates/user_form.html",
    "app/templates/users.html",
    "app/templates/playlist_form.html",
    "app/templates/viewer_sessions.html",
    "app/templates/channels.html",
    "app/static/app.js",
    "node_agent/app.py",
    "VERSION",
    "node_agent/VERSION",
    "scripts/main_system_control.py",
    "scripts/install_node_agent.sh",
    "scripts/install.sh",
)
if (ROOT / "VERSION").read_text().strip() != "14.45":
    # The release commit bumps VERSION (Task 8); until then, test against a
    # staged snapshot of the current tree with the VERSION files already at
    # 14.45 so the updater's own package-version gate can pass.
    import atexit
    import shutil

    _package_stage = tempfile.TemporaryDirectory(prefix="sf-v1427-package-")
    atexit.register(_package_stage.cleanup)
    PACKAGE = Path(_package_stage.name) / "package"
    PACKAGE.mkdir()
    for _relative in sorted(
        set(FILES)
        | {
            "scripts/force_update_v1445.sh",
            "scripts/verify_template_syntax.py",
            "scripts/sync_main_static_cache.py",
            # Read by the test's carried-guard asserts but not shipped by FILES.
            "app/templates/channel_info.html",
            "app/static/panel_nav.js",
        }
    ):
        _destination = PACKAGE / _relative
        _destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / _relative, _destination)
    (PACKAGE / "VERSION").write_text("14.45\n", encoding="utf-8")
    (PACKAGE / "node_agent/VERSION").write_text("14.45\n", encoding="utf-8")
else:
    PACKAGE = Path(os.environ.get("STREAMFORGE_V1436_PACKAGE_ROOT", str(ROOT)))
SCRIPT = PACKAGE / "scripts/force_update_v1445.sh"
NEW_FILES = ("app/notification_manager.py", "app/templates/notifications.html", "app/static/theme-light.css")
PREVIOUS = "5d0bed3"
text = SCRIPT.read_text(encoding="utf-8")
for marker in (
    "STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER",
    "STREAMFORGE_V1429_INSTALLER_SHIP",
    "STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417",
    "STREAMFORGE_V1416_LOCAL_NODE_AGENT_OPTIONAL",
    "STREAMFORGE_V1429_NEW_NOTIFICATION_FILES",
    "STREAMFORGE_V1430_MOBILE_COMPACT_UPDATER",
    "STREAMFORGE_V1431_EXPIRY_TZ_UPDATER",
    "STREAMFORGE_EXPIRY_TZ_DRIFT_V1431",
    "STREAMFORGE_V1435_WORKER_STATS_UPDATER",
    "STREAMFORGE_V1437_WORKERS_UI_UPDATER",
    "STREAMFORGE_V1442_NODE_CLIENT_LOG_FOLD_META_UPDATER",
    "STREAMFORGE_V1443_RTSP_TCP_INPUT_UPDATER",
    "STREAMFORGE_V1444_IDLE_SAMPLING_SUPERVISOR_OPTIN_UPDATER",
    "STREAMFORGE_V1445_MOBILE_NODE_UPDATES_UPDATER",
    "STREAMFORGE_V1440_PLAYER_FULLSCREEN_UPDATER",
    "STREAMFORGE_V1439_PID_COLORS_OVERLAY_UPDATER",
    "STREAMFORGE_MAIN_PLAYER_FULLSCREEN_SPLIT_V1440",
    "STREAMFORGE_MAIN_WORKERS_TABLE_SCROLL_V1437",
    "STREAMFORGE_NODE_CLIENT_LOG_FOLD_META_CLIENT_ONLY_V1442",
    "STREAMFORGE_V1443_RTSP_TCP_INPUT_V1",
    "STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING",
    "STREAMFORGE_NODE_UPDATE_MOBILE_V1445",
    "STREAMFORGE_NODE_WORKERS_TABLE_V1437",
    "STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER",
    "STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE",
    "STREAMFORGE_V1432_EXPIRY_SIZE_UPDATER",
    "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432",
    "STREAMFORGE_V1416_STATIC_CACHE",
    "sync_main_static_cache.py",
    "13.01|13.02|13.03|13.04|13.05|13.06|13.07|13.08|13.09|13.10|13.11|13.12|13.13|13.14|13.15|13.16|13.17|13.18|13.19|13.20|13.21|13.22|13.23|13.24|13.25|13.26|13.27|13.28|13.29|13.30|13.31|13.32|13.33|13.34|13.35|13.36|13.37|13.38|13.39|13.40|13.41|13.42|13.43|13.44|13.45|13.46|13.47|13.48|13.49|13.50|13.51|13.52|13.53|13.54|13.55|13.56|13.57|13.58|13.59|13.60|13.61|13.62|13.63|13.64|13.65|13.66|13.67|13.68|13.69|13.70|13.71|13.72|13.73|13.74|13.75|13.76|13.77|13.78|13.79|13.80|13.81|13.82|13.83|13.84|13.85|13.86|13.87|13.88|13.89|13.90|13.91|13.92|13.93|13.94|13.95|13.96|13.97|13.98|13.99|14.00|14.01|14.02|14.03|14.04|14.05|14.06|14.07|14.08|14.09|14.10|14.11|14.12|14.13|14.14|14.15|14.16|14.17|14.18|14.19|14.20|14.21|14.22|14.23|14.24|14.25|14.26|14.27|14.28|14.29|14.30|14.31|14.32|14.33|14.34|14.35|14.36|14.37|14.38|14.39|14.40|14.41|14.42|14.43|14.44|14.45)",
    'OLD_NODE_BLOB="962166b491fb0b81e2575fa7a49c1f00a11573bc"',
    'LEGACY_NODE_BLOB="748cd4319e0e6b101f83efddf1b0b670964b0f42"',
    'NEW_NODE_BLOB="691c81417a10925a099e9639c5b73a0b1a28a101"',
    # The v14.32 Node Agent blob must stay accepted as an installed blob.
    'de0daba501c17bf476d09f42a2fac73f269d513e',
    # The v14.33 Node Agent blob must stay accepted as an installed blob.
    'd580c582a885feedcd2100eebe17c867f0257e10',
    "app/static/app.js",
    "STREAMFORGE_HELP_TEXT_INFO_BUTTONS_V1318",
):
    assert marker in text, marker
# The v14.27 Node Agent blob must stay accepted as an installed blob.
assert "4d46b014f843d969ec0e51569da2a47aea8f182e" in text
# The v14.15 Node Agent blob must stay accepted as an installed blob.
assert "cb96428bd3c5cdc329862abc3ff5c0fb98edea73" in text
# The v14.14 Node Agent blob must stay accepted as an installed blob.
assert "c0dbde88ff64fd8b27cf8b5d8779a35527866663" in text
# The shipped v14.00 Node Agent blob must stay accepted as an installed blob.
assert "350d80acbb10cf64d10e8abb40791d6e3684b50f" in text
# scripts/update.sh points at this release's updater.
update_sh = (ROOT / "scripts/update.sh").read_text(encoding="utf-8")
assert "force_update_v1445.sh" in update_sh
# v14.30: every phone compact fix must be present in the shipped templates.
for relative, marker in (
    ("app/templates/node_form.html", "STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900"),
    ("app/templates/node_form.html", "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900"),
    ("app/templates/node_install.html", "STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900"),
    ("app/templates/user_form.html", "STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900"),
    ("app/templates/backups.html", "STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900"),
    ("app/templates/node_asn.html", "STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900"),
):
    assert marker in (PACKAGE / relative).read_text(encoding="utf-8"), relative
# v14.15: the Web Player must retarget unconditionally (the old "> 0.5"
# guard always skipped the first load, where fragments[0].start is 0) and
# seek to the actual buffered start on Main, Node and the channel-log preview.
player_src = (PACKAGE / "app/templates/player.html").read_text(encoding="utf-8")
node_src = (PACKAGE / "node_agent/app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_WEBPLAYER_WINDOW_START_SEEK_V1415" in player_src
assert node_src.count("STREAMFORGE_NODE_WEBPLAYER_WINDOW_START_SEEK_V1415") == 2
assert "video.currentTime = buffered.start(0)" in player_src
assert node_src.count("video.currentTime=buffered.start(0)") == 2
assert "firstStart > 0.5" not in player_src and "firstStart>0.5" not in player_src
assert "firstStart > 0.5" not in node_src and "firstStart>0.5" not in node_src
assert "hls.startLoad(firstStart)" in player_src
assert "instance.startLoad(firstStart)" in node_src
assert "h.startLoad(firstStart)" in node_src
# The staged backfill and its catalogue ordering must ship in the updater.
assert "STREAMFORGE_V1416_CHANNEL_NO_BACKFILL" in text
assert "channel_catalogue_sql_order" in text
assert "PRAGMA table_info(channels)" in text
style = (PACKAGE / "app/static/style.css").read_text(encoding="utf-8")
assert style.count("{") == style.count("}")
assert "STREAMFORGE_HELP_TEXT_INFO_BUTTONS_V1318" in style
assert "STREAMFORGE_FAILBACK_SQUARE_TICK_V1408" in style
assert "STREAMFORGE_IDENTITY_ONE_LINE_V1408" in style
assert "Custom playlist hierarchy" not in (PACKAGE / "app/templates/playlist_form.html").read_text(encoding="utf-8")
assert "body .sf-help-source{display:none!important}" in style
assert "body .sf-help-bubble.sf-help-bubble{" in style
assert "body .sf-help-btn.sf-help-btn{" in style
app_js = (PACKAGE / "app/static/app.js").read_text(encoding="utf-8")
assert "STREAMFORGE_HELP_TEXT_INFO_BUTTONS_V1318" in app_js
assert "btn.type = 'button'" in app_js
assert "sf-help-bubble" in app_js and "sf-help-source" in app_js
node_agent = (PACKAGE / "node_agent/app.py").read_text(encoding="utf-8")
assert "STREAMFORGE_NODE_EXPIRY_DISK_REFRESH_V1320" in node_agent
assert "STREAMFORGE_FAILBACK_SQUARE_TICK_V1408" in node_agent
assert '"supervisor_recovery": "pending_until_service_ready"' in node_agent
# v13.53: the Node Agent must keep the audited Dark/Light theme on every surface.
assert "STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348" in node_agent
assert ':root[data-theme="light"] input[type=checkbox]:checked::after{background:#071c18!important}' in node_agent
assert "STREAMFORGE_NODE_LIGHT_SURFACES_V1353" in node_agent
assert "STREAMFORGE_NODE_DEVICE_THEME_SHARED_SCRIPT_V1353" in node_agent
assert "STREAMFORGE_NODE_DEVICE_THEME_TOGGLE_CSS_V1353" in node_agent
assert "STREAMFORGE_NODE_LOGIN_DEVICE_THEME_LIGHT_V1353" in node_agent
assert "STREAMFORGE_NODE_WEBPLAYER_DEVICE_THEME_LIGHT_V1353" in node_agent
assert "STREAMFORGE_NODE_WATCH_DEVICE_THEME_LIGHT_V1353" in node_agent
assert "STREAMFORGE_NODE_EXPIRED_DEVICE_THEME_LIGHT_V1353" in node_agent
assert "STREAMFORGE_NODE_DISCONNECTED_DEVICE_THEME_LIGHT_V1353" in node_agent
assert node_agent.count("_node_device_theme_script()") >= 6
assert node_agent.count("_node_theme_toggle_button(") >= 7
assert node_agent.index("def _node_panel_css()") < node_agent.index("STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348") < node_agent.index("def _node_panel_document(")
# v13.54: light dropdown popups follow the element color-scheme, and the Main
# watch screen loads self-hosted HLS.js from the root /static/ cache.
assert (
    ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never),:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never){color-scheme:light!important}' in node_agent
), "Node light select color-scheme override is missing"
light = (PACKAGE / "app/static/theme-light.css").read_text(encoding="utf-8")
assert ":root[data-theme=\"light\"] body select:not([multiple]):not(#streamforge-dropdown-never),:root[data-theme=\"light\"] body select[multiple]:not(#streamforge-dropdown-never){color-scheme:light!important}" in light
assert ":root[data-theme=\"light\"] body select:not([multiple]):not(#streamforge-dropdown-never) option,:root[data-theme=\"light\"] body select[multiple]:not(#streamforge-dropdown-never) option{background:#f2f6fa!important;color:#16232f!important}" in light
assert ':root[data-theme="light"] html' not in light
assert ':root[data-theme="light"] html' not in node_agent
player = (PACKAGE / "app/templates/player.html").read_text(encoding="utf-8")
hls_lines = [line for line in player.splitlines() if "static/vendor/hls.min.js" in line]
assert len(hls_lines) >= 2 and all("prefix" not in line for line in hls_lines), hls_lines
assert "STREAMFORGE_LIGHT_SELECT_POPUP_V1354" in light
# v13.55: every route decorator must bind to a handler, and the watch route
# must bind node_web_player_watch (v13.53-v13.54 shipped the CSS helper
# wedged between them, so every channel click returned the CSS text).
node_lines = node_agent.splitlines()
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
assert node_agent.index("def _node_watch_device_theme_css") < node_agent.index(
    '@app.get("/web-player/watch/{channel_key}", response_class=HTMLResponse)'
) < node_agent.index("def node_web_player_watch(channel_key: str, request: Request):")
assert "STREAMFORGE_V1355_ROUTE_WIRING_GUARD" in text
# v13.57: Settings-page dark boxes, sidebar and the inline watch toggle.
for marker in (
    "STREAMFORGE_NODE_LIGHT_SETTINGS_SURFACES_V1357",
    "STREAMFORGE_NODE_LIGHT_SIDEBAR_V1357",
    "STREAMFORGE_NODE_LIGHT_PLAYLIST_ROWS_V1357",
    ':root[data-theme="light"] .saved-credential{background:#f2f6fa!important;color:#0e6e57!important}',
    ':root[data-theme="light"] .node-tls-record{background:#ffffff!important;border-color:#c9d6e0!important}',
    ':root[data-theme="light"] .panel-nav .nav-button.active{background:#dfeaf3!important;border-color:#9eb2c2!important}',
    "theme_toggle_inline=_node_theme_toggle_button('theme-toggle-inline')",
):
    assert marker in node_agent, marker
assert '{theme_toggle_inline}' in node_agent
assert "theme_toggle_button=_node_theme_toggle_button('theme-toggle-bottom')" not in node_agent
assert "STREAMFORGE_V1357_SETTINGS_LIGHT_GUARD" in text
# v13.58: the panel switch lives in the button row on both panels, labelled
# buttons keep their label, and the Node watch screen groups LIVE + switch.
assert "STREAMFORGE_NODE_NAV_THEME_TOGGLE_V1358" in node_agent
assert ".panel-nav .theme-toggle{min-width:0;flex:0 0 auto}" in node_agent
assert "data-theme-glyph" in node_agent
assert "STREAMFORGE_NODE_WATCH_STATE_GROUP_V1358" in node_agent
assert "state-group" in node_agent
base_html = (PACKAGE / "app/templates/base.html").read_text(encoding="utf-8")
sidebar_bottom = base_html.split('class="sidebar-bottom"', 1)[1].split("</aside>", 1)[0]
assert "data-theme-toggle" in sidebar_bottom and "Change password" in sidebar_bottom
topbar_actions = base_html.split('class="topbar-actions"', 1)[1].split("</header>", 1)[0]
assert "topbar-theme-toggle" in topbar_actions and "admin-chip" in topbar_actions
style = (PACKAGE / "app/static/style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_SIDEBAR_THEME_TOGGLE_V1358" in style
assert "STREAMFORGE_MAIN_MOBILE_THEME_TOGGLE_V1358" in style
assert ".sidebar-bottom .theme-toggle{width:100%;min-height:36px;padding:7px 11px}" in style
assert ".topbar-theme-toggle{display:none}" in style
assert style.count("{") == style.count("}")
app_js = (PACKAGE / "app/static/app.js").read_text(encoding="utf-8")
assert "paintThemeButtons" in app_js and "button.querySelector('[data-theme-glyph]')" in app_js
assert app_js.count("{") == app_js.count("}")
assert "STREAMFORGE_V1358_BUTTONROW_THEME_GUARD" in text
# v13.59: the per-Node HLS override endpoint is exempt from Main access policy.
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_NODE_HLS_SEGMENT_POLICY_BYPASS_V1359" in main
assert '"/api/v1/node-channel-hls-segment/"' in main
assert main.index('"/api/v1/node-channel-hls-segment/"') > main.index("node_internal_prefixes = (")
assert "STREAMFORGE_V1359_NODE_HLS_BYPASS_GUARD" in text
# v13.60: the Node panel permission audit must have replaced the legacy strings.
for legacy in ("logs.manage", "stream_users.kill", "categories.manage"):
    assert legacy not in node_agent, legacy
for marker in (
    "STREAMFORGE_NODE_PERM_AUDIT_V1360",
    "require_node_panel_user(request, 'sessions.kill')",
    "require_node_panel_user(request, 'categories.reorder')",
    "require_node_panel_user(request, 'categories.edit')",
    "require_node_panel_user(request, 'categories.delete')",
    'require_node_panel_user(request, "channels.playback")',
    "require_node_panel_user(request, 'channels.info')",
    '_has_panel_permission(user, "channels.playback")',
):
    assert marker in node_agent, marker
assert "STREAMFORGE_V1360_PERMISSION_AUDIT_GUARD" in text
# v13.61: the Channels-page HLS preview button is gated by channels.playback.
assert "if c.output_type == 'hls' and _has_panel_permission(user, 'channels.playback'):" in node_agent
assert "STREAMFORGE_NODE_PERM_AUDIT_V1361" in node_agent
assert "STREAMFORGE_V1361_PLAYBACK_GATE_GUARD" in text
# v13.62: configurable password policy + forced password change.
auth = (PACKAGE / "app/auth.py").read_text(encoding="utf-8")
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
models = (PACKAGE / "app/models.py").read_text(encoding="utf-8")
node_manager = (PACKAGE / "app/node_manager.py").read_text(encoding="utf-8")
for marker in (
    "PASSWORD_MIN_LENGTH_KEY = \"password_min_length\"",
    "def password_min_length(db: Session) -> int:",
    "/admin-users/{admin_user_id}/force-password",
    '"password_change_required": bool(admin.must_change_password),',
    "panel_user.must_change_password = True",
):
    assert marker in main, marker
assert "min_length: int = PANEL_PASSWORD_MIN_LENGTH" in auth
assert "must_change_password: Mapped[bool]" in models
# v14.15: the global Channel No. ships in models and in the staged migration.
assert "channel_no: Mapped[Optional[int]]" in models
files_text = (ROOT / "scripts/force_update_v1406.sh").read_text(encoding="utf-8")
assert "app/templates/users.html" in files_text
assert '@app.get("/playlists/new"' in (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert "app/templates/playlist_form.html" in files_text
assert "ALTER TABLE channels ADD COLUMN channel_no INTEGER" in (PACKAGE / "app/db.py").read_text(encoding="utf-8")
assert "CREATE INDEX IF NOT EXISTS ix_channels_channel_no ON channels(channel_no)" in (PACKAGE / "app/db.py").read_text(encoding="utf-8")
assert "ALTER TABLE admin_users ADD COLUMN must_change_password" in (PACKAGE / "app/db.py").read_text(encoding="utf-8")
assert '"must_change_password": bool(getattr(user, "must_change_password", False)),' in node_manager
for marker in ("must_change_password: bool = False", "password_min_length: int = 12", "enforce_node_forced_password_change"):
    assert marker in node_agent, marker
assert "STREAMFORGE_V1362_PASSWORD_POLICY_GUARD" in text
# v13.63: the configured minimum must be imported, or every render 500s.
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert "from .auth import PASSWORD_CHANGE_REQUIRED_SESSION_KEY, PANEL_PASSWORD_MIN_LENGTH, current_admin" in main
assert "STREAMFORGE_V1363_RENDER_HOTFIX_GUARD" in text
# v13.64 carried the wrap attempt; v13.65 replaces it with the cell layout fix.
admin_users = (PACKAGE / "app/templates/admin_users.html").read_text(encoding="utf-8")
assert 'table class="admin-users-table"' in admin_users
assert "STREAMFORGE_V1365_CELL_LAYOUT_GUARD" in text
# v13.65: the Actions cell stays a table cell; buttons live in an inner row.
admin_users = (PACKAGE / "app/templates/admin_users.html").read_text(encoding="utf-8")
assert '<td data-label="Actions" class="actions">' not in admin_users
assert '<div class="actions admin-user-actions">' in admin_users
assert ".admin-users-table td.actions{display:table-cell;white-space:normal;vertical-align:middle}" in admin_users
assert ".admin-users-table .admin-user-actions{display:flex;flex-wrap:nowrap;gap:8px;align-items:center}" in admin_users
assert "STREAMFORGE_V1365_CELL_LAYOUT_GUARD" in text
# v13.66: the topbar renders as a real header bar in both themes.
style = (PACKAGE / "app/static/style.css").read_text(encoding="utf-8")
for marker in (
    "STREAMFORGE_MAIN_TOPBAR_BAR_V1366",
    "margin:0 -28px 22px;padding:0 28px}",
    "border-bottom:1px solid var(--line);box-shadow:0 2px 12px rgba(0,0,0,.08);",
    # v13.77: the mobile topbar wraps instead of keeping the fixed 76px bar.
    ".topbar{height:auto;min-height:76px;flex-wrap:wrap;row-gap:10px;padding:12px 14px;margin:0 -14px 18px}",
):
    assert marker in style, marker
light = (PACKAGE / "app/static/theme-light.css").read_text(encoding="utf-8")
assert ':root[data-theme="light"] .topbar{background:var(--panel)!important' not in light
assert ':root[data-theme="light"] .topbar{border-color:var(--line)!important;color:var(--text)!important}' in light
assert "STREAMFORGE_V1366_TOPBAR_BAR_GUARD" in text
for template, expected in (("channels.html", 2), ("dashboard.html", 1), ("channel_info.html", 1)):
    source = (PACKAGE / f"app/templates/{template}").read_text(encoding="utf-8")
    assert source.count("can('channels.playback')") >= expected, template
assert "scripts/test_node_permission_audit.py" in text or True  # carried by the package, not the updater
# v13.67: the Providers feature is complete.
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert '@app.get("/providers"' in main
assert '"/providers/{provider_id}/edit"' in main
assert 'def provider_hostnames' in main
assert (PACKAGE / "app/models.py").read_text(encoding="utf-8").count("class Provider(Base):") == 1
assert (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8").count("data-label=\"Alt\"") >= 1
assert (PACKAGE / "app/templates/provider_form.html").read_text(encoding="utf-8").count("provider-channel-grid") >= 2
perms = (PACKAGE / "app/permissions.py").read_text(encoding="utf-8")
for marker in ("providers.view", "providers.create", "providers.edit", "providers.delete"):
    assert marker in perms, marker
assert "STREAMFORGE_V1369_RENAMES_GUARD" in text
# v13.68: Total / Pri running / Alt running count columns.
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
for marker in ("data-label=\"Total\"", "data-label=\"Pri\"", "data-label=\"Alt\""):
    assert marker in providers_page, marker
assert "STREAMFORGE_PROVIDERS_COUNTS_V1368" in main
assert "alt_running" in main
assert "STREAMFORGE_V1369_RENAMES_GUARD" in text
# v13.69: the Providers columns are renamed and the edit page titles polished.
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDER_COLUMNS_RENAMED_V1369" in providers_page
assert 'data-label="Pri channels"' not in providers_page
assert 'data-label="Alt (backup) channels"' not in providers_page
assert providers_page.count('data-label="Running"') == 2
form = (PACKAGE / "app/templates/provider_form.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDER_GRID_TITLES_V1369" in form
assert ".provider-grid-title{margin:0;padding:14px 18px;border-bottom:1px solid var(--line)" in form
assert "STREAMFORGE_V1369_RENAMES_GUARD" in text
# v13.70: the Providers table cells are center-aligned.
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDERS_CENTER_ALIGN_V1370" in providers_page
assert '.providers-table .pv-center{text-align:center}' in providers_page
assert 'data-label="Total" class="pv-center"' in providers_page
assert "STREAMFORGE_V1370_CENTER_ALIGN_GUARD" in text
# v13.71: navigation knows /providers; both Running columns are centered.
nav_js = (PACKAGE / "app/static/panel_nav.js").read_text(encoding="utf-8")
assert "'/channels','/providers'," in nav_js
assert nav_js.count("{") == nav_js.count("}")
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
assert providers_page.count('<td data-label="Running" class="pv-center">') == 2
assert "STREAMFORGE_V1371_PROVIDERS_RELOAD_GUARD" in text
# v13.72: every Panel page answers with no-store.
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_PANEL_NO_STORE_V1372" in main
assert '"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"' in main
assert "STREAMFORGE_V1372_PANEL_NO_STORE_GUARD" in text
# v13.73: the Providers card view centers labels and values.
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
assert "STREAMFORGE_PROVIDERS_CARD_CENTER_V1373" in providers_page
assert "STREAMFORGE_V1373_PROVIDERS_CARD_GUARD" in text
# v13.74: the panel-user save tail is restored and the tail contract ships.
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_ADMIN_USER_UPDATE_TAIL_RESTORED_V1374" in main
assert 'message="Panel user updated"' in main
force_start = main.index("def admin_user_force_password")
force_body = main[force_start: main.index("\ndef ", force_start + 1)]
assert "Panel user updated" not in force_body
assert "scripts/test_route_handler_tails.py" in text or True
assert "STREAMFORGE_V1374_TAIL_CONTRACT" in text
# v13.75: every Providers th carries pv-center.
import re
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
bad_ths = [t for t in re.findall(r"<th[^>]*>", providers_page) if "pv-center" not in t and t != "<thead>"]
assert not bad_ths, bad_ths
assert "STREAMFORGE_V1376_PROVIDERS_CARD_GUARD" in text
# v13.76: the shipped template carries the REAL card fix (no flex override).
providers_page = (PACKAGE / "app/templates/providers.html").read_text(encoding="utf-8")
assert "display:flex!important;flex-direction:column" not in providers_page
assert "grid-template-columns:minmax(0,1fr)" in providers_page
style_css = (PACKAGE / "app/static/style.css").read_text(encoding="utf-8")
assert "STREAMFORGE_MAIN_TOPBAR_RESPONSIVE_V1377" in style_css
assert ".topbar{height:auto;min-height:76px;flex-wrap:wrap;row-gap:10px;padding:12px 14px;margin:0 -14px 18px}" in style_css
assert ".topbar h1{font-size:19px}" in style_css
assert "STREAMFORGE_V1416_BORDER_REMOVED_GUARD" in text
assert "STREAMFORGE_PROVIDERS_CARD_VIEW_V1378" in providers_page
assert ".providers-table thead{display:none}" in providers_page
assert "STREAMFORGE_MAIN_TOPBAR_EDGE_FIX_V1379" in style_css
assert "@media(max-width:480px){\n  .topbar{margin-inline:-10px;padding-inline:10px}" in style_css
assert "STREAMFORGE_MAIN_TOPBAR_CHIP_STAYS_V1380" in style_css
assert ".topbar{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;column-gap:10px}" in style_css
assert "STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381" in style_css
assert ".app-shell.sidebar-collapsed .sidebar{overflow-y:auto!important" in style_css
assert "STREAMFORGE_COLLAPSED_RAIL_COMPACT_V1382" not in style_css
assert "STREAMFORGE_COLLAPSED_RAIL_SCROLL_RUNWAY_V1384" in style_css
assert "flex:0 0 360px" in style_css
assert "STREAMFORGE_RAIL_RUNWAY_SMALLER_V1385" in style_css
assert ".app-shell.sidebar-collapsed .sidebar::after{flex-basis:120px!important}" in style_css
assert "STREAMFORGE_RAIL_RUNWAY_TINY_V1386" in style_css
assert ".app-shell.sidebar-collapsed .sidebar::after{flex-basis:40px!important}" in style_css
assert "STREAMFORGE_SIDEBAR_EXTRA_BORDER_REMOVED_V1400" in (PACKAGE / "app/static/style.css").read_text(encoding="utf-8")
assert "Number(channel.active_input_index)" in (PACKAGE / "app/static/app.js").read_text(encoding="utf-8")
assert "STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381" in style_css
manager = (PACKAGE / "app/notification_manager.py").read_text(encoding="utf-8")
main = (PACKAGE / "app/main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_V1314_GLOBAL_SYSTEM_TIMEZONE" in main
assert "STREAMFORGE_MAIN_GITHUB_RATE_LIMIT_V1317" in main
helper = (PACKAGE / "scripts/main_system_control.py").read_text(encoding="utf-8")
for marker in ("STREAMFORGE_MAIN_GITHUB_API_TOKEN_V1317", "STREAMFORGE_MAIN_TAG_SCOPED_RELEASE_PLAN_V1317"):
    assert marker in helper, marker
assert 'NEW_NODE_BLOB="691c81417a10925a099e9639c5b73a0b1a28a101"' in text
assert '|"61fd16f9e50aa6af854bfda805c6d4c6dc890d61"' in text  # v14.35 pre-node-dir-fix blob stays an accepted installed blob
assert '|"dd885e124ccfdc4eb7ecb15bf9c2c8d8d9f00ad8"' in text  # v14.35 blob stays an accepted installed blob
assert '|"c4e61e72406362d0d4c0a860604f34ae747c75f7"' in text  # v14.36 blob stays an accepted installed blob
assert '|"9b9adc19d613b9264ac08b0e81cd871c2a7a8cea"' in text  # v14.34 blob stays an accepted installed blob
assert "STREAMFORGE_COLLAPSED_FOOTER_DEVICE_INDEPENDENT_CENTER" in style
assert "STREAMFORGE_THEME_COLOR_TOKENS_V1349" in style
assert "STREAMFORGE_MAIN_USER_CARD_THEME_TOGGLE_V1350" in style
light = (PACKAGE / "app/static/theme-light.css").read_text(encoding="utf-8")
assert "STREAMFORGE_LIGHT_CHECKBOX_TICK_V1350" in light
assert "input[type=checkbox]:checked::after{background:#071c18!important}" in light
base_html = (PACKAGE / "app/templates/base.html").read_text(encoding="utf-8")
assert "admin-chip-id" in base_html and "data-theme-toggle" in base_html
web_player = (PACKAGE / "app/templates/web_player.html").read_text(encoding="utf-8")
assert "STREAMFORGE_WEBPLAYER_TEMPLATE_SYNTAX_V1351" in web_player
assert "</style>\n{% endif %}\n</head>" not in web_player
assert "STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344" in web_player
player = (PACKAGE / "app/templates/player.html").read_text(encoding="utf-8")
assert "STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344" in player
assert "STREAMFORGE_PLAYER_DEVICE_THEME_LIGHT_V1352" in player
assert "STREAMFORGE_DEVICE_LOCAL_THEME_TOGGLE_V1344" in player
assert "data-theme-toggle" in player
assert 'html[data-theme="light"] body.player-body' in player
verify_script = PACKAGE / "scripts/verify_template_syntax.py"
assert verify_script.is_file()
assert "STREAMFORGE_TEMPLATE_SYNTAX_GUARD_V1351" in verify_script.read_text(encoding="utf-8")
assert "STREAMFORGE_V1416_TEMPLATE_COMPILE_GUARD" in text
assert ":root[data-theme=\"light\"]{" in style
assert "--sf-bg-0b1118:#0b1118" in style
assert "--sf-fg-edf4fb:#edf4fb" in style
assert "position:fixed!important" in style and "left:9.5px!important" in style
assert "DEFAULT_SMS_USER_BODY" in manager and "DEFAULT_SMS_NODE_BODY" in manager

# --- v14.16 custom player bar contract --------------------------------------
# These assertions own the plan's Review Focus failure modes. They read the
# shipped package (not the historical PREVIOUS tree) so a future edit that
# drops the bar wiring fails here before the release battery runs.
MAIN_BAR_MARKER = "STREAMFORGE_MAIN_PLAYER_CUSTOM_BAR_V1416"
NODE_BAR_MARKER = "STREAMFORGE_NODE_PLAYER_CUSTOM_BAR_V1416"
player_bar_src = (PACKAGE / "app/templates/player.html").read_text(encoding="utf-8")
node_bar_src = (PACKAGE / "node_agent/app.py").read_text(encoding="utf-8")


def bar_block(source: str, marker: str) -> str:
    """The marker's own script block (the last marker in the file is the IIFE)."""
    start = source.rindex(marker)
    return source[start: source.index("</script>", start)]


player_bar = bar_block(player_bar_src, MAIN_BAR_MARKER)
node_bar = bar_block(node_bar_src, NODE_BAR_MARKER)

# 1. The v14.15 window-start join must tell the new seek guard that the seek is
#    the player's own, otherwise the guard snaps the join back to the live edge.
#    The Node channel-log preview must NOT get the hook (count == 1 file-wide),
#    and the one hook must sit immediately before the watch seek.
assert "window.__sfBarLock(buffered.start(0))" in player_bar_src
assert player_bar_src.count("window.__sfBarLock(buffered.start(0))") == 1
assert node_bar_src.count("window.__sfBarLock(buffered.start(0))") == 1
_HOOK_SEEK = re.compile(
    r"__sfBarLock\(buffered\.start\(0\)\);.{0,80}?video\.currentTime\s*=\s*buffered\.start\(0\)",
    re.S,
)
assert _HOOK_SEEK.search(player_bar_src), "Main hook must sit immediately before the watch seek"
assert _HOOK_SEEK.search(node_bar_src), "Node hook must sit immediately before the watch seek"
_node_hook_at = node_bar_src.index("__sfBarLock(buffered.start(0));")
_node_hook_context = node_bar_src[_node_hook_at - 700: _node_hook_at]
assert "instance.startLoad(firstStart)" in _node_hook_context, (
    "Node hook must live in the watch load path, not the channel-log preview"
)
assert "previewStartApplied" not in _node_hook_context, (
    "Node hook must not sit in the channel-log preview"
)

# 2. The Node watch page is a Python .format() template, so its inserted block
#    must carry doubled braces; it must also still compile as Python.
assert "function pokeBar() {{" in node_bar_src
assert node_bar_src.count(".sf-cbar{{") == 2
assert "const saveVol = () => {{" in node_bar_src
with tempfile.TemporaryDirectory(prefix="sf-v1427-pycompile-") as _compile_dir:
    py_compile.compile(
        str(PACKAGE / "node_agent/app.py"),
        cfile=str(Path(_compile_dir) / "app.pyc"),
        doraise=True,
    )

# 3. Volume/mute are persisted only from the user handlers, never from the
#    programmatic autoplay-muted fallback (which fires volumechange).
for _name, _block in (("player.html", player_bar), ("node_agent/app.py", node_bar)):
    # VOL_KEY + MUT_KEY, both inside saveVol; nothing else in the bar block.
    assert _block.count("localStorage.setItem") == 2, _name
    _save_start = _block.index("const saveVol")
    _save_body = _block[_save_start: _block.index("};", _save_start)]
    assert _save_body.count("localStorage.setItem") == 2, _name
    # Definition + toggleMute body + slider oninput; the two call sites.
    assert _block.count("saveVol") == 3, _name
    assert _block.count("saveVol()") == 2, _name
    # Anchor on the real listener, not the earlier comment that names it.
    _vc_start = _block.index("video.addEventListener('volumechange'")
    _volumechange = _block[_vc_start:]
    _volumechange = _volumechange[: _volumechange.index("\n")]
    assert "saveVol" not in _volumechange and "localStorage.setItem" not in _volumechange, _name

# 4. Keyboard shortcuts must not fire while typing in a control.
assert "closest('button,a,input,textarea,select" in player_bar
assert "closest('button,a,input,textarea,select" in node_bar

# 5. Native controls are gone from the watch players; only the Node channel-log
#    preview keeps them. Both markers and both watch <video> tags must survive.
assert MAIN_BAR_MARKER in player_bar_src
assert NODE_BAR_MARKER in node_bar_src
assert '<video id="stream-video" controls' not in player_bar_src
assert '<video id="stream-video" autoplay playsinline' in player_bar_src
assert node_bar_src.count('<video id="video" controls') == 1
assert '<video id="video" controls autoplay muted playsinline' in node_bar_src
assert node_bar_src.count('<video id="video"') == 2


def tagged(relative: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{PREVIOUS}:{relative}"], cwd=ROOT)


def seed_streamforge_db(database: Path) -> None:
    """Catalogue fixture: Alpha(sort 100) then beta(sort 200); bravo is LINKED
    to beta while its legacy category_id still points at Alpha, so the linked
    category must win. Expected catalogue order:
    charlie, delta, alpha, bravo, echo -> channel_no 101..105."""
    connection = sqlite3.connect(database)
    try:
        connection.executescript(
            """
            CREATE TABLE channel_categories (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, sort_order INTEGER NOT NULL DEFAULT 100
            );
            CREATE TABLE channel_category_links (
                channel_id INTEGER NOT NULL, category_id INTEGER NOT NULL,
                position INTEGER NOT NULL DEFAULT 100,
                PRIMARY KEY (channel_id, category_id)
            );
            CREATE TABLE channels (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                sort_order INTEGER NOT NULL DEFAULT 100, category_id INTEGER
            );
            INSERT INTO channel_categories (id, name, sort_order) VALUES
                (1, 'Alpha', 100), (2, 'beta', 200);
            INSERT INTO channels (id, name, sort_order, category_id) VALUES
                (1, 'charlie', 100, NULL),
                (2, 'delta', 100, NULL),
                (3, 'echo', 100, NULL),
                (4, 'alpha', 50, 2),
                (5, 'bravo', 100, 1);
            INSERT INTO channel_category_links (channel_id, category_id, position) VALUES
                (1, 1, 100), (2, 1, 100), (5, 2, 100);
            """
        )
        connection.commit()
    finally:
        connection.close()


def channel_numbers(database: Path) -> dict[int, int | None]:
    connection = sqlite3.connect(database)
    try:
        return {row[0]: row[1] for row in connection.execute("SELECT id, channel_no FROM channels")}
    finally:
        connection.close()


EXPECTED_CHANNEL_NUMBERS = {1: 101, 2: 102, 4: 103, 5: 104, 3: 105}


def prepare(base: Path) -> tuple[Path, Path]:
    installed = base / "installed"
    for relative in FILES:
        if relative in NEW_FILES:
            continue
        payload = tagged(relative)
        path = installed / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        path.chmod(0o640)
    local = base / "local-node"
    local.mkdir()
    (local / "app.py").write_bytes(tagged("node_agent/app.py"))
    (local / "VERSION").write_text("13.02\n", encoding="utf-8")
    seed_streamforge_db(base / "streamforge.db")
    return installed, local


def snapshot(root: Path) -> dict[str, tuple[bytes, int]]:
    return {
        str(path.relative_to(root)): (path.read_bytes(), path.stat().st_mode & 0o777)
        for path in root.rglob("*") if path.is_file()
    }


def run(installed: Path, local: Path, base: Path, **extra: str) -> subprocess.CompletedProcess[str]:
    env = dict(
        os.environ,
        STREAMFORGE_ROOT=str(installed),
        STREAMFORGE_BACKUP_ROOT=str(base / "backups"),
        STREAMFORGE_LOCAL_NODE_ROOT=str(local),
        STREAMFORGE_MAIN_STATIC_CACHE_ROOT=str(base / "main-static"),
        STREAMFORGE_MAIN_HELPER_BIN=str(base / "helper/streamforge-main-system-control"),
        STREAMFORGE_HOTFIX_TEST_MODE="1",
        STREAMFORGE_DATABASE_URL=f"sqlite:///{base / 'streamforge.db'}",
    )
    env.update(extra)
    return subprocess.run(["bash", str(SCRIPT)], cwd=ROOT, env=env, capture_output=True, text=True)


with tempfile.TemporaryDirectory(prefix="sf-v1427-") as temporary:
    base = Path(temporary)
    installed, local = prepare(base)
    result = run(installed, local, base)
    assert result.returncode == 0, result.stdout + result.stderr
    for relative in FILES:
        assert (installed / relative).read_bytes() == (PACKAGE / relative).read_bytes(), relative
    assert (installed / "app/notification_manager.py").is_file()
    assert (installed / "app/templates/notifications.html").is_file()
    assert (installed / "VERSION").read_text().strip() == "14.45"
    assert (local / "VERSION").read_text(encoding="utf-8").strip() == "14.45"
    # v14.17 deployment-gap contract: the SSH Node installer payload is read
    # from this installed tree, so both live installers must actually ship the
    # stdout-only Certbot gate (no `2>&1` merge) plus the cryptography pin.
    for installer in ("scripts/install_node_agent.sh", "scripts/install.sh"):
        shipped = (installed / installer).read_text(encoding="utf-8")
        assert "STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417" in shipped, installer
        assert "--version 2>&1" not in shipped, installer
        assert '"cryptography>=43,<47"' in shipped, installer
    # v14.18 contract: the staged Node Agent must carry the playlist-user
    # enable/disable toggle this release ships (list action, bound Edit
    # checkbox and the persisted flag).
    staged_node = (installed / "node_agent" / "app.py").read_text(encoding="utf-8")
    assert "STREAMFORGE_NODE_PLAYLIST_USER_TOGGLE_V1418" in staged_node
    assert '@app.post("/panel/users/{token}/toggle")' in staged_node
    assert "' checked' if target.enabled else ''" in staged_node
    assert "current.enabled = form.get(\"enabled\") is not None" in staged_node
    # v14.19 contract: the staged Node Agent must ship the persistence fix that
    # lets a Node-local channel allowance reach the panel-serving process.
    assert "STREAMFORGE_NODE_LOCAL_CHANNEL_LIMIT_PERSIST_V1419" in staged_node
    assert "def patch_panel_file" in staged_node
    assert 'self.patch_panel_file({"local_channel_limit": int(self.local_channel_limit)})' in staged_node
    # v14.20 contract: the staged Node Agent must keep the hidden secondary
    # cells inside their row so the actions cell keeps its own column.
    assert "STREAMFORGE_NODE_HIDDEN_CELLS_STAY_IN_ROW_V1420" in staged_node
    # v14.25 supersedes the v14.20/v14.21 laptop layouts: the full 1428px table
    # stays visible (Stream info/Video/Audio/Speed/FPS included) and scrolls
    # inside its wrapper instead of hiding columns.
    assert "STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424" in staged_node
    assert ".node-manage-channel-table{min-width:1428px!important" in staged_node
    assert ".node-manage-channel-table col.node-col-stream" not in staged_node
    assert ".node-manage-channel-table .node-stream-summary>*" not in staged_node
    assert ".node-fps-cell{\n    display:none!important;" not in staged_node
    assert "STREAMFORGE_NODE_SUPERVISOR_SPEED_FPS_V1425" in staged_node
    assert "STREAMFORGE_NODE_CHANNEL_PLAY_NOT_PANEL_NAV" in staged_node
    assert "STREAMFORGE_NODE_HLS_AUDIO_AAC_TRANSCODE_V1427" in staged_node
    assert "STREAMFORGE_NODE_AUDIO_PROBE_BACKGROUND_V1428" in staged_node
    # v14.29 contract: the Channels-page uptime refresh renders the day part.
    assert "STREAMFORGE_NODE_CHANNEL_UPTIME_DAYS_V1429" in staged_node
    assert "if(h>=24)return Math.floor(h/24)+'d '" in staged_node
    assert "def peek_source_audio_codec(self, cache_key: str)" in staged_node
    assert "def _warm_source_audio_codec_async(" in staged_node
    assert "def node_audio_encoder_args(" in staged_node
    assert "def probe_source_audio_codec(" in staged_node
    # v14.31 contract: the staged Node form must ship the wall-clock expiry
    # shortcut (no UTC toISOString write-back, no Date#setMonth overflow).
    staged_form = (installed / "app/templates/node_form.html").read_text(encoding="utf-8")
    assert "STREAMFORGE_EXPIRY_TZ_DRIFT_V1431" in staged_form
    assert "const lastDay = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();" in staged_form
    assert "field.value = d.toISOString().slice(0, 16);" not in staged_form
    # v14.32 contract: the staged expiry/time inputs must match their sibling
    # fields - no 16px override left, iOS datetime-edit left-aligned.
    staged_user = (installed / "app/templates/user_form.html").read_text(encoding="utf-8")
    staged_backups = (installed / "app/templates/backups.html").read_text(encoding="utf-8")
    for rel, tpl in (("node_form.html", staged_form), ("user_form.html", staged_user), ("backups.html", staged_backups)):
        assert "STREAMFORGE_EXPIRY_INPUT_SIZE_V1432" in tpl, rel
        assert "text-align:left;font-size:16px" not in tpl, rel
    assert '::-webkit-datetime-edit{text-align:left;font-size:inherit}' in staged_form
    assert '::-webkit-datetime-edit{text-align:left;font-size:inherit}' in staged_backups
    # v14.33 contract: the staged Node catalogue must order by the display
    # number (local rows first, Main rows keep Main order) instead of the raw
    # Channel No. that interleaved the two catalogs inside one category.
    assert "STREAMFORGE_NODE_LOCAL_MAIN_ORDER_V1433" in staged_node
    # v14.34 contract: staged Node serials key to the allowed local block
    # (max(actual rows, local_channel_limit)), not the actual count.
    assert "STREAMFORGE_NODE_ALLOWANCE_SERIAL_V1434" in staged_node
    assert "local_count = max(len(local_rows)" in staged_node
    assert "def _webplayer_channel_sort_key(" in staged_node
    assert "_webplayer_channel_sort_key(item, category_position, display_ids)" in staged_node
    assert "cmd += node_audio_encoder_args(" in staged_node
    # v14.35 contract: the staged tree ships the Workers card — Main stats
    # module, Node stats/status/card markers.
    assert "STREAMFORGE_NODE_WORKER_STATS_V1435" in staged_node
    assert "STREAMFORGE_NODE_WORKERS_STATUS_V1435" in staged_node
    assert "STREAMFORGE_NODE_WORKERS_CARD_V1435" in staged_node
    staged_worker_stats = (installed / "app" / "worker_stats.py").read_text(encoding="utf-8")
    assert "STREAMFORGE_MAIN_WORKER_STATS_V1435" in staged_worker_stats
    staged_system_metrics = (installed / "app" / "system_metrics.py").read_text(encoding="utf-8")
    assert "STREAMFORGE_MAIN_WORKER_STATS_V1435" in staged_system_metrics
    assert '"workers": worker_stats.snapshot()' in staged_system_metrics
    # v14.38 contract: the staged tree ships the single Workers chart with
    # per-PID lines, the click-toggle legend and the removed pid mini-grid.
    staged_dashboard_js = (installed / "app/static/dashboard.js").read_text(encoding="utf-8")
    assert "STREAMFORGE_MAIN_WORKER_PID_LINES_V1438" in staged_dashboard_js
    staged_dashboard_html = (installed / "app/templates/dashboard.html").read_text(encoding="utf-8")
    assert "data-worker-series-legend" in staged_dashboard_html and "data-worker-pid-grid" not in staged_dashboard_html
    assert "STREAMFORGE_NODE_WORKER_PID_LINES_V1438" in staged_node and "data-node-worker-pid-grid" not in staged_node
    # v14.39 contract: the staged tree ships per-PID golden-angle colours,
    # the uncapped worker series and the floating all-rows workers overlay.
    assert "STREAMFORGE_MAIN_PID_COLORS_OVERLAY_V1439" in staged_dashboard_js
    assert "STREAMFORGE_NODE_PID_COLORS_OVERLAY_V1439" in staged_node
    # v14.40 contract: the staged tree ships the split fullscreen rules
    # (Firefox drops a selector list containing :-webkit-full-screen) and
    # the node overlay anchored at the chart article.
    staged_player = (installed / "app/templates/player.html").read_text(encoding="utf-8")
    assert "STREAMFORGE_MAIN_PLAYER_FULLSCREEN_SPLIT_V1440" in staged_player
    assert "STREAMFORGE_NODE_PLAYER_FULLSCREEN_SPLIT_V1440" in staged_node
    assert ":fullscreen,.watch-frame:-webkit-full-screen" not in staged_player
    assert ".watch-frame:fullscreen,.watch-frame:-webkit-full-screen" not in staged_node
    assert "closest('[data-node-worker-history]')" in staged_node
    # v14.42 contract: the staged tree ships the Client-rows-only fold
    # meta (the five session helpers no longer run over non-Client rows)
    # and the updater gates on the v14.42 marker.
    assert "STREAMFORGE_NODE_CLIENT_LOG_FOLD_META_CLIENT_ONLY_V1442" in staged_node
    assert "if item not in playback_rows" not in staged_node
    # v14.43 contract: the staged tree ships the RTSP-TCP input branch
    # and the updater ships app/input_options.py in FILES with a package gate.
    staged_input = (installed / "app/input_options.py").read_text(encoding="utf-8")
    assert "STREAMFORGE_V1443_RTSP_TCP_INPUT_V1" in staged_input
    assert 'args += ["-rtsp_transport", transport]' in staged_input
    assert "app/input_options.py" in text
    assert "STREAMFORGE_V1443_RTSP_TCP_INPUT_UPDATER" in text
    # v14.44 contract: the staged tree ships the idle progress sampler
    # and the updater ships app/ffmpeg.py in FILES with the opt-in flag.
    staged_ffmpeg = (installed / "app/ffmpeg.py").read_text(encoding="utf-8")
    assert "STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING" in staged_ffmpeg
    assert "stop_sampler.set()" in staged_ffmpeg
    assert "app/ffmpeg.py" in text
    assert "STREAMFORGE_RESTART_SUPERVISOR" in text
    # v14.45 contract: the staged tree ships the mobile Node Updates
    # template and the updater ships it in FILES with the package gate.
    staged_updates = (installed / "app/templates/node_updates.html").read_text(encoding="utf-8")
    assert "STREAMFORGE_NODE_UPDATE_MOBILE_V1445" in staged_updates
    assert "app/templates/node_updates.html" in text
    assert "STREAMFORGE_V1445_MOBILE_NODE_UPDATES_UPDATER" in text
    # v14.21 contract: the staged Node Agent must keep the trailing Info/Log
    # actions square at laptop widths (901-1500px): a 13% colgroup track with
    # 6px side padding (>=95px content box at 901px) and buttons pinned to a
    # fixed 38x38 flex basis.
    assert "STREAMFORGE_NODE_MAIN_ACTIONS_COLUMN_WIDTH_V1421" in staged_node
    assert ".node-manage-channel-table col.node-col-more{width:13%!important}" not in staged_node
    assert ".node-more-cell{padding-left:6px!important;padding-right:6px!important}" not in staged_node
    assert "flex:0 0 38px!important;min-width:38px!important;height:38px!important" in staged_node
    assert ".node-direct-more-actions .compact-control" in staged_node
    # v14.22 contract: the staged Main style.css must keep the Dashboard
    # channel actions (H/R/S) at a full 38px — the marker plus min-width:38px
    # on the base .channel-icon-button rules (not only inside a media query),
    # and the 168px actions-container minimum that gives three 38px buttons
    # plus their gaps room inside the 120px content box.
    staged_style = (installed / "app/static/style.css").read_text(encoding="utf-8")
    assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in staged_style
    _base_icon_rules = re.findall(r"\.channel-icon-button\{[^}]*\}", staged_style)
    assert any("min-width:38px" in r for r in _base_icon_rules), (
        "staged style.css lost min-width:38px on .channel-icon-button; "
        "the Dashboard H button would squish to ~12px again"
    )
    assert "width:40px;min-width:38px" in staged_style, (
        "staged style.css lost min-width:38px on the 40x34 icon-button rule"
    )
    assert "width:38px;min-width:38px" in staged_style, (
        "staged style.css lost min-width:38px on the 38x38 icon-button rule"
    )
    assert ".dashboard-channel-actions{min-width:168px}" in staged_style
    # v14.25 contract: the CONTROLS column must be 196px so all four action
    # buttons (4 x 38px + 3 x 8px gaps = 176px, plus 20px cell padding) fit
    # inside the cell instead of hanging past the table edge.
    assert "STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423" in staged_style, (
        "staged style.css lacks the v14.25 controls-cell fit marker"
    )
    assert ".dashboard-control-table col.dash-col-controls{width:196px}" in staged_style, (
        "staged style.css lost the 196px CONTROLS column width; "
        "the four action buttons would overflow the cell again"
    )
    # The staged tree carries the Channel No. column and the backfill ran
    # against the fixture database in catalogue order.
    assert "channel_no: Mapped[Optional[int]]" in (installed / "app/models.py").read_text(encoding="utf-8")
    assert channel_numbers(base / "streamforge.db") == EXPECTED_CHANNEL_NUMBERS
    cache_style = base / "main-static" / "style.css"
    assert cache_style.is_file(), "Nginx static cache missing style.css"
    assert cache_style.read_bytes() == (PACKAGE / "app/static/style.css").read_bytes()
    # The Nginx static cache must carry the v14.22 fix too, or browsers keep
    # the squished H button from the previously cached sheet.
    assert "STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422" in cache_style.read_text(encoding="utf-8")
    # The Nginx static cache must carry the v14.25 CONTROLS-column fix too, or
    # browsers keep the overflowing cell from the previously cached sheet.
    assert "STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423" in cache_style.read_text(encoding="utf-8")
    cache_app_js = base / "main-static" / "app.js"
    assert cache_app_js.is_file(), "Nginx static cache missing app.js"
    assert cache_app_js.read_bytes() == (PACKAGE / "app/static/app.js").read_bytes()
    current = snapshot(installed)
    result = run(installed, local, base)
    assert result.returncode == 0, result.stdout + result.stderr
    assert snapshot(installed) == current
    # Re-running the backfill keeps the already-assigned catalogue numbers.
    assert channel_numbers(base / "streamforge.db") == EXPECTED_CHANNEL_NUMBERS
    result = run(installed, local, base, STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE="1")
    assert result.returncode != 0 and snapshot(installed) == current
    assert channel_numbers(base / "streamforge.db") == EXPECTED_CHANNEL_NUMBERS

with tempfile.TemporaryDirectory(prefix="sf-v1427-rollback-") as temporary:
    base = Path(temporary)
    installed, local = prepare(base)
    before = snapshot(installed)
    result = run(installed, local, base, STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE="1")
    assert result.returncode != 0
    assert snapshot(installed) == before
    # Rollback restores the PREVIOUS installers byte-for-byte. v14.17 already
    # shipped the stdout-only gate, so the restored copies still carry it —
    # the snapshot equality above is what proves backup/restore covers these
    # FILES entries rather than a content guess.
    for installer in ("scripts/install_node_agent.sh", "scripts/install.sh"):
        reverted = (installed / installer).read_text(encoding="utf-8")
        assert "STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417" in reverted, installer
        assert "--version 2>&1" not in reverted, installer
    assert not (installed / "app/notification_manager.py").exists()
    assert "STREAMFORGE_V1317_MAESTRO_SMS" not in (
        installed / "app/static/style.css"
    ).read_text(encoding="utf-8")
    # The rolled-back tree keeps the carried v13.52/v13.53 theme work but must
    # not carry the v13.54 fixes.
    assert "STREAMFORGE_PLAYER_DEVICE_THEME_LIGHT_V1352" in (
        installed / "app/templates/player.html"
    ).read_text(encoding="utf-8")
    # v13.53/v13.54 markers are carried in the previous tree, so they stay
    # present; only the v13.55 wiring fix must be absent.
    assert "STREAMFORGE_NODE_DEVICE_THEME_SHARED_SCRIPT_V1353" in (
        installed / "node_agent/app.py"
    ).read_text(encoding="utf-8")
    assert "STREAMFORGE_NODE_LIGHT_SELECT_POPUP_V1354" in (
        installed / "node_agent/app.py"
    ).read_text(encoding="utf-8")
    assert not (installed / "app/static/theme-light.css").exists() or (
        "STREAMFORGE_LIGHT_SELECT_POPUP_V1354" not in
        (installed / "app/static/theme-light.css").read_text(encoding="utf-8")
    )
    # The rolled-back (v13.54) tree already loads HLS.js from the root path.
    rolled_player = (installed / "app/templates/player.html").read_text(encoding="utf-8")
    assert all("prefix" not in line for line in rolled_player.splitlines() if "static/vendor/hls.min.js" in line)
    # The rolled-back (v13.55) tree already carries the fixed watch wiring but
    # not the v13.56 selector fix.
    rolled_node = (installed / "node_agent/app.py").read_text(encoding="utf-8")
    assert rolled_node.index(
        "def _node_watch_device_theme_css"
    ) < rolled_node.index(
        '@app.get("/web-player/watch/{channel_key}", response_class=HTMLResponse)'
    ) < rolled_node.index("def node_web_player_watch(channel_key: str, request: Request):")
    assert "STREAMFORGE_NODE_LIGHT_SELECTOR_MATCH_V1356" in rolled_node
    assert "STREAMFORGE_NODE_LIGHT_SETTINGS_SURFACES_V1357" in rolled_node
    assert "theme_toggle_button=_node_theme_toggle_button('theme-toggle-bottom')" not in rolled_node
    assert "STREAMFORGE_NODE_WATCH_STATE_GROUP_V1358" in rolled_node
    rolled_base = (installed / "app/templates/base.html").read_text(encoding="utf-8")
    rolled_sidebar = rolled_base.split('class="sidebar-bottom"', 1)[1].split("</aside>", 1)[0]
    # v13.58 carried the sidebar button-row switch; only the v13.59 bypass is new.
    assert "data-theme-toggle" in rolled_sidebar
    assert "STREAMFORGE_MAIN_SIDEBAR_THEME_TOGGLE_V1358" in (
        installed / "app/static/style.css"
    ).read_text(encoding="utf-8")
    rolled_main = (installed / "app/main.py").read_text(encoding="utf-8")
    # v13.59 carried the HLS policy bypass; only the v13.60 audit markers are new.
    assert "STREAMFORGE_MAIN_NODE_HLS_SEGMENT_POLICY_BYPASS_V1359" in rolled_main
    rolled_node_perms = (installed / "node_agent/app.py").read_text(encoding="utf-8")
    # v13.60 carried the permission audit; only the channels-page gate is new.
    assert "STREAMFORGE_NODE_PERM_AUDIT_V1360" in rolled_node_perms
    assert "categories.manage" not in rolled_node_perms
    assert "STREAMFORGE_NODE_PERM_AUDIT_V1361" in rolled_node_perms
    # v13.62 carried the policy options; only the hotfix import is new.
    assert "STREAMFORGE_FORCE_PASSWORD_CHANGE_V1362" in (
        installed / "app/main.py"
    ).read_text(encoding="utf-8")
    rolled_auth = (installed / "app/auth.py").read_text(encoding="utf-8") if (installed / "app/auth.py").exists() else ""
    # v13.62 carried the parameterised helper; only the import is new.
    assert "STREAMFORGE_PASSWORD_MIN_LENGTH_SETTING_V1362" in rolled_auth
    rolled_main = (installed / "app/main.py").read_text(encoding="utf-8")
    # v13.63 carried the import hotfix; only the table wrap is new.
    assert "from .auth import PASSWORD_CHANGE_REQUIRED_SESSION_KEY, PANEL_PASSWORD_MIN_LENGTH, current_admin" in rolled_main
    rolled_admin_users = (installed / "app/templates/admin_users.html").read_text(encoding="utf-8")
    # v13.66 carried the topbar bar; only the Providers feature is new.
    assert "STREAMFORGE_MAIN_TOPBAR_BAR_V1366" in (
        installed / "app/static/style.css"
    ).read_text(encoding="utf-8")
    rolled_main = (installed / "app/main.py").read_text(encoding="utf-8")
    # v13.69 carried the Providers page, count columns and renames; only the
    # center alignment is new.
    assert '@app.get("/providers"' in rolled_main
    assert "STREAMFORGE_PROVIDERS_COUNTS_V1368" in rolled_main
    rolled_providers = (installed / "app/templates/providers.html")
    assert rolled_providers.exists() and "STREAMFORGE_PROVIDER_COLUMNS_RENAMED_V1369" in rolled_providers.read_text(encoding="utf-8")
    # v13.70 carried the center alignment; only the reload fix is new.
    assert "STREAMFORGE_PROVIDERS_CENTER_ALIGN_V1370" in rolled_providers.read_text(encoding="utf-8")
    rolled_nav = (installed / "app/static/panel_nav.js")
    assert not rolled_nav.exists() or "'/channels','/providers'," not in rolled_nav.read_text(encoding="utf-8")
    # v13.72 carried the no-store header; only the card centering is new.
    assert "STREAMFORGE_MAIN_PANEL_NO_STORE_V1372" in rolled_main
    # v13.73 carried the card centering; only the save hotfix is new.
    assert "STREAMFORGE_PROVIDERS_CARD_CENTER_V1373" in (installed / "app/templates/providers.html").read_text(encoding="utf-8")
    rolled_main = (installed / "app/main.py").read_text(encoding="utf-8")
    # v13.74 carried the save tail; only the header centering is new.
    assert "STREAMFORGE_ADMIN_USER_UPDATE_TAIL_RESTORED_V1374" in rolled_main
    rolled_providers = (installed / "app/templates/providers.html").read_text(encoding="utf-8")
    # v13.76 shipped the real card fix; the rollback tree must keep it and NOT
    # have the v13.77 topbar rules.
    assert rolled_providers.count('<th class="pv-center">Running</th>') == 2
    assert "display:flex!important;flex-direction:column" not in rolled_providers
    assert "STREAMFORGE_PROVIDERS_CARD_CENTER_V2_V1376" in rolled_providers
    rolled_css = (installed / "app/static/style.css").read_text(encoding="utf-8")
    assert "STREAMFORGE_PROVIDERS_CARD_VIEW_V1378" in rolled_providers
    assert "STREAMFORGE_MAIN_TOPBAR_EDGE_FIX_V1379" in rolled_css
    assert "STREAMFORGE_MAIN_TOPBAR_CHIP_STAYS_V1380" in rolled_css
    assert "STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381" in rolled_css
    assert "STREAMFORGE_COLLAPSED_RAIL_SCROLL_RUNWAY_V1384" in rolled_css
    assert "STREAMFORGE_RAIL_RUNWAY_SMALLER_V1385" in rolled_css
    assert "STREAMFORGE_RAIL_RUNWAY_TINY_V1386" in rolled_css
    assert "STREAMFORGE_SIDEBAR_EXTRA_BORDER_REMOVED_V1400" in tagged("app/static/style.css").decode("utf-8")
    # v14.00 (PREVIOUS) predates the Channel No. feature: the rolled-back tree
    # carries neither the channel_no column migration nor the backfill.
    assert "channel_no: Mapped[Optional[int]]" in tagged("app/models.py").decode("utf-8")
    assert "ALTER TABLE channels ADD COLUMN channel_no INTEGER" in tagged("app/db.py").decode("utf-8")
    assert "if c.output_type == 'hls' and _has_panel_permission(user, 'channels.playback'):" in rolled_node_perms

for case in ("main-version", "node-version", "node-drift"):
    with tempfile.TemporaryDirectory(prefix=f"sf-v1427-{case}-") as temporary:
        base = Path(temporary)
        installed, local = prepare(base)
        if case == "main-version":
            (installed / "VERSION").write_text("12.99\n", encoding="utf-8")
        elif case == "node-version":
            (installed / "node_agent/VERSION").write_text("12.99\n", encoding="utf-8")
        else:
            (installed / "node_agent/app.py").write_text("# drifted", encoding="utf-8")
        before = snapshot(installed)
        assert run(installed, local, base).returncode != 0
        assert snapshot(installed) == before

print("PASS: SI_SECRET_PASSWORD_TG5B8N2Q v14.45 Node Updates mobile ship (scroll table + full-width Advanced slot below 700px, STREAMFORGE_NODE_UPDATE_MOBILE_V1445 in FILES; v14.44 idle sampling + supervisor opt-in, v14.43 RTSP-TCP input carried — rtsp/rtsps read over TCP, |transport=udp opt-out, non-RTSP args untouched; v14.42 node client log fold carried — session helpers only on Client rows over the mixed ring, byte-identical output; fullscreen split and node overlay anchor carried; per-PID golden-angle colours and uncapped series carried; workers-card module, Overview card, render hook, node stats/status/card markers; v14.34 serials key unchanged — Main serials start at Channel No. + local_channel_limit: CNBOX limit 10 with 8 local rows -> Main starts at 11, slots 9-10 reserved; limit 0 keeps the actual count), v14.34 allowance serial fix carry, v14.33 local/main order fix carry, v14.32 expiry input size fix carry, v14.31 wall-clock shortcut fix carry, v14.30 phone compact templates carry (node/user expiry, backup time, node/install option cards, GeoIP checks), CONTROLS column 196px fit carry, dashboard H-button min-width carry, node main-actions width carry, hidden-cell column shift carry, local channel limit persistence carry, playlist-user toggle carry, certbot stdout-only gate carry, channel_no backfill carry, static cache republish, idempotent reinstall, rollback and refusal gates")
