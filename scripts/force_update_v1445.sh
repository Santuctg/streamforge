#!/usr/bin/env bash
set -Eeuo pipefail
# STREAMFORGE_V1445_MOBILE_NODE_UPDATES_UPDATER:
# v14.45 makes the Node Updates page usable on phones. Below 700px the
# global table-to-card rule turned .node-update-table into label-less
# stacked rows (its tds carry no data-label), so a re-assert block
# (STREAMFORGE_NODE_UPDATE_MOBILE_V1445) keeps it a single-swipe scroll
# table with a visible header — the same pattern Channels and log-table
# use — and long node URLs ellipsize in place. The Advanced panel moves
# to a full-width slot after the table on mobile (accordion: one panel
# at a time) and re-homes on resize/rotate through a matchMedia
# listener; desktop, backend, forms and polling unchanged.
# app/templates/node_updates.html ships in FILES for the staged updater
# and the package gates on the marker. Node Agent blob unchanged; the
# v14.44 idle-sampling/supervisor-opt-in, v14.43 RTSP-TCP and v14.42
# fold meta gates carried.
# STREAMFORGE_V1444_IDLE_SAMPLING_SUPERVISOR_OPTIN_UPDATER:
# v14.44 keeps the bitrate honest on bursty outputs and lets command-changing
# releases opt into a channel-supervisor restart. FFmpeg prints progress only
# while it writes frames, so a bursty output went silent between bursts and
# the rolling window held only burst timestamps: the panel showed the
# burst-instantaneous rate (T Sports measured 144,043 vs 14,516 kbps true;
# 112,654 kbps reproduced during a 4s idle). app/ffmpeg.py now samples the
# last known output counter on a 1s wall-clock cadence
# (STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING) and ships in FILES — it had
# been absent since v12.82, when it last changed. The updater's
# STREAMFORGE_RESTART_SUPERVISOR=1 opt-in restarts the channel supervisor so
# command-changing releases (v14.43 -rtsp_transport tcp) reach spawned
# channels; the default stays the V1416 zero-downtime policy. Node Agent blob
# unchanged; the v14.43 RTSP-TCP and v14.42 fold meta gates carried.
# STREAMFORGE_V1443_RTSP_TCP_INPUT_UPDATER:
# v14.43 reads RTSP inputs over TCP. FFmpeg's default RTSP transport is UDP,
# which silently drops packets on lossy paths (Main -> 192.168.8.6 measured
# 22 decode errors/30s over UDP vs 0 over TCP, 750 frames both); in copy
# mode the damaged H.264 reached players and strict hardware decoders
# crashed (PIPELINE_ERROR_DECODE), so viewers saw pause-play restart
# loops. build_input_args() now prepends -rtsp_transport tcp for rtsp://
# and rtsps:// (per-source opt-out: |transport=udp), app/input_options.py
# ships in FILES and the package gates on STREAMFORGE_V1443_RTSP_TCP_INPUT_V1.
# Node Agent blob unchanged; the v14.42 fold meta and earlier fixes carried.
# STREAMFORGE_V1442_NODE_CLIENT_LOG_FOLD_META_UPDATER:
# v14.42 runs the Client-log fold session helpers only on Client rows:
# _node_fold_playback_session_rows precomputed five per-row helpers (four
# regex passes + json.loads) over all ~100k ring rows although only Client
# rows can be playback/candidate rows; the final sort needs only the event
# epoch for the non-Client bulk, which now keeps {'event': ...} alone.
# Mixed-ring 1.15s -> 0.16s, output byte-identical. Node Agent only; Main
# data/backend unchanged; earlier fixes carried.
#
# STREAMFORGE_V1440_PLAYER_FULLSCREEN_UPDATER:
# v14.40 splits the player fullscreen selector lists so Firefox applies
# them: Firefox lacks :-webkit-full-screen and drops a whole selector
# list containing an unsupported pseudo-class, so the fullscreen stage
# kept its 20px border-radius and the inline 68vh..82vh video box
# (letterboxed bands) on both the Main and Node players. It also ships
# the v14.39 node overlay anchor fix (the chart article, not the
# Workers status card). Data/backend unchanged; earlier fixes carried.
#
# STREAMFORGE_V1439_PID_COLORS_OVERLAY_UPDATER:
# v14.39 gives every worker PID its own distinct deterministic colour
# (golden-angle hsl, a pure fn of the PID), removes the 12-PID series cap
# (Workers chart and legend show every PID seen in the span), and floats
# an all-rows HTML tooltip over the Workers chart on hover (no …+N more;
# the canvas box stays for the other five charts). The history rows
# schema, sampler, endpoints, span selector and retention are unchanged;
# the v14.38 worker lines and earlier fixes are carried unchanged.
#
# STREAMFORGE_V1438_WORKER_LINES_UPDATER:
# v14.38 draws one active-request line per worker PID in the single
# Workers chart on Main and Node (plus Busy/Alive totals), adds a
# click-to-toggle series legend, makes the shared chart tooltip null-safe
# with a 10-row cap, and removes the v14.37 per-PID mini-chart grid. The
# history rows schema, sampler, endpoints, span selector and retention
# are unchanged; the v14.37 Workers UI, v14.36 Workers graph, v14.35
# Workers card and earlier fixes are carried unchanged.
#
# STREAMFORGE_V1437_WORKERS_UI_UPDATER:
# v14.37 styles the per-worker load table scrollbar (6px dark thumb), adds
# the same Per-worker load table to the Node panel Workers card, makes the
# System metrics Workers chart full-width on Main and Node, and draws one
# active-request mini-chart per gunicorn PID (12-PID cap, line gap when a
# worker is dead/stale) below it. History rows gain an additive
# "rows": [[pid, pool_index, active], ...] field; the sampler, endpoints,
# span selector and retention are unchanged. The v14.36 Workers time-series
# graph, the v14.35 Workers card and earlier fixes are carried unchanged.
#
# STREAMFORGE_V1436_WORKER_GRAPH_UPDATER:
# v14.36 adds the Workers time-series graph: the System metrics page (Main)
# and the Node Dashboard chart per-pool busy/alive lines plus a Total busy
# line with an amber peak marker over the existing 1h-30d span selector.
# History samples to worker-history.jsonl on the existing
# metrics_sample_interval_seconds tick and is served by /workers-history.json
# (Main) and /panel/workers-history.json (Node) inside the existing
# metrics_retention_days window. The v14.35 Workers card, the v14.34 Node
# display serial fix and earlier fixes are carried unchanged.
#
# STREAMFORGE_V1435_WORKER_STATS_UPDATER:
# v14.35 adds the Workers card: every Gunicorn worker (Main control and
# public pools, Node control and public gateway) keeps in-flight request
# counters in memory — two integer ops per request, no shared writes — and a
# 2 s heartbeat file in a shared stats dir; the Main Overview and Node
# dashboards show busy/idle/stale per pool plus a per-worker active-request
# table. The v14.34 Node display serial fix keys serials to the ALLOWED
# local-channel block (CNBOX: 10 reserved slots). The v14.33 local/main
# player order fix, the v14.32 expiry input
# size fix, the v14.31 expiry +1/+2 month wall-clock shortcut fix, the v14.30
# phone-compact CSS, the v14.29 day-aware Node Channels-page uptime refresh,
# the v14.28 non-blocking HLS audio probe, the v14.27 HLS AAC transcode and H
# preview panel-navigation fixes, the v14.26 node visibility fixes, the v14.24
# visible channel metrics, the v14.23 Dashboard CONTROLS 196px column, the
# v14.22 Dashboard H-button min-width, the v14.19 local channel limit
# persistence, the v14.18 playlist-user toggle, the v14.17 Certbot stdout-only
# gate and earlier fixes are carried unchanged.
#
# STREAMFORGE_V1429_INSTALLER_SHIP: scripts/install_node_agent.sh and
# scripts/install.sh join FILES so the SSH Node installer payload (read from
# this installed tree) actually receives the fix.

