## 14.45 - 2027-01-02

- **Node Updates page becomes phone-friendly** — below 700px the global table-to-card rule turned `.node-update-table` into label-less stacked rows (its `td`s carry no `data-label`), making the update list unusable on mobile. A re-assert block (`STREAMFORGE_NODE_UPDATE_MOBILE_V1445`) keeps it a single-swipe scroll table with a visible header — the same pattern Channels and log-table already use — and long node URLs ellipsize in place. Desktop unchanged.
- **Advanced panel opens full-width below the table on mobile** — the SSH-recovery grid moves into a full-width slot after the table (accordion: one panel at a time) and re-homes on resize/rotate via a `matchMedia` listener; bulk toolbar, polling and forms unchanged.
- `app/templates/node_updates.html` now ships in the updater `FILES` (the staged ship list never carried it; earlier releases copied the page inline) and the package gates on the marker. Node Agent blob unchanged (`691c81417a10925a099e9639c5b73a0b1a28a101`).

## 14.44 - 2027-01-01

- **Bitrate metric stops overreading bursty outputs** — FFmpeg prints progress only while it writes frames, so a bursty output (HLS consumer bursts) went silent between bursts and the rolling window held only burst timestamps: the panel displayed the burst-instantaneous rate (T Sports measured 144,043 kbps displayed vs 14,516 kbps true; 112,654 kbps reproduced during a 4-second idle). `StreamManager._read_progress` now records the last known output counter on a 1-second wall-clock cadence via a daemon sampler thread (`STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING`), so idle gaps enter the 12-second window and the panel shows the rolling average; metrics stay fresh during silent gaps and the sampler stops with the process (no stale writes into a recycled channel id).
- **Updater: opt-in channel-supervisor restart** — deploy with `STREAMFORGE_RESTART_SUPERVISOR=1` and the updater runs `try-restart streamforge-channel-supervisor`, so releases that change origin command lines (v14.43 `-rtsp_transport tcp`) reach spawned channels. The default keeps the V1416 zero-downtime policy: ordinary deploys never disturb running channels.
- `app/ffmpeg.py` now ships in the updater `FILES` (it had been absent since v12.82, when it last changed). Marker: `STREAMFORGE_V1444_PROGRESS_IDLE_SAMPLING` (`app/ffmpeg.py`). Node Agent blob unchanged (`691c81417a10925a099e9639c5b73a0b1a28a101`).

## 14.43 - 2027-01-01

- **RTSP sources stop corrupting in copy mode (T Sports pause-play fix)** — FFmpeg's default RTSP transport is UDP, and the Main → `192.168.8.6` path measurably drops packets: fresh 30-second reads produced **22 decode errors over UDP vs 0 over TCP** (750 frames both), while the copy-mode origin published the damaged H.264 straight into HLS. Player hardware decoders then crashed (`PIPELINE_ERROR_DECODE -12909`) and viewers saw T Sports pause and restart every ~9 seconds. `build_input_args()` now prepends `-rtsp_transport tcp` for `rtsp://` and `rtsps://` targets (per-source opt-out with the IPTV suffix `|transport=udp`; unknown values fall back to tcp). Non-RTSP argument building is byte-identical; encoder and ffprobe paths share the single choke point; copy mode unchanged.
- Marker: `STREAMFORGE_V1443_RTSP_TCP_INPUT_V1` (`app/input_options.py`). Updater `scripts/force_update_v1443.sh` gates on the new marker and ships `app/input_options.py` in `FILES`; Node Agent blob unchanged (`691c81417a10925a099e9639c5b73a0b1a28a101`).

## 14.42 - 2027-01-01

- **Client log page opens at activity-page speed** — v14.41 made the fold linear-ish but `_node_fold_playback_session_rows` still precomputed all five per-row session helpers (four regex passes + `json.loads`, ~397k regex calls) over the entire ~100k-row ring buffer on every Node-panel Client log load and every `/api/v1/logs` query, although only Client rows can ever be playback/candidate rows; the final sort needs only the event epoch for the non-Client bulk. Meta is now computed in full only for Client rows — non-Client rows keep `{'event': ...}` alone. Measured on a production-shaped ring (99,228 activity/system + 98 client): **1.15s → 0.16s** (~7×), characterization fixtures byte-identical; expected CNBOX Client log page ~2.5s → ~0.5–0.8s after deploy.
- Marker: `STREAMFORGE_NODE_CLIENT_LOG_FOLD_META_CLIENT_ONLY_V1442` (`node_agent/app.py`). Updater `scripts/force_update_v1442.sh` gates on the new marker and pins the Node Agent blob `691c81417a10925a099e9639c5b73a0b1a28a101` (accepting `7a69a5ff56f8c875b96371392086261c8e47c0ef` as the previous blob).

## 14.41 - 2026-12-31

