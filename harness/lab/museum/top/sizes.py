"""The real Pad on a phone and on a desk: how big the words of its bar and its tabs are, and pictures of a desk's Pad with the cat on it, with its tabs and without."""
import json, shutil, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
shutil.copy("/home/user/skribl-live-demo/skribl/static/help/demos/cat.json", "top/cat.skribl")
WORDS = """() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const n = w.currentNode, t = n.textContent.trim(); if (!t || t.length > 24) continue; const e = n.parentElement, r = document.createRange(); r.selectNodeContents(n); const b = r.getBoundingClientRect(), s = getComputedStyle(e); if (!b.width || b.top > 260 || s.visibility === 'hidden' || +s.opacity === 0) continue; out.push([t, s.fontSize, s.fontWeight, Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]); } return out; }"""
RECT = "() => [...document.querySelectorAll('.mode-side')].map(e => { const b = e.getBoundingClientRect(); return [e.dataset.side, b.left, b.top, b.width, b.height].map(v => typeof v === 'number' ? +v.toFixed(1) : v); })"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(color_scheme="light", **ownphone.SCREEN); ownphone.dress(c); q = c.new_page(); ownphone.frame(q); q.goto("http://127.0.0.1:5001/skribl-pad"); q.wait_for_timeout(2000); print("phone", json.dumps(q.evaluate(WORDS))); c.close()
    for th in ("light", "dark"):
        c = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2, color_scheme=th); q = c.new_page(); q.goto("http://127.0.0.1:5001/skribl-pad"); q.wait_for_timeout(1800); q.set_input_files("#draftInput", "top/cat.skribl"); q.wait_for_timeout(4200)
        if th == "light": print("desk", json.dumps(q.evaluate(WORDS)))
        print(th, "tabs", q.evaluate(RECT)); q.screenshot(path=f"top/desk-{th}-now.png"); q.add_style_tag(content="#modeTab,.mode-pair,.mode-move,.mode-tab{visibility:hidden!important}#toast,.toast{display:none!important}"); q.wait_for_timeout(400); q.screenshot(path=f"top/desk-{th}.png"); c.close()
    b.close()
