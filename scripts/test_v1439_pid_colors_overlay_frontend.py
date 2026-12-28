#!/usr/bin/env python3
"""v14.39: per-PID colors, uncapped series, floating all-rows tooltip (RED first).

Three contracts, both mirrors (Main dashboard.js + Node panel inline JS):

1. buildPidSeries returns EVERY worker PID seen in the span (no 12-cap) with
   a distinct, deterministic, per-PID color (golden-angle hsl) — a pure
   function of the PID, invariant to which other PIDs are present.
2. chart()/historyChart() on the workers canvas opt into a floating HTML
   overlay that lists every non-null series row at the hover index — no
   `… +N more` — while the other five charts keep the capped canvas box.
3. The overlay hides on hover-out and when the message fns clear the canvas.

buildPidSeries is extracted from the V1438 fn markers; chart/historyChart
and the message fns are extracted decl-based (the v14.38 extract_chart_source
brace-scan pattern) because chart/workerMessage/historyChart/chartMessage
live OUTSIDE the marker regions (pre-flight ruling in the SDD ledger).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Reuse the proven brace-scan extractor from the v14.38 test (same directory,
# module has no side effects at import).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_v1438_worker_lines_frontend import extract_chart_source  # noqa: E402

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


MAIN_JS = ROOT / "app" / "static" / "dashboard.js"
NODE_PY = ROOT / "node_agent" / "app.py"

MAIN_FN_BEGIN = "/* STREAMFORGE_MAIN_WORKER_PID_LINES_V1438:fn:begin */"
MAIN_FN_END = "/* STREAMFORGE_MAIN_WORKER_PID_LINES_V1438:fn:end */"
NODE_FN_BEGIN = "/* STREAMFORGE_NODE_WORKER_PID_LINES_V1438:fn:begin */"
NODE_FN_END = "/* STREAMFORGE_NODE_WORKER_PID_LINES_V1438:fn:end */"

# --- Fixture (exact, both mirrors) -----------------------------------------
# 5 points; last point = PIDs 101..112 alive; 113/114/115 present at t0 only;
# 116 present t0,t1, absent t2, present t3,t4 -> 16 unique PIDs total.
POOLS = ["127.0.0.1:8800", "127.0.0.1:8811", "127.0.0.1:8821", "127.0.0.1:8810"]


def active(pid, t):
    return ((pid + t) % 5) + 1


def pid_fixture():
    points = []
    for t in range(1, 6):
        rows = []
        if t == 1:
            for pid in (113, 114, 115):
                rows.append([pid, 1, active(pid, t)])
        if t in (1, 2, 4, 5):
            rows.append([116, 1, active(116, t)])
        for pid in range(101, 113):
            pool = 0 if pid == 101 else (2 if pid == 102 else 1)
            rows.append([pid, pool, active(pid, t)])
        points.append({
            "time": t,
            "workers": {
                "pools": [{"pool": p} for p in POOLS],
                "totals": {"alive": len(rows), "busy": 2},
                "rows": rows,
            },
        })
    return points


def single_fixture():
    """Fixture where 101 is the only PID — pins color as a pure fn of pid."""
    return [{
        "time": 1,
        "workers": {
            "pools": [{"pool": p} for p in POOLS],
            "totals": {"alive": 1, "busy": 1},
            "rows": [[101, 0, active(101, 1)]],
        },
    }]


# --- buildPidSeries harness -------------------------------------------------

BUILD_DRIVER = r"""
const pts=FIXTURE;
const single=SINGLE;
const s1=buildPidSeries(pts);
const s2=buildPidSeries(pts);
const one=buildPidSeries(single);
const g=pid=>{const x=s1.find(v=>v.pid===pid);return x?x.values:null};
const n=pid=>{const x=s1.find(v=>v.pid===pid);return x?x.name:null};
console.log(JSON.stringify({count:s1.length,
 colors:s1.map(x=>x.color),colors2:s2.map(x=>x.color),
 pids:s1.map(x=>x.pid),v116:g(116),v113:g(113),
 n101:n(101),n112:n(112),
 c101:(s1.find(x=>x.pid===101)||{}).color,
 c101s:(one.find(x=>x.pid===101)||{}).color}));
