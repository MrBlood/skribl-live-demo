"""Every change a page makes to itself in the eight seconds after its load, with when."""
import sys, time
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:5012'
WATCH = """() => { const t0 = performance.now(), log = window.__LOG = []; const nm = (e) => e.nodeName + (e.id ? '#' + e.id : '') + (e.className && e.className.split ? '.' + e.className.trim().split(/\\s+/).slice(0, 2).join('.') : '');
  new MutationObserver((ms) => { const t = Math.round(performance.now() - t0); for (const m of ms) log.push([t, m.type === 'childList' ? '+' + m.addedNodes.length + '-' + m.removedNodes.length + ' in ' + nm(m.target) + ' ' + [...m.addedNodes].slice(0, 2).map(nm) : nm(m.target) + ' ' + m.attributeName + '=' + String(m.target.getAttribute(m.attributeName)).slice(0, 40)]); }).observe(document, { subtree: true, childList: true, attributes: true }); }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); path = sys.argv[1]
    ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce"); p = ctx.new_page()
    p.clock.set_fixed_time(time.time()); p.goto(BASE + path, wait_until="load"); p.evaluate(WATCH); p.wait_for_timeout(8000)
    log = p.evaluate("() => window.__LOG"); print(path, len(log), 'changes'); last = None; n = 0
    for t, w in log:
        k = w.split('=')[0]
        if k == last: n += 1; continue
        if n: print('        ... and', n, 'more like it')
        print('  ', t, w[:150]); last = k; n = 0
    b.close()
