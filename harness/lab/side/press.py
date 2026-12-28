"""The side-tabs page, pressed: press.py PAGE OUT [light|dark]; ENG=webkit for the iPhone's engine; PRINT=1 sends the pictures back in the log."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"; ENG = os.environ.get("ENG", "chromium"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad, n, shots = 0, 0, []
def say(ok, what):
    global bad, n
    n += 1; bad += not ok; print(("  ok   " if ok else "  NOT  ") + f"{ENG} {TH} {what}", flush=True)
def sheet(name, high):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear(); ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; o = Image.new("RGB", (sum(i.width + 8 for i in ims), high), "#888"); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + 8
    o.save(f"{OUT}/{ENG}-{TH}-{name}.png")
    if os.environ.get("PRINT"):
        r = io.BytesIO(); o.save(r, "JPEG", quality=80); t = base64.b64encode(r.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}"); [print("PIC|" + t[i:i + 900]) for i in range(0, len(t), 900)]
# One desk, as it stands: which drawers show, where the paper has gone, where each tab's picture is and what a finger there meets, and where the card lies.
AT = """(way) => { const d = document.querySelector(`.near .desk[data-id=${way}]`), k = new DOMMatrix(getComputedStyle(d).transform).a, x0 = d.getBoundingClientRect().left, X = (e) => (e.getBoundingClientRect().left - x0) / k;
  const up = [...d.querySelectorAll('.dr')].filter((e) => +getComputedStyle(e).opacity > .98).map((e) => e.dataset.k), part = [...d.querySelectorAll('.dr')].some((e) => { const o = +getComputedStyle(e).opacity; return o > .02 && o < .98; });
  const col = d.querySelector('.col'), card = d.querySelector('.card'), hits = {}, on = [...d.querySelectorAll('button[aria-pressed=true]')].map((e) => e.dataset.k);
  for (const b of d.querySelectorAll('button[data-k]')) { const w = d.querySelector(`.st i[data-k=${b.dataset.k}] b`).getBoundingClientRect(), at = document.elementFromPoint(w.left + w.width / 2, w.top + w.height / 2); hits[b.dataset.k] = at === b; }
  const word = on.length ? d.querySelector(`.st i[data-k=${on[0]}] b`).getBoundingClientRect() : null, c = card && card.getBoundingClientRect(), dr = up.length === 1 ? X(d.querySelector(`.dr[data-k=${up[0]}]`)) + 4 : null, bt = d.querySelector('button[data-k]');
  return { up, on, part, paper: Math.round(new DOMMatrix(getComputedStyle(col).transform).e), hits: Object.values(hits).every(Boolean), card: card ? (+getComputedStyle(card).opacity > .98 && word ? word.top > c.top && word.bottom < c.bottom : false) : null,
    tabs: Math.round(X(bt)), drawer: dr && Math.round(dr), clear: dr ? Math.round(X(bt) - (dr + 392)) : null, wide: +(d.querySelector('.st i b').getBoundingClientRect().width / k).toFixed(2) }; }"""
GAP = {k: 0 for k in ("main", "pen", "text", "photo", "music")}
def settled(q, way, want):
    """Watched, by the page's own frames, until the drawer wanted is up and all is still: (as it stands, where the paper was on the way, how long it took)."""
    r = q.evaluate("""([way, want, at]) => new Promise((done) => { const f = eval(at), t0 = performance.now(), seen = []; let last = '', same = 0; const under = document.querySelector(`.near .desk[data-id=${way}] .col`).getAnimations().length;
      const go = () => { const z = f(way), k = JSON.stringify([z.up, z.paper, z.part, z.card]); seen.push(z.paper); same = k === last ? same + 1 : 0; last = k;
        const t = performance.now() - t0; if ((same > 5 && !z.part && JSON.stringify(z.up) === JSON.stringify(want) && (!want.length || z.card !== false)) || t > 4000) done([z, [...new Set(seen)], Math.round(t), under]); else requestAnimationFrame(go); }; go(); })""", [way, want, AT])
    return r
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    def fresh(w=402, h=778, phone=True, **more):
        c = b.new_context(viewport={"width": w, "height": h}, color_scheme=TH, device_scale_factor=3 if phone else 1, **({"is_mobile": True, "has_touch": True} if phone else {}), **more); q = c.new_page(); q.errs = []
        q.on("pageerror", lambda e: q.errs.append(str(e)[:300])); q.on("requestfailed", lambda r: q.errs.append("failed " + r.url[-60:])); q.on("response", lambda r: r.status > 399 and "favicon" not in r.url and q.errs.append(f"{r.status} {r.url[-60:]}"))
        q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(900); return c, q
    for phone in (True, False):
        c, q = fresh() if phone else fresh(1440, 900, False); where = "phone" if phone else "computer"; say(q.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), f"{where}: the page is its own width")
        press = (lambda l: l.tap()) if phone else (lambda l: l.click())
        for ed in ("pad", "flip"):
            press(q.locator(f"#ed [data-v={ed}]")); q.wait_for_timeout(500)
            for way in GAP if not phone else [k for k in GAP if k != "pen"]:
                q.evaluate("(w) => document.querySelector(`.near .desk[data-id=${w}]`).parentElement.scrollIntoView({ block: 'center' })", way); q.wait_for_timeout(200); tab = lambda k: q.locator(f".near .desk[data-id={way}] button[data-k={k}]"); s0 = q.evaluate(AT, way); began = s0["up"]
                if began: press(tab(began[0])); s0 = settled(q, way, [])[0]
                ok = began == ([] if ed == "flip" else ["pen" if way == "main" else way]) and s0["up"] == [] and s0["on"] == [] and s0["paper"] == 0 and s0["hits"]; seen = {}
                for k in ("text", "pen", "music", "photo"):
                    press(tab(k)); z, way_, took, under = settled(q, way, [k]); seen[k] = z
                    if k == "text": moved = under > 0 and (ENG != "chromium" or any(z["paper"] < v < 0 for v in way_)); slow = took; shots.append(q.locator(f".near .desk[data-id={way}]").locator("..").screenshot())
                    ok = ok and z["up"] == [k] and z["on"] == [k] and z["hits"] and z["card"] is not False and z["paper"] < 0 and abs(z["clear"] - GAP[way]) <= 1
                press(tab("photo")); z = settled(q, way, [])[0]; home = z["up"] == [] and z["on"] == [] and z["paper"] == 0 and z["tabs"] == s0["tabs"]
                still_there = len({v["tabs"] for v in seen.values()}) == 1 and z["tabs"] == seen["text"]["tabs"]
                say(ok and moved and home and still_there, f"{where}, {ed}, way {way}: each tab opens its own drawer and no other, a finger on a tab meets it open and shut, the card is under the one pressed, {GAP[way]}px between the tabs and the drawer; the paper glides {seen['text']['paper']}px and home ({slow}ms)" + ("" if ok and moved and home and still_there else f" opens {ok} glides {moved} home {home} stays {still_there}: {s0} {seen} {z}"))
                press(tab("text")); settled(q, way, ["text"]); q.mouse.click(*q.evaluate("(w) => { const r = document.querySelector(`.near .desk[data-id=${w}] .dr[data-k=text]`).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height * .42]; }", way)); q.wait_for_timeout(350); in_it = q.evaluate(AT, way)["up"]; (q.touchscreen.tap if phone else q.mouse.click)(*q.evaluate("([w, x]) => { const n = document.querySelector(`.near .desk[data-id=${w}]`), r = n.parentElement.getBoundingClientRect(), k = new DOMMatrix(getComputedStyle(n).transform).a; return [r.left + x * k, r.top + 380 * k]; }", [way, 9 if phone else 420])); z = settled(q, way, [])[0]; say(in_it == ["text"] and z["up"] == [] and z["paper"] == 0, f"{where}, {ed}, way {way}: a press in the drawer leaves it, and one on the drawing or beside it puts it away {in_it} {z['up']}")
        if phone:
            m = q.evaluate("() => { document.querySelector('.near .desk[data-id=main] button[data-k=pen]').click(); return new Promise(r => setTimeout(() => r([...document.querySelectorAll('.whole .desk[data-id=main] .dr')].filter(e => +getComputedStyle(e).opacity > .98).map(e => e.dataset.k)), 600)); }"); say(m == ["pen"], f"the whole screen under it follows {m}")
            press(q.locator(f"#th [data-v={'dark' if TH == 'light' else 'light'}]")); q.wait_for_timeout(600); z = q.evaluate(AT, "main"); say(z["up"] == ["pen"], "the other theme, and what was open stays open"); press(q.locator(f"#th [data-v={TH}]")); q.wait_for_timeout(400)
        if not phone:
            press(q.locator("#ed [data-v=pad]")); q.wait_for_timeout(400); q.evaluate("() => document.querySelector('.near .desk[data-id=main]').parentElement.scrollIntoView({ block: 'start' })"); q.evaluate("() => scrollBy(0, -80)"); press(q.locator(".near .desk[data-id=main] button[data-k=text]")) if q.evaluate(AT, "main")["on"] != ["text"] else None; settled(q, "main", ["text"])
            r = q.evaluate("""() => { const d = document.querySelector('.near .desk[data-id=main]'), k = new DOMMatrix(getComputedStyle(d).transform).a, b = d.getBoundingClientRect(), s = -new DOMMatrix(getComputedStyle(d.querySelector('.col')).transform).e, at = (x, y) => [b.left + x * k, b.top + y * k], c = (q) => getComputedStyle(d.querySelector(q)).color;
              return { tabs: at(1371, 200), drawer: at(1100, 82), tile: at(1386, 146), pen: at(490 - s, 724), ink: c('.st i[data-k=music]'), on: c('.st i[data-k=text]') }; }""")
            im = Image.open(io.BytesIO(q.screenshot())).convert("RGB"); px = {k: im.getpixel((round(v[0]), round(v[1]))) for k, v in r.items() if k not in ("ink", "on")}; near = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) <= 3
            want = {"light": ("rgb(72, 80, 93)", "rgb(48, 28, 140)"), "dark": ("rgb(168, 178, 193)", "rgb(218, 209, 255)")}[TH]
            say(near(px["tabs"], px["drawer"]) and near(px["tile"], px["pen"]) and (r["ink"], r["on"]) == want, f"the tabs are the drawer's own color, the open one Pen's own tile, and their words the bottom row's own ink {px} {r['ink']} {r['on']}")
        say(q.evaluate("() => [...document.querySelectorAll('img')].every(i => i.complete && i.naturalWidth)"), f"{where}: every picture is there"); say(not q.errs, f"{where}: nothing went wrong {q.errs}")
        q.evaluate("() => scrollTo(0, 0)"); q.wait_for_timeout(300); sheet(where + "-near", 500); shots.append(q.screenshot(full_page=True)); sheet(where + "-page", 1500 if not phone else 1900); c.close()
    c, q = fresh(); a = q.evaluate(AT, "main")["wide"]; h = q.evaluate("() => document.querySelector('h2').getBoundingClientRect().height"); q.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; }"); q.wait_for_timeout(400); z = q.evaluate(AT, "main")["wide"]; h2 = q.evaluate("() => document.querySelector('h2').getBoundingClientRect().height")
    say(abs(a - z) < .05, f"the page's words set a quarter larger: the pictured screen's stay as they were ({a}, {z}){'' if h2 > h else ' (THIS ENGINE MAKES NOTHING LARGER: not asked here)'}"); c.close()
    c, q = fresh(reduced_motion="reduce"); q.locator(".near .desk[data-id=main] button[data-k=text]").tap(); q.wait_for_timeout(60); z = q.evaluate(AT, "main"); say(z["up"] == ["text"] and not z["part"], "with Reduce Motion it is there at once"); c.close(); b.close()
print(f"{n - bad} of {n} as it should be"); sys.exit(1 if bad else 0)
