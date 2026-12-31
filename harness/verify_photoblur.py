"""A photo's Blur is the drawing's own pixels, everywhere it shows, with no
rim (the owner's "Yes on the blur", Dec 10: option A of the Photo Blur mock;
FUTURE.md 6au; lib/photoblur.js).

THE ASK. The mock measured one number showing seven softnesses: Blur 6 was
3.97% of a 4:3 drawing's width in the Pad on a 3x phone, 0.59% in the picture
that phone posted (7 times sharper), 0.89% in Flip on the same phone, and a
Pad post's photo got softer the moment its card began to play. Each surface
read the number in its own pixels. A: the number is the drawing's own pixels,
the ruler its pen sizes use, everywhere; the slider reaches 40 where it was
20. And the Pad's photo faded into a dark rim at the drawing's edges.

THE MEASURE. A photo of the drawing's own shape (1632 x 1224 for 816 x 612),
a warm light left half and a deep blue right half: one sharp edge across the
middle, and two colours no ground is, so a rim at either edge of the drawing
shows. Its softness is the edge's 10%-90% rise, read off what is painted (a
screenshot at the device's own scale, or the bitmap itself), in the drawing's
own pixels (divided by the pixels the surface gives one of them, read off the
page). THE REFERENCE is the same photo softened by a canvas at one bitmap
pixel to a drawing pixel, in the same browser: Blur N is that, wherever.

  1. THE INSTRUMENT: unsoftened, the edge rises within a few drawing pixels;
     the reference at 40 is several times the reference at 6.
  2. THE EDITORS ON SCREEN, Pad and Flip, at Blur 6 and 40, on a touch phone
     (402 x 874 at 3x), a desk at 1x (1440 x 900) and one at 1.5x (1366 x
     768): within 12% of the reference (BAND, below).
  3. WHAT THEY POST AND SAVE: the Pad's posted picture (its flattening, at the
     screen's density) on the phone and the 1x desk, its PNG, and Flip's
     posted page: within 12%.
  4. NO RIM: at Blur 40, the photo's colour at the drawing's left and right
     edges, a few pixels in, is its own colour there (a canvas or a CSS blur
     fades a picture into whatever lies under its edge), on the Pad's screen
     on the phone and the desk, in its posted picture, and in Flip.
  5. THE SLIDER reaches 40 and keeps a drawing's 40 when the drawing comes
     back (a draft, the Pad's own restore).
  6. VIEWERS: an upright Pad post (9:16, so the link page has to know the
     drawing's own width) made on the phone at Blur 6 (its picture made by the
     Pad, as Post makes it), on a feed (the player Home uses) on a phone and a
     desk: its card at rest and the same card playing within 12% of the
     reference and of each other (it used to get softer the moment it
     played); and its link page /s/<id>, within 12%, no rim.

Shown red on main before this change, one place at a time (each its own
mutation of a throwaway copy; DECISIONS.md, "Photo blur in the drawing's own
pixels").
"""
import base64
import io
import json
import os
import sys
from pathlib import Path

from assertions import make_check

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = Path(__file__).resolve().parents[1]
results = []
check = make_check(results)


def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
          + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    sys.exit(1 if bad else 0)


try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError:
    print("SKIP: playwright or Pillow is not installed")
    sys.exit(0)
import browsing  # noqa: E402

OWN_W, OWN_H = 816, 612
LEFT, RIGHT = (235, 170, 80), (30, 60, 140)
# WITHIN 12% OF THE REFERENCE. A screen that shows the drawing smaller than
# its own size adds a little softness of its own as it shrinks the photo:
# +9% on a 1x desk's link page (0.85 of the drawing's size), +3% on a phone.
# Every surface main showed was far outside it: the nearest, a 1x desk's Pad,
# -15%; the rest 17% to seven times off.
BAND = 0.12
SEEN = "try { localStorage.setItem('skribl.hello.v2', '1'); localStorage.setItem('blooby.hello.v1', '1'); } catch (e) {}"
PHONE = ("a phone, 3x", dict(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, device_scale_factor=3), 3)
# AN iPHONE'S CANVAS HAS NO FILTER (Safari keeps it switched off: asked of
# Apple's own iPhone 17, iOS 26.5, Dec 31), and from Dec 10 until then every
# surface there showed a softened photo as sharp as it came. The same phone
# with that taken away, held to the same reference.
BARE = ("a phone whose canvas has no filter, as an iPhone's", PHONE[1], 3)
NO_FILTER = "delete CanvasRenderingContext2D.prototype.filter;"
ENGINE = os.environ.get("PHOTOBLUR_ENGINE", "chromium")      # (another engine is asked on GitHub's machines)
DESK1 = ("a desk, 1x", dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1), 1)
DESK15 = ("a desk, 1.5x", dict(viewport={"width": 1366, "height": 768}, device_scale_factor=1.5), 1.5)
ED = {"Pad": {"route": "/skribl-pad", "cv": "#canvas", "input": "#photoInput", "blur": "() => photoBlur_",
              "ready": "() => typeof loadSkribl === 'function' && !!window.SkriblPhotoFit && !!window.SkriblPhotoBlur"},
      "Flip": {"route": "/flip", "cv": "#pad", "input": "#imageInput", "blur": "() => photoBlur",
               "ready": "() => typeof drawFrameTo === 'function' && !!window.SkriblPhotoFit && !!window.SkriblPhotoBlur"}}


