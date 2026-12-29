"""A MAKER'S NAME, as it stands in the corner of a drawing that has words (FUTURE.md 6az; the signature, the owner's pick of twenty-one ways,
Dec 28): signed once with their finger, violet, the pen's stroke under it; and, for somebody who has not signed yet, their first name in the
Skribl hand, the owner's own letters, which everybody has in Text.

A name here is LINES, never letters: [[(x, y, w), ...], ...] in units a capital is CAP of, y down from the baseline. mark() makes of them what a
page draws (skribl_inline's `signed`): a few SVG paths, there from the first paint, that can write themselves.
"""
import functools
import json
import math
import os
import pathlib

CAP = 73.44
_LETTERS = pathlib.Path(__file__).resolve().parents[1] / "skribl" / "static" / "fonts"
#: The stroke under a name, AS THE REAL PAD RECORDED ONE (Dec 28; a mark is a real stroke, never a tracing): from its left end, y from the
#: baseline, and how wide.
_UNDER = ((0.0, 31.5, 4.4), (1.3, 31.1, 4.7), (2.3, 31.1, 5.2), (3.5, 31.0, 5.5), (5.1, 31, 5.6), (8.4, 30.9, 5.9), (16.5, 30.7, 6.3), (35.1, 30.1, 6.7), (57.8, 29.5, 7.1), (80.7, 28.9, 7.5), (103.2, 28.1, 7.7), (124.8, 27.3, 7.8), (145.2, 26.2, 8.0), (164.6, 25.1, 8.2), (183.2, 23.7, 8.7), (199.4, 22.4, 9.2), (213.2, 20.9, 9.7), (223.4, 19.6, 10.1), (228.8, 18.6, 10.4), (232.2, 17.9, 10.4), (234.6, 17.1, 10.4), (236.6, 16.5, 10.6), (238.3, 15.9, 10.7), (239.9, 15.4, 10.8), (241.9, 14.6, 10.8))
#: As wide as a name may be, in the same units: a longer one is smaller.
WIDEST = 330


@functools.lru_cache(maxsize=4)
def _hand(name):
    """A lettering of Text's (lib/textwrite.js decode): {letter: (lines, how far to the next)}, in capitals, y up."""
    doc = json.loads((_LETTERS / f"text-{name}.json").read_text())
    unit, per, out = doc.get("u", 1000), (3 if doc["kind"] == "hand" else 2), {}
    for key, raw in doc["g"].items():
        adv, lines = (raw[0] / unit, raw[1:]) if per == 2 else (None, raw)
        made = []
        for flat in lines:
            at, row = [0] * per, []
            for i in range(0, len(flat) - per + 1, per):
                at = [a + b for a, b in zip(at, flat[i:i + per])]
                row.append((at[0] / unit, at[1] / unit))
            if row:
                made.append(row)
        out[key] = (made, adv)
    return out


def _laid(text, name):
    """`text` in a lettering, its letters set as Text sets them (layoutLine): lines in capitals, and how wide."""
    font, spare, x, out, seen = _hand(name), _hand("print"), 0.0, [], {}
    for ch in text:
        if ch == " ":
            x += 0.36
            continue
        n = seen[ch] = seen.get(ch, 0) + 1
        lines, adv = font.get(ch + "2") if n % 2 == 0 and ch + "2" in font else font.get(ch, (None, None))
        if lines is None:
            lines, adv = spare.get(ch, (None, None))
            adv = None
        if not lines:
            continue
        if adv is None:
            lo, hi = min(p[0] for r in lines for p in r), max(p[0] for r in lines for p in r)
            x += 0.09
            out += [[(p[0] - lo + x, p[1]) for p in r] for r in lines]
            x += hi - lo + 0.09
        else:
            out += [[(p[0] + x, p[1]) for p in r] for r in lines]
            x += adv
    return out, x


def lettered(first):
    """A first name nobody has signed, in the Skribl hand; None where no letter of it is one we have (it is said in the phone's own face then)."""
    lines, _ = _laid(first, "skribl")
    return [[(x * CAP, -y * CAP, 6.6) for x, y in r] for r in lines] or None