"""


def run_build_pid_series(node_bin, label, text, begin, end):
    if not node_bin:
        check(f"buildPidSeries harness ({label})", False, "node not on PATH")
        return None
    if begin not in text or end not in text:
        check(f"buildPidSeries harness ({label})", False, "fn markers missing")
        return None
    fn_src = text.split(begin, 1)[1].split(end, 1)[0]
    driver = (BUILD_DRIVER
              .replace("FIXTURE", json.dumps(pid_fixture()))
              .replace("SINGLE", json.dumps(single_fixture())))
    code = fn_src + "\n" + driver
    tmp_path = ""
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False,
                                         encoding="utf-8") as handle:
            handle.write(code)
            tmp_path = handle.name
        proc = run([node_bin, tmp_path])
        if proc.returncode != 0:
            check(f"buildPidSeries harness ({label})", False,
                  (proc.stdout + proc.stderr)[-800:])
            return None
        line = [x for x in proc.stdout.splitlines() if x.strip()][-1]
        return json.loads(line)
    except (json.JSONDecodeError, IndexError) as exc:
        check(f"buildPidSeries harness ({label})", False, str(exc))
        return None
    finally:
        if tmp_path:
            os.unlink(tmp_path)


def check_build(node_bin, label, text, begin, end):
    data = run_build_pid_series(node_bin, label, text, begin, end)
    if data is None:
        return
    colors = data.get("colors") or []
    check(f"{label} uncapped: count == 16",
          data.get("count") == 16, f"got {data.get('count')}")
    check(f"{label} unique colors: 16 distinct",
          len(colors) == 16 and len(set(colors)) == 16,
          f"{len(set(colors))} distinct of {len(colors)}: {colors[:6]}")
    check(f"{label} color format: every color startswith hsl(",
          bool(colors) and all(isinstance(c, str) and c.startswith("hsl(")
                               for c in colors),
          str(colors[:4]))
    check(f"{label} deterministic: two runs identical",
          colors == (data.get("colors2") or []), "run2 differs")
    check(f"{label} pure per pid: color(101) fixture-invariant",
          bool(data.get("c101")) and data.get("c101") == data.get("c101s"),
          f"full={data.get('c101')} single={data.get('c101s')}")
    check(f"{label} gap semantics: values(116) == [3,4,null,1,2]",
          data.get("v116") == [3, 4, None, 1, 2], str(data.get("v116")))
    v113 = data.get("v113") or []
    check(f"{label} early death: values(113) starts 5, ends null",
          len(v113) == 5 and v113[0] == 5 and v113[-1] is None,
          str(v113))
    check(f"{label} name(101) == 'PID 101 · control'",
          data.get("n101") == "PID 101 · control", str(data.get("n101")))
    check(f"{label} name(112) == 'PID 112 · public'",
          data.get("n112") == "PID 112 · public", str(data.get("n112")))


# --- Overlay harness --------------------------------------------------------

OVERLAY_PRELUDE = r"""
const fillTexts=[];
let curCanvas=null;
const freshEl=()=>({style:{cssText:'',display:''},innerHTML:'',appendChild(){}});
const document={documentElement:{dataset:{theme:'dark'}},
  createElement:()=>freshEl(),querySelector:()=>null,querySelectorAll:()=>[]};
const root={querySelector:()=>curCanvas};
let nodeCanvases=[];
"""

OVERLAY_DRIVER = r"""
const mkCard=()=>({style:{},clientWidth:900,clientHeight:600,child:null,
  appendChild(el){this.child=el}});
const mkCtx=()=>({font:'',fillStyle:'',strokeStyle:'',lineWidth:1,
  clearRect(){},fillRect(){},strokeRect(){},
  fillText(t){fillTexts.push(String(t))},
  arc(){},setLineDash(){},
  createLinearGradient(){return {addColorStop(){}}},
  beginPath(){},moveTo(){},lineTo(){},closePath(){},stroke(){},fill(){}});
const mkCanvas=ds=>{const ctx=mkCtx(),card=mkCard();
  return {width:0,height:0,offsetLeft:0,offsetTop:0,dataset:ds,
    getBoundingClientRect:()=>({width:720,height:300}),
    getContext:()=>ctx,closest:sel=>sel===CARD_SEL?card:null}};
const points=[1,2,3,4,5].map(t=>({time:t}));
const series=[];
for(let i=0;i<19;i++)series.push({name:'PID '+(201+i)+' · public',
  values:[1,2,3,4,5].map(v=>v+(i%3)),color:'#c'+i,fill:'rgba(0,0,0,0)'});
series[9].values[2]=null;
series.push({name:'Total alive',values:[19,19,18,19,19],color:'#8fa3b8',
  fill:'rgba(143,163,184,.14)',totalsOrder:2});
series.push({name:'Total busy',values:[3,4,2,5,3],color:'#e2e8f0',
  fill:'rgba(226,232,240,.18)',totalsOrder:1,peak:true});
