"""TODAY'S PLAYER, in full screen, on the quiet page's own drawings: real posts on a stand-in site. python3 now.py OUT [phone|desk] [n,n,...]"""
import json, os, sys
SKRIBL = os.environ.get("SKRIBL_TREE", "/home/user/skribl-live-demo"); sys.path[:0] = [SKRIBL + "/harness", SKRIBL]; os.chdir(SKRIBL)
from namesite import Asks, BASE, drawing, juno, owner, PHONE, See, sync_playwright
OUT, HOW = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "phone"; HERE = os.environ.get("QUIET", "/tmp/claude-0/s/828744287579/scratchpad/halo/quiet")
ten = json.loads(open(HERE + "/drawings.js").read()[len("window.DRAWINGS = "):].rstrip().rstrip(";")); pick = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0, 1, 4, 5]
def payload(d, w=402, h=812):
    x0, y0, x1, y1 = d["box"]; k = min((w - 56) / (x1 - x0), (h - 260) / (y1 - y0)); ox, oy = (w - (x1 - x0) * k) / 2 - x0 * k, 70 + (h - 260 - (y1 - y0) * k) / 2 - y0 * k; pts, groups = [], []
    for s in d["strokes"]:
        q = s["p"]; groups.append(len(q) // 4); pts += [{"x": round(q[i] * k + ox, 1), "y": round(q[i + 1] * k + oy, 1), "t": q[i + 3], "color": s["c"], "size": round(max(.8, q[i + 2] * k), 2), **({"start": True} if not i else {})} for i in range(0, len(q), 4)]
    from namesite import line
    p = drawing(lines=[line(s["c"], *[((s["p"][i] * k + ox) / w, (s["p"][i + 1] * k + oy) / h) for i in range(0, len(s["p"]), 4)], size=3) for s in d["strokes"]], size=(w, h), ground=d["paper"]); p["frames"][0].update(strokes=pts, strokeGroups=groups); return p
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for n in pick:
        d = ten[n]; post = Asks(juno).post("/posts", {"words": d["name"], "payload": payload(d)}); pid = post["post"]
        s = See(b, owner, **({**PHONE, "viewport": {"width": 402, "height": 740}, "device_scale_factor": 2} if HOW == "phone" else {"viewport": {"width": 1280, "height": 800}, "device_scale_factor": 1.5})); pg = s.pg; pg.goto(BASE + f"/p/{pid}"); pg.wait_for_timeout(900)
        pg.evaluate("() => document.querySelector('.post-page .skribl-inline-full').click()"); pg.wait_for_timeout(1300)
        pg.evaluate("() => { const b = document.querySelector('.watch-full #playerPlayBtn, .player-bar .player-btn.primary, .player-bar [aria-label=Pause]'); if (b && /Pause/.test(b.getAttribute('aria-label'))) b.click(); }"); pg.wait_for_timeout(700)
        print(d["name"], pg.evaluate("(f) => { const p = document.querySelector('.post-page .skribl-inline')._skriblInline || {}; const q = p.state(); if (p.seek) p.seek(q.totalMs * f); return [q.totalMs, p.state().elapsedMs, p.state().state]; }", .6)); pg.wait_for_timeout(500)
        for k in range(3): pg.mouse.move(180 + 8 * k, 300 + 5 * k); pg.evaluate("() => ['pointermove', 'mousemove', 'touchstart'].forEach((t) => document.querySelector('.player-bar').dispatchEvent(new Event(t, { bubbles: true })))"); pg.wait_for_timeout(60)
        pg.wait_for_timeout(420); pg.screenshot(path=f"{OUT}/now_{HOW}_{n}.png"); s.close()
    b.close()
