"""How it works, a file of it lost, asked for again on the same page: what was lost, how long after, and by whom. argv: engine"""
import os, re, sys
from playwright.sync_api import sync_playwright
B = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001") + "/skribl-pad"
UP = "() => window.__skriblBoot && __skriblBoot.pad && !document.getElementById('modeTab').hidden"
ALL = r"/help/pages/|/lib/(helpsearch|helplearn|ask|drawalong|book)\.js"
ASK = "() => skriblLoadHelp().then(() => 'came', (e) => 'not:' + e.message.replace('failed to load ', ''))"
with sync_playwright() as pw:
    b = getattr(pw, sys.argv[1]).launch()
    for what, lose in (("all six", ALL), ("its pages", r"/help/pages/"), ("the examples", r"/lib/helplearn\.js"), ("the book", r"/lib/book\.js")):
        for wait in (0, 400, 2000, 8000):
            for how in ("asked", "pressed"):
                c = b.new_context(viewport={"width": 402, "height": 812}); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}")
                p = c.new_page(); p.set_default_navigation_timeout(60000); stop, got = [True], []
                p.route(re.compile(ALL), lambda r: r.abort() if stop[0] and re.search(lose, r.request.url) else r.continue_())
                p.goto(B); p.wait_for_function(UP)
                try:
                    if how == "asked":
                        got.append(p.evaluate(ASK)); p.wait_for_timeout(wait); stop[0] = False
                        for i in range(3): got.append(p.evaluate(ASK)); p.wait_for_timeout(150)
                    else:      # as somebody does: the ⋯, its row; and Retry, or (where only a script was lost, and there is no Retry) closed and opened again
                        row = lambda: (p.evaluate("() => document.getElementById('menuBtn').click()"), p.wait_for_timeout(250), p.evaluate("() => document.getElementById('helpItem').click()"), p.wait_for_function("() => !document.getElementById('helpDrawer').hidden", timeout=20000))
                        row(); p.wait_for_timeout(500); got.append("Retry is there" if p.evaluate("() => !!document.getElementById('helpRetry')") else "no Retry"); p.wait_for_timeout(wait); stop[0] = False
                        for i in range(3):
                            if p.evaluate("() => !!document.getElementById('helpRetry')"): p.click("#helpRetry")
                            elif not p.evaluate("() => !!window.SkriblHelpReady"): p.evaluate("() => document.getElementById('helpClose').click()"); p.wait_for_timeout(600); row()
                            p.wait_for_timeout(700); got.append("in" if p.evaluate("() => !!window.SkriblHelpReady") else "NOT")
                except Exception as e: got.append("stopped: " + str(e).splitlines()[0][:80])
                print(what.ljust(13), ("%5d ms" % wait), how.ljust(8), got); c.close()
    b.close()
