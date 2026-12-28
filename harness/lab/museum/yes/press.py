"""YES OR NO (Dec 28: "Crest a file artifact where I can say yes or no to all ideas.  They should all work so I can test, then say yes or no"), pressed before the owner sees it.

    ENG=webkit PART=names|own|answers [ONLY=night,tide] python harness/lab/museum/yes/press.py PAGE OUT [light|dark]

Every idea there and back by its own handle, with ink in between; the violet light carried in a finger; the Pad and the first time; and every answer kept, changed,
listed, found again after a reload, and never lost where the page's store cannot be reached. The store here is a stand-in that answers as the real one is documented to."""
import base64, functools, http.server, io, json, math, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"
ENG, PART, ONLY = os.environ.get("ENG", "chromium"), os.environ.get("PART", "names own answers").split(), [x for x in (os.environ.get("ONLY") or "").split(",") if x]; os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad, T, shots = 0, f"{ENG} {TH}", []


def say(ok, what):
    global bad
    bad += not ok
    print(("  ok   " if ok else "  NOT  ") + T + " " + what, flush=True)


def picture(name, high=560, per=9):
    if not shots: return
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear(); ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims)
    o = Image.new("RGB", (per * (w + 8) - 8, -(-len(ims) // per) * (high + 8) - 8), "#777")
    for n, i in enumerate(ims): o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(os.path.join(OUT, f"{ENG}-{TH}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO(); o.save(raw, "JPEG", quality=74); t = base64.b64encode(raw.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}")
        for i in range(0, len(t), 900): print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


# A stand-in for the page's store: documents by path, kept over a reload, a snapshot to whoever listens, and a moment to answer.
STORE = """(() => { const K = 'stand-in', all = () => JSON.parse(localStorage.getItem(K) || '{}'), hear = []; window.WRITES = []; const snap = (id, v) => ({ id, exists: v !== undefined, data: () => v && Object.freeze({ ...v }), metadata: { fromCache: false, hasPendingWrites: false } }), later = (f) => setTimeout(f, 120);
  const many = (c) => { const a = all(), docs = Object.keys(a).filter(p => p.startsWith(c + '/')).sort().map(p => snap(p.slice(c.length + 1), a[p])); return { docs, size: docs.length, empty: !docs.length, docChanges: () => [], metadata: { fromCache: false, hasPendingWrites: false } }; }, tellAll = () => hear.forEach(f => later(f));
  const doc = (p) => ({ id: p.split('/').pop(), path: p, get: async () => snap(p.split('/').pop(), all()[p]), set: (d) => new Promise((ok, no) => { if (window.BREAK) return later(() => no({ code: 'unavailable', message: '' })); later(() => { const a = all(); a[p] = JSON.parse(JSON.stringify(d)); localStorage.setItem(K, JSON.stringify(a)); window.WRITES.push([p, d.say != null ? d.say : d.text]); tellAll(); ok(); }); }), onSnapshot: (f) => { const g = () => f(snap(p.split('/').pop(), all()[p])); hear.push(g); later(g); return () => {}; } });
  const db = { doc, collection: (c) => ({ path: c, doc: (i) => doc(c + '/' + i), get: async () => many(c), onSnapshot: (f) => { const g = () => f(many(c)); hear.push(g); later(g); return () => {}; } }) }; window.claude = { use: async (n) => { await new Promise(r => setTimeout(r, 200)); return n === 'db' ? db : null; } }; })()"""
AIR = """() => { const L = MOCK.live, f = L.over && L.over.width > 40 ? L.over : L.fly; if (!f || f.width < 40) return 0; const d = f.getContext('2d').getImageData(0, 0, f.width, f.height).data; let n = 0, all = 0; for (let i = 3; i < d.length; i += 148) { all++; if (d[i] > 40) n++; } return +(100 * n / all).toFixed(2); }"""
ST = "() => { const p = MOCK.live; return { side: p.side, s: +(p.s || 0).toFixed(3), moving: !!p.moving }; }"
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()

    def fresh(store=True):
        c = b.new_context(viewport={"width": 402, "height": 760}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q = c.new_page(); q.errs = []
        q.on("pageerror", lambda e: q.errs.append(str(e)[:300])); q.on("requestfailed", lambda r: q.errs.append("failed " + r.url[-60:]))
        if store: c.add_init_script(STORE)
        q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(900); return c, q

    def rest(q, ms=12000): q.wait_for_function("() => !MOCK.live.moving", timeout=ms); q.wait_for_timeout(60)
    if "names" in PART or "own" in PART:
        c, q = fresh(); ids = q.evaluate("() => MOCK.IDEAS.map(x => [x.id, x.g, !!x.old, !!x.phone, !!x.meet, x.name])"); say(len(ids) == 22 and len({x[0] for x in ids}) == 22, f"{len(ids)} ideas"); say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, "the page is its own width")
        for i, (d, g, old, phone, meet, name) in enumerate(ids):
            if ONLY and d not in ONLY or ("own" if old else "names") not in PART: continue
            q.evaluate("(i) => MOCK.show(i, 1)", i); q.wait_for_timeout(500); shots.append(q.screenshot()); tall = q.evaluate("() => { const r = document.querySelector('.say').getBoundingClientRect(); return Math.round(r.bottom); }")
            if phone:
                q.wait_for_function("() => MOCK.live.phone", timeout=9000); q.wait_for_timeout(300); shots.append(q.screenshot())
                q.locator('#card [data-side="1"]').first.tap(); q.wait_for_timeout(600); [q.locator(f'#card .key[data-k="{k}"]').tap() for k in "hi"]; q.locator("#card .ok").tap(); q.wait_for_timeout(1900); q.locator("#card .signed").tap(); q.wait_for_timeout(1300); shots.append(q.screenshot()); q.wait_for_function("() => MOCK.live.phone.leaf.side === 1 && !MOCK.live.phone.leaf.moving && MOCK.live.phone.seeing", timeout=9000); a = q.evaluate("() => [MOCK.live.phone.text, MOCK.live.phone.signed]"); say(a == ["Hi", True], f"{name}: written, signed and seen ({a})"); shots.append(q.screenshot())
                q.locator("#kind").tap(); q.wait_for_timeout(300); say(q.evaluate("() => MOCK.live.phone.kind") == "flip", f"{name}: and in Flip"); continue
            if meet:
                q.wait_for_function("() => MOCK.live.leaf.side === 1", timeout=12000); say(q.evaluate("() => document.querySelector('.tip').classList.contains('is-up')"), f"{name}: it shows itself, and says so"); shots.append(q.screenshot()); q.wait_for_function("() => MOCK.live.leaf.side === 0 && !MOCK.live.leaf.moving && !document.querySelector('.tip').classList.contains('is-up')", timeout=12000); say(True, f"{name}: and is a drawing again"); continue
            hand = ".signed" if not old else '[data-side="1"]'; box = "() => { const e = [...document.querySelectorAll('.bench " + hand + "')].find(x => { const s = getComputedStyle(x); return x.offsetWidth && s.display !== 'none' && s.pointerEvents !== 'none' && +s.opacity > .4; }), r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.left, r.width]; }"; x, y, l, w = q.evaluate(box); x = min(x, 398) if d != "walk" else l + 14; top = q.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y), n = e && e.closest('[data-side],.signed'); if (!n) return 'nothing'; let k = 0, p = n; for (const c of document.querySelectorAll('.bench canvas')) { const r = c.getBoundingClientRect(); if (r.left < x && r.right > x && r.top < y && r.bottom > y && (+getComputedStyle(c).zIndex || 0) > (+getComputedStyle(p).zIndex || 0) && !p.contains(c)) k++; } return k ? 'under a picture' : 'seen'; }", [x, y]); say(top == "seen", f"{name}: what is to be touched can be seen ({top})"); q.touchscreen.tap(x, y)
            q.wait_for_function("() => MOCK.live.s > 0", timeout=6000); q.wait_for_timeout({"violet": 220, "seal": 50, "label": 200, "panel": 90, "scroll": 260, "leaf": 480, "lamp": 1500, "pen": 2000, "night": 1300}.get(d, 460));      # (from when it begins to move, not from when it was touched)
            h = q.evaluate(ST); air = q.evaluate(AIR) if not old else None; shots.append(q.screenshot()); rest(q); q.wait_for_timeout(1500 if old else 0); a = q.evaluate(ST); shots.append(q.screenshot()); say(0 < h["s"] < 1 and a["side"] == 1 and (old or air > .4), f"{name}: there, by its own handle ({h['s']}{'' if old else f', {air}% painted'}), Yes and No {tall}px down")
            if not old: q.locator(".bench .signed").tap()
            elif d in ("door",): q.touchscreen.tap(200, y)
            else: hand = '[data-side="0"]'; x, y, l, w = q.evaluate(box.replace('[data-side="1"]', hand)); q.touchscreen.tap(l + w - 14 if d == "walk" else max(6, min(x, 396)), y)
            q.wait_for_timeout(300); rest(q); z = q.evaluate(ST); say(z["side"] == 0 and z["s"] == 0, f"{name}: and back")
            if not old:
                r = q.locator(".bench .stage").bounding_box(); x, y = r["x"] + 40, r["y"] + r["height"] * .35; q.mouse.move(x, y); q.mouse.down(); [(q.mouse.move(x + 10 * k, y + k % 3), q.wait_for_timeout(12)) for k in range(1, 24)]; p = q.evaluate(ST); q.mouse.up(); rest(q); e = q.evaluate(ST); say(.3 < p["s"] < .9 and e["side"] == e["s"], f"{name}: goes with a finger, and settles ({p['s']}, then {e['side']})")
            if d == "violet":
                if q.evaluate("() => MOCK.live.side"): q.locator(".bench .signed").tap(); q.wait_for_timeout(300); rest(q)
                r = q.locator(".bench .signed").bounding_box(); x, y = r["x"] + r["width"] / 2, r["y"] + 20; q.mouse.move(x, y); q.mouse.down(); [(q.mouse.move(x - 8 * k, y - 5 * k), q.wait_for_timeout(12)) for k in range(1, 25)]; air = q.evaluate(AIR); shots.append(q.screenshot()); q.mouse.up(); q.wait_for_timeout(600); e = q.evaluate(ST); say(2 < air < 60 and e["side"] == 0 and not e["moving"], f"{name}: held, and carried over the drawing ({air}% lit), and home again")
            if d in ("night", "leaf"):
                for w in ("cat", "blooby"):
                    q.evaluate("(w) => MOCK.on(w)", w); q.wait_for_timeout(250); q.locator(".bench .signed").tap(); q.wait_for_timeout(300); rest(q); shots.append(q.screenshot()); say(q.evaluate(ST)["side"] == 1, f"{name}: on {w} too")
                q.evaluate("() => MOCK.on('house')")
        say(not q.errs, f"nothing went wrong {q.errs}"); picture(PART[0] + ("-" + ONLY[0] if ONLY else "")); c.close()
    if "answers" in PART:
        c, q = fresh(); r = q.locator("#sign").bounding_box(); q.mouse.move(r["x"] + 40, r["y"] + 80); q.mouse.down(); [(q.mouse.move(r["x"] + 40 + 4 * k, r["y"] + 75 + 30 * math.sin(k / 2.4)), q.wait_for_timeout(8)) for k in range(1, 60)]; q.mouse.up(); q.wait_for_timeout(200); shots.append(q.screenshot()); q.locator("#start").tap(); q.wait_for_timeout(500); say(q.evaluate("() => MOCK.at === 0 && MOCK.live.d.name.s.length === 1"), "signed, and it is that name on the first idea"); shots.append(q.screenshot())
        q.locator('[data-say="yes"]').tap(); q.wait_for_timeout(150); shots.append(q.screenshot()); q.wait_for_timeout(700); a = q.evaluate("() => [MOCK.at, MOCK.said.sign, WRITES]"); say(a == [1, "yes", [["answers/sign", "yes"]]], f"Yes: kept, and the next one comes ({a})")
        q.locator('[data-say="no"]').tap(); q.wait_for_timeout(900); q.locator("#skip").tap(); q.wait_for_timeout(500); q.locator('[data-say="yes"]').tap(); q.wait_for_timeout(900); a = q.evaluate("() => [MOCK.at, { ...MOCK.said }]"); say(a[0] == 4 and a[1] == {"sign": "yes", "words": "no", "night": "yes"}, f"No, Next, Yes ({a})")
        q.locator("#back").tap(); q.wait_for_timeout(500); at = q.evaluate("() => MOCK.at"); q.locator('[data-say="no"]').tap(); q.wait_for_timeout(900); a = q.evaluate("() => [MOCK.at, MOCK.said.night]"); say(at == 3 and a == [3, "no"], f"gone back to, and changed: it stays where it is ({a})")
        q.locator("#all").tap(); q.wait_for_timeout(500); shots.append(q.screenshot()); s = q.evaluate("() => [document.querySelectorAll('.row').length, document.querySelector('#sum').textContent]"); say(s == [22, "1 yes, 2 no, 19 to go."], f"See all: {s}")
        q.locator('.row[data-id="tide"] [data-say="yes"]').tap(); q.wait_for_timeout(400); q.locator("#note").fill("Bigger rings, please"); q.wait_for_timeout(1300); w = q.evaluate("() => WRITES.slice(-2)"); say(w == [["answers/tide", "yes"], ["notes/all", "Bigger rings, please"]], f"answered from the list, and a word added ({w})"); q.locator('.row[data-id="water"] .open').tap(); q.wait_for_timeout(500); say(q.evaluate("() => MOCK.IDEAS[MOCK.at].id") == "water", "a picture in the list opens its idea")
        q.reload(); q.wait_for_timeout(1300); a = q.evaluate("() => [{ ...MOCK.said }, MOCK.keep.note, document.querySelector('#start').textContent, !!MOCK.ME.own, document.querySelector('.kept_') ? 1 : 0]"); say(a[0] == {"sign": "yes", "words": "no", "night": "no", "tide": "yes"} and a[1] == "Bigger rings, please" and a[2] == "Go on" and a[3], f"opened again: every answer, the word added, and the name ({a[2]!r})")
        q.evaluate("() => { const s = localStorage.getItem('stand-in'); localStorage.clear(); localStorage.setItem('stand-in', s); }"); q.goto("about:blank"); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_selector("#sign"); r = q.locator("#sign").bounding_box(); q.mouse.move(r["x"] + 30, r["y"] + 80); q.mouse.down(); [(q.mouse.move(r["x"] + 30 + 3 * k, r["y"] + 80 + 25 * math.sin(k / 3)), q.wait_for_timeout(16)) for k in range(1, 90)]; q.mouse.up(); q.wait_for_timeout(500); a = q.evaluate("() => [{ ...MOCK.said }, document.querySelector('#start').textContent, MOCK.ME.own && MOCK.ME.own.length, MOCK.ME.own && MOCK.ME.own[0][1].length / 4]"); say(a[0] == {"sign": "yes", "words": "no", "night": "no", "tide": "yes"} and a[1] == "Go on" and a[2] == 1 and a[3] > 50, f"on another phone, the same answers, come in while a name was being signed, and none of it lost ({a[1:]})")
        q.evaluate("() => MOCK.show(4)"); q.wait_for_timeout(200); q.keyboard.press("n"); q.wait_for_timeout(900); q.evaluate("() => { MOCK.IDEAS.forEach(x => { if (!MOCK.said[x.id]) { MOCK.show(MOCK.IDEAS.indexOf(x)); document.querySelector('.say [data-say=\"yes\"]').click(); } }); }"); q.wait_for_timeout(2500); q.evaluate("() => MOCK.show(22)"); q.wait_for_timeout(500); shots.append(q.screenshot()); s = q.evaluate("() => [document.querySelector('h1').textContent, document.querySelector('#sum').textContent, document.querySelector('.kept_').textContent, Object.keys(JSON.parse(localStorage.getItem('stand-in'))).filter(k => k.startsWith('answers/')).length]"); say(s[0] == "That’s all 22" and s[1] == "19 yes, 3 no." and s[2] == "Saved" and s[3] == 22, f"all of them: {s}"); say(not q.errs, f"nothing went wrong {q.errs}"); c.close()
        c, q = fresh(False); q.locator("#start").tap(); q.wait_for_timeout(400); q.locator('[data-say="yes"]').tap(); q.wait_for_timeout(800); q.wait_for_timeout(11500); q.locator("#all").tap(); q.wait_for_timeout(400); a = q.evaluate("() => [document.querySelector('.kept_').textContent, !document.querySelector('.row_.lost').hidden]"); q.evaluate("() => document.querySelector('#copy').scrollIntoView()"); q.locator("#copy").tap(); q.wait_for_timeout(400); t = q.evaluate("() => document.querySelector('#copied').value || document.querySelector('#copy').textContent"); shots.append(q.screenshot()); say(a == ["Kept on this phone", True] and (t.startswith("Yes: 9 The signature") or t == "Copied"), f"with no store to reach: it says so, and the answers can be copied ({t[:40]!r})"); q.reload(); q.wait_for_timeout(700); say(q.evaluate("() => MOCK.said.sign") == "yes", "...and are there again on the same phone"); c.close()
        c, q = fresh(); q.locator("#start").tap(); q.wait_for_timeout(500); q.evaluate("() => { window.BREAK = true; }"); q.locator('[data-say="yes"]').tap(); q.wait_for_timeout(4600); a = q.evaluate("() => [document.querySelector('.kept_').textContent, JSON.parse(localStorage.getItem('stand-in') || '{}')]"); q.evaluate("() => { window.BREAK = false; }"); q.wait_for_timeout(9500); z = q.evaluate("() => [document.querySelector('.kept_').textContent, WRITES]"); say(a == ["Kept on this phone", {}] and z == ["Saved", [["answers/sign", "yes"]]], f"a store that stops answering: said, asked again, and the answer gets there ({z})"); c.close()
        picture("answers", 620, 8)
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
