#!/usr/bin/env python3
"""THE PAPERS (the owner's "All yes", Dec 14, to the Ink and papers mock: A).

A drawing is on a paper: Plain, the flat ground every drawing had, or one of
six with a grain (Cold press, Hot press, Rough, Hemp, Sketchbook,
Parchment). The grain is apart from the colour, so any colour sits on any
paper ("Dark with Cold press is black watercolour paper"). It is kept with
the drawing as background.grain beside its colour, and lib/grain.js lays it
everywhere the drawing is: under the photo and the ink, with the valleys'
shadow over them, in both editors, both players and every picture made from
it. The drawer's row is lib/grainrow.js.

What this suite pins, each part shown red by breaking it:

  THE ROW, Pad and Flip on a phone: under Background's colours and only
  there, seven papers in the owner's order, a finger's size, their names
  whole, each picture showing its paper, a pick lit alone and said.
  ON THE CANVAS: the paper laid on the canvas's box, its grain painted; back
  to Plain, flat again. On Dark too.
  KEPT WITH THE DRAWING: in what is posted, and nothing new on Plain; back
  after a reload; New Skribl starts on Plain and its Undo brings the paper.
  THE PICTURE A POST RESTS ON carries the paper.
  THE LINK PAGE fetches the grain for a drawing on a paper and only then,
  lays it on the canvas's box, even from the edges to the middle (a see-
  through paper took the frame's vignette into its valleys and the edges
  went blotchy), with the frame's edge drawn over it.
  THE FEED'S PLAYER fetches it once, for a post on a paper only, lays the
  shadow on its canvas, and plays the paper the post rests on.
"""
import io
import json
import os
import sys
from assertions import make_check

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results)

# For calibrating one part at a time: PAPERS_ONLY=Pad,Flip,dark,players
# (a comma list; all of them when unset). A run that names some is not the
# suite's run, and says so.
ONLY = {x.strip() for x in os.environ.get("PAPERS_ONLY", "").split(",") if x.strip()}
def part(x):
    return not ONLY or x in ONLY
