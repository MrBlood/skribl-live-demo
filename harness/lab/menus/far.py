"""How far down each thing is on the owner's phone today, and how many taps it is, then and now (the frozen pages)."""
import http.server, json, threading
from playwright.sync_api import sync_playwright
D = "/tmp/claude-0/s/327586703794/scratchpad/mk/page"
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=D, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True); p = c.new_page()
    for n in ("set-now", "set-a", "set-a-notifications", "set-a-watching", "set-a-posts", "set-a-passkeys", "set-a-signed-in", "set-a-people"):
        p.goto(f"http://127.0.0.1:{srv.server_port}/{n}.html"); p.wait_for_timeout(500)
        print(n, p.evaluate("""() => { const nav = document.querySelector('nav.nav').getBoundingClientRect(), see = nav.top, b = document.body, st = b.scrollTop; const q = { likes: '[data-push-kind="likes"]', draw: '[data-np="drawback"] .theme-switch, [data-who-switch]', start: '[data-wt-switch="start"]', words: '[data-wt-switch="signed"]', out: 'form[action*="signout"] button' };
          const far = {}; for (const k in q) { const e = [...document.querySelectorAll(q[k])].filter((x) => x.getClientRects().length)[0]; if (e) far[k] = Math.max(0, Math.round(e.getBoundingClientRect().bottom + st - see)); }
          const last = [...document.querySelectorAll('.acct .panel, .acct .legal-foot')].filter((e) => e.getClientRects().length).pop().getBoundingClientRect().bottom + st;
          return JSON.stringify({ long: Math.round(last), room: Math.round(see), screens: +((last - 57) / (see - 57)).toFixed(1), far, press: [...document.querySelectorAll('.acct a, .acct button, .acct summary')].filter((e) => e.getClientRects().length).length }); }"""))
    b.close()
