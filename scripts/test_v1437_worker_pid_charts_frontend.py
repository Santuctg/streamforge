#!/usr/bin/env python3
"""v14.37: workers UI frontend contracts — styled table, full-width chart,
per-PID mini-charts, Node table (RED first).

Main: .workers-table-wrap gets a 6px dark scrollbar, the Workers chart card
gets data-worker-history (grid-column:1/-1) and a sibling worker-pid-grid
container fills with one active-request canvas per gunicorn PID. Node:
the Workers card gains the same Per-worker load table, its chart article
gets data-node-worker-history + a node-worker-pid-grid, and the JS mirrors
Main's buildPidSeries/renderPidCharts/drawPidChart.

The pure series builder is extracted from dashboard.js between the
STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437:fn:begin/:fn:end markers and
executed with node to prove gap/cap/label/empty behavior against the
design's backward-compat contract (old rows without "rows" -> empty).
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


def extract_js_line(text, prefix):
    for line in text.splitlines():
        if line.strip().startswith(prefix):
            return line.strip()
    return ""


PID_FN_BEGIN = "/* STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437:fn:begin */"
PID_FN_END = "/* STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437:fn:end */"

HARNESS = r"""
const A=(c,m)=>{if(!c){console.error('FAIL: '+m);process.exit(1)}};
const pts=[
 {time:1,workers:{pools:[{pool:'127.0.0.1:8810'}],rows:[[4242,0,2]]}},
 {time:2,workers:{pools:[{pool:'127.0.0.1:8810'}],rows:[[4242,0,3]]}},
 {time:3,workers:{pools:[{pool:'127.0.0.1:8810'}],rows:[[4243,0,1],[4242,0,0]]}}
];
const s=buildPidSeries(pts,12);
A(s.length===2,'two series, got '+s.length);
A(s[0].pid===4243,'last-sample pid first, got '+s[0].pid);
A(s[1].pid===4242,'older pid second, got '+s[1].pid);
A(s[0].values.join()===',,1','gap values, got '+s[0].values.join());
A(s[1].values.join()==='2,3,0','values, got '+s[1].values.join());
A(s[0].name==='PID 4243 · panel','label, got '+s[0].name);
A(s[0].color==='#4f8fe8','pool-based color, got '+s[0].color);
const cap1=buildPidSeries(pts,1);
A(cap1.length===1&&cap1[0].pid===4243,'cap 1 keeps last-sample pid, got '+JSON.stringify(cap1.map(x=>x.pid)));
A(buildPidSeries([],12).length===0,'empty points');
A(buildPidSeries([{time:1,workers:{pools:[]}}],12).length===0,'old row without rows -> empty');
A(buildPidSeries([{time:1,workers:{pools:[{pool:'127.0.0.1:8810'}],rows:[[7,0,5]]}}],0).length===1,'bad maxPids falls back to cap 12');
console.log('OK');
"""

HOVER_HARNESS = r"""
const A=(c,m)=>{if(!c){console.error('FAIL: '+m);process.exit(1)}};
let texts=[];
const mkCtx=()=>({clearRect(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},fillRect(){},setLineDash(){},measureText(){return {width:60}},fillText(t){texts.push(String(t))}});
const mkEl=(tag)=>{const el={tagName:String(tag).toUpperCase(),className:'',textContent:'',dataset:{},children:[],width:0,height:0,listeners:{},appendChild(c){this.children.push(c);return c},append(...cs){cs.forEach(c=>this.children.push(c))}};if(tag==='canvas'){el.getContext=()=>mkCtx();el.getBoundingClientRect=()=>({left:0,top:0,width:320,height:140});el.addEventListener=(ev,fn)=>{el.listeners[ev]=fn};}return el};
const grid={dataset:{},children:[],set innerHTML(v){this.children=[]},get innerHTML(){return ''},appendChild(c){this.children.push(c);return c}};
const document={documentElement:{dataset:{theme:'dark'}},createElement:mkEl,querySelector:(sel)=>sel==='[data-worker-pid-grid]'||sel==='[data-node-worker-pid-grid]'?grid:null};
const root={querySelector:(sel)=>sel==='[data-worker-pid-grid]'?grid:null};
let workerPoints=[],workerFailed=false;
const formatDashboardTooltipTime=d=>'T'+Math.floor(d.getTime()/1000);
const pts=n=>Array.from({length:n},(_,i)=>({time:i+1,workers:{pools:[{pool:'127.0.0.1:8810'}],rows:[[4242,0,100+i]]}}));
workerPoints=pts(3);
renderPidCharts();
const canvas=grid.children[0]&&grid.children[0].children.find(c=>c.tagName==='CANVAS');
A(!!canvas&&typeof canvas.listeners.mousemove==='function','mousemove listener attached');
workerPoints=pts(10);
renderPidCharts();
texts=[];
canvas.listeners.mousemove({clientX:310});
A(texts.indexOf('T10 · 109 active')>=0,'grow uses new length, tooltip(s) '+texts.join('|'));
workerPoints=pts(2);
renderPidCharts();
texts=[];
canvas.listeners.mousemove({clientX:310});
A(texts.indexOf('T2 · 101 active')>=0,'shrink uses new length, tooltip(s) '+texts.join('|'));
console.log('OK');
"""


def main():
    # --- 1. Main dashboard.html ------------------------------------------
    html = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
    if "metrics-history-grid" in html:
        section = html.split("metrics-history-grid", 1)[1].split("</section>", 1)[0]
    else:
        section = ""
    check("main section extracted", bool(section))
    check("main workers article full-width attr",
          '<article class="metrics-chart-card" data-worker-history>' in section,
          section[:300])
    check("main workers chart still present", 'data-metric-chart="workers"' in section)
    grid = '<div class="worker-pid-grid" data-worker-pid-grid></div>'
    check("main pid grid container", grid in section, section[-300:])
    check("main pid grid after workers article",
          section.find('data-metric-chart="workers"') < section.find('data-worker-pid-grid'))

    # --- 2. Main style.css ------------------------------------------------
    style = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
    for token in (
        "STREAMFORGE_MAIN_WORKERS_TABLE_SCROLL_V1437",
        ".workers-table-wrap{scrollbar-width:thin;scrollbar-color:#40546b transparent}",
        ".workers-table-wrap::-webkit-scrollbar{width:6px;height:6px}",
        ".workers-table-wrap::-webkit-scrollbar-track{background:transparent}",
        ".workers-table-wrap::-webkit-scrollbar-thumb{background:#40546b;border-radius:3px}",
        ".metrics-history-grid [data-worker-history]{grid-column:1/-1}",
        ".worker-pid-grid{",
        "grid-template-columns:repeat(3,minmax(0,1fr))",
        ".worker-pid-card canvas{",
        "height:140px",
        ".worker-pid-empty{",
    ):
        check(f"css token: {token}", token in style, token)
    check("css braces balanced", style.count("{") == style.count("}"),
          f"{style.count('{')} vs {style.count('}')}")

    # --- 3. Main dashboard.js --------------------------------------------
    js = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
    node_bin = shutil.which("node")
    if node_bin:
        proc = run([node_bin, "--check", "app/static/dashboard.js"])
        check("dashboard.js node --check", proc.returncode == 0,
              (proc.stderr or proc.stdout)[-400:])
    else:
        print("  skip dashboard.js node --check (node not on PATH)")
    for token in (
        "STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437",
        PID_FN_BEGIN,
        PID_FN_END,
        "buildPidSeries",
        "renderPidCharts",
        "drawPidChart",
        "[data-worker-pid-grid]",
        "No per-worker data yet",
        "Could not load history",
    ):
        check(f"js token: {token}", token in js, token)
    check("js cpu fetch count == 1",
          js.count("fetch(root.dataset.endpoint") == 1,
          js.count("fetch(root.dataset.endpoint"))
    check("js workers fetch count == 1",
          js.count("fetch(root.dataset.workersEndpoint") == 1,
          js.count("fetch(root.dataset.workersEndpoint"))
    check("js pid redraw wired >= 2 (resize + themechange)",
          js.count("pidCharts.forEach(drawPidChart)") >= 2,
          js.count("pidCharts.forEach(drawPidChart)"))
    for pinned in (
        "if(!silent){sharedZoomStart=0;sharedZoomEnd=Infinity}",
        "load(historyHours,true)",
        "if(seq!==loadSeq)return;",
        "streamforge:themechange",
        "dataset.theme==='light'",
        "buildWorkerSeries",
        "workersZoom",
        "STREAMFORGE_WORKER_GRAPH_V1436",
        "fillWorkerLegend",
    ):
        check(f"js pinned: {pinned}", pinned in js, pinned)

    # --- 4. node harness: buildPidSeries behavior -------------------------
    if node_bin and PID_FN_BEGIN in js and PID_FN_END in js:
        fn_src = js.split(PID_FN_BEGIN, 1)[1].split(PID_FN_END, 1)[0]
        proc = subprocess.run([node_bin, "-e", fn_src + HARNESS],
                              cwd=ROOT, capture_output=True, text=True)
        check("node harness buildPidSeries", proc.returncode == 0,
              (proc.stdout + proc.stderr)[-600:])
    else:
        check("node harness buildPidSeries (markers present)",
              PID_FN_BEGIN in js and PID_FN_END in js, "fn markers missing")

    # --- 4b. node harness: pid hover uses live series length --------------
    if node_bin and PID_FN_BEGIN in js and PID_FN_END in js:
        main_fn = js.split(PID_FN_BEGIN, 1)[1].split(PID_FN_END, 1)[0].strip()
        node_src_text = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
        for label, text, build_line in (
            ("main", js, main_fn),
            ("node", node_src_text, extract_js_line(node_src_text, "const buildPidSeries=")),
        ):
            parts = [
                extract_js_line(text, "const pidCharts=[]"),
                build_line,
                extract_js_line(text, "const drawPidChart="),
                extract_js_line(text, "const renderPidCharts="),
            ]
            if all(parts):
                proc = subprocess.run([node_bin, "-e", "\n".join(parts) + HOVER_HARNESS],
                                      cwd=ROOT, capture_output=True, text=True)
                check(f"node harness pid hover point-count change ({label})",
                      proc.returncode == 0, (proc.stdout + proc.stderr)[-600:])
            else:
                check(f"node harness pid hover point-count change ({label})", False,
                      "pid chart function lines missing")

    # --- 5. Node panel html/CSS/JS ---------------------------------------
    source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
    for token in (
        "STREAMFORGE_NODE_WORKERS_TABLE_V1437",
        "STREAMFORGE_NODE_WORKER_PID_CHARTS_V1437",
        "data-node-workers-rows",
        "Per-worker load",
        "scrollbar-width:thin;scrollbar-color:#40546b transparent",
        ".node-workers-card .workers-table-wrap::-webkit-scrollbar{{width:6px;height:6px}}",
        ".node-workers-card .workers-table-wrap::-webkit-scrollbar-thumb{{background:#40546b;border-radius:3px}}",
        ".node-metrics-history [data-node-worker-history]{{grid-column:1/-1}}",
        ".node-worker-pid-grid{{",
        "data-node-worker-pid-grid",
        "data-node-worker-history",
        "buildPidSeries",
        "renderPidCharts",
        "drawPidChart",
        "No per-worker data yet",
    ):
        check(f"node token: {token}", token in source, token)
    check("node fetch workers-history count == 1",
          source.count("fetch('/panel/workers-history.json'") == 1,
          source.count("fetch('/panel/workers-history.json'"))
    check("node fetch metrics-history count == 1",
          source.count("fetch('/panel/metrics-history.json'") == 1,
          source.count("fetch('/panel/metrics-history.json'"))
    check("node render wiring", "fillWorkerLegend();renderPidCharts();" in source)

    # --- 6. Python compiles ----------------------------------------------
    proc = run([sys.executable, "-m", "py_compile",
                "node_agent/app.py", "app/main.py", "app/metrics_history.py"])
    check("py_compile node/main/metrics_history", proc.returncode == 0,
          (proc.stderr or proc.stdout)[-400:])

    # --- 7. Pinned contracts still pass ----------------------------------
    for name in ("scripts/test_v1280_live_charts.py",
                 "scripts/test_v1281_node_live_charts.py",
                 "scripts/test_v1436_worker_history_frontend.py"):
        proc = run([sys.executable, name])
        check(f"{name} passes", proc.returncode == 0,
              (proc.stdout + proc.stderr)[-600:])

    if failures:
        print(f"FAIL: v14.37 workers UI frontend — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.37 workers UI frontend")


if __name__ == "__main__":
    main()