const hdr=formatDashboardTooltipTime(new Date(points[2].time*1000));
function caseRun(ds,theme,hover){
  document.documentElement.dataset.theme=theme;
  fillTexts.length=0;
  curCanvas=mkCanvas(ds);
  FN_NAME(curCanvas,points,series,'users',hover);
  const tip=curCanvas._sfTip||null;
  return {html:tip?String(tip.innerHTML):'',
    display:tip&&tip.style?String(tip.style.display):null,
    tip:!!tip,fill:fillTexts.slice(),canvas:curCanvas};
}
const w=caseRun(DS_WORKERS,'dark',2);
fillTexts.length=0;
FN_NAME(w.canvas,points,series,'users',-1);
const negSame=!w.canvas._sfTip||String(w.canvas._sfTip.style.display)==='none';
const light=caseRun(DS_WORKERS,'light',2);
const res=caseRun(DS_RESOURCES,'dark',2);
document.documentElement.dataset.theme='dark';
fillTexts.length=0;
curCanvas=mkCanvas(DS_WORKERS);
FN_NAME(curCanvas,points,series,'users',2);
const shown=!!curCanvas._sfTip&&String(curCanvas._sfTip.style.display)!=='none';
nodeCanvases=[curCanvas];
MSG_CALL
const hidden=!!curCanvas._sfTip&&String(curCanvas._sfTip.style.display)==='none';
const pick=o=>({html:o.html,display:o.display,tip:o.tip,fill:o.fill});
console.log(JSON.stringify({w:pick(w),negSame,light:pick(light),
  res:pick(res),hdr,shown,hidden}));