- **Node Client log opens in a blink** — `_node_fold_playback_session_rows` ran on every Node-panel Client log load *and* every `/api/v1/logs` query (Main's remote-node log view) over the full ring buffer (`NODE_EVENT_LOG_MAX=100000`) with two quadratic steps: O(V²) full-dict `item not in playback_rows` equality and an O(P×V) binding scan that re-ran `json.loads` + three regexes per pair. Measured: 1k rows 1.1s, 5k 26.6s, 10k 108–141s — a busy node reached minutes, and Main's 8-second remote timeout expired with "Could not read node logs". The fold now uses a predicate split, a per-row meta precompute (kept in lockstep when `_duration_*` keys attach) and a per-user candidate bucket in visible order — **byte-identical output** (four characterization fixtures pin the previous behavior), ~940× faster at 10k rows (140.9s → 0.15s).
- Marker: `STREAMFORGE_NODE_CLIENT_LOG_FOLD_FAST_V1441` (`node_agent/app.py`). Updater `scripts/force_update_v1441.sh` gates on the new marker and pins the Node Agent blob `7a69a5ff56f8c875b96371392086261c8e47c0ef` (accepting `72ec6ec6b186bde4720de7b21863bfaac5c61d32` as the previous blob).

## 14.40 - 2026-12-29

- **Player fullscreen fixed in Firefox** — the fullscreen reset rules mixed `:fullscreen` with the WebKit-only `:-webkit-full-screen` in one selector list, and Firefox (which lacks that pseudo-class) drops the whole list: the fullscreen stage kept its 20px border-radius and the inline 68vh..82vh video box, so the video sat letterboxed with black bands on both the Main player page and the Node player while Chrome/Safari were fine. Each list is now split into independent `:fullscreen` and `:-webkit-full-screen` rules (`app/templates/player.html`, `node_agent/app.py`).
- **Carried from v14.39 (node overlay anchor fix)** — the Node dashboard's all-rows workers overlay anchored at the Workers *status* card (a sibling of the metrics section) instead of the chart article, so `closest()` returned null and the Node silently fell back to the capped canvas tooltip with `… +N more`; it now anchors at `[data-node-worker-history]`.
- Markers: `STREAMFORGE_MAIN_PLAYER_FULLSCREEN_SPLIT_V1440` (`app/templates/player.html`), `STREAMFORGE_NODE_PLAYER_FULLSCREEN_SPLIT_V1440` (`node_agent/app.py`). Updater `scripts/force_update_v1440.sh` gates on the new markers and pins the Node Agent blob `72ec6ec6b186bde4720de7b21863bfaac5c61d32` (accepting `8fc2e788c94f50293a2b0505da74ce3e05deb1f1` as the previous blob).

## 14.39 - 2026-12-29

- **Workers chart: a distinct colour for every PID** — each worker PID now gets its own deterministic golden-angle colour (`pidColor(pid) = hsl((pid*137.508)%360, 65%, 58%)`, a pure function of the PID) on the System metrics Workers chart (Main) and the Node Dashboard Workers chart, replacing the pool-based palette that repeated colours across pools.
- **No more 12-PID cap** — `buildPidSeries` keeps every PID seen in the span (uncapped), so the chart lines and the click-to-toggle legend show all workers (19+ in large pools) instead of the first 12.
- **Floating all-rows tooltip on the Workers chart** — hovering floats an HTML overlay (`_sfTip`, card-relative and clamped) over the Workers canvas listing the header, Total busy/alive and **every PID row at that sample with no `... +N more` cap**; it hides on mouseleave and on empty data, and follows the light/dark theme. The other five metric charts keep the existing capped canvas tooltip unchanged.
- **Carried from v14.38**: per-PID line gaps now pen-up at null values instead of dipping to the baseline (`a64bbe4`/`594a10d`).
- Data/backend unchanged: history rows schema, sampler, endpoints, span selector and retention untouched.
- Markers: `STREAMFORGE_MAIN_PID_COLORS_OVERLAY_V1439` (`app/static/dashboard.js`), `STREAMFORGE_NODE_PID_COLORS_OVERLAY_V1439` (`node_agent/app.py`). Updater `scripts/force_update_v1439.sh` gates on the new markers and pins the Node Agent blob `9c2fa21ce4561d992d336edc6c68f29bba930444` (accepting `dce1f1be9e4d841728376ed89b156946e9b5bd07` as the previous blob).

## 14.38 - 2026-12-28

- **Workers chart: one chart with per-PID lines** — the System metrics Workers chart (Main) and the Node Dashboard Workers chart now draw one active-request line per worker PID (12-PID cap, pool-based palette, gap when a worker dies/goes stale) next to the Busy/Alive totals over the existing span selector, with a click-to-toggle series legend (`data-worker-series-legend` / `data-node-worker-series-legend`).
- **Per-PID mini-grid removed, tooltip hardened** — the v14.37 mini-chart grid is gone (`data-worker-pid-grid` / `data-node-worker-pid-grid` removed); the shared chart tooltip is null-safe and capped at 10 rows.
- Data/backend unchanged: history keeps the v14.37 additive `"rows": [[pid, pool_index, active], ...]` field (`app/metrics_history.py`, `node_agent/app.py`); sampler, endpoints, span selector and retention unchanged.
- Markers: `STREAMFORGE_MAIN_WORKER_PID_LINES_V1438` (`app/static/dashboard.js`, `app/static/style.css`), `STREAMFORGE_NODE_WORKER_PID_LINES_V1438` (`node_agent/app.py`). Updater `scripts/force_update_v1438.sh` gates on the new markers and pins the Node Agent blob `0bf37380e24f75ff9bad19e1dc820dd8c49288f9` (accepting `7e792b53bb010540455b645ace78c0a0d5af04f9` as previous); contract tests `scripts/test_v1438_worker_lines_frontend.py`, `scripts/test_v1438_updater.py`, `scripts/verify_v1438_patch_roundtrip.py`.

## 14.37 - 2026-12-27

- **Workers UI pass**: styled thin scrollbar (6 px dark thumb, WebKit + Firefox) on the per-worker load tables, the same `Per-worker load` table added to the Node panel Workers card (rendered from the existing `status.json` workers list — no new request), the System metrics Workers chart moved full-width on Main and Node, and one active-request mini-chart per gunicorn PID (12-PID cap, last-sample survivors first, line gaps when a worker dies/goes stale, no drag-zoom — mini-charts always draw the selected span) below it.
- History rows gain an additive `"rows": [[pid, pool_index, active], ...]` field (`worker_history_row()` in `app/metrics_history.py`, mirrored byte-for-byte by `_node_worker_history_row()` in `node_agent/app.py`): presence = alive, stale workers omitted, `pool_index` indexes the row's sorted `pools`; old rows without `rows` render the "No per-worker data yet" empty state. Sampler/endpoint/span/retention unchanged (~300 B/row, ~13 MB/30 d accepted).
- Markers: `STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437` (`app/metrics_history.py`, `app/static/dashboard.js`), `STREAMFORGE_MAIN_WORKERS_TABLE_SCROLL_V1437` (`app/static/style.css`), `STREAMFORGE_NODE_WORKER_PID_CHARTS_V1437` + `STREAMFORGE_NODE_WORKERS_TABLE_V1437` (`node_agent/app.py`).
- Updater `scripts/force_update_v1437.sh` gates on the new markers, stages the changed files and pins the Node Agent blob `7e792b53bb010540455b645ace78c0a0d5af04f9`; contract tests `scripts/test_v1437_worker_history.py`, `scripts/test_v1437_node_worker_history.py`, `scripts/test_v1437_worker_pid_charts_frontend.py`, `scripts/test_v1437_updater.py`, `scripts/verify_v1437_patch_roundtrip.py`.

## 14.36 - 2026-12-26

- **Workers time-series graph on the System metrics page (Main) and Node Dashboard** (operator request: how worker load moves over time). Every Gunicorn pool now keeps a per-pool busy/alive history sampled on the existing `metrics_sample_interval_seconds` tick into `worker-history.jsonl` (retention `metrics_retention_days`, default 30 d), served by `GET /workers-history.json` (Main) and `GET /panel/workers-history.json` (Node). The chart sits below Channels in the System metrics grid (Main Overview on Node): per-pool **busy** (solid) + per-pool **alive** (dashed, transparent fill) lines, a **Total busy** line with an amber peak marker (`peak:true`, `peak N` label), Busy/Alive legend, over the existing 1h/6h/24h/3d/7d/30d span selector. Node panels with a too-old installed Main simply show `history unavailable`.
- Markers: `STREAMFORGE_MAIN_WORKER_HISTORY_V1436` (`app/metrics_history.py`, `app/main.py`), `STREAMFORGE_NODE_WORKER_HISTORY_V1436` + `STREAMFORGE_WORKER_GRAPH_V1436` (`node_agent/app.py`), `STREAMFORGE_WORKER_GRAPH_V1436` (`app/static/dashboard.js`, both JS blocks).
- CPU-safe by design: one append per sampler tick, bounded pruning, read-on-demand spans. Updater `scripts/force_update_v1436.sh` gates on the new markers, stages `app/metrics_history.py` and pins the Node Agent blob `c4e61e72406362d0d4c0a860604f34ae747c75f7`.
- New contract tests `scripts/test_v1436_worker_history.py`, `scripts/test_v1436_node_worker_history.py`, `scripts/test_v1436_worker_history_frontend.py` (RED → GREEN, pytest 32/26/53) plus `scripts/test_v1436_updater.py` and `scripts/verify_v1436_patch_roundtrip.py` staged-install and round-trip contracts.

## 14.35 - 2026-12-26

- **Workers card on the Main Overview and Node Dashboard** (operator request: how many workers are running on node/main and how many are busy — shown on the web at last). Every Gunicorn worker (Main control `:8800`, Main public `:8811`, Node control, Node public gateway `:8821`) now keeps its in-flight request count in memory — two lock-guarded integer ops per request, **zero shared writes** — and writes a ~100-byte heartbeat file every 2 s into a shared stats dir (`/var/lib/streamforge/worker-stats/`, `/var/lib/streamforge-node/worker-stats/`).
- Markers: `STREAMFORGE_MAIN_WORKER_STATS_V1435` (`app/worker_stats.py`), `STREAMFORGE_MAIN_WORKERS_CARD_V1435` + `STREAMFORGE_MAIN_WORKERS_RENDER_V1435` (Overview card with expandable per-worker active-request table), `STREAMFORGE_NODE_WORKER_STATS_V1435` / `STREAMFORGE_NODE_WORKERS_STATUS_V1435` / `STREAMFORGE_NODE_WORKERS_CARD_V1435` (`node_agent/app.py`). Classification: alive ≤10 s (busy = active > 0, idle = 0), stale 10-60 s shown separately, files ≥60 s cleaned up; "peak since restart" = max **concurrent** busy workers, sampled by the same 2 s background loop (recorded even with no dashboard open).
- CPU-safe by design: per-request cost is two integer ops; I/O is ≤1 tiny atomic write per worker per 2 s. Deploy gate: 10-min average CPU before vs after (operator-approved bar — ≤ +2 pp pass, sustained > +5 pp investigate/rollback).
- New contract tests `scripts/test_v1435_worker_stats.py` and `scripts/test_v1435_node_worker_stats.py` (RED → GREEN, py3.9); `scripts/test_v1435_updater.py` covers the staged install and `scripts/verify_v1435_patch_roundtrip.py` carries the earlier release contracts forward.
- Older nodes (14.33) simply omit `workers` from `/panel/status.json` → the card stays hidden; no breakage.
## 14.34 - 2026-12-24

- **Node display serial now reserves the ALLOWED local-channel block** (user request: "if I allow 10 local channels on the node, the main server's channel serial starts from 11"). The serial offset used the *actual* local row count, so CNBOX (allowance `local_channel_limit` = 10, only 8 local channels added) numbered Main channels from 9 — and every local channel added later renumbered all Main channels.
- Fix (marker `STREAMFORGE_NODE_ALLOWANCE_SERIAL_V1434` in `node_agent/app.py`): `_node_channel_display_ids` offsets Main rows by `max(actual local rows, local_channel_limit)` — CNBOX now shows Local 1-8, reserved slots 9-10, then T sports=11, Sports 2=12, Sports 3=13, A Sports=15; the serials never move when local channels are added or removed. `local_channel_limit` = 0 (creation disabled / independent mode) keeps the historic actual-count behaviour, so no gap appears there.
- Every surface numbers from that one source — admin channel tables, Web Player order, M3U and Xtream stay mutually consistent (the v14.33 guarantee); sort order is unchanged (local rows first, then Main in Channel No. order).
- New contract test `scripts/test_v1434_node_allowance_serial.py` (RED → GREEN against a stubbed `manager`); `scripts/test_v1434_updater.py` covers the staged install and `scripts/verify_v1434_patch_roundtrip.py` carries the v14.33 local/main order and earlier contracts forward.
- Node Agent blob changes again: `d580c582a885feedcd2100eebe17c867f0257e10` → `9b9adc19d613b9264ac08b0e81cd871c2a7a8cea`; the v14.33 local/main order fix, v14.32 expiry input size fix, v14.31 wall-clock shortcut fix, v14.29 day-aware uptime refresh and earlier fixes are carried unchanged.

## 14.33 - 2026-12-24

- **Node player channel serials interleaved after adding a local channel** (user report on CNBOX: "channel serial 1-8 … node-র ১ নম্বর চ্যানেলের পর main server-এর ১ নম্বর চ্যানেল"). Live-verified on `cnbox.tv`: the "All" list read `Local 1, T sports (Main 1), Local 2, Sports 2, Local 3, Sports 3, Local 4, A Sports (Main 5), Local 5 …`.
- Root cause: both catalogs number from 1 inside the same category — Node-local rows carry Channel No. 1..N while the Main "Local" category carries Channel No. 1, 2, 3, 5 — and the Web Player/M3U/Xtream catalogue sorted by the raw Channel No. with a name tiebreak, so the two catalogs interleaved and the list order disagreed with the displayed serials (local 1..N, Main = Channel No. + N).
- Fix (marker `STREAMFORGE_NODE_LOCAL_MAIN_ORDER_V1433` in `node_agent/app.py`): `_webplayer_channel_sort_key` orders each category by the collision-free Node display number — local rows first in their local order, then Main rows in their Main Channel No. order, runtime-less snapshot rows last. Web Player, M3U and Xtream all build from `_effective_user_channels`, so one change fixes every viewer surface; main-only catalogues are unchanged (display number = Channel No.).
- New contract test `scripts/test_v1433_node_local_main_order.py` (RED → GREEN, CNBOX ground truth incl. the A Sports-before-Local-5 tiebreak); `scripts/test_v1433_updater.py` covers the staged install and `scripts/verify_v1433_patch_roundtrip.py` carries the v14.32 expiry size and earlier contracts forward.
- Node Agent blob changes for the first time since v14.29: `de0daba501c17bf476d09f42a2fac73f269d513e` → `d580c582a885feedcd2100eebe17c867f0257e10`; the v14.32 expiry input size fix, v14.31 wall-clock shortcut fix, v14.29 day-aware uptime refresh, v14.28 non-blocking audio probe and earlier fixes are carried unchanged.

## 14.32 - 2026-12-21

- **iPhone: the expiry box still looked bigger than the fields beside it** (user screenshot). The v14.30 anti-zoom rule pinned `Node subscription expiry` (and the User expiry / Backup time inputs) at `font-size:16px` while every sibling input renders at 11px — measured in WebKit at a 390px iPhone viewport: expiry 16px vs sibling 11px, same 40px height — so the text, and with it the box, looked oversized. iOS also draws the value inside its internal `::-webkit-datetime-edit`, which kept its own alignment.
- Fix (marker `STREAMFORGE_EXPIRY_INPUT_SIZE_V1432` in `app/templates/node_form.html`, `user_form.html`, `backups.html`): drop the font override so these fields inherit exactly the same cascade as their siblings, keep the phone padding + left align, and left-align/font-inherit the value on `::-webkit-datetime-edit`. Re-measured in WebKit at the iPhone viewport: expiry now 11px = sibling 11px, left-aligned, same 40px height. Trade-off: tapping the field on iOS now zooms like every other input in the panel.
- New contract test `scripts/test_v1432_expiry_input_size_fix.py` (RED → GREEN); `scripts/test_v1432_updater.py` covers the staged install and `scripts/verify_v1432_patch_roundtrip.py` carries the v14.31 timezone and earlier contracts forward.
- Node Agent unchanged: blob stays `de0daba501c17bf476d09f42a2fac73f269d513e`; the v14.31 expiry shortcut wall-clock fix, v14.29 day-aware uptime refresh, v14.28 non-blocking audio probe, v14.27 AAC transcode and H preview fixes, and earlier fixes are carried unchanged.

## 14.31 - 2026-12-21

- Node edit form **expiry +1/+2 month shortcuts lost 6 hours on every click.** Live-reproduced on the running server: `2026-12-18T06:00` +1 month produced `2027-01-18T00:00` instead of `2027-01-18T06:00`, and `+2 months` did the same; a browser outside Bangladesh shifted by its own offset (New York: `11:00`), and `Jan 31 + 1 month` overflowed to `Mar 3`.
- Root cause: the shortcut parsed the `datetime-local` value with `new Date(base + ':00')` (browser-local) and wrote it back with `Date#toISOString()` (UTC), converting the wall-clock Bangladesh time by the browser's offset on every click; `Date#setMonth()` also overflows month-end dates.
- Fix (marker `STREAMFORGE_EXPIRY_TZ_DRIFT_V1431` in `app/templates/node_form.html`): `+N months` now does wall-clock arithmetic directly on the field string — month/year rollover and month-end clamping via `Date.UTC` — with no Date→UTC round-trip, so the output is identical in every browser timezone.
- New contract test `scripts/test_v1431_expiry_tz_fix.py` extracts the shipped IIFE from `node_form.html` and runs it under `node` in `Asia/Dhaka` and `America/New_York` (RED → GREEN); `scripts/test_v1431_updater.py` covers the staged install and `scripts/verify_v1431_patch_roundtrip.py` carries the v14.30 phone-compact and v14.29 uptime-days contracts forward.
- Node Agent unchanged: blob stays `de0daba501c17bf476d09f42a2fac73f269d513e`; the v14.30 phone-compact CSS, v14.29 day-aware uptime refresh, v14.28 non-blocking audio probe, v14.27 AAC transcode and H preview fixes, and earlier fixes are carried unchanged.

## 14.30 - 2026-12-20

- **Phone layout: expiry and option boxes looked oversized.** On the Node edit form the **Node subscription expiry** datetime input rendered centered with iOS's native picker styling (and an auto-zoom font on tap), while the **Hide Panel & Web Player URLs** / **Independent Node mode** option cards kept the desktop-only `min-height:126px` vertical centering in the single-column phone layout (live-measured 126px next to 89px number cards). The identical v2300 check-card pattern also sits on **Auto install** (`node_install.html`), the **Expiry (UTC)** input on the User edit form and both Backup schedule time inputs had no phone styling at all, and the GeoIP/ASN check rows kept a fixed `72px` height with `white-space:nowrap` (overflow risk on narrow phones).
- Fix (markers `STREAMFORGE_NODE_EXPIRY_MOBILE_COMPACT_V2900`, `STREAMFORGE_NODE_OPTION_CHECK_MOBILE_COMPACT_V2900`, `STREAMFORGE_USER_EXPIRY_MOBILE_COMPACT_V2900`, `STREAMFORGE_BACKUP_TIME_MOBILE_COMPACT_V2900`, `STREAMFORGE_GEOIP_CHECK_MOBILE_COMPACT_V2900`): every rule lives inside a mobile media query — date/time inputs are left-aligned at 16px (no iOS auto-zoom), option-check cards drop to content height and top-align below 900px (live-measured 126px → 42px), GeoIP check rows drop the fixed height and wrap (72px → 40px). Desktop and Android Chrome layouts are unchanged — field heights were already uniform at 40px via the global `input{height:40px!important}` rule.
- `app/templates/node_install.html` now ships in the updater `FILES` (it was missing, so the install-form fix would never have deployed).
- New contract test `scripts/test_v1430_mobile_compact_fixes.py` asserts all five markers sit inside mobile media queries, the desktop v2300 rules stay intact and no dead `height:` override returns; `scripts/test_v1430_updater.py` covers the staged install and `scripts/verify_v1430_patch_roundtrip.py` carries the v14.29 uptime-days contract forward.
- Node Agent unchanged: blob stays `de0daba501c17bf476d09f42a2fac73f269d513e`; all earlier blobs remain accepted across the updater chain. The v14.29 day-aware uptime refresh, v14.28 non-blocking audio probe, v14.27 AAC transcode and H preview fixes, and earlier fixes are carried unchanged.

## 14.29 - 2026-12-19

- Node panel **Channels** page: **uptime showed only hours** — a channel up ~90 hours displayed `90h 7m` with no day part, while the server-rendered first paint and the Dashboard correctly showed `3d 18h 7m`. Root cause: the Channels-page 3s status poll formats `[data-channel-uptime]` with its own inline IIFE that divides only to hours (`let h=Math.floor(m/60); return h+'h ...'`) and overwrites the day-aware server value on its first tick.
- Fix (marker `STREAMFORGE_NODE_CHANNEL_UPTIME_DAYS_V1429` in `node_agent/app.py`): the refresh IIFE is now day-aware — at ≥24h it renders `Xd Yh Zm`, and the sub-day formats (`45s`, `59m 30s`, `2h 5m`) are unchanged.
- New contract test `scripts/test_v1429_node_channel_uptime_days.py` extracts the shipped IIFE from `node_agent/app.py` and executes it with `node` against fixture uptimes (RED → GREEN).
- Node Agent blob changes to `de0daba501c17bf476d09f42a2fac73f269d513e`; the v14.28 blob `962166b491fb0b81e2575fa7a49c1f00a11573bc`, the v14.27 blob `4d46b014f843d969ec0e51569da2a47aea8f182e` and all previous blobs remain accepted across the updater chain. The v14.28 non-blocking audio probe, the v14.27 AAC transcode and H preview panel-navigation fixes, the v14.25 supervisor Speed/FPS data fix, the v14.24 full-width visible metrics table, the v14.23 Dashboard CONTROLS 196px column, the v14.22 Dashboard H-button min-width, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.28 - 2026-12-15

- Node panel **Channels** page: **Speed** stayed blank (`-`) for some locally-owned HLS channels while their FPS showed, because the FFmpeg metadata probe runs inline in the list renderer and stops at the process list's first entry once an earlier channel's probe (network audio-codec read) blocks for seconds — later channels only got the stderr FPS fallback, never a Speed value. Live check on `internet.c3box.tv` after v14.27: 3 of 10 channels showed Speed `-` with FPS present, and all affected channels were still serving playback (HLS segment counters advancing) — the values were missing, not the streams.
- Fix (markers `STREAMFORGE_NODE_AUDIO_PROBE_BACKGROUND_V1428` in `node_agent/app.py` and `STREAMFORGE_NODE_READINESS_WINDOW_V1428` in `scripts/install_node_agent.sh`): the per-channel audio-codec probe now runs through a short-timeout background warmer (network reads bounded to 2s, result cached for the stream lifetime) so the list renderer never waits on it; and the Node installer readiness window grows from 40 to 90 attempts (~90s) so a slow first start on a loaded node is not rolled back as a failed update.
- New contract test `scripts/test_v1428_node_audio_probe_nonblocking.py` asserts the background warmer wiring, the 2s timeout bound, the warm-cache fast path and the installer readiness window (RED → GREEN).
- Node Agent blob changes to `8146669df86d812f9455b42b3f014d29c4b86297`; the v14.27 blob `4d46b014f843d969ec0e51569da2a47aea8f182e` and all previous blobs remain accepted across the updater chain. The v14.27 AAC transcode fix, the v14.26 H preview panel-navigation fix, the v14.25 supervisor Speed/FPS data fix, the v14.24 full-width visible metrics table, the v14.23 Dashboard CONTROLS 196px column, the v14.22 Dashboard H-button min-width, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.27 - 2026-12-15

- Node HLS relays now transcode non-AAC audio (MP3/AC3/E-AC3) to 128k AAC instead of copying it, so Chrome HLS playback has sound on channels whose source audio Chrome MSE cannot decode; AAC sources keep the zero-cost copy path (`STREAMFORGE_NODE_HLS_AUDIO_AAC_TRANSCODE_V1427`).

## 14.26 - 2026-12-15

- Node panel **Channels** page: clicking a channel's **H** (preview) button opened the preview in a new tab as intended, but the visit poisoned the panel's saved-route cookie (`streamforge_node_panel_route` became `/panel/channels/<key>/play`), so the next reload or Back navigation landed on the bare player page instead of returning to the Channels list. Live check on `internet.c3box.tv` confirmed: a single H click rewrote the cookie from the Channels route to the play route.
- Fix (marker `STREAMFORGE_NODE_CHANNEL_PLAY_NOT_PANEL_NAV` in `node_agent/app.py`): the panel navigation script's link patcher now skips `/panel/channels/.../play` links entirely — they stay plain external links that open in a new tab, never enter the panel route history and never touch the saved-route cookie. Ordinary panel links (including Back/forward restoration) are unchanged.
- New contract test `scripts/test_node_h_play_not_panel_nav.py` asserts the play-route guard and marker in the shipped navigation script and that ordinary panel links are still rewritten (RED → GREEN).
- Node Agent blob changes to `091cde4454e1f735b41e9466ec891c32b82ceb0f`; every previous blob remains accepted across the updater chain. The v14.25 supervisor Speed/FPS data fix, the v14.24 full-width visible metrics table, the v14.23 Dashboard CONTROLS 196px column, the v14.22 Dashboard H-button min-width, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.25 - 2026-12-15

- Node panel **Channels** page: **Speed** stayed blank (`-`) for supervisor-owned (and adopted) channels even after the v14.24 visibility fix, because FFmpeg runtime metadata (`speed`/`fps`/`bitrate`) was only ever polled for node-local (panel-spawned) processes. Live check on `internet.c3box.tv` confirmed: supervisor channels showed Speed `-` and FPS `-` while node-local channels showed real values.
- Fix (marker `STREAMFORGE_NODE_SUPERVISOR_SPEED_FPS_V1425` in `node_agent/app.py`): supervisor-owned and adopted FFmpeg processes now probe runtime metadata on the same 2-second cadence as local processes — Speed from the FFmpeg progress `speed` field when present, otherwise derived from the HLS media clock (`output_ts_offset`/`out_time_ms`) against wall-clock elapsed time (with a ±10% sanity guard); FPS falls back to the stderr `tbr` value when the progress `fps` field is missing. All probe errors stay swallowed and never interrupt playback or reporting; the displayed speed factor and FPS stay within the same sanity caps as before.
- New contract test `scripts/test_v1425_node_supervisor_speed_fps.py`: spawns a real FFmpeg (an HLS output carrying no `speed=` field in its stderr progress) and asserts the runtime-metadata helper returns a finite Speed, an FPS ≥ 59 and a positive Video bitrate (RED → GREEN).
- Node Agent blob changes to `e3c70e30627238365576c8de06414aa67812fc7b`; every previous blob remains accepted across the updater chain. The v14.24 full-width visible metrics table, the v14.23 Dashboard CONTROLS 196px column, the v14.22 Dashboard H-button min-width, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.24 - 2026-12-15

- Node panel **Channels** page at laptop widths (901–1500px viewport): the **Stream info, Video, Audio, Speed and FPS** columns were not shown at all — a running channel displayed no resolution, codec bitrates, processing speed or FPS. Root cause: the laptop media queries deliberately hid those five secondary columns — zero-size cells with hidden children (v14.20), collapsed colgroup tracks (`visibility:collapse; width:0`), the table squeezed to `min-width:0` and the wrapper's horizontal overflow disabled — to keep the page from widening.
- Fix: those hiding rules are removed (marker `STREAMFORGE_NODE_CHANNEL_METRICS_VISIBLE_V1424` in `node_agent/app.py`). The complete **1428px** table now renders at every width and scrolls **inside** its wrapper (`overflow-x:auto`), so the page itself never widens and every metric column stays visible on laptop screens. The v14.20 hidden-cell and v14.21 compact-actions layouts are superseded by this fix; their tests now SKIP explicitly when the v14.24 marker is present.
- New contract test `scripts/test_v1424_node_channel_metrics_visible.py` asserts that no laptop rule hides the metric cells or their content, no metric colgroup track collapses, the table never shrinks to `min-width:0`, the wrapper never disables horizontal scrolling, and the base 1428px layout and row markup stay intact (RED → GREEN).
- Node Agent blob changes to `72b7fe913bb2b022307efc41513daef389cd719e`; the v14.23 blob `e24c1db974e5db47eae5d03bd1f2831446ca06a7` and all previous blobs remain accepted across the updater chain. The v14.23 Dashboard CONTROLS 196px column, the v14.22 Dashboard H-button min-width, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.23 - 2026-12-14

- Main **Dashboard** CONTROLS column: the cell was **140px** wide with 10px side padding = **120px of content**, but the widest row (Stop + Restart + H + Info) is **4 × 38px buttons + 3 × 8px gaps = 176px** — a **56px overflow**. v14.22's `min-width:38px` correctly stopped the buttons squishing (the H button no longer collapses to 12px), so instead the buttons now push past the cell: the last **(i)** button hangs **22px beyond the table edge** and the cell looks cut off. The column width `.dash-col-controls` is now **196px** (176px content + 20px cell padding), so all four buttons sit fully inside the cell with no overflow at any viewport width.
- New marker `STREAMFORGE_DASHBOARD_CONTROLS_CELL_FIT_V1423` in `app/static/style.css`, with a matching package guard in the staged updater (a package that lost the fix refuses to install) and a republish assertion for the Nginx static cache (a stale cached sheet would keep the overflowing cell in browsers).
- New contract test `scripts/test_v1423_dashboard_controls_width.py` asserts the marker, the exact 196px column width, the carried v14.22 `min-width:38px` fix, the 168px actions-container minimum, and that the column width sits on the base rule rather than only inside a media query that never matches at desktop widths (RED 2 → GREEN).
- No change to Main runtime, the database, Nginx, permissions or the Node Agent: `node_agent/app.py` is untouched, so the Node Agent blob stays `e24c1db974e5db47eae5d03bd1f2831446ca06a7` across the v14.04–v14.23 updater chain, with the previous blobs still accepted. The v14.22 Dashboard H-button min-width, the v14.21 Node main-actions column width, the v14.20 hidden-cell column shift, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.22 - 2026-12-14

- Main **Dashboard** channel table: the **H** button (HLS output link) in the CONTROLS column collapsed to a measured **12.32px** wide while R and S kept their 38px. The cell (`.dashboard-controls-cell`) is 140px with 10px side padding = 120px of content, but `.dashboard-channel-actions` declares `min-width:128px`, so the container overflows the cell by 8px. The three icon buttons are flex children with `flex:0 1 auto` and no `min-width`, and only `.channel-info-button.icon-only` carried `min-width:38px` — so the browser shrank the unguarded `.channel-icon-button` rules to fit, and the H button (narrowest glyph) absorbed every pixel of the shortfall. Both base `.channel-icon-button` rules now carry **`min-width:38px`**, so no button can shrink below 38px at any container width. Verified in-browser: H/R/S all measure 38px.
- New marker `STREAMFORGE_DASHBOARD_H_BUTTON_MIN_WIDTH_V1422` in `app/static/style.css`, with a matching package guard in the staged updater (a package that lost the fix now refuses to install instead of "succeeding" with the button still squished) and a republish assertion for the Nginx static cache.
- New contract test `scripts/test_v1422_dashboard_actions_width.py` asserts the marker, the `min-width:38px` on both base rules (and that it sits outside any media query) and the 168px actions-container minimum (RED 2 → GREEN).
- No change to Main runtime, the database, Nginx, permissions or the Node Agent: `node_agent/app.py` is untouched, so the Node Agent blob stays `e24c1db974e5db47eae5d03bd1f2831446ca06a7` across the v14.04–v14.22 updater chain, with the previous blobs still accepted. The v14.21 Node main-actions column width, the v14.20 hidden-cell column shift, the v14.19 local channel limit persistence, the v14.18 playlist-user toggle and the v14.17 Certbot stdout-only installer gate are carried unchanged.

## 14.21 - 2026-12-14

- Node panel **Channels** table: at laptop widths (901-1500px) the two trailing main-action buttons (**Info** + **Log**) squished to ~18×19px and spilled over the neighbouring divider instead of sitting as two 38×38 squares. `col.node-col-more` was only 7.5% wide (~57px at the 901px minimum, ~47px of content after padding) while the buttons are fixed 38px each with a 7px gap — 83px of content — and the flex container had no minimum-size protection, so they shrank and overflowed. The track is now **13% with 6px side padding** (≥95px content box at 901px) and the buttons carry `flex:0 0 38px;min-width:38px` so they can never shrink; the freed width comes from Channel/Server/Online (20% / 17.5% / 8%) with Status slightly wider (22.5%) to keep its runtime text overflow ≤5px at the 901px minimum (baseline was 13px). Verified in-browser at 901-1920px: 38×38 at every width, zero divider overflow.
- Node Agent blob repointed to `24f52fade396a652eea545dce6663a0fb7081b7c` across the v14.04-v14.21 updater chain, with the previous blob kept in every allow-list.
- New contract test `scripts/test_v1421_node_main_actions_width.py` asserts the 13% track, the 6px cell padding and the fixed 38px button rules (RED 4 → GREEN 6/6).

## 14.20 - 2026-12-14

- Node panel **Channels** table: at laptop widths (901-1500px) the table ended with an **empty, header-less strip** and the per-row actions button (⋮) floated inside it, cut off from the Controls column by a stray divider. The secondary cells (Stream info / Video / Audio / Speed / FPS) were hidden with `display:none`, which removes the cell from the row entirely: every later cell shifted one column left, so the trailing actions cell landed in the collapsed 0px `node-col-stream` track while `col.node-col-more` (5%) kept its width with no cell in it. Those cells now stay in the row as **zero-sized table-cells with only their content hidden**, so each row keeps exactly one cell per column and the actions cell keeps its own track. The header row and the colgroup collapse unchanged.
- README fix: the download URL tag and the fresh-install `scripts/install.sh` path were still pinned to `v14.17` while the zip name bumped every release, so the documented `curl` command 404'd since v14.18; both now follow the current tag.
- Node Agent blob repointed to `0be4ed0c41d93a256dd0921cbecdfaf8a206066e` across the v14.04-v14.20 updater chain, with the previous blob kept in every allow-list.
- New contract test `scripts/test_v1420_node_channel_column_shift.py` renders the Channels page and asserts the hidden cells stay in their row, the actions cell keeps its column and the colgroup tracks still collapse (RED 4 → GREEN 9/9).
## 14.19 - 2026-12-14

- Node panel: setting the **Node-local channel limit** on Main now actually unlocks **Add local channel** on the Node. The allowance was published by Main and received by `/api/v1/mode/sync`, but that sync runs in the channel-supervisor process while the panel is rendered by the control worker — which learns panel state only by re-reading `panel.json`, a file the sync never wrote. The serving process therefore kept limit 0 forever, so `can_add` stayed false and the button never appeared however the limit was set (and `enforce_local_channel_capacity()` refused creation with "disabled by the Main Panel" even if it had).
- `sync_mode` now merges the owned field into `panel.json` (new `patch_panel_file()`, atomic rename under the same lock `save_users()` holds while it rewrites that file), and the panel process recovers it through the `load_users()` call it already performs after the supervisor RPC and at startup. The value also survives a Node restart now, which it previously did not.
- Independent Node mode was unaffected (it is persisted through `panel-users.json`), which is why the symptom appeared only for the numeric allowance.
- New contract test `scripts/test_v1419_node_local_channel_limit.py` drives `sync_mode`, the cross-process reload and the rendered page: persistence, recovery, the button, the allowance text, the capacity check, plus guards for the "creation disabled" state, Independent mode and the `channels.create` gate.
- Node Agent blob repointed to `fde06e42f8bf47043e8acb53f9b3666c9e3a7f50` across the v14.04-v14.19 updater chain, with the previous blob kept in every allow-list.

## 14.18 - 2026-12-14

- Node panel: playlist users can now be enabled and disabled. The Playlist users page always *displayed* Enabled/Disabled in the Access column but offered no control, and the Edit form shipped with `enabled_html = ""` while its POST never wrote `current.enabled` — so a user switched off at creation could never be switched back on. The Actions column now carries a one-click Enable/Disable button (`stream_users.edit` only) and the Edit form carries the Enabled checkbox again, both persisting the same flag.
- Disabling cuts live playback immediately: the user's viewer sessions and connection reservations are dropped the same way a credential change drops them, so an already-running stream stops instead of merely refusing the next login.
- Main-synchronized users stay read-only on a Shared Node (the toggle answers 409, exactly like Edit), and a missing `stream_users.edit` permission answers 403.
- New contract test `scripts/test_v1418_node_playlist_user_toggle.py` exercises the real routes through the FastAPI app: checkbox binding, list action, session cut, read-only guard and permission gate.
- Node Agent blob repointed to `c9f27922f14f5e0825ad5c4cd340eeacc39cdd77` across the v14.04-v14.18 updater chain, with the previous blob kept in every allow-list.

## 14.17 - 2026-12-12

- Fixed the Node remote-update failure seen on v14.16 (`Unexpected StreamForge Certbot version: ... certbot 5.7.0`, followed by a rollback): both live installers captured `certbot --version 2>&1` and exact-matched the merged string, so `CryptographyDeprecationWarning` lines emitted by cryptography 51.x on stderr failed the version gate even though Certbot 5.7.0 was correctly installed. The gate now compares stdout only (stderr is kept for the failure diagnostic) and the Certbot venv pins `cryptography>=43,<47` the same way `requirements.txt` does, so 51.x can never enter the venv again.
- Closed the deployment gap that would have kept this fix from ever reaching a server: no updater before this one shipped `scripts/install_node_agent.sh` or `scripts/install.sh`, yet the SSH Node installer payload is read from the installed `/opt/streamforge` tree — the fix only existed in fresh installs. Both installers now join the updater's FILES/NEW_FILES lists (created if an old partial tree lacks them), with package guards asserting the shipped copies carry the stdout-only gate and the cryptography pin; rollback restores the previous installers byte-for-byte.
- New contract test `scripts/verify_certbot_version_check_v1417.py` runs both installers' `ensure_streamforge_certbot()` against a Certbot that writes deprecation warnings to stderr and the version line to stdout, and fails if the comparison ever merges stderr again.

## 14.16 - 2026-12-11

- Main watch player and Node watch player now use a custom control bar instead of the native video controls: ▶/⏸, mute, a metallic volume slider, and right-aligned Picture-in-Picture + fullscreen buttons. No seek track, time label or buffered/loading indicator anywhere — a visible rail reads as a loading bar. The channel-log preview player keeps native controls (recording review still needs backward seek).
- No seeking: there is no seek UI, `←`/`→` are swallowed silently (neither key moves playback), and any scrub — drag, click, the browser's own PiP timeline or programmatic — snaps back to the locked position with no toast. The v14.15 window-start join is preserved: `window.__sfBarLock` marks the player's own seek so it is never snapped back.
- PiP is feature-detected (`document.pictureInPictureEnabled`); fullscreen falls back to `webkitEnterFullscreen()` on iOS Safari, and a failed request shows the "⛶ Fullscreen চালু করা গেল না" toast instead of failing silently.
- Volume starts at 30 % when nothing is saved and remembers level + mute across reloads and channel changes (`streamforge.volume` / `streamforge.muted` in `localStorage`). Values are saved only from user handlers, so the autoplay-muted fallback can no longer overwrite a saved preference.
- The bar auto-hides 5 s after the last pointer/tap interaction while playing, and stays visible while paused or ended (also covers blocked autoplay — ▶ is then the way to start).

## 14.15 - 2026-12-11

- Fixed the window-start join for real: on the very first playlist load hls.js reports `fragments[0].start == 0` (parser-relative, and 0 **is** the window start), so the v14.13/v14.14 `firstStart > 0.5` guard always skipped the retarget and viewers were dropped at the live edge (skipping the whole 40-50s window — the user's exact complaint). The Web Player now retargets unconditionally and seeks to the actual buffered start once the first segment lands (Main watch player, Node watch player, Node channel-log preview). Verified live A/B: control loaded fragments `[50, 60, …]` (live edge), fixed loads `[0, 10, 20, …]` (window start).

## 14.14 - 2026-12-10

- Fixed the v14.13 window-start join: hls.js only seeks to a start position when the playhead is behind it, and the seconds-sync config already parked the playhead at the live edge — so the retarget silently never applied. The player now also seeks explicitly to the first fragment position, so playback really begins at the oldest available content (verified live: join latency equals the window length instead of ~1s).

## 14.13 - 2026-12-10

- Web Player (Main and Node) now begins playback at the oldest available content of the playlist window instead of the live edge: whatever the channel's join time is (1 minute or 10 seconds), the viewer starts from the beginning of the loaded stream and nothing is skipped. Applies to the Node and Main watch players and the Node channel-log preview player.

## 14.12 - 2026-12-10

- Web Player (Main and Node) joins at the live edge using seconds-based sync (`liveSyncDuration`: 1s, stable fallback 2s) instead of a whole segment behind (`liveSyncDurationCount`). A channel that takes a minute to load now starts at the live edge once loaded, regardless of segment length — join time still includes the newest fragment download (long segments take longer to fetch), but post-join delay is ~1-2s.

## 14.11 - 2026-12-10

- Web Player (Main and Node) no longer force-seeks to the live edge when latency exceeds a segment budget. Copy-mode long-GOP sources produce long segments; the hard `liveMaxLatencyDurationCount` cap made playback suddenly jump forward. Playback now keeps a constant edge delay with gentle playback-rate catch-up (`maxLiveSyncPlaybackRate`), so channels no longer skip ahead mid-view.

## 14.10 - 2026-12-06

- Channel stream logs now show the input the event actually happened on in the Source column (Main and Node). Failover rows show the source-2 endpoint, started rows show the input FFmpeg launched with, and failback rows show input 1 — instead of every row always showing input 1's address.

## 14.09 - 2026-12-03

- Node viewer playlists (Xtream get_live_streams `num` and both M3U `tvg-chno` outputs) now carry the Node display number — local channels 1..N and Main channels Channel No. + N — matching the Node panel instead of the raw Main Channel No. A Node-local #1 and a Main Channel No. 1 no longer both appear as channel 1 in player apps.

## 14.08 - 2026-12-03

- Channel editor form fixes: the "Return automatically to input 1" checkbox renders as a small square with the standard tick mark again (the compact-row field sizing no longer stretches it into a tall pill), and Name, Channel No. and Slug share one row on desktop widths (Main and Node).
- Removed the leftover "Custom playlist hierarchy" note from the playlist form.

## 14.07 - 2026-12-03

- Restored the playlist create page route (`GET /playlists/new`) that was accidentally dropped while removing the channel-order options — clicking "Create playlist" returned 405 Method Not Allowed on v14.05/v14.06.

## 14.06 - 2026-12-03

- Fixed template shipping: `users.html` and `playlist_form.html` were missing from the updater package list, so the "Edit order" removal and playlist form cleanup never installed on servers. Both now ship.
- Hardened the update checker timeouts (list 12s, Atom 6s, tag 6s) so the worst case stays under the 30s worker limit even when GitHub is slow.

## 14.05 - 2026-12-03

- Removed every remaining channel-order option from the Main panel and Node panel: the playlist "Edit order"/"Edit hierarchy" pages, the category and user order panels, and the Node order page are gone. Ordering is fully global via Channel No.

## 14.04 - 2026-12-03

- Viewer-facing playlist numbers now match the operator's Channel No.: Xtream `num` and M3U `tvg-chno` carry it on Main and Node, so Android apps that switch channels by number land on the right channel.

## 14.03 - 2026-12-03

- Fixed an Internal Server Error on the Main Updates page: the new Atom fallback probed saved versions with dict-style access on a list of strings (TypeError). Hardened with a regression contract.

## 14.02 - 2026-12-02

- The Main update checker now falls back to the GitHub releases Atom feed (and the per-tag API) when the releases list endpoint lags behind a just-published release, so a new release is never hidden from the panel by GitHub-side list lag.

## 14.01 - 2026-12-02

- Added a global, editable Channel No. — one number per channel that is the same everywhere (playlists, Web Player, user panel and Node). Node-local channels keep their own 1..N sequence, with Main numbers offset by the local count.
- The playlist / user / category drag editors are now read-only views of the global order.
- Fixed the Node Web Player manager viewer-info checkboxes so the brand-asset-remove toggles keep their native size.

## 14.00 - 2026-11-18

- Removed the extra visible border from the expanded sidebar bottom buttons (Theme / Change password / Sign out). Full-width sizing from v13.99 is kept.

## 13.99 - 2026-11-18

- Expanded Main sidebar: the Theme toggle now spans the full sidebar width, matching the size and border of Change password / Sign out.

## 13.98 - 2026-11-18

- Fixed the v13.97 sidebar theme button styling: the old stronger selector was overriding the shared box, so the Theme toggle now truly matches Change password / Sign out in both themes.

## 13.97 - 2026-11-18

- Expanded Main sidebar: the Theme toggle and the Change password / Sign out buttons now share the same box, height and typography.

## 13.96 - 2026-11-18

- Hide the collapsed sidebar scrollbar so it no longer consumes width and shifts icons off-center on browsers with native scrollbars. Wheel/touch scrolling is unchanged.

## 13.95 - 2026-11-18

- Collapsed sidebar icons stay centered on browsers with native scrollbars: reserve a stable gutter on both edges so the scrollbar no longer shifts the nav icons, toggle and bottom actions off-center.

## 13.94 - 2026-11-18

- Added a small 5px gap between the last collapsed sidebar icon and the bottom actions (user-approved after a 0px / 5px demo).

## 13.93 - 2026-11-18

- Removed the remaining 112px gap between the collapsed sidebar icons and the bottom actions (a legacy footer-centering rule still reserved that padding). The actions now follow the last icon immediately.

## 13.92 - 2026-11-18

- Removed the collapsed sidebar scroll runway and its 40px visible gap below the icons. On tall screens this also removes the extra scroll range that let Settings be brought to the top.

## 13.91 - 2026-11-18

- Fixed the collapsed Main sidebar: the theme / change-password / sign-out actions no longer sit in the middle of the icon list with Settings and other links below them; they now follow every nav link.

## 13.90 - 2026-11-18

- Removed the visible "Show" label above the Node channels page-size dropdown; the select keeps its aria-label for accessibility.

## 13.89 - 2026-11-18

- Node channels toolbar tidied: the page title and Add channel button share one row, search/status/Show/count sit inline on the next, and bulk actions are right-aligned. Less vertical space before the channel table.

## 13.88 - 2026-11-18

- Hotfix for v13.87: the active link number is now read from `channel.active_input_index` in the template. v13.87 referenced a JSON-only context key that was absent on the HTML render path, causing an Internal Server Error on the Channels page.

## 13.87 - 2026-11-18

- The Channels table now shows which input link is active next to the local server name (Main Server #1 for primary, #2 for backup after failover). The number updates live from the JSON status response and survives bulk node re-assignment.

## 13.86 - 2026-11-17

- The collapsed-sidebar scroll runway is reduced from 120px to 40px: minimal blank space under the icons, while Settings still moves upward when scrolling the rail.

## 13.85 - 2026-11-17

- The collapsed-sidebar scroll runway is reduced from 360px to 120px: Settings still moves upward when scrolling the rail, but there is no large empty gap under the icons.

## 13.84 - 2026-11-17

- Scrolling the collapsed sidebar now brings every icon upward, including Settings: on tall screens the original spacing left no scroll range. An invisible 360px runway after the bottom actions gives the rail scroll room. Layout, spacing and icon sizes are unchanged.

## 13.83 - 2026-11-17

- Reverted the v13.82 compact collapsed-sidebar spacing: the rail returns to the original icon spacing while keeping the v13.81 whole-sidebar scrolling fix.

## 13.82 - 2026-11-17

- The collapsed desktop sidebar rail is compact: each icon now uses 34px instead of 48px, the brand/toggle and bottom actions are shorter, so all 15 icons plus theme/account/signout fit at the top of a normal viewport. The sidebar still scrolls on very short screens.

## 13.81 - 2026-11-17

- The collapsed sidebar icon rail scrolls properly: an older Firefox fix made only #main-navigation scrollable with `overflow:auto!important`, so the tall icon list could not be brought back to the top. The whole collapsed sidebar is now the scroll container and the nav is in normal flow, making every icon and the bottom actions reachable.

## 13.80 - 2026-11-17

- The user chip stays beside the page heading at all widths: with large text or browser zoom the long subtitle stretched the flex item across the bar and flex-wrap pushed the chip to a second line. The topbar now uses a two-column grid on phones — the text column shrinks and wraps, the chip stays at the right.

## 13.79 - 2026-11-17

- The topbar no longer overflows the screen edges on phones: the older mobile block set horizontal padding to 0 while shrinking main-content to 10px, so the -14px negative margin pushed the heading, subtitle and name chip 4px outside both sides. The negative margin now matches the content padding at each breakpoint (14px <=760px, 10px <=480px) and horizontal padding is restored.

## 13.78 - 2026-11-17

- The Providers page now renders real centered cards on phones (<=700px): every value keeps its label and the full URL shows on one line instead of a squeezed ~63px column that broke URLs every 3-4 characters. Root cause: the table is not inside `section.panel`, so the global card pattern never matched it; the page now carries its own scoped card view.

## 13.77 - 2026-11-17

- The topbar is responsive on phones: the heading and name chip wrap instead of colliding, the heading shrinks and the subtitle wraps inside an auto-height bar.

## 13.76 - 2026-11-17

- Fixed the Providers card view properly: v13.75 accidentally shipped the old flex override that dropped the td labels and squeezed the columns; the kept global label+value card pattern is now centered (single-column grid, centered labels and values).

## 13.75 - 2026-11-17

- Centered the Providers Alt-running column HEADER (the values were centered but their header th had missed the pv-center class, making the column look right-shifted).

## 13.74 - 2026-11-17

- Hotfix: the v13.62 route insertion dropped the tail of the panel-user save handler, so POST /admin-users/{id}/edit returned JSON null and the browser replaced the page with a JSON viewer — saving panel users looked broken. The redirect tail is restored.

## 13.73 - 2026-11-17

- The Providers card view (narrow screens) now centers its labels and values — the global table-as-cards rule left-aligned them.

## 13.72 - 2026-11-17

- Every Panel page is now served with `Cache-Control: no-store` — after an update the browser always fetches the fresh layout instead of showing a stale cached copy.

## 13.71 - 2026-11-17

- Fixed the Providers page losing its route on reload: the panel navigation runtime did not know the /providers prefix, so a browser reload dispatched home. /providers is now a known panel navigation route, and the Alt running column is centered like every other column.

## 13.70 - 2026-11-17

- Providers table cells are center-aligned; the action buttons group centers under its column.

## 13.69 - 2026-11-17

- Providers page column renames (Total, Pri, Running, Alt, Running) and the provider edit page grid titles now have proper padding and a separator border.

## 13.68 - 2026-11-17

- Providers page count columns extended: Total (unique channels using the provider anywhere), Pri running (live on the primary input) and Alt running (live after failing over to the provider's backup URL, tracked by the encoder active input index) alongside the primary and backup totals.

## 13.67 - 2026-11-17

- New Providers page: operators add upstream providers (name, URLs/hostnames, notes, active flag) and the page counts, per provider, how many channels use it as primary input (with a running subset) and how many keep it as a backup input; the edit page lists the matching channels split into Primary and Backup columns. Channels match providers by hostname of their input/backup URLs. New permission group Providers (view/create/edit/delete).

## 13.66 - 2026-11-17

- The Panel topbar is now a real header bar on every page: full-bleed panel background from the sidebar edge, bottom border and soft shadow, in both themes — no more floating heading text.

## 13.65 - 2026-11-17

- Fixed the Admin Users row borders properly: the global `.actions` class made the Actions `<td>` itself `display:flex`, which broke the table-cell layout and snapped the row lines. The cell is a table cell again with the buttons in an inner one-line flex row; the table (1300px) scrolls horizontally instead of overflowing its borders.

## 13.64 - 2026-11-17

- Fixed the Admin Users table layout: the Actions cell is a nowrap flex container, so the new Force password change button pushed it past the table border and broke the row separator lines. The buttons now wrap inside the row.

## 13.63 - 2026-11-17

- Hotfix: v13.62 used `PANEL_PASSWORD_MIN_LENGTH` inside the new `password_min_length()` helper without importing it, so every Panel page render raised NameError and returned HTTP 500 (health/version kept working). The import is restored; the v13.62 password policy options and forced password change work unchanged.

## 13.62 - 2026-11-17

- Password policy options: Settings gains a "Minimum password length" dropdown (12 recommended / 10 / 8 / 6) enforced on Panel users, viewer (Xtream) passwords and every Remote Node panel (previously the viewer passwords had no minimum); the Admin Users page gains a per-user "Force password change" button and badge — a forced user (and anyone whose password an operator sets) must set a new password at next login on Main and every Node panel.

## 13.61 - 2026-11-17

- Closed the last permission-audit gap: the Node Channels page HLS preview ("H") button now requires `channels.playback` like the dashboard and the Main panel, so a role without "Open direct HTTP playback" no longer sees it.

## 13.60 - 2026-11-17

- Full Node panel permission audit: replaced three legacy permission strings (`logs.manage`, `stream_users.kill`, `categories.manage`) that never matched any Main role except Super-Admin, so error clearing, session kill and Node-local category management now work for every role with the matching Main permission; channel Info now requires `channels.info` and the HLS preview requires `channels.playback` like the Main panel.

## 13.59 - 2026-11-17

- Fixed "Main Panel HTTP 403: Access denied" on the Node panel when changing a shared channel's HLS segment with the Edit channels permission: Main's browser IP/ASN panel whitelist rejected the Node's own address because the `/api/v1/node-channel-hls-segment/` endpoint was missing from the machine-to-machine policy bypass; it is now exempt like the other Node-token control endpoints.

## 13.58 - 2026-11-17

- Moved the panel Dark/Light switch into the button row on both panels (Node sidebar footer, Main sidebar button row; phones keep a compact topbar glyph switch), taught the paint scripts to keep labelled buttons' labels, and grouped the Node Web Player LIVE pill with the switch.

## 13.57 - 2026-11-17

- Fixed the remaining Node light-theme gaps on the Settings page (TLS CNAME rows and saved-credential cards kept dark boxes), the sidebar label/hover/active states, playlist-user mobile borders, and moved the Web Player watch-screen Dark/Light switch inline next to the live status pill where it is actually visible.

## 13.56 - 2026-11-17

- Fixed the light-theme dropdown option lists staying dark on Main and Node: the light select rules used the impossible `:root[data-theme="light"] html body ...` selector (dead since v13.48) and lost the specificity fight against the dark rule's `:not(#streamforge-dropdown-never)` id. Rules now match and win.

## 13.55 - 2026-11-17

- Fixed the Node Web Player channel-open regression from v13.53: the watch-device-CSS helper sat between the `/web-player/watch/{channel_key}` route decorator and `node_web_player_watch`, so every channel click returned the CSS text instead of the player page. A source-level route-wiring guard now refuses any package whose route decorators are not bound to handlers.

## 13.54 - 2026-11-17

- Fixed the Main Web Player watch screen failing to play on fresh releases: self-hosted HLS.js was loaded from the `{{ prefix }}`-prefixed `/123/static/...` URL that Nginx silently drops behind playlist aliases, so the cache-busted request died every version and playback fell back to a (often unreachable) CDN. It now loads from the Nginx `/static/` cache at host root with the CDN fallbacks unchanged.
- Fixed the light theme dropdown option lists staying dark on Main and Node: light themes now force `color-scheme:light` on selects and recolour the options.

## 13.53 - 2026-11-17

- Audited the Node Agent's Dark/Light theme and fixed every finding: the late light-theme overrides moved from the Categories-only stylesheet into the global Node panel CSS, and the light checkbox tick stays a dark centred mark instead of being painted near-white.
- The Node panel login page, the Main-disconnected page, the public Web Player login/home/watch screens and the subscription-expired page now run the shared device-theme bootstrap in `<head>`, show a Dark/Light toggle and carry scoped light CSS; the saved choice follows the device/browser, dark stays the default.

## 13.52 - 2026-11-17

- Fixed the Main Web Player watch screen staying dark forever: `app/templates/player.html` now reads `localStorage["streamforge.theme"]` in `<head>`, shows the same Dark/Light toggle as the home screen, and loads a scoped light-theme block. Dark remains the default and the saved choice follows the device/browser across reloads.
- Extended `scripts/verify_template_syntax.py` to render `player.html` in both the saved-appearance and default branches and to assert the watch-screen theme bootstrap, light block and toggle; the v13.52 updater and release workflow therefore refuse a watch screen that lost its theme again.

## 13.51 - 2026-11-17

- Hotfixed the Main Web Player 500 error: `app/templates/web_player.html` carried a stray `{% endif %}` from the v13.48 theme move, so Jinja rejected the template and every Playlist/Web Player alias (for example `/123`) returned "Internal Server Error" while the panel itself stayed healthy.
- Added `scripts/verify_template_syntax.py`, which parses every HTML template and renders the Web Player signed-out and signed-in; the release workflow and the v13.51 updater now refuse to ship or install a package whose templates do not compile.

## 13.50 - 2026-11-17

- Moved the device-local Dark/Light switch inside the signed-in name card (name + role + switch); phones hide the name text but keep the switch.
- Fixed the light theme checkmark: a checked box keeps the teal fill and a dark centred tick instead of being painted white and looking empty.

## 13.49 - 2026-11-17

- Completed the device-local light theme by tokenising every neutral surface, border and text colour in `app/static/style.css` and the page-level `<style>` blocks (`--sf-bg-*`, `--sf-bd-*`, `--sf-fg-*`), so all panels, tables, dialogs, forms and login fields flip together. Dark theme computed colours are unchanged.

## 13.48 - 2026-11-16

- Completed the device-local light theme: a late, fully scoped `theme-light.css`, theme-aware Main dashboard charts, Node hardcoded-colour overrides, Main login toggle and a working Web Player toggle on both login and header.

## 13.47 - 2026-11-16

- Fixed light-mode dashboard chart cards and canvas colors so titles, legends, axes, and graph lines remain readable.

## 13.46 - 2026-11-16

- Fixed light-theme CSS in Main Node Updates tables, toolbars, cards, buttons, and checkboxes.

## 13.45 - 2026-11-16

- Fixed theme toggle placement in Main and Node panels and added the toggle to both Web Player login and logged-in screens.

## 13.44 - 2026-11-16

- Added device-local Dark/Light theme toggles across Main Server, Node Server, and Web Player with browser persistence.

## 13.43 - 2026-11-16

- Anchored Main and Node checkbox marks at the exact center of their boxes using a shared centered transform.

## 13.42 - 2026-11-16

- Unified Main and Node checkbox tick geometry using a font-independent CSS shape.

## 13.41 - 2026-11-16

- Restored Main Server checkbox alignment and kept the optical checkmark adjustment isolated to Node.

## 13.40 - 2026-11-16

- Optically centered the checkbox `✓` mark by moving it 1px upward in Main and Node panels.

## 13.39 - 2026-11-16

- Main Updates Check again now forces a fresh GitHub release check instead of reusing the five-minute cache.

## 13.38 - 2026-11-16

- Centered the checkbox `✓` mark in Main and Node panels so it sits correctly inside the green checked box.

## 13.37 - 2026-11-16

- Applied unified dark checkbox styling globally across Main and Node panels, including forms, category/permission selectors, assignments, and bulk controls.

## 13.36 - 2026-11-16

- Unified Main Server and Node channel table checkbox styling with dark unchecked controls and centered accent checkmarks.

## 13.35 - 2026-11-16

- Matched the Node channel table to Main Server behavior: clickable sortable headers with arrow indicators and dark themed selection checkboxes.

## 13.34 - 2026-11-16

- Fixed the shared-channel HLS override timeout/deadlock and added Node channel list sorting by Main order, name, ID, status, or HLS segment.

## 13.33 - 2026-11-16

- Added Node-panel HLS segment overrides for Main-synced channels, persisted per Node/channel on Main with `Keep current` and `Use Main default` controls.

## 13.32 - 2026-11-11

- Phone layout: capped numeric inputs (failback interval, bitrates, fps, resolution, HLS segment, program) and the Categories picker now fill the stacked single column instead of staying shrunk at 220px/260px beside full-width controls.

## 13.31 - 2026-11-11

- Widened the dead-input interval column ceiling (220px to 260px) so its help button sits beside the "Dead-input recovery interval (minutes)" caption on one line instead of dropping below it; the <=1080px layout now guarantees 240px for the same column.

## 13.30 - 2026-11-11

- Capped the closed Categories picker at 260px so it no longer stretches across the remaining identity-row space.

## 13.29 - 2026-11-11

- Kept the Categories picker on the first identity row beside the checkbox and interval fields.
- Widened the last Audio & output column so "HLS segment seconds" no longer breaks across lines, and made encoding-grid label rows grow with wrapped captions.

## 13.28 - 2026-11-11

- Fixed standalone help initialization so section captions without labels mount their ⓘ buttons beside the heading instead of leaving lone icons on separate rows.

## 13.27 - 2026-11-11

- Added explicit section-caption anchors for standalone help buttons so Stream links, Remote output URLs and Encoding nodes keep their ⓘ beside the heading.

## 13.26 - 2026-11-11

- Fixed standalone help-button mounting beside section captions, including Remote output URLs, Encoding nodes and Logo URL; buttons no longer drop to separate rows.

## 13.25 - 2026-11-11

- Fixed the final channel-editor grid override that stretched the failback checkbox; the box is now compact and the primary interval title gets a wider column for its ⓘ button.

## 13.24 - 2026-11-11

- Fixed compact channel-editor label rows to grow for wrapped titles, keeping the ⓘ button and input separated.

## 13.23 - 2026-11-11

- Made the channel failback checkbox compact instead of stretching across the row; wrapped help-button placement remains beside the completed title.

## 13.22 - 2026-11-11

- Corrected wrapped help-title layout so the ⓘ button stays beside the completed caption line rather than dropping below it.

## 13.21 - 2026-11-11

- Access-denied logs now distinguish failed username attempts from unauthenticated policy blocks without logging secrets. Wrapped panel help captions keep their ⓘ button below the complete title instead of overlapping the second line or input border.

## 13.20 - 2026-11-10

- Fixed stale public Node/WebPlayer workers retaining the old Node subscription expiry. WebPlayer expiry pages and channel enforcement now refresh the shared Main-owned expiry snapshot on every decision, so renewed Nodes recover without stale Expired pages and actually expired Nodes cannot remain playable through an old worker.

## 13.19 - 2026-11-10

- Node Agent supervisor startup is now single-owner and stale Unix socket/PID coordination is recovered safely. Expiry-renewal restore intents retry after supervisor readiness and remain pending when a source is genuinely unavailable. Remote Nodes can receive the fix through the existing Main API update flow.

## 13.18 - 2026-11-09

- Turned every inline panel help text into a small ⓘ button next to its caption: hover or focus opens a white bubble with a downward pointer above the button (flipping below near the top edge, clamped to the viewport), click/tap pins it until clicked again, an outside press or Escape closes it, and moving into the bubble keeps it open. The original help elements keep their identity so dynamic texts keep updating, value badges such as "Effective now" stay inline, and hidden sections get their button when revealed. Main-only release; Remote Nodes do not need an update.

## 13.17 - 2026-11-07

- Stopped scheduled Main updates from failing on GitHub's anonymous API quota: one tag-scoped metadata request per sequential minor update, optional STREAMFORGE_GITHUB_TOKEN auth, a 5-minute web feed cache with stale fallback and rate-limit messages that explain the reset and token option. The privileged system-control helper is refreshed by the updater. Node Agent bytes unchanged.

## 13.16 - 2026-11-07

- Fixed Node WebPlayer playback failure for duplicate stream ids: media URLs use the unique channel key, grant aliasing is first-claim and resolution prefers exact key matches. One channel of a duplicated stream no longer fails with 403 "Playback path mismatch" while every other path keeps working.

## 13.15 - 2026-11-05

- Removed collapsed footer alignment from the browser-dependent navigation scrollbar geometry. The two footer controls now use a fixed 56px box at x=9.5 inside the bordered 76px sidebar, matching the upper navigation center at x=37.5 on every desktop scrollbar model.

## 13.14 - 2026-11-05

- Shifted only the collapsed footer controls onto the navigation icon center line. Simplified Playlist User notification labels and removed helper copy. Moved timezone from Notification Center to Settings as a worker-loaded global system timezone, preserving the previous notification timezone as fallback.

## 13.13 - 2026-11-05

- Centered collapsed-sidebar footer controls against the full 76px sidebar. Added a prominent independently saved server timezone panel, modal delivery-message viewing, immediate matching Main Update processing state, and grouped Playlist User Email/SMS notification controls.

## 13.12 - 2026-11-05

- Put all Node owner controls in one large-screen row, render saved templates in Test SMS, add targeted expiry-variable tests and optically align collapsed footer glyphs.

## 13.11 - 2026-11-05

- Fixed the updater version gate so installed v13.09 servers can update successfully. Aligned collapsed-sidebar account/logout icons on wide screens.

## 13.10 - 2026-11-05

- Applied the configured server time zone to notification `{expiry_date}` values.

## 13.09 - 2026-11-05

- Added View message to sent/failed delivery history, including subject/body and SMS bodies. Added configurable server default time zone. Forced Node owner information into one line.

## 13.08 - 2026-11-05

- Fixed manual campaign rendering for `expiry_date` and `days_remaining`, including whitespace-tolerant brace syntax. Forced Node owner information into one line.

## 13.07 - 2026-11-05

- Repackaged the complete Notification Center template and verified the `{expiry_date}` / `{days_remaining}` fixes and compact Node owner row in the release archive.

## 13.06 - 2026-11-05

- Fixed `{expiry_date}` and `{days_remaining}` rendering, including double-brace syntax. Compacted Node owner information into one responsive line.

## 13.05 - 2026-11-05

- Added separate short SMS templates for Stream Users and Node Server owners; SMS no longer reuses long email bodies.

## 13.04 - 2026-11-05

- Added Maestro SMS API integration to Notification Center with encrypted API-key storage, sender ID, text/Unicode mode and a test SMS action.
- Added mobile numbers and SMS notification toggles for Stream Users and Node Server owners; automatic SMS expiry reminders use the existing queued delivery and retry worker.
- New bounded updater `scripts/force_update_v1304.sh`; both VERSION files bumped to 13.04. Node Agent runtime bytes are unchanged.

## 13.03 - 2026-11-04

- Kept browser-autofilled form fields on the dark theme: the Notification Center's *Test recipient*, SMTP credentials, *From email* and other autofilled inputs no longer flash a light background that clashed with the panel (global `:-webkit-autofill` override in `app/static/style.css`).
- The updater now republishes the Nginx direct static cache (`/var/cache/streamforge/main-static`) and verifies it byte for byte, so the fixed stylesheet reaches browsers immediately.
- New bounded updater `scripts/force_update_v1303.sh`; both VERSION files bumped to 13.03. Node Agent runtime bytes are unchanged and Remote Nodes do not require an update.

## 13.02 - 2026-11-04

- Added the **Notification Center** (`Notifications` in the sidebar): SMTP delivery settings with an encrypted stored password, a test-email control, separate Stream User and Node Server expiry templates, manual campaigns and a persistent delivery history with retry/resend.
- Added contact fields to both recipient types — Stream Users (`contact_email`, notifications toggle) and Node Servers (`contact_name`, `contact_email`, notifications toggle) — plus an additive, idempotent schema migration and indexes for both tables.
- Automatic expiry reminders for Stream Users **and** Node Server owners at configurable day offsets (default 30/14/7/3/1 plus the expiry day), deduplicated per recipient/expiry/event so restarts never double-send; renewing or changing an expiry cancels queued reminders for the old date.
- Queued, persisted delivery with up to three attempts and back-off, error capture per message, manual retry/resend, and campaign status roll-up. New permissions `notifications.view`, `notifications.send`, `notifications.manage` (Super Admin wildcard included).
- No email is sent until SMTP is configured and delivery is explicitly enabled; the automatic-reminder switch is independent of the master delivery switch. SMTP passwords are encrypted at rest and never rendered back to the browser.
- Hardened the Main Updates confirmation dialog so remote release data is no longer interpolated into an inline JavaScript string.
- New bounded updater `scripts/force_update_v1302.sh`; both VERSION files bumped to 13.02. Node Agent runtime bytes are unchanged and Remote Nodes do not require an update.

## 13.01 - 2026-11-04

- Made **Main Updates** fully responsive across wide desktop, laptop, tablet, phone and extra-small phone widths with dedicated 1100px, 760px, 700px, 430px and 350px breakpoints.
- Tablet layouts now use balanced two-column summary/security cards, phones switch to one column, and extra-small phones simplify card icons and arrange update-job steps in a readable 2×2 grid.
- Added robust wrapping and minimum-width guards for long request IDs, SHA256 details, release names, alerts and action labels; the page is centered at wide widths and prevents horizontal overflow.
- New bounded updater `scripts/force_update_v1301.sh`; both VERSION files bumped to 13.01. Update security and Node Agent runtime bytes are unchanged.

## 13.00 - 2026-11-04

- Redesigned **Main Updates** with a polished release overview, clearer installed/latest/update state cards, verified GitHub release details, security-verification cards, and a structured update-job progress display.
- Fixed the previous mobile CSS issues: alerts now use the shared theme components, controls no longer create oversized header gaps, cards use compact responsive spacing, and release details/actions no longer crowd or clip at narrow widths.
- All page-specific rules are scoped under the Main Updates interface; the authenticated update route, confirmation, SHA256 security model, job refresh and privileged helper are unchanged.
- New bounded updater `scripts/force_update_v1300.sh`; both VERSION files bumped to 13.00. Node Agent runtime bytes are unchanged and Remote Nodes do not require an update.

## 12.99 - 2026-11-04

- Added **Main Updates** to the authenticated web panel. It checks the official `Santuctg/streamforge` GitHub Releases feed, shows installed/latest versions, and queues an update from the browser.
- Added the `main_system.update` permission. The web process never executes root commands: the existing root-owned Main system helper independently re-fetches official release metadata, requires the exact release asset name/URL and GitHub SHA256 digest, downloads with a size limit, verifies SHA256/ZIP integrity, and runs pending official releases sequentially through `streamforge-update`.
- Update progress/result is shown on the page and refreshes while scheduled/downloading/installing. GitHub checks are briefly cached to avoid API-rate exhaustion.
- New updater `scripts/force_update_v1299.sh` installs the privileged verifier and updated sandboxed systemd service. Both VERSION files bumped to 12.99; Node Agent payload is unchanged.

## 12.98 - 2026-11-03

- Fixed Node subscription renewal auto-resume: the saved desired-running set is no longer cleared before channels start. Start failures and channels not yet loaded remain persisted and are retried on the enforcement loop; restore entries are removed only after a start is accepted.
- New updater `scripts/force_update_v1298.sh`; both VERSION files bumped to 12.98. Remote Nodes must be updated from Node Updates for this Node Agent fix.

## 12.97 - 2026-11-03

- Main dashboard Nodes card now says **All nodes online** when no Nodes are offline and **All nodes active** when none are expired. Nonzero offline/expired counts remain aligned left/right; zero Nodes show neither status label.
- New updater `scripts/force_update_v1297.sh`; both VERSION files bumped to 12.97. Node Agent behavior is unchanged.

## 12.96 - 2026-11-03

- Node Web Player expired page now uses the requested copy, shows `Expired: <Bangladesh date/time> · EXPIRED`, and displays the Node logo beneath the notice when configured.
- Main dashboard Node status labels now sit on one row: offline count on the left, expired count on the right. Each label is hidden when its count is zero.
- New updater `scripts/force_update_v1296.sh`; both VERSION files bumped to 12.96.

## 12.95 - 2026-11-03

- Main dashboard Nodes card now shows the total number only (e.g. `9`), followed by the number of offline Nodes and the number of expired Nodes.
- Offline is derived from total minus online; expired is counted separately using Bangladesh wall time.
- New updater `scripts/force_update_v1295.sh`; both VERSION files bumped to 12.95. Node Agent behavior is unchanged.

## 12.94 - 2026-11-03

- When a Node subscription expires, its Web Player root now shows a dedicated **Subscription Expired** page instead of login/player content; it explains that payment and subscription renewal restore access automatically.
- Main Server dashboard now displays the number of expired Nodes in the Nodes card, calculated using Bangladesh wall time.
- New updater `scripts/force_update_v1294.sh` includes the dashboard and Node Web Player changes; both VERSION files bumped to 12.94. Remote Nodes must be updated from Node Updates for their Web Player expiry screen.

## 12.93 - 2026-11-03

- Expired Node expiry date/time is now strongly red on both the Main Nodes page and the Node dashboard.
- Centered the Node dashboard payment notice and changed its heading/body to the requested wording: “💰 Payment Pending” and “The subscription has expired, so all channels are stopped until the payment is made. Once it is paid, everything resumes automatically.”
- New updater `scripts/force_update_v1293.sh` stages the Nodes template and Node Agent; both VERSION files bumped to 12.93. Remote Nodes must be updated from Node Updates for the dashboard notice.

## 12.92 - 2026-11-03

- Node expiry edit now allows intentional backdating (removed the browser `min` restriction); past values remain marked expired and keep the service lock enforced.
- Replaced the raw expired-service warning on the Node dashboard with a styled, payment-focused notice explaining that channels are off pending payment and will resume automatically after Main extends the subscription. Added visible spacing between the notice and dashboard cards.
- New updater `scripts/force_update_v1292.sh` stages the Main node form and Node Agent; both VERSION files bumped to 12.92. Remote Nodes must be updated from Node Updates for the notice change.

## 12.91 - 2026-11-03

- **Fixed the node expiry timezone semantics**: the expiry time typed on the Main form is now treated as **Bangladesh wall time everywhere**. Previously a naive entry (the form's default) was read as UTC, so `12:12 PM` displayed as `6:12 PM` on the Node dashboard and enforcement fired 6 hours off (marker `STREAMFORGE_NODE_EXPIRY_BD_WALL_TIME_V1291`).
- The Node Agent now interprets **naive heartbeat values as Asia/Dhaka (+06:00) local time** in both the dashboard card and the expiry lock decision; explicit UTC-offset values remain epoch-accurate. Main's Nodes-list "Expires" badge compares BD wall time and is labelled `(BD)`; the Node form help text states BD time.
- Existing expiry entries saved before v12.91 were stored under the UTC interpretation — **set the date again** once updated.
- New updater `scripts/force_update_v1291.sh` (repoints `scripts/update.sh`); Node Agent bundle changed — **Remote Nodes must be updated from Node Updates** for the fix.
- Both VERSION files bumped to 12.91.

## 12.90 - 2026-11-03

- Node subscription expiry is now **enforced**: once the date passes, the Node's control worker stops every desired-running channel (`desired_running=False` persisted + FFmpeg killed) and refuses new starts until Main extends or clears the expiry — then the pre-lock channels resume automatically (marker `STREAMFORGE_NODE_EXPIRY_SERVICE_LOCK_V1290`).
- Expiry card on the Node dashboard now shows **Bangladesh time (UTC+6) in 12-hour format** (`02 Dec 2026 01:40 AM`) instead of UTC; a red banner appears while the service lock is active.
- Enforcement runs on a 30-second loop (env-tunable `STREAMFORGE_NODE_EXPIRY_ENFORCEMENT_INTERVAL_SECONDS`), on every heartbeat that changes the expiry, and across Node restarts (restore set persisted in node operations settings). Corrupt/invalid expiry values never lock the service. Public playback workers never enforce; the `start()` guard engages before the supervisor-delegation branch so panel/API starts cannot bypass the lock.
- New updater `scripts/force_update_v1290.sh` (repoints `scripts/update.sh`); Node Agent bundle changed again — **Remote Nodes must be updated from Node Updates** to gain enforcement.
- Both VERSION files bumped to 12.90.

## 12.89 - 2026-11-03

- Node subscription expiry date is now shown on the **Node's own dashboard** (`/panel`) as a "Subscription expires" card — red with an EXPIRED marker past the date, green "Unlimited" when no expiry is set.
- Main sends `node_expires_at` in the Node heartbeat response; the Node Agent persists it and renders the card (marker `STREAMFORGE_NODE_EXPIRY_HEARTBEAT_V1289`).
- New updater `scripts/force_update_v1289.sh` (repoints `scripts/update.sh`); updates the bundled Node Agent payload and, when present, a local Node Agent at `/opt/streamforge-node`.
- **Remote Nodes must be updated from Node Updates** to display the expiry card on their dashboards (the Node Agent payload changed for the first time since v12.83).
- Both VERSION files bumped to 12.89.

## 12.88 - 2026-11-03

- Removed node expiry from Main Panel dashboard (`/`) — expiry date now shows only on Node pages (`/nodes/{id}`) as requested.
- Both VERSION files bumped to 12.88. Remote Node runtime payload unchanged — Remote Nodes need no update for v12.88.

## 12.87 - 2026-11-03

- Node expiry date shown on Main Panel dashboard (`/`) with expired node count and color-coded status.
- Both VERSION files bumped to 12.87. Remote Node runtime payload unchanged — Remote Nodes need no update for v12.87.

## 12.86 - 2026-11-03

- Node expiry date now shown on Nodes dashboard (`/nodes`) card with 'Expired' badge for past-due nodes and 'Unlimited' for nodes without expiry.
- Fixed `force_update_v1285.sh` to stage updated templates from package source (`$SRC`) instead of installed root (`$ROOT`), so expiry date field appears correctly after update.
- Fixed `scripts/update.sh` to point to `force_update_v1286.sh` (was incorrectly pointing to v12.85 updater).
- Fixed naive/aware datetime comparison for the SQLite `expires_at` value on the Nodes dashboard (`datetime.utcnow()` instead of timezone-aware `now`).
- Both VERSION files bumped to 12.86. Remote Node runtime payload unchanged — Remote Nodes need no update for v12.86.

## 12.85 - 2026-11-03

- Added Node subscription expiry date (`expires_at`) to Remote Nodes. Playback/channel access is blocked after expiry until the date is extended or cleared (unlimited). Leave empty for no expiry.
- Node form (`/nodes/new`, `/nodes/{id}/edit`) gains an expiry date-time picker with shortcut buttons: `+1 month`, `+2 months`, `Unlimited (∞)`.
- New migration script `scripts/migrate_node_expiry.py` adds the `expires_at` column to the `nodes` table (idempotent).
- Both VERSION files bumped to 12.85. Remote Node runtime payload unchanged — Remote Nodes need no update for v12.85.
- Fixed `scripts/update.sh` to point to `scripts/force_update_v1285.sh` (was incorrectly pointing to v12.84 updater). New staged updater runs `scripts/migrate_node_expiry.py` live migration and restarts only Main workers.

## 12.84 - 2026-10-30

- Fixed login landing pages for roles that can access only Settings or Backups; their existing permissions now lead to the allowed page instead of `/no-access`.
- Added auth audit events for successful role creation, editing and deletion, including actor, role identity and granted/revoked permission keys. Denied changes do not log success; hierarchy, built-in and own-role protections remain enforced.
- Clarified the legacy vault-management permission: it does not control automatic encrypted password saving. Password reveal remains a separate, reauthenticated permission. No password-storage behavior was changed.
- Corrected installation versions, incomplete rollback guidance, TLS/realip/signing-key instructions and testing documentation; added documentation and Role Manager regression tests.
- The v12.84 updater requires v12.83 or v12.84, preflights exact-text role patches over two runtime files, backs up all touched files, preserves installed file metadata and rolls back failed writes/restarts. It restarts only the two Main HTTP services; Nginx, the channel supervisor, env and database schema are unchanged. Remote Node runtime is byte-identical to v12.83 and needs no update.

## 12.83 - 2026-10-27

- Client identity is resolved from the **rightmost** `X-Forwarded-For` hop — the one local Nginx appends from the real socket — everywhere a viewer IP is derived (`app/client_ip.py`, shared by the access policy, load balancer, viewer tracking, session fingerprints and the login guard), gated on the loopback backend bind that Uvicorn cannot rewrite. Previously the leftmost (client-written) hop was trusted, so any viewer could choose any source IP with one forged header.
- `deploy/nginx.conf` gains a real_ip block (`set_real_ip_from 127.0.0.1/::1`, `real_ip_recursive on`) so a forged chain can never move `$remote_addr`; CDN/internal-proxy ranges are added explicitly by the operator, and the updater patches the installed site, tests it with `nginx -t` and reloads it.
- The per-node "Verify HTTPS certificate" option is removed: HTTPS to Remote Nodes always verifies its certificate (model column, form fields and the unverified SSL context dropped). Nodes with self-signed certificates must install trusted ones or use `http://` URLs.
- A weak or missing `STREAMFORGE_SECRET_KEY` now refuses to start the Panel (the hard failure v12.82 promised for a later release), with the exact fix in the message; the updater repairs the key in `/etc/streamforge.env` (backed up) before restarting, so upgrades never fail to boot.
- The v12.82 patch round-trip and updater test read their fixtures from the release tags, and the batch-2A secret-key check follows the new hard-fail contract.
- Updater: `scripts/force_update_v1283.sh` patches the Main sources in place from `scripts/apply_v1283_hardening.json` (11 files) after a staged preflight, adds the new `app/client_ip.py` module, repairs the signing key, applies and reloads the Nginx real_ip site patch inside the rollback window, and restarts the Main HTTP workers; the channel supervisor and live streams keep running, and the unchanged Node Agent payload is only restored when an installed tree carries something else.

## 12.82 - 2026-10-27

- Hardened the Panel's widest trust boundaries, in two reviewed batches with a regression test and a revert-based negative proof for every change.
- Channel sources must be transport URLs: `ensure_safe_input_target()` refuses `file:`, `concat:`, `lavfi:`, `ftp:` and local paths at save time and inside `build_input_args()`, so no FFmpeg or ffprobe path can read host files or play them out as a stream (`STREAMFORGE_SOURCE_SCHEME_ALLOWLIST` / `STREAMFORGE_ALLOW_LOCAL_FILE_SOURCES` opt in).
- Killing a viewer session now needs the new `sessions.kill` permission instead of `dashboard.view`, and the Panel route writes an audit entry; roles that had `dashboard.view` before the split receive the permission once, under an `AppSetting` marker, so deliberate revocations survive restarts.
- Node API token rotation: **Nodes → Regenerate API token** mints a token, pushes it to `/etc/streamforge-node.env` over saved SSH (charset-restricted, verified, agent restarted) and stores it only after the push succeeds (`STREAMFORGE_V1282_NODE_TOKEN_ROTATE_V1`).
- Backup archives keep the runtime `STREAMFORGE_*` environment snapshot by default (a disaster restore needs those keys); `STREAMFORGE_BACKUP_INCLUDE_ENV=0` drops it and the manifest records the exclusion.
- A missing or published development `STREAMFORGE_SECRET_KEY` is reported as an error at startup; the hard failure is deferred to a later release.
- Fresh installs now generate `STREAMFORGE_PANEL_PASSWORD_VAULT_KEY`, and the four password-bearing writes fall back to hash-only storage when it is absent, so the installation default password can always be rotated.
- smbclient destinations and credentials are validated before use: `;`/`!` in a destination or a line break in the `-A` file can no longer execute commands on the Main Server during a backup.
- Fixed `permission_denied_handler` rendering the access-denied page without the shared template context (a 500 instead of the 403 page) and the XSS reachable through category, role, node and update confirmation dialogs.
- Updater: `scripts/force_update_v1282.sh` patches the Main sources in place from `scripts/apply_v1282_hardening.json` after a staged preflight, restarts the Main HTTP workers so the new code is live, keeps the channel supervisor and Nginx running, and restores the unchanged Node Agent payload only when an installed tree carries something else.

## 12.48 - 2026-10-14

- Fixed the inherited updater's relay-map preflight to accept the composite `$status:$uri` map introduced for path-aware log filtering.
- Quoted the relay-segment regex map key containing `{32}`, preventing Nginx from failing with `unexpected "{"` during update.
- Applied the same quoted regex to the fresh Nginx template and Main runtime access-policy generator so future config regeneration retains the fix.
- Added v12.48 regression checks for updater guard compatibility, regex quoting, fallback conditional logging, and bounded hourly log rotation.
- Replaces the failed v12.47 deployment attempt; the v12.47 ZIP should not be retried.

## 12.47 - 2026-10-14

- Fixed Nginx internal relay fallback logging so the status-aware access-log policy is applied after `try_files` redirects to `@streamforge_relay_fallback`.
- Suppressed high-volume stale relay segment 404s and relay client-disconnect 499s while retaining playlist 503s and other diagnostic errors.
- Added hourly logrotate execution so the 100 MB max-size rule is checked throughout the day; retained seven compressed rotations.
- Removed the known-bad HLS.js GitHub release URL that caused a harmless 404 before CDN fallback.
- Preserved rollback safety, additive schema ordering, and Main/Node dashboard date/time parity.

## 12.39 - 2026-10-09

- Fixed the Remote Node TLS `PathChanged=` watcher causing PID 1/systemd to consume ~100% CPU after `tls-reconcile.request` was deleted by the reconciler.
- Kept `/var/lib/streamforge-node/tls-reconcile.request` persistent across successful TLS reconciliation and seeded it before enabling the path watcher during install/update.
- Guarded repeated `systemctl enable nginx` calls with `systemctl is-enabled --quiet nginx`, avoiding unnecessary systemd manager work during periodic TLS reconciliation.
- Added a regression guard and GitHub Actions check for the persistent request-file behavior and conditional Nginx enable logic.
- Production validation on the affected Node showed PID 1 current CPU at 0.00%, ~95% CPU idle, active TLS path/timer units, successful request-triggered TLS reconciliation, and the request file remaining present afterward.
- Added `force_update_v1239.sh` as an update-safe bridge around the proven v12.36 full updater so existing installations can deploy the v12.39 source and Node Agent fixes through `streamforge-update`.

## 12.36 - 2026-09-19

- Reduced measured post-auth WebPlayer channel-switch latency by moving the normal local-HLS profile from a two-segment to a one-segment live edge.
- Kept safe fragment prefetch and retained the two-segment stable fallback profile for recovery from unstable sources.
- This change targets browser startup buffering only; v12.35 server timings remain sub-10ms and authorization behavior is unchanged.
- Advanced the release updater to `force_update_v1236.sh`.

## 12.35 - 2026-09-19

- Eliminated the measured ~1.32-second `sf-grant` cold-channel delay by embedding the WebPlayer's already-authorized online channel references in its session playback grant.
- Cold media authorization now resolves stream ID or channel key with a direct grant-map lookup instead of rebuilding, enriching and sorting the user's complete channel catalogue.
- Kept IP binding, user validity, channel assignment, fresh-HLS validation and connection limits enforced; older and external playback grants retain the compatible catalogue-validation fallback.
- Advanced the release updater to `force_update_v1235.sh`.

## 12.34 - 2026-09-19

- Shortened the first `index.m3u8` request on every WebPlayer channel switch by removing duplicate panel/user validation from the already-validated playback-grant path.
- Kept playback-grant validation and connection-limit reservation synchronous and fail-closed while moving the larger viewer metadata Redis transaction behind the authorization response.
- Added `Server-Timing` propagation for cold live-playlist authorization, exposing separate `sf-grant` and `sf-reserve` durations in browser DevTools.
- Advanced the release updater to `force_update_v1234.sh`.

## 12.33 - 2026-09-19

- Removed per-worker Nginx AIO thread pools from Remote Node direct HLS segment delivery; a measured 40-worker Node was creating about 1,280 unnecessary threads and reporting 1,322 service tasks.
- Retained zero-copy `sendfile`, `tcp_nopush` and segment `open_file_cache` for high-throughput local immutable HLS delivery.
- Applied the fix to every managed HTTP and HTTPS Node frontend and added updater guards preventing `aio threads` from returning.
- Advanced the release updater to `force_update_v1233.sh`.

## 12.32 - 2026-09-19

- Stopped the two-minute Node TLS reconciliation timer from reloading Nginx when neither generated configuration nor certificate contents changed.
- Added a persistent runtime fingerprint covering the managed Nginx configuration, authorization-cache configuration and referenced certificate/key contents.
- Detects accumulated Nginx master generations and performs one clean restart during the first required reconciliation, preventing hundreds of stranded HLS keep-alive workers from causing intermittent login and playback latency.
- Advanced the release updater to `force_update_v1232.sh`.

## 12.31 - 2026-09-18

- Removed periodic live-playlist stalls caused by the first request after each two-second Nginx authorization-cache expiry waiting synchronously for Python/Redis.
- Nginx now serves the last successful authorization immediately while refreshing the live-session heartbeat in the background; initial playback authorization remains synchronous and fail-closed.
- Applied the behavior to both managed HTTPS and host-aware HTTP Node frontends.
- Advanced the release updater to `force_update_v1231.sh`.

## 12.30 - 2026-09-18

- Removed the remaining Node WebPlayer startup bottleneck by sending the initial player and channel-switch URLs directly to Nginx's authenticated live `index.m3u8` route.
- WebPlayer playback no longer waits for the Python/Redis `master.m3u8` control-plane request; Nginx continues to enforce live authorization, connection reservation and session heartbeats.
- Preserved `/node-play/.../master.m3u8` for external M3U and non-WebPlayer compatibility.
- Advanced the release updater to `force_update_v1230.sh`.

## 12.29 - 2026-09-18

- Re-published the v12.28 Main-parity Node HLS change with lossless source blobs after the GitHub v12.28 `node_agent/app.py` object was truncated during connector upload.
- Added release verification against the committed GitHub blob so UTF-8 decoding, compatibility markers and the two-stage Nginx media implementation are confirmed before deployment.
- Advanced the release updater to `force_update_v1229.sh`.

## 12.28 - 2026-09-18

- Restored Main-parity two-stage HLS delivery on Remote Node Web Players: Python authorizes the static master once, while Nginx directly refreshes the live media playlist and serves segments.
- Removed the v12.25 flat-media behavior that made every one-second `master.m3u8` refresh repeat Python/Redis authorization and caused intermittent 1–2.65 second server TTFB.
- Preserved same-origin multi-URL routing, strict connection limits, live-session heartbeats and Nginx direct segment delivery.
- Advanced the release updater to `force_update_v1228.sh`.

## 12.27 - 2026-09-18

- Fixed the v12.26 updater rejecting the flat Node Web Player media bootstrap because a second historical v6.5 direct-HLS marker check was still stale.
- Audited all positive package marker guards against the current source so the release does not fail one legacy check at a time.
- Advanced the release updater to `force_update_v1227.sh`.

## 12.26 - 2026-09-18

- Fixed the v12.25 updater rejecting the new flat Node Web Player media bootstrap because it still required the superseded v6.8 same-origin compatibility marker.
- Package and installed-file validation now accept either the legacy same-origin implementation or the v12.25 root-relative flat-media implementation.
- Advanced the release updater to `force_update_v1226.sh` for a clean upgrade from v12.24 and v12.25.

## 12.25 - 2026-09-18

- Fixed the measured Node Web Player startup bottleneck where master.m3u8 and index.m3u8 each spent about 1.25-1.30 seconds in serial authorization.
- The authorized Node master endpoint now returns the media playlist directly, eliminating the second control-plane playlist request while retaining direct Nginx segment delivery.
- Viewer metadata is recorded after the master response; connection-limit reservation remains synchronous and fail-closed.

## 12.24 - 2026-09-18

- Fixed remaining Node Web Player 2-3 second page delay on large channel lineups.
- Parallelized independent local HLS readiness checks with a bounded worker pool while preserving playlist order and strict Waiting-channel exclusion.
- Reused one session-wide wildcard playback grant for every channel card on a watch page, eliminating one Redis round-trip per channel.

## 12.23 - 2026-09-18

- Removed the dedicated supervisor RPC from Node Web Player and playlist catalogue loading.
- Node catalogues now use the co-located fresh HLS playlist and newest segment as the authoritative Up signal, eliminating the possible three-second supervisor wait.
- Waiting, Down and stale-output channels remain excluded.

## 12.22 - 2026-09-18

- Fixed v12.21 post-install verification looking for the v12.16 safe-prefetch markers under an incorrect v12.18 suffix.
- Restored fast Main Web Player login by using network-free per-Node readiness cache instead of synchronous Remote Node status requests.
- Preserved strict filtering: cached unknown, Waiting, Down and non-HLS-ready channels remain excluded.

## 12.21 - 2026-09-18

- Fixed the v12.20 updater rejecting the package after the Main Web Player strict-online refactor removed historical compatibility markers.
- Restored legacy integrity markers without restoring the stale status-only fallback; Main Web Player continues to hide Waiting channels.

## 12.20 - 2026-09-18

- Fixed the Main Web Player showing Waiting channels through its stale persisted-status fallback.
- Main Web Player now uses the same authoritative online-channel resolver as Main M3U and Xtream catalogues.
- Channels are exposed only when an assigned local or remote playback target reports both alive and HLS ready.

## 12.19 - 2026-09-18

- Fixed the v12.18 updater integrity check incorrectly searching for the Node channel-switch marker under the v12.18 suffix instead of its original v12.17 marker.
- Preserved the v12.18 fresh-HLS catalogue filtering while allowing clean upgrades from v12.17 and v12.18 packages.

## 12.18 - 2026-09-18

- Fixed Node playlist and Web Player catalogues including channels whose supervisor status was stale after the channel entered Waiting.
- Catalogue loading now requires both current Up status and a real, fresh local HLS playlist/segment before exposing a channel.
- Waiting, Down, stopped, stale-HLS, and non-ready channels are excluded from newly loaded M3U, Xtream and Web Player catalogues.

## 12.17 - 2026-09-18

- Fixed Node Web Player channel switching getting stuck on CONNECTING after rapidly selecting two or more channels.
- Isolated each HLS playback generation so delayed callbacks from a destroyed channel can no longer load, recover, or overwrite the newly selected channel.
- Reset playback freshness tracking on every in-page channel switch for reliable startup and stall detection.

# StreamForge v12.16

- Fixed repeated Web Player `RECONNECTING` loops introduced by the one-segment live-edge startup.
- Main and Remote Node players retain immediate fragment prefetch while starting two complete segments behind the live edge.
- Prevented races against an in-progress HLS segment that could produce intermittent 404/stall recovery cycles.
- Release updater advanced to `force_update_v1216.sh`.

# StreamForge v12.15

- Reduced Main and Brand Web Player startup latency for regular HLS channels.
- Main and Remote Node players now begin at the newest complete segment with immediate fragment prefetch.
- Reconnect recovery retains the wider stable buffer for unreliable links.
- Release updater advanced to `force_update_v1215.sh`.

# StreamForge v12.14

- Fixed server-level Web Player saves clearing existing Remote Node Web Player Brand host mappings.
- Main now sends the complete saved Web Player snapshot, including all brand profiles and shared controls, instead of the form-only server settings.
- Brand logo/favicon/download assets are re-synchronized after a server-level save.
- Release updater advanced to `force_update_v1214.sh`.

# StreamForge v12.13

- Stopped Web Player Brands with blank logo/favicon/app fields from inheriting Main or Node server-level assets.
- A blank brand logo now renders the neutral player mark, a blank favicon emits no brand favicon, and a blank app hides the Download button and clears host-scoped update metadata.
- Applied the same isolated-brand behavior to Main and Remote Node Web Players.
- Release updater advanced to `force_update_v1213.sh`.

# StreamForge v12.12

- Fixed Main-managed Node logo changes not appearing in the Node Web Player.
- Node Web Player name/logo lookup now reads the latest shared synchronized identity across public worker processes.
- Local Node Web Player logo responses now disable browser caching so replacements at the same URL appear immediately.
- Release updater advanced to `force_update_v1212.sh`.

# StreamForge v12.11

- Fixed Main Channels page ID/row order synchronization after saving a playlist hierarchy.
- Playlist category/channel order now updates the authoritative Main catalogue sort order while preserving database primary keys.
- GitHub-generated ZIP updates now normalize script permissions automatically.
- Release updater advanced to `force_update_v1211.sh` so v12.10 installations perform a real version upgrade.

# StreamForge v12.10

- Fixed intermittent multi-second Remote Node channel-start latency.
- Added `STREAMFORGE_NODE_PUBLIC_SHARED_PANEL_CONNECTIVITY_V1210`: port-8821 public workers use the control worker's atomic shared Main-connectivity snapshot instead of issuing foreground Main heartbeat requests.
- Added `STREAMFORGE_NODE_SHARED_HEARTBEAT_FAST_PRIME_V1210`: the control heartbeat thread primes shared connectivity immediately after startup state is loaded.
- Added `STREAMFORGE_NODE_DIRECT_STREAM_SINGLE_READY_V1210`: direct stream lookup matches the requested stream before any readiness validation.
- Added `STREAMFORGE_NODE_DIRECT_STREAM_HLS_FAST_READY_V1210`: direct playback checks only the selected channel's local HLS freshness and avoids a supervisor RPC in the request hot path.
- Preserved all v12.9 Node Playlist User expiry edit support and earlier StreamForge fixes/settings/data.
