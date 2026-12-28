"""FIVE IN THEIR OWN INK (Dec 28: "I want something unique, elegant, intuitive, seamless, beautiful and unseen (signature)"), pressed before the owner sees them.

    ENG=webkit [PART=ways|places] [ONLY=sign,door] python harness/lab/museum/own/press.py PAGE OUT [light|dark]

Every way there and back, by a press and by a finger drawn across; the one bar slid from the drawing into the words; each way in each of its four places."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"
ENG, PART = os.environ.get("ENG", "chromium"), os.environ.get("PART", "ways places"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
WAYS, bad, T = (os.environ.get("ONLY") or "sign,door,pen,walk,wash").split(","), 0, f"{ENG} {TH}"


def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + T + " " + what, flush=True)


def picture(name, shots, high=560, per=6):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims); rows = -(-len(ims) // per)
    o = Image.new("RGB", (per * (w + 8) - 8, rows * (high + 8) - 8), "#777")
    for n, i in enumerate(ims): o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(os.path.join(OUT, f"{ENG}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO(); o.save(raw, "JPEG", quality=76); t = base64.b64encode(raw.getvalue()).decode(); print(f"PICTURE {ENG}-{name}")
        for i in range(0, len(t), 900): print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


SAY = "(p) => ({ side: p.side, s: +p.s.toFixed(3), at: p.at.map(Math.round), moving: p.moving, on: p.on })"
BIG, THERE = "(w) => (%s)(MOCK.get(w))" % SAY, "() => (%s)(MOCK.there)" % SAY
there = lambda a, z: a["side"] == 1 and a["s"] == 1 and not a["moving"] and z["side"] == 0 and z["s"] == 0 and not z["moving"]
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q, errs = c.new_page(), []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1000)
    say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, "the page is its own width"); shots = [q.screenshot()]
    see = lambda w: (q.evaluate("(w) => document.querySelector(`.hold[data-way='${w}']`).scrollIntoView({ block: 'center' })", w), q.wait_for_timeout(300))
    if "ways" in PART:
        for way in WAYS:
            see(way); h = f'.hold[data-way="{way}"]'
            if way == "pen": q.evaluate("() => { const p = MOCK.get('pen'); p.on = false; p.at[0] = 19569; p.paint(); p.put(0); }")
            q.locator(f'{h} [data-side="1"]').first.tap(); q.wait_for_timeout(650); half = q.evaluate(BIG, way); mid = q.screenshot(); q.wait_for_timeout(1900); a = q.evaluate(BIG, way); end = q.screenshot(); shots += [mid, end]
            q.locator(f'{h} [data-side="0"]').last.tap(); q.wait_for_timeout(2100); z = q.evaluate(BIG, way); say(there(a, z) and a["at"][1] > 400, f"{way}: there and back ({half['s']}; {a}; {z})")
        for way, dx in ((w, d) for w, d in (("sign", 11), ("walk", -10), ("wash", 11)) if w in WAYS):      # by a finger: part of the way, held, and let go
            see(way); r = q.locator(f".hold[data-way={way}] .stage").bounding_box(); x, y = r["x"] + (60 if dx > 0 else 330), r["y"] + 90; q.mouse.move(x, y); q.mouse.down()
            for i in range(1, 25): q.mouse.move(x + dx * i, y + (i % 5)); q.wait_for_timeout(14)
            p = q.evaluate("(w) => { const p = MOCK.get(w); return [+p.s.toFixed(3), (p.hand || []).length]; }", way); shots.append(q.screenshot()); chosen = q.evaluate("() => !getSelection().isCollapsed"); q.mouse.up(); q.wait_for_timeout(1900); e = q.evaluate(BIG, way)
            say((p[0] > .3 or p[1] > 20) and e["s"] in (0, 1) and e["side"] == e["s"] and not e["moving"] and not chosen, f"{way}: goes with a finger, and settles when let go ({p}, then {e['side']})"); q.evaluate("(w) => { const p = MOCK.get(w); if (p.side) p.turn(0); }", way); q.wait_for_timeout(1700)
        if "pen" in WAYS:
          see("pen"); r = q.locator(".hold[data-way=pen] .bar2").bounding_box(); y = r["y"] + 9; q.mouse.move(r["x"] + 60, y); q.mouse.down(); got = []
          for f in (.2, .45, .59, .62, .64, .7, .9): q.mouse.move(r["x"] + r["width"] * f, y); q.wait_for_timeout(50); got.append(q.evaluate("() => { const p = MOCK.get('pen'); return [p.side, +p.s.toFixed(2), Math.round(p.at[0]), Math.round(p.at[1])]; }")); shots.append(q.screenshot()) if f in (.62, .9) else None
          q.mouse.up(); say(got[0][0] == 0 and got[0][2] < got[1][2] < got[2][2] < 19569 and 0 < got[3][1] < got[4][1] < 1 and got[5][0] == 1 and got[5][3] < got[6][3], f"pen: one bar, slid from the drawing across into the words {got}")
        picture(f"{TH}-ways", shots, 620, 6); shots = []
    if "places" in PART:
        for way in WAYS:
            for place in ("home", "post", "pad", "desk"):
                q.evaluate("([w, p]) => { document.querySelector(`#which [data-way='${w}']`).click(); document.querySelector(`#where [data-place='${p}']`).click(); const r = document.querySelector('#ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - (p === 'desk' ? 200 : 0)); }", [way, place]); q.wait_for_timeout(420); rest = q.screenshot()
                # (the pen on a post is drawing: a dot on its way is pressed where it is, not waited for)
                press = (lambda n: q.evaluate("(n) => MOCK.there.stage.querySelector(`[data-side='${n}']`).click()", n)) if place == "desk" or (way, place) == ("pen", "post") else (lambda n: q.locator(f'#ph [data-side="{n}"]').last.tap())
                press(1); q.wait_for_timeout(500); mid = q.screenshot(); q.wait_for_timeout(2300); a = q.evaluate(THERE); open_ = q.screenshot(); press(0); q.wait_for_timeout(2100); z = q.evaluate(THERE)
                say(there(a, z), f"{way} {place}: there and back {'' if there(a, z) else (a, z)}"); shots += [rest, mid, open_] if place in ("post", "pad") else [rest] if place == "home" else [open_]
        picture(f"{TH}-places" + (("-" + WAYS[0]) if len(WAYS) < 5 else ""), shots, 430, 8)
    gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).map(i => i.src.slice(-40))"); say(not gone and not errs, f"nothing missing and nothing went wrong {gone} {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
