"""A MAKER'S NAME, as it stands in the corner of a drawing that has words (FUTURE.md 6az; the signature: the owner's pick of twenty-one ways,
Dec 28, DECISIONS.md, "The owner's answers"). Touched, the drawing's own lines become its words (Skribl's skribl_inline `signed`,
lib/signedname.js). A name is lines, never letters: a first name in the Skribl hand, the owner's own letters, which everybody has in Text.

  * signature_of(who)       what a page draws of it, or None where the person looking has the paper's two tabs
  * signed_link(skribl_id)  the same for the page a drawing's link opens (Skribl's set_signature_resolver; app.py installs it)
  * trying()                WHO HAS NAMES: the site's admin, once they have picked them in Settings (Watching). Everybody else has the two tabs, until
                            the owner has seen the real thing and said so; then this goes, and the tabs with it

THE MAKING OF ONE is all here and asks nothing of anybody: lettered() sets a first name in a hand, and mark() makes of its lines a few SVG paths, a
capital CAP of its units tall, y down from the baseline, with the pen's own stroke under them.
"""
import functools
import json
import math
import pathlib

CAP = 73.44
_LETTERS = pathlib.Path(__file__).resolve().parents[1] / "skribl" / "static" / "fonts"
#: The stroke under a name, AS THE REAL PAD RECORDED ONE (Dec 28; a mark is a real stroke, never a tracing): from its left end, y from the
#: baseline, and how wide.
_UNDER = ((0.0, 31.5, 4.4), (1.3, 31.1, 4.7), (2.3, 31.1, 5.2), (3.5, 31.0, 5.5), (5.1, 31, 5.6), (8.4, 30.9, 5.9), (16.5, 30.7, 6.3), (35.1, 30.1, 6.7), (57.8, 29.5, 7.1), (80.7, 28.9, 7.5), (103.2, 28.1, 7.7), (124.8, 27.3, 7.8), (145.2, 26.2, 8.0), (164.6, 25.1, 8.2), (183.2, 23.7, 8.7), (199.4, 22.4, 9.2), (213.2, 20.9, 9.7), (223.4, 19.6, 10.1), (228.8, 18.6, 10.4), (232.2, 17.9, 10.4), (234.6, 17.1, 10.4), (236.6, 16.5, 10.6), (238.3, 15.9, 10.7), (239.9, 15.4, 10.8), (241.9, 14.6, 10.8))
#: As wide as a name may be, in the same units: a longer one is smaller.
WIDEST = 330


#: The letters a hand makes of its own and an accent, and which (lib/textwrite.js BARE and ACCENT); the rest are Print's.
_OVER = {"á": "a´", "é": "e´", "ó": "o´", "ú": "u´", "ý": "y´", "à": "a`", "è": "e`", "ò": "o`", "ù": "u`", "ä": "a¨", "ë": "e¨", "ö": "o¨",
         "ü": "u¨", "ÿ": "y¨", "ã": "a~", "ñ": "n~", "õ": "o~", "ç": "c¸"}
#: Air either side of a letter, a space, and how thick the pen: in capitals, and in CAP's units.
_SIDE, _SPACE, _PEN = 0.09, 0.36, 6.6


@functools.lru_cache(maxsize=2)
def _hand(name):
    """A lettering of Text's (lib/textwrite.js decode): ({letter: its lines, in capitals, y up}, how tall a small letter is)."""
    doc = json.loads((_LETTERS / f"text-{name}.json").read_text())
    unit, per, out = doc.get("u", 1000), (3 if doc["kind"] == "hand" else 2), {}
    for key, raw in doc["g"].items():
        made = []
        for flat in raw if per == 3 else raw[1:]:
            at, row = [0] * per, []
            for i in range(0, len(flat) - per + 1, per):
                at = [a + b for a, b in zip(at, flat[i:i + per])]
                row.append((at[0] / unit, at[1] / unit))
            if row:
                made.append(row)
        out[key] = made
    return out, doc.get("x", 0) / unit


def _letter(ch, again):
    """One letter's lines: the Skribl hand's own, every other time its second try; an accent over its own letter; Print's; or None."""
    (hand, small), (spare, _) = _hand("skribl"), _hand("print")
    if again and ch + "2" in hand:
        return hand[ch + "2"]
    if ch in hand:
        return hand[ch]
    low = ch.lower()
    if low in _OVER:
        base, over = _OVER[low]
        over_, xs = hand[over], [p[0] for r in hand[over] for p in r]
        up = 1 - small if ch != low and over != "¸" else 0      # (drawn over a small letter: over a capital it sits a capital's height up)
        mid = (min(xs) + max(xs)) / 2
        return hand[base if ch == low else base.upper()] + [[(x - mid, y + up) for x, y in r] for r in over_]
    return spare.get(ch)


def lettered(name):
    """`name` in the Skribl hand, each letter set as Text sets it (lib/textwrite.js layoutLine): its lines, or None where one of its letters is in
    no hand here."""
    x, out, seen = 0.0, [], {}
    for ch in name:
        if ch == " ":
            x += _SPACE
            continue
        seen[ch] = seen.get(ch, 0) + 1
        lines = _letter(ch, seen[ch] % 2 == 0)
        if not lines:
            return None
        lo, hi = min(p[0] for r in lines for p in r), max(p[0] for r in lines for p in r)
        x += _SIDE
        out += [[((px - lo + x) * CAP, -py * CAP, _PEN) for px, py in r] for r in lines]
        x += hi - lo + _SIDE
    return out or None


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


def mark(lines, slant=0.0):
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
    return {"d": out, "box": f"0 0 {_num(max(xs) + 1 - x0)} {_num(max(ys) + 1 - y0)}", "wide": round(max(xs) + 1 - x0, 1), "high": round(max(ys) + 1 - y0, 1)}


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
    return mark(lines, slant=-0.06) if lines else None


#: Which of the two a browser has, kept on it alone: "names", or nothing for the tabs.
TRY_COOKIE = "social_try_names"


def trying():
    """Whether the person looking has names in the two tabs' place (see the top)."""
    from flask import has_request_context, request
    from .security import current_person
    if not has_request_context():
        return False
    me = current_person()
    return me is not None and bool(me.is_admin) and request.cookies.get(TRY_COOKIE) == "names"


def signature_of(who):
    """`who`'s name as a page draws it (docs/INTEGRATION.md, "Their maker's name, in place of the tabs"), as it is NOW and not as it was when they
    posted: or None, and the paper has its two tabs."""
    from .models import first_name
    if who is None or not trying():
        return None
    # (A name in letters no hand here has, Ольга or 李, is written as their @handle, which is always in ones it has; and said as it is.)
    first = first_name(who.display_name or "")
    made = _lettered_mark(first) or _lettered_mark(who.handle)
    return dict(made, say=first or who.handle)


def signed_link(skribl_id):
    """The name on the page a drawing's link opens: whoever made it, asked of Skribl for the person looking."""
    import sqlalchemy as sa
    from skribl import describe_posts
    from .models import Person
    from .security import current_user_id, site
    if not trying():
        return None
    by = (describe_posts([skribl_id], viewer_id=current_user_id()).get(skribl_id) or {}).get("user_id")
    who = site().session().execute(sa.select(Person).where(Person.public_id == str(by))).scalar_one_or_none() if by else None
    return signature_of(who)
