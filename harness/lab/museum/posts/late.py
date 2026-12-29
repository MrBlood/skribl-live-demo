"""the wrapped screen with every still slow to come: does anything go wrong inside? (red on the page as it was)"""
import http.server, threading, sys, time
from playwright.sync_api import sync_playwright
D=sys.argv[1]; LATE=float(sys.argv[2]) if len(sys.argv)>2 else .5
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=D,**k)
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path.split('?')[0].endswith('.jpg'): time.sleep(LATE)
        super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(); c=b.new_context(viewport={'width':402,'height':812},is_mobile=True,has_touch=True); p=c.new_page(); p.set_default_timeout(6000); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)[:160]))
    p.goto(f'http://127.0.0.1:{srv.server_port}/wrapped.html',wait_until='domcontentloaded')
    p.evaluate("() => { const pic = document.querySelector('.skribl-name + .skribl-inline .skribl-inline-poster'); window.SAW = []; if (pic) pic.addEventListener('load', () => SAW.push(document.querySelector('.skribl-name + .skribl-inline').classList.contains('is-wrapped'))); }")
    p.wait_for_timeout(1500); p.locator('.skribl-name + .skribl-inline').first.tap(); p.wait_for_timeout(2600)
    p.evaluate("() => document.querySelector('.skribl-name').nextElementSibling._skriblInline.seek(1e9)"); p.wait_for_timeout(1300)
    print('its still came (wrapped yet?):', p.evaluate('() => SAW'), '| wrong inside:', errs or 'nothing', '| the name:', p.evaluate("() => { const n = document.querySelector('.skribl-name'); return [n.classList.contains('is-placed'), !n.classList.contains('is-away'), getComputedStyle(n).visibility, n.style.getPropertyValue('--name-edge')]; }")); b.close()