def _fewer(row, off=0.55):
    """The same line in as few points as say it."""
    if len(row) < 3:
        return row
    (x0, y0, w0), (x1, y1, w1) = row[0], row[-1]
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy) or 1
    far, at = max((abs((p[0] - x0) * dy - (p[1] - y0) * dx) / d if d > 1 else math.hypot(p[0] - x0, p[1] - y0), i) for i, p in enumerate(row[1:-1], 1))
    wide = max(abs(p[2] - (w0 + w1) / 2) for p in row)
    if far <= off and wide <= 1.1:
        return [row[0], row[-1]]
    if far <= off:
        at = max(1, min(len(row) - 2, len(row) // 2))
    return _fewer(row[:at + 1], off)[:-1] + _fewer(row[at:], off)


def _num(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def mark(lines, slant=-0.1, own=True):
    """What a page draws of a name: {"d": [[path, how wide a pen], ...], "box": the viewBox, "wide", "high", "base"}; the last path but none is
    the stroke under it. A little aslant, as a name is."""
    lo, hi = min(p[0] - p[2] / 2 for r in lines for p in r), max(p[0] + p[2] / 2 for r in lines for p in r)
    k = min(1.0, WIDEST / (hi - lo))
    lines = [[((x - lo) * k, y * k, w * (k + 1) / 2) for x, y, w in r] for r in lines]
    wide = (hi - lo) * k
    low = max((p[1] for r in lines for p in r), default=0)
    drop = max(0.0, min(18.0, low - 14))      # (under a tail, a little lower)
    under = [(x * wide / _UNDER[-1][0], y + drop, w) for x, y, w in _UNDER]
    cos, sin, mid = math.cos(slant), math.sin(slant), wide / 2
    turned = [[((x - mid) * cos - y * sin, (x - mid) * sin + y * cos, w) for x, y, w in r] for r in lines + [under]]
    xs = [p[0] + s * p[2] / 2 for r in turned for p in r for s in (-1, 1)]
    ys = [p[1] + s * p[2] / 2 for r in turned for p in r for s in (-1, 1)]
    x0, y0 = min(xs) - 1, min(ys) - 1
    out = []
    for r in turned:
        r = _fewer([(x - x0, y - y0, w) for x, y, w in r]) if len(r) > 1 else [(r[0][0] - x0, r[0][1] - y0, r[0][2] * 1.3)] * 2
        run, wide_ = [r[0]], r[0][2]
        for a, b in zip(r, r[1:]):
            w = (a[2] + b[2]) / 2
            if abs(w - wide_) > 1.1 and len(run) > 1:
                out.append([_path(run), round(wide_, 1)])
                run, wide_ = [a], w
            elif len(run) == 1:
                wide_ = w
            run.append(b)
        out.append([_path(run), round(wide_, 1)])
    return {"d": out, "box": f"0 0 {_num(max(xs) + 1 - x0)} {_num(max(ys) + 1 - y0)}", "wide": round(max(xs) + 1 - x0, 1), "high": round(max(ys) + 1 - y0, 1), "own": own}


def _path(run):
    x, y = run[0][0], run[0][1]
    d = [f"M{_num(x)} {_num(y)}l"]
    px, py = round(x, 1), round(y, 1)
    for q in run[1:]:
        dx, dy = round(q[0] - px, 1), round(q[1] - py, 1)
        if not dx and not dy:
            dx = 0.1
        d.append(f"{_num(dx)} {_num(dy)} ")
        px, py = px + dx, py + dy
    return "".join(d).rstrip()


@functools.lru_cache(maxsize=512)
def _lettered_mark(first):
    lines = lettered(first)
    return mark(lines, slant=-0.06, own=False) if lines else None


def signature_of(who, mine=False):
    """The name somebody's drawings wear, as it is NOW: the one they signed, or their first name in the Skribl hand until they do."""
    from .models import first_name
    first = first_name(getattr(who, "display_name", "") or "") or "?"
    signed = _signed().get(getattr(who, "handle", None) or "")
    made = _own_mark(json.dumps(signed)) if signed else _lettered_mark(first)
    return dict(made, say=first, at=None, mine=bool(mine)) if made else None


@functools.lru_cache(maxsize=512)
def _own_mark(lines):
    return mark([[tuple(p) for p in r] for r in json.loads(lines)], slant=0)


@functools.lru_cache(maxsize=1)
def _signed():
    path = os.environ.get("BLOOBY_SIGNS")
    return json.loads(pathlib.Path(path).read_text()) if path else {}


def signed_link(skribl_id):
    """The name on a drawing's own link page: whoever posted it."""
    import sqlalchemy as sa
    from .models import Person, Post
    from .security import site
    who = site().session().execute(sa.select(Person).join(Post, Post.person_id == Person.id).where(Post.skribl_id == skribl_id).limit(1)).scalar()
    return signature_of(who) if who is not None else None