"""


def extract_statement(text, decl):
    """Extract one `const NAME=...=>{...}` statement (expr-body arrows too).

    Needed for the message fns: chartMessage's body is
    `text=>nodeCanvases.forEach(canvas=>{...});` — a bare brace scan from the
    first `=>{` would stop at the callback and drop the closing `);`.
    """
    d = text.find(decl)
    if d < 0:
        return ""
    body = text.find("=>{", d)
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
    stmt_end = end + 1
    if text[stmt_end:stmt_end + 1] == ")":
        stmt_end += 1
    if text[stmt_end:stmt_end + 1] == ";":
        stmt_end += 1
    return text[d:stmt_end]


def run_overlay(node_bin, label, text, decl, msg_decl,
                ds_workers, ds_resources, msg_call, card_sel):
    if not node_bin:
        check(f"overlay harness ({label})", False, "node not on PATH")
        return None
    src = extract_chart_source(text, decl)
    if not src or decl not in src:
        check(f"overlay harness ({label})", False,
              f"could not extract {decl} source")
        return None
    msg = extract_statement(text, msg_decl)
    if not msg or msg_decl not in msg:
        check(f"overlay harness ({label})", False,
              f"could not extract {msg_decl} statement")
        return None
    driver = (OVERLAY_PRELUDE + "\n" + src + "\n" + msg + "\n" + OVERLAY_DRIVER
              .replace("FN_NAME", decl.rstrip("=").replace("const ", ""))
              .replace("DS_WORKERS", ds_workers)
              .replace("DS_RESOURCES", ds_resources)
              .replace("MSG_CALL", msg_call)
              .replace("CARD_SEL", card_sel))
    tmp_path = ""
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False,
                                         encoding="utf-8") as handle:
            handle.write(driver)
            tmp_path = handle.name
        proc = run([node_bin, tmp_path])
        if proc.returncode != 0:
            check(f"overlay harness ({label})", False,
                  (proc.stdout + proc.stderr)[-800:])
            return None
        line = [x for x in proc.stdout.splitlines() if x.strip()][-1]
        return json.loads(line)
    except (json.JSONDecodeError, IndexError) as exc:
        check(f"overlay harness ({label})", False, str(exc))
        return None
    finally:
        if tmp_path:
            os.unlink(tmp_path)


EXPECTED_ROWS = ([f"PID {201 + i} · public" for i in range(19) if i != 9]
                 + ["Total alive", "Total busy"])
NULL_ROW = "PID 210 · public"


def rows_complete(html):
    return all(name in html for name in EXPECTED_ROWS) and NULL_ROW not in html


def check_overlay(node_bin, label, text, decl, msg_decl,
                  ds_workers, ds_resources, msg_call, card_sel):
    data = run_overlay(node_bin, label, text, decl, msg_decl,
                       ds_workers, ds_resources, msg_call, card_sel)
    if data is None:
        return
    w = data.get("w") or {}
    check(f"{label} overlay rows complete: all 20 rows, null PID absent, "
          f"no 'more'",
          rows_complete(str(w.get("html", ""))) and "more" not in str(w.get("html", "")),
          str(w.get("html", ""))[:300])
    fill = w.get("fill") or []
    check(f"{label} overlay path: no canvas fillText ends with 'more'",
          not any(str(t).endswith("more") for t in fill),
          str([t for t in fill if str(t).endswith("more")][:2]))
    check(f"{label} hide on hover=-1 (same canvas)",
          bool(data.get("negSame")), "overlay stayed visible")
    light = data.get("light") or {}
    hdr = str(data.get("hdr", ""))
    check(f"{label} light theme: all 20 rows + tooltip-time header",
          rows_complete(str(light.get("html", ""))) and hdr
          and hdr in str(light.get("html", "")),
          str(light.get("html", ""))[:300])
    res = data.get("res") or {}
    check(f"{label} canvas branch preserved (resources): box header drawn, "
          f"overlay hidden",
          hdr in [str(t) for t in (res.get("fill") or [])]
          and (not res.get("tip") or res.get("display") == "none"),
          f"tip={res.get('tip')} display={res.get('display')}")
    check(f"{label} message fn hides overlay",
          bool(data.get("shown")) and bool(data.get("hidden")),
          f"shown={data.get('shown')} hidden={data.get('hidden')}")


def main():
    node_bin = shutil.which("node")
    js = MAIN_JS.read_text(encoding="utf-8")
    source = NODE_PY.read_text(encoding="utf-8")

    # --- 1. buildPidSeries: uncapped + per-PID colors (both mirrors) -------
    check_build(node_bin, "main", js, MAIN_FN_BEGIN, MAIN_FN_END)
    check_build(node_bin, "node", source, NODE_FN_BEGIN, NODE_FN_END)

    # --- 2. call sites must not pass the old 12-cap ------------------------
    cap_pat = re.compile(r"buildPidSeries\([^)]*,\s*12\s*\)")
    for label, text in (("main", js), ("node", source)):
        m = cap_pat.search(text)
        check(f"{label} call sites uncapped: no buildPidSeries(...,12)",
              m is None, m.group(0) if m else "")

    # --- 3. overlay: floating all-rows tooltip (both mirrors) --------------
    check_overlay(node_bin, "main", js, "const chart=",
                  "const workerMessage=",
                  "{metricChart:'workers'}", "{metricChart:'resources'}",
                  "workerMessage('No history yet');",
                  "'.metrics-chart-card'")
    check_overlay(node_bin, "node", source, "const historyChart=",
                  "const chartMessage=",
                  "{nodeMetricChart:'workers'}", "{nodeMetricChart:'resources'}",
                  "chartMessage('No history yet');",
                  "'[data-node-worker-history]'")

    # --- 3b. both overlay helpers must anchor to the card that WRAPS the
    # workers canvas (a wrong selector silently falls back to the capped
    # canvas box — the live-node regression caught2026-12-29) -------------
    for label, text, sel in (("main", js, ".metrics-chart-card"),
                             ("node", source, "[data-node-worker-history]")):
        for helper in ("const sfOverlayBox=", "const sfRenderOverlay="):
            h = extract_statement(text, helper)
            check(f"{label} {helper.rstrip('=')} anchors at {sel}",
                  bool(h) and f"closest('{sel}')" in h,
                  (h or "not extracted")[:160])
    # The node workers status card is a DIFFERENT element (sibling); the
    # chart helpers must not anchor there.
    node_box = extract_statement(source, "const sfOverlayBox=") or ""
    node_render = extract_statement(source, "const sfRenderOverlay=") or ""
    check("node overlay helpers do not use [data-node-workers-card]",
          "[data-node-workers-card]" not in node_box
          and "[data-node-workers-card]" not in node_render,
          "status-card selector leaked into chart helpers")

    # --- 4. mirror parity: opt-in token + pidColor + _sfTip cache ----------
    for label, text, token in (
        ("main", js, "dataset.metricChart"),
        ("node", source, "dataset.nodeMetricChart"),
    ):
        check(f"{label} opt-in token present: {token}", token in text, token)
    for label, text in (("main", js), ("node", source)):
        check(f"{label} pidColor present", "pidColor" in text, "pidColor")
        check(f"{label} _sfTip cache present", "_sfTip" in text, "_sfTip")

    if failures:
        print(f"FAIL: v14.39 pid colors overlay frontend — "
              f"{len(failures)} failure(s)")
        raise SystemExit(1)
    print("PASS: v14.39 pid colors overlay frontend")


if __name__ == "__main__":
    main()
