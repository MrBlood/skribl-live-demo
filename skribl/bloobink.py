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
and there is no line to draw it with (`unwritten`). Words in front with any of that
in them are their own picture, the one their maker's editor made as they were
posted, laid under the drawing as a photo is: all of them are there, from the first
moment, and none is left out. Words on a drawing's back have no picture, and are
what of them a pen wrote; where that is nothing, there is nothing to draw on.

AND HOW LONG THEY WANT, `reads`: what somebody needs to read them, for a host that
plays them before something else."""
import math

from .bloobs import bloob_for
from .describing import describe_posts, read_payload
from .pictures import sharp_for
from .validation import COORD_LIMIT, MAX_BRUSH, MAX_TOTAL_POINTS, _payload_ground

#: lib/bloobwatch.js's own: a line's room over its baseline and under it, in
#: capitals; the margin and the foot of a paper, shares of its width; and the
#: breath between two lines, in ms.
UP, DOWN, EDGE, FOOT, BREATH = 1.48, 0.77, 0.08, 0.18, 320
#: How far apart two points of a line may be, in capitals: a player's own
#: (lib/twosides.js, inlineplayer.js asMet), some two dozen to a letter.
FAR = 0.11
#: The most points the words of one may come to, half of what a post holds: the
#: answer wants room of its own. (A full paper of small letters is a third of it.)
#: And what is laid out is counted as it is laid, never after: a record somebody
#: made by hand could ask for millions of them, and it is this server that lays them.
MOST = MAX_TOTAL_POINTS // 2
#: bloobwatch.js's own RUN: how many points in a row one may stand for.
RUN = 24
#: How long a letter takes to read, in ms: 250 words a minute.
READ = 45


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
        while j < n - 1 and j - i < RUN and says(i, j + 1):
            j += 1
        out.append(pts[j])
        i = j
    return out


def _closer(pts, step, most):
    """bloobwatch.js `closer`: none further from the last than `step`; None where
    that would be more than `most` of them."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = math.floor(math.hypot(b[0] - a[0], b[1] - a[1]) / step)
        if len(out) + n >= most:
            return None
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