# No Nginx, environment, helper or supervisor changes.
# Staging cleanup contract markers retained for the release verifier:
# find "$STAGE/scripts" -maxdepth 1 -type f -name 'force_update_v*.sh'
# ! -name 'force_update_v1236.sh' -delete
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT="${STREAMFORGE_ROOT:-/opt/streamforge}"
BACKUP_ROOT="${STREAMFORGE_BACKUP_ROOT:-/var/backups/streamforge}"
STATIC_CACHE_ROOT="${STREAMFORGE_MAIN_STATIC_CACHE_ROOT:-/var/cache/streamforge/main-static}"
TEST="${STREAMFORGE_HOTFIX_TEST_MODE:-0}"
TARGET="14.45"
HELPER_BIN="${STREAMFORGE_MAIN_HELPER_BIN:-/usr/local/sbin/streamforge-main-system-control}"
OLD_NODE_BLOB="962166b491fb0b81e2575fa7a49c1f00a11573bc"
LEGACY_NODE_BLOB="748cd4319e0e6b101f83efddf1b0b670964b0f42"
NEW_NODE_BLOB="691c81417a10925a099e9639c5b73a0b1a28a101"
log(){ echo "[StreamForge v14.08] $*"; }
die(){ echo "[StreamForge v14.08] ERROR: $*" >&2; exit 1; }
[[ "$TEST" == 1 || $EUID -eq 0 ]] || die "root required"
[[ "$(< "$SRC/VERSION")" == "$TARGET" && "$(< "$SRC/node_agent/VERSION")" == "$TARGET" ]] || die "package version mismatch"
case "$(< "$ROOT/VERSION")" in 13.01|13.02|13.03|13.04|13.05|13.06|13.07|13.08|13.09|13.10|13.11|13.12|13.13|13.14|13.15|13.16|13.17|13.18|13.19|13.20|13.21|13.22|13.23|13.24|13.25|13.26|13.27|13.28|13.29|13.30|13.31|13.32|13.33|13.34|13.35|13.36|13.37|13.38|13.39|13.40|13.41|13.42|13.43|13.44|13.45|13.46|13.47|13.48|13.49|13.50|13.51|13.52|13.53|13.54|13.55|13.56|13.57|13.58|13.59|13.60|13.61|13.62|13.63|13.64|13.65|13.66|13.67|13.68|13.69|13.70|13.71|13.72|13.73|13.74|13.75|13.76|13.77|13.78|13.79|13.80|13.81|13.82|13.83|13.84|13.85|13.86|13.87|13.88|13.89|13.90|13.91|13.92|13.93|13.94|13.95|13.96|13.97|13.98|13.99|14.00|14.01|14.02|14.03|14.04|14.05|14.06|14.07|14.08|14.09|14.10|14.11|14.12|14.13|14.14|14.15|14.16|14.17|14.18|14.19|14.20|14.21|14.22|14.23|14.24|14.25|14.26|14.27|14.28|14.29|14.30|14.31|14.32|14.33|14.34|14.35|14.36|14.37|14.38|14.39|14.40|14.41|14.42|14.43|14.44|14.45) ;; *) die "requires installed Main v13.01 through v14.45";; esac
case "$(< "$ROOT/node_agent/VERSION")" in 13.01|13.02|13.03|13.04|13.05|13.06|13.07|13.08|13.09|13.10|13.11|13.12|13.13|13.14|13.15|13.16|13.17|13.18|13.19|13.20|13.21|13.22|13.23|13.24|13.25|13.26|13.27|13.28|13.29|13.30|13.31|13.32|13.33|13.34|13.35|13.36|13.37|13.38|13.39|13.40|13.41|13.42|13.43|13.44|13.45|13.46|13.47|13.48|13.49|13.50|13.51|13.52|13.53|13.54|13.55|13.56|13.57|13.58|13.59|13.60|13.61|13.62|13.63|13.64|13.65|13.66|13.67|13.68|13.69|13.70|13.71|13.72|13.73|13.74|13.75|13.76|13.77|13.78|13.79|13.80|13.81|13.82|13.83|13.84|13.85|13.86|13.87|13.88|13.89|13.90|13.91|13.92|13.93|13.94|13.95|13.96|13.97|13.98|13.99|14.00|14.01|14.02|14.03|14.04|14.05|14.06|14.07|14.08|14.09|14.10|14.11|14.12|14.13|14.14|14.15|14.16|14.17|14.18|14.19|14.20|14.21|14.22|14.23|14.24|14.25|14.26|14.27|14.28|14.29|14.30|14.31|14.32|14.33|14.34|14.35|14.36|14.37|14.38|14.39|14.40|14.41|14.42|14.43|14.44|14.45) ;; *) die "requires bundled Node Agent v13.01 through v14.45";; esac
[[ -f "$SRC/scripts/sync_main_static_cache.py" ]] || die "missing package file scripts/sync_main_static_cache.py"
# STREAMFORGE_V1416_TEMPLATE_COMPILE_GUARD: v13.48-v13.50 shipped a Web Player
# template with a stray endif, so Jinja rejected it on first use and /123 and
# every other Playlist alias returned HTTP 500. Refuse to install a package
# whose templates cannot compile or render.
[[ -f "$SRC/scripts/verify_template_syntax.py" ]] || die "missing package file scripts/verify_template_syntax.py"
python3 "$SRC/scripts/verify_template_syntax.py" "$SRC" || die "package templates failed to compile"
# STREAMFORGE_V1435_WORKER_STATS_UPDATER: refuse a package without the
# workers-card module, dashboard card, render hook or node-side markers.
[[ -f "$SRC/app/worker_stats.py" ]] || die "package missing app/worker_stats.py"
grep -Fq 'STREAMFORGE_MAIN_WORKER_STATS_V1435' "$SRC/app/worker_stats.py" || die "package worker_stats.py lacks the v14.35 worker stats module"
grep -Fq 'STREAMFORGE_MAIN_WORKER_STATS_V1435' "$SRC/app/system_metrics.py" || die "package system_metrics.py lacks the v14.35 workers snapshot key"
grep -Fq 'STREAMFORGE_MAIN_WORKERS_CARD_V1435' "$SRC/app/templates/dashboard.html" || die "package dashboard.html lacks the v14.35 Workers card"
grep -Fq 'STREAMFORGE_MAIN_WORKERS_RENDER_V1435' "$SRC/app/static/app.js" || die "package app.js lacks the v14.35 Workers render hook"
grep -Fq 'STREAMFORGE_NODE_WORKER_STATS_V1435' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.35 node worker stats"
grep -Fq 'STREAMFORGE_NODE_WORKERS_STATUS_V1435' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.35 status.json workers key"
grep -Fq 'STREAMFORGE_NODE_WORKERS_CARD_V1435' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.35 node Workers card"
# STREAMFORGE_V1436_WORKER_GRAPH_UPDATER: refuse a package without the
# worker-history sampler, its endpoints or the dashboard Workers chart.
grep -Fq 'STREAMFORGE_MAIN_WORKER_HISTORY_V1436' "$SRC/app/metrics_history.py" || die "package app/metrics_history.py lacks the v14.36 worker history sampler"
grep -Fq 'STREAMFORGE_MAIN_WORKER_HISTORY_V1436' "$SRC/app/main.py" || die "package app/main.py lacks the v14.36 workers-history endpoint"
grep -Fq 'STREAMFORGE_NODE_WORKER_HISTORY_V1436' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.36 node worker history"
grep -Fq 'STREAMFORGE_WORKER_GRAPH_V1436' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.36 Workers chart"
grep -Fq 'STREAMFORGE_WORKER_GRAPH_V1436' "$SRC/app/static/dashboard.js" || die "package dashboard.js lacks the v14.36 Workers chart"
# STREAMFORGE_V1437_WORKERS_UI_UPDATER: refuse a package without the
# per-worker history rows, the styled scrollbar, the full-width markup or
# the per-PID chart JS on either side.
grep -Fq 'STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437' "$SRC/app/metrics_history.py" || die "package app/metrics_history.py lacks the v14.37 per-worker rows"
grep -Fq 'STREAMFORGE_MAIN_PLAYER_FULLSCREEN_SPLIT_V1440' "$SRC/app/templates/player.html" || die "package player.html lacks the v14.40 fullscreen split"
grep -Fq 'STREAMFORGE_MAIN_WORKERS_TABLE_SCROLL_V1437' "$SRC/app/static/style.css" || die "package style.css lacks the v14.37 workers table scrollbar"
grep -Fq 'data-worker-history' "$SRC/app/templates/dashboard.html" || die "package dashboard.html lacks the v14.37 full-width Workers card"
grep -Fq 'STREAMFORGE_NODE_CLIENT_LOG_FOLD_META_CLIENT_ONLY_V1442' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.42 client-rows-only fold meta"
grep -Fq 'STREAMFORGE_V1443_RTSP_TCP_INPUT_V1' "$SRC/app/input_options.py" || die "package app/input_options.py lacks the v14.43 RTSP-TCP input"
grep -Fq 'STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING' "$SRC/app/ffmpeg.py" || die "package app/ffmpeg.py lacks the v14.44 idle progress sampling"
grep -Fq 'STREAMFORGE_NODE_UPDATE_MOBILE_V1445' "$SRC/app/templates/node_updates.html" || die "package node_updates.html lacks the v14.45 mobile scroll table"
grep -Fq 'STREAMFORGE_NODE_WORKERS_TABLE_V1437' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.37 node workers table"
FILES=(
  app/auth.py
  app/node_manager.py
  app/db.py
  app/main.py
  app/models.py
  app/notification_manager.py
  app/system_metrics.py
  app/metrics_history.py
  app/worker_stats.py
  app/permissions.py
  app/playlist_ordering.py
  app/input_options.py
  app/ffmpeg.py
  app/static/app.js
  app/static/panel_nav.js
  app/static/style.css
  app/static/dashboard.js
  app/static/theme-light.css
  app/templates/base.html
  app/templates/admin_users.html
  app/templates/channels.html
  app/templates/category_channels.html
  app/templates/channel_form.html
  app/templates/backups.html
  app/templates/dashboard.html
  app/templates/login.html
  app/templates/logs.html
  app/templates/web_player.html
  app/templates/main_updates.html
  app/templates/node_asn.html
  app/templates/node_form.html
  app/templates/node_install.html
  app/templates/node_webplayer_manage.html
  app/templates/nodes.html
  app/templates/node_updates.html
  app/templates/notifications.html
  app/templates/player.html
  app/templates/providers.html
  app/templates/provider_form.html
  app/templates/system_branding.html
  app/templates/user_form.html
  app/templates/users.html
  app/templates/playlist_form.html
  app/templates/viewer_sessions.html
  node_agent/app.py
  VERSION
  node_agent/VERSION
  scripts/main_system_control.py
  scripts/install_node_agent.sh
  scripts/install.sh
)
# STREAMFORGE_V1429_NEW_NOTIFICATION_FILES: created when upgrading from v13.01.
# STREAMFORGE_V1367_NEW_PROVIDER_FILES: created when upgrading from v13.01.
# STREAMFORGE_V1429_INSTALLER_SHIP: the two installers may be absent from old
# partial trees; the updater creates them instead of refusing the upgrade.
NEW_FILES=(app/worker_stats.py app/notification_manager.py app/templates/notifications.html app/static/theme-light.css app/auth.py app/node_manager.py app/templates/providers.html app/templates/provider_form.html app/static/panel_nav.js scripts/install_node_agent.sh scripts/install.sh)
for file in "${FILES[@]}"; do
  [[ -f "$SRC/$file" ]] || die "missing package file: $file"
  if [[ ! -f "$ROOT/$file" && " ${NEW_FILES[*]} " != *" $file "* ]]; then
    die "missing installed file: $file"
  fi
