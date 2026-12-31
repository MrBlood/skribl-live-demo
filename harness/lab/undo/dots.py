"""Where a line taken back is neither as it was nor as it will be, in another engine: how many dots, where, the piece's own place, and a picture of the worst frame of two of them. And a plain piece of the canvas laid over it, the canvas hidden: how far off by where it begins."""
import base64, io, json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / 'harness')]
os.environ.setdefault('TAKEBACK_ONLY', 'none'); os.environ.setdefault('TAKEBACK_ENGINE', 'webkit')
from namesite import BASE, See, juno, sync_playwright, SRV
import waits
from PIL import Image, ImageChops
sys.path.insert(0, str(ROOT / 'harness/tools')); from clockfilm import CLOCK
import math
WAVE = [(.1 + .8 * i / 40, .55 - .16 * math.sin(i / 40 * 6.2832)) for i in range(41)]
def gap(a, b): r, g, b_ = ImageChops.difference(a, b).split(); return ImageChops.lighter(ImageChops.lighter(r, g), b_)
over = lambda m, by: sum(m.histogram()[by + 1:])
with sync_playwright() as pw:
    b = getattr(pw, os.environ['TAKEBACK_ENGINE']).launch(); pics = 0
    for name, path, cv, un in (('pad', '/skribl-pad', '#canvas', '#undoBtn'), ('flip', '/flip', '#pad', '#undo')):
        for scale in (1, 1.25, 2, 3):
            s = See(b, juno, before=lambda s: s.ctx.add_init_script(CLOCK), viewport={'width': 760, 'height': 900}, device_scale_factor=scale); pg = s.pg
            pg.goto(BASE + path); pg.wait_for_function(waits.EDITOR_UP, polling=50); pg.wait_for_function("() => !!window.SkriblTakeBack", polling=50); pg.evaluate("() => { color = '#7c5cff'; size = 9; }")
            r = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", cv)
            for pts in ([(.12, .3), (.88, .74)], WAVE):
                pg.mouse.move(r[0] + r[2] * pts[0][0], r[1] + r[3] * pts[0][1]); pg.mouse.down()
                for x, y in pts[1:]: pg.mouse.move(r[0] + r[2] * x, r[1] + r[3] * y, steps=3)
                pg.mouse.up()
            pg.mouse.move(3, 3); pg.add_style_tag(content=".autosave-status, .toast, .canvas-empty-hint, .flip-chip, .chip, .hint, .flip-brush-cursor { visibility: hidden !important; }"); pg.wait_for_timeout(900)
            clip = dict(zip(('x', 'y', 'width', 'height'), r)); shot = lambda: Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert('RGB')
            pg.evaluate("() => CLOCK.hold()"); a = shot(); pg.evaluate("(q) => document.querySelector(q).click()", un); fr = []; at = None
            for n in range(40):
                pg.evaluate("() => CLOCK.step(1000 / 60)"); pg.wait_for_timeout(20)
                g = pg.evaluate("() => { const v = document.querySelector('.take-back'); if (!v) return null; const r = v.getBoundingClientRect(); return [v.width, v.height, r.x, r.y, r.width, r.height]; }")
                if not g: break
                at = at or g; fr.append(shot())
            for _ in range(10): pg.evaluate("() => CLOCK.step(50)")
            pg.wait_for_timeout(60); z = shot(); odd = [ImageChops.darker(gap(f, a), gap(f, z)) for f in fr]; k = [over(m, 40) for m in odd]; w = k.index(max(k)); m = odd[w].point(lambda v: 255 if v > 40 else 0)
            print('DOTS', name, scale, json.dumps({'at each frame': k, 'worst': w, 'where': m.getbbox(), 'size': a.size, 'canvas': pg.evaluate("(q) => { const e = document.querySelector(q), r = e.getBoundingClientRect(), p = e.parentNode.getBoundingClientRect(); return [e.width, e.height, r.x, r.y, r.width, r.height, p.x, p.y, getComputedStyle(e).borderTopWidth, devicePixelRatio]; }", cv), 'piece': at}), flush=True)
            # a plain piece, from each of a few places
            out = []
            for nx, ny in ((0, 0), (40, 60), (57, 91), (at and round((at[2] - r[0]) * scale) or 0, at and round((at[3] - r[1]) * scale) or 0)):
                out.append(pg.evaluate("""([q, nx, ny]) => { const cv = document.querySelector(q), R = cv.getBoundingClientRect(), P = cv.parentNode.getBoundingClientRect(), d = devicePixelRatio, e = (parseFloat(getComputedStyle(cv).borderTopWidth) || 0), nw = Math.round((R.width - 2 * e) * d), nh = Math.round((R.height - 2 * e) * d), sx = cv.width / nw, sy = cv.height / nh, x = Math.round(nx * sx), y = Math.round(ny * sy);
                  document.querySelectorAll('.probe').forEach((v) => v.remove()); const v = document.createElement('canvas'); v.className = 'probe'; v.width = cv.width - x; v.height = cv.height - y; v.getContext('2d').drawImage(cv, -x, -y); v.style.cssText = `position:absolute;pointer-events:none;z-index:1;left:${R.x - P.x + e + nx / d}px;top:${R.y - P.y + e + ny / d}px;width:${(nw - nx) / d}px;height:${(nh - ny) / d}px`; cv.parentNode.insertBefore(v, cv.nextSibling); cv.style.opacity = 0; return [nx, ny, +(nx * sx).toFixed(3), +(ny * sy).toFixed(3)]; }""", [cv, nx, ny])); pg.wait_for_timeout(120); f = shot(); q = gap(f, z); q.paste(0, (0, 0, q.width, ny + 4)); q.paste(0, (0, 0, nx + 4, q.height)); out[-1] += [q.getextrema()[1], over(q, 40)]
            print('PIECE', name, scale, json.dumps(out), flush=True)
            if max(k) > 1000 and pics < 2:
                pics += 1; x0, y0, x1, y1 = m.getbbox(); box = (max(0, x0 - 20), max(0, y0 - 20), min(a.width, x0 + 500), min(a.height, y0 + 420)); o = Image.new('RGB', (4 * (box[2] - box[0] + 6), box[3] - box[1]), (90, 80, 120))
                for i, im in enumerate((a, fr[w], z, m.convert('RGB'))): o.paste(im.crop(box), (i * (box[2] - box[0] + 6), 0))
                q = io.BytesIO(); o.save(q, 'PNG'); t = base64.b64encode(q.getvalue()).decode()
                for i in range(0, len(t), 3000): print(f'PIC {name}{scale} {i // 3000:04d} {t[i:i + 3000]}')
            s.ctx.close()
    b.close()
SRV.shutdown()
