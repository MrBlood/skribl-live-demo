"""sheet.py IN.json OUT.png [share]: each drawing in it, finished (or so far along), to look at."""
import json, sys
from PIL import Image, ImageDraw
def render(d, k=2.0, share=1.0, f=0, h=944):
    w, H = d["canvasSize"]["cssWidth"], d["canvasSize"]["cssHeight"]; s = k; im = Image.new("RGB", (round(w * s), round(H * s)), d["background"]["color"]); g = ImageDraw.Draw(im); P = d["frames"][f]["strokes"]; n = round(len(P) * share); last = None
    for p in P[:n]:
        x, y, r = p["x"] * s, p["y"] * s, max(.5, p["size"] * s / 2)
        if last and not p.get("start"): g.line([last[0], last[1], x, y], fill=p["color"], width=max(1, round(r + last[2])))
        g.ellipse([x - r, y - r, x + r, y + r], fill=p["color"]); last = (x, y, r)
    return im
if __name__ == "__main__":
    A = json.load(open(sys.argv[1])); sh = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; ims = []
    for n, d in A.items(): m = render(d, 2.0, sh); ims.append(m.resize((round(m.width * 620 / m.height), 620), Image.LANCZOS))
    o = Image.new("RGB", (sum(m.width for m in ims) + 10 * (len(ims) - 1), 620), "#777"); x = 0
    for m in ims: o.paste(m, (x, 0)); x += m.width + 10
    o.save(sys.argv[2]); print(o.size)
