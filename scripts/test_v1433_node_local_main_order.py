#!/usr/bin/env python3
"""v14.33: Web Player/M3U order matches the displayed Node serial numbers.

Regression (CNBOX): after Node-local channels were added, the player's "All"
list interleaved the two catalogs inside one category — local 1, T sports
(Main Channel No. 1), local 2, Sports 2, local 3, Sports 3, local 4,
A Sports (Channel No. 5), local 5 ... — because both catalogs number from 1
(channel_no 1..8 local vs 1,2,3,5 Main) and the sort used the raw Channel
No. with a name tiebreak. The displayed serials (local 1..N, Main =
Channel No. + N) therefore did not ascend with the list.

Fix contract: within a category the sort orders by the Node display number
from ``_node_channel_display_ids`` (collision-free: local 1..N, Main
N+Channel No.), so local rows come first and Main rows keep their Main
order. Rows with no live runtime row sort after every numbered row.

The helper under test is extracted from node_agent/app.py with ``ast`` and
executed directly, so the real shipped function is exercised without
importing the whole agent module.
"""
from __future__ import annotations

import ast
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f" ok {name}")
    else:
        failures.append(f"{name}{(' :: ' + detail) if detail else ''}")
        print(f" FAIL {name}{(' :: ' + detail) if detail else ''}")


tree = ast.parse(source)
helper_node = next(
    (
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_webplayer_channel_sort_key"
    ),
    None,
)
check("_webplayer_channel_sort_key helper exists", helper_node is not None)

helper = None
if helper_node is not None:
    segment = ast.get_source_segment(source, helper_node) or ""
    namespace: dict[str, object] = {}
    exec("from __future__ import annotations\n" + segment, namespace)
    helper = namespace.get("_webplayer_channel_sort_key")

# The player/M3U/Xtream surface must actually order through the helper.
player_fn = next(
    (
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_effective_user_channels"
    ),
    None,
)
player_body = ast.get_source_segment(source, player_fn) if player_fn is not None else ""
check(
    "_effective_user_channels sorts through the helper",
    bool(player_body) and "_webplayer_channel_sort_key(item, category_position, display_ids)" in player_body,
)

if helper is not None:

    def row(key: str, name: str, channel_no: int) -> SimpleNamespace:
        return SimpleNamespace(key=key, name=name, category="Local", channel_no=channel_no)

    # CNBOX ground truth (api.cnbox.tv): 8 local rows with Channel No. 1..8
    # plus Main "Local"-category rows with Channel No. 1, 2, 3, 5.
    items = [
        row("local-1", "Local 1", 1),
        row("sf-1-t-sports-l-sports-1", "T sports L - Sports 1", 1),
        row("local-2", "Local 2", 2),
        row("sf-2-sports-2", "Sports 2", 2),
        row("local-3", "Local 3", 3),
        row("sf-3-sports-3", "Sports 3", 3),
        row("local-4", "Local 4", 4),
        row("sf-143-a-sports", "A Sports", 5),
        row("local-5", "Local 5", 5),
        row("local-6", "Local 6", 6),
        row("local-7", "Local 7", 7),
        row("local-8", "Local 8", 8),
    ]
    # Display numbers exactly as _node_channel_display_ids() computes them:
    # local rows enumerate 1..N, Main rows are Channel No. + N (N = 8).
    display_ids = {f"local-{index}": index for index in range(1, 9)}
    display_ids.update(
        {
            "sf-1-t-sports-l-sports-1": 9,
            "sf-2-sports-2": 10,
            "sf-3-sports-3": 11,
            "sf-143-a-sports": 13,
        }
    )
    category_position = {"local": 0}

    def ordered(rows):
        return sorted(rows, key=lambda item: helper(item, category_position, display_ids))

    names = [item.name for item in ordered(list(items))]
    expected = [
        "Local 1",
        "Local 2",
        "Local 3",
        "Local 4",
        "Local 5",
        "Local 6",
        "Local 7",
        "Local 8",
        "T sports L - Sports 1",
        "Sports 2",
        "Sports 3",
        "A Sports",
    ]
    check(
        "local rows first, then Main rows in Main Channel No. order",
        names == expected,
        f"got {names}",
    )

    # Serials must ascend with the list order (no interleaved 1,9,2,10...).
    serials = [display_ids[item.key] for item in ordered(list(items))]
    check(
        "display serials ascend with list order",
        serials == sorted(serials),
        f"got {serials}",
    )

    # A snapshot row whose runtime row is gone has no display number; it must
    # never sort ahead of numbered rows (raw Channel No. 1 would collide with
    # local 1 under the old sort).
    zombie = row("sf-99-removed", "Removed Main", 1)
    tail_names = [item.name for item in ordered(list(items) + [zombie])]
    check(
        "runtime-less row sorts after every numbered row",
        tail_names[-1] == "Removed Main",
        f"got {tail_names}",
    )

    # Main-only catalogues keep their historic Channel No. order (display
    # number = Channel No. + 0, so the ordering is unchanged).
    main_only = [
        SimpleNamespace(key="sf-1", name="First", category="Sports", channel_no=1),
        SimpleNamespace(key="sf-2", name="Second", category="Sports", channel_no=2),
        SimpleNamespace(key="sf-3", name="Third", category="Sports", channel_no=3),
    ]
    main_display = {"sf-1": 1, "sf-2": 2, "sf-3": 3}
    main_names = [
        item.name
        for item in sorted(
            main_only, key=lambda item: helper(item, {"sports": 0}, main_display)
        )
    ]
    check(
        "main-only catalogue order unchanged",
        main_names == ["First", "Second", "Third"],
        f"got {main_names}",
    )

if failures:
    raise SystemExit(f"{len(failures)} failure(s)")
print("PASS: v14.33 node local/main player order")