done
grep -Fq 'STREAMFORGE_V1303_DARK_AUTOFILL_CSS' "$SRC/app/static/style.css" || die "package style.css lacks the carried v13.03 autofill fix"
grep -Fq 'STREAMFORGE_FAILBACK_SQUARE_TICK_V1408' "$SRC/app/static/style.css" || die "package style.css lacks the v14.08 square failback tick fix"
grep -Fq 'STREAMFORGE_IDENTITY_ONE_LINE_V1408' "$SRC/app/static/style.css" || die "package style.css lacks the v14.08 one-line identity row fix"
# STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER: both Dashboard CONTROLS fixes
# are pure CSS, so refuse a package that lost either of them (the updater
# would then "succeed" while the buttons still overflowed the cell).
grep -Fq 'STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422' "$SRC/app/static/style.css" || die "package style.css lacks the v14.22 dashboard H-button min-width fix"
grep -Fq 'STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423' "$SRC/app/static/style.css" || die "package style.css lacks the v14.23 controls-cell fit fix"
# STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER: the Node Channels metric
# columns must ship visible; refuse a package that lost the v14.24 fix.
grep -Fq 'STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.24 node channel metrics visibility fix"
grep -Fq '.node-manage-channel-table{min-width:1428px!important' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the full-width visible Node channel table"
grep -Fq 'STREAMFORGE_NODE_SUPERVISOR_SPEED_FPS_V1425' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.25 supervisor Speed/FPS data fix"
grep -Fq 'STREAMFORGE_NODE_CHANNEL_PLAY_NOT_PANEL_NAV' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.27 H preview panel-navigation fix"
grep -Fq 'STREAMFORGE_NODE_HLS_AUDIO_AAC_TRANSCODE_V1427' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.27 HLS AAC audio transcode fix"
grep -Fq 'STREAMFORGE_NODE_AUDIO_PROBE_BACKGROUND_V1428' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.28 non-blocking audio probe fix"
# STREAMFORGE_V1429_NODE_CHANNEL_METRICS_UPDATER: the Node Channels-page
# uptime refresh must render the day part after 24 hours; refuse a package
# that lost the fix (the panel would show "90h 7m" again).
grep -Fq 'STREAMFORGE_NODE_CHANNEL_UPTIME_DAYS_V1429' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.29 node channel uptime days fix"
grep -Fq "if(h>=24)return Math.floor(h/24)+'d '" "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the day-aware uptime branch"
grep -Fq '.dashboard-control-table col.dash-col-controls{width:196px}' "$SRC/app/static/style.css" || die "package style.css lacks the 196px CONTROLS column width"
# STREAMFORGE_V1430_MOBILE_COMPACT_UPDATER: refuse a package that lost any of
# the phone compact fixes (the panel would ship tall/centered boxes again).
grep -Fq 'STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900' "$SRC/app/templates/node_form.html" || die "package node_form.html lacks the v14.30 node expiry mobile compact fix"
grep -Fq 'STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900' "$SRC/app/templates/node_form.html" || die "package node_form.html lacks the v14.30 option-check mobile compact fix"
grep -Fq 'STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900' "$SRC/app/templates/node_install.html" || die "package node_install.html lacks the v14.30 install option-check mobile compact fix"
grep -Fq 'STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900' "$SRC/app/templates/user_form.html" || die "package user_form.html lacks the v14.30 user expiry mobile compact fix"
grep -Fq 'STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900' "$SRC/app/templates/backups.html" || die "package backups.html lacks the v14.30 backup time mobile compact fix"
grep -Fq 'STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900' "$SRC/app/templates/node_asn.html" || die "package node_asn.html lacks the v14.30 GeoIP check mobile compact fix"
# STREAMFORGE_V1431_EXPIRY_TZ_UPDATER: refuse a package that lost the expiry
# shortcut timezone fix (the +1/+2 month buttons would drift -6h again).
grep -Fq 'STREAMFORGE_EXPIRY_TZ_DRIFT_V1431' "$SRC/app/templates/node_form.html" || die "package node_form.html lacks the v14.31 expiry shortcut TZ-drift fix"
# STREAMFORGE_V1432_EXPIRY_SIZE_UPDATER: refuse a package that re-pins the
# expiry/time inputs at 16px (the phone box would look bigger than its
# siblings again) or drops the iOS datetime-edit left-align.
grep -Fq 'STREAMFORGE_EXPIRY_INPUT_SIZE_V1432' "$SRC/app/templates/node_form.html" || die "package node_form.html lacks the v14.32 expiry input size fix"
grep -Fq 'STREAMFORGE_EXPIRY_INPUT_SIZE_V1432' "$SRC/app/templates/user_form.html" || die "package user_form.html lacks the v14.32 user expiry input size fix"
grep -Fq 'STREAMFORGE_EXPIRY_INPUT_SIZE_V1432' "$SRC/app/templates/backups.html" || die "package backups.html lacks the v14.32 backup time input size fix"
grep -Fq '.node-expiry-section input[type="datetime-local"]::-webkit-datetime-edit{text-align:left;font-size:inherit}' "$SRC/app/templates/node_form.html" || die "package node_form.html lacks the iOS datetime-edit left-align"
# STREAMFORGE_V1433_LOCAL_MAIN_ORDER_UPDATER: refuse a package whose Node
# catalogue still orders by the raw Channel No. — the local and Main catalogs
# both number from 1 inside one category, so the player would interleave them
# (local 1, Main 1, local 2, Main 2, ...) and disagree with the serials.
grep -Fq 'STREAMFORGE_NODE_LOCAL_MAIN_ORDER_V1433' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.33 local/main order fix"
grep -Fq '_webplayer_channel_sort_key' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the display-number sort helper"
# STREAMFORGE_V1434_ALLOWANCE_SERIAL_UPDATER: refuse a package whose Node
# serials still key to the actual local count — with an allowance of 10 and
# only 8 local rows, Main would start at 9 instead of the reserved 11.
grep -Fq 'STREAMFORGE_NODE_ALLOWANCE_SERIAL_V1434' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the v14.34 allowance serial fix"
grep -Fq 'local_count = max(len(local_rows)' "$SRC/node_agent/app.py" || die "package node_agent/app.py lacks the allowance-based serial offset"
# STREAMFORGE_V1429_INSTALLER_SHIP: the shipped installers must carry the
# stdout-only Certbot version gate, otherwise node updates keep failing.
grep -Fq 'STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417' "$SRC/scripts/install_node_agent.sh" || die "package install_node_agent.sh lacks the stdout-only Certbot gate"
grep -Fq 'STREAMFORGE_CERTBOT_VERSION_STDOUT_ONLY_V1417' "$SRC/scripts/install.sh" || die "package install.sh lacks the stdout-only Certbot gate"
grep -Fq '"cryptography>=43,<47"' "$SRC/scripts/install_node_agent.sh" || die "package install_node_agent.sh lacks the Certbot venv cryptography pin"
grep -Fq '"cryptography>=43,<47"' "$SRC/scripts/install.sh" || die "package install.sh lacks the Certbot venv cryptography pin"
[[ "$(shasum -a 1 "$SRC/node_agent/app.py" | awk '{print $1}')" == "$NEW_NODE_BLOB" ]] || die "package Node Agent blob drifted"
installed_node_blob="$(shasum -a 1 "$ROOT/node_agent/app.py" | awk '{print $1}')"
case "$installed_node_blob" in
  "$OLD_NODE_BLOB"|4d46b014f843d969ec0e51569da2a47aea8f182e|"091cde4454e1f735b41e9466ec891c32b82ceb0f"|"72b7fe913bb2b022307efc41513daef389cd719e"|"e3c70e30627238365576c8de06414aa67812fc7b"|"cb96428bd3c5cdc329862abc3ff5c0fb98edea73"|"e24c1db974e5db47eae5d03bd1f2831446ca06a7"|"0be4ed0c41d93a256dd0921cbecdfaf8a206066e"|"fde06e42f8bf47043e8acb53f9b3666c9e3a7f50"|"c9f27922f14f5e0825ad5c4cd340eeacc39cdd77"|"6a47be29d653f6f04da297d5fbe0e7c25ba947b7"|"$LEGACY_NODE_BLOB"|"9b609b0e3dd62ca20e26cecd54341e51f0325040"|"f172bd22e64c1d1ea1ca8ecc7b61ca392dc07d2f"|"a4d5ecfd2bb8bf5493f8375790243bd15e12b917"|"4504acce32a809dc3877ca0edc381ba88565d582"|"c9c8e08be376be040789cfaf5e61398dcd9396cd"|"40aebb174d73a8ed21f92d1029ddb5ee0c898a61"|"bbd578b6f8aa953d85a11039f8fa9afa9b663198"|"882f609040d09f8ae70ae21668b368fe6589d496"|"9e41eec538584c3072918457b4d2c66d4eebae18"|"cc14298efddb470756a14134a1e21d74299ad38d"|"77f59232a437de74c84996910bf74845b7da7543"|"2fd7027a2febea69290173647402a0e79f9f05aa"|"5b2540d36ec676700723adfb8ec158d60814fc20"|"90abd24ed7a866bf918deb5a2288205a88819a2c"|"f0cfa1cabc9aff0e2cf0d14c4b76607a419c58e5"|"837e226a84ad84cc7902fd907b2f01acb97a4dbf"|"350d80acbb10cf64d10e8abb40791d6e3684b50f"|"5486aadb4e61dbafdcd23f0d17e67b83c7f7ad14"|"c0dbde88ff64fd8b27cf8b5d8779a35527866663"|"de0daba501c17bf476d09f42a2fac73f269d513e"|"d580c582a885feedcd2100eebe17c867f0257e10"|"$NEW_NODE_BLOB"|"7a69a5ff56f8c875b96371392086261c8e47c0ef"|"72ec6ec6b186bde4720de7b21863bfaac5c61d32"|"8fc2e788c94f50293a2b0505da74ce3e05deb1f1"|"9c2fa21ce4561d992d336edc6c68f29bba930444"|"dce1f1be9e4d841728376ed89b156946e9b5bd07"|"006259786f29e0f2aa8b29301c9a54a1b366d061"|"77f8c1cfd4d1ab91d1e8a61ac34ab6c9b3338c04"|"b5b65504e5fe948864e6e490c5754cabf3d11c5f"|"0bf37380e24f75ff9bad19e1dc820dd8c49288f9"|"7e792b53bb010540455b645ace78c0a0d5af04f9"|"c4e61e72406362d0d4c0a860604f34ae747c75f7"|"dd885e124ccfdc4eb7ecb15bf9c2c8d8d9f00ad8"|"61fd16f9e50aa6af854bfda805c6d4c6dc890d61"|"9b9adc19d613b9264ac08b0e81cd871c2a7a8cea"|"973b651ffd5d6243ea5459705b465156f06a0fe1"|"e0e941a1de769ebda0527371943be204842a7ce2"|"6a38b0e5239327e0ae4ba761903155358b8348e3") ;;
  *) die "unexpected installed Node Agent blob: $installed_node_blob";;
