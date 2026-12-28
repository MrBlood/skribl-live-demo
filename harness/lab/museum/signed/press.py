"""THE SIGNATURE ON OTHER DRAWINGS, AND FIVE MORE (Dec 28: "I like them all.  I still want more and also do several drawings in the signature style so I can
see how it looks with other drawings"), pressed before the owner sees them.

    ENG=webkit PART=signed|five|places [ONLY=night,water] python harness/lab/museum/signed/press.py PAGE OUT [light|dark]

Seven signed drawings there and back, by the name and by a finger, and on a Home that scrolls; the five there and back, by a press and by a finger; and each
of the five in its four places."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"
ENG, PART = os.environ.get("ENG", "chromium"), os.environ.get("PART", "signed five places"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
WAYS, SEVEN = (os.environ.get("ONLY") or "night,water,tide,flip,wind").split(","), ["snail", "cat", "jellyfish", "pug", "skull", "mirror", "footballer"]
bad, T, shots = 0, f"{ENG} {TH}", []


def say(ok, what):
    global bad
    bad += not ok
    print(("  ok   " if ok else "  NOT  ") + T + " " + what, flush=True)


def picture(name, high=560, per=6):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear()
    ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims)
    o = Image.new("RGB", (per * (w + 8) - 8, -(-len(ims) // per) * (high + 8) - 8), "#777")
    for n, i in enumerate(ims):
        o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(os.path.join(OUT, f"{ENG}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO(); o.save(raw, "JPEG", quality=76); t = base64.b64encode(raw.getvalue()).decode(); print(f"PICTURE {ENG}-{name}")
        for i in range(0, len(t), 900):
            print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


# What is painted in the air, half way: how much of the canvas the ink moves on has something on it (a place is not a picture).
AIR = """(p) => { const f = p.fly || p.stage.querySelector('.fly,.sea'); if (!f || f.width < 40 || getComputedStyle(f).visibility === 'hidden') return 0; const d = f.getContext('2d').getImageData(0, 0, f.width, f.height).data; let n = 0, all = 0;
  for (let i = 3; i < d.length; i += 148) { all++; if (d[i] > 40) n++; } return +(100 * n / all).toFixed(2); }"""
SAY = "(p) => ({ side: p.side, s: +p.s.toFixed(3), moving: p.moving, at: [].concat(p.at).map(Math.round) })"
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q, errs = c.new_page(), []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:]))
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1000)
    say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, "the page is its own width"); shots.append(q.screenshot())

    def centre(sel):
        q.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel); q.wait_for_timeout(300)

    def slide(sel, dx, n=24, x0=None, up=0):
        r = q.locator(sel).bounding_box(); x, y = r["x"] + (x0 if x0 is not None else 40 if dx > 0 else r["width"] - 40), r["y"] + r["height"] * (.9 if up else .4)
        q.mouse.move(x, y); q.mouse.down()
        for i in range(1, n + 1):
            q.mouse.move(x + dx * i, y - up * i + (i % 3)); q.wait_for_timeout(14)

    if "signed" in PART:
        for d in SEVEN:
            s = f'.signs-at[data-sign="{d}"]'; centre(s); st = "(d) => (%s)(MOCK.sign(d))" % SAY
            q.locator(f"{s} .signed").tap(); q.wait_for_timeout(750); half = q.evaluate(st, d); air = q.evaluate("(d) => (%s)(MOCK.sign(d))" % AIR, d); shots.append(q.screenshot()); q.wait_for_timeout(1500); a = q.evaluate(st, d); shots.append(q.screenshot())
            q.locator(f"{s} .signed").tap(); q.wait_for_timeout(2250); z = q.evaluate(st, d)
            say(0 < half["s"] < 1 and air > .4 and a["side"] == 1 and not a["moving"] and z["side"] == 0 and z["s"] == 0 and not z["moving"], f"{d}: the name, there and back ({half['s']}, {air}% of it ink in the air, {a['side']}, {z['side']})")
        for d in ("snail", "pug"):
            s = f'.signs-at[data-sign="{d}"]'; centre(s); slide(s, 10); p = q.evaluate("(d) => (%s)(MOCK.sign(d))" % SAY, d); shots.append(q.screenshot()); chosen = q.evaluate("() => !getSelection().isCollapsed"); q.mouse.up(); q.wait_for_timeout(1700); e = q.evaluate("(d) => (%s)(MOCK.sign(d))" % SAY, d)
            say(.3 < p["s"] < .9 and e["side"] == e["s"] and not e["moving"] and not chosen, f"{d}: goes with a finger, and settles ({p['s']}, then {e['side']})")
        s = '.signs-at[data-sign="cat"]'; centre(s); q.locator(s).tap(position={"x": 60, "y": 60}); q.wait_for_timeout(1500); r = q.evaluate("(d) => (%s)(MOCK.sign(d))" % SAY, "cat"); say(500 < r["at"][0] < 5000, f"cat: a touch on the paper, and it draws itself again ({r['at'][0]} ms in)")
        picture(f"{TH}-signed", 520, 7)
        q.evaluate("() => { const r = document.querySelector('#feed').getBoundingClientRect(); scrollTo(0, r.top + scrollY); }"); q.wait_for_timeout(500)
        for d in ("cat", "jellyfish", "skull"):
            q.evaluate("(d) => { const R = document.querySelector('.roll'), e = R.querySelector(`.slot[data-sign='${d}']`).closest('.post'); R.scrollTop = e.offsetTop - 60; }", d); q.wait_for_timeout(700); shots.append(q.screenshot())
            q.locator(f'#feed .slot[data-sign="{d}"] .signed').tap(); q.wait_for_timeout(700); air = q.evaluate("(d) => (%s)(MOCK.sign(d, true))" % AIR, d); shots.append(q.screenshot()); q.wait_for_timeout(1500); a = q.evaluate("(d) => (%s)(MOCK.sign(d, true))" % SAY, d); shots.append(q.screenshot()); say(air > .4 and a["side"] == 1 and not a["moving"], f"on Home, {d}: its name, {air}% of it ink in the air, and its words are there")
        picture(f"{TH}-home", 620, 9)
    if "five" in PART:
        st = "(w) => (%s)(MOCK.get(w))" % SAY
        for w in WAYS:
            s = f'.hold[data-way="{w}"]'; centre(s); q.locator(f'{s} [data-side="1"]').first.tap(); q.wait_for_timeout(900); half = q.evaluate(st, w); air = q.evaluate("(w) => (%s)(MOCK.get(w))" % AIR, w); shots.append(q.screenshot()); q.wait_for_timeout(2500); a = q.evaluate(st, w); shots.append(q.screenshot())
            q.locator(f'{s} [data-side="0"]').first.tap(); q.wait_for_timeout(3300); z = q.evaluate(st, w)
            say(0 < half["s"] < 1 and air > .4 and a["side"] == 1 and not a["moving"] and z["side"] == 0 and z["s"] == 0 and not z["moving"], f"{w}: there and back ({half['s']}, {air}% painted on the way, {a['side']}, {z['side']})")
        for w in [x for x in WAYS if x in ("night", "flip", "wind")]:
            s = f'.hold[data-way="{w}"]'; centre(s); slide(s + ' .stage', 10); p = q.evaluate(st, w); shots.append(q.screenshot()); q.mouse.up(); q.wait_for_timeout(2400); e = q.evaluate(st, w)
            say(.3 < p["s"] < .9 and e["side"] == e["s"] and not e["moving"], f"{w}: goes with a finger, and settles ({p['s']}, then {e['side']})")
        if "tide" in WAYS:
            s = '.hold[data-way="tide"]'; centre(s); slide(s + ' .shore', 0, 20, 120, 8); q.wait_for_timeout(60); p = q.evaluate("() => MOCK.get('tide').pull"); shots.append(q.screenshot()); q.mouse.up(); q.wait_for_timeout(3000); e = q.evaluate(st, "tide"); say(.15 < p < .5 and e["side"] == 1 and not e["moving"], f"tide: the water comes up with a finger, and goes out by itself ({p:.2f}, then {e['side']})")
        picture(f"{TH}-five" + ("-" + WAYS[0] if len(WAYS) < 5 else ""), 560, 7)
    if "places" in PART:
        for w in WAYS:
            for place in ("home", "post", "pad", "desk"):
                q.evaluate("([w, p]) => { document.querySelector(`#which [data-way='${w}']`).click(); document.querySelector(`#where [data-place='${p}']`).click(); const r = document.querySelector('#ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - (p === 'desk' ? 200 : 0)); }", [w, place]); q.wait_for_timeout(420); rest = q.screenshot()
                press = lambda n: q.evaluate("(n) => MOCK.there.stage.querySelector(`[data-side='${n}']`).click()", n) if place == "desk" else q.locator(f'#ph [data-side="{n}"]').first.tap()
                press(1); q.wait_for_timeout(900); mid = q.screenshot(); q.wait_for_timeout(2400); a = q.evaluate("() => (%s)(MOCK.there)" % SAY); done = q.screenshot(); press(0); q.wait_for_timeout(3200); z = q.evaluate("() => (%s)(MOCK.there)" % SAY)
                say(a["side"] == 1 and not a["moving"] and z["side"] == 0 and z["s"] == 0 and not z["moving"], f"{w} {place}: there and back {'' if a['side'] == 1 and z['side'] == 0 else (a, z)}"); shots.extend([rest, mid, done] if place in ("post", "pad") else [rest] if place == "home" else [done])
        picture(f"{TH}-places" + ("-" + WAYS[0] if len(WAYS) < 5 else ""), 430, 8)
    gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).map(i => i.src.slice(-40))"); say(not gone and not errs, f"nothing missing and nothing went wrong {gone} {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
