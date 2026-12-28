"""EIGHT MORE WAYS (Dec 28: "Show me several more ideas"), pressed in the iPhone's engine before the owner sees them.

    ENG=webkit [PART=ways|places] python harness/lab/museum/more/press.py PAGE OUT [light|dark]

Every way there and back on the page, the violet light held and moved, the two panels slid with a finger, and each way in each of its four places;
what was wrong is said, and the pictures are in the log (harness/lab/iphone/read.py puts them back together)."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"
ENG, PART = os.environ.get("ENG", "chromium"), os.environ.get("PART", "ways places"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
WAYS, bad = ["label", "leaf", "violet", "opera", "seal", "note", "panels", "words", "now"], 0


def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + what, flush=True)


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
BIG = "(w) => (%s)(MOCK.get(w))" % SAY
THERE = "() => (%s)(MOCK.there)" % SAY
END1 = 12013
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q, errs = c.new_page(), []
    q.on("pageerror", lambda e: errs.append(str(e)[:200])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:]))
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1300); T = f"{ENG} {TH}"
    say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, f"{T}: the page is its own width"); shots = [q.screenshot()]
    # A word is never cut, nor on another, wherever it stands.
    WORDS = """(root) => { const bad = [], t = (e) => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); }, R = document.querySelector(root), all = [...R.querySelectorAll('.name,.two button,.card b,.card span span,.pt-tab span,.op-back')].filter(e => { let o = 1; for (let n = e; n && n !== R; n = n.parentElement) o *= +getComputedStyle(n).opacity; return o > .5; });
      for (const e of all) { const r = t(e); if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow === 'hidden') bad.push('cut: ' + e.textContent); if (r.left < 0 || r.right > innerWidth + .5) bad.push('off the side: ' + e.textContent); for (const f of all) if (f !== e && !f.contains(e) && !e.contains(f)) { const u = t(f); if (Math.min(r.right, u.right) - Math.max(r.left, u.left) > 1 && Math.min(r.bottom, u.bottom) - Math.max(r.top, u.top) > 1) bad.push(e.textContent + ' on ' + f.textContent); } } return [...new Set(bad)]; }"""
    TO = lambda box, n: f'{box} [data-side="{n}"]'
    if "ways" in PART:
        for way in WAYS:
            h = f'.hold[data-way="{way}"]'; q.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", h); q.wait_for_timeout(350); w0 = q.evaluate(WORDS, h)
            press = q.locator(TO(h, 1)).first
            press.tap(); q.wait_for_timeout(330); half = q.evaluate(BIG, way); mid = q.screenshot(); q.wait_for_timeout(2300); a = q.evaluate(BIG, way); end = q.screenshot(); w1 = q.evaluate(WORDS, h)
            q.locator(TO(h, 0)).first.tap(); q.wait_for_timeout(1500); z = q.evaluate(BIG, way); shots += [mid, end]
            say(a["side"] == 1 and a["s"] == 1 and not a["moving"] and a["at"][1] > 900 and z["side"] == 0 and z["s"] == 0 and not z["moving"] and not w0 and not w1, f"{T} {way}: there and back (part-way {half['s']}; {a}; {z}) {w0 + w1 or ''}")
        picture(f"{TH}-ways", shots, 620, 5); shots = []
        # The violet light, taken from its place and moved over the drawing; let go, it goes home, and nothing is turned.
        q.evaluate("() => document.querySelector('.hold[data-way=violet]').scrollIntoView({ block: 'center' })"); q.wait_for_timeout(300)
        r = q.locator(".hold[data-way=violet] .vl-go").bounding_box(); x, y = r["x"] + 8, r["y"] + 13; q.mouse.move(x, y); q.mouse.down()
        for i in range(1, 25): q.mouse.move(x - 8 * i, y + 5 * i); q.wait_for_timeout(16)
        held = q.evaluate("() => { const p = MOCK.get('violet'), v = p.stage.querySelector('.vl'); return [!!p.beam, getComputedStyle(v).visibility, getComputedStyle(v).clipPath, p.side, p.at[1]]; }"); shots.append(q.screenshot()); q.mouse.up(); q.wait_for_timeout(700)
        gone = q.evaluate("() => { const p = MOCK.get('violet'), v = p.stage.querySelector('.vl'); return [!!p.beam, getComputedStyle(v).visibility, p.side, p.at[1], p.moving]; }")
        say(held[0] and held[1] == "visible" and "circle(" in held[2] and held[4] >= END1 and gone == [False, "hidden", 0, 0, False], f"{T}: the light goes with the finger, and home when let go ({held}; {gone})")
        # The panels go with a finger, rest at an end, and choose nothing on the page.
        q.evaluate("() => document.querySelector('.hold[data-way=panels]').scrollIntoView({ block: 'center' })"); q.wait_for_timeout(300)
        r = q.locator(".hold[data-way=panels] .stage").bounding_box(); x, y = r["x"] + 300, r["y"] + 120; q.mouse.move(x, y); q.mouse.down()
        for i in range(1, 17): q.mouse.move(x - 9 * i, y); q.wait_for_timeout(16)
        p = q.evaluate(BIG, "panels"); shots.append(q.screenshot()); chosen = q.evaluate("() => !getSelection().isCollapsed"); q.mouse.up(); q.wait_for_timeout(1100); e = q.evaluate(BIG, "panels")
        say(.3 < p["s"] < .55 and e["s"] in (0, 1) and e["side"] == e["s"] and not e["moving"] and not chosen, f"{T}: the panels go with the finger and rest at an end ({p['s']}, then {e['s']}), and choose nothing on the page ({chosen})")
        picture(f"{TH}-held", shots, 620, 2); shots = []
    if "places" in PART:
        for way in WAYS:
            for place in ("home", "post", "pad", "desk"):
                q.evaluate("([w, p]) => { document.querySelector(`#which [data-way='${w}']`).click(); document.querySelector(`#where [data-place='${p}']`).click(); const r = document.querySelector('#ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - (p === 'desk' ? 200 : 0)); }", [way, place]); q.wait_for_timeout(330)
                w0 = q.evaluate(WORDS, "#ph"); rest = q.screenshot()
                if place == "desk": q.evaluate("() => MOCK.there.stage.querySelector('[data-side=\"1\"]').click()")
                else: q.locator(TO("#ph", 1)).first.tap()
                q.wait_for_timeout(1750); a = q.evaluate(THERE); w1 = q.evaluate(WORDS, "#ph"); open_ = q.screenshot()
                if place == "desk": q.evaluate("() => MOCK.there.stage.querySelector('[data-side=\"0\"]').click()")
                else: q.locator(TO("#ph", 0)).first.tap()
                q.wait_for_timeout(1300); z = q.evaluate(THERE)
                say(a["side"] == 1 and a["s"] == 1 and z["side"] == 0 and z["s"] == 0 and not z["moving"] and not w0 and not w1, f"{T} {way} {place}: there and back {'' if a['side'] == 1 and z['side'] == 0 else (a, z)} {w0 + w1 or ''}")
                if place in ("home", "pad") or place == "post": shots += [rest if place == "home" else open_]
        picture(f"{TH}-places", shots, 480, 9)
    gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).map(i => i.src.slice(-40))")
    say(not gone and not errs, f"{T}: nothing missing and nothing went wrong {gone} {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