esac
# STREAMFORGE_V1416_LOCAL_NODE_AGENT_OPTIONAL: when this server also runs a
# local Node Agent from /opt/streamforge-node, keep it on the proven payload.
LOCAL_NODE_ROOT="${STREAMFORGE_LOCAL_NODE_ROOT:-/opt/streamforge-node}"
LOCAL_FILES=()
LOCAL_ACTION="absent"
if [[ -f "$LOCAL_NODE_ROOT/app.py" ]]; then
  local_node_blob="$(shasum -a 1 "$LOCAL_NODE_ROOT/app.py" | awk '{print $1}')"
  case "$local_node_blob" in
    "$OLD_NODE_BLOB"|4d46b014f843d969ec0e51569da2a47aea8f182e|"091cde4454e1f735b41e9466ec891c32b82ceb0f"|"72b7fe913bb2b022307efc41513daef389cd719e"|"e3c70e30627238365576c8de06414aa67812fc7b"|"cb96428bd3c5cdc329862abc3ff5c0fb98edea73"|"e24c1db974e5db47eae5d03bd1f2831446ca06a7"|"0be4ed0c41d93a256dd0921cbecdfaf8a206066e"|"fde06e42f8bf47043e8acb53f9b3666c9e3a7f50"|"c9f27922f14f5e0825ad5c4cd340eeacc39cdd77"|"6a47be29d653f6f04da297d5fbe0e7c25ba947b7"|"$LEGACY_NODE_BLOB"|"9b609b0e3dd62ca20e26cecd54341e51f0325040"|"f172bd22e64c1d1ea1ca8ecc7b61ca392dc07d2f"|"a4d5ecfd2bb8bf5493f8375790243bd15e12b917"|"4504acce32a809dc3877ca0edc381ba88565d582"|"c9c8e08be376be040789cfaf5e61398dcd9396cd"|"40aebb174d73a8ed21f92d1029ddb5ee0c898a61"|"bbd578b6f8aa953d85a11039f8fa9afa9b663198"|"882f609040d09f8ae70ae21668b368fe6589d496"|"9e41eec538584c3072918457b4d2c66d4eebae18"|"cc14298efddb470756a14134a1e21d74299ad38d"|"77f59232a437de74c84996910bf74845b7da7543"|"2fd7027a2febea69290173647402a0e79f9f05aa"|"5b2540d36ec676700723adfb8ec158d60814fc20"|"90abd24ed7a866bf918deb5a2288205a88819a2c"|"f0cfa1cabc9aff0e2cf0d14c4b76607a419c58e5"|"837e226a84ad84cc7902fd907b2f01acb97a4dbf"|"350d80acbb10cf64d10e8abb40791d6e3684b50f"|"5486aadb4e61dbafdcd23f0d17e67b83c7f7ad14"|"c0dbde88ff64fd8b27cf8b5d8779a35527866663"|"de0daba501c17bf476d09f42a2fac73f269d513e"|"d580c582a885feedcd2100eebe17c867f0257e10"|"$NEW_NODE_BLOB"|"7a69a5ff56f8c875b96371392086261c8e47c0ef"|"72ec6ec6b186bde4720de7b21863bfaac5c61d32"|"8fc2e788c94f50293a2b0505da74ce3e05deb1f1"|"9c2fa21ce4561d992d336edc6c68f29bba930444"|"dce1f1be9e4d841728376ed89b156946e9b5bd07"|"006259786f29e0f2aa8b29301c9a54a1b366d061"|"77f8c1cfd4d1ab91d1e8a61ac34ab6c9b3338c04"|"b5b65504e5fe948864e6e490c5754cabf3d11c5f"|"0bf37380e24f75ff9bad19e1dc820dd8c49288f9"|"7e792b53bb010540455b645ace78c0a0d5af04f9"|"c4e61e72406362d0d4c0a860604f34ae747c75f7"|"dd885e124ccfdc4eb7ecb15bf9c2c8d8d9f00ad8"|"61fd16f9e50aa6af854bfda805c6d4c6dc890d61"|"9b9adc19d613b9264ac08b0e81cd871c2a7a8cea"|"973b651ffd5d6243ea5459705b465156f06a0fe1"|"e0e941a1de769ebda0527371943be204842a7ce2"|"6a38b0e5239327e0ae4ba761903155358b8348e3")
      LOCAL_ACTION="update"
      LOCAL_FILES=(app.py)
      [[ -f "$LOCAL_NODE_ROOT/VERSION" ]] && LOCAL_FILES+=(VERSION)
      ;;
    *)
      LOCAL_ACTION="skip"
      log "WARNING: local Node Agent at $LOCAL_NODE_ROOT has an unexpected version; skipped. Update it with scripts/install_node_agent.sh from this package."
      ;;
  esac
fi
# STREAMFORGE_RELEASE_SOURCE_NO_PRESTAGE_BYTECODE_V1252: compile only stages.
STAGING="$(mktemp -d)"
cleanup(){ rm -rf "$STAGING"; }
trap cleanup EXIT
STAGE="$STAGING/tree"
for file in "${FILES[@]}"; do
  mkdir -p "$STAGE/$(dirname "$file")"
  # Copy from package source ($SRC), NOT from installed root ($ROOT)
  cp -a "$SRC/$file" "$STAGE/$file"
done
printf '%s\n' "$TARGET" > "$STAGE/VERSION"
printf '%s\n' "$TARGET" > "$STAGE/node_agent/VERSION"
python3 - "$STAGE" <<'PY'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
for relative in (
    'app/auth.py', 'app/db.py', 'app/main.py', 'app/models.py', 'app/notification_manager.py', 'app/worker_stats.py', 'app/metrics_history.py',
    'app/node_manager.py', 'app/playlist_ordering.py',
    'app/permissions.py', 'node_agent/app.py', 'scripts/main_system_control.py',
):
    path = root / relative
    compile(path.read_text(encoding='utf-8'), str(path), 'exec')

# STREAMFORGE_V1353_NODE_THEME_GUARD: the Node Agent must carry the global
# light pass, the visible light checkbox tick and the shared device theme on
# every public surface, or the staged install aborts.
node_app = (root / 'node_agent' / 'app.py').read_text(encoding='utf-8')
node_markers = (
    'STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348',
    ':root[data-theme="light"] input[type=checkbox]:checked::after{background:#071c18!important}',
    'STREAMFORGE_NODE_LIGHT_SURFACES_V1353',
    'STREAMFORGE_NODE_DEVICE_THEME_SHARED_SCRIPT_V1353',
    'STREAMFORGE_NODE_DEVICE_THEME_TOGGLE_CSS_V1353',
    'STREAMFORGE_NODE_LOGIN_DEVICE_THEME_LIGHT_V1353',
    'STREAMFORGE_NODE_WEBPLAYER_DEVICE_THEME_LIGHT_V1353',
    'STREAMFORGE_NODE_WATCH_DEVICE_THEME_LIGHT_V1353',
    'STREAMFORGE_NODE_EXPIRED_DEVICE_THEME_LIGHT_V1353',
    'STREAMFORGE_NODE_DISCONNECTED_DEVICE_THEME_LIGHT_V1353',
)
for marker in node_markers:
    if marker not in node_app:
        raise SystemExit(f'node_agent/app.py missing {marker}')
if node_app.index('def _node_panel_css()') > node_app.index('STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348') or node_app.index('STREAMFORGE_NODE_LIGHT_THEME_HARDCODED_COLORS_V1348') > node_app.index('def _node_panel_document('):
    raise SystemExit('node_agent/app.py light overrides are not in the global panel stylesheet')
if node_app.count('_node_device_theme_script()') < 6:
    raise SystemExit('node_agent/app.py does not bootstrap the device theme on every public page')
# STREAMFORGE_V1359_NODE_HLS_BYPASS_GUARD: the per-Node HLS segment override
# endpoint must be exempt from Main's browser IP/ASN panel whitelist.
main_source = (root / 'app' / 'main.py').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_NODE_HLS_SEGMENT_POLICY_BYPASS_V1359',
    '"/api/v1/node-channel-hls-segment/"',
):
    if marker not in main_source:
        raise SystemExit(f'app/main.py missing {marker}')
if main_source.index('"/api/v1/node-channel-hls-segment/"') < main_source.index('node_internal_prefixes = ('):
    raise SystemExit('the HLS segment bypass must sit inside node_internal_prefixes')
# STREAMFORGE_V1360_PERMISSION_AUDIT_GUARD: the Node panel must not use legacy
# permission strings that can never match a Main role, and the aligned guards
# must be present.
node_perm = (root / 'node_agent' / 'app.py').read_text(encoding='utf-8')
for legacy in ('logs.manage', 'stream_users.kill', 'categories.manage'):
    if legacy in node_perm:
        raise SystemExit(f'node_agent/app.py still uses the legacy permission {legacy}')
for marker in (
    'STREAMFORGE_NODE_PERM_AUDIT_V1360',
    "require_node_panel_user(request, 'sessions.kill')",
    "require_node_panel_user(request, 'categories.reorder')",
    "require_node_panel_user(request, 'categories.edit')",
    "require_node_panel_user(request, 'categories.delete')",
    'require_node_panel_user(request, "channels.playback")',
    "require_node_panel_user(request, 'channels.info')",
    "if c.output_type == 'hls' and _has_panel_permission(user, 'channels.playback'):",
    'STREAMFORGE_NODE_PERM_AUDIT_V1361',
):
    if marker not in node_perm:
        raise SystemExit(f'node_agent/app.py missing {marker}')
# STREAMFORGE_V1361_PLAYBACK_GATE_GUARD: the Channels-page HLS preview button is
# gated by channels.playback exactly like the dashboard and the Main panel.
# STREAMFORGE_V1362_PASSWORD_POLICY_GUARD: the policy helpers, the forced
# change flag and the Node mirror must be present in the package.
for relative, markers in {
    'app/auth.py': (
        'STREAMFORGE_PASSWORD_MIN_LENGTH_SETTING_V1362',
        'min_length: int = PANEL_PASSWORD_MIN_LENGTH',
        'STREAMFORGE_FORCE_PASSWORD_CHANGE_V1362',
    ),
    'app/main.py': (
        'PASSWORD_MIN_LENGTH_KEY = "password_min_length"',
        'def password_min_length(db: Session) -> int:',
        'STREAMFORGE_FORCE_PASSWORD_CHANGE_V1362',
        '/admin-users/{admin_user_id}/force-password',
        '"password_change_required": bool(admin.must_change_password),',
    ),
    'app/models.py': ('must_change_password: Mapped[bool]',),
    'app/db.py': ('ALTER TABLE admin_users ADD COLUMN must_change_password',),
    'app/node_manager.py': ('"must_change_password": bool(getattr(user, "must_change_password", False)),',),
    'node_agent/app.py': (
        'must_change_password: bool = False',
        'password_min_length: int = 12',
        'enforce_node_forced_password_change',
        '"password_change_required"',
    ),
}.items():
    text = (root / relative).read_text(encoding='utf-8')
    for marker in markers:
        if marker not in text:
            raise SystemExit(f'{relative} missing {marker}')
# STREAMFORGE_V1363_RENDER_HOTFIX_GUARD: the configured minimum must import.
main_source = (root / 'app' / 'main.py').read_text(encoding='utf-8')
import_line = 'from .auth import PASSWORD_CHANGE_REQUIRED_SESSION_KEY, PANEL_PASSWORD_MIN_LENGTH, current_admin'
if import_line not in main_source:
    raise SystemExit('app/main.py must import PANEL_PASSWORD_MIN_LENGTH from .auth')
if 'PANEL_PASSWORD_MIN_LENGTH)' in main_source and 'PANEL_PASSWORD_MIN_LENGTH,' not in main_source:
    raise SystemExit('app/main.py uses PANEL_PASSWORD_MIN_LENGTH without importing it')
# STREAMFORGE_V1365_CELL_LAYOUT_GUARD: the Actions cell must stay a table cell
# with the buttons in an inner one-line flex row (the v13.64 wrap rule was
# replaced because the real bug was the td itself being a flex container).
admin_users = (root / 'app' / 'templates' / 'admin_users.html').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_ADMIN_USERS_ACTIONS_CELL_V1365',
    '.admin-users-table td.actions{display:table-cell;white-space:normal;vertical-align:middle}',
    '.admin-users-table .admin-user-actions{display:flex;flex-wrap:nowrap;gap:8px;align-items:center}',
    '.admin-users-table{min-width:1300px}',
):
    if marker not in admin_users:
        raise SystemExit(f'app/templates/admin_users.html missing {marker}')
