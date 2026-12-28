#!/usr/bin/env python3
"""v14.38: workers chart per-PID lines frontend contracts (RED first).

One Workers chart per surface (Main dashboard + Node panel) draws every
worker PID as its own line next to Total alive / Total busy (no mini-chart
grid), adds a click-to-toggle legend inside the Workers article, and keeps
the shared chart tooltip null-safe and row-capped. The pure series builders
are extracted from the new fn markers and executed with node to prove the
buildPidSeries/buildWorkerSeries contract against fixture points.

Note: the fixture pool is 127.0.0.1:8810, which the retained v14.37 role map
renders as "panel" (8800=control, 8811=public, 8821=gateway, 8810=panel).
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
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


def article_containing(text, marker):
    idx = text.find(marker)
    if idx < 0:
        return ""
    start = text.rfind("<article", 0, idx)
    end = text.find("</article>", idx)
    if start < 0 or end < 0:
        return ""
    return text[start:end + len("</article>")]


def tooltip_region(text):
    marker = "if(hover>=0&&points[hover])"
    idx = text.find(marker)
    if idx < 0:
        return ""
    return text[idx:idx + 5000]


def check_tooltip_guards(label, text):
    region = tooltip_region(text)
    check(f"{label} tooltip region present", bool(region), "hover block missing")
    null_guard = bool(
        re.search(r"(?:==\s*null|===\s*null)\s*\?\s*['\"]—['\"]", region)
        or re.search(r"\?\?\s*['\"]—['\"]", region)
    )
    check(f"{label} tooltip null-safe value guard",
          null_guard and ".toFixed(" in region,
          "no null-check before .toFixed in tooltip")
    check(f"{label} tooltip row cap",
          re.search(r"\.slice\(\s*0\s*,", region) is not None,
          "no slice(0, …) row cap in tooltip")
    check(f"{label} tooltip overflow row",
          ("… +" in region) or ("+…" in region),
          "no overflow row token in tooltip")


MAIN_FN_BEGIN = "/* STREAMFORGE_MAIN_WORKER_PID_LINES_V1438:fn:begin */"
MAIN_FN_END = "/* STREAMFORGE_MAIN_WORKER_PID_LINES_V1438:fn:end */"
NODE_FN_BEGIN = "/* STREAMFORGE_NODE_WORKER_PID_LINES_V1438:fn:begin */"
NODE_FN_END = "/* STREAMFORGE_NODE_WORKER_PID_LINES_V1438:fn:end */"

HARNESS = r"""
const A=(c,m)=>{if(!c){console.error('FAIL: '+m);process.exit(1)}};
const pts=[
 {time:1,workers:{pools:[{pool:'127.0.0.1:8810'}],totals:{alive:5,busy:2},rows:[[4242,0,2]]}},
 {time:2,workers:{pools:[{pool:'127.0.0.1:8810'}],totals:{alive:6,busy:3},rows:[[4242,0,3]]}},
 {time:3,workers:{pools:[{pool:'127.0.0.1:8810'}],totals:{alive:4,busy:1},rows:[[4243,0,1],[4242,0,0]]}}
];
const s=buildPidSeries(pts,12);
A(s.length===2,'two pid series, got '+s.length);
A(s[0].pid===4243,'last-sample pid first, got '+s[0].pid);
A(s[1].pid===4242,'older pid second, got '+s[1].pid);
A(s[0].name==='PID 4243 · panel','pid label, got '+s[0].name);
A(s[1].name==='PID 4242 · panel','pid label 2, got '+s[1].name);
A(s[0].color.startsWith('hsl('),'per-PID hsl color, got '+s[0].color);
A(s[1].color!==s[0].color&&s[1].color.startsWith('hsl('),'distinct per-PID colors, got '+s[1].color);
A(s[0].values.join()===',,1','gap values, got '+s[0].values.join());
A(s[1].values.join()==='2,3,0','values, got '+s[1].values.join());
const cap1=buildPidSeries(pts,1);
A(cap1.length===2,'cap argument ignored (uncapped), got '+JSON.stringify(cap1.map(x=>x.pid)));
A(buildPidSeries([],12).length===0,'empty points -> no pid series');

