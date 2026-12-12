"""THE NIB, AS AN SVG, FROM THE PAD'S OWN (the owner, Dec 12: "Yes, the nib with
the words beside"). The Pad's pen button paints a fountain-pen nib on a canvas
(skribl/static/lib/penswoosh.js, THE NIB): its body and collar as two paths, the
nib turned 45 degrees so the tip points down-left, the tip dipped in the ink
(the body clipped to below y 9.6), a slit up the middle, the breather hole, and
the line it has just drawn trailing off the tip. The site's Draw, a comment's
Draw and the editors' switch show that same nib as an SVG
(skribl/templates/skribl/_skribl_nib.html). This works the pen button's
numbers through once, the 45 degree turn baked into the coordinates (no
transform, so every reader of an icon reads it as drawn) and the dipped tip
cut where the clip cut it (no clipPath, so no id to share between copies), and
verify_icons THE NIB holds the partial to it.

  python3 harness/tools/nibgeom.py      prints the drawing's parts, to paste

Every number here comes from penswoosh.js, read off the file, so a change to
the pen button's nib is a red in verify_icons until the partial follows it.
"""
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SWOOSH = os.path.join(ROOT, "skribl/static/lib/penswoosh.js")
NIB_PARTIAL = os.path.join(ROOT, "skribl/templates/skribl/_skribl_nib.html")
R2 = math.sqrt(2.0)


def swoosh():
    """The pen button's nib, read off penswoosh.js: its body, collar, tip, the
    dip's top, the slit's start and width, the hole, the line's curve."""
    src = open(SWOOSH, encoding="utf-8").read()
    one = lambda pat: re.search(pat, src).group(1)
    nums = lambda s: [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", s)]
    # tx - 6, ty + 3, tx - 10, ty - 3, tx - 17, ty: each an offset from the tip.
    def off(term):
        m = re.fullmatch(r"\s*t[xy]\s*(?:([+-])\s*([\d.]+))?\s*", term)
        return 0.0 if not m.group(1) else (float(m.group(2)) if m.group(1) == "+" else -float(m.group(2)))
    line = [off(t) for t in one(r"x\.bezierCurveTo\(([^)]*)\)").split(",")]
    return {
        "body": one(r"var NIB = '([^']+)'"),
        "collar": one(r"var COLLAR = '([^']+)'"),
        "tip": float(one(r"var TIP = ([\d.]+);")),
        "dip": nums(one(r"x\.fillRect\(([^)]*)\)"))[1],       # fillRect(-7, 9.6, 14, 6): the ink from y 9.6 down
        "slit": (nums(one(r"x\.moveTo\(0, ([\d.]+)\); x\.lineTo\(0, TIP"))[0],
                 float(one(r"x\.lineWidth = ([\d.]+); x\.lineCap = 'butt'"))),
        "hole": nums(one(r"x\.arc\(([^)]*), 0, Math\.PI \* 2\)")),   # 0, 1.6, 1.75
        "line": [(line[0], line[1]), (line[2], line[3]), (line[4], line[5])],
    }


def parse(d):
    """An absolute path of M, L, C and Z, as [(cmd, [points])]."""
    out = []
    for cmd, args in re.findall(r"([MLCZ])([^MLCZ]*)", d):
        v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", args)]
        out.append((cmd, [(v[i], v[i + 1]) for i in range(0, len(v), 2)]))
    return out


def turn(p):
    """45 degrees, as the pen button turns its nib (canvas rotate(PI/4): y down)."""
    x, y = p
    return ((x - y) / R2, (x + y) / R2)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _split(p0, p1, p2, p3, t):
    """de Casteljau: the cubic cut at t, as its two halves."""
    a, b, c = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    d, e = _lerp(a, b, t), _lerp(b, c, t)
    f = _lerp(d, e, t)
    return (p0, a, d, f), (f, e, c, p3)


def _at_y(p0, p1, p2, p3, y):
    """Where a cubic whose y only rises (or only falls) crosses y."""
    lo, hi = 0.0, 1.0
    up = p3[1] > p0[1]
    for _ in range(60):
        mid = (lo + hi) / 2
        yy = _split(p0, p1, p2, p3, mid)[0][3][1]
        if (yy < y) == up:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pts(seq):
    return " ".join(f"{fmt(x)} {fmt(y)}" for x, y in seq)


def drawing():
    """The nib's parts in its own units, the 45 degree turn baked in, the tip
    at (-TIP/sqrt2, TIP/sqrt2) as on the pen button (its centre at 0, 0)."""
    s = swoosh()
    body = parse(s["body"])
    # The body's two sides, from its widest point down to the tip and back up.
    right = [c for c in body if c[0] == "C"][0][1]
    left = [c for c in body if c[0] == "C"][1][1]
    start = [c for c in body if c[0] == "L"][-1][1][0]           # L 5.3 0.8: where the right side begins
    r = (start,) + tuple(right)                                   # (5.3,0.8) .. (0,14.4)
    l = (r[3],) + tuple(left)                                     # (0,14.4) .. (-5.3,0.8)
    tr = _at_y(*r, s["dip"])
    tl = _at_y(*l, s["dip"])
    r_low = _split(*r, tr)[1]                                     # from the dip's edge to the tip
    l_low = _split(*l, tl)[0]                                     # from the tip to the dip's edge
    dip = [("M", [r_low[0]]), ("C", list(r_low[1:])), ("C", list(l_low[1:])), ("Z", [])]

    def path(cmds):
        return " ".join(c + ((" " + pts([turn(p) for p in ps])) if ps else "") for c, ps in cmds)

    tip = turn((0.0, s["tip"]))
    c1, c2, end = s["line"]                                       # offsets from the tip, as the pen button draws it
    # Drawn toward the tip, so the line grows behind the pen as it draws.
    line = (f"M {fmt(tip[0] + end[0])} {fmt(tip[1] + end[1])} C {fmt(tip[0] + c2[0])} {fmt(tip[1] + c2[1])} "
            f"{fmt(tip[0] + c1[0])} {fmt(tip[1] + c1[1])} {fmt(tip[0])} {fmt(tip[1])}")
    slit = f"M {pts([turn((0.0, s['slit'][0]))])} L {pts([turn((0.0, s['dip']))])}"
    hole = turn((s["hole"][0], s["hole"][1]))
    return {"body": path(body), "collar": path(parse(s["collar"])), "dip": path(dip), "line": line, "line_w": 2,
            "slit": slit, "slit_w": s["slit"][1], "hole": (fmt(hole[0]), fmt(hole[1]), fmt(s["hole"][2])),
            "ride": -end[0], "tip": tip}


def viewbox(d, pad=0.6):
    """The drawing's ink box, its line's round ends included, and a viewBox
    centred on it with `pad` units round."""
    xs, ys = [], []
    for key in ("body", "collar", "dip"):
        for c, ps in parse(d[key]):
            for x, y in ps:
                xs.append(x); ys.append(y)
    lp = parse(d["line"])
    p0 = lp[0][1][0]
    p1, p2, p3 = lp[1][1]
    h = d["line_w"] / 2
    for i in range(41):
        x, y = _split(p0, p1, p2, p3, i / 40)[0][3]
        xs += [x - h, x + h]; ys += [y - h, y + h]
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    return f"{fmt(x0)} {fmt(y0)} {fmt(x1 - x0)} {fmt(y1 - y0)}"


if __name__ == "__main__":
    d = drawing()
    for k in ("body", "collar", "dip", "line", "slit", "hole", "ride"):
        print(f"{k:7} {d[k]}")
    print(f"viewBox {viewbox(d)}")