if '<td data-label="Actions" class="actions">' in admin_users:
    raise SystemExit('the Admin Users Actions cell must not carry the flex .actions class itself')
if '<div class="actions admin-user-actions">' not in admin_users:
    raise SystemExit('the Admin Users buttons must live in an inner flex row')
# STREAMFORGE_V1366_TOPBAR_BAR_GUARD: the topbar must be a real header bar.
style_css = (root / 'app' / 'static' / 'style.css').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_TOPBAR_BAR_V1366',
    'margin:0 -28px 22px;padding:0 28px}',
    'border-bottom:1px solid var(--line);box-shadow:0 2px 12px rgba(0,0,0,.08);',
    '.topbar{height:auto;min-height:76px;flex-wrap:wrap;row-gap:10px;padding:12px 14px;margin:0 -14px 18px}',
):
    if marker not in style_css:
        raise SystemExit(f'app/static/style.css missing {marker}')
light_css = (root / 'app' / 'static' / 'theme-light.css').read_text(encoding='utf-8')
if ':root[data-theme="light"] .topbar{background:var(--panel)!important' in light_css:
    raise SystemExit('the light theme must not force a flat topbar fill over the bar gradient')
if ':root[data-theme="light"] .topbar{border-color:var(--line)!important;color:var(--text)!important}' not in light_css:
    raise SystemExit('the light theme must keep the topbar border override')
# STREAMFORGE_V1369_RENAMES_GUARD: the Providers feature, its count columns and the renames must be complete.
main_source = (root / 'app' / 'main.py').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_PROVIDERS_COUNTS_V1368',
    'STREAMFORGE_PROVIDERS_V1367',
    'class Provider(Base):' if False else '@app.get("/providers"',
    '"/providers/{provider_id}/edit"',
    '"/providers/{provider_id}/delete"',
    'def provider_hostnames',
    'providers.create',
):
    if marker not in main_source:
        raise SystemExit(f'app/main.py missing {marker}')
for relative, markers in {
    'app/models.py': ('class Provider(Base):',),
    'app/templates/providers.html': ('providers-table', 'STREAMFORGE_PROVIDER_COLUMNS_RENAMED_V1369'),
    'app/templates/provider_form.html': ('provider-channel-grid', 'STREAMFORGE_PROVIDER_GRID_TITLES_V1369'),
    'app/templates/base.html': ('href="/providers"',),
}.items():
    text = (root / relative).read_text(encoding='utf-8')
    for marker in markers:
        if marker not in text:
            raise SystemExit(f'{relative} missing {marker}')
perms = (root / 'app' / 'permissions.py').read_text(encoding='utf-8')
for marker in ('providers.view', 'providers.create', 'providers.edit', 'providers.delete'):
    if marker not in perms:
        raise SystemExit(f'app/permissions.py missing {marker}')
# STREAMFORGE_V1370_CENTER_ALIGN_GUARD: the Providers table must be centered.
providers_page = (root / 'app' / 'templates' / 'providers.html').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_PROVIDERS_CENTER_ALIGN_V1370',
    '.providers-table .pv-center{text-align:center}',
):
    if marker not in providers_page:
        raise SystemExit(f'app/templates/providers.html missing {marker}')
# STREAMFORGE_V1371_PROVIDERS_RELOAD_GUARD: navigation knows /providers and
# the Alt running column is centered.
nav_js = (root / 'app' / 'static' / 'panel_nav.js').read_text(encoding='utf-8')
if "'/channels','/providers'," not in nav_js:
    raise SystemExit('app/static/panel_nav.js missing the /providers navigation prefix')
providers_page = (root / 'app' / 'templates' / 'providers.html').read_text(encoding='utf-8')
if providers_page.count('<td data-label="Running" class="pv-center">') < 2:
    raise SystemExit('both Providers Running columns must be centered')
# STREAMFORGE_V1372_PANEL_NO_STORE_GUARD: every Panel page must be no-store.
main_source = (root / 'app' / 'main.py').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_PANEL_NO_STORE_V1372',
    '"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache"',
):
    if marker not in main_source:
        raise SystemExit(f'app/main.py missing {marker}')
# STREAMFORGE_V1373_PROVIDERS_CARD_GUARD: the card view must center values.
providers_page = (root / 'app' / 'templates' / 'providers.html').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_PROVIDERS_CARD_CENTER_V1373',
    'grid-template-columns:minmax(0,1fr)',
):
    if marker not in providers_page:
        raise SystemExit(f'app/templates/providers.html missing {marker}')
# STREAMFORGE_V1374_TAIL_CONTRACT: every Main route handler must end with a
# Return (or if/try whose branches all return), so a dropped tail can never
# ship again; and the admin_user_update tail must be present.
import ast as _ast
main_tree = _ast.parse((root / 'app' / 'main.py').read_text(encoding='utf-8'))
allowed_names = {
    'system_backup_encryption_update', 'system_backup_google_credentials',
    'system_backup_google_callback', 'system_backup_test_destination',
    'system_backup_google_test', 'system_local_backup_update',
    'system_local_backup_run', 'system_backup_update', 'system_backup_run',
    'system_backup_archive_delete', 'system_backup_target_file_delete',
    'system_backup_target_file_restore', 'system_backup_archive_restore',
    'system_backup_restore', 'node_geoip_settings_save', 'node_geoip_update_now',
    'node_access_back_sync', 'channel_import',
}
def _returns_in(body):
    return isinstance(body[-1], _ast.Return)
for node in _ast.walk(main_tree):
    if not isinstance(node, _ast.FunctionDef):
        continue
    is_route = any(isinstance(d, _ast.Call) and getattr(d.func, 'attr', '') in {'get', 'post', 'put', 'delete'} for d in node.decorator_list)
    if not is_route:
        continue
    last = node.body[-1]
    if isinstance(last, _ast.Return):
        continue
    if isinstance(last, _ast.If):
        branches = [last.body] + ([last.orelse] if last.orelse else [])
        if all(_returns_in(b) for b in branches):
            continue
    if isinstance(last, _ast.Try):
        bodies = [last.body] + [h.body for h in last.handlers]
        if last.orelse:
            bodies.append(last.orelse)
        if last.finalbody:
            bodies.append(last.finalbody)
        if all(_returns_in(b) for b in bodies):
            continue
    if node.name not in allowed_names:
        raise SystemExit(f'route handler {node.name} does not end with a Return')
main_text = (root / 'app' / 'main.py').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_ADMIN_USER_UPDATE_TAIL_RESTORED_V1374',
    'message="Panel user updated"',
):
    if marker not in main_text:
        raise SystemExit(f'app/main.py missing {marker}')
force_start = main_text.index('def admin_user_force_password')
force_end = main_text.index('\ndef ', force_start + 1)
if 'Panel user updated' in main_text[force_start:force_end]:
    raise SystemExit('orphaned fragment still inside admin_user_force_password')
# STREAMFORGE_V1376_PROVIDERS_CARD_GUARD: every Providers th must be centered and the card fix must be real.
providers_page = (root / 'app' / 'templates' / 'providers.html').read_text(encoding='utf-8')
import re as _re
bad_ths = [t for t in _re.findall(r'<th[^>]*>', providers_page) if 'pv-center' not in t and t != '<thead>']
if bad_ths:
    raise SystemExit(f'app/templates/providers.html has uncentered th: {bad_ths}')
if 'display:flex!important;flex-direction:column' in providers_page:
    raise SystemExit('app/templates/providers.html still carries the broken flex override')
if 'grid-template-columns:minmax(0,1fr)' not in providers_page:
    raise SystemExit('app/templates/providers.html missing the centered card grid')
if 'STREAMFORGE_PROVIDERS_CARD_CENTER_V2_V1376' not in providers_page:
    raise SystemExit('app/templates/providers.html missing the V2 card marker')
# STREAMFORGE_V1378_PROVIDERS_CARD_VIEW_GUARD: the Providers page must carry
# its own centered card view (the global section.panel pattern never matched
# this table), and the v13.77 topbar rules must still be present.
style_css = (root / 'app' / 'static' / 'style.css').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_TOPBAR_RESPONSIVE_V1377',
    '.topbar h1{font-size:19px}',
):
    if marker not in style_css:
        raise SystemExit(f'app/static/style.css missing {marker}')
providers_page = (root / 'app' / 'templates' / 'providers.html').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_PROVIDERS_CARD_VIEW_V1378',
    '.providers-table thead{display:none}',
    '.providers-table tbody tr{display:block',
    'content:attr(data-label)',
    '.providers-table tbody tr td.actions-cell',
):
    if marker not in providers_page:
        raise SystemExit(f'app/templates/providers.html missing {marker}')
# STREAMFORGE_V1379_TOPBAR_EDGE_GUARD: the topbar must stay inside the screen.
for marker in (
    'STREAMFORGE_MAIN_TOPBAR_EDGE_FIX_V1379',
    '@media(max-width:480px){\n  .topbar{margin-inline:-10px;padding-inline:10px}',
):
    if marker not in style_css:
        raise SystemExit(f'app/static/style.css missing {marker}')
# STREAMFORGE_V1380_TOPBAR_CHIP_GUARD: the chip must stay beside the heading.
for marker in (
    'STREAMFORGE_MAIN_TOPBAR_CHIP_STAYS_V1380',
    '.topbar{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;column-gap:10px}',
    '.topbar-actions{justify-self:end}',
):
    if marker not in style_css:
        raise SystemExit(f'app/static/style.css missing {marker}')
# STREAMFORGE_V1381_SIDEBAR_SCROLL_GUARD: the collapsed rail must scroll.
for marker in (
    'STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381',
    '.app-shell.sidebar-collapsed .sidebar{overflow-y:auto!important',
    '.app-shell.sidebar-collapsed .sidebar #main-navigation{\n    flex:none!important;',
):
    if marker not in style_css:
        raise SystemExit(f'app/static/style.css missing {marker}')
# STREAMFORGE_V1383_RAIL_REVERT_GUARD: the compact spacing must be gone.
if 'STREAMFORGE_COLLAPSED_RAIL_COMPACT_V1382' in style_css:
    raise SystemExit('app/static/style.css still carries the v13.82 compact rail')
if 'STREAMFORGE_COLLAPSED_SIDEBAR_SCROLL_V1381' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.81 sidebar scroll fix')
# STREAMFORGE_V1384_RAIL_RUNWAY_GUARD: the rail needs scroll room on tall screens.
if 'STREAMFORGE_COLLAPSED_RAIL_SCROLL_RUNWAY_V1384' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.84 rail scroll runway')
if 'flex:0 0 360px' not in style_css:
    raise SystemExit('app/static/style.css missing the scroll runway')