const w=buildWorkerSeries(pts);
A(w.length===4,'worker series = pid+pid+alive+busy, got '+w.length+' '+JSON.stringify(w.map(x=>x.name)));
A(w[0].name==='PID 4243 · panel','pid series first, got '+w[0].name);
A(w[1].name==='PID 4242 · panel','second pid series, got '+w[1].name);
A(w[2].name==='Total alive','third series Total alive, got '+w[2].name);
A(w[3].name==='Total busy','fourth series Total busy, got '+w[3].name);
A(w[0].values.join()===',,1','pid 4243 values, got '+w[0].values.join());
A(w[1].values.join()==='2,3,0','pid 4242 values, got '+w[1].values.join());
A(w[0].color.startsWith('hsl(')&&w[0].color!==w[1].color,'per-PID series colors');
A(w[0].fill==='rgba(0,0,0,0)'&&w[1].fill==='rgba(0,0,0,0)','pid fill transparent');
A(w.filter(x=>x.name.startsWith('PID ')).every(x=>x.fill==='rgba(0,0,0,0)'),'all pid entries transparent fill');
A(w[2].values.join()==='5,6,4','Total alive values, got '+w[2].values.join());
A(w[2].totalsOrder===2,'Total alive totalsOrder 2, got '+w[2].totalsOrder);
A(w[3].values.join()==='2,3,1','Total busy values, got '+w[3].values.join());
A(w[3].totalsOrder===1,'Total busy totalsOrder 1, got '+w[3].totalsOrder);
A(w[3].peak===true,'Total busy peak:true');
for(const x of w){
  if(x.name.indexOf(' alive')>=0)A(x.name==='Total alive','unexpected alive series '+x.name);
  if(x.name.indexOf(' busy')>=0)A(x.name==='Total busy','unexpected busy series '+x.name);
}

hiddenWorkers.add(4242);
const wHidden=buildWorkerSeries(pts);
A(wHidden.length===3,'hidden pid removed, got '+wHidden.length);
A(!wHidden.some(x=>x.name==='PID 4242 · panel'),'hidden pid omitted');
A(wHidden.some(x=>x.name==='Total alive')&&wHidden.some(x=>x.name==='Total busy'),'totals kept while hidden');
hiddenWorkers.delete(4242);
const wRestored=buildWorkerSeries(pts);
A(wRestored.length===4&&wRestored.some(x=>x.name==='PID 4242 · panel'),'pid restored after unhide');

const legacy=[
 {time:1,workers:{pools:[{pool:'127.0.0.1:8810'}],totals:{alive:2,busy:1}}},
 {time:2,workers:{pools:[{pool:'127.0.0.1:8810'}],totals:{alive:3,busy:2}}}
];
const wLegacy=buildWorkerSeries(legacy);
A(wLegacy.length===2,'legacy rows -> two totals, got '+wLegacy.length+' '+JSON.stringify(wLegacy.map(x=>x.name)));
A(wLegacy[0].name==='Total alive'&&wLegacy[1].name==='Total busy','legacy totals order');
A(wLegacy[0].values.join()==='2,3'&&wLegacy[1].values.join()==='1,2','legacy totals values');
console.log('OK');
"""


def extract_chart_source(text, decl):
    """Extract formatDashboardAxisTime..sync helpers + the chart fn via brace scan."""
    start = text.find("const formatDashboardAxisTime=")
    d = text.find(decl, start) if start >= 0 else -1
    body = text.find("=>{", d) if d >= 0 else -1
    if body < 0:
        return ""
    depth, quote, esc, end = 0, None, False, -1
    for p in range(body + 2, len(text)):
        ch = text[p]
        if quote:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == quote:
                quote = None
            continue
        if ch in "`'\"":
            quote = ch
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = p
                break
    if end < 0:
        return ""
    return text[start:end + 1]


# Empirical draw harness: run the shipped chart fn with a stub canvas/context
# that records moveTo/lineTo per path, against values [2,3,null,null,1], and
# assert a null gap breaks the stroke (pen-up) instead of dipping to baseline.
DRAW_HARNESS = r"""
const A=(c,m)=>{if(!c){console.error('FAIL: '+m);process.exit(1)}};
const paths={strokes:[],fills:[]};
let cur=null;
const ctx={font:'',fillStyle:'',strokeStyle:'',lineWidth:1,
  clearRect(){},fillRect(){},strokeRect(){},fillText(){},arc(){},setLineDash(){},
  createLinearGradient(){return {addColorStop(){}}},
  beginPath(){cur=[]},
  moveTo(x,y){cur.push(['m',x,y])},
  lineTo(x,y){cur.push(['l',x,y])},
  closePath(){},
  stroke(){paths.strokes.push(cur);cur=[]},
  fill(){paths.fills.push(cur);cur=[]}};
