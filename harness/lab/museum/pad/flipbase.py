"""The real Flip with Blooby's ten pages open in it, its paper and its tabs taken out, on both sides, light and dark; and what the Pad does with words and no drawing."""
import json, os, shutil, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
shutil.copy("/home/user/skribl-live-demo/skribl/static/help/demos/flip-wave.json", "wave.skribl")
HIDE = "#modeTab,.mode-tabs,#pad,.pad-frame,canvas#pad{visibility:hidden!important}"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        c = b.new_context(color_scheme=th, **ownphone.SCREEN); ownphone.dress(c); q = c.new_page(); ownphone.frame(q); q.goto("http://127.0.0.1:5001/flip"); q.wait_for_timeout(1500)
        q.set_input_files("#draftInput", "wave.skribl"); q.wait_for_timeout(2500); q.screenshot(path=f"wave-{th}.png")
        for side in ("0", "1"):
            if side == "1": q.click('.mode-side[data-side="bloob"]'); q.wait_for_timeout(1800)
            t = q.add_style_tag(content=HIDE); q.wait_for_timeout(300); q.screenshot(path=f"flipbase-{th}-{side}.png"); t.evaluate("(e) => e.remove()")
        c.close()
    c = b.new_context(color_scheme="light", **ownphone.SCREEN); ownphone.dress(c); q = c.new_page(); ownphone.frame(q); q.goto("http://127.0.0.1:5001/skribl-pad"); q.wait_for_timeout(1500)
    post = "() => { const e = [...document.querySelectorAll('button,a')].find(x => /^\\s*Post\\s*$/.test(x.textContent) && x.offsetWidth); return e && [e.id, e.disabled, e.getAttribute('aria-disabled'), e.className]; }"
    print("blank:", q.evaluate(post)); q.click('.mode-side[data-side="bloob"]'); q.wait_for_timeout(1200); q.keyboard.type("Only words."); q.wait_for_timeout(1500); print("words only:", q.evaluate(post)); q.screenshot(path="words-only.png")
    i = q.evaluate(post); 
    if i and i[0]: q.evaluate("(id) => document.getElementById(id).click()", i[0]); q.wait_for_timeout(1500); q.screenshot(path="words-only-post.png"); print("pressed:", q.evaluate("() => [...document.querySelectorAll('.toast.show,#toast.show,[role=dialog]')].filter(e => e.offsetWidth).map(e => e.textContent.trim().replace(/\\s+/g, ' ').slice(0, 200))"))
    b.close()
