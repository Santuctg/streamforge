# Channel No. Global Order Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers-subagent-driven-development (recommended) or superpowers-executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give every Main channel an editable `channel_no`; make that one number (plus globally ordered categories) the single ordering key in every playlist, the Web Player, the user panel and the Node panel — with a Web Player manager checkbox fix in the same release.

**Architecture:** Add `Channel.channel_no` (nullable int) on Main, backfill it from the current displayed catalogue order (101+), thread it through the shared ordering helpers and the Main→Node sync payload, and neutralize the three legacy order-saving editors into read-only views. Node-local channels get their own non-overlapping number range. Everything ships as one standard versioned release with the existing updater/test/zip chain.

**Tech Stack:** Python 3.9.6 (system `/usr/bin/python3`, has Jinja2), FastAPI/SQLAlchemy, Jinja templates, Pydantic models in `node_agent/app.py`, bash force-updater, GitHub REST release via `curl`.

**Important environment note:** `python3` on PATH is 3.15 without Jinja2. All test commands below must start with `export PATH=/usr/bin:$PATH` (Python 3.9.6).

---

## File structure

| File | Responsibility |
|---|---|
| `app/models.py` | new `Channel.channel_no` column |
| `app/playlist_ordering.py` | global order helpers (`ordered_globally`, `channel_number`) |
| `app/main.py` | form fields, create/update, catalogue display numbers, backfill, sync payload, order call sites, neutralized editors |
| `app/templates/channel_form.html` | Channel No. input |
| `app/templates/channels.html` | ID column shows channel_no |
| `app/templates/playlist_order.html` | read-only global-order view |
| `app/templates/category_channels.html` | read-only global-order view |
| `app/templates/user_form.html` | read-only channel order block |
| `node_agent/app.py` | `ChannelConfig.channel_no`, number ranges, sorting, Node-local numbers, checkbox fix |
| `app/templates/node_webplayer_manage.html` | checkbox fix markup |
| `scripts/force_update_vXXXX.sh`, `scripts/test_vXXXX_updater.py`, `scripts/verify_vXXXX_patch_roundtrip.py`, `scripts/test_vXXXX_channel_no.py`, `release-notes/vXXXX.md` | release chain |
| `docs/INSTALLATION.md`, `README.md`, `docs/API_AND_TESTING.md`, `CHANGELOG.md` | docs |

---

### Task 1: Data model + ordering helper (Main)

**Files:** Modify `app/models.py`, `app/playlist_ordering.py`; Create `scripts/test_v1401_channel_no_contract.py`

- [ ] **Step 1: Write the failing contract test**

```python
"""Channel No. global ordering contract (source-level; local Python lacks app deps)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")

def test_contract():
    models = read("app/models.py")
    assert "channel_no: Mapped[Optional[int]]" in models
    ordering = read("app/playlist_ordering.py")
    assert "def channel_number(" in ordering
    assert "def ordered_globally(" in ordering
    assert "channel_no" in ordering
    print("PASS: channel no contract")
```

- [ ] **Step 2: Run it, expect FAIL**

`export PATH=/usr/bin:$PATH && python3 scripts/test_v1401_channel_no_contract.py` → fails on missing column.

- [ ] **Step 3: Add the column**

In `app/models.py`, inside `class Channel` after `sort_order`:

```python
    channel_no: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
```

- [ ] **Step 4: Add ordering helpers to `app/playlist_ordering.py`**

```python
CHANNEL_NO_SENTINEL = 10**9


def channel_number(channel: Any) -> int:
    try:
        value = int(getattr(channel, "channel_no", 0) or 0)
    except (TypeError, ValueError):
        return CHANNEL_NO_SENTINEL
    return value if value > 0 else CHANNEL_NO_SENTINEL


def ordered_globally(channels: Iterable[Any]) -> list[Any]:
    """Category groups ordered globally; channels by Channel No. inside each group."""
    channel_list = list(channels)
    category_position = {key: index for index, key in enumerate(default_category_order(channel_list))}
    return sorted(
        channel_list,
        key=lambda channel: (
            category_position.get(channel_category_key(channel), 10**9),
            channel_number(channel),
            str(getattr(channel, "name", "") or "").lower(),
            int(getattr(channel, "id", 0) or 0),
        ),
    )
```

