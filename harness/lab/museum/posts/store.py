"""The page in the real viewer WITH its store: touches an answer, writes a note, goes away and comes back, and asks what is kept."""
import json, os, subprocess, sys, time
from playwright.sync_api import sync_playwright
S = '/tmp/claude-0/s/690668761740/scratchpad'
E = json.load(open(S + '/emu.json'))
os.environ.setdefault('NO_PROXY', '127.0.0.1,localhost')
serve = subprocess.Popen([E['command'], 'serve', S + '/p', '--shell-dir', E['shellDir'], '--runtime-dir', E['runtimeDir'], '--caps', 'db', *sys.argv[1:]], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
try:
    line = serve.stdout.readline()
    if not line:
        print('serve did not start', serve.stderr.read()[-1500:]); sys.exit(1)
    ready = json.loads(line); print({k: ready[k] for k in ready if k in ('shellUrl', 'contentOrigin', 'cdp')})
    with sync_playwright() as pw:
        b = pw.chromium.connect_over_cdp(ready['cdp']); cx = b.contexts[0]
        def open_():
            pg = cx.new_page(); errs = []
            pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200])); pg.on('pageerror', lambda e: errs.append('uncaught ' + str(e)[:300]))
            pg.goto(ready['shellUrl'])
            for i in range(80):
                f = next((f for f in pg.frames if f.url.startswith(ready['contentOrigin'] + '/_f/')), None)
                if f:
                    try:
                        if f.evaluate("() => !!document.querySelector('.q, .ask, [data-say], .opt') || document.querySelectorAll('button').length > 5"): break
                    except Exception: pass
                time.sleep(.25)
            time.sleep(2.5)
            return pg, f, errs
        pg, f, errs = open_()
        say = lambda f: f.evaluate("() => [...document.querySelectorAll('p,small,div,span')].filter(e => !e.children.length).map(e => e.textContent.trim()).filter(t => /kept|Kept|Tell Cal|saved|Saving/i.test(t))")
        print('at first :', say(f))
        b1 = f.locator('button:has-text("Never. You sign in Edit profile")').first; b1.click(); time.sleep(2)
        print('answered :', say(f)); pg.screenshot(path=S + '/deck/store1.png')
        pg.close(); f = None
        pg, f, errs2 = open_()
        f.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        on = f.evaluate("() => [...document.querySelectorAll('button')].filter(b => /true/.test(b.getAttribute('aria-pressed') || b.getAttribute('aria-checked') || '')).map(b => b.textContent.trim().slice(0, 50))")
        print('back     :', on, say(f)); pg.screenshot(path=S + '/deck/store2.png')
        pg.close()
        # a third time with nothing on the phone: only the store can say it
        pg, f, errs3 = open_()
        on = f.evaluate("() => [...document.querySelectorAll('button')].filter(b => /true/.test(b.getAttribute('aria-pressed') || b.getAttribute('aria-checked') || '')).map(b => b.textContent.trim().slice(0, 50))")
        print('store only:', on, say(f)); print('errors', errs, errs2, errs3)
finally:
    serve.terminate()
    try: serve.wait(timeout=8)
    except Exception: pass