if ONLY:
    print(f"PAPERS_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

PHONE = dict(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, device_scale_factor=2)
ORDER = ["Plain", "Cold press", "Hot press", "Rough", "Hemp", "Sketchbook", "Parchment"]
ED = {
    "Pad": {"path": "/skribl-pad", "canvas": "#canvas", "menu": "#menuBtn", "start": "#clearMenuItem", "say": "#toast"},
    "Flip": {"path": "/flip", "canvas": "#pad", "menu": "#moreBtn", "start": "#miClearAll", "say": "#flipChip"},
}

# The standard deviation of a picture's lightness, in a box of it: how much
# grain there is to see. A flat paper is 0 to the last bit.
def spread(png, box=None):
    from PIL import Image, ImageStat
    im = Image.open(io.BytesIO(png)).convert("L")
    if box:
        im = im.crop(box)
    return ImageStat.Stat(im).stddev[0]


# The same, of a canvas in the page: its own pixels, a box of it.
SPREAD_JS = """([sel, f]) => { const c = typeof sel === 'string' ? document.querySelector(sel) : sel; if (!c || !c.width) return null;
  const x = c.getContext('2d'), W = c.width, H = c.height, b = f ? [W * f[0], H * f[1], W * f[2], H * f[3]].map(Math.round) : [0, 0, W, H];
  const d = x.getImageData(b[0], b[1], Math.max(1, b[2]), Math.max(1, b[3])).data; let n = 0, s = 0, q = 0;
  for (let i = 0; i < d.length; i += 4) { const l = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]; n++; s += l; q += l * l; }
  return Math.sqrt(Math.max(0, q / n - (s / n) * (s / n))); }"""

ROW = """() => { const g = document.getElementById('grainGroup'); if (!g) return null;
  const vis = e => { if (!e) return false; const r = e.getBoundingClientRect(); return !e.closest('[hidden]') && r.width > 0 && r.height > 0; };
  return { shown: vis(g), names: [...g.querySelectorAll('[data-grain] .dp-v')].map(e => e.textContent.trim()),
    sizes: [...g.querySelectorAll('[data-grain]')].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }),
    whole: [...g.querySelectorAll('[data-grain] .dp-v')].every(e => e.scrollWidth <= e.clientWidth + 1),
    on: [...g.querySelectorAll('[data-grain].active')].map(b => b.dataset.grain),
    pressed: [...g.querySelectorAll('[data-grain][aria-pressed="true"]')].map(b => b.dataset.grain),
    spec: document.getElementById('grainSpec').textContent.trim(), say: document.getElementById('grainSay').textContent.trim() }; }"""

# Where the paper's layers lie against the canvas, on the screen.
LAYERS = """(sel) => { const c = document.querySelector(sel), r = c.getBoundingClientRect(), b = parseFloat(getComputedStyle(c).borderTopWidth) || 0;
  return [...document.querySelectorAll('.grain-layer')].filter(e => e.parentNode === c.parentNode).map(e => { const q = e.getBoundingClientRect();
    return { over: e.classList.contains('grain-over'), shown: getComputedStyle(e).display !== 'none',
      off: Math.max(Math.abs(q.left - r.left - b), Math.abs(q.top - r.top - b), Math.abs(q.width - (r.width - 2 * b)), Math.abs(q.height - (r.height - 2 * b))),
      outline: getComputedStyle(e).outlineStyle + ' ' + getComputedStyle(e).outlineWidth }; }); }"""


def painted_contrast(pg, sel):
    """A line of words against what is painted behind it, as painted: its ink
    (computed, laid on the ground where it is see-through) and the ground, the
    commonest colour in its box. WCAG's ratio."""
    from collections import Counter
    from PIL import Image
    r = pg.evaluate("""(s) => { const e = document.querySelector(s); e.scrollIntoView({ block: 'center' });
      const q = e.getBoundingClientRect(), c = getComputedStyle(e).color.match(/[\\d.]+/g).map(Number);
      return { box: [q.x, q.y, q.width, q.height], ink: c.slice(0, 3), a: c.length > 3 ? c[3] : 1 }; }""", sel)
    pg.wait_for_timeout(150)
    im = Image.open(io.BytesIO(pg.screenshot(clip=dict(zip(("x", "y", "width", "height"), r["box"]))))).convert("RGB")
    ground = Counter(im.getdata()).most_common(1)[0][0]
    ink = [r["a"] * i + (1 - r["a"]) * g for i, g in zip(r["ink"], ground)]
    lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    lum = lambda c: sum(k * lin(ch / 255) for k, ch in zip((0.2126, 0.7152, 0.0722), c))
    a, g = lum(ink), lum(ground)
    return round((max(a, g) + 0.05) / (min(a, g) + 0.05), 2)


def open_editor(b, name, *, fresh=True, theme=None):
    e = ED[name]
    ctx = b.new_context(**PHONE)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda x: errs.append(str(x)))
    pg.goto(BASE + e["path"], wait_until="load")
    if fresh:
        pg.evaluate("(t) => { localStorage.clear(); if (t) localStorage.setItem('skribl_theme_v1', t); }", theme)
        pg.reload(wait_until="load")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
    return ctx, pg, errs


def drawer(pg, target):
    if not pg.is_visible("#grainGroup") and not pg.is_visible("#paintTargetSeg"):
        pg.tap("#penToolBtn"); pg.wait_for_timeout(700)
    pg.tap(f"#paintTargetSeg [data-target={target}]"); pg.wait_for_timeout(350)


def close_drawer(pg):
    if pg.is_visible("#paintTargetSeg"):
        pg.tap("#penToolBtn"); pg.wait_for_timeout(600)


def pick(pg, gid):
    pg.evaluate("() => document.getElementById('grainGroup').scrollIntoView({ block: 'center' })")
    pg.wait_for_timeout(200)
    pg.tap(f'#grainSeg [data-grain="{gid}"]'); pg.wait_for_timeout(300)


# Where the paper is bare on every canvas here: under the empty canvas's
# words (its middle) and the lines the suite draws (its top quarter), above
# its foot, where the Pad's Saved chip sits. The drawer is shut first.
BARE = [0.2, 0.78, 0.6, 0.1]


def canvas_spread(pg, sel):
    """The grain as the screen shows it, on bare paper."""
    close_drawer(pg)
    r = pg.evaluate("(s) => { const q = document.querySelector(s).getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }", sel)
    clip = {"x": r[0] + r[2] * BARE[0], "y": r[1] + r[3] * BARE[1], "width": r[2] * BARE[2], "height": r[3] * BARE[3]}
    return spread(pg.screenshot(clip=clip))


