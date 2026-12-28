"""FROM PAD TO BLOOB (Dec 28: "I really don't like any of those.  The folder tab is best, but what other ways are there?"), pressed before the owner sees it.

    ENG=webkit PART=over|deck [ONLY=sheet,fold] python harness/lab/museum/way/press.py PAGE OUT [light|dark]

Each way on tall paper, wide and in Flip: what is to be touched can be seen, it goes over with something moving in between, writes, signs, is seen by the name, and comes back, with nothing
left lying on the paper; the cord pulled by a finger; and the answers kept."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"; ENG, PART, ONLY = os.environ.get("ENG", "chromium"), os.environ.get("PART", "over more deck").split(), (os.environ.get("ONLY") or "pill,sheet,folder,fold,cord,hold,word,tabs").split(","); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad, T, shots = 0, f"{ENG} {TH}", []
def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + T + " " + what, flush=True)
def picture(name, high, per):
    if not shots: return
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear(); ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims); o = Image.new("RGB", (per * (w + 8) - 8, -(-len(ims) // per) * (high + 8) - 8), "#777")
    for n, i in enumerate(ims): o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(os.path.join(OUT, f"{ENG}-{TH}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO(); o.save(raw, "JPEG", quality=78); t = base64.b64encode(raw.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}"); [print("PIC|" + t[i:i + 900]) for i in range(0, len(t), 900)]; print("ENDPICTURE", flush=True)
STORE = """(() => { const K = 'st', all = () => JSON.parse(localStorage.getItem(K) || '{}'), snap = (id, v) => ({ id, exists: v !== undefined, data: () => v, metadata: { fromCache: false } }); const doc = (p) => ({ get: async () => snap(p, all()[p]), set: async (d) => { await new Promise(r => setTimeout(r, 60)); const a = all(); a[p] = d; localStorage.setItem(K, JSON.stringify(a)); }, onSnapshot: (f) => { setTimeout(() => f(snap(p, all()[p])), 60); return () => {}; } });
  window.claude = { use: async (n) => n === 'db' ? { doc, collection: (c) => ({ onSnapshot: (f) => { setTimeout(() => { const a = all(); f({ docs: Object.keys(a).filter(p => p.startsWith(c + '/')).map(p => snap(p.slice(c.length + 1), a[p])), metadata: { fromCache: false } }); }, 60); return () => {}; } }) } : null }; })()"""
FIND = """(side) => { const l = [...document.querySelectorAll('.ph [data-side="' + side + '"]')].map((e) => { const s = e.querySelector('span,canvas,img') || e, r = s.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, h = document.elementFromPoint(x, y); return { x, y, w: r.width, seen: !!h && (h === e || e.contains(h)) && getComputedStyle(e).visibility !== 'hidden' }; }).filter((x) => x.w); return l.find((x) => x.seen) || l[0]; }"""
LEFT = "() => { const p = MOCK.live.phone, s = p.leaf.stage; return [document.querySelectorAll('.ph .ghost, .ph .veil').length, s.style.transform, s.style.zIndex, p.leaf.moving, p.leaf.side, p.side, !!p.quietly]; }"
WATCH = """() => { const p = MOCK.live.phone, out = window.SEEN = [], end = performance.now() + 1500, q = (x) => document.querySelector('.ph ' + x), go = () => { const top = p.leaf.stage.getBoundingClientRect().top, b = q('.behind'), t = [...document.querySelectorAll('.ph .fold-tab')], c = q('.cord'), z = b && getComputedStyle(b).visibility !== 'hidden'; const L = p.leaf, full = (e) => +getComputedStyle(e).opacity > .98; out.push({ both: L.moving && full(L.fly) && full(L.base), strip: z ? +(top - b.getBoundingClientRect().top).toFixed(1) : null, tabs: t.map((x) => +(top - x.getBoundingClientRect().top).toFixed(1)), word: c ? c.querySelector('span').textContent : '', pull: c ? +(new DOMMatrix(getComputedStyle(c).transform).f).toFixed(1) : 0 }); if (performance.now() < end) requestAnimationFrame(go); }; requestAnimationFrame(go); }"""
STILL = "() => { const p = MOCK.live.phone; return !p.leaf.moving && !p.quietly && !(p.tops && p.tops.moving); }"
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    def fresh(**more): c = b.new_context(**more, viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); c.add_init_script(STORE); q = c.new_page(); q.errs = []; q.on("pageerror", lambda e: q.errs.append(str(e)[:300])); q.on("requestfailed", lambda r: q.errs.append("failed " + r.url[-60:])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(900); return c, q
    if "over" in PART:
        c, q = fresh()
        for d in ONLY:
            for kind in ("tall", "wide", "flip"):
                q.evaluate("([d, k]) => { MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d), 1); }", [d, kind]); q.wait_for_function("() => MOCK.live.phone", timeout=9000); q.evaluate("(k) => document.querySelector(`#kinds [data-kind='${k}']`).click()", kind); q.wait_for_timeout(250); q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 20); }"); q.wait_for_timeout(200)
                f = q.evaluate(FIND, 1); shots.append(q.locator(".ph").screenshot()) if kind != "wide" else None
                if kind == "flip": i = Image.open(io.BytesIO(shots[-1])).convert("RGB"); k = i.width / 402; i = i.crop((0, round(600 * k), i.width, round(690 * k))).resize((402, 90)); n = sum(1 for r, g, b in list(i.getdata()) if b > 200 and b - g > 90); say(n > 500, f"{d}, flip: its pages stand under the drawing ({n} of Blooby's own violet there)")
                q.touchscreen.tap(f["x"], f["y"]); q.wait_for_timeout(190); mid = q.evaluate(STILL); shots.append(q.locator(".ph").screenshot()) if kind == "tall" else None; q.wait_for_function(STILL, timeout=9000); q.wait_for_timeout(450); a = q.evaluate(LEFT); g = q.evaluate(FIND, 0)
                [q.locator(f'.ph .key[data-k="{k}"]').tap() for k in "hi"]; q.wait_for_timeout(250); shots.append(q.locator(".ph").screenshot()) if kind == "tall" else None; q.locator(".ph .ok").tap(); q.wait_for_timeout(1700); t = q.evaluate("() => [MOCK.live.phone.text, MOCK.live.phone.leaf.btn.hidden]")
                if d != "tabs": q.locator(".ph .signed").tap(); q.wait_for_function("() => { const p = MOCK.live.phone; return p.seeing && p.leaf.side === 1 && !p.leaf.moving && !p.leaf.plain; }", timeout=12000); q.wait_for_timeout(200)
                shots.append(q.locator(".ph").screenshot()) if kind != "wide" else None; h = q.evaluate(FIND, 0)
                if d == "hold": q.evaluate("() => MOCK.live.phone.go(0)")      # (while it is being seen the tools step away, and the name is the way back)
                else: q.touchscreen.tap(h["x"], h["y"])
                q.wait_for_timeout(200); q.wait_for_function(STILL, timeout=9000); q.wait_for_timeout(350); z = q.evaluate(LEFT); say(f["seen"] and g["seen"] and not mid and a == [0, "", "", False, 1, 1, False] and t == ["Hi", d == "tabs"] and (h["seen"] or d == "hold") and z == [0, "", "", False, 0, 0, False], f"{d}, {kind}: seen, over with something moving, written, signed, back, and nothing left on the paper {'' if z == [0, '', '', False, 0, 0, False] and a == [0, '', '', False, 1, 1, False] and not mid else (f, g, mid, a, t, h, z)}")
            if d in ("sheet", "folder", "cord"):      # read on every frame, there and back
                for to in (1, 0):
                    q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 20); }"); q.wait_for_timeout(150); f = q.evaluate(FIND, to); q.evaluate(WATCH); q.touchscreen.tap(f["x"], f["y"]); q.wait_for_timeout(1750); s = q.evaluate("() => window.SEEN")
                    if d != "sheet": n = sum(1 for x in s if x["both"]); say(n == 0, f"{d}: never the drawing and the words both at full strength ({n} frames)")
                    if d == "sheet":
                        v = [x["strip"] for x in s]; k = next((i for i, x in enumerate(v) if x is None), 0); a = [x for x in v[k:] if x is not None]; ok = bool(a) and a[0] < 12 and all(z >= y - .6 for y, z in zip(a, a[1:])) and abs(a[-1] - 24) < 1; say(ok, f"sheet: the strip comes up from behind the paper, never a flash of it ({a[:7]} to {a[-1:]})")
                    if d == "folder":
                        w = [x["tabs"][to] for x in s]; u = sorted(set(w)); ok = len([x for x in u if u[0] + .4 < x < u[-1] - .4]) > 1; say(ok, f"folder: the tab glides to the front ({u[0]} to {u[-1]}, {len(u)} places on the way)")
                    if d == "cord":
                        w = [x["word"] for x in s]; i = next((i for i, x in enumerate(w) if x != w[0]), 0); ok = i > 0 and max(x["pull"] for x in s[:i + 1]) > 9; say(ok, f"cord: it is pulled, and then the light and its word change (after {max([x['pull'] for x in s[:i + 1]] or [0])}px)")
            if d == "pill":
                q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 20); }"); q.wait_for_timeout(150); fit = q.evaluate("() => { const h = document.querySelector('.pill .in'); return [...h.children].map((s) => { const r = document.createRange(); r.selectNodeContents(s); return +(s.getBoundingClientRect().width - r.getBoundingClientRect().width).toFixed(1); }); }"); say(min(fit) >= 4, f"pill: each word has room in its half ({fit}px to spare)")
                P = "() => { const p = MOCK.live.phone, L = p.leaf; return [p.side, +(+L.base.style.opacity || 0).toFixed(2), +(+L.fly.style.opacity || 0).toFixed(2), +p.tops.q.toFixed(2), L.moving]; }"
                f = q.evaluate(FIND, 0); push = lambda px: [(q.mouse.move(f["x"] + px * k / 16, f["y"]), q.wait_for_timeout(12)) for k in range(1, 17)]
                q.mouse.move(f["x"], f["y"]); q.mouse.down(); push(20); q.wait_for_timeout(120); a = q.evaluate(P); shots.append(q.locator(".ph").screenshot()); q.mouse.up(); q.wait_for_timeout(500); z = q.evaluate(P); say(a[0] == 0 and .2 < a[1] < .95 and .05 < a[2] < .8 and .3 < a[3] < .5 and z == [0, 1, z[2], 0, False], f"pill: pushed a third of the way the drawing is a third gone, and let go it comes back ({a} then {z})")
                q.mouse.move(f["x"], f["y"]); q.mouse.down(); push(40); a = q.evaluate(P); q.mouse.up(); q.wait_for_timeout(1100); z = q.evaluate(P); say(a[3] > .8 and a[1] < .15 and z[0] == 1 and z[3] == 1 and not z[4], f"pill: pushed across, it is Bloob ({a} then {z})")
                g = q.evaluate(FIND, 1); q.touchscreen.tap(g["x"], g["y"]); q.wait_for_timeout(110); a = q.evaluate(P); q.wait_for_timeout(500); z = q.evaluate(P); say(z[0] == 1 and z[3] == 1 and .8 < a[3] < 1, f"pill: the word you are on, touched, only shows which way it goes ({a[3]} then {z[3]})")
                q.touchscreen.tap(f["x"], f["y"]); q.wait_for_timeout(900); z = q.evaluate(P); say(z[0] == 0 and z[3] == 0, "pill: and the other word brings the drawing back"); q.evaluate("() => { document.querySelector('#made [data-of=violet]').click(); }"); q.locator('[data-say="yes"]').first.tap(); q.wait_for_timeout(300); s = q.evaluate("() => JSON.parse(localStorage.getItem('st') || '{}')['answers/pill']"); say(bool(s) and s["say"] == "yes" and s["of"] == "violet", f"pill: what it is made of is kept with the answer ({s and s.get('of')})"); q.wait_for_timeout(700)
            if d == "cord":
                f = q.evaluate(FIND, 1); q.mouse.move(f["x"], f["y"]); q.mouse.down(); [(q.mouse.move(f["x"], f["y"] + 2 * k), q.wait_for_timeout(12)) for k in range(1, 17)]; shots.append(q.locator(".ph").screenshot()); q.mouse.up(); q.wait_for_timeout(1500); s = q.evaluate("() => [MOCK.live.phone.side, +document.querySelector('.lit-paper').style.opacity, document.querySelector('.cord').style.transform]"); say(s == [1, 1, ""], f"cord: pulled down by a finger, the light is on, and the cord hangs still ({s})")
                f = q.evaluate(FIND, 0); q.mouse.move(f["x"], f["y"]); q.mouse.down(); [(q.mouse.move(f["x"], f["y"] + k), q.wait_for_timeout(12)) for k in range(1, 9)]; q.mouse.up(); q.wait_for_timeout(1300); say(q.evaluate("() => MOCK.live.phone.side") == 1, "cord: a little tug, let go, changes nothing")
        say(not q.errs, f"nothing went wrong {q.errs}"); picture("over-" + ONLY[0], 560, 10); c.close()
    if "more" in PART:
        c, q = fresh()
        for d in ONLY:
            q.evaluate("(d) => { MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d), 1); }", d); q.wait_for_function("() => MOCK.live.phone", timeout=9000); q.wait_for_timeout(300); q.locator("#forme").tap(); q.wait_for_function("(tabs) => { const p = MOCK.live.phone; return p.text.length > 20 && !p.leaf.moving && (p.seeing || tabs && !p.typing) && p.leaf.side === 1; }", arg=d == "tabs", timeout=30000); q.wait_for_timeout(300); a = q.evaluate(LEFT); say(a[:4] == [0, "", "", False], f"{d}: written for you, all the way ({q.evaluate('() => MOCK.live.phone.text')[:26]}…)"); shots.append(q.locator(".ph").screenshot())
        say(not q.errs, f"nothing went wrong {q.errs}"); c.close(); c, q = fresh(reduced_motion="reduce")
        for d in ONLY:
            q.evaluate("(d) => { MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d), 1); }", d); q.wait_for_function("() => MOCK.live.phone", timeout=9000); q.wait_for_timeout(200); q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 20); }"); r = []
            for to in (1, 0): f = q.evaluate(FIND, to); q.touchscreen.tap(f["x"], f["y"]); q.wait_for_timeout(260); r.append(q.evaluate(LEFT)); (shots.append(q.locator(".ph").screenshot()) if to else None)
            say(r == [[0, "", "", False, 1, 1, False], [0, "", "", False, 0, 0, False]], f"{d}: with less motion, there and back at once {'' if r[1][4:6] == [0, 0] else r}")
        say(not q.errs, f"nothing went wrong {q.errs}"); picture("more-" + ONLY[0], 560, 8); c.close()
    if "deck" in PART:
        c, q = fresh(); say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, "the page is its own width"); shots.append(q.screenshot()); q.locator("#start").tap(); q.wait_for_function("() => MOCK.live && MOCK.live.phone", timeout=9000); q.wait_for_timeout(500); shots.append(q.screenshot()); y = q.evaluate("() => [Math.round(document.querySelector('.say').getBoundingClientRect().bottom), Math.round(document.querySelector('.ph').getBoundingClientRect().top)]"); q.locator('[data-say="no"]').first.tap(); q.wait_for_timeout(1000); q.locator('[data-say="yes"]').first.tap(); q.wait_for_timeout(1000); a = q.evaluate("() => [MOCK.at, { ...MOCK.said }]"); say(a == [2, {"pill": "no", "sheet": "yes"}], f"No, Yes, and on ({a}); Yes and No end {y[0]}px down, the phone begins at {y[1]}")
        q.locator("#all").tap(); q.wait_for_timeout(500); shots.append(q.screenshot()); s = q.evaluate("() => [document.querySelectorAll('.row').length, document.querySelector('#sum').textContent]"); say(s == [8, "1 yes, 1 no, 6 to go."], f"See all: {s}"); q.reload(); q.wait_for_timeout(1100); a = q.evaluate("() => [{ ...MOCK.said }, document.querySelector('#start').textContent]"); say(a == [{"pill": "no", "sheet": "yes"}, "Go on"], f"opened again: there ({a})"); gone = q.evaluate("() => { MOCK.show(8); return [...document.querySelectorAll('img')].length; }"); q.wait_for_timeout(600); gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.complete && !i.naturalWidth).length"); say(not gone and not q.errs, f"nothing missing and nothing went wrong {gone} {q.errs}"); picture("deck", 620, 5); c.close()
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
