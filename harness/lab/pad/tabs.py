"""Two tabs of one drawing in the iPhone's engine, step by step: what every copy holds after each. argv: engine. With words on the back (as verify_padbloob 6), and with lines alone (as it was before there was a back)."""
import json, os, sys
sys.path.insert(0, "harness")
from playwright.sync_api import sync_playwright
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
KEYS = """() => Object.keys(localStorage).filter((k) => /^skribl_autosave_v1($|:waiting:|:owner)/.test(k)).sort().map((k) => { const v = JSON.parse(localStorage.getItem(k)); if (/:owner$/.test(k)) return ['owner', v.w.slice(0, 4)]; const w = k.includes(':waiting:'), d = w ? JSON.parse(v.data) : v; return [w ? 'waits ' + k.split(':waiting:')[1].slice(0, 4) + (v.let ? ' let' : '') : 'slot', (d.strokes || []).filter((q) => q.start).length + ' lines', d.bloob ? d.bloob.text : '-']; })"""
UP = "() => window.__skriblBoot && __skriblBoot.pad && !document.getElementById('modeTab').hidden"
with sync_playwright() as pw:
    b = getattr(pw, sys.argv[1]).launch()
    for words in (True, False):
        for wait in (0, 1800):
            c = b.new_context(viewport={"width": 1280, "height": 860})
            c.add_init_script("""addEventListener('pagehide', () => { const n = 'ph' + Math.random().toString(36).slice(2, 6); try { localStorage.setItem('LOG:' + Date.now() + ':' + n, 'pagehide ' + (typeof strokes === 'undefined' ? '' : strokes.filter((q) => q.start).length + ' lines')); } catch (e) {} });""")
            def pad():
                p = c.new_page(); p.on("pageerror", lambda e: print("   ERR", e)); p.goto(BASE + "/skribl-pad"); p.wait_for_function(UP); return p
            def line(p, x, y):
                r = p.locator(".canvas-wrap").bounding_box(); m = p.mouse; m.move(r["x"] + r["width"] * x, r["y"] + r["height"] * y); m.down()
                for i in range(12): m.move(r["x"] + r["width"] * (x + .02 * i), r["y"] + r["height"] * (y + .01 * (i % 4)))
                m.up()
            def turn(p): p.click('.mode-side[data-side="bloob"]'); p.wait_for_function("() => window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
            say = lambda what, p: print("  ", what.ljust(46), json.dumps(p.evaluate(KEYS)))
            print(f"== {'words' if words else 'lines'}, {wait} ms before the first tab closes")
            p = pad(); line(p, .3, .4); p.click("#recordBtn")
            if words: turn(p); p.evaluate("() => SkriblSides.words.start()"); p.keyboard.type("Mine")
            p.evaluate("() => flushPadDraft()"); say("the first tab, saved", p)
            q = pad(); q.wait_for_timeout(900); say("a second one opens it", q)
            if words: p.evaluate("() => SkriblSides.words.start()"); p.keyboard.type(" one")
            else: p.evaluate("() => { finishedRecording = false; beginRecording(true); }"); line(p, .3, .7)
            say("the first goes on (not saved yet)", q)
            q.evaluate("() => { clearAllWithUndo(); flushPadDraft(); }"); say("New in the second", q); say("...as the first sees it", p)
            line(q, .5, .5); q.click("#recordBtn"); q.evaluate("() => flushPadDraft()"); say("...and another drawn there", q); say("...as the first sees it", p)
            p.wait_for_timeout(wait); say("a moment later, as the first sees it", p)
            p.close(); q.wait_for_timeout(300); say("the first is closed", q); q.close()
            r = c.new_page(); r.goto(BASE + "/healthz"); r.wait_for_timeout(300); say("the second is closed", r); print("   ", r.evaluate("() => Object.keys(localStorage).filter((k) => /^LOG/.test(k)).map((k) => localStorage.getItem(k))")); c.close()
    b.close()
