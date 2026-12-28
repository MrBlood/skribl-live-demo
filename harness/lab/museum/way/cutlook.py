"""The cut pill, close up, both themes, both words: beside the owner's own picture."""
import base64, io, sys
from PIL import Image
from playwright.sync_api import sync_playwright
D = sys.argv[1]; b64 = lambda f: "data:image/webp;base64," + base64.b64encode(open(f, "rb").read()).decode()
def pill(n, th, of, side):
    W, H = {"long": (144, 34), "short": (99, 32)}[n]; hw, hh = (W - 4.6) / 2, H - 4.6; dark = th == "dark"; x = 2.3 + side * hw; fs = 14 if n == "long" else 13
    off = ("#b9afe4", "0 .5px 0 rgba(255,255,255,.13),0 -.5px 0 rgba(0,0,0,.9)") if dark else ("#55459b", "0 .5px 0 rgba(255,255,255,.85),0 -.4px 0 rgba(48,30,120,.45)")
    on = {"glass": ("#1f1545", "0 .5px 0 rgba(255,255,255,.55),0 -.3px 0 rgba(30,10,90,.35)"), "paper": ("#1f1b2e", "0 .5px 0 rgba(255,255,255,.95),0 -.3px 0 rgba(60,45,20,.4)")}[of]
    w = "".join(f'<b style="position:absolute;top:0;left:{2.3 + i * hw}px;width:{hw}px;line-height:{H}px;text-align:center;font:600 {fs}px/{H}px Inter,system-ui;letter-spacing:.01em;color:{(on if i == side else off)[0]};text-shadow:{(on if i == side else off)[1]}">{t}</b>' for i, t in enumerate(("Pad", "Bloob")))
    return f'<div style="position:relative;width:{W}px;height:{H}px;margin:9px 12px"><img src="{b64(f"{D}/groove-{n}-{th}.webp")}" style="position:absolute;left:-6px;top:-6px;width:{W + 12}px;height:{H + 12}px"><div style="position:absolute;inset:1.35px;border-radius:99px;overflow:hidden"><img src="{b64(f"{D}/{of}-{n}-{th}.webp")}" style="position:absolute;left:{x - 14 - 1.35}px;top:{2.3 - 14 - 1.35}px;width:{hw + 28}px;height:{hh + 28}px"></div>{w}</div>'
def cell(th, inner): return f'<div style="background:{"radial-gradient(90% 160% at 50% 0,#1c1930,#12141f)" if th == "dark" else "radial-gradient(90% 160% at 50% 0,#ece6fb,#f6f3fc)"};display:inline-block">{inner}</div>'
rows = "".join("<div style='display:flex'>" + "".join(cell(th, pill("long", th, of, s)) for th, s in (("light", 0), ("light", 1), ("dark", 0), ("dark", 1))) + "</div>" for of in ("glass", "paper"))
short = "<div style='display:flex'>" + "".join(cell(th, pill("short", th, of, s)) for of in ("glass", "paper") for th, s in (("light", 0), ("dark", 1))) + "</div>"
with sync_playwright() as pw:
    b = pw.chromium.launch(); q = b.new_page(viewport={"width": 700, "height": 170}, device_scale_factor=4); q.set_content(f"<body style='margin:0;background:#777'>{rows}{short}</body>"); q.wait_for_timeout(300); q.locator("body").screenshot(path="museum-shots/cut.png"); b.close()
i = Image.open("museum-shots/cut.png").convert("RGB"); print(i.size); i.crop((0, 0, i.width // 2, 420)).save("museum-shots/cut-light.png"); i.crop((i.width // 2, 0, i.width, 420)).save("museum-shots/cut-dark.png")
