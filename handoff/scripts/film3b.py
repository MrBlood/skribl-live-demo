"""Film Before Play on the real Pad sheet and link page with the browser's own screencast, at 2x.
usage: film3b.py BASE OUTDIR IDS_JSON"""
import sys, time, json, base64, pathlib
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/user/skribl-live-demo/harness')
import browsing
BASE, OUT = sys.argv[1], pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
IDS = json.loads(sys.argv[3])
CAT = json.loads(pathlib.Path('/home/user/skribl-live-demo/skribl/static/help/demos/cat.json').read_text())
TAPMARK = """([x, y]) => { const d = document.createElement('div');
  d.style.cssText = 'position:fixed;left:' + (x - 22) + 'px;top:' + (y - 22) + 'px;width:44px;height:44px;border-radius:50%;background:rgba(31,27,46,.28);box-shadow:0 0 0 2px rgba(255,255,255,.9);z-index:2147483647;pointer-events:none;transition:opacity .5s .15s,transform .5s .15s';
  document.body.appendChild(d); requestAnimationFrame(() => requestAnimationFrame(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }));
  setTimeout(() => d.remove(), 900); }"""
def tap(pg, sel=None, xy=None, frac=(0.62, 0.42)):
    if xy is None:
        xy = pg.evaluate("([s, f]) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width * f[0], r.top + r.height * f[1]]; }", [sel, list(frac)])
    pg.evaluate(TAPMARK, xy); pg.wait_for_timeout(120)
    pg.touchscreen.tap(*xy)
NO_FULLSCREEN = ("delete Element.prototype.requestFullscreen; delete Element.prototype.webkitRequestFullscreen;"
                 " Object.defineProperty(document, 'fullscreenEnabled', { value: false });")
def film(b, name, setup, act, scheme="light", reduce=False, init=None):
    d = OUT / name; d.mkdir(exist_ok=True)
    for f in d.glob("f_*.jpg"): f.unlink()
    ctx = b.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        color_scheme=scheme, reduced_motion="reduce" if reduce else "no-preference")
    if init: ctx.add_init_script(init)
    pg = ctx.new_page()
    setup(pg)
    cdp = ctx.new_cdp_session(pg); frames = []
    def on_frame(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        try: cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception: pass
    cdp.on("Page.screencastFrame", on_frame)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 804, "maxHeight": 1748, "everyNthFrame": 1})
    act(pg)
    cdp.send("Page.stopScreencast"); pg.wait_for_timeout(200)
    ctx.close()
    lines = []
    for i, (ts, data) in enumerate(frames):
        (d / f"f_{i:04d}.jpg").write_bytes(base64.b64decode(data))
    for i in range(len(frames)):
        dur = (frames[i + 1][0] - frames[i][0]) if i + 1 < len(frames) else 0.6
        lines.append(f"file 'f_{i:04d}.jpg'\nduration {max(0.001, dur):.4f}\n")
    lines.append(f"file 'f_{len(frames) - 1:04d}.jpg'\n")
    (d / "frames.txt").write_text("".join(lines))
    print(name, len(frames), "frames over", round(frames[-1][0] - frames[0][0], 2), "s", flush=True)

def sheet_setup(pg):
    browsing.goto(pg, BASE, "/"); pg.wait_for_timeout(900)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
    pg.evaluate("(d) => loadSkribl(d)", CAT); pg.wait_for_timeout(1200)
    pg.click("#postBtn"); pg.wait_for_selector("#postSheet", state="visible"); pg.wait_for_timeout(900)
    pg.click("#postWrapMode button[data-mode=paper]"); pg.wait_for_timeout(700)
    pg.click(".post-wrap-tile[data-paper=blooby]"); pg.wait_for_timeout(900)
    pg.evaluate("() => document.getElementById('postWrapBefore').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(700)
def sheet_act(pg):
    pg.wait_for_timeout(1300)
    tap(pg, "#postWrapBefore button[data-before=draws]", frac=(0.5, 0.5)); pg.wait_for_timeout(2600)
    tap(pg, "#postWrapBefore button[data-before=still]", frac=(0.5, 0.5)); pg.wait_for_timeout(1800)
    tap(pg, "#postWrapBefore button[data-before=draws]", frac=(0.5, 0.5)); pg.wait_for_timeout(2200)
def link_setup(pid):
    def f(pg):
        pg.goto(f"{BASE}/s/{pid}")
        pg.wait_for_selector("canvas.wrap-paper, img.wrap-paper", state="attached", timeout=20000)
    return f
def draws_act(pg):
    pg.wait_for_timeout(5600)
    tap(pg, ".wrap-open"); pg.wait_for_timeout(4200)
def own_act(pg):
    pg.wait_for_timeout(5600)
    tap(pg, ".wrap-open"); pg.wait_for_timeout(3600)
def mid_act(pg):
    pg.wait_for_timeout(1900)
    tap(pg, ".wrap-open"); pg.wait_for_timeout(3600)
def reduce_act(pg):
    pg.wait_for_timeout(2600)
    tap(pg, ".wrap-open"); pg.wait_for_timeout(2400)
def full_setup(pid):
    def f(pg):
        pg.goto(f"{BASE}/s/{pid}")
        pg.wait_for_selector(".wrap-open", timeout=20000); pg.wait_for_timeout(5200)
    return f
def full_act(pg):
    pg.wait_for_timeout(900)
    tap(pg, "#playerFullBtn", frac=(0.5, 0.5)); pg.wait_for_timeout(2400)
    tap(pg, ".wrap-open"); pg.wait_for_timeout(3400)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-device-scale-factor=2"])
    only = set(sys.argv[4:])
    for name, setup, act, kw in (("1-sheet", sheet_setup, sheet_act, {}),
                                 ("2-draws", link_setup(IDS["draws"]), draws_act, {}),
                                 ("3-own", link_setup(IDS["own"]), own_act, {}),
                                 ("4-mid", link_setup(IDS["draws"]), mid_act, {}),
                                 ("5-reduce", link_setup(IDS["draws"]), reduce_act, {"reduce": True}),
                                 # The iPhone has no full screen for a page: the player's stand-in is what the owner gets.
                                 ("6-full", full_setup(IDS["draws"]), full_act, {"init": NO_FULLSCREEN})):
        if not only or name in only:
            film(b, name, setup, act, **kw)
    b.close()