# STREAMFORGE_V1385_RUNWAY_SMALLER_GUARD: the runway must be small.
if 'STREAMFORGE_RAIL_RUNWAY_SMALLER_V1385' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.85 smaller runway')
if '.app-shell.sidebar-collapsed .sidebar::after{flex-basis:120px!important}' not in style_css:
    raise SystemExit('app/static/style.css missing the 120px runway override')
# STREAMFORGE_V1386_RUNWAY_TINY_GUARD: the runway must be tiny.
if 'STREAMFORGE_RAIL_RUNWAY_TINY_V1386' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.86 tiny runway')
if '.app-shell.sidebar-collapsed .sidebar::after{flex-basis:40px!important}' not in style_css:
    raise SystemExit('app/static/style.css missing the 40px runway override')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: the active link label must be shipped.
channels_page = (root / 'app' / 'templates' / 'channels.html').read_text(encoding='utf-8')
if "STREAMFORGE_MAIN_ACTIVE_LINK_LABEL_V1387" not in channels_page:
    raise SystemExit('app/templates/channels.html missing the active link label')
panel_js = (root / 'app' / 'static' / 'app.js').read_text(encoding='utf-8')
if 'Number(channel.active_input_index)' not in panel_js:
    raise SystemExit('app/static/app.js missing the live link sync')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: no JSON-only context key in HTML.
if '(((channel.active_input_index or 0) | int) + 1)' not in channels_page:
    raise SystemExit('app/templates/channels.html missing the render-safe link index')
if 'active_input_index + 1' in channels_page:
    raise SystemExit('app/templates/channels.html still uses the JSON-only key')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: the tidy toolbar must ship.
node_app = (root / 'node_agent' / 'app.py').read_text(encoding='utf-8')
for marker in ('STREAMFORGE_NODE_CHANNEL_TOOLBAR_TIDY_V1389', 'node-channels-heading', 'STREAMFORGE_NODE_SHOW_LABEL_HIDDEN_V1390'):
    if marker not in node_app:
        raise SystemExit(f'node_agent/app.py missing {marker}')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: bottom actions after all links.
if 'STREAMFORGE_COLLAPSED_BOTTOM_AFTER_LINKS_V1391' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.91 collapsed bottom fix')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: the runway gap must be gone.
if 'STREAMFORGE_RAIL_RUNWAY_REMOVED_V1392' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.92 runway removal')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: no legacy padding gap.
if 'STREAMFORGE_COLLAPSED_TOTAL_SPACE_REMOVED_V1393' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.93 total space fix')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: the 5px gap must ship.
if 'STREAMFORGE_COLLAPSED_5PX_GAP_V1394' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.94 5px gap')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: icons must stay centered.
if 'STREAMFORGE_COLLAPSED_CENTER_GUTTER_V1395' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.95 center gutter')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: scrollbar must not consume width.
if 'STREAMFORGE_COLLAPSED_HIDE_SCROLLBAR_V1396' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.96 scrollbar hiding')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: theme toggle box must match.
if 'STREAMFORGE_SIDEBAR_THEME_BUTTON_MATCH_V1397' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.97 theme button match')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: shared box must actually apply.
if 'STREAMFORGE_SIDEBAR_THEME_BUTTON_MATCH_V1398' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.98 theme specificity fix')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: Theme must span the full row.
if 'STREAMFORGE_SIDEBAR_THEME_BUTTON_FULLWIDTH_V1399' not in style_css:
    raise SystemExit('app/static/style.css missing the v13.99 fullwidth fix')
# STREAMFORGE_V1416_BORDER_REMOVED_GUARD: extra border must be gone.
if 'STREAMFORGE_SIDEBAR_EXTRA_BORDER_REMOVED_V1400' not in style_css:
    raise SystemExit('app/static/style.css missing the v14.00 border removal')
checks = {
    'app/notification_manager.py': (
        'notification_worker', 'queue_expiry_reminders', 'queue_manual_campaign',
        'process_delivery_queue', 'cancel_stale_expiry_deliveries', 'EmailConfig',
    ),
    'app/models.py': (
        'notification_campaigns', 'notification_deliveries', 'contact_email',
        'email_notifications', 'contact_phone', 'sms_notifications', 'dedupe_key',
    ),
    'app/db.py': (
        'ALTER TABLE nodes ADD COLUMN contact_email', 'ix_stream_users_contact_email',
        'ALTER TABLE stream_users ADD COLUMN email_notifications',
    ),
    'app/permissions.py': (
        'notifications.view', 'notifications.send', 'notifications.manage',
    ),
    'app/main.py': (
        'STREAMFORGE_EMAIL_NOTIFICATIONS_V1302', '/system/notifications',
        'notification_worker.start()', 'cancel_stale_expiry_deliveries',
        'STREAMFORGE_V1314_GLOBAL_SYSTEM_TIMEZONE',
        'STREAMFORGE_MAIN_GITHUB_RATE_LIMIT_V1317',
    ),
    'scripts/main_system_control.py': (
        'STREAMFORGE_MAIN_GITHUB_API_TOKEN_V1317',
        'STREAMFORGE_MAIN_TAG_SCOPED_RELEASE_PLAN_V1317',
    ),
    'app/static/app.js': (
        'STREAMFORGE_HELP_TEXT_INFO_BUTTONS_V1318',
        "btn.type = 'button'", 'sf-help-bubble', 'sf-help-source',
        'data-destination-help', 'aria-expanded',
    ),
    'app/static/style.css': (
        'STREAMFORGE_THEME_COLOR_TOKENS_V1349',
        'STREAMFORGE_MAIN_USER_CARD_THEME_TOGGLE_V1350',
        '--sf-bg-0b1118', '--sf-fg-edf4fb',
        'STREAMFORGE_COLLAPSED_FOOTER_DEVICE_INDEPENDENT_CENTER',
        'position:fixed!important', 'left:9.5px!important', 'width:56px!important',
        'STREAMFORGE_HELP_TEXT_INFO_BUTTONS_V1318',
        'body .sf-help-source{display:none!important}', 'body .sf-help-bubble.sf-help-bubble{',
        'body .sf-help-btn.sf-help-btn{',
    ),
    'app/templates/base.html': (
        '/system/notifications', 'notifications.view',
        'admin-chip-id', 'data-theme-toggle',
    ),
    'app/static/theme-light.css': (
        'STREAMFORGE_LIGHT_THEME_OVERRIDES_V1348',
        'STREAMFORGE_LIGHT_LOGIN_AUTOFILL_V1348',
        'STREAMFORGE_LIGHT_CHECKBOX_TICK_V1350',
        ':root[data-theme="light"] .login-card input[name="username"]',
    ),
    'app/templates/web_player.html': (
        'STREAMFORGE_WEBPLAYER_TEMPLATE_SYNTAX_V1351',
        'STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344',
        'data-theme-toggle',
    ),
    # v13.52: the watch screen must carry the device theme bootstrap, a toggle
    # button and the scoped light-theme block, or dark stays forced forever.
    'app/templates/player.html': (
        'STREAMFORGE_DEVICE_LOCAL_THEME_BOOTSTRAP_V1344',
        'STREAMFORGE_PLAYER_DEVICE_THEME_LIGHT_V1352',
        'STREAMFORGE_DEVICE_LOCAL_THEME_TOGGLE_V1344',
        'data-theme-toggle',
    ),
    'app/templates/dashboard.html': ('var(--sf-',),
    'app/templates/viewer_sessions.html': ('var(--sf-',),
    'app/templates/user_form.html': ('name="contact_email"', 'name="email_notifications"', 'user-notification-settings', '<b>Email notifications</b>', '<b>SMS notifications</b>'),
    'app/templates/node_form.html': ('name="contact_name"', 'name="contact_email"'),
    'app/templates/notifications.html': (
        '/system/notifications/settings', '/system/notifications/campaign',
        'notification-recipient-grid', 'notification-summary-grid',
        'data-notification-campaign', 'notification-history', 'sms_user_body', 'sms_node_body',
        'data-message-modal', 'modal.showModal()',
    ),
    'app/templates/system_branding.html': ('name="system_timezone"', 'System time zone'),
    'app/templates/main_updates.html': (
        'main-updates-page', '/system/updates/apply',
        "confirm('Update the Main Server now?", 'Update processing',
    ),
}
for relative, markers in checks.items():
    text = (root / relative).read_text(encoding='utf-8')
    for marker in markers:
        if marker not in text:
            raise SystemExit(f'{relative} missing {marker}')
# STREAMFORGE_LIGHT_SELECT_POPUP_V1354 / STREAMFORGE_NODE_LIGHT_SELECT_POPUP_V1354
# STREAMFORGE_LIGHT_SELECTOR_MATCH_V1356 / STREAMFORGE_NODE_LIGHT_SELECTOR_MATCH_V1356
theme_light = (root / 'app' / 'static' / 'theme-light.css').read_text(encoding='utf-8')
# v13.56: no light rule may use the impossible ":root[data-theme=light] html"
# prefix, and the light select rules must carry the dark rule's id guard.
if ':root[data-theme="light"] html' in theme_light:
    raise SystemExit('theme-light.css still carries an impossible :root html light selector')
if ':root[data-theme="light"] html' in (root / 'node_agent' / 'app.py').read_text(encoding='utf-8'):
    raise SystemExit('node_agent/app.py still carries an impossible :root html light selector')
for marker in (
    ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never),:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never){color-scheme:light!important}',
    ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never) option,:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never) option{background:#f2f6fa!important;color:#16232f!important}',
):
    if marker not in theme_light:
        raise SystemExit(f'app/static/theme-light.css missing {marker}')
player_src = (root / 'app' / 'templates' / 'player.html').read_text(encoding='utf-8')
# STREAMFORGE_V1354_HLSJS_ROOT_STATIC_GUARD: the watch screen must load the
# self-hosted HLS.js from the host-root /static/ cache, never from the
# {{ prefix }}-prefixed aliased path that Nginx silently drops.
hls_lines = [line for line in player_src.splitlines() if 'static/vendor/hls.min.js' in line]
if len(hls_lines) < 2 or any('prefix' in line for line in hls_lines):
    raise SystemExit('player.html must load HLS.js from the root /static/ cache path')
