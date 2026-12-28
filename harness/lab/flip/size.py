"""How big a Bloob is as strokes: points and bytes, a poem, a song and a full paper, each style."""
import json
from playwright.sync_api import sync_playwright
POEM="Nobody asked her.\nShe came with the house,\nsat down where the sun was,\nand waited for it to come back."
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1280,"height":860}); pg.add_init_script("try { localStorage.setItem('skribl.hello.v1','1'); } catch (e) {}"); pg.goto("http://127.0.0.1:5001/skribl-pad"); pg.wait_for_function("() => window.__skriblBoot && !document.getElementById('modeTab').hidden")
    pg.click('.mode-side[data-side="bloob"]'); pg.wait_for_function("() => window.SkriblSides && SkriblSides.side()==='bloob' && !SkriblSides.moving()")
    import random; random.seed(7); W="nobody asked her she came with the house sat down where sun was and waited for it to come back every single day of quick jazzy wolves by old blue door on wall".split()
    song="\n".join(" ".join(random.choice(W) for _ in range(7)) for _ in range(46))[:1600]; full=" ".join(random.choice(W) for _ in range(1300))[:5000]
    for name,t in (("a poem, %d letters"%len(POEM),POEM),("a song, %d"%len(song),song),("a full paper, %d"%len(full),full)):
        for st in ("skribl","print","script","blooby"):
            print(name, st, pg.evaluate("""async ([t, st]) => { window.N = [0, 0, 0]; if (!window.OLD) { window.OLD = SkriblText.makePlan; SkriblText.makePlan = function () { const r = OLD.apply(this, arguments); (r.strokes || []).forEach((s) => { N[0]++; N[1] += s.length; N[2] += JSON.stringify(s.map((q) => ({ x: +q.x.toFixed(2), y: +q.y.toFixed(2), t: Math.round(q.t || 0), size: +(q.size || 0).toFixed(2), color: q.color }))).length; }); return r; }; }
              const t0 = performance.now(); await SkriblSides.put({ v: 1, at: 1, text: t, look: { style: st, size: .05, weight: 4, speed: 8 } }); const ms = SkriblSides.words.length(); return { lines: N[0], points: N[1], KB: Math.round(N[2] / 1024), seconds: Math.round(ms / 1000), made_in_ms: Math.round(performance.now() - t0) }; }""", [t, st]))
    b.close()
