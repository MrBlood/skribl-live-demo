import sys; sys.path[:0] = ["/tmp/claude-0/s/008126436390/scratchpad/film"]
from gal3 import *
def shoot(b, tag):
    for dark in (False, True):
        t = "dark" if dark else "light"
        for w, mk in (("phone", phone), ("desk", desk)):
            pg = mk(b, who="mira", dark=dark, scale=2 if w == "phone" else 1.5); pg.goto(BASE + "/explore"); pg.wait_for_function("() => [...document.querySelectorAll('.gal-tile img')].slice(0, 8).every((i) => i.complete && i.naturalWidth)"); pg.wait_for_timeout(900)
            Image.open(io.BytesIO(pg.screenshot())).convert("RGB").save(f"{S}/film/page/{tag}-{w}-{t}.jpg", quality=90); pg.context.close()
W = [28, 31, 32, 29]; ALL = [28, 11, 9, 31, 32, 14, 29, 6, 12, 30]
with sync_playwright() as p:
    b = p.chromium.launch()
    order([k for k in ALL if k not in W], W + [24, 22, 20]); shoot(b, "now-gal")
    order(ALL, [24, 22, 20]); shoot(b, "gal"); print(ERR[:3]); b.close()
im = [Image.open(f"{S}/film/page/{t}-{w}-{d}.jpg") for w in ("phone", "desk") for t in ("gal", "now-gal") for d in ("light", "dark")]; h = 620; im = [i.resize((round(i.width * h / i.height), h)) for i in im]
for n, part in (("hp", im[:4]), ("hd", im[4:])):
    o = Image.new("RGB", (sum(i.width for i in part) + 10 * len(part), h), "gray"); x = 0
    for i in part: o.paste(i, (x, 0)); x += i.width + 10
    o.save(f"{S}/film/{n}.png"); print(o.size)
