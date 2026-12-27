"""Do the pieces of the glide begin at one moment? Each animation's own startTime, once it is ready, turn after turn, a phone and a desk. argv: engine base path"""
import json, sys
from playwright.sync_api import sync_playwright
ENG, B = sys.argv[1], sys.argv[2] + sys.argv[3]
UP = "() => window.__skriblBoot && (__skriblBoot.pad || __skriblBoot.flip) && !document.getElementById('modeTab').hidden"
GO = """(to) => new Promise((ok) => { const L = []; document.querySelector('.mode-side[data-side="' + to + '"]').click(); const go = () => { if (!document.querySelector('.mode-move')) return requestAnimationFrame(go);
  const runs = document.getAnimations().filter((a) => a.effect.getTiming().duration === 480 && a.effect.getKeyframes().length > 20);
  Promise.all(runs.map((a) => a.ready)).then(() => { const t = runs.map((a) => a.startTime), z = Math.min(...t), n = []; const read = () => { if (!document.querySelector('.mode-move')) return ok({ starts: t.map((v) => +(v - z).toFixed(3)), off: Math.max(0, ...n) });
      const m = document.querySelector('.mode-move'), s = m && m.querySelector('.mode-said'), base = document.querySelector('.mode-side'); if (s) n.push(+Math.abs(s.getBoundingClientRect().left - base.getBoundingClientRect().left).toFixed(3)); requestAnimationFrame(read); }; read(); }); }; go(); })"""
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    for name, kw in (("phone", dict(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True)), ("desk", dict(viewport={"width": 1281, "height": 860}))):
        c = b.new_context(**kw); p = c.new_page(); p.set_default_navigation_timeout(60000); p.goto(B); p.wait_for_function(UP); p.wait_for_timeout(800)
        for i in range(8):
            to = "bloob" if i % 2 == 0 else "skribl"
            print(name, to, json.dumps(p.evaluate(GO, to))); p.wait_for_function("(t) => window.SkriblSides && SkriblSides.side() === t && !SkriblSides.moving() && !document.querySelector('.mode-move')", arg=to); p.wait_for_timeout(250)
        c.close()
    b.close()
