"""qpics.py: the quiet one, at the same moments and in the same frames as today's. page/q-*.webp, hands.webp, and today's beside them."""
import io, sys
sys.path.insert(0, "/home/user/skribl-live-demo/harness/tools"); import ownphone
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
P = "/tmp/claude-0/s/369627140072/scratchpad/q/page/"; Q = P[:-5]; KEYS = ["curly", "cat", "bounce", "skull", "flower", "sun", "pears", "sea", "pug", "bloob"]
def webp(im, name, w=None, q=84):
    if w and im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.convert("RGB").save(P + name, quality=q, method=6); print(name, im.size)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); c = b.new_context(**ownphone.SCREEN); q = c.new_page(); ownphone.frame(q); errs = []; q.on("pageerror", lambda e: errs.append(str(e)[:300]))
    for n, k in enumerate(KEYS):
        q.goto(f"file://{P}bench.html?n={n}"); q.wait_for_timeout(380); q.evaluate("(at) => S.hold(at, 0)", {"bloob": .72, "pug": .86, "flower": .8, "cat": .9, "sun": .47, "curly": .594}.get(k, .6)); ownphone.home_bar(q, dark=k in ("skull", "sea", "sun")); q.wait_for_timeout(350); webp(Image.open(io.BytesIO(q.screenshot())), f"q-{k}.webp")
    c.close(); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True); q = c.new_page(); bands = []
    for n, at in ((0, .64), (3, .56), (6, .7), (2, .5), (9, .6)):      # five lines opened, under a finger that is not there
        q.goto(f"file://{P}bench.html?n={n}"); q.wait_for_timeout(350); q.evaluate("(at) => { document.querySelectorAll('.side, .art').forEach((e) => { e.style.display = 'none'; }); document.getElementById('a').style.height = '82px'; S.size(); S.hold(at, 1); document.querySelector('.foot').style.cssText = 'padding-bottom:0;bottom:9px'; document.querySelector('.line').style.marginBottom = 0; }", at); q.wait_for_timeout(350); q.evaluate("(at) => S.hold(at, 1)", at); q.wait_for_timeout(80); bands.append(Image.open(io.BytesIO(q.screenshot(clip={"x": 0, "y": 0, "width": 402, "height": 82}))).convert("RGB"))
    o = Image.new("RGB", (bands[0].width, sum(m.height for m in bands))); y = 0
    for m in bands: o.paste(m, (0, y)); y += m.height
    webp(o, "hands.webp", q=88); c.close(); c = b.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=2); q = c.new_page(); q.goto(f"file://{P}bench.html?n=3"); q.wait_for_timeout(400); q.evaluate("() => S.hold(.572, 0)"); q.wait_for_timeout(350); webp(Image.open(io.BytesIO(q.screenshot())), "q-desk.webp", 1600); b.close(); print("errors", errs)
for a, z, w in (("phone_curly_60", "now-curly", 804), ("phone_sun_60", "now-sun", 804), ("desk_skull_60", "now-desk", 1600)): webp(Image.open(Q + f"now2/{a}.png"), z + ".webp", w)
for th, z in (("light", "post-day"), ("dark", "post-night")): webp(Image.open(Q + f"now2/post_pug_{th}.png").crop((0, 0, 804, 1112)), z + ".webp")
