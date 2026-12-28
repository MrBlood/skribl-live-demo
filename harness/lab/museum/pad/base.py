"""What the page stands on: the real header, tools, keyboard, Flip's strip of pages and Home, each cut to its own piece; Blooby's ten pages as lines; the letters."""
import json, shutil
from PIL import Image, ImageDraw
L, S = "../lab/harness/lab/page/img/", "../sig/page/"
def save(i, n): i.save(f"page/img/{n}.webp", quality=90, method=6); print(n, i.size)
for th in ("light", "dark"):
    a, b = (Image.open(L + f"padbase-{th}-{k}.webp").convert("RGB") for k in (0, 1))
    save(a.crop((0, 0, 804, 190)), f"bar-{th}"); save(a.crop((0, 1450, 804, 1624)), f"dock0-{th}"); save(b.crop((0, 1450, 804, 1624)), f"dock1-{th}")
    f, g = (Image.open(f"flipbase-{th}-{k}.png").convert("RGB") for k in (0, 1))
    if th == "dark":      # (its pages stand on the paper they were drawn on, as in light)
        lit = Image.open("flipbase-light-0.png").convert("RGB"); m = Image.new("L", f.size, 0); d = ImageDraw.Draw(m)
        for x0, x1 in ((49, 256), (278, 484), (506, 713), (735, 950)): d.rounded_rectangle((x0, 1219, x1, 1358), 18, fill=255)
        f.paste(lit, (0, 0), m)
    save(f.crop((0, 1096, 804, 1624)), f"strip-{th}"); save(g.crop((0, 1400, 804, 1624)), f"flipdock-{th}")
    shutil.copy(S + f"img/home-{th}.webp", f"page/img/home-{th}.webp"); k = a.getpixel((402, 900)); print(th, "page", k, "flip", g.getpixel((402, 1300)), "keys", Image.open(f"page/img/keys-{th}.webp").convert("RGB").getpixel((402, 4)))
shutil.copy(S + "img/jelly.webp", "page/img/jelly.webp"); shutil.copy(S + "seven.js", "page/seven.js"); shutil.copy(S + "ink.js", "page/ink.js"); shutil.copy(S + "paper.js", "page/paper.js")
d = json.load(open("wave.skribl")); P = []
for fr in d["frames"]:
    A = []
    for p in fr["strokes"]:
        if p.get("start") or not A: A.append([p["color"], []])
        q = A[-1][1]
        if len(q) >= 4 and not p.get("start") and (p["x"] - q[-4]) ** 2 + (p["y"] - q[-3]) ** 2 < 14: last = (A[-1], p); continue
        q += [round(p["x"], 1), round(p["y"], 1), round(p["size"], 1), round(p.get("t") or 0)]
    P.append(A)
print("pages", len(P), "lines", [len(p) for p in P], "points", sum(len(s[1]) // 4 for p in P for s in p), "colours", sorted({s[0] for s in P[0]}), "times", P[0][0][1][3], P[0][-1][1][-1])
t = 0
for p in P:      # (a page's lines in their own order, one after another)
    t = 0
    for s in p:
        for i in range(3, len(s[1]), 4): t += 8; s[1][i] = t
        t += 60
open("page/wave.js", "w").write("/* Blooby waving, ten pages of a real Flip from How it works. */\nconst WAVE = " + json.dumps(P, separators=(",", ":")) + ";\n")
R = "/home/user/skribl-live-demo/skribl/static/"; shutil.copy(R + "lib/textwrite.js", "page/textwrite.js")
open("page/fonts.js", "w").write("/* The hands Text writes with. */\nconst FONTS = " + json.dumps({n: json.load(open(R + f"fonts/text-{n}.json")) for n in ("skribl", "script", "print")}, separators=(",", ":"), ensure_ascii=False) + ";\n")
import os; print({n: os.path.getsize("page/" + n) // 1024 for n in os.listdir("page") if n.endswith(".js")})
