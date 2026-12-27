"""The real app in the iPhone's engine: which of the Pad's files are asked of the server again, and with what. (A lab, never merged.)"""
import collections, json, os, re, secrets, subprocess, sys, tempfile, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT, os.path.join(ROOT, "harness")]; os.chdir(ROOT)
smoke = open("harness/webkit_smoke.py", encoding="utf-8").read(); MAKE = re.search(r'MAKE_PEOPLE = (?:r|f)?"""(.*?)"""', smoke, re.S).group(1)
import owndb
own = owndb.fresh(os.path.join(tempfile.mkdtemp(), "site.db"))
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY", "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SOCIAL_HOME_HOSTS", "BLOOBY_LOCK"): os.environ.pop(k, None)
os.environ.update(DATABASE_URL=own.url, SECRET_KEY="lab-" + secrets.token_hex(8), SKRIBL_CSRF_PROTECT="1", SKRIBL_STAND_IN="0", SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
who = json.loads(subprocess.run([sys.executable, "-c", MAKE], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1])
from app import app
from werkzeug.serving import make_server, WSGIRequestHandler
LOG = []
def wrapped(env, start):
    def sr(status, headers, exc=None):
        h = dict(headers); LOG.append((env["PATH_INFO"] + ("?" + env["QUERY_STRING"] if env.get("QUERY_STRING") else ""), status[:3],
          {k[5:].lower(): (env[k][:90] if k != "HTTP_COOKIE" else sorted(c.split("=")[0].strip() for c in env[k].split(";"))) for k in env if k in ("HTTP_IF_NONE_MATCH", "HTTP_IF_MODIFIED_SINCE", "HTTP_COOKIE", "HTTP_ACCEPT", "HTTP_ACCEPT_ENCODING", "HTTP_CACHE_CONTROL", "HTTP_PRAGMA", "HTTP_SEC_FETCH_DEST", "HTTP_SEC_FETCH_MODE", "HTTP_ORIGIN", "HTTP_PRIORITY")},
          {k: h.get(k) for k in ("Cache-Control", "Vary", "Content-Encoding", "ETag", "Set-Cookie") if h.get(k)})); return start(status, headers, exc)
    return app.wsgi_app(env, sr)
class Q(WSGIRequestHandler):
    def log(self, *a): pass
srv = make_server("127.0.0.1", 0, wrapped, threaded=True, request_handler=Q); threading.Thread(target=srv.serve_forever, daemon=True).start(); BASE = f"http://localhost:{srv.server_port}"
from playwright.sync_api import sync_playwright
ENG = os.environ.get("ENG", "webkit")
def draw(pg):
    pg.wait_for_function("() => !document.documentElement.classList.contains('is-splashing')", timeout=15000)
    pg.evaluate("() => { const m = [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length); m.click(); }"); pg.wait_for_timeout(700)
    pg.tap("#composeSheet [data-compose-open=pad]"); end = time.time() + 40
    while time.time() < end:
        fr = next((f for f in pg.frames if "compose=1" in (f.url or "")), None)
        try:
            if fr: fr.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=1000); return True
        except Exception: pass
        pg.wait_for_timeout(200)
    return False
def files(since): return [x for x in LOG[since:] if x[0].startswith("/static/skribl/") and re.search(r"\.(js|css)\?v=", x[0])]
with sync_playwright() as p:
    dev = {k: v for k, v in p.devices["iPhone 15"].items() if k != "default_browser_type"}
    for case in ("the app", "the app, no workers", "a tab", "a tab, no workers"):
        kw = dict(dev);  kw.update(service_workers="block") if "no workers" in case else None
        c = getattr(p, ENG).launch_persistent_context(tempfile.mkdtemp(), **kw)
        c.add_cookies([{"name": who["cookie"], "value": who["people"]["mira"], "url": BASE, "httpOnly": True, "sameSite": "Lax"}])
        if "app" in case: c.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true });")
        a = len(LOG); pg = c.new_page(); pg.goto(BASE + "/", wait_until="load")
        if "tab" in case: pg.evaluate("() => { const m = [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length); m.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'touch' })); }")
        try: pg.wait_for_function("() => localStorage.getItem('blooby.pad')", timeout=30000); noted = True
        except Exception: noted = False
        came = files(a); b = len(LOG); ok = draw(pg); again = files(b); pg.close()
        d = len(LOG); q = c.new_page(); q.goto(BASE + "/", wait_until="load"); ok2 = draw(q); third = files(d)
        print(f"\n== {ENG}, {case}: noted {noted}; came {len(came)}; Draw (up {ok}) asked again for {len(again)}; a second launch's Draw (up {ok2}) for {len(third)}; workers {q.evaluate('() => navigator.serviceWorker ? navigator.serviceWorker.getRegistrations().then(r => r.map(x => x.scope + String(!!x.active))) : []')}")
        for name in ([again[0][0]] if again else [])[:1]:
            for x in LOG[a:]:
                if x[0] == name: print("   ", json.dumps(x))
        c.close()
