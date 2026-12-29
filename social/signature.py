"""A MAKER'S NAME, as it stands in the corner of a drawing that has words (FUTURE.md 6az; the signature: the owner's pick of twenty-one ways,
Dec 28, DECISIONS.md, "The owner's answers"). Touched, the drawing's own lines become its words (Skribl's skribl_inline `signed`,
lib/signedname.js). A name is lines, never letters: the ones their finger drew, once, on a strip of paper; and until somebody has, their first name
in the Skribl hand, the owner's own letters, which everybody has in Text.

  * signature_of(who)       what a page draws of it, or None where the person looking has the paper's two tabs. bring(ids) reads a page's at once
  * check(said)             a name as a browser sends it, made what is kept, or None: nothing past it is trusted
  * keep, drop, put_down    the one writer of social_signatures (models.Signature)
  * standing(me)            Edit profile's panel: how your name stands now, and whether you have signed it
  * asks(me), asked(me)     whether you are asked to, once, as the first drawing of yours with words is posted
  * signed_link(skribl_id)  the same for the page a drawing's link opens (Skribl's set_signature_resolver; app.py installs it)
  * trying()                WHO HAS NAMES: the site's admin, once they have picked them in Settings (Watching). Everybody else has the two tabs, until
                            the owner has seen the real thing and said so; then this goes, and the tabs with it

WHAT IS KEPT OF A SIGNED ONE: {"wide": the strip's width, "lines": [[x, y, w, t, dx, dy, dw, dt, ...], ...]}, whole numbers, each point said as how far
it is from the one before: where (tenths of the strip's own pixels), how wide the pen was (the same) and when (ms from the first touch). So it is as it was
written, its pace with it, and what a page draws of it can be made again, better.

THE MAKING OF ONE is all here and asks nothing of anybody: lettered() sets a first name in a hand, drawn() takes a signed one's lines, and mark() makes of
either a few SVG paths, a capital CAP of its units tall, y down from the baseline, with the pen's own stroke under them.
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


def mark(lines, slant=0.0, up=0.0):
    """What a page draws of a name (`up`: how much nearer than its own place the stroke under it is): {"d": [[path, how wide a pen], ...], "box": the viewBox, "wide", "high", "base"}; the last path but none is
    the stroke under it. A little aslant, as a name is."""
    lo, hi = min(p[0] - p[2] / 2 for r in lines for p in r), max(p[0] + p[2] / 2 for r in lines for p in r)
    k = min(1.0, WIDEST / (hi - lo))
    lines = [[((x - lo) * k, y * k, w * (k + 1) / 2) for x, y, w in r] for r in lines]
    wide = (hi - lo) * k
    low = max((p[1] for r in lines for p in r), default=0)
    drop = max(0.0, min(19.0, low - 13)) - up      # (under a tail, a little lower)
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


# ---- A name somebody signed --------------------------------------------------

#: At most this many lines, points and minutes, and at least this much ink (in the strip's pixels): a name, not a drawing, and not a dot.
MOST_LINES, MOST_POINTS, LONGEST, LEAST = 60, 4000, 600_000, 40
#: As tall as a signed name may be, how much a small one may be magnified, and how wide its pen is then, in CAP's units.
TALL, GROWS, PEN = 96.0, 1.9, (4.6, 6.8, 1.7)


def _lines(said):
    """The lines of what is kept, [[(x, y, w, t), ...], ...] in the strip's own pixels and ms."""
    out = []
    for flat in said["lines"]:
        at, row = [0, 0, 0, 0], []
        for i in range(0, len(flat), 4):
            at = [a + b for a, b in zip(at, flat[i:i + 4])]
            row.append((at[0] / 10, at[1] / 10, at[2] / 10, at[3]))
        out.append(row)
    return out


def check(said):
    """A name as a browser sends it (what is kept, above), made what is kept, one text for one name; None where it is not one."""
    whole = lambda v: isinstance(v, int) and not isinstance(v, bool) and abs(v) < 10_000_000  # noqa: E731
    if not isinstance(said, dict) or not whole(said.get("wide")) or not 200 <= said["wide"] <= 1200:
        return None
    lines = said.get("lines")
    if not isinstance(lines, list) or not 1 <= len(lines) <= MOST_LINES:
        return None
    if not all(isinstance(r, list) and r and len(r) % 4 == 0 and all(whole(v) for v in r) for r in lines) or sum(map(len, lines)) > 4 * MOST_POINTS:
        return None
    got, ink, last = _lines({"lines": lines}), 0.0, 0
    for row in got:
        for k, (x, y, w, t) in enumerate(row):
            if not (-20 <= x <= said["wide"] + 20 and -20 <= y <= 620 and 0.2 <= w <= 24 and last <= t <= LONGEST):
                return None
            ink, last = ink + (math.hypot(x - row[k - 1][0], y - row[k - 1][1]) if k else 0), t
    return json.dumps({"wide": said["wide"], "lines": lines}, separators=(",", ":")) if ink >= LEAST else None


