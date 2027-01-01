"""A Gallery with something in it: the practice site's own drawings, posted as art by three people."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/812149439735/scratchpad/bl"); from kit import *
from playwright.sync_api import sync_playwright
M = json.load(open(S + "/site/STATE.json"))["made"]
WANT = [("cat", "theo", "Cat, sitting still"), ("little_star", "juno", "Little star"), ("snail", "mira", "Slow morning"), ("hello_sun", "theo", "Hello sun"), ("spiral", "mira", "Spiral"), ("scene", "juno", "The house on the hill"), ("two_waves", "theo", "Two waves"), ("bounce", "mira", "Bounce")]
with sync_playwright() as p:
    b = p.chromium.launch()
    for key, who, title in WANT:
        c = b.new_context(**ownphone.SCREEN, service_workers="block"); ownphone.dress(c); c.add_cookies(PEOPLE[who]["cookies"]); pg = c.new_page(); pg.goto(B + "/p/" + M[key]); pg.wait_for_timeout(500)
        print(key, pg.evaluate("""async ([title]) => { const e = document.querySelector('[data-skribl-id], [data-skribl]'), id = e && (e.getAttribute('data-skribl-id') || e.getAttribute('data-skribl')); if (!id) return 'no drawing';
          const g = await (await fetch('/api/skribls/' + id)).json(), d = g.payload || g.skribl || g; if (!(d.strokes || d.frames)) return Object.keys(g).join(); delete d.media;
          const r = await fetch('/posts', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': document.querySelector('meta[name=social-csrf]').content }, body: JSON.stringify({ art: true, title, words: '', payload: d }) }); return r.status + ' ' + (await r.text()).slice(0, 120); }""", [title]), flush=True); c.close()
    c = b.new_context(color_scheme="light", **ownphone.SCREEN, service_workers="block"); ownphone.dress(c); c.add_cookies(PEOPLE["juno"]["cookies"]); pg = c.new_page(); ownphone.frame(pg); pg.goto(B + "/gallery"); pg.wait_for_timeout(1800); pg.screenshot(path=OUT + "/look.png")
    print(pg.evaluate("() => [document.querySelectorAll('.gal-grid > *').length, [...document.querySelectorAll('.gal-grid > *')].slice(0, 1).map(e => e.outerHTML.replace(/<svg.*?<\\/svg>/gs, '<svg/>').slice(0, 1500))]")); b.close()
