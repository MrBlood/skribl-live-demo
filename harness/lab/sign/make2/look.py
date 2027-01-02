"""look.py OUT.png phone|desk HEIGHT n:at:open ...: the quiet player held still, as many as are asked, side by side."""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
import io
OUT, HOW, H = sys.argv[1], sys.argv[2], int(sys.argv[3]); ims = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); c = b.new_context(**({"viewport": {"width": 402, "height": 812}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True} if HOW == "phone" else {"viewport": {"width": 1280, "height": 800}, "device_scale_factor": 1.5})); q = c.new_page(); errs = []; q.on("pageerror", lambda e: errs.append(str(e)[:400])); last = None
    for a in sys.argv[4:]:
        n, at, op = (a.split(":") + ["0"])[:3]; extra = a.split(":")[3] if a.count(":") > 2 else ""
        if n != last: q.goto("file:///tmp/claude-0/s/369627140072/scratchpad/q/page/bench.html?n=" + n); q.wait_for_timeout(350); q.evaluate("() => document.getElementById('a').style.setProperty('--home', '%dpx')" % (22 if HOW == "phone" else 0)); last = n
        q.evaluate("([at, op, extra]) => { S.hold(at, op); if (extra === 'drag') { S.el.classList.add('drag'); } else S.el.classList.remove('drag'); if (extra === 'pick') document.querySelector('.sp').dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 1 })); }", [float(at), float(op), extra]); q.wait_for_timeout(420); ims.append(Image.open(io.BytesIO(q.screenshot())).convert("RGB")); print(a, q.evaluate("() => [S.info.play, S.info.drawn, +S.info.reads().toFixed(2), 'rgb(' + S.info.deep().map(Math.round) + ')']"))
    b.close(); print("errors", errs)
w = [round(m.width * H / m.height) for m in ims]; row = 6 if HOW == "phone" else 2; rows = [list(range(i, min(len(ims), i + row))) for i in range(0, len(ims), row)]
o = Image.new("RGB", (max(sum(w[i] for i in r) + 10 * (len(r) - 1) for r in rows), H * len(rows) + 10 * (len(rows) - 1)), "#888"); y = 0
for r in rows:
    x = 0
    for i in r: o.paste(ims[i].resize((w[i], H), Image.LANCZOS), (x, y)); x += w[i] + 10
    y += H + 10
o.save(OUT); print(o.size)
