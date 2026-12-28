"""THE MUSEUM WAYS (Dec 28: "I'm not sure the tabs are the best looking way to show pad/bloob"), pressed in the iPhone's engine before the owner sees them.

    ENG=webkit python harness/lab/museum/press.py PAGE OUT [light|dark]

Every way there and back on the page, the silk pulled and let go, and each of the phone's three places; what was wrong is said, and the pictures are in
the log (harness/lab/iphone/read.py puts them back together)."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"
ENG = os.environ.get("ENG", "chromium")
os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print(("  ok   " if ok else "  NOT  ") + what, flush=True)


def picture(name, shots, high=900):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]
    ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]
    o = Image.new("RGB", (sum(i.width for i in ims) + 10 * (len(ims) - 1), high), "#777")
    x = 0
    for i in ims:
        o.paste(i, (x, 0))
        x += i.width + 10
    o.save(os.path.join(OUT, f"{ENG}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO()
        o.save(raw, "JPEG", quality=80)
        t = base64.b64encode(raw.getvalue()).decode()
        print(f"PICTURE {ENG}-{name}")
        for i in range(0, len(t), 900):
            print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


ONE = "(w) => { const p = MOCK.pieces.find(p => p.way === w); return { side: p.side, s: +p.s.toFixed(3), at: p.at.map(Math.round), moving: p.moving, on: p.on }; }"
PHONE = "() => { const p = MOCK.phone; return { side: p.side, s: +p.s.toFixed(3), at: p.at.map(Math.round), moving: p.moving }; }"
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH)
    q, errs = c.new_page(), []
    q.on("pageerror", lambda e: errs.append(str(e)[:200]))
    q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:]))
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
    q.wait_for_timeout(1500)
    n = q.evaluate("() => [document.documentElement.scrollWidth - innerWidth, MOCK.pieces.length, [...document.querySelectorAll('.stage')].filter(e => { const t = (x) => { const r = document.createRange(); r.selectNodeContents(x); return r.getBoundingClientRect(); }, n = [...e.querySelectorAll('.name')]; if (!n.length) return false; const [a, b] = n.map(t), l = e.querySelector('.lp-bar'), m = l && l.getBoundingClientRect(), w = e.getBoundingClientRect(); return a.right + 20 > (m ? m.left : b.left) || (m && m.right + 20 > b.left) || a.left < w.left || b.right > w.right; }).length]")
    say(n[0] <= 0 and n[1] == 4 and n[2] == 0, f"{ENG} {TH}: the page is its own width, four papers, no name on another or on the lamp {n}")
    top = q.screenshot()
    sides = []
    for way in ("light", "scroll", "panel", "now"):
        h = f'.hold[data-way="{way}"]'
        q.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", h)
        q.wait_for_timeout(250)
        there = f'{h} [data-side="1"]:not(.lamp)'
        q.locator(there).first.tap()
        q.wait_for_timeout(330)
        half = q.evaluate(ONE, way)
        mid = q.screenshot()
        q.wait_for_timeout(3000)
        a = q.evaluate(ONE, way)
        end = q.screenshot()
        q.locator(f'{h} [data-side="0"]:not(.lamp)').first.tap()
        q.wait_for_timeout(1500)
        z = q.evaluate(ONE, way)
        say(a["side"] == 1 and a["s"] == 1 and a["at"][1] > 900 and z["side"] == 0 and z["s"] == 0 and z["at"][0] > 19000, f"{ENG} {TH} {way}: there and back (part-way {half['s']}; {a}; {z})")
        sides += [mid, end]
    picture(f"{TH}-ways", [top] + sides, 760)
    # The lamp itself, a finger on the paper, and the silk pulled a third of the way and let go of.
    L = '.hold[data-way="light"]'
    q.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", L)
    q.wait_for_timeout(200)
    q.locator(f"{L} .lamp").tap()
    q.wait_for_timeout(1200)
    a = q.evaluate(ONE, "light")
    q.locator(f"{L} .paper").tap(position={"x": 200, "y": 240})
    q.wait_for_timeout(300)
    h = q.evaluate(ONE, "light")
    q.wait_for_timeout(400)
    k = q.evaluate(ONE, "light")
    say(a["side"] == 1 and h["at"][1] == k["at"][1] and not k["on"], f"{ENG} {TH}: the lamp turns the light, and a tap on the paper holds the words ({a['at'][1]}, {h['at'][1]}, {k['at'][1]})")
    q.evaluate("() => document.querySelector('.hold[data-way=scroll]').scrollIntoView({ block: 'center' })")
    q.wait_for_timeout(200)
    r = q.locator('.hold[data-way="scroll"] .pull.r').bounding_box()
    x, y = r["x"] + 18, r["y"] + 140
    q.mouse.move(x, y)
    q.mouse.down()
    for i in range(1, 15):
        q.mouse.move(x - 9 * i, y)
        q.wait_for_timeout(16)
    p, pull, chosen = q.evaluate(ONE, "scroll"), q.screenshot(), q.evaluate("() => !getSelection().isCollapsed")
    q.mouse.up()
    q.wait_for_timeout(1200)
    e = q.evaluate(ONE, "scroll")
    say(.25 < p["s"] < .45 and e["s"] in (0, 1) and e["side"] == e["s"] and not e["moving"] and not chosen, f"{ENG} {TH}: the silk goes with the finger and rests at an end ({p['s']}, then {e['s']}), and chooses nothing on the page ({chosen})")
    shots = [pull]
    for way in ("light", "scroll", "panel"):
        for place in ("home", "post", "pad"):
            q.locator(f'#which [data-way="{way}"]').tap()
            q.locator(f'#where [data-place="{place}"]').tap()
            q.wait_for_timeout(200)
            q.evaluate("() => { const p = document.querySelector('#ph').getBoundingClientRect(); scrollTo(0, p.top + scrollY); }")
            q.wait_for_timeout(500)
            rest = q.screenshot()
            q.locator('#ph [data-side="1"]:not(.lamp)').first.tap()
            q.wait_for_timeout(2600)
            a = q.evaluate(PHONE)
            shots += [rest, q.screenshot()] if way != "panel" else [q.screenshot()]
            q.locator('#ph [data-side="0"]:not(.lamp)').first.tap()
            q.wait_for_timeout(1300)
            z = q.evaluate(PHONE)
            say(a["side"] == 1 and z["side"] == 0 and not z["moving"], f"{ENG} {TH} {way} {place}: there and back")
            q.evaluate("() => document.querySelector('#which').scrollIntoView()")
            q.wait_for_timeout(120)
    picture(f"{TH}-places", shots[:8], 760)
    picture(f"{TH}-places2", shots[8:], 760)
    q.evaluate("() => document.querySelector('#deskPart').scrollIntoView()")
    q.wait_for_timeout(900)
    gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).map(i => i.src.slice(-40))")
    say(not gone and not errs, f"{ENG} {TH}: no picture missing and nothing went wrong {gone} {errs}")
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