- [ ] **Step 5: Run test, expect PASS; commit**

`export PATH=/usr/bin:$PATH && python3 scripts/test_v1401_channel_no_contract.py` → PASS.
`git add app/models.py app/playlist_ordering.py scripts/test_v1401_channel_no_contract.py && git commit -m "Add Channel No. column and global ordering helpers"`

---

### Task 2: Main form + create/update + backfill

**Files:** Modify `app/main.py`, `app/templates/channel_form.html`, `app/templates/channels.html`

- [ ] **Step 1: Form field in `channel_form.html`**

Insert inside `.form-grid.identity-form-grid`, right after the Name label:

```html
<label>Channel No.<input name="channel_no" type="number" min="1" max="99999" value="{{ channel.channel_no if channel and channel.channel_no is not none else '' }}" placeholder="next free"><small class="field-help">Same number in every playlist. Blank = next free number.</small></label>
```

- [ ] **Step 2: Route parameters**

In `channel_create` and `channel_update` signatures, add after `slug: str = Form("")`:

```python
    channel_no: str = Form(""),
```

- [ ] **Step 3: Helper in `app/main.py`**

Place next to `next_channel_sort_order`:

```python
def resolve_channel_no(db: Session, raw: str | None, exclude_id: int | None = None) -> int | None:
    text_value = str(raw or "").strip()
    if not text_value:
        used = {
            int(row[0]) for row in db.execute(select(Channel.channel_no)).all()
            if row[0] is not None
        }
        candidate = 101
        while candidate in used:
            candidate += 1
        return candidate
    try:
        value = int(text_value)
    except (TypeError, ValueError):
        raise ValueError("Channel No. must be a whole number")
    if value < 1 or value > 99999:
        raise ValueError("Channel No. must be between 1 and 99999")
    return value
```

- [ ] **Step 4: Persist on create**

In `channel_create`, after `final_slug = slugify(slug or name)`:

```python
    try:
        chosen_channel_no = resolve_channel_no(db, channel_no)
    except ValueError as exc:
        categories = db.scalars(select(ChannelCategory).order_by(ChannelCategory.sort_order, ChannelCategory.name)).all()
        nodes = db.scalars(select(Node).where(Node.enabled.is_(True)).order_by(Node.node_type, Node.name)).all()
        return render(request, "channel_form.html", db, channel=None, categories=categories, nodes=nodes,
                      node_input_modes={}, node_encoding_profiles={}, error=str(exc), **encoder_template_context())
```

Add `channel_no=chosen_channel_no` to the `Channel(...)` constructor in the same function.

- [ ] **Step 5: Persist on update**

In `channel_update`, after `channel.slug = final_slug`:

```python
        try:
            channel.channel_no = resolve_channel_no(db, channel_no, exclude_id=channel.id)
        except ValueError as exc:
            return render_edit_error(str(exc))
```

- [ ] **Step 6: Channels table ID column**

In `app/main.py` ~11595 change:

```python
    channel_display_ids = {
        int(channel.id): int(channel.channel_no or (101 + index))
        for index, channel in enumerate(channels)
    }
```

(`channels.html` needs no change — it already renders `channel_display_ids[channel.id]`.)

- [ ] **Step 7: Verify + commit**

`export PATH=/usr/bin:$PATH && python3 scripts/verify_template_syntax.py` → PASS.
`git add app/main.py app/templates/channel_form.html && git commit -m "Editable Channel No. on create/edit, shown in Channels ID column"`

---

### Task 3: Global order on all Main surfaces

**Files:** Modify `app/main.py`

- [ ] **Step 1: Route every ordering call site through `ordered_globally`**

Replace these bodies:

```python
def ordered_playlist_channels(playlist: PlaylistProfile) -> list[Channel]:
    return ordered_globally(playlist_profile_channels(playlist))


def ordered_user_channels(user: StreamUser) -> list[Channel]:
    if user.playlist:
        return ordered_playlist_channels(user.playlist)
    return ordered_globally(list(user.channels))
```

In `_webplayer_prefetched_ordered_channels`, replace:

```python
        return _category_grouped_channels(channels, playlist.channel_order, playlist.category_order)
```
with
```python
        return ordered_globally(channels)
```
and
```python
    return _category_grouped_channels(channels, user.playlist_order)
```
with
```python
    return ordered_globally(channels)
```

