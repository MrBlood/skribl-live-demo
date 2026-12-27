"""The owner's idea, measured beside the pencil's touch: python ahead.py STATE.json BASE [RUNS]
  app   the Home Screen app: opened (nothing kept, or everything of Home's kept and the Pad's files new since a deploy),
        its splash plays; it goes; a second's look; the pencil; Draw; first ink. And the splash's own frames.
  tab   a browser's tab on Home, settled: the pencil, Draw, first ink."""
import json, os, statistics, sys, time
STATEF, BASE = sys.argv[1], sys.argv[2]; RUNS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
sys.argv = ["firstink.py", STATEF, BASE, str(RUNS)]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import firstink as fi
from playwright.sync_api import sync_playwright
CASES = [c for c in os.environ.get("CASES", "app-first,app-again,tab").split(",") if c]
WAYS = [w for w in os.environ.get("WAYS", "none,touch,splash").split(",") if w]
LOOK, READ = float(os.environ.get("LOOK", "1.0")), float(os.environ.get("READ", "0.8"))
FR = """(() => { const f = window.__fr = []; (function t(n) { f.push([n, document.documentElement.classList.contains('is-splashing')]); requestAnimationFrame(t); })(performance.now()); })()"""
def cond(cdp, on=True):
    cdp.send("Network.enable")
    if on:
        cdp.send("Network.emulateNetworkConditions", fi.NET); cdp.send("Emulation.setCPUThrottlingRate", {"rate": fi.CPU})
def run(b, case, way):
    app = case.startswith("app")
    ph = dict(fi.PHONE)
    ctx = b.new_context(**ph); ctx.add_cookies(fi.STATE["people"]["owner"]["cookies"])
    if app:
        ctx.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true }); window.__bloobySplashForce = true;")
    ctx.add_init_script("window.__ahead = %s;" % json.dumps("" if way == "none" else way)); ctx.add_init_script("if (window.top === window) " + FR)
    if case in ("app-again", "tab"):       # Home's own files kept from before; the Pad's are new (a deploy since)
        w = ctx.new_page(); w.add_init_script("try { sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); } catch (e) {} window.__ahead = '';")
        w.goto(BASE + "/", wait_until="load"); w.wait_for_timeout(2000); w.close()
    page = ctx.new_page(); page.goto("about:blank"); cdp = ctx.new_cdp_session(page); cond(cdp)
    t0 = time.time(); page.goto(BASE + "/", wait_until="commit")
    row = {"case": case, "way": way}
    if app:
        page.wait_for_function("() => document.readyState !== 'loading'", timeout=60000)
        page.wait_for_function("() => !document.documentElement.classList.contains('is-splashing')", timeout=60000)
        row["splash gone"] = round(time.time() - t0, 2)
    else:
        page.wait_for_load_state("load", timeout=60000); page.wait_for_timeout(2500)
    fr = page.evaluate("() => window.__fr"); s = [a for a, on in fr if on]; gaps = [y - x for x, y in zip(s, s[1:])]
    if s: row["splash frames"] = {"n": len(s), "over50": sum(1 for g in gaps if g > 50), "over100": sum(1 for g in gaps if g > 100), "worst": round(max(gaps)) if gaps else 0}
    page.wait_for_timeout(int(LOOK * 1000))
    row["ahead asked"] = page.evaluate("() => window.__aheadN || 0")
    x, y = fi.centre(page, "[data-make]:visible, .nav-make:visible, a[href$='/make']:visible"); fi.tap(cdp, x, y)
    page.wait_for_selector("#composeSheet:visible", timeout=20000); page.wait_for_timeout(int(READ * 1000))
    x, y = fi.centre(page, "#composeSheet button, #composeSheet a, #composeSheet [role=button]", "Draw")
    row["pad files here at the tap"] = page.evaluate("() => performance.getEntriesByType('resource').filter(e => /\\/static\\/skribl\\//.test(e.name) && e.initiatorType === 'fetch').length")
    screen = fi.Screen(page); page.wait_for_timeout(200); t = time.time(); fi.tap(cdp, x, y); strokes = []
    for sx, sy in fi.SPOTS:
        page.wait_for_timeout(330); strokes.append((time.time(), sx, sy)); fi.finger(cdp, sx, sy, ms=80)
    page.wait_for_timeout(2200); frames = screen.stop()
    paper = (200, 430, lambda px: fi.near(px, (246, 242, 234), 14) or fi.near(px, (13, 15, 20), 14))
    row.update({k: v for k, v in fi.read(frames, t, strokes, paper).items() if k != "frames"}); ctx.close(); return row
out = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--ignore-certificate-errors-spki-list=" + os.environ.get("SPKI", "")])
    for case in CASES:
        ways = [w for w in WAYS if not (case == "tab" and w == "splash")]
        got = {w: [] for w in ways}
        for r in range(RUNS):                 # in turns, so a slow minute of the box falls on each way alike
            for w in ways:
                try: row = run(b, case, w)
                except Exception as e: row = {"case": case, "way": w, "err": str(e)[:160]}  # noqa: BLE001
                got[w].append(row); out.append(row)
        for w in ways:
            v = [x["ink"] for x in got[w] if x.get("ink")]
            print(f"{case:10} {w:7} first ink {round(statistics.median(v), 2) if v else None} {v} paper {[x.get('paper') for x in got[w]]} files there {[x.get('pad files here at the tap') for x in got[w]]} splash gone {[x.get('splash gone') for x in got[w]]} its frames {[x.get('splash frames') for x in got[w]]} {[x['err'] for x in got[w] if x.get('err')]}", flush=True)
    b.close()
if os.environ.get("OUT"): json.dump(out, open(os.environ["OUT"], "w"))
