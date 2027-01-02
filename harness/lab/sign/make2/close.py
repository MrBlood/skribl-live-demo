"""close.py OUT.png n:at:open[:what]@x,y,w,h ...: pieces of it, three times their size."""
import sys, io
from playwright.sync_api import sync_playwright
from PIL import Image
ims = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True); q = c.new_page(); last = None
    for a in sys.argv[2:]:
        s, box = a.split("@"); n, at, op = (s.split(":") + ["0"])[:3]; what = s.split(":")[3] if s.count(":") > 2 else ""; x, y, w, h = map(float, box.split(","))
        if n != last: q.goto("file:///tmp/claude-0/s/369627140072/scratchpad/q/page/bench.html?n=" + n); q.wait_for_timeout(300); q.evaluate("() => document.getElementById('a').style.setProperty('--home', '22px')"); last = n
        q.evaluate("([at, op, w]) => { S.hold(at, op); S.el.classList.toggle('drag', w === 'drag'); if (w === 'pick') document.querySelector('.sp').dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 1 })); }", [float(at), float(op), what]); q.wait_for_timeout(420); ims.append(Image.open(io.BytesIO(q.screenshot(clip={"x": x, "y": y, "width": w, "height": h}))).convert("RGB"))
    b.close()
W = max(m.width for m in ims); o = Image.new("RGB", (W, sum(m.height + 10 for m in ims) - 10), "#888"); y = 0
for m in ims: o.paste(m, (0, y)); y += m.height + 10
o.save(sys.argv[1]); print(o.size)
