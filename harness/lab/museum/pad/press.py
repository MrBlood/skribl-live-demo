"""THE SIGNATURE IN THE PAD (Dec 28: "I really like the signature one.  How does that affect the editor? ..."), pressed before the owner sees it.

    ENG=webkit PART=hand|pad|looks|home [KIND=tall|wide|flip] python harness/lab/museum/pad/press.py PAGE OUT [light|dark]

A name signed and a drawing made with a finger, and both in the Pad and on Home; over by the word, typed on the keys, signed, seen by the name and back, on
tall paper, wide and in Flip; the corner alone and today's tabs; the name carried; no words, no name; Home, and the first time."""
import base64, functools, http.server, io, math, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"
ENG, PART, KINDS = os.environ.get("ENG", "chromium"), os.environ.get("PART", "hand pad looks home").split(), os.environ.get("KIND", "tall wide flip").split(); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad, T, shots = 0, f"{ENG} {TH}", []


def say(ok, what):
    global bad
    bad += not ok
    print(("  ok   " if ok else "  NOT  ") + T + " " + what, flush=True)


def picture(name, high=600, per=7):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear(); ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims)
    o = Image.new("RGB", (per * (w + 8) - 8, -(-len(ims) // per) * (high + 8) - 8), "#777")
    for n, i in enumerate(ims): o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(os.path.join(OUT, f"{ENG}-{TH}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO(); o.save(raw, "JPEG", quality=74); t = base64.b64encode(raw.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}")
        for i in range(0, len(t), 900): print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


AIR = """(L) => { const f = L.fly; if (f.width < 40 || getComputedStyle(f).visibility === 'hidden') return 0; const d = f.getContext('2d').getImageData(0, 0, f.width, f.height).data; let n = 0, all = 0; for (let i = 3; i < d.length; i += 148) { all++; if (d[i] > 40) n++; } return +(100 * n / all).toFixed(2); }"""
INK = """(e) => { if (!e || !e.offsetWidth || !e.width) return 0; const d = e.getContext('2d').getImageData(0, 0, e.width, e.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 60) n++; return n; }"""
ST = "() => { const p = MOCK.phone, L = p.leaf; return { side: p.side, typing: p.typing, seeing: p.seeing, signed: p.signed, text: p.text, at: L.side, s: +L.s.toFixed(3), moving: L.moving, name: !L.btn.hidden, ink: (%s)(L.btn.hidden ? null : L.sigs[0]) }; }" % INK
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q, errs = c.new_page(), []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1000); st = lambda: q.evaluate(ST); snap = lambda: shots.append(q.screenshot())
    say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, "the page is its own width")
    to = lambda s, y=0: (q.evaluate("([s, y]) => { const r = document.querySelector(s).getBoundingClientRect(); scrollTo(0, r.top + scrollY - y); }", [s, y]), q.wait_for_timeout(250))
    tap = lambda s: q.locator(s).first.tap()
    still = lambda: (q.wait_for_function("() => !MOCK.phone.leaf.moving && !MOCK.phone.leaf.signing", timeout=15000), q.wait_for_timeout(60))      # (a slow machine is waited for, by what it is waiting for)

    def pen(sel, line, n=26):
        r = q.locator(sel).bounding_box(); q.mouse.move(r["x"] + r["width"] * line(0)[0], r["y"] + r["height"] * line(0)[1]); q.mouse.down()
        for i in range(1, n + 1): x, y = line(i / n); q.mouse.move(r["x"] + r["width"] * x, r["y"] + r["height"] * y); q.wait_for_timeout(9)
        q.mouse.up()

    if "hand" in PART:
        to("#sign", 90); pen("#sign", lambda t: (.12 + .5 * t, .5 + .26 * math.sin(t * 21) * (1 - .4 * t)), 60); pen("#sign", lambda t: (.66 + .14 * math.sin(t * 6.3), .5 - .2 * math.cos(t * 6.3))); snap(); q.wait_for_timeout(1100)
        n = q.evaluate("() => [MOCK.ME.mine, MOCK.ME.name.s.length, MOCK.phone.leaf.d.name === MOCK.ME.name, scrollY, document.querySelector('#signsaid').textContent]"); say(n[0] and n[1] == 2 and n[2] and "your name" in n[4], f"signed with a finger, and the Pad has it ({n[1]} lines, {n[4]!r})")
        to("#draw", 60); y = q.evaluate("() => scrollY"); pen("#draw", lambda t: (.5 + .22 * math.sin(t * 6.3), .5 - .3 * math.cos(t * 6.3)), 40); tap('#inks [data-ink="#ff6f91"]'); pen("#draw", lambda t: (.4 + .2 * t, .6 + .1 * math.sin(t * 3.1))); snap(); q.wait_for_timeout(1300)
        d = q.evaluate("() => [MOCK.ME.drawn && MOCK.ME.drawn.length, MOCK.ME.drawn && MOCK.ME.drawn.map(s => s[0]), scrollY]"); say(d[0] == 2 and d[1] == ["#1f1b2e", "#ff6f91"] and abs(d[2] - y) < 2, f"drawn with a finger, in two inks, and the page stood still ({d})")
        to("#phone"); tap('#phone [data-side="1"]'); q.wait_for_timeout(500)
        for k in "ok hi": tap(f'#phone .key[data-k="{k}"]')
        tap("#phone .ok"); q.wait_for_timeout(1900); a = st(); snap(); say(a["signed"] and a["name"] and a["ink"] > 300, f"their own name, on their own words, on their own drawing ({a['ink']} painted)"); tap("#phone .signed"); q.wait_for_timeout(1250); air = q.evaluate("() => (%s)(MOCK.phone.leaf)" % AIR); snap(); q.wait_for_timeout(1700); z = st(); snap(); say(air > .25 and z["at"] == 1 and z["seeing"], f"...and their lines become their words ({air}% in the air)")
        to("#feed"); q.wait_for_timeout(500); snap(); m = q.evaluate("() => { const L = MOCK.leaf('mine'); return [L.d.text, L.d.name === MOCK.ME.name, L.d.drawn.length, L.btn.hidden, Math.round(L.btn.getBoundingClientRect().left - L.pill.getBoundingClientRect().right)]; }"); say(m[:4] == ["Ok hi", True, 2, False] and m[4] > 6, f"...and all of it is first on Home, a wide name on a tall drawing clear of the ▶ ({m})")
        to("#sign", 90); tap("#again"); q.wait_for_timeout(500); n = q.evaluate("() => [MOCK.ME.mine, document.querySelector('#signhere').hidden, document.querySelector('#again').hidden]"); say(n == [False, False, True], f"Sign again is a clean strip ({n})"); picture("hand")
    if "pad" in PART:
        for kind in KINDS:
            tap(f'#kinds [data-kind="{kind}"]'); q.wait_for_timeout(200); to("#phone"); snap(); a = st(); say(not a["name"] and not a["side"], f"{kind}: a drawing with no Bloob has no name")
            q.wait_for_timeout(200); on = q.evaluate("() => [...document.querySelectorAll('#phone .two button')].map(b => [b.innerText.trim(), getComputedStyle(b).color, getComputedStyle(b.lastChild).clipPath])"); say(on[0][1] != on[1][1] and "100%" not in on[0][2] and "100%" in on[1][2], f"{kind}: {on[0][0]} is the word you are on, with the stroke under it"); tap('#phone [data-side="1"]'); q.wait_for_timeout(420); still(); a = st(); snap(); say(a["side"] == 1 and a["at"] == 1 and a["typing"] and not a["name"], f"{kind}: over to an empty Bloob, with the keys up, and still no name")
            for k in "hi tm": tap(f'#phone .key[data-k="{k}"]')
            tap('#phone .key[data-k="<"]'); tap('#phone .key[data-k="o"]'); q.wait_for_timeout(1900); a = st(); snap(); say(a["text"] == "Hi to" and a["name"] == (kind != "tall"), f"{kind}: typed on its keys ({a['text']!r}), and signed as soon as the corner can be seen ({a['name']})")
            q.evaluate("() => { for (const k of ' you. come in, the door is open. the kettle is on.') MOCK.phone.type(k, true); }"); q.wait_for_timeout(400); snap(); tap("#phone .ok"); q.wait_for_timeout(1900); still(); a = st(); snap(); say(a["signed"] and a["name"] and a["ink"] > 300 and not a["typing"] and "Come in" in a["text"], f"{kind}: the keys go, and the name is there ({a['ink']} painted)")
            tap("#phone .signed"); q.wait_for_timeout(1280); h = st(); air = q.evaluate("() => (%s)(MOCK.phone.leaf)" % AIR); snap(); q.wait_for_timeout(1500); still(); a = st(); snap(); say(0 < h["s"] < 1 and air > .4 and a["at"] == 1 and a["seeing"] and not a["moving"], f"{kind}: the name, and the drawing becomes the words ({h['s']}, {air}% in the air)")
            tap("#phone .signed"); q.wait_for_timeout(1900); still(); a = st(); say(a["side"] == 0 and a["at"] == 0 and not a["seeing"], f"{kind}: touched again, the drawing and its tools"); tap("#phone .signed"); q.wait_for_timeout(1900); still(); a = st(); say(a["at"] == 1 and a["seeing"], f"{kind}: and from the drawing, straight there")
            q.locator("#phone .paper").tap(position={"x": 120, "y": 90}); q.wait_for_timeout(420); still(); a = st(); say(a["typing"] and not a["seeing"], f"{kind}: the words touched, and they can be changed"); tap("#phone .ok"); tap('#phone [data-side="0"]'); q.wait_for_timeout(420); still(); a = st(); say(a["at"] == 0 and not a["moving"] and a["name"], f"{kind}: back by the word, in a moment")
        if "wide" in KINDS or "tall" in KINDS:
            r = q.locator("#phone .signed").bounding_box(); x, y = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2; q.mouse.move(x, y); q.mouse.down()
            for i in range(1, 21): q.mouse.move(x - 9 * i, y - 1.5 * i); q.wait_for_timeout(10)
            q.mouse.up(); q.wait_for_timeout(900); a = st(); r2 = q.locator("#phone .signed").bounding_box(); snap(); say(r["x"] - r2["x"] > 150 and a["at"] == 0 and not a["moving"], f"carried with a finger, it stays where it was put, and goes nowhere ({r['x'] - r2['x']:.0f}px)"); to("#feed"); q.wait_for_timeout(500); snap(); h = q.evaluate("() => { const L = MOCK.leaf('mine'), n = L.btn.getBoundingClientRect(), p = L.pill.getBoundingClientRect(); return [+L.d.place[0].toFixed(2), 7 + Math.round(Math.max(p.left - n.right, n.left - p.right)), L.pill.innerText.trim()]; }"); say(h[0] < .55 and h[1] >= 8, f"...and there on Home, {h[1]}px of air between its ink and the ▶ ({h})")      # (a name has 7px of air of its own at either side); to("#phone")
            tap('#phone [data-side="1"]'); q.wait_for_timeout(600); q.locator("#phone .paper").tap(position={"x": 120, "y": 90}); q.wait_for_timeout(500); q.evaluate("() => { while (MOCK.phone.text) MOCK.phone.type('<', true); }"); q.wait_for_timeout(1000); a = st(); h = q.evaluate("() => MOCK.leaf('mine').d.words.length + ' ' + MOCK.leaf('mine').btn.hidden"); say(not a["name"] and not a["signed"] and h == "0 true", f"every word taken out, and the name goes with them, on Home too ({h})")
        picture("pad-" + KINDS[0], 560, 10)
    if "looks" in PART:
        tap('#looks [data-look="corner"]'); q.wait_for_timeout(200); to("#phone"); snap(); w = q.evaluate("() => document.querySelector('#phone .cornered').innerText.trim()"); tap("#phone .cornered"); q.wait_for_timeout(600); tap('#phone .key[data-k="h"]'); tap('#phone .key[data-k="i"]'); tap("#phone .ok"); q.wait_for_timeout(1900); a = st(); snap(); say(w == "Bloob" and a["name"] and a["text"] == "Hi" and q.evaluate("() => document.querySelector('#phone .cornered').hidden"), f"only the corner: {w!r}, and then the name")
        tap("#phone .signed"); q.wait_for_timeout(700); a = st(); tap("#phone .signed"); q.wait_for_timeout(2300); z = st(); snap(); say(a["at"] == 0 and z["at"] == 1 and z["seeing"], "only the corner: back to the drawing by the name, and over again")
        tap('#looks [data-look="tabs"]'); q.wait_for_timeout(200); to("#phone"); tap('#phone [data-side="1"]'); q.wait_for_timeout(200); snap(); q.wait_for_timeout(500); a = st(); snap(); tap('#phone [data-side="0"]'); q.wait_for_timeout(700); z = st(); say(a["at"] == 1 and z["at"] == 0 and not z["name"] and q.evaluate("() => MOCK.phone.leaf.trace.style.opacity") == "0", "today’s tabs: there and back, and no name")
        tap('#looks [data-look="two"]'); tap("#over"); q.wait_for_timeout(200); tap("#forme"); q.wait_for_timeout(2600); a = st(); snap(); say(a["typing"] and len(a["text"]) > 12, f"written for them ({a['text']!r}...)"); q.wait_for_timeout(5600); snap(); q.wait_for_function("() => MOCK.phone.seeing && MOCK.phone.leaf.side === 1 && !MOCK.phone.leaf.moving && MOCK.phone.auto && MOCK.phone.leaf.s === 1 && !MOCK.phone.leaf.plain", timeout=20000); a = st(); snap(); say(a["at"] == 1 and a["seeing"] and a["name"] and a["text"].endswith("door."), "...signed, and seen, by itself"); picture("looks")
    if "home" in PART:
        to("#feed"); say(q.evaluate("() => MOCK.leaf('alone').btn.hidden"), "Sam’s pug, with no Bloob, has no name")
        for d in ("mine", "blooby", "jellyfish", "dark"):
            q.evaluate("(d) => { const R = document.querySelector('.roll'), e = R.querySelector(`.slot[data-doc='${d}']`).closest('.post'); R.scrollTop = e.offsetTop - 60; }", d); q.wait_for_timeout(700); snap(); hit = q.evaluate("(d) => { const L = MOCK.leaf(d), p = L.pill.getBoundingClientRect(), n = L.btn.getBoundingClientRect(); return Math.round(Math.max(p.left - n.right, n.left - p.right)); }", d)
            tap(f'#feed .slot[data-doc="{d}"] .signed'); q.wait_for_timeout(760); air = q.evaluate("(d) => (%s)(MOCK.leaf(d))" % AIR, d); snap(); q.wait_for_timeout(1500); a = q.evaluate("(d) => [MOCK.leaf(d).side, MOCK.leaf(d).moving]", d); snap(); tap(f'#feed .slot[data-doc="{d}"] .signed'); q.wait_for_timeout(2300); z = q.evaluate("(d) => MOCK.leaf(d).side", d); say(air > .4 and a == [1, False] and z == 0 and hit > 6, f"on Home, {d}: there and back ({air}% in the air), and its name clear of the ▶ by {hit}px")
        q.wait_for_timeout(200); f = q.evaluate("() => { document.querySelector('.roll').scrollTop = 640; return MOCK.leaf('blooby').pg; }"); q.wait_for_timeout(450); g = q.evaluate("() => MOCK.leaf('blooby').pg"); say(f != g, f"Blooby waves on ({f}, then {g})")
        to("#meet"); q.wait_for_timeout(300); seen = []
        for t in (3200, 1500, 1900, 2300, 1900, 1900): q.wait_for_timeout(t); seen.append(q.evaluate("() => [document.querySelector('.tip').classList.contains('is-up'), MOCK.meet.leaf.side]")); snap()
        say([True, 0] in seen and [True, 1] in seen and seen[-1] == [False, 0], f"the first time: told, shown, and back ({seen})")
        tap("#first"); q.wait_for_timeout(4300); tap("#meet .signed"); q.wait_for_timeout(3200); a = q.evaluate("() => [MOCK.meet.id, document.querySelector('.tip').classList.contains('is-up'), MOCK.meet.leaf.moving]"); say(a == [0, False, False], f"...and a finger is listened to ({a})"); picture("home", 600, 9)
    q.evaluate("() => scrollTo(0, document.querySelector('#others').getBoundingClientRect().top + scrollY - 60)"); q.wait_for_timeout(600); gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).map(i => i.src.slice(-40))"); say(not gone and not errs, f"nothing missing and nothing went wrong {gone} {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)      # (green has to mean green)
