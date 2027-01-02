import json, re
from playwright.sync_api import sync_playwright
T = "/tmp/claude-0/s/369627140072/scratchpad/quiet/skribl/static/"
pal = re.findall(r"#[0-9a-fA-F]{6}", open(T + "lib/palette.js").read()); pal = list(dict.fromkeys(c.lower() for c in pal))
papers = {"white": "#ffffff", "cream": "#f6f2ea", "night": "#17131f", "black": "#000000", "purple": "#9861fd", "mint": "#cdebd3", "sky": "#9fd0ff", "pink": "#ffc2d9", "gold": "#ffd166", "sea": "#123a5c", "red": "#c43b3b", "mid": "#808080"}
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.set_content("<p>"); pg.add_script_tag(path=T + "lib/ownink.js")
    src = open(T + "lib/ownink.js").read(); loose = src; p2 = b.new_page(); p2.set_content("<p>"); p2.add_script_tag(content=loose)
    run = "([P, I]) => { const h = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)); const out = {}; for (const p in P) for (const c of I) { const v = SkriblOwnInk.inkOn(h(P[p]), [h(c)]); out[p + ' ' + c] = [v.map(Math.round), +SkriblOwnInk.reads(v, h(P[p])).toFixed(2)]; } return out; }"
    extra = ["#0000ff", "#ff0000", "#00ff00", "#ffff00", "#00ffff", "#ff00ff", "#ffa500"]
    a = pg.evaluate(run, [papers, pal + extra]); z = p2.evaluate(run, [papers, pal + extra]); b.close()
diff = [k for k in a if a[k] != z[k]]; print(len(pal), "inks,", len(a), "pairs,", len(diff), "where the rule decides; the least that reads", min(v[1] for v in a.values()))
im_rows = []
for k in diff: print(k, a[k], "instead of", z[k])
json.dump([a, z, papers, pal + extra, diff], open("inks.json", "w"))