def photo_png():
    im = Image.new("RGB", (OWN_W * 2, OWN_H * 2), LEFT)
    im.paste(Image.new("RGB", (OWN_W, OWN_H * 2), RIGHT), (OWN_W, 0))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


PNG = photo_png()
DATA_URL = "data:image/png;base64," + base64.b64encode(PNG).decode()


def rise(row):
    """The 10%-90% rise of the light-to-dark edge in the middle of a row of
    luminances, in the row's own pixels; plateaus read 20-30% either side."""
    n = len(row)
    mid = n / 2

    def med(a):
        a = sorted(a)
        return a[len(a) // 2]
    L = med(row[int(mid - 0.30 * n):int(mid - 0.20 * n)])
    R = med(row[int(mid + 0.20 * n):int(mid + 0.30 * n)])
    if abs(L - R) < 30:
        return None
    q = [(L - v) / (L - R) for v in row]
    start = int(mid - 0.20 * n)

    def cross(t):
        for i in range(start, n - 1):
            if q[i] < t <= q[i + 1]:
                return i + (t - q[i]) / (q[i + 1] - q[i])
            if q[i] >= t:
                return float(i)
        return None
    a, b = cross(0.1), cross(0.9)
    return None if a is None or b is None else b - a


def soft(img, fracs=(0.30, 0.38, 0.46, 0.54, 0.62)):
    """The median rise over a few rows of an image of the drawing (its whole
    width), in the image's own pixels."""
    g = img.convert("L")
    vals = []
    for f in fracs:
        y = int(g.height * f)
        v = rise([g.getpixel((x, y)) for x in range(g.width)])
        if v is not None:
            vals.append(v)
    vals.sort()
    return vals[len(vals) // 2] if vals else None


def rim(img, inset):
    """At the drawing's left and right edges, `inset` of the image's pixels in,
    mid-height: how far the colour there is from the photo's own colour at
    that side (its plateau a fifth of the way in), the larger of the two, as
    the largest channel difference."""
    im = img.convert("RGB")
    y = im.height // 2
    w = im.width
    worst = 0
    for x_edge, x_in in ((inset, int(w * 0.2)), (w - 1 - inset, int(w * 0.8))):
        e, p = im.getpixel((x_edge, y)), im.getpixel((x_in, y))
        worst = max(worst, max(abs(a - b) for a, b in zip(e, p)))
    return worst


def data_img(url):
    return Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1])))


def near(v, ref):
    return v is not None and ref and abs(v - ref) <= BAND * ref


