"""The flourish, the mark under a word: THE TONGUE, a brush stroke drawn in the Pad (the owner's pick, Dec 23:
"Change the flourish.  It exists several places.  It looks fake/inauthentic", then, of brush underlines, "I like it
kinda looking like a tongue", then "A" to the mock, https://claude.ai/artifact/9cJwkUwAvv8itrzdj1TMgr).

WHAT IT WAS: the owner's flourish of Nov 29, traced through nineteen points of a picture and drawn by this tool as
one smooth line of even width whose two ends lifted alike ("too perfect", the owner, Dec 11).

WHAT IT IS: two strokes drawn once through the real Pad with a pen's input, a pen that lands light, leans in all the
way along and lifts off full, so the line is thin where it starts and ends in a round tip. They are kept as the Pad
recorded them (harness/tools/flourish_pad.json: each point's place, its time, and the width the Pad gave it from the
pen's pressure), and this tool turns them into the mark, changing nothing:

  * ITS SHAPE IS THE PAD'S OWN INK. The Pad paints a line as round-ended pieces, each from one point to the next at
    the later point's width (app.js drawLine). The mark's outline is that same ink: at each point as wide as the
    wider of the two pieces that meet there, round at both ends. verify_social 4 lays the two over each other.
  * IT DRAWS ITSELF AS IT WAS DRAWN. Its centre line is one path one unit long, which social.css draws as the pen
    moves (FLOURISH), clipped to the outline; the pace is the recording's own (how far along the line the pen was at
    each moment), said as the easing nearest to it.

Two sizes, each its own stroke (a short one made short, so its line is heavy enough to read small):
  'hand'  under the welcome's "draw themselves": as wide as the phrase and 3% over, in the room the old one had.
  'tab'   under a profile's chosen tab, in its 50 by 14 (one on a page; tabs.js drops the clip from the copy that
          fades).

    python3 harness/tools/make_flourish.py            # writes social/templates/social/_flourish.html
    python3 harness/tools/make_flourish.py --check    # exits 1 if the partial is not what this would write
    python3 harness/tools/make_flourish.py --facts    # what the stylesheet and the suites hold it to, as JSON
    python3 harness/tools/make_flourish.py --draw BASE  # draw the two strokes again through the Pad at BASE (a local
                                                        # server) and say what the Pad recorded; with --save, keep
                                                        # it as the recording (then run this again to write the mark)

HOW THE TWO WERE DRAWN (--draw does it again; no two drawings are alike to the point, so the recording kept is the
one of Dec 23): harness/tools/artdraw.py's pen through the Pad on its 4:3 canvas (816 by 612), pressure on, one
stroke through the seven places below, the pen leaning in from a twentieth of its weight to all of it and lifted
without easing off (so its tip is as round and full as the pen), at a quick hand's pace; the headline's with a
20-wide pen across 602 of the canvas, the tab's the same gesture a third as long with a 12-wide pen.

A STROKE OF THE OWNER'S OWN takes the place of either by its points: a .skribl saved from the Pad's menu holds the
same four numbers a point (x, y, t, size); put them in flourish_pad.json under 'hand' or 'tab' with the length of
the words it was drawn for ('span', in the canvas's units), and run this again.
"""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "social" / "templates" / "social" / "_flourish.html"
DATA = pathlib.Path(__file__).resolve().parent / "flourish_pad.json"

#: The headline's phrase at the size the mark is drawn for (CSS px), and how much of it the stroke's span covers.
PHRASE, OVER = 250.0, 1.03
#: The room under the headline (CSS px at that size): the old flourish's own, so nothing under it moves.
HAND_ROOM = 36.0
#: A tab's mark: its box, the stroke's span in it, and how far its foot stands off the box's.
TAB_W, TAB_H, TAB_SPAN, TAB_FOOT = 50.0, 14.0, 46.0, 2.3
CAP = 8          # pieces in each round end


def recording(name):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    return data[name]["points"], float(data[name]["span"])


def ink(points):
    """The stroke as the Pad paints it: [(x, y, half-width)] along its centre, the half-width at each point the wider
    of the two round-ended pieces that meet there."""
    n = len(points)
    return [(p[0], p[1], max(p[3], points[min(n - 1, i + 1)][3]) / 2.0) for i, p in enumerate(points)]