def _lay(way, tall=None, most=MOST):
    """bloobwatch.js `lay`, at FAR: [(color, [(x, y, t, size), ...]), ...] in
    the order they are written, and how far down the last of them goes. No more
    than `most` points, and no line whose letters are all under the paper: theirs,
    or one `tall`."""
    cap, h, pace, pens = way["cap"], tall or way["page"][1], way["pace"], way["pens"]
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
        letters.append((made, end, sum(len(pts) for _, pts in made)))
    out, at, n = [], 0, 0
    for r in way["lines"]:
        here, ms, put, x0, y0, due = [], 0, r["put"], r["x"], r["y"] - up, n
        over = r.get("over")
        if y0 - UP * cap > h:      # (the lines are in order, down the paper: what comes after is under it too)
            break
        for j in range(len(put) // 3):
            made, took, points = letters[put[3 * j]]
            x = x0 + put[3 * j + 1] / 1000 * cap
            for t, pen in (((over[j], 1),) if over else ()) + ((put[3 * j + 2], None),):
                due += points
                if due > most:
                    return out, h * 2
                here.extend((t, x, pens[of if pen is None else pen], pts) for of, pts in made)
                ms = max(ms, (t + took) / pace)
        here.sort(key=lambda s: s[0])
        for t, x, (color, wide, more), pts in here:
            pts = _closer(pts, step, most - n)
            if pts is None:
                return out, h * 2
            n += len(pts)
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


def _fade(way, foot, tall=None):
    """Where the last of them goes to nothing, (from, to) down the paper, as a
    card's picture of them does (bloobwatch.js `picture`); None where all of
    them are on it."""
    w, h = way["page"][0], tall or way["page"][1]
    return (h - (FOOT + .12) * w, h - (FOOT - .02) * w) if foot > h - FOOT * w + 2 else None


def ink_of(way, ground="#f6f2ea", tall=None):
    """{"strokes", "strokeGroups"} of a record's words (bloobs.py `as`), on
    paper colored `ground`, "#rrggbb"; `tall`, another height of it than theirs."""
    laid, foot = _lay(way, tall)
    fades = _fade(way, foot, tall)
    points, groups = [], []
    for color, pts in laid:
        first = len(points)
        for x, y, t, size in pts:
            f = min(1, max(0, (y - fades[0]) / (fades[1] - fades[0]))) if fades else 0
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


def reads(way, text, tall=None):
    """How long what is on the paper of them takes to read, in ms."""
    up, cap = _front(way), way["cap"]
    fades = _fade(way, way["lines"][-1]["y"] - up + DOWN * cap, tall)
    shown = [r["at"] for r in way["lines"] if not fades or r["y"] - up < fades[1]]
    units = text.encode("utf-16-le", "surrogatepass")      # (where a line begins and ends is counted as a browser counts)
    return READ * sum(len("".join(units[2 * a:2 * b].decode("utf-16-le", "replace").split())) for a, b in shown)


def _tall(way, on):
    """The height of the paper an answer was drawn on (`on`, a payload's canvasSize), where it is as wide as the words' own and no taller than one may be."""
    try:
        w, h = float(on["cssWidth"]), float(on["cssHeight"])
        return on["cssHeight"] if round(w) == round(way["page"][0]) and 1 <= h <= way["page"][0] * 16 / 9 + 1 else None
    except (KeyError, TypeError, ValueError, OverflowError):
        return None


def bloob_drawing(public_id, *, viewer_id=None, inline_media=False, on=None):
    """A HOST'S SEAM: a post's words as a drawing (the header), as the person
    looking may read them: a payload of one page on the words' own paper, its
    color, its grain and its music the post's own, and never the drawing that is
    on their other side; with `reads`, how long they take to read, in ms.

    ONLY WORDS THAT GO WITH THEIR POST. Those just for their maker are None,
    for their maker too: what is made of this is shown to others. So are none at
    all, and a post the person may not see.

    inline_media   as read_payload's, for its music, to be posted again. (A
                   picture of words no pen can write is data either way.)
    on             what an answer to them was drawn on, its payload's `canvasSize`.
                   Their paper is as tall as they are, and they may have been
                   changed since it was begun: they are laid on that one, each line
                   where it stands, and what it has no room for goes to nothing at
                   its foot, as it does on any (_fade)."""
    post, words = bloob_for(public_id, viewer_id)
    if post is None or not words or words.get("for", "all") != "all":
        return None
    kept = read_payload(public_id, viewer_id=viewer_id, inline_media=inline_media)
    if kept is None:
        return None
    pages = kept.get("frames") if isinstance(kept.get("frames"), list) else []
    page = pages[0] if pages and isinstance(pages[0], dict) else {}
    way, size, photo = words.get("as"), kept.get("canvasSize"), None
    if not way or unwritten(way):
        said = describe_posts([public_id], viewer_id=viewer_id).get(public_id) or {}
        seen = sharp_for(public_id)[1] if said.get("front") and said.get("sharp") else None
        photo = {"data": seen, "fit": "stretch", "opacity": 1} if seen else None
    tall = _tall(way, on) if way and isinstance(on, dict) else None
    if way:      # (an editor may have had its paper at 816.3 by 612 on that screen; a drawing's size is in whole ones)
        size = {"cssWidth": round(way["page"][0]), "cssHeight": tall or round(way["page"][1])}
    frame = ink_of(way, _payload_ground(kept) or "#f6f2ea", tall) if way and not photo else {"strokes": [], "strokeGroups": []}
    frame.update(background=page.get("background") or kept.get("background"), photo=photo, music=page.get("music") or kept.get("music"))
    return {"version": 2, "schemaVersion": kept.get("schemaVersion", 2), "playbackMode": "replay", "pauseMode": "keep", "playSpeed": 1, "fps": None,
            "canvasSize": size, "frames": [frame], "reads": reads(way, words["text"], tall) if way else READ * len("".join(words["text"].split()))}
