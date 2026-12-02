# Channel No. — one global channel number, one global order

Date: 2026-12-02

## Intent / why

Today a Main channel's position in a playlist comes from that playlist's own
`channel_order` / `category_order` JSON (see `app/playlist_ordering.py`). The
same channel can therefore be #3 in one playlist and #20 in another. With
multiple playlists this makes the catalogue confusing and makes it impossible
to talk about "channel 101" unambiguously.

The owner wants each channel to have its own **Channel No.**, and wants that
number to be the single ordering key everywhere: all playlists, the Web
Player, the playlist user panel and the Node panel must show the same order.
Playlists decide *which* channels they contain, not *where* each one sits.

## Goals

- A new `Channel No.` field on the Main channel form (create + edit), editable.
- One global order for channels and one global order for categories.
- The visible Channel No. is the same in every surface, including the Node.
- Existing viewers see no sudden jump when the release is installed.

## Non-goals

- Per-playlist custom ordering is no longer a feature (it is ignored, not
  deleted from the database).
- No change to how channels are assigned to playlists or nodes.
- No change to FFmpeg, input URLs, providers or failover.

## Anti-goals (what would make this fail)

- Two competing numbers shown to the user (e.g. a "Channel No." that disagrees
  with the sort actually used).
- A number that changes when the channel list changes.
- Playlist drag-and-drop that silently saves an order nobody honours any more.

## Constraints / current state

- `Channel.sort_order` exists (global, default 100). `ChannelCategory.sort_order`
  exists (global). Both are already synced to the Node category payload.
- `playlist_profiles.channel_order` / `category_order` are TEXT JSON columns;
  `playlist_order.html` is the drag-and-drop editor that writes them.
- Main computes a display-only number today: `channel_display_ids = 101 + index`
  (`app/main.py` ~11595), used in the Channels table "ID" column. It is not the
  stored order and is recomputed per page.
- Node Agent stores a synced channel with `sort_order` (`node_agent/app.py`
  ~681) and sorts its lists by it (~2191, ~13578).
- All order-sensitive Main call sites go through `ordered_playlist_channels`,
  `ordered_user_channels`, `_webplayer_prefetched_ordered_channels` or
  `enabled_main_playlist_channels` (`app/main.py` ~14039-14290).
- Release process: every change ships as a versioned release with a
  `force_update_vXXXX.sh`, a staged-installer test, a round-trip contract and a
  zip verification. Local tests need `export PATH=/usr/bin:$PATH` (Python 3.9.6
  has Jinja2; the 3.15 on PATH does not).

## Approaches considered

1. **Channel No. is the single authoritative sort key** (chosen). New int
   column; editable on the form; global order = (channel_no, name, id); global
   category order = `ChannelCategory.sort_order`; playlist JSON orders ignored.
   Backfill existing channels with their current display number so nothing
   visibly moves. Clean single-number model; cost is a data migration and a
   behaviour change for anyone who relied on per-playlist ordering.
2. Channel No. as a display label only; sorting still by `sort_order`. Less
   migration, but two numbers can disagree — rejected as confusing.
3. Auto-assigned, read-only number. Simple, but the owner could not rearrange
   channels — rejected because it defeats "global order".

## Decisions (as agreed with the owner)

### Data model

- Add `Channel.channel_no: Mapped[Optional[int]]` (Integer, indexed, nullable)
  to `app/models.py`. Nullable so the column can be added before backfill and
  so an unchecked/empty form value is representable.
- Keep `sort_order` and the playlist JSON columns in the schema for backward
  compatibility; stop using them for output ordering.

### Migration / backfill (Main-side, in the updater)

- For every existing channel, in today's **category-first catalogue order**
  (category `sort_order`/name, then channel `sort_order`/name/id — see
  `channel_catalogue_sql_order` in `app/main.py`), set
  `channel_no = 101 + index`. This preserves today's displayed IDs on upgrade.
  The owner may still enter a number starting at 1 manually — the field is
  editable and accepts 1..99999. The backfill query therefore needs the
  category order subqueries. (Corrected after builder review: the earlier
  plain-`sort_order` wording would have renumbered channels visibly.)
