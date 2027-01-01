"""The page itself, on the owner's phone with its words 24% larger, and beside a chat; by day and at night."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/642407649465/scratchpad/back")
from playwright.sync_api import sync_playwright
U = "file:///tmp/claude-0/s/642407649465/scratchpad/back/page/index.html"; O = "/tmp/claude-0/s/642407649465/scratchpad/back/"
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    for n, kw, dark, big in (("phone", dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True), False, True), ("phone-night", dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True), True, True), ("wide", dict(viewport={"width": 1100, "height": 800}), False, False)):
        c = b.new_context(color_scheme="dark" if dark else "light", **kw); g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e))); g.goto(U); g.wait_for_timeout(500)
        if big: g.evaluate("() => { document.body.style.webkitTextSizeAdjust = '124%'; }")
        g.wait_for_timeout(300); print(n, g.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, [...document.images].filter((i) => i.getClientRects().length && !i.naturalWidth).length]"))
        g.screenshot(path=O + f"page-{n}.png", full_page=True); c.close()
    print(errs); b.close()
