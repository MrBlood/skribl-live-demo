"""The player made of the drawing itself: its ink, its paper, and the hand's own movement. Three ways, on the owner's kitty (their own picture) and on the cat kept in harness/tools/art."""
import json, math, sys
O = "/tmp/claude-0/s/828744287579/scratchpad/halo/"; W, H = 402, 874
CAT = json.load(open("/home/user/skribl-live-demo/harness/tools/art/cat.json"))["strokes"]
def series(strokes, speed=420, rest=.35):      # the hand over time: (t, y, on the paper)
    out, t, last = [], 0, None
    for s in strokes:
        p = s["pts"]
        if last: t += rest + math.dist(last, p[0]) / 1500
        for a, b in zip(p, p[1:]): out.append((t, a[1], 1)); t += max(.01, math.dist(a[:2], b[:2]) / speed)
        out.append((t, p[-1][1], 0)); last = p[-1]
    return out, t
def hand(strokes, w=350, n=46, amp=11):      # ...as a line `w` long: up where the hand went up, thick where it took its time, thin where it was off the paper
    ser, T = series(strokes); cols = [[] for _ in range(n)]; on = [0] * n
    for (t, y, k), nx in zip(ser, ser[1:] + [(T, 0, 0)]):
        i = min(n - 1, int(t / T * n)); cols[i].append(y); on[i] += (nx[0] - t) * k
    ys, prev = [], None
    for c in cols: prev = sum(c) / len(c) if c else prev; ys.append(prev if prev is not None else 0)
    d = [y - sum(ys[max(0, i - 3):i + 4]) / len(ys[max(0, i - 3):i + 4]) for i, y in enumerate(ys)]; m = sorted(abs(v) for v in d)[int(n * .86)] or 1
    d = [max(-1.25, min(1.25, v / m)) * amp for v in d]; d[0] = d[-1] = 0
    busy = [min(1, o / (T / n)) for o in on]; pts = [(i / (n - 1) * w, d[i], 1.5 + 2.9 * busy[i] * (.55 + .45 * math.cos(i * 1.7) ** 2)) for i in range(n)]
    fine = []
    for i in range(n - 1):      # (through every one of them, rounded)
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for s in range(8):
            u = s / 8; fine.append(tuple(.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u ** 3) for k in range(3)))
    fine.append(pts[-1]); return fine
