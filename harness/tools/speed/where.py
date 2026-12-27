"""Where the time goes: each journey on a slow phone, whole, and then with one thing taken away at a time.

    python where.py STATE.json BASE [RUNS]      JOURNEYS=make,studio,flip,home,gallery,homeback,galleryback  KINDS=slow,net,cpu  WARM=0,1

First ink (make, studio, flip) and a drawing on the page (home, gallery) are read off the screen (firstink.py's own film).
"""
import base64, io, json, os, statistics, sys, time
STATEF, BASE = sys.argv[1], sys.argv[2]
RUNS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
sys.argv = ["firstink.py", STATEF, BASE, str(RUNS)]
sys.path.insert(0, os.environ.get("TOOLS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
import firstink as fi
from PIL import Image
from playwright.sync_api import sync_playwright
J = [j for j in os.environ.get("JOURNEYS", "make,studio,flip,home,gallery").split(",") if j]
KINDS = [k for k in os.environ.get("KINDS", "slow,net,cpu").split(",") if k]
WARMS = [int(w) for w in os.environ.get("WARM", "0,1").split(",")]
# latency ms, Mbps (0 none), CPU slowdown
PROF = {"slow": (150, 1.6, 4), "net": (150, 1.6, 1), "cpu": (0, 0, 4), "trips": (150, 0, 1), "fast": (0, 0, 1), "mid": (100, 5, 2)}
OUT = os.environ.get("OUT")
WHO = os.environ.get("WHO", "owner")
INFO = """() => { const n = performance.getEntriesByType('navigation')[0] || {}, rs = performance.getEntriesByType('resource');
  const p = {}; performance.getEntriesByType('paint').forEach(e => p[e.name] = Math.round(e.startTime));
  return { origin: performance.timeOrigin, html: { start: Math.round(n.requestStart||0), first: Math.round(n.responseStart||0), end: Math.round(n.responseEnd||0), kb: Math.round((n.encodedBodySize||0)/102.4)/10, plain: Math.round((n.decodedBodySize||0)/1024) },
   fcp: p['first-contentful-paint'] || null, fp: p['first-paint'] || null, dcl: Math.round(n.domContentLoadedEventEnd||0), load: Math.round(n.loadEventEnd||0), interactive: Math.round(n.domInteractive||0),
   boot: window.__bootAt || null, lcp: window.__lcp || null,
   files: rs.map(e => [e.name.replace(location.origin,'').split('?')[0], e.initiatorType, Math.round(e.startTime), Math.round(e.responseStart||0), Math.round(e.responseEnd), e.encodedBodySize, e.transferSize]) }; }"""
INIT = """(() => { let v; const at = window.__bootAt = {};
  try { Object.defineProperty(window, '__skriblBoot', { configurable: true, get: () => v,
    set: (x) => { v = x; if (x) for (const k of Object.keys(x)) if (x[k] && !(k in at)) at[k] = Math.round(performance.now()); } }); } catch (e) {}
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lcp = { at: Math.round(e.startTime), el: (e.element && (e.element.className && e.element.className.baseVal === undefined ? e.element.tagName + '.' + e.element.className : e.element.tagName)) || '', url: (e.url || '').split('/').slice(-1)[0].split('?')[0] }; }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch (e) {}
})()"""

def cond(cdp, kind):
    lat, mbps, cpu = PROF[kind]
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": lat, "downloadThroughput": mbps * 1048576 / 8 if mbps else -1, "uploadThroughput": 750 * 1024 / 8 if mbps else -1})
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": cpu})

def ctx_for(b):
    ph = dict(fi.PHONE)
    c = b.new_context(**ph)
    c.add_cookies(fi.STATE["people"][WHO]["cookies"])
    c.add_init_script(INIT)
    return c

EDIT = {"make": "/skribl-pad?compose=1", "studio": "/skribl-pad", "flip": "/flip?compose=1"}
def warm_up(ctx, *paths):
    for path in paths:
        p = ctx.new_page(); p.goto(BASE + path, wait_until="load"); p.wait_for_timeout(2500); p.close()

def ink(b, name, kind, warm):
    ctx = ctx_for(b)
    if warm: warm_up(ctx, EDIT[name])
    page = ctx.new_page(); cdp = ctx.new_cdp_session(page)
    page.goto(BASE + {"make": "/", "flip": "/", "studio": "/studio"}[name], wait_until="load"); page.wait_for_timeout(1500)
    cond(cdp, kind)
    row = {"journey": name, "kind": kind, "warm": warm}
    if name in ("make", "flip"):
        x, y = fi.centre(page, "[data-make]:visible, .nav-make:visible, a[href$='/make']:visible")
        t0 = time.time(); fi.tap(cdp, x, y)
        page.wait_for_selector("#composeSheet:visible", timeout=20000); row["sheet"] = round(time.time() - t0, 2)
        x, y = fi.centre(page, "#composeSheet button, #composeSheet a, #composeSheet [role=button]", "Draw" if name == "make" else "Flip")
    else:
        x, y = fi.centre(page, "main a, main button", "Draw")
    paper = (200, 430, lambda px: fi.near(px, (246, 242, 234), 14) or fi.near(px, (13, 15, 20), 14))
    screen = fi.Screen(page); page.wait_for_timeout(250)
    t = time.time(); fi.tap(cdp, x, y)
    strokes = []; lat, mbps, cpu = PROF[kind]
    for k, (sx, sy) in enumerate(fi.SPOTS):
        page.wait_for_timeout(450 if kind in ("slow", "net") else 200)
        try:
            strokes.append((time.time(), sx, sy)); fi.finger(cdp, sx, sy, ms=90 if kind in ("slow", "net") else 60)
        except Exception as e:
            row["err"] = str(e)[:100]; break
    page.wait_for_timeout(2500)
    frames = screen.stop()
    row.update({k: v for k, v in fi.read(frames, t, strokes, paper).items() if k != "frames"})
    fr = [f for f in page.frames if "/skribl-pad" in f.url or "/flip" in f.url]
    if fr:
        info = fr[-1].evaluate(INFO); off = info["origin"] / 1000 - t
        row["asked"] = round(off, 2)
        row["info"] = info
    ctx.close(); return row

def pagesee(b, name, kind, warm):
    """home, gallery: by their address, nothing kept (warm: everything kept but the page). tab: a tap on the bar."""
    ctx = ctx_for(b); path = {"home": "/", "gallery": "/explore"}[name]
    if warm: warm_up(ctx, "/", "/explore")
    page = ctx.new_page(); page.goto("about:blank"); cdp = ctx.new_cdp_session(page); cond(cdp, kind)
    t = time.time(); page.goto(BASE + path, wait_until="load", timeout=90000); page.wait_for_timeout(2500)
    info = page.evaluate(INFO)
    row = {"journey": name, "kind": kind, "warm": warm, "info": info, "html": info["html"]["end"], "ttfb": info["html"]["first"], "fcp": info["fcp"], "lcp": info["lcp"], "dcl": info["dcl"], "load": info["load"],
           "kb": round((sum(f[6] for f in info["files"]) + info["html"]["kb"] * 1024) / 1024), "n": len(info["files"]) + 1}
    ctx.close(); return row

def tabbed(b, name, kind):
    """A tap on the bar's Gallery from Home, or Home from the Gallery, everything already kept: the walk of every day."""
    ctx = ctx_for(b); warm_up(ctx, "/", "/explore")
    page = ctx.new_page(); a, z = ("/explore", "/") if name == "hometab" else ("/", "/explore")
    page.goto(BASE + a, wait_until="load"); page.wait_for_timeout(1500); cdp = ctx.new_cdp_session(page); cond(cdp, kind)
    sel = "nav a[href='/']:visible, .bar a[href='/']:visible" if name == "hometab" else "nav a[href='/explore']:visible, .bar a[href='/explore']:visible"
    x, y = fi.centre(page, sel); t = time.time(); fi.tap(cdp, x, y)
    page.wait_for_url("**" + z, timeout=60000); page.wait_for_load_state("load"); page.wait_for_timeout(2000)
    info = page.evaluate(INFO); off = round((info["origin"] / 1000 - t) * 1000)
    row = {"journey": name, "kind": kind, "warm": 1, "info": info, "off": off, "ttfb": info["html"]["first"], "html": info["html"]["end"], "fcp": info["fcp"], "lcp": info["lcp"], "dcl": info["dcl"], "load": info["load"],
           "kb": round((sum(f[6] for f in info["files"]) + info["html"]["kb"] * 1024) / 1024), "n": len(info["files"]) + 1}
    ctx.close(); return row

rows = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--ignore-certificate-errors-spki-list=" + os.environ.get("SPKI", "")])
    for name in J:
        for warm in WARMS:
            for kind in KINDS:
                got = []
                for r in range(RUNS):
                    try:
                        row = tabbed(b, name, kind) if name.endswith("tab") else pagesee(b, name, kind, warm) if name in ("home", "gallery") else ink(b, name, kind, warm)
                    except Exception as e:  # noqa: BLE001
                        row = {"journey": name, "kind": kind, "warm": warm, "err": str(e)[:200]}
                    got.append(row); rows.append(row)
                def med(k):
                    v = [g[k] for g in got if isinstance(g.get(k), (int, float))]
                    return round(statistics.median(v), 2) if v else None
                def mi(f):
                    v = [f(g) for g in got if g.get("info")]
                    v = [x for x in v if isinstance(x, (int, float))]
                    return round(statistics.median(v)) if v else None
                if name in ("make", "studio", "flip"):
                    boot = "flip" if name == "flip" else "pad"
                    print(f"{name:7} warm={warm} {kind:5} ink {med('ink')} paper {med('paper')} stroke# {med('stroke')} sheet {med('sheet')} | page asked at {med('asked')}s; in the page: first byte {mi(lambda g: g['info']['html']['first'])} html in {mi(lambda g: g['info']['html']['end'])} ({mi(lambda g: g['info']['html']['kb'])} KB) painted {mi(lambda g: g['info']['fcp'])} ready {mi(lambda g: (g['info']['boot'] or {}).get(boot))} | each ink {[g.get('ink') for g in got]} err {[g.get('err') for g in got if g.get('err')]}", flush=True)
                else:
                    print(f"{name:11} warm={warm} {kind:5} first byte {med('ttfb')} html {med('html')} fcp {med('fcp')} lcp {mi(lambda g: (g['info']['lcp'] or {}).get('at'))} dcl {med('dcl')} load {med('load')} KB {med('kb')} files {med('n')} off {med('off')} | lcp is {[ (g.get('lcp') or {}).get('el') for g in got]} {[g.get('err') for g in got if g.get('err')]}", flush=True)
    b.close()
if OUT: json.dump(rows, open(OUT, "w"))