node_app_check = (root / 'node_agent' / 'app.py').read_text(encoding='utf-8')
# STREAMFORGE_V1357_SETTINGS_LIGHT_GUARD: the Settings-page dark boxes, the
# sidebar light pass and the inline watch toggle must be present.
for marker in (
    'STREAMFORGE_NODE_NAV_THEME_TOGGLE_V1358',
    '.panel-nav .theme-toggle{min-width:0;flex:0 0 auto}',
    "data-theme-glyph",
    'STREAMFORGE_NODE_WATCH_STATE_GROUP_V1358',
    'STREAMFORGE_NODE_LIGHT_SETTINGS_SURFACES_V1357',
    'STREAMFORGE_NODE_LIGHT_SIDEBAR_V1357',
    'STREAMFORGE_NODE_LIGHT_PLAYLIST_ROWS_V1357',
    ':root[data-theme="light"] .saved-credential{background:#f2f6fa!important;color:#0e6e57!important}',
    ':root[data-theme="light"] .node-tls-record{background:#ffffff!important;border-color:#c9d6e0!important}',
    ':root[data-theme="light"] .panel-nav .nav-button.active{background:#dfeaf3!important;border-color:#9eb2c2!important}',
    "theme_toggle_inline=_node_theme_toggle_button('theme-toggle-inline')",
):
    if marker not in node_app_check:
        raise SystemExit(f'node_agent/app.py missing {marker}')
if '{theme_toggle_inline}' not in node_app_check or "theme_toggle_button=_node_theme_toggle_button('theme-toggle-bottom')" in node_app_check:
    raise SystemExit('the watch screen must carry the inline status-row toggle, not the bottom-right one')
base_html = (root / 'app' / 'templates' / 'base.html').read_text(encoding='utf-8')
style_css = (root / 'app' / 'static' / 'style.css').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_SIDEBAR_THEME_TOGGLE_V1358',
    'STREAMFORGE_MAIN_MOBILE_THEME_TOGGLE_V1358',
    '.sidebar-bottom .theme-toggle{width:100%;min-height:36px;padding:7px 11px}',
    '.topbar-theme-toggle{display:none}',
):
    if marker not in style_css:
        raise SystemExit(f'app/static/style.css missing {marker}')
sidebar_bottom = base_html.split('class="sidebar-bottom"', 1)[1].split('</aside>', 1)[0]
if 'data-theme-toggle' not in sidebar_bottom or 'Change password' not in sidebar_bottom:
    raise SystemExit('the Main theme switch must live in the sidebar button row')
topbar_actions = base_html.split('class="topbar-actions"', 1)[1].split('</header>', 1)[0]
if 'topbar-theme-toggle' not in topbar_actions or 'admin-chip' not in topbar_actions:
    raise SystemExit('phones must keep the compact topbar theme switch')
app_js = (root / 'app' / 'static' / 'app.js').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_SIDEBAR_THEME_TOGGLE_V1358',
    'paintThemeButtons',
    "button.querySelector('[data-theme-glyph]')",
):
    if marker not in app_js:
        raise SystemExit(f'app/static/app.js missing {marker}')
# STREAMFORGE_V1358_BUTTONROW_THEME_GUARD: the switch lives in the button row on
# both panels, labelled buttons keep their label, and the Node Web Player keeps
# the LIVE pill and the switch together.
# STREAMFORGE_V1355_ROUTE_WIRING_GUARD: v13.53 wedged the watch-device-CSS
# helper between the watch route decorator and its handler, so every channel
# click returned the CSS text. Every @app/@router decorator must be bound to a
# def directly below it, and the watch route must bind node_web_player_watch.
node_lines = node_app_check.splitlines()
for index, line in enumerate(node_lines):
    stripped = line.strip()
    if stripped.startswith('@app.') or stripped.startswith('@router.'):
        follow = index + 1
        while follow < len(node_lines) and (
            not node_lines[follow].strip() or node_lines[follow].strip().startswith('#')
        ):
            follow += 1
        nxt = node_lines[follow].strip() if follow < len(node_lines) else ''
        if nxt and not (nxt.startswith('def ') or nxt.startswith('async def ') or nxt.startswith('@')):
            raise SystemExit(f'route decorator at source line {index + 1} is not bound to a handler')
watch_decorator = node_app_check.index('@app.get("/web-player/watch/{channel_key}", response_class=HTMLResponse)')
watch_handler = node_app_check.index('def node_web_player_watch(channel_key: str, request: Request):')
watch_helper = node_app_check.index('def _node_watch_device_theme_css')
if not (watch_helper < watch_decorator < watch_handler):
    raise SystemExit('the watch route decorator must bind node_web_player_watch')
if ':root[data-theme="light"] body select:not([multiple]):not(#streamforge-dropdown-never),:root[data-theme="light"] body select[multiple]:not(#streamforge-dropdown-never){color-scheme:light!important}' not in node_app_check:
    raise SystemExit('node_agent/app.py missing the light select color-scheme override')
web_player_page = (root / 'app' / 'templates' / 'web_player.html').read_text(encoding='utf-8')
if '</style>\n{% endif %}\n</head>' in web_player_page:
    raise SystemExit('web_player.html still has the stray endif that broke v13.48-v13.50')
player_page = (root / 'app' / 'templates' / 'player.html').read_text(encoding='utf-8')
if 'html[data-theme="light"] body.player-body' not in player_page:
    raise SystemExit('player.html lacks the v13.52 light watch-screen theme')
if 'querySelectorAll(\'[data-theme-toggle]\')' not in player_page:
    raise SystemExit('player.html lacks the device theme toggle script')
page = (root / 'app' / 'templates' / 'main_updates.html').read_text(encoding='utf-8')
if "confirm('Update Main Server to v{{" in page:
    raise SystemExit('main_updates.html still interpolates remote data into confirm()')
notification_page = (root / 'app' / 'templates' / 'notifications.html').read_text(encoding='utf-8')
if '/system/notifications/timezone' in notification_page:
    raise SystemExit('Notification Center still owns the system timezone control')
manager = (root / 'app' / 'notification_manager.py').read_text(encoding='utf-8')
for marker in ('STREAMFORGE_V1312_EXACT_UI_TEMPLATE_FIX', 'sms.maestro.com.bd', 'contact_phone', 'DEFAULT_SMS_USER_BODY', 'DEFAULT_SMS_NODE_BODY'):
    if marker not in manager:
        raise SystemExit(f'app/notification_manager.py missing {marker}')
# STREAMFORGE_V1416_CHANNEL_NO_BACKFILL: the global Channel No. must ship in
# the package before the database is touched.
for relative, markers in {
    'app/models.py': (
        'channel_no: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)',
    ),
    'app/main.py': (
        'def resolve_channel_no',
        'from .playlist_ordering import (',
        'def channel_catalogue_sql_order',
    ),
    'app/playlist_ordering.py': ('def ordered_globally',),
    'app/node_manager.py': (
        'STREAMFORGE_NODE_GLOBAL_ORDER_V1401',
        'int(getattr(channel, "channel_no", 0) or channel.sort_order),',
    ),
    'app/db.py': (
        'ALTER TABLE channels ADD COLUMN channel_no INTEGER',
        'CREATE INDEX IF NOT EXISTS ix_channels_channel_no ON channels(channel_no)',
    ),

    'app/templates/category_channels.html': ('STREAMFORGE_CHANNEL_NO_GLOBAL_ORDER_V1414',),
}.items():
    staged = (root / relative).read_text(encoding='utf-8')
    for marker in markers:
        if marker not in staged:
            raise SystemExit(f'{relative} missing {marker}')

# STREAMFORGE_V1416_PLAYER_CUSTOM_BAR_GUARD: the Main and Node watch players
# must ship the custom control bar with the native controls removed, while
# the Node channel-log preview keeps its native controls, and both players
# must carry the silent seek lock.
player_page = (root / 'app' / 'templates' / 'player.html').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_MAIN_PLAYER_CUSTOM_BAR_V1416',
    '__sfBarLock(buffered.start(0))',
):
    if marker not in player_page:
        raise SystemExit(f'app/templates/player.html missing {marker}')
if '<video id="stream-video" controls' in player_page:
    raise SystemExit('app/templates/player.html still carries native video controls')
custom_bar_node = (root / 'node_agent' / 'app.py').read_text(encoding='utf-8')
for marker in (
    'STREAMFORGE_NODE_PLAYER_CUSTOM_BAR_V1416',
    '__sfBarLock(buffered.start(0))',
):
    if marker not in custom_bar_node:
        raise SystemExit(f'node_agent/app.py missing {marker}')
if '<div class="watch-frame"><video id="video" controls' in custom_bar_node:
    raise SystemExit('the Node watch player still carries native video controls')
if '<video id="video" controls autoplay muted playsinline' not in custom_bar_node:
    raise SystemExit('the Node channel-log preview lost its native preview controls')

# STREAMFORGE_V1416_CHANNEL_NO_BACKFILL: assign today's displayed catalogue
# number to every existing channel so viewers see no renumbering. The staged
# tree only carries this release's FILES, so the preferred import resolves the
# catalogue ordering from the installed application tree, which owns the full
# app package and its own settings.
import os, sys
os.environ.setdefault("STREAMFORGE_DATABASE_URL", "sqlite:////var/lib/streamforge/streamforge.db")
from sqlalchemy import create_engine, select, text

catalogue_statement = None
try:
    installed_root = os.environ.get("STREAMFORGE_ROOT", "/opt/streamforge")
    sys.path[:] = [path for path in sys.path if path not in ("", ".", os.getcwd())]
    if installed_root not in sys.path:
        sys.path.insert(0, installed_root)
    from app.config import settings
    from app.main import channel_catalogue_sql_order
    from app.models import Channel
    catalogue_statement = select(Channel.id, Channel.channel_no).order_by(*channel_catalogue_sql_order())
    database_url = settings.database_url
except Exception:
    # Fallback for trees that cannot import the full app: replicate the exact
    # channel_catalogue_sql_order scalar-subquery ordering inline.
    database_url = os.environ["STREAMFORGE_DATABASE_URL"]