def lay(points, span, size):
    """The stroke in the mark's own box: (box W, box H, centre line, outline), in CSS px at the size it is drawn for."""
    k = (PHRASE * OVER / span) if size == "hand" else (TAB_SPAN / span)
    line = ink(points)
    x0 = min(x - h for x, y, h in line); x1 = max(x + h for x, y, h in line)
    y0 = min(y - h for x, y, h in line); y1 = max(y + h for x, y, h in line)
    if size == "hand":
        W, H = round((x1 - x0) * k, 1), HAND_ROOM
        ox, oy = -x0 * k, -y0 * k
    else:
        W, H = TAB_W, TAB_H
        ox = (W - (x1 - x0) * k) / 2 - x0 * k
        oy = (H - TAB_FOOT) - y1 * k
    c = [(x * k + ox, y * k + oy, h * k) for x, y, h in line]
    left, right, turn = [], [], []
    for i, (x, y, h) in enumerate(c):
        # The line's direction here, from points far enough apart to say one: where the pen lands its first
        # points are nearly on top of each other, and a side taken from two of them would point anywhere.
        ia, ib = i, i
        while ia > 0 and math.hypot(c[ia][0] - x, c[ia][1] - y) < max(0.6, h):
            ia -= 1
        while ib < len(c) - 1 and math.hypot(c[ib][0] - x, c[ib][1] - y) < max(0.6, h):
            ib += 1
        a, b = c[ia], c[ib]
        th = math.atan2(b[1] - a[1], b[0] - a[0])
        turn.append(th)
        # one side a quarter turn from the line's direction, the other a quarter turn the other way
        left.append((x + h * math.cos(th + math.pi / 2), y + h * math.sin(th + math.pi / 2)))
        right.append((x - h * math.cos(th + math.pi / 2), y - h * math.sin(th + math.pi / 2)))

    def cap(at, th, forward):
        """A round end: the half turn from one side to the other, round the far side of `at` (ahead of the line
        at its tip, behind it where it starts)."""
        x, y, h = at
        a0 = th + math.pi / 2 if forward else th - math.pi / 2
        return [(x + h * math.cos(a0 - math.pi * j / CAP), y + h * math.sin(a0 - math.pi * j / CAP)) for j in range(1, CAP)]

    # down one side, round the tip, back up the other, round the start
    ring = left + cap(c[-1], turn[-1], True) + right[::-1] + cap(c[0], turn[0], False)
    f = lambda q: f"{q[0]:.1f} {q[1]:.1f}"
    return W, H, "M" + "L".join(f(q[:2]) for q in c), "M" + "L".join(map(f, ring)) + "Z", c, (k, ox, oy)