In `enabled_main_playlist_channels`, change `.order_by(Channel.name)` to `.order_by(Channel.channel_no, Channel.name)`.

- [ ] **Step 2: Import the helper**

Add `ordered_globally` to the import block from `.playlist_ordering` at `app/main.py` ~107.

- [ ] **Step 3: Add a source contract test**

Create `scripts/test_v1401_global_order_contract.py`:

```python
"""All Main ordering surfaces use the global order."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
s = (ROOT / "app/main.py").read_text(encoding="utf-8")
assert "ordered_globally(playlist_profile_channels(playlist))" in s
assert "ordered_globally(list(user.channels))" in s
assert "playlist.channel_order" not in s.split("def _webplayer_prefetched_ordered_channels")[1].split("def ")[1]
assert ".order_by(Channel.channel_no, Channel.name)" in s
print("PASS: global order contract")
```

- [ ] **Step 4: Verify + commit**

`export PATH=/usr/bin:$PATH && python3 scripts/test_v1401_global_order_contract.py` → PASS.
`git add app/main.py scripts/test_v1401_global_order_contract.py && git commit -m "Use global Channel No. order on all Main playlist surfaces"`

---

### Task 4: Neutralize the three legacy order editors

**Files:** Modify `app/main.py`, `app/templates/playlist_order.html`, `app/templates/category_channels.html`, `app/templates/user_form.html`

- [ ] **Step 1: `playlist_order.html` — replace the drag editor body**

Find the existing block starting at `<input type="hidden" name="category_order" ...>` through the save form. Replace with a read-only list; keep the route so links still work:

```html
<p class="muted">Channel order is global (Channel No.). This playlist decides which channels are included, not their order.</p>
<ul class="global-channel-list">
{% for channel in ordered_channels %}<li><span class="mono">{{ channel.channel_no or '—' }}</span> {{ channel.name }}</li>{% endfor %}
</ul>
```

In the GET route that renders `playlist_order.html`, add `ordered_channels=ordered_globally(ordered_playlist_channels(playlist))` to the `render(...)` call. Find that route with `grep -n "playlist_order.html" app/main.py`.

- [ ] **Step 2: Make the POST route a no-op redirect**

In the POST handler for playlist order (the one that writes `playlist.channel_order` / `category_order`), remove the writes and return `redirect(...)` to the same GET page. Keep the function signature unchanged so no form posts 404.

- [ ] **Step 3: `category_channels.html` — drop the per-category sort form**

Replace the `<input type="hidden" name="channel_order" ...>` and its drag-save form with the same read-only list pattern. Add `ordered_channels=ordered_globally(...)` to the corresponding `render(...)` in `app/main.py` (find via `grep -n "category_channels.html" app/main.py`).

- [ ] **Step 4: `user_form.html` — replace `user.playlist_order` editor**

Find the block that writes `user.playlist_order`. Replace with a read-only list of `ordered_user_channels(user)` numbers. In the user save route (`app/main.py` ~12155 area), remove any assignment to `user.playlist_order`.

- [ ] **Step 5: Verify + commit**

`export PATH=/usr/bin:$PATH && python3 scripts/verify_template_syntax.py` → PASS.
`git add app/main.py app/templates/playlist_order.html app/templates/category_channels.html app/templates/user_form.html && git commit -m "Legacy order editors become read-only global-order views"`

---

### Task 5: Main→Node sync payload + Node ordering

**Files:** Modify `app/main.py`, `node_agent/app.py`

- [ ] **Step 1: Add `channel_no` to ChannelConfig**

In `node_agent/app.py` ~646, after `display_id: int | None = None`:

```python
    channel_no: int | None = None
```

- [ ] **Step 2: Main sync payload**

Find the channel sync payload builder in `app/main.py` (search for `"display_id"` and `sort_order` in the same dict around ~17350). Add:

```python
                "channel_no": int(channel.channel_no or 0) or None,
```

- [ ] **Step 3: Node global sort**

In `node_agent/app.py`, in `_node_channel_display_ids` (~7528), change `order` lambda to use `channel_no` first:

```python
    order = lambda item: (
        int(getattr(item[1], "channel_no", 0) or 0),
        int(getattr(item[1], "channel_order", 100000) or 100000),
        item[1].name.lower(), item[0],
    )
```

