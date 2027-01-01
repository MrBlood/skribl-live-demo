"""Records of real Bloobs, off the real Pad, each with what lib/bloobwatch.js makes of it: recs.json"""
import json, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness", "/home/user/skribl-live-demo/harness/tools"]
import waits
from playwright.sync_api import sync_playwright
B = "http://127.0.0.1:5001"; S = "/tmp/claude-0/s/642407649465/scratchpad"
HILL = "The hill remembers\neveryone who sat on it\nand watched the moon."
LONG = "\n".join(["The hill remembers", "everyone who sat on it", "and watched the moon.", "And then it slept,", "its grass still warm", "where we had been,", "and the dark came down", "like somebody's coat", "laid over our knees,", "and nobody said", "that it was late,", "or cold, or time.", "We could hear the road", "a long way under us,", "and the one dog", "who always answers,", "and then not even him.", "So we stayed a while", "and were a hill too."])
STORY = ("Once there was a small house at the end of a road nobody took, and in it lived a woman who kept every letter she had never sent. " * 9)[:1150]
SET = {"hill": (HILL, {}), "hill-blooby": (HILL, {"style": "blooby", "size": .07}), "hill-script": (HILL, {"style": "script", "size": .06, "align": "center"}), "hill-print": (HILL, {"style": "print", "size": .04, "weight": 9, "align": "right", "ink": "#c2187a"}),
       "hill-rim": (HILL, {"style": "skribl", "size": .08, "weight": 8, "rim": {"line": 2, "edge": "#ffffff"}}), "few": ("Leave a light on.", {"size": .1}), "long": (LONG, {}), "small": (LONG + "\n" + STORY, {"size": .022, "weight": 2}), "story": (STORY, {"size": .035}),
       "emoji": ("Happy new year \U0001f389\nfrom the hill", {}), "russian": ("\u0421 \u043d\u043e\u0432\u044b\u043c \u0433\u043e\u0434\u043e\u043c\n\u043e\u0442 \u0445\u043e\u043b\u043c\u0430", {})}
with sync_playwright() as p:
    b = p.chromium.launch(); out = {}
    pg = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True).new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(B + "/skribl-pad?bloob=1"); pg.wait_for_function(waits.EDITOR_UP); pg.evaluate("() => window.skriblLoadSides ? skriblLoadSides().then(() => 1) : 0"); pg.wait_for_timeout(900)
    print("sides:", pg.evaluate("() => [!!window.SkriblSides, SkriblSides && SkriblSides.side && SkriblSides.side(), location.href]"))
    if pg.evaluate("() => SkriblSides.side()") != "bloob": pg.evaluate("() => skriblSide('bloob')"); pg.wait_for_timeout(1200)
    for n, (text, look) in SET.items():
        r = pg.evaluate("""async ([text, look]) => { const plain = { style: 'skribl', size: 0.05, weight: 4, speed: 4, ink: null, align: 'left', his: { line: null, edge: null }, rim: { line: null, edge: null } };
          await SkriblSides.put({ v: 1, text, look: Object.assign(plain, look) }); await new Promise((ok) => setTimeout(ok, 500));
          const as = await SkriblSides.writing(); if (!window.SkriblBloobWatch) await new Promise((ok) => { const s = document.createElement('script'); s.src = '/static/skribl/lib/bloobwatch.js'; s.onload = ok; document.head.appendChild(s); });
          const W = SkriblBloobWatch, L = W.lay(W.front(as), .11); return { as, ms: L.ms, tall: L.tall, strokes: L.strokes.map((s) => [s.color, s.pts.map((p) => [p.x, p.y, p.t, p.size])]) }; }""", [text, look])
        out[n] = dict(r, text=text)
        print(n, r["as"]["page"], "cap", r["as"]["cap"], "lines", len(r["as"]["lines"]), "strokes", len(r["strokes"]), "points", sum(len(s[1]) for s in r["strokes"]), "ms", round(r["ms"]), "record", len(json.dumps(r["as"])))
    json.dump(out, open(S + "/recs.json", "w")); print(errs[:3]); b.close()
