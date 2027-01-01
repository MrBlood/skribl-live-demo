"""A BLOOB'S WORDS AS A DRAWING: every letter of them a line of the pen's, on
their own paper, for a host that draws on them (the Skribl site's Draw back; FUTURE.md
6az, the fifth piece; the owner, Dec 31: "Yes", to "Should somebody be able to
draw back on a Bloob, with its words faint under their pen?").

A post's record says how its words were written (bloobs.py, `as`): the letters
they used, once each, and where and when each stands. lib/bloobwatch.js writes
that out on a page, and this writes it out on the server, POINT FOR POINT THE
SAME (`lay`, `front` and `fewer` there are `_lay`, `_front` and `_fewer` here;
verify_bloobback holds the two together). So what is made of them is a drawing
like any other: it is laid under a pen, joined to an answer, played, watched on
a link, made into a video and sent, by what does that for a drawing, and
nothing that plays one has to know what a word is.

  * bloob_drawing(public_id)   a post's words as a payload, for the person
                               looking; None where there are none for them
  * ink_of(doc, ...)           the same from a record: pure, it reads nothing

WHAT IS ON THE PAPER IS WHAT A CARD AT REST SHOWS. They stand as they do where
they are in front, their foot left free; and of a Bloob longer than its paper,
the first of it, going to nothing at the foot as the card's picture does
(bloobwatch.js `picture`), here by each point's own color going to the paper's.

ON THEIR OWN PAPER, WHATEVER WAY THEY COME: Evening, the tide and the rest are
how a paper turns to its words, and not what the words are.

WHAT NO LETTERING HAS A LETTER FOR (an emoji, a line of Japanese) no pen wrote,
and there is no line to draw it with. `unwritten` says so, for a host to do
something better than leave it out."""
import math

from .bloobs import bloob_for
from .validation import COORD_LIMIT, MAX_BRUSH, MAX_TOTAL_POINTS

#: lib/bloobwatch.js's own: a line's room over its baseline and under it, in
#: capitals; the margin and the foot of a paper, shares of its width; and the
#: breath between two lines, in ms.
UP, DOWN, EDGE, FOOT, BREATH = 1.48, 0.77, 0.08, 0.18, 320
#: How far apart two points of a line may be, in capitals: a player's own
#: (lib/twosides.js, inlineplayer.js asMet), some two dozen to a letter.
FAR = 0.11
#: The most points the words of one may come to, half of what a post holds: the
#: answer wants room of its own. (A full paper of small letters is a third of it.)
MOST = MAX_TOTAL_POINTS // 2


def _fewer(pts, far, off):
    """bloobwatch.js `fewer`: none that says nothing."""
    def says(i, j):
        (ax, ay, _, aw), (bx, by, _, bw) = pts[i], pts[j]
        x, y = bx - ax, by - ay
        d = math.hypot(x, y)
        if d > far:
            return False
        for k in range(i + 1, j):
            px, py, _, pw = pts[k]
            u, v = px - ax, py - ay
            f = (u * x + v * y) / (d * d) if d else 0
            if f < 0 or f > 1 or abs(u * y - v * x) > off * (d or 1) or math.hypot(u, v) > d + off or abs(aw + (bw - aw) * f - pw) > .04:
                return False
        return True
    out, i, n = [pts[0]], 0, len(pts)
    while i < n - 1:
        j = i + 1
        while j < n - 1 and says(i, j + 1):
            j += 1
        out.append(pts[j])
        i = j
    return out


def _closer(pts, step):
    """bloobwatch.js `closer`: none further from the last than `step`."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = math.floor(math.hypot(b[0] - a[0], b[1] - a[1]) / step)
        for k in range(1, n + 1):
            f = k / (n + 1)
            out.append(tuple(p + (q - p) * f for p, q in zip(a, b)))
        out.append(b)
    return out


def _front(way):
    """bloobwatch.js `front`: how far up the words stand where they are in
    front, in the paper's units (0: where they were written)."""
    cap, lines, (w, h) = way["cap"], way["lines"], way["page"]
    if not lines:
        return 0
    return max(0, min(lines[0]["y"] - UP * cap - EDGE * w, lines[-1]["y"] + DOWN * cap + FOOT * w - h))


