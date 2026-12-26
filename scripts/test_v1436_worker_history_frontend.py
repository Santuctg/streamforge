#!/usr/bin/env python3
"""v14.36: worker graph frontend contracts — Main dashboard + Node panel (RED first).

The System metrics page (Main) and Node Dashboard each gain a Workers chart
fed by the Approach-A /workers-history.json endpoints (Tasks 2/4). This test
pins the markup, legend, CSS, JS wiring (series builder, zoom objects,
dash/peak drawing, marker) and the survival of the pinned v1280/v1281 chart
behavior that Tasks 6/7 must not break.

Node section extraction anchors on the literal markup tag
``<section class="node-metrics-history">`` (unique): the CSS selector
``.node-metrics-history`` lives in the style block *before* the markup and
would miss the articles entirely.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

failures = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name}" + (f" — {detail}" if detail else ""))
        failures.append(name)


def run(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def main():
    # --- 1. Main dashboard.html ------------------------------------------
    html = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
    if "metrics-history-grid" in html:
        section = html.split("metrics-history-grid", 1)[1].split("</section>", 1)[0]
    else:
        section = ""
    check("main section extracted", bool(section))
    check("main html workers chart", 'data-metric-chart="workers"' in section, section[:200])
    check("main html workers title", "<b>Workers</b>" in section)
    check("main html legend busy", 'data-legend-value="workers-busy"' in section)
    check("main html legend alive", 'data-legend-value="workers-alive"' in section)
    check("main html workers endpoint attr",
          'data-workers-endpoint="{{ app_root }}/workers-history.json"' in html)

    # --- 2. Main style.css ------------------------------------------------
    style = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
    check("css workers-busy rule", ".metrics-legend .workers-busy" in style)
    check("css workers-alive rule", ".metrics-legend .workers-alive" in style)
    check("css braces balanced", style.count("{") == style.count("}"),
          f"{style.count('{')} vs {style.count('}')}")

    # --- 3. Main dashboard.js ---------------------------------------------
    js = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
    node_bin = shutil.which("node")
    if node_bin:
        proc = run([node_bin, "--check", "app/static/dashboard.js"])
        check("dashboard.js node --check", proc.returncode == 0,
              (proc.stderr or proc.stdout)[-400:])
    else:
        print("  skip dashboard.js node --check (node not on PATH)")
    for token in (
        'data-metric-chart="workers"',
        "root.dataset.workersEndpoint",
        "buildWorkerSeries",
        "workersZoom",
        "zoom=sharedZoom",
        "STREAMFORGE_WORKER_GRAPH_V1436",
        "'peak '",
        "setLineDash",
        "workers?.",
        "fillWorkerLegend",
        "workersZoom.redraw",
        "const tx=i=>",
    ):
        check(f"js token: {token}", token in js)
    check("js cpu fetch count == 1",
          js.count("fetch(root.dataset.endpoint") == 1,
          js.count("fetch(root.dataset.endpoint"))
    check("js workers bind count >= 1",
          js.count('data-metric-chart="workers"') >= 1,
          js.count('data-metric-chart="workers"'))
    for pinned in (
        "if(!silent){sharedZoomStart=0;sharedZoomEnd=Infinity}",
        "load(historyHours,true)",
        "if(seq!==loadSeq)return;",
        "streamforge:themechange",
        "dataset.theme==='light'",
    ):
        check(f"js pinned: {pinned}", pinned in js)

    # --- 4. Node panel html section + CSS ---------------------------------
    source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
    anchor = '<section class="node-metrics-history">'
    if anchor in source:
        nsec = source.split(anchor, 1)[1].split("</section>", 1)[0]
    else:
        nsec = ""
    check("node section extracted", bool(nsec))
    check("node html workers chart", 'data-node-metric-chart="workers"' in nsec, nsec[:200])
    check("node html workers title", "<b>Workers</b>" in nsec)
    check("node html legend busy", 'data-node-legend-value="workers-busy"' in nsec)
    check("node html legend alive", 'data-node-legend-value="workers-alive"' in nsec)
    check("node css workers-busy rule", ".node-chart-legend .workers-busy" in source)

    # --- 5. Node script block ---------------------------------------------
    check("node fetch workers-history count == 1",
          source.count("fetch('/panel/workers-history.json'") == 1,
          source.count("fetch('/panel/workers-history.json'"))
    check("node fetch metrics-history count == 1",
          source.count("fetch('/panel/metrics-history.json'") == 1,
          source.count("fetch('/panel/metrics-history.json'"))
    for token in (
        "buildWorkerSeries",
        "workersZoom",
        "zoom=sharedZoom",
        "STREAMFORGE_WORKER_GRAPH_V1436",
        "'peak '",
        "setLineDash",
        "workers?.",
        "fillWorkerLegend",
        "workersZoom.redraw",
    ):
        check(f"node js token: {token}", token in source)

    # --- 6. Node backend source contracts (Tasks 2/4) ----------------------
    check("node route", '@app.get("/panel/workers-history.json")' in source)
    check("node thread start", "target=_node_worker_history_loop" in source)
    check("node marker", "STREAMFORGE_NODE_WORKER_HISTORY_V1436" in source)

    # --- 7. Python compiles ------------------------------------------------
    proc = run([sys.executable, "-m", "py_compile",
                "node_agent/app.py", "app/main.py", "app/metrics_history.py"])
    check("py_compile node/main/metrics_history", proc.returncode == 0,
          (proc.stderr or proc.stdout)[-400:])

    # --- 8. Pinned chart contracts still pass ------------------------------
    for name in ("scripts/test_v1280_live_charts.py",
                 "scripts/test_v1281_node_live_charts.py"):
        proc = run([sys.executable, name])
        check(f"{name} passes", proc.returncode == 0,
              (proc.stdout + proc.stderr)[-600:])

    if failures:
        print(f"FAIL: v14.36 worker graph frontend — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.36 worker graph frontend")


if __name__ == "__main__":
    main()