with sync_playwright() as p:
    b = getattr(p, ENGINE).launch()

    def context(dev, **kw):
        ctx = b.new_context(**dev[1], **kw)
        ctx.add_init_script(SEEN + (NO_FILTER if dev is BARE else ""))
        return ctx

    # ---- 1. the instrument and the reference ---------------------------------
    print("\nPHOTOBLUR — the instrument: the reference, a canvas softening the photo at one pixel to a drawing pixel")
    rp = b.new_page()
    browsing.goto(rp, BASE, "/skribl-pad")
    REF = {}
    for n in (0, 6, 40):
        u = rp.evaluate("""async ([src, n, w, h]) => {
            const i = new Image(); i.src = src; await i.decode();
            const c = document.createElement('canvas'); c.width = w; c.height = h;
            const x = c.getContext('2d'); if (n) x.filter = 'blur(' + n + 'px)';
            x.drawImage(i, 0, 0, w, h); return c.toDataURL('image/png'); }""", [DATA_URL, n, OWN_W, OWN_H])
        REF[n] = soft(data_img(u))
        if n and ENGINE != "chromium" and not rp.evaluate("() => 'filter' in document.createElement('canvas').getContext('2d')"):
            REF[n] = 2.563 * n                     # (a gaussian's own rise, where this browser's canvas can show none)
    rp.close()
    check("unsoftened, the photo's edge rises within a few drawing pixels (the measure sees an edge at all)",
          REF[0] is not None and REF[0] < 3, f"reference {REF}")
    check("the reference at Blur 40 is several times the reference at Blur 6 (the measure reads softness)",
          REF[6] and REF[40] and 4 < REF[40] / REF[6] < 8,
          f"6 -> {REF[6] and round(REF[6], 2)} drawing px ({REF[6] and round(100 * REF[6] / OWN_W, 2)}% of the width), "
          f"40 -> {REF[40] and round(REF[40], 2)} ({REF[40] and round(100 * REF[40] / OWN_W, 2)}%)")

    # ---- by hand, dot for dot: a busy photo that ends inside the drawing, its edges soft on nothing at all, and a
    # quarter of it see-through (a PNG's may be: a colour counts for as much as it is solid) -------------------------
    # Laid beside a true gaussian of it, worked out the long way. (The browser's own filter is off one by up to 11 parts of 255, so it is no ruler for this.)
    hp = b.new_page()
    hp.add_init_script(NO_FILTER)
    browsing.goto(hp, BASE, "/skribl-pad")
    hp.wait_for_function(ED["Pad"]["ready"], timeout=20000)
    far = hp.evaluate("""async () => {
        const W = 320, H = 240, cv = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c.getContext('2d', { willReadFrequently: true }); };
        const s = document.createElement('canvas'); s.width = s.height = 208; const g = s.getContext('2d');
        for (let y = 0; y < 13; y++) for (let x = 0; x < 13; x++) { const k = (x * 7 + y * 3) % 4; g.globalAlpha = k === 2 ? .4 : 1; g.fillStyle = ['#f2e7c9', '#25323f', '#c84c32', '#4f8f7a'][k]; g.fillRect(x * 16, y * 16, 16, 16); }
        const p = cv(); p.drawImage(s, 56, 16); const d = p.getImageData(0, 0, W, H).data, flat = new Float64Array(d.length), out = {};
        for (let i = 0; i < d.length; i++) flat[i] = i % 4 < 3 ? d[i] * d[i | 3] / 255 : d[i];
        for (const n of [2, 6, 24]) {
          const R = Math.ceil(n * 3.5), K = [], z = [...Array(2 * R + 1)].reduce((a, _, i) => { K.push(Math.exp(-((i - R) ** 2) / 2 / n / n)); return a + K[i]; }, 0);
          const way = (a, step, len, at) => { const t = new Float64Array(a.length); for (let i = 0; i < a.length; i++) { const u = at(i); let v = 0; for (let k = Math.max(-R, -u); k <= Math.min(R, len - 1 - u); k++) v += K[k + R] * a[i + k * step]; t[i] = v / z; } return t; };
          const true_ = way(way(flat, 4, W, (i) => (i >> 2) % W), 4 * W, H, (i) => Math.floor((i >> 2) / W));
          const im = new Image(); im.src = s.toDataURL(); await im.decode(); const x = cv(); SkriblPhotoBlur.paint(x, im, { x: 56, y: 16, w: 208, h: 208 }, n, 1, W, H); const q = x.getImageData(0, 0, W, H).data;
          let top = 0, sum = 0; for (let i = 0; i < q.length; i++) { const v = Math.abs((i % 4 < 3 ? q[i] * q[i | 3] / 255 : q[i]) - true_[i]); top = Math.max(top, v); sum += v; }
          out[n] = [+top.toFixed(1), +(sum / q.length).toFixed(2)];
        }
        return out; }""")
    hp.close()
    check("softened by hand, a busy photo is within a few parts of 255 of a true softness, every dot, and at its edges on nothing", all(v[0] <= 10 and v[1] <= 1 for v in far.values()), json.dumps(far))

    def boot(ed, dev, theme="light", shape="classic"):
        ctx = context(dev, color_scheme=theme)
        pg = ctx.new_page()
        browsing.goto(pg, BASE, ED[ed]["route"])
        pg.wait_for_function(ED[ed]["ready"], timeout=20000)
        pg.evaluate("() => window.SkriblHints && SkriblHints.hide && SkriblHints.hide()")
        # a 4:3 drawing, 816 x 612, as the shape picker sets it on an empty
        # canvas (or the shape asked for)
        pg.evaluate("s => { const b = document.querySelector('#canvasSeg button[data-size=\"' + s + '\"]'); if (b) b.click(); }", shape)
        pg.wait_for_timeout(500)
        pg.set_input_files(ED[ed]["input"], files=[{"name": "edge.png", "mimeType": "image/png", "buffer": PNG}])
        pg.wait_for_timeout(1500)
        own = pg.evaluate("() => (typeof authoredW !== 'undefined' && authoredW) || (typeof CW !== 'undefined' && CW) || 0")
        return ctx, pg, own

    def set_blur(pg, ed, n):
        pg.evaluate("""n => { const e = document.getElementById('photoBlur'); e.value = n;
                              e.dispatchEvent(new Event('input', { bubbles: true })); }""", n)
        pg.wait_for_timeout(600)
        return pg.evaluate(ED[ed]["blur"])

    def screen(pg, ed, dpr, own):
        # The drawing's own box, inside any frame drawn round it (Flip's paper
        # edge on a phone is 2px of cream and a line, part of the element).
        r = pg.evaluate("""s => { const e = document.querySelector(s), b = e.getBoundingClientRect();
            return {x: b.left + e.clientLeft, y: b.top + e.clientTop, width: e.clientWidth, height: e.clientHeight}; }""", ED[ed]["cv"])
        img = Image.open(io.BytesIO(pg.screenshot(clip=r)))
        per = img.width / own                      # the shot's pixels to a drawing pixel
        return img, per

    def posted(pg, ed):
        if ed == "Pad":
            u = pg.evaluate("() => { const c = window.skriblPreviewCanvas(); return c ? c.toDataURL('image/png') : null; }")
        else:
            u = pg.evaluate("""() => { const f = document.createElement('canvas'); f.width = CW; f.height = CH;
                                       drawFrameTo(f.getContext('2d'), posterPage()); return f.toDataURL('image/png'); }""")
        return data_img(u) if u else None

    # ---- 2-4. the editors: on screen, what they post and save, no rim ------------
    print("\nPHOTOBLUR — the editors: on screen, what they post and save, in the drawing's own pixels, with no rim")
    for ed in ("Pad", "Flip"):
        for dev in (PHONE, BARE, DESK1, DESK15):
            ctx, pg, own = boot(ed, dev)
            if dev is BARE:
                check(f"{ed}: that canvas has no filter (or it asks nothing)", not pg.evaluate("() => 'filter' in document.createElement('canvas').getContext('2d')"))
            check(f"{ed}, {dev[0]}: the photo is in, on a 4:3 drawing of 816 drawing pixels", own == OWN_W, f"own width {own}")
            for n in (6, 40):
                got = set_blur(pg, ed, n)
                img, per = screen(pg, ed, dev[2], own)
                v = soft(img)
                d = v / per if v is not None else None
                check(f"{ed} on screen, {dev[0]}, Blur {n}: as soft as {n} of the drawing's own pixels",
                      got == n and near(d, REF[n]),
                      f"read {d and round(d, 2)} drawing px ({d and round(100 * d / OWN_W, 2)}%), reference {round(REF[n], 2)}; slider {got}")
                if n == 40 and dev in (PHONE, BARE, DESK1):
                    k = rim(img, max(2, int(round(per * 2))))
                    check(f"{ed} on screen, {dev[0]}, Blur 40: no rim, the photo its own colour to the drawing's edges",
                          k <= 14, f"{k} off its own colour two drawing pixels in from the edge (main's faded edges read 57 to 101)")
                if dev in (PHONE, BARE, DESK1):
                    pic = posted(pg, ed)
                    v2 = soft(pic) if pic else None
                    d2 = v2 / (pic.width / own) if v2 is not None else None
                    check(f"{ed}'s posted picture, made on {dev[0]}, Blur {n}: as soft as {n} drawing pixels",
                          near(d2, REF[n]),
                          f"read {d2 and round(d2, 2)} ({d2 and round(100 * d2 / OWN_W, 2)}%), reference {round(REF[n], 2)}, "
                          f"the picture {pic and pic.width} px wide")
                    if n == 40 and pic is not None:
                        k2 = rim(pic, max(2, int(round(pic.width / own * 2))))
                        check(f"{ed}'s posted picture, {dev[0]}, Blur 40: no rim", k2 <= 14, f"{k2} off its own colour at the edges")
                    if ed == "Pad":
                        try:
                            with pg.expect_download(timeout=15000) as dl:
                                pg.evaluate("() => document.getElementById('exportPng').click()")
                            im = Image.open(dl.value.path())
                            im.load()
                            v3 = soft(im)
                            d3 = v3 / (im.width / own) if v3 is not None else None
                            check(f"the Pad's PNG, made on {dev[0]}, Blur {n}: as soft as {n} drawing pixels",
                                  near(d3, REF[n]), f"read {d3 and round(d3, 2)}, reference {round(REF[n], 2)}")
                        except Exception as exc:                # noqa: BLE001
                            check(f"the Pad's PNG, made on {dev[0]}, Blur {n}: as soft as {n} drawing pixels", False, str(exc)[:200])
            if ed == "Pad" and dev is PHONE:
                # ---- 5. the slider, and a drawing's 40 coming back -------------
                mx = pg.evaluate("() => document.getElementById('photoBlur').max")
                check("the Blur slider reaches 40 (it reached 20)", mx == "40", f"max {mx}")
                back = pg.evaluate("""async () => { const d = serializeSkribl(); loadSkribl(d);
                    await new Promise(r => setTimeout(r, 400));
                    return [photoBlur_, document.getElementById('photoBlur').value, document.getElementById('photoBlurVal').textContent]; }""")
                check("a drawing's Blur 40 comes back as 40 (the restore, the slider and its words)",
                      back[0] == 40 and back[1] == "40" and back[2] == "40px", f"{back}")
            ctx.close()

    # ---- 6. viewers: a Pad post made on the phone, on a feed and its link page --
    print("\nPHOTOBLUR — viewers: a post made on the phone, its card at rest and playing, and its link page")
    # AN UPRIGHT DRAWING (9:16, 531 x 944), not the 4:3 one: the link page
    # keeps the drawing's size to itself, and a drawing 816 wide would read
    # right through a fallback of 816 without the drawing's own width at all.
    ctx, pg, own_post = boot("Pad", PHONE, shape="tall")
    check("the upright drawing is 531 of its own pixels wide", own_post == 531, f"own width {own_post}")
    set_blur(pg, "Pad", 6)
    sid = pg.evaluate("""async () => {
        const d = serializeSkribl();
        const pair = window.SkriblPostedCard.buildPair(window.skriblPreviewCanvas());
        d.title = 'Edge'; d.visibility = 'public';
        d.thumbnail = pair.full; if (pair.small) d.thumbnailSmall = pair.small;
        const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
        const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) }, body: JSON.stringify(d) });
        const j = await r.json().catch(() => ({})); return j.id || null; }""")
    ctx.close()
    check("the post made on the phone at Blur 6 was taken", bool(sid), str(sid))
    if sid:
        for dev in (PHONE, BARE, DESK1):
            c2 = context(dev)
            q = c2.new_page()
            browsing.goto(q, BASE, "/feed")
            card = f".skribl-inline[data-skribl-id='{sid}']"
            q.wait_for_selector(card, timeout=15000)
            q.evaluate("s => document.querySelector(s).scrollIntoView({block: 'center'})", card)
            q.wait_for_timeout(1500)

            def stage():
                r = q.evaluate("s => { const b = document.querySelector(s).getBoundingClientRect(); return {x: b.left, y: b.top, width: b.width, height: b.height}; }", card)
                im = Image.open(io.BytesIO(q.screenshot(clip=r)))
                v = soft(im, (0.10, 0.16, 0.22, 0.28, 0.34))  # above the play button
                return v / (im.width / own_post) if v is not None else None
            at_rest = stage()
            q.click(card + " .skribl-inline-veil", timeout=8000)
            q.wait_for_timeout(3500)
            playing = stage()
            check(f"the card at rest, on {dev[0]}: as soft as 6 drawing pixels",
                  near(at_rest, REF[6]), f"read {at_rest and round(at_rest, 2)}, reference {round(REF[6], 2)}")
            check(f"the same card playing, on {dev[0]}: as soft as 6 drawing pixels, and as at rest (no jump as it starts)",
                  near(playing, REF[6]) and at_rest and playing and abs(playing - at_rest) <= BAND * REF[6],
                  f"at rest {at_rest and round(at_rest, 2)}, playing {playing and round(playing, 2)}, reference {round(REF[6], 2)}")
            c2.close()
            c3 = context(dev)
            q3 = c3.new_page()
            browsing.goto(q3, BASE, f"/s/{sid}")
            q3.wait_for_timeout(3000)
            r3 = q3.evaluate("() => { const b = document.getElementById('canvas').getBoundingClientRect(); return {x: b.left, y: b.top, width: b.width, height: b.height}; }")
            im3 = Image.open(io.BytesIO(q3.screenshot(clip=r3)))
            v3 = soft(im3, (0.10, 0.16, 0.22, 0.28, 0.34))   # above its play button, as the card's
            d3 = v3 / (im3.width / own_post) if v3 is not None else None
            check(f"the link page, on {dev[0]}: as soft as 6 drawing pixels", near(d3, REF[6]),
                  f"read {d3 and round(d3, 2)}, reference {round(REF[6], 2)}")
            k3 = rim(im3, max(2, int(round(im3.width / own_post * 2))))
            check(f"the link page, on {dev[0]}: no rim", k3 <= 14, f"{k3} off its own colour at the edges")
            c3.close()

    # ---- 7. where somebody else's softened photo is laid: under a draw-back, and by a paper that draws itself ------
    # One hand softens a photo everywhere (lib/photoblur.js). These two had each its own, by the canvas's filter: an iPhone has none, and theirs faded to a rim.
    print("\nPHOTOBLUR — somebody else's softened photo: under a draw-back, and by a paper that draws itself")
    HERS = {"canvasSize": {"cssWidth": OWN_W, "cssHeight": OWN_H}, "background": {"color": "#f6f2ea"}, "frames": [{
        "strokes": [{"x": 20, "y": 600, "color": "#141414", "size": 2, "t": 0, "start": True}, {"x": 24, "y": 602, "color": "#141414", "size": 2, "t": 40}],
        "photo": {"data": DATA_URL, "fit": "cover", "opacity": 1, "blur": 40, "offset": {"x": 0.5, "y": 0.5}, "zoom": 1}}]}

    def told(name, dev, pic):
        v = soft(pic) if pic is not None else None
        d = v / (pic.width / OWN_W) if v is not None else None
        k = rim(pic, max(2, int(round(pic.width / OWN_W * 2)))) if pic is not None else 99
        check(f"{name}, on {dev[0]}: as soft as 40 drawing pixels, and no rim", near(d, REF[40]) and k <= 14, f"read {d and round(d, 2)}, reference {round(REF[40], 2)}; {k} off its own colour at the edges")
    for dev in (PHONE, BARE):
        ctx = context(dev)
        q = ctx.new_page()
        browsing.goto(q, BASE, "/skribl-pad?compose=1")       # (the composer's Pad has it; Flip lays her photo as its own, above)
        q.wait_for_function("() => !!window.SkriblDrawBack && !!window.SkriblPhotoBlur", timeout=20000)
        q.evaluate("(h) => { SkriblDrawBack.take({ payload: h, first: 'Ana' }); }", HERS)
        q.wait_for_timeout(1500)
        u = q.evaluate("(w) => { const c = document.createElement('canvas'); c.width = w; c.height = Math.round(w * 612 / 816); const g = c.getContext('2d'); g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, c.width, c.height); return SkriblDrawBack.paintUnder(g, w) ? c.toDataURL('image/png') : null; }", OWN_W * 2)
        told("under a draw-back, as it is posted", dev, data_img(u) if u else None)
        ctx.close()
        ctx = context(dev)
        q = ctx.new_page()
        q.route("**/a-paper.json", lambda r: r.fulfill(json=HERS))
        browsing.goto(q, BASE, "/feed")
        q.wait_for_function("() => window.SkriblInline && SkriblInline.engine", timeout=20000)
        u = q.evaluate("""async (src) => {
            await new Promise((ok) => { const s = document.createElement('script'); s.src = src; s.onload = s.onerror = ok; document.head.appendChild(s); });
            const cv = document.createElement('canvas'); cv.style.cssText = 'position:fixed;left:0;top:0;width:400px;height:300px;background:#f6f2ea'; document.body.appendChild(cv);
            SkriblPaperDraws.draw(cv, { src: '/a-paper' });
            for (let i = 0; i < 120; i++) { await new Promise((r) => setTimeout(r, 50)); if (cv.width > 320 && cv.getContext('2d').getImageData(cv.width >> 2, cv.height >> 2, 1, 1).data[0] > 200) break; }
            await new Promise((r) => setTimeout(r, 300)); return cv.toDataURL('image/png'); }""", q.evaluate("() => document.querySelector('script[data-photoblur]').src.replace(/inlineplayer\\.js.*/, 'lib/paperdraws.js')"))
        told("a paper that draws itself", dev, data_img(u) if u else None)
        ctx.close()
    b.close()

summarise_and_exit()