const canvas={width:0,height:0,getBoundingClientRect:()=>({width:720,height:300}),getContext:()=>ctx};
const document={documentElement:{dataset:{theme:'dark'}}};
const values=[2,3,null,null,1];
const points=values.map((v,i)=>({time:i+1}));
FN_NAME(canvas,points,[{name:'PID 1',values,color:'#4f8fe8',fill:'rgba(0,0,0,0)'}],'users');
const w=720,h=300,L=Math.max(56,Math.min(72,Math.round(w*.055))),R=18,T=18,B=54,pw=w-L-R,ph=h-T-B;
const count=values.length;
const max=Math.max(1,...values);
const tx=i=>L+(count<2?0:i*pw/(count-1)),ty=v=>T+ph-(Number(v)||0)*ph/max;
const baseline=T+ph;
const allOps=[].concat(...paths.strokes,...paths.fills);
for(const i of [2,3]){
  const x=tx(i);
  const dip=allOps.some(o=>o[0]==='l'&&Math.abs(o[1]-x)<1e-6&&Math.abs(o[2]-baseline)<1e-6);
  A(!dip,'lineTo dips to baseline (value-0 y) at null index '+i);
}
const seriesStroke=paths.strokes.find(p=>p.some(o=>o[0]==='m'&&Math.abs(o[1]-tx(0))<1e-6&&Math.abs(o[2]-ty(values[0]))<1e-6));
A(!!seriesStroke,'series stroke path located');
const moves=seriesStroke.filter(o=>o[0]==='m');
A(moves.length>=2,'stroke must break the line (pen-up) across the gap, moveTo count '+moves.length);
A(Math.abs(moves[1][1]-tx(4))<1e-6&&Math.abs(moves[1][2]-ty(1))<1e-6,'pen-up must restart at first non-null after the gap');
A(seriesStroke.some(o=>o[0]==='l'&&Math.abs(o[1]-tx(1))<1e-6&&Math.abs(o[2]-ty(3))<1e-6),'non-null run stays a continuous lineTo');
A(paths.fills.length===1,'one fill() per series, got '+paths.fills.length);
const fillDip=paths.fills.flat().some(o=>o[0]==='l'&&[2,3].some(i=>Math.abs(o[1]-tx(i))<1e-6&&Math.abs(o[2]-baseline)<1e-6));
A(!fillDip,'fill must not reach the baseline across the gap');
console.log('OK');
"""


def run_draw_harness(node_bin, label, text, decl, fn_name):
    if not node_bin:
        check(f"gap pen-up draw harness ({label})", False, "node not on PATH")
        return
    src = extract_chart_source(text, decl)
    if not src or decl not in src:
        check(f"gap pen-up draw harness ({label})", False,
              f"could not extract {decl} source")
        return
    code = src + "\n" + DRAW_HARNESS.replace("FN_NAME", fn_name)
    tmp_path = ""
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False,
                                         encoding="utf-8") as handle:
            handle.write(code)
            tmp_path = handle.name
        proc = run([node_bin, tmp_path])
        check(f"gap pen-up draw harness ({label})", proc.returncode == 0,
              (proc.stdout + proc.stderr)[-800:])
    finally:
        if tmp_path:
            os.unlink(tmp_path)


def check_legend_render_view(label, text):
    """Regression pin for the v14.38 preview bug: every legend toggle path
    must re-render via render(view()), never a bare render()."""
    for op in ("hiddenWorkers.add(", "hiddenWorkers.delete("):
        hits = list(re.finditer(re.escape(op), text))
        check(f"{label} {op} present", bool(hits), op)
        for m in hits:
            tail = text[m.end():m.end() + 160]
            check(f"{label} {op} followed by render(view())",
                  "render(view())" in tail, tail[:90])


def run_fn_harness(node_bin, label, text, begin, end):
    if not node_bin:
        check(f"node harness worker lines ({label})", False, "node not on PATH")
        return
    if begin not in text or end not in text:
        check(f"node harness worker lines ({label})", False, "fn markers missing")
        return
    fn_src = text.split(begin, 1)[1].split(end, 1)[0]
    code = "const hiddenWorkers=new Set();\n" + fn_src + "\n" + HARNESS
    tmp_path = ""
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False,
                                         encoding="utf-8") as handle:
            handle.write(code)
            tmp_path = handle.name
        proc = run([node_bin, tmp_path])
        check(f"node harness worker lines ({label})", proc.returncode == 0,
              (proc.stdout + proc.stderr)[-800:])
    finally:
        if tmp_path:
            os.unlink(tmp_path)


def main():
    # --- 1. Main dashboard.html ------------------------------------------
    html = (ROOT / "app" / "templates" / "dashboard.html").read_text(encoding="utf-8")
    check("main html pid grid absent", "data-worker-pid-grid" not in html)
    article = article_containing(html, "data-worker-history")
    check("main workers article extracted", bool(article))
    check("main series legend inside workers article",
          "data-worker-series-legend" in article, article[-300:])

    # --- 2. Main style.css ------------------------------------------------
    style = (ROOT / "app" / "static" / "style.css").read_text(encoding="utf-8")
    for token in (".worker-pid-grid", ".worker-pid-card", ".worker-pid-empty"):
        check(f"css absent: {token}", token not in style, token)
    for token in (
        ".worker-series-legend",
        ".worker-series-item",
        ".is-hidden",
        "STREAMFORGE_MAIN_WORKER_PID_LINES_V1438",
    ):
        check(f"css present: {token}", token in style, token)
    check("css braces balanced", style.count("{") == style.count("}"),
          f"{style.count('{')} vs {style.count('}')}")
    check("css workers full-width rule",
          ".metrics-history-grid [data-worker-history]{grid-column:1/-1}" in style,
          ".metrics-history-grid [data-worker-history]")
    check("css workers-busy rule", ".metrics-legend .workers-busy" in style)
    check("css workers-alive rule", ".metrics-legend .workers-alive" in style)

    # --- 3. Main dashboard.js --------------------------------------------
    js = (ROOT / "app" / "static" / "dashboard.js").read_text(encoding="utf-8")
    node_bin = shutil.which("node")
    if node_bin:
        proc = run([node_bin, "--check", "app/static/dashboard.js"])
        check("dashboard.js node --check", proc.returncode == 0,
              (proc.stderr or proc.stdout)[-400:])
    else:
        print("  skip dashboard.js node --check (node not on PATH)")
    for token in ("renderPidCharts", "drawPidChart", "pidCharts"):
        check(f"js absent: {token}", token not in js, token)
    for token in (
        "STREAMFORGE_MAIN_WORKER_PID_LINES_V1438",
        MAIN_FN_BEGIN,
        MAIN_FN_END,
        "renderWorkerSeriesLegend",
        "hiddenWorkers",
        "data-worker-series-legend",
        "worker-series-item",
        "is-hidden",
        "hiddenWorkers.add(",
        "hiddenWorkers.delete(",
        "renderWorkerSeriesLegend();",
        "buildPidSeries",
    ):
        check(f"js present: {token}", token in js, token)
    check_tooltip_guards("main", js)
    for token in (
        "STREAMFORGE_MAIN_WORKER_PID_CHARTS_V1437",
        "STREAMFORGE_WORKER_GRAPH_V1436",
        "buildWorkerSeries",
        "fillWorkerLegend",
        "workersZoom",
        "'peak '",
    ):
        check(f"js retained: {token}", token in js, token)
    check("js cpu fetch count == 1",
          js.count("fetch(root.dataset.endpoint") == 1,
          js.count("fetch(root.dataset.endpoint"))
    check("js workers endpoint attr present",
          "root.dataset.workersEndpoint" in js)
    check("js workers fetch count == 1",
          js.count("fetch(root.dataset.workersEndpoint") == 1,
          js.count("fetch(root.dataset.workersEndpoint"))

    # --- 4. Node panel html/CSS/js --------------------------------------
    source = (ROOT / "node_agent" / "app.py").read_text(encoding="utf-8")
    check("node html pid grid attr absent",
          "data-node-worker-pid-grid" not in source)
    check("node html pid grid class absent",
          "node-worker-pid-grid" not in source)
    narticle = article_containing(source, "data-node-worker-history")
    check("node workers article extracted", bool(narticle))
    check("node series legend inside workers article",
          "data-node-worker-series-legend" in narticle, narticle[-300:])
    check("node legend busy span present",
          'data-node-legend-value="workers-busy"' in narticle)
    check("node legend alive span present",
          'data-node-legend-value="workers-alive"' in narticle)
    check("node css pid rules absent", ".node-worker-pid-" not in source)
    for token in (
        ".node-worker-series-legend{{",
        ".node-worker-series-item{{",
        ".node-worker-series-item.is-hidden{{",
    ):
        check(f"node css present: {token}", token in source, token)
    check("node css workers full-width rule",
          ".node-metrics-history [data-node-worker-history]{{grid-column:1/-1}}" in source,
          ".node-metrics-history [data-node-worker-history]")
    for token in ("renderPidCharts", "drawPidChart", "pidCharts"):
        check(f"node js absent: {token}", token not in source, token)
    for token in (
        "STREAMFORGE_NODE_WORKER_PID_LINES_V1438",
        NODE_FN_BEGIN,
        NODE_FN_END,
        "renderWorkerSeriesLegend",
        "hiddenWorkers",
        "data-node-worker-series-legend",
        "node-worker-series-item",
        "is-hidden",
        "hiddenWorkers.add(",
        "hiddenWorkers.delete(",
        "renderWorkerSeriesLegend();",
        "buildPidSeries",
    ):
        check(f"node js present: {token}", token in source, token)
    check_tooltip_guards("node", source)
    for token in (
        "STREAMFORGE_NODE_WORKER_PID_CHARTS_V1437",
        "STREAMFORGE_WORKER_GRAPH_V1436",
        "buildWorkerSeries",
        "fillWorkerLegend",
        "workersZoom",
        "'peak '",
    ):
        check(f"node js retained: {token}", token in source, token)
    check("node fetch workers-history count == 1",
          source.count("fetch('/panel/workers-history.json'") == 1,
          source.count("fetch('/panel/workers-history.json'"))

    # --- 5. Node python compiles -----------------------------------------
    proc = run([
        sys.executable, "-c",
        "import py_compile; py_compile.compile('node_agent/app.py', doraise=True)",
    ])
    check("node py_compile.compile", proc.returncode == 0,
          (proc.stderr or proc.stdout)[-400:])

    # --- 6. Fn-region node harness for both mirrors ----------------------
    run_fn_harness(node_bin, "main", js, MAIN_FN_BEGIN, MAIN_FN_END)
    run_fn_harness(node_bin, "node", source, NODE_FN_BEGIN, NODE_FN_END)

    # --- 7. Gap pen-up rendering + legend render(view()) regression pins --
    # Finding 1: a null PID value must break the line (pen-up), not draw a
    # dip to the baseline. Run the shipped chart fn with a stub context.
    run_draw_harness(node_bin, "main", js, "const chart=", "chart")
    run_draw_harness(node_bin, "node", source, "const historyChart=",
                     "historyChart")

    # Finding 2: legend toggles must re-render via render(view()) — a bare
    # render() was the worst preview bug (TypeError on legend click).
    check_legend_render_view("main", js)
    check_legend_render_view("node", source)
    m = re.search(r"render\(\)", js)
    check("main chart script has no bare render()", m is None,
          m.group(0) if m else "")
    # Node mirror: scope the negative to the dashboard chart script region
    # (historyChart line through the script's closing tag) — the only bare
    # render() elsewhere in app.py is the unrelated video-player function.
    hidx = source.find("const historyChart=")
    nstart = source.rfind("\n", 0, hidx) + 1 if hidx >= 0 else -1
    nend = source.find("</script>", hidx) if hidx >= 0 else -1
    nregion = source[nstart:nend] if 0 <= nstart < nend else ""
    m = re.search(r"render\(\)", nregion)
    check("node chart script region has no bare render()",
          bool(nregion) and m is None,
          (m.group(0) if m else "region not found"))

    if failures:
        print(f"FAIL: v14.38 worker lines frontend — {len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.38 worker lines frontend")


if __name__ == "__main__":
    main()
