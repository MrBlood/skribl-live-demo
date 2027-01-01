"""What hangs over the foot of a Bloob's paper in the iPhone's engine, after each shape: probe.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / "harness"), str(ROOT)]
src = (ROOT / "harness" / "verify_bloobpaper.py").read_text(); head = src[:src.index("    @part(1)")].replace('getattr(p, R.engine)', 'p.webkit')
code = head + """
    OVER = "() => { const v = document.querySelector('.bl-view'), b = v.getBoundingClientRect().bottom; return [v.clientHeight, v.scrollHeight, v.style.height, canvasWrap.style.height, document.querySelector('.bl-page').style.height, ...[...v.querySelectorAll('*')].filter(e => e.getBoundingClientRect().bottom > b + .5).map(e => e.className + ' ' + (e.getBoundingClientRect().bottom - b).toFixed(1) + ' ' + getComputedStyle(e).visibility + ' ' + e.style.cssText.slice(0, 120))]; }"
    for where, kw, tall, units in WHERE:
        s, _h = opened(b, **kw)
        write(s, "\\n".join(LINES[:3])); print(where, "three lines", s.pg.evaluate(OVER))
        for q in ("16:9", "1:1", "9:16", "As you write"):
            size(s, q); print(where, q, s.pg.evaluate(OVER)); s.pg.wait_for_timeout(1200); print("      ...and after", s.pg.evaluate(OVER)[:2])
        s.pg.evaluate("() => _padDrawerCtl.open(null)"); s.pg.wait_for_timeout(500)
        fps = s.pg.evaluate("() => new Promise((ok) => { let n = 0; const t = performance.now(); (function f() { n++; if (performance.now() - t > 1000) ok(n); else requestAnimationFrame(f); })(); })")
        print(where, "frames in a second:", fps); print("errors", ERRS[:3]); s.ctx.close()
"""
exec(compile(code, str(ROOT / "harness" / "verify_bloobpaper.py"), "exec"), {"__file__": str(ROOT / "harness" / "verify_bloobpaper.py"), "__name__": "x"})