def _lay(way, most=MOST):
    """bloobwatch.js `lay`, at FAR: [(color, [(x, y, t, size), ...]), ...] in
    the order they are written, and how far down the last of them goes. No more
    than `most` points, and no line whose letters are all under the paper."""
    cap, (w, h), pace, pens = way["cap"], way["page"], way["pace"], way["pens"]
    step, up = max(1.2, cap * FAR), _front(way)
    letters = []
    for one in way["letters"]:
        end, made = 0, []
        for line in one:
            x = y = t = p = 0
            pts = []
            for i in range(1, len(line) - 3, 4):
                x, y, t, p = x + line[i], y + line[i + 1], t + line[i + 2], p + line[i + 3]
                pts.append((x / 1000 * cap, -y / 1000 * cap, t, p / 100))
                end = max(end, t)
            pts = _fewer(pts, FAR * cap, .002 * cap)
            made.append((line[0], pts * 2 if len(pts) == 1 else pts))
        letters.append((made, end))
    out, at, n = [], 0, 0
    for r in way["lines"]:
        here, ms, put, x0, y0 = [], 0, r["put"], r["x"], r["y"] - up
        over = r.get("over")
        if y0 - UP * cap > h:      # (the lines are in order, down the paper: what comes after is under it too)
            break
        for j in range(len(put) // 3):
            made, took = letters[put[3 * j]]
            x = x0 + put[3 * j + 1] / 1000 * cap
            for t, pen in (((over[j], 1),) if over else ()) + ((put[3 * j + 2], None),):
                here.extend((t, x, pens[of if pen is None else pen], pts) for of, pts in made)
                ms = max(ms, (t + took) / pace)
        here.sort(key=lambda s: s[0])
        for t, x, (color, wide, more), pts in here:
            pts = _closer(pts, step)
            n += len(pts)
            if n > most:
                return out, h * 2
            out.append((color, [(x + px, y0 + py, at + (t + pt) / pace, wide * pw + more) for px, py, pt, pw in pts]))
        at += ms + (BREATH if ms else 0)
    last = way["lines"][-1]["y"] - up
    return out, last + DOWN * cap


def _mixed(color, ground, f):
    """`color` with `f` of `ground` in it (1: the ground)."""
    return "#" + "".join("%02x" % round(int(color[i:i + 2], 16) * (1 - f) + int(ground[i:i + 2], 16) * f) for i in (1, 3, 5))


def unwritten(way):
    """Whether any of it is in letters no lettering has (the header)."""
    return any(r.get("type") for r in way["lines"])


def ink_of(way, ground="#f6f2ea"):
    """{"strokes", "strokeGroups"} of a record's words (bloobs.py `as`), on
    paper colored `ground`, "#rrggbb"."""
    w, h = way["page"]
    laid, foot = _lay(way)
    fades, top, end = foot > h - FOOT * w + 2, h - (FOOT + .12) * w, h - (FOOT - .02) * w
    points, groups = [], []
    for color, pts in laid:
        first = len(points)
        for x, y, t, size in pts:
            f = min(1, max(0, (y - top) / (end - top))) if fades else 0
            if f == 1 or not (abs(x) <= COORD_LIMIT and abs(y) <= COORD_LIMIT):      # (gone; and the next of it begins a line of its own)
                if len(points) > first:
                    groups.append(len(points) - first)
                    first = len(points)
                continue
            p = {"x": round(x, 2), "y": round(y, 2), "t": round(t), "color": _mixed(color, ground, f) if f else color,
                 "size": round(min(MAX_BRUSH, max(.1, size)), 2)}
            if len(points) == first:
                p["start"] = True
            points.append(p)
        if len(points) > first:
            groups.append(len(points) - first)
    return {"strokes": points, "strokeGroups": groups}


def bloob_drawing(public_id, *, viewer_id=None, inline_media=False):
    """A HOST'S SEAM: a post's words as a drawing (the header), as the person
    looking may read them: a payload of one page on the words' own paper, its
    color, its grain and its music the post's own, and never the drawing that is
    on the other side. None where there are no words for them (bloob_for), and
    where how they were written is not kept."""
    from .describing import read_payload
    from .validation import _payload_ground
    post, words = bloob_for(public_id, viewer_id)
    way = (words or {}).get("as")
    if post is None or not way:
        return None
    kept = read_payload(public_id, viewer_id=viewer_id, inline_media=inline_media)
    if kept is None:
        return None
    pages = kept.get("frames") if isinstance(kept.get("frames"), list) else []
    page = pages[0] if pages and isinstance(pages[0], dict) else {}
    frame = ink_of(way, _payload_ground(kept) or "#f6f2ea")
    frame.update(background=page.get("background") or kept.get("background"), photo=None, music=page.get("music") or kept.get("music"))
    return {"version": 2, "schemaVersion": kept.get("schemaVersion", 2), "playbackMode": "replay", "pauseMode": "keep", "playSpeed": 1, "fps": None,
            "canvasSize": {"cssWidth": way["page"][0], "cssHeight": way["page"][1]}, "frames": [frame]}
