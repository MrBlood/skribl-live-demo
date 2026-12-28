"""What a finger meets under each of the bar's buttons, and over each tab: the Pad (drawn on) and Flip, phones. argv: port"""
import json, sys
from playwright.sync_api import sync_playwright
Q="""() => { const out = {}, at = (x, y) => { const e = document.elementFromPoint(x, y); return e; };
  const hdr = document.querySelector('.header'), t = document.getElementById('modeTab').getBoundingClientRect(), p = document.querySelector('.canvas-wrap, .flip-wrap').getBoundingClientRect();
  out.bar = [hdr.getBoundingClientRect().top, hdr.getBoundingClientRect().bottom].map(v => +v.toFixed(1)); out.tabs = [t.left, t.right, t.top, t.bottom].map(v => +v.toFixed(1)); out.paper = [p.left, p.top, p.width, p.height].map(v => +v.toFixed(1)); out.btn = {};
  for (const b of hdr.querySelectorAll('button, a')) { const r = b.getBoundingClientRect(); if (!r.width || getComputedStyle(b).visibility === 'hidden') continue; const x = r.left + r.width / 2; let a = r.top + r.height / 2, z = a; if (!b.contains(at(x, a))) continue; while (b.contains(at(x, a - .5)) && r.top - a < 20) a -= .5; while (b.contains(at(x, z + .5)) && z - r.bottom < 20) z += .5; out.btn[b.id || b.className.slice(0, 18)] = [r.left, r.right, r.top, r.bottom, a, z].map(v => +v.toFixed(1)); }
  out.side = [...document.querySelectorAll('.mode-side')].map((b) => { const r = b.getBoundingClientRect(); let n = []; for (const fx of [.3, .5, .7]) { const x = r.left + r.width * fx; let y = r.bottom - 2, k = 0; while (b.contains(at(x, y)) && k < 80) { y -= .5; k++; } n.push(+(r.bottom - y).toFixed(1)); } return n; });
  return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for path in ("/skribl-pad","/flip"):
        for w,h in ((402,812),(390,844),(375,667)):
            c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=2,is_mobile=True,has_touch=True); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}")
            pg=c.new_page(); pg.goto(f"http://127.0.0.1:{sys.argv[1]}{path}"); pg.wait_for_function("() => window.__skriblBoot && !document.getElementById('modeTab').hidden"); pg.wait_for_timeout(500); pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
            r=pg.locator(".canvas-wrap, .flip-wrap").first.bounding_box(); pg.mouse.move(r["x"]+80,r["y"]+90); pg.mouse.down(); pg.mouse.move(r["x"]+200,r["y"]+150,steps=6); pg.mouse.up()
            if "pad" in path: pg.click("#recordBtn")
            pg.wait_for_timeout(3600); print(path,w,json.dumps(pg.evaluate(Q))); c.close()
    b.close()
