import base64, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        o = dict(ownphone.SCREEN); o["device_scale_factor"] = 3; c = b.new_context(color_scheme=th, **o); q = c.new_page(); q.goto("http://127.0.0.1:5001/skribl-pad"); q.wait_for_timeout(1800)
        r = q.evaluate("() => { const e = document.getElementById('penSwoosh'), b = e.closest('button').getBoundingClientRect(), r = e.getBoundingClientRect(), c = document.createElement('canvas'); c.width = 180; c.height = 132; const x = c.getContext('2d'); x.drawImage(e, (r.left - b.left) * 3, (r.top - b.top) * 3, r.width * 3, r.height * 3); return [c.toDataURL('image/png'), b.width, b.height, r.width, r.height]; }"); open(f"way/page/img/pen-{th}.png", "wb").write(base64.b64decode(r[0].split(",")[1])); print(th, r[1:]); c.close()
    b.close()
