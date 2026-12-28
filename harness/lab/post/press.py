"""press.py TREE FOLDER THROTTLE POST...: from the press on Bloob to the first frame that moves, on Home, a phone's processor that many times slower"""
import json, sys
TREE, FOLDER, K = sys.argv[1], sys.argv[2], float(sys.argv[3]); posts = sys.argv[4:]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json"))
with sync_playwright() as p:
    b = p.chromium.launch()
    for post in posts:
        ctx = b.new_context(**ownphone.SCREEN); ctx.add_cookies(state["people"]["owner"]["cookies"]); pg = ctx.new_page()
        pg.goto(base + "/p/" + post); pg.wait_for_timeout(200)
        pg.evaluate("() => document.documentElement.setAttribute('data-watch-self', 'tap')")
        cdp = ctx.new_cdp_session(pg); cdp.send("Emulation.setCPUThrottlingRate", {"rate": K})
        pg.wait_for_timeout(1500)
        pg.evaluate("""() => { const t = document.querySelector('.post-page [data-skribl-two]'); window.W = { t: t, at: [] };
          t.addEventListener('pointerdown', () => { W.down = performance.now(); }, true); t.addEventListener('click', () => { W.click = performance.now(); }, true);
          new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('mode-move')) { W.set = performance.now(); requestAnimationFrame(() => requestAnimationFrame(() => { W.frame = performance.now(); })); } }))).observe(t, { childList: true });
          let last = 0; requestAnimationFrame(function go(q) { if (W.set) W.at.push(q - last); last = q; if (W.at.length < 60) requestAnimationFrame(go); }); }""")
        pg.locator('.post-page [data-skribl-two] [data-side="bloob"]').tap()
        pg.wait_for_function("() => W.t._two.side() === 'bloob'", timeout=60000); pg.wait_for_timeout(300)
        r = pg.evaluate("() => { const w = W.t._two.words(); return { click: W.click - W.down, toSet: W.set - W.click, toFrame: W.frame - W.click, worst: Math.max(...W.at.slice(2)), points: w.laid.strokes.reduce((n, s) => n + s.pts.length, 0), letters: w.box.querySelector('.bw-said').textContent.length, canvas: [w.player.el.querySelector('canvas').width, w.player.el.querySelector('canvas').height] }; }")
        print(post, json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})); ctx.close()
    b.close()
