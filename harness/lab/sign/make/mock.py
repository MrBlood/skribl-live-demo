import json, math, os, random, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness", "/home/user/skribl-live-demo"]
os.chdir("/home/user/skribl-live-demo")
from namesite import app, Asks, BASE, db, drawing, juno, line, OWN, owner, PHONE, See, sync_playwright, TALL
OUT = "/tmp/claude-0/s/828744287579/scratchpad/halo/"
rnd = random.Random(5)
def scrawl(cx, cy, rx, ry, turns, n=160, size=4, col="#111111", wob=.12):
    pts = []
    for k in range(n):
        a = k / n * turns * 2 * math.pi; r = 1 - .5 * k / n
        pts.append((cx + rx * r * math.cos(a) * (1 + wob * math.sin(a * 2.7)), cy + ry * r * math.sin(a) * (1 + wob * math.cos(a * 3.1))))
    return line(col, *pts, size=size)
def kitty(col="#111111"):      # (a scribble in the middle of a tall paper, a stand-in for the owner's own)
    L = [scrawl(.55, .47, .2, .11, 5, col=col), scrawl(.5, .6, .12, .1, 4, col=col), scrawl(.35, .69, .22, .05, 4, col=col), scrawl(.62, .42, .16, .08, 3, size=3, col=col)]
    L += [line(col, (.33, .42), (.2, .47), (.14, .53), (.3, .53), (.34, .57), (.41, .57), size=5), line(col, (.5, .44), (.62, .35), (.64, .4), size=5), line(col, (.44, .485), (.445, .486), size=18)]
    return L
def under(col):      # ...and lines that run on under the words at the foot
    return [line(col, *[(.02 + .96 * k / 30, .86 + .05 * math.sin(k * .9) + .012 * i) for k in range(31)], size=4) for i in range(3)] + [line(col, *[(.1 + .8 * k / 20, .9 + .05 * math.cos(k * 1.3)) for k in range(21)], size=5)]
def put(words, ground, lines):
    p = drawing(lines=lines, size=(402, 812), ground=ground)
    return Asks(juno).post("/posts", {"words": words, "payload": p})["post"]
S_ = {"purple": ("#9861fd", kitty()), "purple, lines under": ("#9861fd", kitty() + under("#111111")), "paper, lines under": ("#f6f2ea", kitty("#1f1b2e") + under("#7c5cff")), "night": ("#17131f", kitty("#f4f0ff")), "night, lines under": ("#17131f", kitty("#f4f0ff") + under("#c9bcff"))}
pids = {k: put("Skribl Kitty", *v) for k, v in S_.items()}
if __name__ == "__main__":
    with sync_playwright() as pw:
        b = pw.chromium.launch(); s = See(b, owner, **{**PHONE, "device_scale_factor": 3}); pg = s.pg
        pg.goto(BASE + f"/p/{pids['purple']}"); pg.wait_for_timeout(1500)
        print(pg.evaluate("() => [...document.querySelectorAll('.post-page button, .post-page [role=button]')].filter((e) => e.getClientRects().length).map((e) => [e.className, e.getAttribute('aria-label'), e.textContent.trim().slice(0, 20)])"))
        b.close()