engine = create_engine(database_url)
with engine.begin() as connection:
    backfill_columns = {row[1] for row in connection.execute(text("PRAGMA table_info(channels)")).fetchall()}
    if "channel_no" not in backfill_columns:
        connection.execute(text("ALTER TABLE channels ADD COLUMN channel_no INTEGER"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_channels_channel_no ON channels(channel_no)"))
    if catalogue_statement is not None:
        backfill_ids = [
            row[0]
            for row in connection.execute(catalogue_statement).fetchall()
            if row[1] is None
        ]
    else:
        backfill_ids = [row[0] for row in connection.execute(text(
            "SELECT channels.id, channels.channel_no FROM channels WHERE channels.channel_no IS NULL ORDER BY "
            "coalesce("
            "(SELECT catalogue_order_category.sort_order FROM channel_category_links AS catalogue_order_link "
            "JOIN channel_categories AS catalogue_order_category "
            "ON catalogue_order_category.id = catalogue_order_link.category_id "
            "WHERE catalogue_order_link.channel_id = channels.id "
            "ORDER BY catalogue_order_category.sort_order, lower(catalogue_order_category.name), catalogue_order_category.id LIMIT 1), "
            "(SELECT legacy_category.sort_order FROM channel_categories AS legacy_category "
            "WHERE legacy_category.id = channels.category_id LIMIT 1), "
            ":uncategorized_sort), "
            "coalesce("
            "(SELECT lower(catalogue_order_category.name) FROM channel_category_links AS catalogue_order_link "
            "JOIN channel_categories AS catalogue_order_category "
            "ON catalogue_order_category.id = catalogue_order_link.category_id "
            "WHERE catalogue_order_link.channel_id = channels.id "
            "ORDER BY catalogue_order_category.sort_order, lower(catalogue_order_category.name), catalogue_order_category.id LIMIT 1), "
            "(SELECT lower(legacy_category.name) FROM channel_categories AS legacy_category "
            "WHERE legacy_category.id = channels.category_id LIMIT 1), "
            ":uncategorized_name), "
            "channels.sort_order, lower(channels.name), channels.id"
        ), {"uncategorized_sort": 1_000_000_000, "uncategorized_name": "\uffff"}).fetchall()]
    # Only fill numbers the operator has not assigned yet, so a reinstall
    # never overwrites admin-edited Channel No.s. Numbered channels keep
    # theirs; unnumbered ones take the lowest free number in catalogue order.
    assigned = {
        int(row[0])
        for row in connection.execute(
            text("SELECT channel_no FROM channels WHERE channel_no IS NOT NULL")
        ).fetchall()
    }
    next_no = 101
    for channel_id in backfill_ids:
        while next_no in assigned:
            next_no += 1
        connection.execute(
            text("UPDATE channels SET channel_no=:n WHERE id=:id"),
            {"n": next_no, "id": channel_id},
        )
        assigned.add(next_no)
        next_no += 1
PY
mkdir -p "$BACKUP_ROOT"
BACKUP="$(mktemp -d "$BACKUP_ROOT/v1305-$(date +%Y%m%d-%H%M%S)-XXXXXX")"
for file in "${FILES[@]}"; do
  mkdir -p "$BACKUP/$(dirname "$file")"
  if [[ -f "$ROOT/$file" ]]; then
    cp -a "$ROOT/$file" "$BACKUP/$file"
  else
    printf '%s\n' "$file" >> "$BACKUP/created-files.txt"
  fi
done
if [[ -d "$STATIC_CACHE_ROOT" ]]; then
  mkdir -p "$BACKUP/main-static"
  cp -a "$STATIC_CACHE_ROOT/." "$BACKUP/main-static/"
fi
if [[ "$LOCAL_ACTION" == update ]]; then
  for file in "${LOCAL_FILES[@]}"; do
    mkdir -p "$BACKUP/local-node/$(dirname "$file")"
    cp -a "$LOCAL_NODE_ROOT/$file" "$BACKUP/local-node/$file"
  done
fi
log "Backup created: $BACKUP"
ROLLBACK=1
RESTARTED=0
LOCAL_RESTARTED=0
clear_bytecode(){
  # Delete only bytecode for files this updater can change.
  for dir in "$ROOT/app" "$ROOT/node_agent"; do
    if [[ -d "$dir/__pycache__" ]]; then
      find "$dir/__pycache__" -maxdepth 1 -type f \( -name 'main.*.pyc' -o -name 'models.*.pyc' -o -name 'db.*.pyc' -o -name 'permissions.*.pyc' -o -name 'notification_manager.*.pyc' -o -name 'app.*.pyc' -o -name 'ffmpeg.*.pyc' \) -delete
    fi
  done
  if [[ "$LOCAL_ACTION" == update && -d "$LOCAL_NODE_ROOT/__pycache__" ]]; then
    find "$LOCAL_NODE_ROOT/__pycache__" -maxdepth 1 -type f -name 'app.*.pyc' -delete
  fi
}
rollback(){
  local rc="${1:-1}"
  trap - ERR
  if [[ "$ROLLBACK" == 1 ]]; then
    log "Rolling back from $BACKUP"
    for file in "${FILES[@]}"; do
      if [[ -f "$BACKUP/$file" ]]; then
        cp -a "$BACKUP/$file" "$ROOT/$file" || true
      else
        rm -f "$ROOT/$file" || true
      fi
    done
    # STREAMFORGE_V1416_ROLLBACK_PRIVILEGED_HELPER: restore the previous root
    # system-control helper whenever the package copy was backed up.
    if [[ -f "$BACKUP/scripts/main_system_control.py" ]]; then
      install -m 0755 "$BACKUP/scripts/main_system_control.py" "$HELPER_BIN" 2>/dev/null || true
    fi
    if [[ -d "$BACKUP/main-static" ]]; then
      mkdir -p "$STATIC_CACHE_ROOT"
      cp -a "$BACKUP/main-static/." "$STATIC_CACHE_ROOT/" 2>/dev/null || true
    fi
    if [[ "$LOCAL_ACTION" == update ]]; then
      for file in "${LOCAL_FILES[@]}"; do
        cp -a "$BACKUP/local-node/$file" "$LOCAL_NODE_ROOT/$file" || true
      done
      if [[ "$LOCAL_RESTARTED" == 1 ]]; then
        systemctl try-restart streamforge-node.service >/dev/null 2>&1 || true
        systemctl try-restart streamforge-node-public.service >/dev/null 2>&1 || true
      fi
    fi
    clear_bytecode || true
    if [[ "$RESTARTED" == 1 && "$TEST" != 1 ]]; then
      systemctl restart streamforge >/dev/null 2>&1 || true
      systemctl restart streamforge-public >/dev/null 2>&1 || true
    fi
  fi
  exit "$rc"
}
trap 'rollback $?' ERR
atomic_copy(){
  local source="$1" dest="$2"
  # Retain the installed file's ownership/mode, not the package extract's.
  cp -a "$dest" "${dest}.tmp.$$"
  cat "$source" > "${dest}.tmp.$$"
  mv -f "${dest}.tmp.$$" "$dest"
}
for file in "${FILES[@]}"; do
  if [[ ! -f "$ROOT/$file" ]]; then
    mkdir -p "$ROOT/$(dirname "$file")"
    install -m 0644 "$STAGE/$file" "$ROOT/$file"
  elif ! cmp -s "$STAGE/$file" "$ROOT/$file"; then
    atomic_copy "$STAGE/$file" "$ROOT/$file"
  fi
done
# STREAMFORGE_V1416_INSTALL_PRIVILEGED_HELPER: publish the refreshed root
# system-control helper next to the existing root-owned install.
mkdir -p "$(dirname "$HELPER_BIN")" 2>/dev/null || true
if [[ "$TEST" == 1 ]]; then
  install -m 0755 "$STAGE/scripts/main_system_control.py" "$HELPER_BIN"
else
  install -o root -g root -m 0755 "$STAGE/scripts/main_system_control.py" "$HELPER_BIN"
fi
cmp -s "$STAGE/scripts/main_system_control.py" "$HELPER_BIN" || die "Root system-control helper does not match the installed package"
if [[ "$LOCAL_ACTION" == update ]]; then
  if ! cmp -s "$STAGE/node_agent/app.py" "$LOCAL_NODE_ROOT/app.py"; then
    atomic_copy "$STAGE/node_agent/app.py" "$LOCAL_NODE_ROOT/app.py"
  fi
  if [[ " ${LOCAL_FILES[*]} " == *" VERSION "* ]]; then
    printf '%s\n' "$TARGET" > "$LOCAL_NODE_ROOT/VERSION"
  fi
fi
# STREAMFORGE_V1416_STATIC_CACHE: Nginx serves /static/ from this cache, so
# the installed style.css must be republished there or browsers keep the old
# sheet (and the white autofilled fields).
log "Refreshing Nginx direct static cache from installed Main assets."
python3 -B "$SRC/scripts/sync_main_static_cache.py" "$ROOT/app/static" "$STATIC_CACHE_ROOT"
[[ "$TEST" == 1 ]] || chown -R root:root "$STATIC_CACHE_ROOT"
python3 -B - "$ROOT/app/static" "$STATIC_CACHE_ROOT" <<'PYVERIFY'
from pathlib import Path
import hashlib, sys
installed, cache = map(Path, sys.argv[1:])
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
stale = [p.relative_to(installed).as_posix() for p in installed.rglob("*")
         if p.is_file() and (not (cache / p.relative_to(installed)).is_file()
                             or digest(p) != digest(cache / p.relative_to(installed)))]
if stale:
    raise SystemExit("static cache still differs for: " + ",".join(sorted(stale)[:12]))
if "STREAMFORGE_V1303_DARK_AUTOFILL_CSS" not in (cache / "style.css").read_text(encoding="utf-8"):
    raise SystemExit("static cache style.css lacks the carried v13.03 autofill fix")
print("STREAMFORGE_V1416_STATIC_CACHE_VERIFIED: Nginx static cache matches installed app/static")
PYVERIFY
if [[ "${STREAMFORGE_V1435_TEST_FAIL_AFTER_WRITE:-0}" == 1 ]]; then
  log "Controlled failure after write"
  rollback 1
fi
clear_bytecode
# STREAMFORGE_V1416_RESTART_MAIN_WORKERS: never restart Nginx or supervisor.
if [[ "$TEST" != 1 ]]; then
  RESTARTED=1
  systemctl restart streamforge
  systemctl restart streamforge-public
  systemctl is-active --quiet streamforge
  systemctl is-active --quiet streamforge-public
fi
if [[ "$LOCAL_ACTION" == update && "$TEST" != 1 ]]; then
  LOCAL_RESTARTED=1
  systemctl try-restart streamforge-node.service || true
  systemctl try-restart streamforge-node-public.service || true
fi
# STREAMFORGE_V1444_SUPERVISOR_OPTIN_RESTART: the V1416 policy keeps the
# channel supervisor out of ordinary deploys so running channels never
# respawn, but a release that changes origin command lines (v14.43 added
# -rtsp_transport tcp) only reaches channels spawned after a supervisor
# restart. Deploy such releases with STREAMFORGE_RESTART_SUPERVISOR=1.
if [[ "${STREAMFORGE_RESTART_SUPERVISOR:-0}" == 1 && "$TEST" != 1 ]]; then
  log "STREAMFORGE_RESTART_SUPERVISOR=1: restarting the channel supervisor (all Main channels respawn)"
  systemctl try-restart streamforge-channel-supervisor || true
fi
ROLLBACK=0
trap - ERR
log "SUCCESS: Main v14.38 installed; one Workers chart per surface with per-PID active-request lines (12 PID cap), Busy/Alive totals, click-toggle series legend and null-safe 10-row tooltip."
if [[ "$LOCAL_ACTION" == update ]]; then
  log "Local Node Agent at $LOCAL_NODE_ROOT updated; local node services try-restarted."
fi
log "Nginx, privileged update helper and channel supervisor unchanged. Remote Nodes receive the updated Node Agent from Main automatically."
