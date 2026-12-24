#!/usr/bin/env python3
"""v14.34: Node display serials reserve the ALLOWED local-channel block.

The user (CNBOX) allows 10 local channels on the node from the Main Panel but
has only added 8. Main channels must therefore start at serial 11 (Channel
No. + 10), with 9-10 visibly empty until the remaining local channels are
added — not start at 9 (Channel No. + actual count) as before. Serials then
never move when local channels are added or removed later.

Fix contract: ``_node_channel_display_ids`` offsets Main rows by
``max(actual local rows, local_channel_limit)`` so every surface (admin
tables, Web Player order, M3U, Xtream) numbers from the same source.
``local_channel_limit == 0`` (creation disabled / independent mode) keeps the
historic actual-count behaviour.

The function under test is extracted from node_agent/app.py with ``ast`` and
executed against a stubbed ``manager``, so the real shipped code runs without
importing the whole agent module.
"""
from __future__ import annotations

import ast
import threading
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


check(
    "STREAMFORGE_NODE_ALLOWANCE_SERIAL_V1434 marker present",
    "STREAMFORGE_NODE_ALLOWANCE_SERIAL_V1434" in source,
)

tree = ast.parse(source)
fn_node = next(
    (
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_node_channel_display_ids"
    ),
    None,
)
check("_node_channel_display_ids exists", fn_node is not None)


def run_display_ids(local_channel_nos, main_rows, limit):
    """Execute the shipped function with a stubbed manager."""
    assert fn_node is not None
    segment = ast.get_source_segment(source, fn_node) or ""
    channels = {}
    for index, channel_no in enumerate(local_channel_nos, 1):
        channels[f"local-{index}"] = SimpleNamespace(
            config=SimpleNamespace(
                catalog_owner="local",
                category="Local",
                channel_no=channel_no,
                display_id=None,
                name=f"Local {index}",
            )
        )
    for key, name, channel_no in main_rows:
        channels[key] = SimpleNamespace(
            config=SimpleNamespace(
                catalog_owner="main",
                category="Local",
                channel_no=channel_no,
                display_id=None,
                name=name,
            )
        )
    manager_stub = SimpleNamespace(
        lock=threading.Lock(),
        channels=channels,
        local_channel_limit=limit,
    )
    namespace: dict[str, object] = {
        "manager": manager_stub,
        # Category order is irrelevant here: every row compares inside one
        # category, and the local/main split happens before the sort.
        "_category_sort_value": lambda category: 0,
    }
    exec("from __future__ import annotations\n" + segment, namespace)
    return namespace["_node_channel_display_ids"]()


if fn_node is not None:
    # CNBOX ground truth (api.cnbox.tv): 8 local rows with Channel No. 1..8
    # plus Main "Local"-category rows with Channel No. 1, 2, 3, 5. The Main
    # Panel allows 10 local channels (nodes.local_channel_limit = 10).
    local_channel_nos = [1, 2, 3, 4, 5, 6, 7, 8]
    main_rows = [
        ("sf-1-t-sports-l-sports-1", "T sports L - Sports 1", 1),
        ("sf-2-sports-2", "Sports 2", 2),
        ("sf-3-sports-3", "Sports 3", 3),
        ("sf-143-a-sports", "A Sports", 5),
    ]

    ids = run_display_ids(local_channel_nos, main_rows, limit=10)

    # Local rows keep their first 1..N slots.
    local_serials = [ids[f"local-{index}"] for index in range(1, 9)]
    check(
        "local serials stay 1..8",
        local_serials == list(range(1, 9)),
        f"got {local_serials}",
    )

    # Main starts after the ALLOWED block: Channel No. + 10 (not + 8).
    check(
        "main serials start after the allowance (11,12,13,15)",
        ids["sf-1-t-sports-l-sports-1"] == 11
        and ids["sf-2-sports-2"] == 12
        and ids["sf-3-sports-3"] == 13
        and ids["sf-143-a-sports"] == 15,
        "got T sports=%s, Sports 2=%s, Sports 3=%s, A Sports=%s"
        % (
            ids["sf-1-t-sports-l-sports-1"],
            ids["sf-2-sports-2"],
            ids["sf-3-sports-3"],
            ids["sf-143-a-sports"],
        ),
    )

    # The two empty allowance slots (9, 10) must not be handed to Main rows.
    used = set(ids.values())
    check(
        "reserved slots 9 and 10 stay empty",
        9 not in used and 10 not in used,
        f"used={sorted(used)}",
    )

    # Serials ascend with Channel No. order (sort order itself is unchanged).
    ordered_main = [
        ids[key] for key, _name, channel_no in sorted(main_rows, key=lambda row: row[2])
    ]
    check(
        "main serials ascend with Channel No.",
        ordered_main == sorted(ordered_main),
        f"got {ordered_main}",
    )

    # limit=0 (creation disabled / independent mode): historic behaviour —
    # the offset is the actual local count, no reserved gap.
    ids_zero = run_display_ids(local_channel_nos, main_rows, limit=0)
    check(
        "limit 0 falls back to the actual local count (main starts at 9)",
        ids_zero["sf-1-t-sports-l-sports-1"] == 9,
        f"got {ids_zero['sf-1-t-sports-l-sports-1']}",
    )

    # Independent mode can hold MORE local rows than a stale limit: max() must
    # keep the actual count so no channel loses its number.
    ids_many = run_display_ids(list(range(1, 13)), main_rows, limit=5)
    check(
        "actual rows above the limit keep the actual offset (main starts at 13)",
        ids_many["sf-1-t-sports-l-sports-1"] == 13,
        f"got {ids_many['sf-1-t-sports-l-sports-1']}",
    )

if failures:
    raise SystemExit(f"{len(failures)} failure(s)")
print("PASS: v14.34 node allowance serial")