def stroke(pg, sel):
    r = pg.evaluate("(s) => { const q = document.querySelector(s).getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }", sel)
    pg.mouse.move(r[0] + r[2] * 0.15, r[1] + r[3] * 0.25); pg.mouse.down()
    for k in range(1, 31):
        pg.mouse.move(r[0] + r[2] * (0.15 + k * 0.022), r[1] + r[3] * (0.25 + 0.05 * ((k % 10) / 10))); pg.wait_for_timeout(16)
    pg.mouse.up(); pg.wait_for_timeout(400)


from playwright.sync_api import sync_playwright

posted = {}
with sync_playwright() as p:
    b = p.chromium.launch()

    for name, e in ED.items():
        if not part(name):
            continue
        print(f"\nTHE ROW — {name}, a phone")
        ctx, pg, errs = open_editor(b, name)
        drawer(pg, "stroke")
        pen = pg.evaluate(ROW)
        drawer(pg, "background")
        row = pg.evaluate(ROW)
        check(f"{name}: the Paper row shows under Background's colours, and not under Pen's",
              bool(row) and row["shown"] and pen and not pen["shown"], f"{pen and pen['shown']} / {row and row['shown']}")
        check(f"{name}: seven papers, in the owner's order", row and row["names"] == ORDER, str(row and row["names"]))
        check(f"{name}: each a finger's size, 44 x 44 or more", row and all(w >= 44 and h >= 44 for w, h in row["sizes"]), str(row and row["sizes"]))
        check(f"{name}: every paper's name whole in its tile", row and row["whole"], str(row and row["whole"]))
        check(f"{name}: a new drawing is on Plain, and the row says so",
              row and row["on"] == [""] and row["pressed"] == [""] and row["spec"] == "No grain", str(row and (row["on"], row["spec"])))
        tiles = pg.evaluate("""(f) => [...document.querySelectorAll('#grainSeg [data-grain] canvas.dp-art')].map(c => (""" + SPREAD_JS + """)([c, null]))""", None)
        check(f"{name}: each picture shows its paper: Plain flat, the six with a grain",
              tiles and tiles[0] is not None and tiles[0] < 0.5 and all(t is not None and t > 1.5 for t in tiles[1:]),
              ", ".join("%.2f" % (t or 0) for t in (tiles or [])))
        check(f"{name}: no two papers' pictures alike", tiles and len({round(t, 1) for t in tiles}) == 7, str(tiles))
        plain_canvas = canvas_spread(pg, e["canvas"])
        drawer(pg, "background")
        PENS = "() => { const e = document.getElementById('grainPens'); return e ? { hidden: e.hidden, words: e.textContent.trim() } : null; }"
        plain_pens = pg.evaluate(PENS)
        pick(pg, "hemp")
        row = pg.evaluate(ROW)
        hemp_pens = pg.evaluate(PENS)
        check(f"{name}: a pick says what the paper does to Ink and the Pencil, a line of its own (Hemp: \"Ink feathers out"
              f" along its strands.\"); Plain, which does nothing to them, says none (the pens on the papers)",
              hemp_pens == {"hidden": False, "words": "Ink feathers out along its strands."}
              and plain_pens is not None and plain_pens["hidden"], json.dumps([plain_pens, hemp_pens]))
        spec = pg.evaluate("() => document.querySelector('#grainSeg [data-grain=hemp]').dataset.spec")
        check(f"{name}: a pick lights that paper alone, and says its spec and its words",
              row["on"] == ["hemp"] and row["pressed"] == ["hemp"] and row["spec"] == spec and row["say"].endswith("Any colour above, Dark too."),
              f"{row['on']} {row['pressed']} {row['spec']!r}")

        print(f"\nON THE CANVAS — {name}")
        pick(pg, "cold")
        close_drawer(pg)
        lay = pg.evaluate(LAYERS, e["canvas"])
        want = 2 if name == "Pad" else 1   # Flip paints its grain into the pad; its shadow lies over it
        check(f"{name}: the paper is laid on the canvas's box ({'under it and over it' if want == 2 else 'its shadow over the pad'})",
              len([l for l in lay if l["shown"]]) == want and all(l["off"] <= 1.5 for l in lay if l["shown"]), json.dumps(lay))
        grained = canvas_spread(pg, e["canvas"])
        check(f"{name}: the canvas shows the grain, where Plain was flat", plain_canvas < 0.6 and grained > 2.5, "%.2f -> %.2f" % (plain_canvas, grained))
        if name == "Flip":
            own = pg.evaluate(SPREAD_JS, ["#pad", BARE])
            check("Flip: its pad paints the grain in its own pixels (pages, tiles and files are made from them)", own and own > 2, "%.2f" % (own or 0))
        if name == "Pad":
            check("Pad: the frame's edge is drawn over the paper (its one line, on the shadow)",
                  any(l["over"] and l["outline"].startswith("solid") for l in lay), json.dumps(lay))

        print(f"\nKEPT WITH THE DRAWING — {name}")
        stroke(pg, e["canvas"])
        out = pg.evaluate("(n) => { const p = n === 'Pad' ? serializeSkribl() : buildSharePayload(); return { f0: p.frames[0].background, n: p.frames.length }; }", name)
        check(f"{name}: what it posts keeps the paper beside the colour",
              out["f0"] and out["f0"].get("grain") == "cold" and isinstance(out["f0"].get("color"), str), json.dumps(out))
        pg.wait_for_timeout(1600)   # the autosave
        pg.reload(wait_until="load"); pg.wait_for_timeout(1800)
        back = pg.evaluate("() => ({ grain: bgGrain, on: [...document.querySelectorAll('#grainSeg [data-grain].active')].map(b => b.dataset.grain) })")
        lay = pg.evaluate(LAYERS, e["canvas"])
        check(f"{name}: a reload brings it back on its paper, and the row says so",
              back == {"grain": "cold", "on": ["cold"]} and any(l["shown"] for l in lay), json.dumps(back))

        # New Skribl: Plain; its Undo brings the paper back.
        if name == "Pad" and pg.evaluate("() => recording"):
            pg.click("#recordBtn"); pg.wait_for_timeout(500)   # the take is done: New Skribl may start
        pg.click(e["menu"]); pg.wait_for_timeout(350)
        pg.click("#menuNewTile"); pg.wait_for_timeout(350)
        pg.click(e["start"]); pg.wait_for_timeout(700)
        new = pg.evaluate("() => ({ grain: bgGrain, on: [...document.querySelectorAll('#grainSeg [data-grain].active')].map(b => b.dataset.grain), shown: [...document.querySelectorAll('.grain-layer')].some(e => getComputedStyle(e).display !== 'none') })")
        check(f"{name}: New Skribl starts on Plain", new == {"grain": "", "on": [""], "shown": False}, json.dumps(new))
        at = pg.evaluate("""(s) => { const a = document.querySelector(s + ' .toast-action'); if (!a) return null;
          const r = a.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }""", e["say"])
        if at:
            pg.mouse.click(at["x"], at["y"]); pg.wait_for_timeout(700)
        undone = pg.evaluate("() => ({ grain: bgGrain, on: [...document.querySelectorAll('#grainSeg [data-grain].active')].map(b => b.dataset.grain) })")
        check(f"{name}: ...and its Undo brings the paper back with the drawing", bool(at) and undone == {"grain": "cold", "on": ["cold"]}, json.dumps(undone))

        # Plain writes what it always wrote.
        drawer(pg, "background"); pick(pg, "")
        plain = pg.evaluate("(n) => { const p = n === 'Pad' ? serializeSkribl() : buildSharePayload(); return p.frames[0].background; }", name)
        check(f"{name}: on Plain the drawing keeps its colour alone, as it always did", plain and list(plain.keys()) == ["color"], json.dumps(plain))
        check(f"{name}: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

    # THE ROW'S WORDS READ CLEARLY, light and dark, as the mock measured them
    # (7.4:1 or more in light, 8.4:1 in dark): the spec in the drawer's small
    # violet words, the line under it in its secondary ink, read against what
    # is painted behind them. The contrast census never opens Background.
    if part("Pad"):
        print("\nTHE ROW'S WORDS — light and dark")
        for theme in ("light", "dark"):
            ctx, pg, errs = open_editor(b, "Pad", theme=theme)
            drawer(pg, "background"); pick(pg, "cold")
            got = {k: painted_contrast(pg, s) for k, s in (("spec", "#grainSpec"), ("words", "#grainSay"), ("pens", "#grainPens"))}
            on = pg.evaluate("() => document.documentElement.getAttribute('data-theme')")
            check(f"Pad, {theme}: the paper's spec, its words and its pens' line read at 7:1 or more, as painted",
                  on == theme and all(v >= 7 for v in got.values()), f"{on}: {got}")
            ctx.close()

    print("\nDARK — black watercolour paper")
    ctx, pg, errs = open_editor(b, "Pad") if part("dark") else (None, None, None)
    if ctx:
        drawer(pg, "background")
        pg.tap('#bgGroup .bg-swatch[data-bg="#0d0f14"]'); pg.wait_for_timeout(300)
        flat = canvas_spread(pg, "#canvas")
        drawer(pg, "background"); pick(pg, "cold")
        dark = canvas_spread(pg, "#canvas")
        check("Pad: on Dark, Cold press shows its grain (black watercolour paper)", flat < 0.6 and dark > 1.5, "%.2f -> %.2f" % (flat, dark))
        ctx.close()

    if part("players"):
        print("\nTHE PICTURE A POST RESTS ON, AND THE LINK PAGE")
        for gid in ("cold", ""):
            ctx, pg, errs = open_editor(b, "Pad")
            drawer(pg, "background")
            pg.tap('#bgGroup .bg-swatch[data-bg="#f6f2ea"]'); pg.wait_for_timeout(250)
            if gid:
                pick(pg, gid)
            close_drawer(pg)
            stroke(pg, "#canvas")
            pg.click("#recordBtn"); pg.wait_for_timeout(700)
            pg.click("#postBtn"); pg.wait_for_timeout(600)
            pg.fill("#postTitleInput", "On " + (gid or "plain"))
            pg.evaluate("() => { const c = document.getElementById('postPublicInput'); if (c && !c.checked) c.click(); }")
            pg.click("#postSubmitBtn")
            pg.wait_for_selector("#postWatchBtn", state="visible", timeout=30000)
            pg.wait_for_timeout(500)
            posted[gid or "plain"] = pg.evaluate("() => JSON.parse(localStorage.getItem('skribl_posted_v1') || '[]')[0].id")
            ctx.close()
        import urllib.request
        from PIL import Image

        # Taken where no line is: the sharp picture is the drawing's own box, and
        # the strokes run along its top quarter. BOTH LAYERS, told apart: on a
        # light paper the grain under the ink is what lights the tooth's hills
        # above the paper's own colour, and the shadow over it is what darkens
        # its valleys below it (the grain's own valleys are the colour itself,
        # made so the shadow lands on it right). Either alone still has a grain
        # to see, so a spread alone could not tell one missing.
        def rest_box(k):
            png = urllib.request.urlopen(f"{BASE}/s/{posted[k]}/poster?w=l").read()
            im = Image.open(io.BytesIO(png)).convert("L")
            w, h = im.size
            box = (int(w * 0.2), int(h * 0.78), int(w * 0.8), int(h * 0.88))
            px = sorted(im.crop(box).getdata())
            return {"spread": round(spread(png, box), 2), "hills": px[int(len(px) * 0.99)], "valleys": px[int(len(px) * 0.01)]}
        rb = {k: rest_box(k) for k in posted}
        paper_l = round(0.299 * 0xf6 + 0.587 * 0xf2 + 0.114 * 0xea)   # Paper, #f6f2ea, as a picture's lightness
        check("the picture a post on a paper rests on carries its grain; a Plain one's is flat",
              rb["plain"]["spread"] < 0.8 and rb["cold"]["spread"] > 2.0, json.dumps(rb))
        check("...both of its layers: hills lit above the paper's colour (the grain under the ink) "
              "and valleys shaded below it (the shadow over it)",
              rb["cold"]["hills"] >= paper_l + 4 and rb["cold"]["valleys"] <= paper_l - 4,
              f"paper {paper_l}: " + json.dumps(rb["cold"]))

        for k in ("cold", "plain"):
            ctx = b.new_context(**PHONE)
            lp = ctx.new_page()
            got = []
            lp.on("request", lambda r: got.append(r.url) if "grain.js" in r.url else None)
            errs = []
            lp.on("pageerror", lambda x: errs.append(str(x)))
            lp.goto(f"{BASE}/s/{posted[k]}", wait_until="load"); lp.wait_for_timeout(3000)
            lay = lp.evaluate(LAYERS, "#canvas")
            if k == "cold":
                check("link page: a drawing on a paper fetches the grain, once", len(got) == 1, str(got))
                check("link page: its paper lies on the canvas's box, under it and over it",
                      len([l for l in lay if l["shown"]]) == 2 and all(l["off"] <= 1.5 for l in lay), json.dumps(lay))
                check("link page: the frame's edge is drawn over the paper", any(l["over"] and l["outline"].startswith("solid") for l in lay), json.dumps(lay))
                r = lp.evaluate("() => { const q = document.getElementById('canvas').getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }")
                png = lp.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3]})
                W, H = Image.open(io.BytesIO(png)).size
                mid = spread(png, (int(W * 0.3), int(H * 0.78), int(W * 0.7), int(H * 0.88)))
                edge = spread(png, (int(W * 0.03), int(H * 0.78), int(W * 0.12), int(H * 0.88)))
                check("link page: the paper is even, its edge as its middle (no vignette in its valleys)",
                      mid > 2 and edge / mid < 1.6, "edge %.2f, middle %.2f" % (edge, mid))
            else:
                check("link page: a Plain drawing fetches nothing and lays nothing", not got and not lay, f"{got} {lay}")
            check(f"link page ({k}): no errors", not errs, "; ".join(errs[:3]))
            ctx.close()

        print("\nTHE FEED'S PLAYER")
        ctx = b.new_context(**PHONE)
        fp = ctx.new_page()
        got = []
        fp.on("request", lambda r: got.append(r.url) if "grain.js" in r.url else None)
        errs = []
        fp.on("pageerror", lambda x: errs.append(str(x)))
        fp.goto(f"{BASE}/feed", wait_until="load"); fp.wait_for_timeout(2500)

        def play(pid):
            box = fp.locator(f'.skribl-inline[data-skribl-id="{pid}"]')
            box.scroll_into_view_if_needed(); fp.wait_for_timeout(500)
            r = box.bounding_box()
            rest = fp.screenshot(clip=r)
            fp.mouse.click(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2); fp.wait_for_timeout(4500)
            return box, r, rest

        box, r, _ = play(posted["plain"])
        check("feed: a Plain post plays without fetching the grain", not got, str(got))
        box, r, rest = play(posted["cold"])
        check("feed: a post on a paper fetches it, once", len(got) == 1, str(got))
        geo = fp.evaluate("""(pid) => { const el = document.querySelector('.skribl-inline[data-skribl-id="' + pid + '"]');
          const c = el.querySelector('canvas.skribl-inline-canvas:not(.grain-layer)'), o = el.querySelector('.grain-over');
          if (!c || !o) return null; const a = c.getBoundingClientRect(), q = o.getBoundingClientRect();
          return { off: Math.max(Math.abs(a.left - q.left), Math.abs(a.top - q.top), Math.abs(a.width - q.width), Math.abs(a.height - q.height)), shown: getComputedStyle(o).display !== 'none' }; }""", posted["cold"])
        check("feed: its shadow lies on the canvas's own box", geo and geo["shown"] and geo["off"] <= 1, json.dumps(geo))
        live = fp.evaluate("""([pid, f]) => { const el = document.querySelector('.skribl-inline[data-skribl-id="' + pid + '"]');
          return (""" + SPREAD_JS + """)([el.querySelector('canvas.skribl-inline-canvas:not(.grain-layer)'), f]); }""", [posted["cold"], BARE])
        check("feed: the live canvas paints the paper's grain under the ink", live and live > 2, "%.2f" % (live or 0))
        plain_live = fp.evaluate("""([pid, f]) => { const el = document.querySelector('.skribl-inline[data-skribl-id="' + pid + '"]');
          return (""" + SPREAD_JS + """)([el.querySelector('canvas.skribl-inline-canvas'), f]); }""", [posted["plain"], BARE])
        check("feed: ...and a Plain post's stays flat", plain_live is not None and plain_live < 0.6, str(plain_live))
        check("feed: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
