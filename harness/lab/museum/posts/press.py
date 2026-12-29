"""press.py PAGE OUT light|dark ids...: every scene pressed as a person would. ENG=webkit is the iPhone's engine; PRINT=1 sends the pictures back in the log. It ends red if anything is wrong."""
import base64, http.server, io, json, os, sys, threading, time
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
D, OUT, TH, IDS = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]; os.makedirs(OUT, exist_ok=True); bad, rows = [], [0]; ERR = []
def ok(name, yes, more=""):
    rows[0] += 1; print(("  ok  " if yes else "  NOT ") + name + ("" if yes else "   " + str(more)[:300]), flush=True)
    if not yes: bad.append(name)
class Q(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def __init__(s, *a, **k): super().__init__(*a, directory=D, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
SIDE = "() => { const n = document.querySelector('%s'); return n && n._two ? n._two.side() : null; }"
AIR = "() => { const e = document.querySelector('.skribl-lift canvas:last-child'); if (!e) return null; const x = document.createElement('canvas'); x.width = 160; x.height = 120; const c = x.getContext('2d', { willReadFrequently: true }); c.drawImage(e, 0, 0, 160, 120); const d = c.getImageData(0, 0, 160, 120).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 20) n++; return +(n / 192).toFixed(1); }"
ON_TOP = "(q) => { const n = document.querySelector(q), r = n.getBoundingClientRect(), t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!t && n.contains(t); }"
def pic(p, f, box):
    r = f.locator(box).first.bounding_box(); return Image.open(io.BytesIO(p.screenshot(clip={"x": r["x"] + 3, "y": r["y"] + 3, "width": r["width"] - 6, "height": r["height"] - 6}))).convert("RGB")
def unlike(a, b):
    if a.size != b.size: b = b.resize(a.size)
    d = ImageChops.difference(a, b).convert("L").resize((200, 150)); return sum(1 for v in d.tobytes() if v > 26) / 300
with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("ENG", "chromium")).launch(); c = b.new_context(viewport={"width": 402, "height": 1100}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=TH); p = c.new_page(); p.set_default_timeout(30000); p.on("pageerror", lambda e: ERR.append(str(e)[:260]))
    def see(name): p.screenshot(path=f"{OUT}/{name}-{TH}.png")
    p.goto(f"http://127.0.0.1:{srv.server_port}/#end", wait_until="load"); p.wait_for_selector("#yes")
    for i in IDS:
        print("\n" + i, TH); p.evaluate("(i) => { window.HEARD = []; DECK.go(DECK.SCENES.findIndex((s) => s.id === i)); }", i)
        if i == "end":
            p.wait_for_selector("#yes"); n = p.locator(".ask").count(); ok("seven boxes, six of them questions", n == 7, n); p.locator("#yes").tap(); ok("all yes marks my pick on every one", p.locator('.pick[data-v="a"][aria-pressed="true"]').count() == 6 and p.locator('.pick[data-v="b"][aria-pressed="true"]').count() == 0); see("end"); continue
        p.wait_for_function("() => { const f = document.querySelectorAll('.phone iframe'); return f.length === 1 && f[0].style.opacity === '1' && window.HEARD.some((m) => m.up); }"); f = next(x for x in p.frames if x.url.split("#")[0].split("?")[0].endswith("/" + ("home" if i == "home" else i) + ".html")); p.wait_for_timeout(700)
        w = f.evaluate("() => [innerWidth, innerHeight, document.documentElement.getAttribute('data-theme')]"); ok("the phone is 402 by 812, in the right light", w == [402, 812, TH], w)
        if i == "first":
            f.locator(".fp button").tap(); f.wait_for_selector("#signSheet.is-open"); p.wait_for_timeout(600); ok("nothing to keep yet", f.locator("[data-sign-keep]").is_disabled()); r = f.locator("[data-sign-strip]").bounding_box(); m = p.mouse
            for l in ([(40, 60), (150, 52)], [(92, 56), (82, 110), (74, 132), (96, 118), (120, 96), (112, 124), (128, 122), (150, 96), (144, 140), (132, 160), (150, 128), (190, 66), (182, 122), (206, 100), (226, 112), (250, 100), (296, 104)]):
                m.move(r["x"] + l[0][0], r["y"] + l[0][1]); m.down()
                for (x0, y0), (x1, y1) in zip(l, l[1:]):
                    for k in range(1, 7): m.move(r["x"] + x0 + (x1 - x0) * k / 6, r["y"] + y0 + (y1 - y0) * k / 6)
                m.up()
            p.wait_for_timeout(200); see("first-signed"); ok("the strip has ink on it, and can be kept", not f.locator("[data-sign-keep]").is_disabled()); f.locator("[data-sign-keep]").tap(); p.wait_for_function("() => HEARD.some((m) => m.done)"); p.wait_for_timeout(500); ok("the page has it for the other scenes", p.evaluate("() => !!(DECK.sig && DECK.sig.d.length)")); ok("it stands on the drawing", f.evaluate("() => { const n = document.querySelector('.skribl-name[data-mine]'); return +getComputedStyle(n).opacity === 1 && !document.querySelector('.fly') && !document.querySelector('.fp'); }")); see("first-there")
        if i == "change":
            ok("the panel has a name on it", f.locator("[data-sign-now] path").count() > 2); f.locator("[data-sign-open]").tap(); f.wait_for_selector("#signSheet.is-open"); p.wait_for_timeout(500); r = f.locator("[data-sign-strip]").bounding_box(); m = p.mouse; was = f.evaluate("() => document.querySelector('[data-sign-now]').innerHTML"); m.move(r["x"] + 60, r["y"] + 100); m.down(); [m.move(r["x"] + 60 + k * 6, r["y"] + 100 + (24 if k % 6 < 3 else -24)) for k in range(1, 34)]; m.up(); p.wait_for_timeout(150); f.locator("[data-sign-keep]").tap(); p.wait_for_timeout(1700); ok("the new one is up", f.evaluate("() => document.querySelector('[data-sign-now]').innerHTML") != was); see("change"); f.locator("[data-sign-back]").tap(); p.wait_for_timeout(1000); ok("the old one can be put back", f.locator("[data-sign-now] path").count() == was.count("<path"), f.locator("[data-sign-now] path").count()); continue
        q = {"first": ".skribl-name[data-mine]"}.get(i, ".skribl-name"); box = q + " + .skribl-inline, .canvas-wrap" if i != "link" else ".canvas-wrap"
        if i == "wrapped": ok("nothing of a name while it is wrapped", f.evaluate("() => getComputedStyle(document.querySelector('.skribl-name')).visibility") == "hidden"); f.locator(q + " + .skribl-inline").tap(); p.wait_for_timeout(1200)
        if i == "meet":
            f.wait_for_selector(".name-tip.is-up"); ok("the tip comes by itself", True); f.wait_for_function(SIDE.replace("return n && n._two ? n._two.side() : null", "return !!n && n._two.side() === 'bloob'") % q); see("meet-words"); f.wait_for_function(SIDE.replace("return n && n._two ? n._two.side() : null", "return !!n && n._two.side() === 'skribl'") % q); ok("it went and came back by itself", True); p.wait_for_timeout(300); see("meet-back")
        # (a drawing that draws itself is signed at its end, or as it is paused)
        if i in ("photo", "tall", "toob", "full", "wrapped"):
            ok("no name while it draws itself", f.evaluate("(q) => document.querySelector(q).classList.contains('is-away')", q)); f.evaluate("(q) => { const e = document.querySelector(q).nextElementSibling._skriblInline; e.seek(1e9); }", q); p.wait_for_timeout(1100)
        f.wait_for_function("(q) => { const n = document.querySelector(q); return n && n._two && n.classList.contains('is-placed') && !n.classList.contains('is-away'); }", arg=q); p.wait_for_timeout(1100 if i not in ("home", "long", "unsigned") else 200); ok("the name can be touched: nothing lies over it", f.evaluate(ON_TOP, q)); before = pic(p, f, box); see(i + "-0")
        f.locator(q).first.tap(); air = 0
        for _ in range(60):
            a = f.evaluate(AIR); air = max(air, a or 0); s = f.evaluate(SIDE % q)
            if s == "bloob": break
            p.wait_for_timeout(60)
        ok("its ink was in the air", air > .4, air); f.wait_for_function(SIDE.replace("return n && n._two ? n._two.side() : null", "return !!n && n._two.side() === 'bloob'") % q); p.wait_for_timeout(450); words = pic(p, f, box); ok("its words are there, and it is not the drawing", unlike(before, words) > 3, unlike(before, words)); ok("the name is still on top", f.evaluate(ON_TOP, q)); see(i + "-1")
        f.locator(q).first.tap(); f.wait_for_function(SIDE.replace("return n && n._two ? n._two.side() : null", "return !!n && n._two.side() === 'skribl'") % q); p.wait_for_timeout(600); f.evaluate("(q) => { const e = document.querySelector(q).nextElementSibling, x = e && e._skriblInline; if (x && x.state().state === 'playing' && x.state().kind !== 'flip') x.seek(1e9); }", q); p.wait_for_timeout(1300); after = pic(p, f, box); top = lambda m: m.crop((0, 0, m.width, m.height * (55 if i == "full" else 100) // 100)); d = unlike(top(before), top(after)); ok("the drawing is back, whole", d < 4, round(d, 1)); see(i + "-2")
        if i == "photo":      # the page's words set a quarter larger, as the owner's phone sets them: the pictured phone's stay as they are
            H = "() => [...document.querySelectorAll('.post-name, .post-sub, .rl-text, .ans-draw')].map((e) => Math.round(e.getBoundingClientRect().height * 10) / 10)"; h0 = f.evaluate(H); p.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; }"); f.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; }"); p.wait_for_timeout(400); h1 = f.evaluate(H); ok("its words keep their size where a phone sets them larger", h0 == h1, [h0, h1]); see("photo-124"); p.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = ''; }")
        e = [m["error"] for m in p.evaluate("() => HEARD.filter((m) => m.error)")]; ok("nothing went wrong inside", not e, e)
    ok("no error on the page", not ERR, ERR); b.close()
print(f"\n{rows[0]} rows, {len(bad)} wrong" + ("" if not bad else ": " + "; ".join(bad)))
if os.environ.get("PRINT"):
    import glob
    f = sorted(glob.glob(OUT + "/*.png"))
    for i in range(0, len(f), 4):
        ims = [Image.open(x).convert("RGB") for x in f[i:i + 4]]; ims = [m.resize((402, round(m.height * 402 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (410 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (410 * k, 0)) for k, m in enumerate(ims)]
        o = io.BytesIO(); s.save(o, "JPEG", quality=80); t = base64.b64encode(o.getvalue()).decode(); print("PICTURE " + "+".join(os.path.basename(x)[:-4] for x in f[i:i + 4])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
sys.exit(1 if bad or not rows[0] else 0)
