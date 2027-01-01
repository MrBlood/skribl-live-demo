"""The row underneath as it already is where there is no room for the tabs, on a wide window: closed, Pen open, Photo and music open."""
import sys, json
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness"]
import waits
from playwright.sync_api import sync_playwright
OUT = "/tmp/claude-0/s/530479438032/scratchpad/side/"
route, nm, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
NOTABS = "(() => { const d = Object.getOwnPropertyDescriptor(window, 'SkriblChromeFit'); let v; Object.defineProperty(window, 'SkriblChromeFit', { configurable: true, get: () => v, set: (x) => { v = x; if (x && x.tabs) x.tabs = () => { document.documentElement.classList.remove('side-tabs-on'); return false; }; } }); try { localStorage.setItem('skribl.hints', 'off'); } catch (e) {} })()"
with sync_playwright() as p:
    b = p.chromium.launch()
    c = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, color_scheme="light"); c.add_init_script(NOTABS)
    pg = c.new_page(); pg.goto("http://127.0.0.1:5001" + route); pg.wait_for_function(waits.EDITOR_UP, polling=50); pg.wait_for_timeout(1800)
    print(nm, "tabs on:", pg.evaluate("document.documentElement.classList.contains('side-tabs-on')"))
    pg.screenshot(path=f"{OUT}under-{nm}-{w}-closed.png")
    pg.click("#penToolBtn"); pg.wait_for_timeout(700); pg.screenshot(path=f"{OUT}under-{nm}-{w}-pen.png")
    print(" pen beside:", pg.evaluate("!!document.querySelector('body.drawers-beside .drawer-side')"), pg.evaluate("[...document.querySelectorAll('.toolbar button, .flip-tools button')].filter((e) => e.getClientRects().length).map((e) => [e.id, (e.innerText || e.getAttribute('aria-label') || '').trim().slice(0, 18), Math.round(e.getBoundingClientRect().width)])"))
    pg.click("#mediaOpenBtn"); pg.wait_for_timeout(700); pg.screenshot(path=f"{OUT}under-{nm}-{w}-media.png")
    b.close()
