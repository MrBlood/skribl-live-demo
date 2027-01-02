"""pagelook.py OUT light|dark phone|desk [zoom]: the whole page, as it is met."""
import sys
from playwright.sync_api import sync_playwright
OUT, TH, HOW = sys.argv[1:4]; Z = sys.argv[4] if len(sys.argv) > 4 else None
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); c = b.new_context(color_scheme=TH, **({"viewport": {"width": 402, "height": 740}, "device_scale_factor": 1, "is_mobile": True, "has_touch": True} if HOW == "phone" else {"viewport": {"width": 1280, "height": 800}, "device_scale_factor": 1})); q = c.new_page(); errs = []; q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.goto("file:///tmp/claude-0/s/369627140072/scratchpad/q/page/index.html"); q.wait_for_timeout(700)
    if Z: q.evaluate("(z) => { document.body.style.webkitTextSizeAdjust = z + '%'; document.documentElement.style.webkitTextSizeAdjust = z + '%'; }", Z); q.wait_for_timeout(300)
    q.evaluate("() => document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })"); q.wait_for_timeout(500); print(q.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight]"), errs); q.screenshot(path=OUT, full_page=True); b.close()