def drawn(kept):
    """A signed name's lines in CAP's units, on their baseline: what most of it stands on, so a tail hangs under it."""
    rows = [[(x, y, w) for x, y, w, _t in r] for r in _lines(json.loads(kept))]
    all_ = [p for r in rows for p in r]
    x0, x1 = min(p[0] - p[2] / 2 for p in all_), max(p[0] + p[2] / 2 for p in all_)
    ys = sorted(p[1] for p in all_)
    foot = ys[int(len(ys) * 0.93)]
    k = min(GROWS, TALL / max(20.0, ys[-1] - ys[0]), WIDEST / max(20.0, x1 - x0))
    pen = max(1.0, min(PEN[2], PEN[1] / (PEN[0] * k)))
    return [[((x - x0) * k, (y - foot) * k, w * k * pen) for x, y, w in r] for r in rows]


@functools.lru_cache(maxsize=512)
def _signed_mark(kept):
    return mark(drawn(kept), up=7)


def _seen():
    """The names this request has read, {person id: what is kept, or None}."""
    from flask import g
    return g.setdefault("social_names", {})


def bring(ids):
    """Read the names of these people at once, for a page of their drawings."""
    import sqlalchemy as sa
    from .models import Signature
    from .security import site
    have = _seen()
    want = [i for i in dict.fromkeys(ids) if i not in have]
    if not want:
        return
    have.update(dict.fromkeys(want))
    t = Signature.__table__
    for row in site().session().execute(sa.select(t.c.person_id, t.c.lines).where(t.c.person_id.in_(want), t.c.taken_down_at.is_(None)).order_by(t.c.id)):
        have[row.person_id] = row.lines


def signed_marks(ids):
    """{person id: what a page draws of the name they signed}, for whoever answers a report; those who have not are not in it."""
    bring(ids)
    return {i: _signed_mark(_seen()[i]) for i in ids if _seen()[i]}


def signed_as(person_id):
    """What is kept of somebody's name, or None: they have not signed."""
    bring([person_id])
    return _seen()[person_id]


def drop(person_id, down=False, sess=None):
    """Their name goes, the one before it with it, and they are written in the Skribl hand; `down`, the ones taken down too: they are leaving."""
    import sqlalchemy as sa
    from .models import Signature
    from .security import site
    q = sa.delete(Signature).where(Signature.person_id == person_id)
    (sess or site().session()).execute(q if down else q.where(Signature.taken_down_at.is_(None)))
    _seen().pop(person_id, None)


def keep(person_id, kept):
    """`kept` (check's) is their name now, and the one there was, or None, is handed back. It stays beside the new one until the next, shown to nobody: an
    answer that is lost on its way is asked for by sending the same name again, and what can be put back then is still the one before it."""
    import sqlalchemy as sa
    from .models import Signature
    from .security import site
    sess, t = site().session(), Signature.__table__
    had = sess.execute(sa.select(t.c.id, t.c.lines).where(t.c.person_id == person_id, t.c.taken_down_at.is_(None)).order_by(t.c.id.desc())).all()
    if had and had[0].lines == kept:
        return had[1].lines if len(had) > 1 else None
    if len(had) > 1:
        sess.execute(sa.delete(Signature).where(Signature.id.in_([r.id for r in had[1:]])))
    sess.add(Signature(person_id=person_id, lines=kept))
    sess.flush()
    _seen()[person_id] = kept
    return had[0].lines if had else None


def put_down(person_id):
    """An admin takes it down: kept, and shown to nobody."""
    import sqlalchemy as sa
    from .models import Signature, utcnow
    from .security import site
    site().session().execute(sa.update(Signature).where(Signature.person_id == person_id, Signature.taken_down_at.is_(None)).values(taken_down_at=utcnow()))
    _seen().pop(person_id, None)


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
    kept = signed_as(who.id)
    made = _signed_mark(kept) if kept else _lettered_mark(first) or _lettered_mark(who.handle)
    return dict(made, say=first or who.handle)


def standing(me):
    """{"name": what a page draws of your name now, "own": whether you signed it, "off": or did, and an admin took it off}, for Edit profile and the
    strip it is signed on; None where the two tabs are what you have."""
    import sqlalchemy as sa
    from .models import Signature
    from .security import site
    made, own = signature_of(me), signed_as(me.id) is not None
    off = bool(made) and not own and site().session().execute(sa.select(sa.exists().where(Signature.person_id == me.id))).scalar_one()
    return {"name": made, "own": own, "off": off} if made else None


def asks(me):
    """Whether to ask them to sign: they have names, have not signed, and have never been asked."""
    import sqlalchemy as sa
    from .models import Person
    from .security import site
    if not trying() or signed_as(me.id) is not None:
        return False
    return site().session().execute(sa.select(Person.sign_asked_at).where(Person.id == me.id)).scalar_one() is None


def asked(me):
    """They have been, whatever they said."""
    import sqlalchemy as sa
    from .models import Person, utcnow
    from .security import site
    site().session().execute(sa.update(Person).where(Person.id == me.id, Person.sign_asked_at.is_(None)).values(sign_asked_at=utcnow()))


def signed_link(skribl_id=None):
    """The name on the page a drawing's link opens: whoever made it, asked of Skribl for the person looking. Of None, theirs: a drawing of their own
    is on the Post sheet."""
    import sqlalchemy as sa
    from skribl import describe_posts
    from .models import Person
    from .security import current_person, current_user_id, site
    if not trying():
        return None
    if skribl_id is None:
        return signature_of(current_person())
    by = (describe_posts([skribl_id], viewer_id=current_user_id()).get(skribl_id) or {}).get("user_id")
    who = site().session().execute(sa.select(Person).where(Person.public_id == str(by))).scalar_one_or_none() if by else None
    return signature_of(who)
