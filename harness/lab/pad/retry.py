"""A file that did not come, asked for again on the same page once it can: How it works (its loader asks through `preload`), and the words' side. argv: engine"""
import os, sys
from playwright.sync_api import sync_playwright
B = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001") + "/skribl-pad"; UP = "() => window.__skriblBoot && __skriblBoot.pad && !document.getElementById('modeTab').hidden"
with sync_playwright() as pw:
    b = getattr(pw, sys.argv[1]).launch()
    for what, name, ask, there in (("How it works", "lib/helplearn.js", "() => skriblLoadHelp().then(() => 'came', (e) => 'not: ' + e.message)", "() => !!window.SkriblHelpReady"),
                                   ("the words' side", "lib/bloob.js", "() => skriblLoadSides().then(() => 'came', (e) => 'not: ' + e.message)", "() => !!window.SkriblSides")):
        c = b.new_context(viewport={"width": 402, "height": 812}); p = c.new_page(); p.set_default_navigation_timeout(60000); stop = [True]
        p.route("**/" + name + "*", lambda r: r.abort() if stop[0] else r.continue_()); p.goto(B); p.wait_for_function(UP)
        out = [p.evaluate(ask)]; stop[0] = False
        for i in range(3): out.append(p.evaluate(ask))
        print(what.ljust(16), name, out, p.evaluate(there)); c.close()
    b.close()
