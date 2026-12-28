"""Seven drawings from the help drawer (recorded in the real Pad), each with words and a name in a hand the site writes with; the jellyfish's paint by the site's own water."""
import base64, io, json
from PIL import Image
from playwright.sync_api import sync_playwright
from conv import conv, D
R = "/home/user/skribl-live-demo/skribl/static/"
INK, VIO = "#1f1b2e", "#4b2fd0"
P = [
  ("snail", "The long way", "Mira", "script", "script", VIO, .064, ["No rush.", "I brought my house with me."]),
  ("cat", "Not for me", "Theo", "skribl", "skribl", INK, .062, ["She isn't waiting for you.", "She just likes to sit here", "and face the door."]),
  ("jellyfish", "Drift", "Wren", "script", "script", "#3a2690", .0665, ["No bones,", "no plan.", "She goes where", "the water goes,", "and glows."]),
  ("pug", "A complaint", "Sam", "print", "print", INK, .062, ["I would like to report", "an empty bowl.", "It has been one minute."]),
  ("skull", "Dressed for it", "Leo", "skribl", "skribl", INK, .062, ["Dress well.", "You never know how long", "you'll be staying."]),
  ("mirror", "Then this", "Kit", "print", "script", VIO, .078, ["I liked who I was.", "Then I was this."]),
  ("footballer", "Ninety minutes", "Ada", "script", "script", INK, .060, ["Sorry about the knees, Mom.", "It was a very good goal."]),
]
JS = r"""([fonts, P]) => { const T = window.SkriblText, dec = (doc) => { const u = doc.u || 1000, g = {}; for (const k in doc.g) { const raw = doc.g[k], lines = []; let adv = null, st = 0; if (doc.kind === 'font') { adv = raw[0] / u; st = 1; } for (let i = st; i < raw.length; i++) { const p = T.undelta(raw[i], doc.kind === 'hand' ? 3 : 2).map(p => [p[0] / u, p[1] / u, doc.kind === 'hand' ? p[2] : null, 1]); if (p.length) lines.push(p); } g[k] = { lines, adv, timed: doc.kind === 'hand' }; } return { kind: doc.kind, name: doc.name, x: (doc.x || .7 * u) / u, adv: (doc.adv || 0) / u, g }; };
  const F = {}; for (const k in fonts) F[k] = dec(fonts[k]); const LINE = 1.7;
  const write = (rows, hand, size, color, weight, left, top) => { const cap = size * 612, laid = rows.map((r, i) => { const l = T.layoutLine(r, F[hand], F.print); return { glyphs: l.glyphs, width: l.width, skipped: l.skipped, x: left / cap, y: top / cap + i * LINE }; });
    const p = T.makePlan({ laid, font: F[hand], print: F.print, size, speed: '4', canvas: { width: 816, height: 612 }, pen: { size: weight, color } }); return { cap, wide: laid.map(l => l.width * cap), miss: laid.map(l => l.skipped), s: p.strokes.map(s => s.map(q => [+q.x.toFixed(1), +q.y.toFixed(1), q.size, q.t])) }; };
  return P.map(([id, title, who, sign, hand, ink, size, rows]) => { const cap = size * 612, top = (id === 'jellyfish' ? 400 : 306) - (rows.length - 1) * LINE * cap / 2 + cap / 2; const w = write(rows, hand, size, ink, hand === 'print' ? 4.2 : 4.4, 66, top), n = write([who], sign, .12, ink, 4, 0, 0); return { id, title, who, ink, rows, wide: w.wide, miss: w.miss.concat(n.miss), base: rows.map((_, i) => top + i * LINE * cap), cap, words: w.s, name: n.s.map(s => s.map(q => [q[0], q[1]])), nameWide: n.wide[0] }; }); }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); q = b.new_page(); q.set_content("<!doctype html><body></body>"); q.add_script_tag(path=R + "lib/textwrite.js")
    out = q.evaluate(JS, [{n: json.load(open(R + f"fonts/text-{n}.json")) for n in ("script", "print", "skribl")}, P])
    q.add_script_tag(path=R + "lib/watercolor.js"); jf = json.load(open(D + "jellyfish.json"))["frames"][0]["strokes"]
    url = q.evaluate("""(S) => { const W = window.SkriblWatercolor, t = W.track(S, { w: 816, h: 612, paper: 'cold', ground: '#f6f2ea' }); let n = 0; while (!(t.ended && t.ended()) && n++ < 4000) { t.end(); if (t.at && t.at() >= S.length && t.ended()) break; } const e = document.createElement('canvas'); e.width = 816; e.height = 612; const c = e.getContext('2d'); c.imageSmoothingEnabled = true; t.draw(c); return [e.toDataURL('image/png'), n, t.ended()]; }""", jf); b.close()
print("water", url[1:], len(url[0])); im = Image.open(io.BytesIO(base64.b64decode(url[0].split(",")[1]))); im.save("page/img/jelly.webp", quality=92, method=6); t = Image.new("RGBA", (612, 816), (0, 0, 0, 0)); t.paste(im, (-104, 96)); t.save("page/img/jelly.webp", quality=92, method=6); print(im.mode, im.size, im.getbbox())
A = []
for p, o in zip(P, out):
    S = conv(p[0]); pen = [[s[0], s[1]] for s in S if s[2] != "water" and not s[0].startswith("rgba(0")]
    def thin(s):      # (a point every two and a bit is as smooth, and a third of the weight)
        k = [s[0]]
        for q in s[1:-1]:
            if (q[0] - k[-1][0]) ** 2 + (q[1] - k[-1][1]) ** 2 >= 5: k.append(q)
        return k + s[-1:]
    W = [[p[5], [v for q in thin(s) for v in q]] for s in o["words"]]; o["name"] = [thin([q + [0, 0] for q in s]) for s in o["name"]]; o["name"] = [[[q[0], q[1]] for q in s] for s in o["name"]]; tall = p[0] == "jellyfish"
    if tall: pen = [[c, [v - 104 if i % 4 == 0 else v + 96 if i % 4 == 1 else v for i, v in enumerate(q)]] for c, q in pen]
    ends = [s[1][-1] for s in W]
    A.append({"id": o["id"], "title": o["title"], "W": 612 if tall else 816, "H": 816 if tall else 612, "who": o["who"], "ink": o["ink"], "rows": o["rows"], "wide": [round(w) for w in o["wide"]], "base": [round(v, 1) for v in o["base"]], "cap": round(o["cap"], 1), "drawn": pen, "words": W, "name": o["name"], "nameWide": round(o["nameWide"], 1)})
    print(o["id"], "pen", len(pen), sum(len(s[1]) // 4 for s in pen), "words", len(W), "wide", [round(w) for w in o["wide"]], "missed", o["miss"], "written in", max(ends), "name", round(o["nameWide"]))
js = "/* Seven drawings from How it works, recorded in the real Pad, with words and names in the hands the site writes with. */\nconst SEVEN = " + json.dumps(A, separators=(",", ":"), ensure_ascii=False) + ";\n"
open("page/seven.js", "w").write(js); print(len(js) // 1024, "KB")