Keep the two owner groups, but use:

```python
    # Local channels take 1..N. Main channels are offset by N so they never
    # collide: 2 local channels => Main #1 displays as #3 on this Node.
    local_count = len(local_rows)
    result = {key: index for index, (key, _config) in enumerate(local_rows, 1)}
    for key, config in main_rows:
        base = int(getattr(config, "channel_no", None) or getattr(config, "display_id", None) or 0)
        result[key] = base + local_count
```

- [ ] **Step 4: Node-local form field**

In `node_agent/app.py`, find the Node channels create/edit form HTML (search for `name=channel_order`). Add a `channel_no` number input and persist it in the corresponding route. Keep the existing 1+ auto default for local rows (owner correction: Node-local range is 1+, not 90001+). Exact route names follow the existing pattern around ~14200.

- [ ] **Step 5: Verify + commit**

`export PATH=/usr/bin:$PATH && python3 scripts/test_v1272_node_login.py` → PASS; `python3 -m py_compile node_agent/app.py` → PASS.
`git add app/main.py node_agent/app.py && git commit -m "Node numbering: local 1..N, Main channel_no + N"`

---

### Task 6: Web Player manager checkbox fix

**Files:** Modify `app/templates/node_webplayer_manage.html`

- [ ] **Step 1: Reproduce source of the bug**

The two checkboxes at ~186-187 and ~228 share `.brand-viewer-info-option input{width:auto!important}` but a generic `input{width:100%}` wins in some states. Add a stronger rule to the page's `<style>` block (near ~243):

```css
.brand-viewer-info-option input[type=checkbox],
.toggle-row input[type=checkbox]{width:16px!important;height:16px!important;min-width:16px!important;flex:0 0 16px!important;accent-color:var(--accent)!important}
```

- [ ] **Step 2: Verify + commit**

Open the live manager page after release; both boxes render as small native checkbox squares. `export PATH=/usr/bin:$PATH && python3 scripts/verify_template_syntax.py` → PASS.
`git add app/templates/node_webplayer_manage.html && git commit -m "Fix Web Player manager viewer-info checkbox sizing"`

---

### Task 7: Backfill migration in the force updater

**Files:** Create `scripts/force_update_v1401.sh` (clone of latest `force_update_v1399.sh` + additions)

- [ ] **Step 1: Clone the latest updater and bump version strings**

`cp scripts/force_update_v1399.sh scripts/force_update_v1401.sh`, then set `TARGET="14.01"`, marker `STREAMFORGE_V1401_CHANNEL_NO_UPDATER`, accept previous Main/Node versions by adding `14.01` to the version case lists.

- [ ] **Step 2: Add the backfill step inside the staged Python block**

Place after the existing template compile guard (find `STREAMFORGE_V1399...` guard in the script):

```python
# STREAMFORGE_V1401_CHANNEL_NO_BACKFILL: assign each existing channel the
# number it already displays, using the category-first catalogue order, so
# viewers see no renumbering.
from sqlalchemy import create_engine, text
import os
db_path = os.environ.get("STREAMFORGE_DB", "")
if not db_path:
    raise SystemExit("STREAMFORGE_DB must point at the Main SQLite database")
engine = create_engine(f"sqlite:///{db_path}")
with engine.begin() as conn:
    rows = conn.execute(text(
        "SELECT c.id, COALESCE(c.sort_order,100000), lower(coalesce(c.name,'')), "
        "COALESCE(cat.sort_order,100000), lower(coalesce(cat.name,'')) "
        "FROM channels c LEFT JOIN channel_categories cat ON cat.id = c.category_id "
        "ORDER BY COALESCE(cat.sort_order,100000), lower(coalesce(cat.name,'')), "
        "COALESCE(c.sort_order,100000), lower(coalesce(c.name,'')), c.id"
    )).fetchall()
    for index, row in enumerate(rows, 101):
        conn.execute(text("UPDATE channels SET channel_no=:n WHERE id=:id"), {"n": index, "id": row[0]})
```

Add a `channel_no` column creation guard:

```python
    cols = {row[1] for row in conn.execute(text("PRAGMA table_info(channels)")).fetchall()}
    if "channel_no" not in cols:
        conn.execute(text("ALTER TABLE channels ADD COLUMN channel_no INTEGER"))
        conn.execute(text("CREATE INDEX ix_channels_channel_no ON channels(channel_no)"))
```

