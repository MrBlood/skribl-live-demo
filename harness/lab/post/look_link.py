"""look_link.py TREE FOLDER OUT NICE.json WHO(theo|mira|juno) [light|dark] [phone|desk] NAME: the link page, turned over, held, in full screen, and back"""
import json, sys, sqlite3
TREE, FOLDER, OUT, NICE, WHO, scheme, screen, name = sys.argv[1:9]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; N = json.load(open(NICE))
sid = sqlite3.connect(FOLDER + "/site.db").execute("select skribl_id from social_posts where public_id=?", (N[WHO],)).fetchone()[0]
SAY = """() => { const r = (e) => { if (!e) return null; const q = e.getBoundingClientRect(); return [q.left, q.top, q.width, q.height].map((v) => +v.toFixed(1)); }, t = document.querySelector('[data-skribl-two]'), w = t && t._two && t._two.words(), v = (e) => !!e && e.getClientRects().length > 0;
  return { side: t && t._two && t._two.side(), hidden: t && t.hidden, tab: r(t), wrap: r(document.querySelector('.canvas-wrap')), box: w && r(w.box), P: w && w.player && [w.player.state().state, Math.round(w.player.state().elapsedMs)], play: document.getElementById('playerPlayBtn').getAttribute('aria-label'), loop: document.getElementById('playerLoopBtn').className,
    bars: [...document.querySelectorAll('.player-progress')].map(v), times: [...document.querySelectorAll('.player-time')].filter(v).map((e) => e.textContent), says: [...document.querySelectorAll('.rl-text')].filter(v).map((e) => e.textContent.replace(/long pauses.*/, '').replace(/\\s+/g, ' ').trim()), page: [innerHeight, document.documentElement.scrollHeight] }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); phone = screen == "phone"
    kw = dict(ownphone.SCREEN) if phone else dict(viewport={"width": 1280, "height": 800}); kw["device_scale_factor"] = 2
    ctx = b.new_context(color_scheme=scheme, **kw); 
    if phone: ownphone.dress(ctx)
    pg = ctx.new_page(); pg.on("console", lambda m: print("console", m.text[:260]) if m.type == "error" else None); pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:400]))
    if phone: ownphone.frame(pg)
    pg.goto(base + "/s/" + sid); pg.wait_for_timeout(1700); n = 0
    def shot(what):
        global n
        pg.screenshot(path=f"{OUT}/{name}-{n}.png"); n += 1; print(what, json.dumps(pg.evaluate(SAY)))
    press = lambda q: (pg.locator(q).tap if phone else pg.locator(q).click)()
    shot("rest")
    press('[data-skribl-two] > [data-side="bloob"]'); pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t._two.side() === 'bloob' && !t.querySelector('.mode-move'); }", timeout=15000); pg.wait_for_timeout(400); shot("turned")
    press("#playerPlayBtn"); pg.wait_for_timeout(5200); shot("writing")
    press("#playerFullBtn"); pg.wait_for_timeout(900); shot("full"); pg.evaluate("() => document.getElementById('playerFullExit').click()"); pg.wait_for_timeout(600); shot("back")
    press('[data-skribl-two] > [data-side="skribl"]'); pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two.side() === 'skribl'"); pg.wait_for_timeout(500); shot("the drawing")
    b.close()
