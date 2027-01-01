# The bar's first frame beside its last, photographed at several moments of each, on whatever machine this is (#1658's run, Jan 1: on one of GitHub's
# the words under the Pad's tools were 971 dots apart on a computer, and 5 here). Says which moment is the odd one, by what it is odd, and shows it.
#   python3 bar.py TREE [theme]
import base64, io, json, os, pathlib, sys
root = pathlib.Path(sys.argv[1]); theme = sys.argv[2] if len(sys.argv) > 2 else "light"
sys.path[:0] = [str(root / "harness"), str(root)]
s = (root / "harness/verify_earlypen.py").read_text(); exec(compile(s[:s.index("with sync_playwright() as p:")], "head", "exec"), globals())
DESK = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
SAY = """(q) => { const B = document.querySelector(q), t = B.getBoundingClientRect(), up = []; for (let e = B; e; e = e.parentElement) { const c = getComputedStyle(e);
    const w = ['transform', 'opacity', 'willChange', 'filter', 'backdropFilter', 'translate', 'position', 'contain', 'viewTransitionName'].filter(k => !['none', '1', 'auto', 'static'].includes(c[k])).map(k => k + ' ' + c[k]); if (w.length) up.push((e.id || e.className || e.tagName).slice(0, 30) + ': ' + w.join(', ')); }
  return { at: Math.round(performance.now()), bar: [t.left, t.top, t.width, t.height], words: [...B.querySelectorAll('.tool-btn-label')].filter(e => e.getClientRects().length).map(e => { const R = document.createRange(); R.selectNodeContents(e); const g = R.getBoundingClientRect(), c = getComputedStyle(e); return [e.textContent.trim(), g.left, g.top, g.width, g.height, c.color, c.fontWeight, c.fontSize, c.textShadow, c.opacity]; }),
    up, moving: document.getAnimations().filter(a => a.playState === 'running').map(a => (a.transitionProperty || a.animationName || '?') + ' of ' + ((a.effect.target && (a.effect.target.id || a.effect.target.className || a.effect.target.tagName)) + '').slice(0, 40)), scroll: [scrollX, scrollY], dpr: devicePixelRatio, cls: document.documentElement.className + ' | ' + document.body.className }; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, bar in (("the Pad", ".toolbar"), ("Flip", ".flip-tools")):
        c, pg, held, f, errs = opened(b, name, view=DESK, hold="all", kept=[["skribl_theme_v1", theme]])
        shots, said = [], []
        def look(tag):
            clip = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return { x: 0, y: r.top, width: innerWidth, height: r.height }; }", bar)
            shots.append((tag, Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB"))); said.append((tag, pg.evaluate(SAY, bar)))
        for ms in (350, 400, 800):
            pg.wait_for_timeout(ms); look(f"first +{ms}")
        held.go(); pen_here(pg, name); waited(pg, "() => !document.querySelector('.pen-first')")
        for ms in (50, 350, 800, 1500, 3000):
            pg.wait_for_timeout(ms); look(f"last +{ms}")
        print(f"== {name}, {theme}")
        was = None
        for tag, w in said:
            now = json.dumps({k: v for k, v in w.items() if k != "at"})
            print(f"  {tag} ({w['at']} ms):", "the same" if now == was else now); was = now
        kinds = []
        for tag, im in shots:
            row = []
            for _t, other in shots:
                far = ImageChops.difference(im, other).convert("L").point(lambda v: 255 if v > 14 else 0); row.append(far.histogram()[255])
            print(f"  {tag:>12}: dots apart from each", row)
            if not any(ImageChops.difference(im, k).convert("L").point(lambda v: 255 if v > 14 else 0).histogram()[255] <= 24 for _n, k in kinds):
                kinds.append((tag, im))
        for tag, im in kinds:
            o = io.BytesIO(); im.crop((880, 0, 1960, im.height)).save(o, "PNG"); print("PIC", name.replace(" ", ""), tag.replace(" ", ""), base64.b64encode(o.getvalue()).decode())
        c.close()
    b.close()