- [ ] **Step 3: Staged installer test**

Create `scripts/test_v1401_updater.py` cloned from `scripts/test_v1399_updater.py`, bump all version strings to `14.01` / `v1401`, set `PREVIOUS` to the v14.00 commit hash, and add asserts that the updater contains `STREAMFORGE_V1401_CHANNEL_NO_BACKFILL` and that `app/models.py` in the staged tree carries `channel_no`.

- [ ] **Step 4: Verify + commit**

`export PATH=/usr/bin:$PATH && bash -n scripts/force_update_v1401.sh && python3 scripts/test_v1401_updater.py` → PASS.
`git add scripts/force_update_v1401.sh scripts/test_v1401_updater.py && git commit -m "v14.01 updater: add channel_no column and backfill"`

---

### Task 8: Docs, roundtrip contract, release

**Files:** Modify `CHANGELOG.md`, `README.md`, `docs/INSTALLATION.md`, `docs/API_AND_TESTING.md`; Create `release-notes/v14.01.md`, `scripts/verify_v1401_patch_roundtrip.py`; point `scripts/update.sh` at `force_update_v1401.sh`.

- [ ] **Step 1: Bump VERSION files**

`printf '14.01\n' > VERSION && printf '14.01\n' > node_agent/VERSION`

- [ ] **Step 2: Docs**

Add a `## 14.01 - 2026-12-02` CHANGELOG entry, release notes with the install command, bump all version references using the same replacements as prior releases (see `scripts/verify_v1399_patch_roundtrip.py` for the exact list).

- [ ] **Step 3: Roundtrip contract**

Clone `scripts/verify_v1399_patch_roundtrip.py`, bump to `14.01`, assert `channel_no` in `app/models.py`, `ordered_globally` usage in `app/main.py`, `channel_no` in the Node sync payload, the read-only editor markup, and the checkbox fix CSS.

- [ ] **Step 4: Full battery**

```bash
export PATH=/usr/bin:$PATH
python3 scripts/test_v1401_channel_no_contract.py
python3 scripts/test_v1401_global_order_contract.py
python3 scripts/test_v1401_updater.py
python3 scripts/verify_v1401_patch_roundtrip.py
python3 scripts/test_documentation.py
python3 scripts/verify_template_syntax.py
python3 scripts/verify_release_updater_staging.py
python3 scripts/test_device_local_theme.py
python3 scripts/test_password_policy_options.py
python3 scripts/test_node_permission_audit.py
python3 scripts/test_route_handler_tails.py
python3 scripts/test_v1272_node_login.py
python3 scripts/test_checkbox_theme.py
python3 scripts/test_v1321_access_tooltip.py
```
Expected: all PASS.

- [ ] **Step 5: Commit, tag, release, verify**

```bash
git add -A -- VERSION node_agent/VERSION scripts/update.sh scripts/force_update_v1401.sh \
  scripts/test_v1401*.py scripts/verify_v1401_patch_roundtrip.py release-notes/v14.01.md \
  CHANGELOG.md README.md docs/INSTALLATION.md docs/API_AND_TESTING.md
git commit -m "Release v14.01: global Channel No. order + Web Player checkbox fix"
git tag v14.01
git push origin main && git push origin v14.01
```

Create the release with GitHub REST (`curl` + git credential token; workflow auto-creates it, handle `already_exists`), wait ~45s, download the asset, verify SHA256, zip contents (`channel_no`, `ordered_globally`, checkbox CSS, updater pointer) and no untracked junk.

---

## Self-review

- Spec coverage: data model (T1), editable form (T2), global order on all surfaces (T3), neutralized editors (T4), Node + local range (T5), checkbox fix (T6), backfill (T7), release (T8). Category grouping globally: T1 (`ordered_globally`) + T4 (category editor only writes global `sort_order`). Backfill uses category-first catalogue order: T7.
- Placeholder scan: all code steps include concrete snippets; the two "find the route with grep" steps are necessary because the exact line numbers shift as earlier tasks land, but they name the exact file and search string.
- Type consistency: `channel_no` is `Optional[int]` everywhere; `channel_number()` returns `int` with sentinel; `ordered_globally()` accepts `Iterable[Any]` and returns `list[Any]`.
