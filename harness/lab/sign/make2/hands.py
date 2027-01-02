"""hands.py OUT.png [n ...]: each one's line, opened at .64."""
import io, sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True); q = c.new_page(); errs = []; q.on("pageerror", lambda e: errs.append(str(e)[:300])); bands = []
    for n in sys.argv[2:] or "0123456789":
        q.goto(f"file:///tmp/claude-0/s/369627140072/scratchpad/q/page/bench.html?n={n}"); q.wait_for_timeout(300); q.evaluate("() => { document.querySelectorAll('.side, .art').forEach((e) => { e.style.display = 'none'; }); document.getElementById('a').style.height = '82px'; S.size(); document.querySelector('.foot').style.cssText = 'padding-bottom:0;bottom:9px'; document.querySelector('.line').style.marginBottom = 0; }"); q.wait_for_timeout(120); q.evaluate("() => S.hold(.64, 1)"); q.wait_for_timeout(80); bands.append(Image.open(io.BytesIO(q.screenshot(clip={"x": 0, "y": 0, "width": 402, "height": 82}))).convert("RGB"))
    print(q.evaluate("() => { const t = performance.now(); for (let i = 0; i < 60; i++) { S.opened = .5 + i / 120; S.show(true); } return 'a frame of it, ms: ' + ((performance.now() - t) / 60).toFixed(2); }"), errs); b.close()
o = Image.new("RGB", (bands[0].width, sum(m.height for m in bands))); y = 0
for m in bands: o.paste(m, (0, y)); y += m.height
o.save(sys.argv[1]); print(o.size)