def brush(f, k=1.0, lo=0, hi=1e9, taper=16):      # its outline, as a brush pen leaves it
    f = [p for p in f if lo <= p[0] <= hi]; L, R = [], []; w = f[-1][0]
    for i, (x, y, t) in enumerate(f):
        a, b = f[max(0, i - 1)], f[min(len(f) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1
        t = t * k * min(1, .18 + (x - f[0][0]) / taper) * (min(1, .12 + (w - x) / taper) if hi > 1e8 else 1); L.append((x - dy / n * t / 2, y + dx / n * t / 2)); R.append((x + dy / n * t / 2, y - dx / n * t / 2))
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in L + R[::-1]) + "Z"
def at(f, x): return min(f, key=lambda p: abs(p[0] - x))
IC = {k: h for k, h, _ in json.load(open(O + "icons.json"))["btns"]}
EXIT = json.load(open(O + "icons.json"))["exit"]
MUTE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="m22 9-6 6"/><path d="m16 9 6 6"/></svg>'
BLOT = "M33 1.5C45 .5 57 7 62 18c4.6 10 4.4 21-1 30.500C55 59 44 65.500 32.500 65.200 20 65 8.500 58.500 3.400 47.500-1 37.500-.4 25.500 5 16.200 10.600 6.800 21.500 2.300 33 1.500Z"
def cat(upto=1e9, size=(402, 874), ink="#111", sc=.42, off=(-88, 265)):
    k, s = 0, ""
    for st in CAT:
        p = st["pts"]; 
        if k >= upto: break
        q = p[:max(2, int(upto - k))]; k += len(p); w = {"gesture": 6.5, "form": 5.5}.get(st["role"], 4)
        s += f'<polyline points="{" ".join(f"{x * sc + off[0]:.1f},{y * sc + off[1]:.1f}" for x, y, *_ in q)}" fill="none" stroke="{ink}" stroke-width="{w * sc * 1.25:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    return s
NPTS = sum(len(s["pts"]) for s in CAT)
CSS = """*{box-sizing:border-box;margin:0}body{width:402px;height:874px;background:#9861fd;color:VAR;font:15px/1.3 Inter,system-ui,sans-serif;position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}
.bar{position:absolute;left:0;top:0;width:402px;height:62px}.bg{position:absolute;inset:0;width:402px;height:874px}.who{position:absolute;left:24px;top:80px}.who b{display:block;font-size:19px;letter-spacing:-.01em}.who span{font-size:14px}
.x{position:absolute;right:16px;top:76px}.b{width:44px;height:44px;display:grid;place-items:center}.b svg{width:23px;height:23px}.row{position:absolute;left:0;right:0;bottom:40px;display:flex;justify-content:center;align-items:center;gap:14px}
.play{width:70px;height:70px;position:relative;display:grid;place-items:center;margin:0 8px}.play>svg:first-child{position:absolute;inset:0}.play i{position:relative;display:flex;gap:7px}.play i::before,.play i::after{content:'';width:6.5px;height:24px;border-radius:2.5px;background:PAPER}
.sp{font-weight:650;font-size:17px}.t{position:absolute;font:600 14px/1 Inter;font-variant-numeric:tabular-nums}.foot{position:absolute;left:26px;bottom:150px;width:350px;height:60px;overflow:visible}"""
def page(body, ink="#120c2e", paper="#9861fd", bg="", bar=True):
    return f'<!DOCTYPE html><meta charset=utf-8><style>{CSS.replace("VAR", ink).replace("PAPER", paper)}{bg}</style><body>{"<img class=bar src=status.png>" if bar else ""}{body}'
def row(ink): return f'<div class=row><div class="b sp">½×</div><div class=b>{IC["Restart"]}</div><div class=play><svg viewBox="0 0 66 66"><path d="{BLOT}" fill="{ink}"/></svg><i></i></div><div class=b>{IC["Loop"]}</div><div class=b>{MUTE}</div></div>'
def who(n, m): return f'<div class=who><b>{n}</b><span>{m}</span></div><div class="b x">{EXIT}</div>'
KITTY = '<img class=bg src=kitty.png style="height:874.6px">'
f = hand(CAT); X = 350 * 198 / 385; P = at(f, X)
def line(f, x, ink, dot="#fff", y=30): p = at(f, x); return f'<svg class=foot viewBox="0 0 350 60"><g transform="translate(0 {y})" fill="{ink}"><path d="{brush(f, .5)}" opacity=".42"/><path d="{brush(f, 1.15, 0, x)}"/><circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="7.5" stroke="{dot}" stroke-width="2.5"/></g></svg>'
ONE = page(KITTY + who("Skribl Kitty", "Mr. Bloob · drawn in 6 min") + line(f, X, "#120c2e") + f'<div class=t style="left:{26 + P[0]:.0f}px;transform:translateX(-50%);bottom:{150 + 30 - P[1] + 22:.0f}px">3:18</div><div class=t style="right:26px;bottom:142px;opacity:.999;font-weight:500">6:25</div>' + row("#120c2e"))
def frame(k, ink, r=46, g=9, w=5):      # the ink running round the edge of the screen, from the top middle
    x0, y0, x1, y1 = g, 62 + g, W - g, H - g; d = f"M{W / 2} {y0}H{x1 - r}A{r} {r} 0 0 1 {x1} {y0 + r}V{y1 - r}A{r} {r} 0 0 1 {x1 - r} {y1}H{x0 + r}A{r} {r} 0 0 1 {x0} {y1 - r}V{y0 + r}A{r} {r} 0 0 1 {x0 + r} {y0}H{W / 2}"
    return f'<svg class=bg viewBox="0 0 402 874"><path d="{d}" fill="none" stroke="{ink}" stroke-width="1.5" opacity=".3"/><path id=fr d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" pathLength="100" stroke-dasharray="{k * 100} 200"/><circle id=dot r="8" fill="{ink}" stroke="#fff" stroke-width="2.5"/></svg><script>const p=document.getElementById("fr"),a=p.getPointAtLength({k}*p.getTotalLength()),c=document.getElementById("dot");c.setAttribute("cx",a.x);c.setAttribute("cy",a.y)</script>'
TWO = page(KITTY + frame(198 / 385, "#120c2e") + who("Skribl Kitty", "Mr. Bloob · drawn in 6 min").replace("class=who", 'class=who style="left:34px;top:92px"').replace('class="b x"', 'class="b x" style="right:26px;top:88px"') + row("#120c2e") + '<div class=t style="left:0;right:0;text-align:center;bottom:128px">3:18 of 6:25</div>', bg=".row{bottom:46px}")
def thumbs(n=7, now=4):
    s = ""
    for i in range(n):
        w, h = 42, 62; on = i == now; k = (i + 1) / n
        s += f'<svg width="{w + (10 if on else 0)}" height="{h + (15 if on else 0)}" viewBox="0 0 402 620" style="background:#9861fd;border:{2.5 if on else 1.25}px solid #120c2e;border-radius:5px;flex:none{";opacity:.999" if on else ""}">{cat(NPTS * k, sc=.62, off=(-225, 75))}</svg>'
    return f'<div style="position:absolute;left:0;right:0;bottom:140px;display:flex;gap:6px;justify-content:center;align-items:center">{s}</div>'
THREE = page(f'<svg class=bg viewBox="0 0 402 874">{cat(NPTS * 5 / 7)}</svg>' + who("Cat", "Mr. Bloob · drawn in 2 min") + thumbs() + row("#120c2e"))
if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    for n, h in (("one", ONE), ("two", TWO), ("three", THREE)): open(O + f"sig_{n}.html", "w").write(h)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); q = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        for n in ("one", "two", "three"): q.goto("file://" + O + f"sig_{n}.html"); q.wait_for_timeout(250); q.screenshot(path=O + f"sig_{n}.png")
        b.close()