- For future channels, a blank form field gets the smallest free number above
  100. New channels created with an explicit number keep it.
- Node Agent payload: add `channel_no` to the channel sync payload and store it
  on the Node's channel record. Nodes that receive the new field sort by it;
  older cached nodes keep `sort_order` as a fallback.

### Ordering rules

- Categories remain a **grouping layer** (owner confirmed "sob global hobe"):
  categories are ordered globally by `ChannelCategory.sort_order` then name,
  and inside each category channels are ordered by `channel_no`. The category
  order is the same in every playlist; only the set of channels differs.
- Global channel key within a category:
  `(channel_no if set else large-sentinel, name.lower(), id)`. Null/0 numbers
  sort last, so an unnumbered channel never jumps ahead.
- `app/playlist_ordering.py` gains one global ordering entry point; the existing
  `parse_channel_order` / `parse_category_order` stay only for parsing legacy
  data during migration, not for output.
- Node list sorting uses the same key against the synced `channel_no`.

### UI

- `channel_form.html`: new "Channel No." number input next to the name/category
  fields, with help text "Same number in every playlist. Blank = next free."
- `channels.html`: the "ID" column shows `channel_no` (falling back to the old
  display id for safety during upgrade); sorting by ID uses the number.
- `categories.html`: category drag-and-drop still writes
  `ChannelCategory.sort_order` (already global) — unchanged.
- `playlist_order.html`: the per-playlist drag-and-drop editor no longer saves
  an order that is ignored. Replace its content with a read-only list of the
  playlist's channels in global order, each showing its Channel No.; keep the
  page route so existing links do not 404. Remove the save endpoint's write to
  `channel_order`/`category_order` (or leave it as a no-op that returns the
  read-only page).

### Open questions for the owner (builder review)

1. **Node-local channels — DECIDED (owner):** on the Node, both the Node's
   allowed local channels and the Main server's synced channels carry a Channel
   No. in the same table. Both catalogue owners get a number; Main-owned
   numbers stay global and may start at 1 (the owner can enter 1 if desired);
   the same number is shown on the Node when the Node has no local channels.
   Node-local channels use the Node's own 1..N sequence. When N local channels
   are allowed, a Main channel's displayed number on that Node is
   `main_channel_no + N` (e.g. 2 local channels => Main #1 shows as #3).
   (Owner correction 2026-12-02, supersedes both the 90001+ range and the
   old 101+ fixed assumption.)
2. **Other ordering editors — DECIDED (owner):** `category_channels.html`,
   `user_form.html` and the Node Web Player's saved playlist order are all
   converted to read-only global-order views. None of them may keep saving an
   order that the new system ignores (an explicit anti-goal).

## Owner approval

The owner approved this design on 2026-12-02 ("koro"). The Web Player manager's
broken checkbox (the green tick-strip vs the empty box in "Viewer information")
is approved to ship in the same release batch as this feature.

### Validation / edge cases

- Channel No. must be an integer 1..99999 (owner: 1 is allowed). Blank at
  creation = next free number; on Node display it is offset by the local count.
- Duplicates are allowed with `(name, id)` as tie-break — no DB unique
  constraint, so a bulk backfill cannot fail on collisions. (Owner may tighten
  this later; it is a builder call here.)
- Deleting a channel leaves a gap; numbers are never renumbered automatically.
- Node Agent stays compatible with older Main payloads (no `channel_no` key).

## What is left to the implementer

- Exact route/function names, form field name and template markup follow the
  existing patterns in `app/main.py` and `app/templates/`.
- Choose the sentinel value for unnumbered channels (builder call; must be
  larger than any realistic assigned number).
- Verify every order-sensitive call site above is switched, including the
  Main→Node sync payload and Node list sorting.
- Follow the standard release chain: version bump, updater + tests, battery,
  tag, GitHub release, zip verification.
