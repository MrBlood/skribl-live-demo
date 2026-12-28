"""ABOVE THE PAPER (Dec 28: "Also I'm not 100% about the replacement for the folder tabs in the editor.  The words you used look a little big in the artifact.  Let's refine that"), pressed before the owner sees it.

    ENG=webkit python harness/lab/museum/top/press.py PAGE OUT [light|dark]

Each of the four there and back, its words the size they say they are and standing inside what holds them, the slider, the pick kept, the whole Pad and Flip with each, and a computer."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"; ENG = os.environ.get("ENG", "chromium"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad, T, shots = 0, f"{ENG} {TH}", []
def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + T + " " + what, flush=True)
def picture(name, high, per):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear(); ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims); o = Image.new("RGB", (per * (w + 8) - 8, -(-len(ims) // per) * (high + 8) - 8), "#777")
    for n, i in enumerate(ims): o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(os.path.join(OUT, f"{ENG}-{TH}-{name}.png"))
    if os.environ.get("PRINT"):
        raw = io.BytesIO(); o.save(raw, "JPEG", quality=80); t = base64.b64encode(raw.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}"); [print("PIC|" + t[i:i + 900]) for i in range(0, len(t), 900)]; print("ENDPICTURE", flush=True)
STORE = "(() => { const A = JSON.parse(localStorage.getItem('st') || '{}'); window.claude = { use: async () => ({ doc: (p) => ({ get: async () => ({ exists: !!A[p], data: () => A[p] }), set: async (d) => { A[p] = d; localStorage.setItem('st', JSON.stringify(A)); } }) }) }; })()"
# each word, where its letters are, and what holds it: the tab's shape, the switch's thumb, the row; and whether anything of the header is touched
WORDS = """() => [...document.querySelectorAll('.in')].map((e) => { const look = e.dataset.look, box = (n) => n.getBoundingClientRect(), z = box(e).width / 402, r = document.createRange(), w = [...e.querySelectorAll('[data-side]')].map((b) => { r.selectNodeContents(b.querySelector('span')); const t = r.getBoundingClientRect(); return { t: b.textContent.trim(), size: parseFloat(getComputedStyle(b).fontSize), l: t.left, r: t.right, top: t.top, bot: t.bottom, on: b.getAttribute('aria-pressed') === 'true' }; }), on = w.find(x => x.on), hold = look === 'one' ? e.querySelector('.own') : look === 'pill' ? e.querySelector('.thumb') : look === 'tabs' ? e.querySelector('.pt-on') : null, h = hold && box(hold), paper = box(e.querySelector('.leafy')).top, bar = box(e).top + 60 * z;
  return { look, sizes: w.map(x => x.size), on: on.t, air: h ? Math.round(Math.min(on.l - h.left, h.right - on.r) / z) : null, off: h ? Math.round(((on.l + on.r) / 2 - (h.left + h.right) / 2) / z * 10) / 10 : 0, under: Math.round((paper - on.bot) / z), over: Math.round((on.top - bar) / z), apart: Math.round((w[1].l - w[0].r) / z) }; })"""
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); c.add_init_script(STORE); q, errs = c.new_page(), []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1200); say(q.evaluate("() => document.documentElement.scrollWidth - innerWidth") <= 0, "the page is its own width")
    cuts = lambda: [shots.append(q.locator(f'.in[data-look="{k}"]').screenshot()) for k in ("two", "one", "pill", "tabs")]
    def sized(v): q.evaluate("(v) => { const e = document.querySelector('#size'); e.value = v; e.dispatchEvent(new Event('input')); }", v); q.wait_for_timeout(500)
    for v in (14, 12, 17):
        sized(v); W = q.evaluate(WORDS); ok = all((w["sizes"] == [14, 14] if w["look"] == "tabs" else abs(w["sizes"][0] - (v - .5 if w["look"] == "pill" else v)) < .02) and (w["air"] is None or w["air"] >= 9) and abs(w["off"]) <= 1 and w["over"] >= (0 if w["look"] != "pill" else -3) for w in W); say(ok, f"at {v}: every word is the size it says, in the middle of what holds it, and clear of the bar {[(w['look'], w['sizes'][0], w['air'], w['off'], w['over'], w['under']) for w in W]}")
        if v != 12: cuts()
    sized(14)
    for k in ("two", "one", "pill", "tabs"):
        e = q.locator(f'.in[data-look="{k}"]'); e.scroll_into_view_if_needed(); e.locator('[data-side="1"]').first.tap(); q.wait_for_timeout(650); w = [x for x in q.evaluate(WORDS) if x["look"] == k][0]; shots.append(e.screenshot()); e.locator('[data-side="0"]').first.tap(); q.wait_for_timeout(650); z = [x for x in q.evaluate(WORDS) if x["look"] == k][0]; say(w["on"] == "Bloob" and z["on"] == "Pad" and abs(w["off"]) <= 1 and abs(z["off"]) <= 1, f"{k}: over to Bloob, what holds it with it, and back ({w['off']}, {z['off']})")
    picture("cuts", 420, 4)
    for k in ("two", "one", "pill", "tabs"):
        for kind in ("tall", "flip"):
            q.evaluate("([k, n]) => { document.querySelector(`#kinds [data-kind='${n}']`).click(); document.querySelector(`#which [data-look='${k}']`).click(); MOCK.phone.text = ''; MOCK.phone.build(); const r = document.querySelector('#phone').getBoundingClientRect(); scrollTo(0, r.top + scrollY); }", [k, kind]); q.wait_for_timeout(350)
            if kind == "tall": shots.append(q.screenshot())
            q.locator('#phone [data-side="1"]').first.tap(); q.wait_for_timeout(400); q.wait_for_function("() => !MOCK.phone.leaf.moving", timeout=9000); [q.locator(f'#phone .key[data-k="{x}"]').tap() for x in "hi"]
            if kind == "tall": shots.append(q.screenshot())
            q.locator("#phone .ok").tap(); q.wait_for_timeout(1700); a = q.evaluate("() => { const p = MOCK.phone, t = p.tops; return [p.text, p.side, t.side, p.leaf.btn.hidden]; }")
            if k != "tabs": q.locator("#phone .signed").tap(); q.wait_for_function("() => MOCK.phone.seeing && MOCK.phone.leaf.side === 1 && !MOCK.phone.leaf.moving && !MOCK.phone.leaf.plain", timeout=12000); q.locator('#phone [data-side="0"]').first.tap(); q.wait_for_timeout(500); q.wait_for_function("() => !MOCK.phone.leaf.moving", timeout=9000)
            else: q.locator('#phone [data-side="0"]').first.tap(); q.wait_for_timeout(700)
            z = q.evaluate("() => [MOCK.phone.side, MOCK.phone.tops.side, MOCK.phone.leaf.side]"); say(a == ["Hi", 1, 1, k == "tabs"] and z == [0, 0, 0], f"{k}, {kind}: over, written, {'signed, seen, ' if k != 'tabs' else ''}and back ({a}, {z})")
    q.locator('[data-pick="one"]').scroll_into_view_if_needed(); q.locator('[data-pick="one"]').tap(); q.wait_for_timeout(500); sized(13); q.wait_for_timeout(1300); t = q.evaluate("() => [document.querySelector('[data-pick=one]').textContent, JSON.parse(localStorage.getItem('st'))['top/pick']]"); say(t[0] == "Saved" and t[1]["look"] == "one" and t[1]["size"] == 13, f"This one: kept, with the size set after it ({t[1]})"); q.reload(); q.wait_for_timeout(1500); t = q.evaluate("() => [document.querySelector('#sizenow').textContent, document.querySelector('[data-pick=one]').textContent, MOCK.S.look]"); say(t == ["13", "Saved", "one"], f"...and there again ({t})")
    q.evaluate("() => document.querySelector('#desk').scrollIntoView({ block: 'center' })"); q.wait_for_timeout(300); shots.append(q.screenshot()); q.locator('#desk [data-side="1"]').first.tap(); q.wait_for_timeout(600); say(q.evaluate("() => MOCK.desk.side") == 1, "on a computer: over to Bloob"); picture("pad", 640, 9)
    say(not errs, f"nothing went wrong {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
