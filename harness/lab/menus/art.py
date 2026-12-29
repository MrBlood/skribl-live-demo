"""The drawing in the pictures, with its words as the Pad writes them: art.json."""
import json, pathlib, re, sys, urllib.request
sys.path.insert(0, "/home/user/skribl-live-demo/harness"); import waits
from playwright.sync_api import sync_playwright
S = pathlib.Path("/tmp/claude-0/s/327586703794/scratchpad"); base = "http://localhost:5002"; ck = json.load(open(S / "owner_ck.json"))["phone"]
st = json.load(open(S / "site/STATE.json")); WORDS = "She sat down on the letter\nI was writing to you.\nSo this is from us both."
def get(p): return urllib.request.urlopen(urllib.request.Request(base + p, headers={"Cookie": "; ".join(f"{c['name']}={c['value']}" for c in ck)}), timeout=20).read()
pid = st["made"]["owner_posts"][0]; sid = re.search(r'data-skribl-id="([^"]+)"', get("/p/" + pid).decode()).group(1); j = json.loads(get("/api/skribls/" + sid)); art = {k: v for k, v in (j.get("skribl") or j).items() if not k.startswith("thumb")}
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 1000, "height": 800}); c.add_cookies(ck); p = c.new_page(); p.goto(base + "/skribl-pad"); p.wait_for_function(waits.EDITOR_UP)
    p.evaluate("(p) => { loadSkribl(p); }", art); p.wait_for_timeout(300); p.evaluate("() => skriblSide('bloob')"); p.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
    p.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }"); p.keyboard.insert_text(WORDS); p.wait_for_function("(t) => ((window.bloob || bloob).kept() || {}).text === t", arg=WORDS)
    kept = p.evaluate("async () => { await SkriblSides.words.look({ style: 'script', size: .058 }); await new Promise((ok) => setTimeout(ok, 500)); const b = (window.bloob || bloob).kept(), as = await SkriblSides.writing(); return { v: 1, text: b.text, look: b.look, as }; }"); b.close()
art["bloob"] = kept; art["title"] = "Our cat, first try"; (S / "mk/art.json").write_text(json.dumps(art, separators=(",", ":"))); print(len(json.dumps(art)) // 1024, "KB;", sum(1 for f in art["frames"] for q in f["strokes"] if q.get("start")), "lines; words written:", bool(kept["as"]), art["canvasSize"])