def pace(points):
    """How far along its line the pen was at each moment: [(time 0..1, length 0..1)], and the stroke's ms."""
    L = [0.0]
    for a, b in zip(points, points[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    T = float(points[-1][2] - points[0][2]) or 1.0
    return [((p[2] - points[0][2]) / T, L[i] / L[-1]) for i, p in enumerate(points)], int(round(T))


def easing(samples):
    """The cubic-bezier nearest the recorded pace (to the hundredth), and how far it strays at most."""
    def bez(x1, y1, x2, y2, x):
        lo, hi = 0.0, 1.0
        for _ in range(28):
            t = (lo + hi) / 2
            bx = 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3
            if bx < x:
                lo = t
            else:
                hi = t
        t = (lo + hi) / 2
        return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3
    best = None
    grid = [i / 20 for i in range(0, 21)]
    for x1 in grid:
        for x2 in grid:
            for y1 in grid:
                for y2 in grid:
                    err = max(abs(bez(x1, y1, x2, y2, x) - y) for x, y in samples[::3])
                    if best is None or err < best[0]:
                        best = (err, (x1, y1, x2, y2))
    return best[1], round(best[0], 3)


def facts():
    out = {}
    for size, cut in (("tab", "flourish-cut-tab"), ("hand", "flourish-cut-hand")):
        points, span = recording(size)
        W, H, line, outline, c, (k, ox, oy) = lay(points, span, size)
        samples, ms = pace(points)
        (x1, y1, x2, y2), off = easing(samples)
        out[size] = {"box": [W, H], "ink": [round(min(x - h for x, y, h in c), 1), round(min(y - h for x, y, h in c), 1),
                                            round(max(x + h for x, y, h in c), 1), round(max(y + h for x, y, h in c), 1)],
                     "thin": round(2 * min(h for x, y, h in c), 1), "wide": round(2 * max(h for x, y, h in c), 1),
                     "ms": ms, "easing": f"cubic-bezier({x1:g}, {y1:g}, {x2:g}, {y2:g})", "easing_off": off,
                     "of_phrase": round(W / PHRASE, 3) if size == "hand" else None, "points": len(points),
                     # a place in the mark's box is (x * k + ox, y * k + oy) for a place (x, y) on the Pad's canvas
                     "on_canvas": [k, ox, oy]}
    return out


def render():
    parts = ["{#- GENERATED by harness/tools/make_flourish.py: do not edit; run it again.",
             "    THE FLOURISH, the mark under a word: THE TONGUE (the owner's pick, Dec 23: \"A\"), a brush stroke drawn",
             "    once through the real Pad and kept as the Pad recorded it (harness/tools/flourish_pad.json): thin",
             "    where the pen lands, leaning in all the way to a full round tip. Its outline is the Pad's own ink;",
             "    its centre line is one path one unit long, which social.css draws as the pen moved (FLOURISH),",
             "    clipped to that outline. Two strokes, each its own: 'tab' under a profile's chosen tab (one on a",
             "    page; tabs.js drops the clip from the copy that fades), 'hand' under the welcome's \"draw",
             "    themselves\". -#}",
             "{% macro flourish(size) -%}"]
    for i, (name, cut) in enumerate((("tab", "flourish-cut-tab"), ("hand", "flourish-cut-hand"))):
        points, span = recording(name)
        W, H, line, outline, _, _ = lay(points, span, name)
        parts.append(("{%- if" if i == 0 else "{%- elif") + f" size == '{name}' %}}"
                     f'<svg class="flourish is-{name}" viewBox="0 0 {W:g} {H:g}" aria-hidden="true" focusable="false">'
                     f'<defs><clipPath id="{cut}"><path d="{outline}"/></clipPath></defs>'
                     f'<path class="flourish-pen" pathLength="1" clip-path="url(#{cut})" d="{line}"/></svg>')
    parts.append("{%- endif %}")
    parts.append("{%- endmacro %}")
    return "\n".join(parts) + "\n"


#: The tongue's gesture on the Pad's 4:3 canvas, and how the pen leans in along it (artdraw's `weight`).
GESTURE = [(104, 318), (200, 314), (340, 309), (480, 304), (600, 298), (676, 291), (714, 282)]
LEAN = [(0, 0.05), (0.12, 0.2), (0.45, 0.55), (0.78, 0.9), (1, 1.0)]
MIDDLE = (408.0, 300.0)


def draw(base, save=False):
    """Draw the two strokes again through the real Pad at `base`, with a real pen's input, and say (or keep) what
    the Pad recorded."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import artdraw
    from playwright.sync_api import sync_playwright
    data = json.loads(DATA.read_text(encoding="utf-8"))
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, k, pen in (("hand", 1.0, 20.0), ("tab", 0.33, 12.0)):
            ctx = b.new_context(viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            pg.goto(base.rstrip("/") + "/skribl-pad", wait_until="load")
            pg.wait_for_function("() => typeof setTool === 'function' && !!window.SkriblCanvasSizes", timeout=20000)
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { if (window.SkriblHints) window.SkriblHints.hide();
                const t = window.SkriblCanvasSizes, id = t.SIZES.find(s => s.label === '4:3').id;
                const b = document.querySelector(`#canvasSeg button[data-size='${id}']`); if (b) b.click(); }""")
            pg.wait_for_timeout(500)
            pg.evaluate("() => { setTool('pen'); if (window.SkriblPressure) SkriblPressure.setEnabled(true); }")
            pts = [(MIDDLE[0] + (x - MIDDLE[0]) * k, MIDDLE[1] + (y - MIDDLE[1]) * (k ** 0.85)) for x, y in GESTURE]
            artdraw.draw(pg, [artdraw.Stroke(pts, "form", "#000000", size=pen, peak=1.0, pace=1.7, taper=(0.03, 0.0), weight=LEAN)], seed=1)
            pg.wait_for_timeout(500)
            canvas = pg.evaluate("() => { const s = getCanvasLogicalSize(); return [s.width, s.height]; }")
            rec = pg.evaluate("() => strokes.map(q => [q.x, q.y, q.t, q.size])")
            ctx.close()
            if [round(v) for v in canvas] != data["canvas"] or len(rec) < 8:     # a screen's own fraction of a unit aside
                sys.exit(f"the Pad's canvas was {canvas} and it kept {len(rec)} points: nothing is kept of this drawing")
            t0 = rec[0][2]
            points = [[round(x, 2), round(y, 2), int(round(t - t0)), round(s, 2)] for x, y, t, s in rec]
            data[name] = {"span": data[name]["span"], "points": points}
            print(f"{name}: {len(points)} points in {points[-1][2]} ms, {min(q[3] for q in points)} to {max(q[3] for q in points)} wide")
        b.close()
    if save:
        text = json.dumps(data, separators=(",", ":"))
        for key in ('"canvas"', '"hand"', '"tab"'):
            text = text.replace(key, "\n" + key)
        DATA.write_text(text + "\n", encoding="utf-8")
        print(f"kept in {DATA.relative_to(ROOT)}: run this tool again to write the mark from it")


if __name__ == "__main__":
    if "--draw" in sys.argv:
        draw(sys.argv[sys.argv.index("--draw") + 1], save="--save" in sys.argv)
        sys.exit(0)
    if "--facts" in sys.argv:
        print(json.dumps(facts(), indent=1))
        sys.exit(0)
    text = render()
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("the flourish is current" if same else "the flourish is not what make_flourish.py writes")
        sys.exit(0 if same else 1)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text)} bytes)")
