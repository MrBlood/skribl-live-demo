"""A Bloob: a drawing's own words, on the back of its paper, kept with its post
(SkriblPostBloob). THE ONE PLACE ON THE SERVER THAT KNOWS WHAT A BLOOB IS.

FUTURE.md 6az, step 3 (the owner's idea, Dec 19 and 26; "Flip next, then
posts", Dec 27). A post may hold a drawing and its words, and its maker says who
the words are for:

    "all"   it goes with the post: whoever may see the drawing may turn it over
    "me"    just for its maker: NEVER SENT TO ANYBODY ELSE, and nobody else is
            told there is one

ITS DOCUMENT IS ITS OWN (the owner, Dec 27: "the editor needs to be its own
thing so it can be powerful eventually as its own art form"): it says nothing
of a drawing, and a page can show one with no player beside it.

    { "v": 1,
      "text":  the words as they were typed, lines and all
      "look":  how they are written, as the editor has it, to open them again
      "as":    how they WERE written, for whoever watches: the letters they
               used, once each, and where and when each stands (lib/bloob.js
               writing makes it and says what is in it; lib/bloobwatch.js
               writes it out again). So a watcher needs no lettering file, a
               look never changes under a post, and of somebody's own hand only
               the letters they wrote with are in it. Without it the words are
               there to read, in plain letters.
      "comes": how they come where a post stands under its maker's name: one of
               COMES, or nothing said, out of the drawing's own ink
      "place": where their maker's name stands on the drawing, [across, down]
               of the room it has: [0, 1] is the bottom left; nothing said,
               where nobody put it, the bottom right. It is a card's to know before anybody touches
               the name, so it is kept beside `who`, in a column of its own
      "front": "bloob" where the words are the side of the paper people meet
               first, as their maker said on the Post sheet; nothing said, the
               drawing is
      "for":   "all" or "me" }

WHICH SIDE IS IN FRONT (the owner, Dec 31: "a bloob should post without art
behind it.  Also, you should be able to post bloob first, with art behind it.
Either way."). A card has to know it before anybody touches it, so it is kept
as `place` is (fronts_ready), and says one thing more: whether there is a
drawing behind them at all.

    "bloob"   the words are in front, and the drawing is on their back
    "alone"   they are all there is: nothing is drawn. Kept so whatever was
              said, since an empty drawing in front of somebody's words is
              never what was meant (front_of)
    nothing   the drawing is in front, as it is in every post from before; and
              wherever the words are just for their maker, since nobody else is
              told that there are any

NOT WHEN THEY WERE WRITTEN: a draft's says the moment of the first word (`at`,
which tells one piece from another on its maker's own devices), and a post
keeps no such time, as it keeps none of a drawing's (creation.py, WHEN SOMEBODY
DREW).

KEPT BESIDE THE POST, NEVER IN ITS DRAWING (a row of its own, as the wrapping
paper has: papers.py). The drawing's payload is read in a dozen places, and
words for one person must be in none of them; so there is one table, one reader
(bloob_for), one rule, and an address of its own that asks who is asking
(/s/<id>/bloob.json).

THE WORDS ARE THE POST'S, NEVER A VERSION'S. A posted drawing that is changed
keeps the version before it where a draw-back answered it (creation.replace_post);
the words move to the newest, or go. Somebody who takes back what they wrote has
taken it back.

  * check_bloob(said)          what a post was handed, as it will be kept
  * keep_bloob(post_id, got)   creation.py, in the post's own savepoint;
                               kept_for(post_id) is what its maker is told
  * move_bloob(old, new)       creation.py: a change that says nothing of them
  * drop_bloob(post_id)        deletion.py, beside the pictures and the paper
  * bloob_for(public_id, v)    (post, words) for the person looking; read_bloob
                               is the same for a host (skribl.read_bloob)
  * place_of(kept)             where their maker's name stands, as a page is told
  * columns()                  what a card reads of them, for whoever joins them to
                               its posts: in_front(...) and says(...) tell a page
  * said_for_all(post_ids)     the words everybody can read, for a report
  * search_bloobs(q, v)        the drawings whose words say it, to join to a
                               host's own posts (skribl.search_bloobs), and
                               bloob_line, the line of them that does

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), nothing here touches it, asked once per engine as papers.py asks. A
post made there keeps no words, and nothing in its answer says it does
(kept_for), so an editor goes on keeping them itself: nothing is said to be
posted that is not.
"""
import json
import re
import weakref
from itertools import accumulate

import sqlalchemy as sa
from sqlalchemy.orm import defer

from .finding import letter, letters
from .models import SkriblPost, SkriblPostBloob, SkriblPostPaper, normalise_user_id, session
from .papers import papers_ready
from .validation import MAX_CANVAS_EDGE

#: Letters a Bloob holds, as the paper does (lib/bloob.js MOST), counted as a
#: browser counts them (UTF-16).
MAX_TEXT = 5000
#: What all of one may weigh, written as JSON. Measured (Dec 27): a poem is 7
#: to 31 KB, a song of 1,550 letters 27 to 60; a full paper in a hand of many
#: slow letters, some hundreds.
MAX_BYTES = 800_000
#: HOW MUCH WRITING ONE MAY ASK OF WHOEVER WATCHES IT, for a record somebody made
#: by hand: it is their phone that writes the words out (and this server, where
#: somebody draws on them: bloobink.py). How far a letter's line may go from where
#: it begins, in thousandths of a capital (a real one's goes one and a quarter);
#: and how many points all of them come to, each time a letter stands (5,000 of
#: the longest there are, outlined, are a third of it).
MAX_REACH, MAX_LAID = 20_000, 4_000_000
WHO = ("all", "me")

_STYLES = ("yours", "skribl", "blooby", "print", "script")
_SIDES = ("left", "center", "right")
#: How they come, where a post stands under its maker's name (lib/signedname.js): out of the drawing's own ink where none is said, or one of these, each a
#: file of its own (skribl/static/lib/<name>.js; the owner's yes to six of them, Dec 28). Their maker's pick, and everybody is told of it.
COMES = ("evening", "tide", "still", "wind", "pen", "lamp")
_HEX = re.compile(r"#[0-9a-fA-F]{6}")
#: What a text holds that is no letter of any: a control character of a paste
#: (its lines and its tabs apart), which one database will not keep and no
#: screen can show.
_CONTROL = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f]")
_ready = weakref.WeakKeyDictionary()
_columns = {c: weakref.WeakKeyDictionary() for c in ("place", "front", "lines")}
#: How much of a Bloob in front a card is told, to say it to somebody who can't see it (describing.py `says`): a few lines, and "\u2026".
SAID = 280


class BloobRefused(ValueError):
    """What a post was handed for its words is not one, or is too long, in
    words for the person. (Its own, and not deletion.SkriblRefused: deletion.py
    imports this module.)"""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def bloobs_ready():
    """Whether skribl_post_bloobs exists, asked once per engine on the
    session's own connection (papers.papers_ready, and why there)."""
    try:
        conn = session().connection()
        engine = conn.engine
    except Exception:
        return False
    try:
        hit = _ready.get(engine)
    except TypeError:
        hit = None
    if hit is None:
        try:
            hit = sa.inspect(conn).has_table(SkriblPostBloob.__tablename__)
        except Exception:
            hit = False
        try:
            _ready[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def _keeps(column):
    """Whether that table has a column a later revision gave it, asked the same way."""
    if not bloobs_ready():
        return False
    try:
        conn, had = session().connection(), _columns[column]
        hit = had.get(conn.engine)
        if hit is None:
            hit = had[conn.engine] = any(c["name"] == column for c in sa.inspect(conn).get_columns(SkriblPostBloob.__tablename__))
        return hit
    except Exception:
        return False


def places_ready():
    """Whether that table keeps where a name stands (the revision after its
    own). Where it does not, every name stands at the bottom right."""
    return _keeps("place")


def fronts_ready():
    """Whether it keeps which side is in front, and by what way words came (the
    revision after that). Where it does not, every post has its drawing in front."""
    return _keeps("front")


def lines_ready():
    """Whether it keeps how many lines they stand in (the revision after that
    one). Where it does not, those they were typed in are counted (columns)."""
    return _keeps("lines")


# ---- What it is -------------------------------------------------------------

def _units(text):
    """How long a text is to a browser: its UTF-16 units."""
    return len(text) + sum(1 for c in text if ord(c) > 0xFFFF)


def _whole(text):
    """The text as it can be kept: a lone half of a character (a paste cut in
    the middle of one) and a control character are each one plain character in
    the same place, so every line still begins where it did."""
    text = text.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")
    return _CONTROL.sub(" ", text)


def _num(v, low, high):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and low <= v <= high


def _ints(v, most, low=-10_000_000, high=100_000_000):
    """Whether `v` is a list of whole numbers, at most `most` of them."""
    return isinstance(v, list) and len(v) <= most and all(type(n) is int and low <= n <= high for n in v)


def _color(v):
    return v.lower() if isinstance(v, str) and _HEX.fullmatch(v) else None


def _look(look):
    """How they are written, as the editor's drawers can say it, and nothing
    else: what is not one of theirs is left out, never a refusal (the editor
    has its own for each: lib/bloobside.js sound)."""
    look = look if isinstance(look, dict) else {}
    out = {}
    if look.get("style") in _STYLES:
        out["style"] = look["style"]
    for key, low, high in (("size", 0.01, 0.5), ("weight", 1, 100), ("speed", 0, 40)):
        if _num(look.get(key), low, high):
            out[key] = look[key]
    if look.get("align") in _SIDES:
        out["align"] = look["align"]
    out["ink"] = _color(look.get("ink"))
    for key in ("his", "rim"):
        q = look.get(key) if isinstance(look.get(key), dict) else {}
        out[key] = {"line": q["line"] if _num(q.get("line"), 0.01, 100) else None, "edge": _color(q.get("edge"))}
    return out


def _writing(way, text):
    """How they were written, checked to the last number and built anew, so
    nothing a watcher's page is handed is anything but this; None for one that
    is not sound, which is never the post's refusal: the words are there to
    read all the same."""
    if not isinstance(way, dict):
        return None
    units, page, cap, pace = _units(text), way.get("page"), way.get("cap"), way.get("pace")
    pens, letters, lines = way.get("pens"), way.get("letters"), way.get("lines")
    if not (isinstance(page, list) and len(page) == 2 and all(_num(v, 1, MAX_CANVAS_EDGE) for v in page)
            and _num(cap, 1, MAX_CANVAS_EDGE) and _num(pace, 0.1, 64)):
        return None
    # (A pen is a colour and a width, and Blooby's own letters are drawn with a width of its own for nearly every line: 121 of them for a poem.)
    if not (isinstance(pens, list) and 1 <= len(pens) <= 2000
            and all(isinstance(p, list) and len(p) == 3 and _color(p[0]) and _num(p[1], 0, 2000) and _num(p[2], 0, 2000)
                    for p in pens)):
        return None
    if not (isinstance(letters, list) and len(letters) <= 2000):
        return None
    for one in letters:
        if not (isinstance(one, list) and len(one) <= 200
                and all(_ints(line, 40_000) and len(line) % 4 == 1 and len(line) > 1 and 0 <= line[0] < len(pens)
                        for line in one)
                and all(abs(far) <= MAX_REACH for line in one for k in (1, 2) for far in accumulate(line[k::4]))):
            return None
    if not (isinstance(lines, list) and 1 <= len(lines) <= MAX_TEXT + 1):
        return None
    out, before = [], 0
    for line in lines:
        if not isinstance(line, dict):
            return None
        at, x, y, put = line.get("at"), line.get("x"), line.get("y"), line.get("put")
        if not (_ints(at, 2, 0, units) and len(at) == 2 and before <= at[0] <= at[1]
                and _num(x, -1e6, 1e6) and _num(y, -1e6, 1e7)
                and _ints(put, 3 * MAX_TEXT) and len(put) % 3 == 0
                and all(0 <= m < len(letters) for m in put[0::3]) and all(t >= 0 for t in put[2::3])):
            return None
        before = at[1]
        kept = {"at": at, "x": x, "y": y, "put": put}
        if "over" in line:
            if not (len(pens) > 1 and _ints(line["over"], MAX_TEXT, 0) and len(line["over"]) == len(put) // 3):
                return None
            kept["over"] = line["over"]
        if "type" in line:
            typed = line["type"]
            # (What is said in plain letters is some of the text, so nothing can be shown that whoever reads a report does not read.)
            if not (isinstance(typed, list) and len(typed) <= MAX_TEXT
                    and all(isinstance(q, list) and len(q) == 3 and isinstance(q[0], str) and q[0] and _whole(q[0]) in text
                            and type(q[1]) is int and type(q[2]) is int and abs(q[1]) < 10_000_000 and 0 <= q[2] < 10_000_000
                            for q in typed)):
                return None
            kept["type"] = [[_whole(q[0]), q[1], q[2]] for q in typed]
        out.append(kept)
    points = [sum(len(line) // 4 for line in one) for one in letters]
    if sum((2 if "over" in r else 1) * sum(points[m] for m in r["put"][0::3]) for r in out) > MAX_LAID:
        return None
    return {"page": page, "cap": cap, "pace": pace, "pens": [[_color(p[0]), p[1], p[2]] for p in pens],
            "letters": letters, "lines": out}


def _place(said):
    """Where a name stands, as it is kept, "0.25 1"; None for anything that is not a place, which is the bottom right."""
    if not (isinstance(said, (list, tuple)) and len(said) == 2 and all(type(v) in (int, float) and 0 <= v <= 1 for v in said)):
        return None
    x, y = (f"{v:.4f}".rstrip("0").rstrip(".") for v in said)
    return f"{x} {y}"


def place_of(kept):
    """What is kept of it (_place), as a page is told: [across, down], or None, the bottom right."""
    try:
        x, y = (float(v) for v in kept.split(" "))
    except (AttributeError, ValueError):
        return None
    return [int(v) if v in (0, 1) else v for v in (x, y)] if 0 <= x <= 1 and 0 <= y <= 1 else None


def _drawn(drawing):
    """Whether there is anything on the drawn side of a paper: a line on any page of it, or a picture under them."""
    pages = drawing.get("frames") if isinstance(drawing.get("frames"), list) else []
    return any(isinstance(p, dict) and (p.get("strokes") or p.get("photo") or p.get("baseSnapshot")) for p in [drawing, *pages])


def only_words(drawing):
    """Whether a payload is its words and nothing else: a Bloob on its own, kept or about to be posted."""
    b = drawing.get("bloob") if isinstance(drawing, dict) else None
    return isinstance(b, dict) and bool(str(b.get("text") or "").strip()) and not _drawn(drawing)


def lines_of(way, text):
    """How many lines the words stand in, as a picture of them shows them, the
    empty ones left out: as they were written (`as`), or as they were typed where
    that is not kept."""
    written = [r for r in way["lines"] if r["put"] or r.get("type")] if way else [s for s in text.split("\n") if s.strip()]
    return len(written) or 1


def front_of(said, who, drawing):
    """WHICH SIDE OF ITS PAPER A POST HAS IN FRONT, as it is kept (the header):
    "bloob", "alone", or None for the drawing. `drawing` is the post's payload."""
    if who != "all":
        return None
    return "alone" if not _drawn(drawing) else "bloob" if said == "bloob" else None


def check_bloob(said, drawing=None):
    """What a post was handed for its words, as it will be kept: {"text",
    "for", "place", "front", "doc"}, or None where there are no words in it. `drawing`, the
    payload they came with, says whether there is anything behind them. BloobRefused, in
    words for the person, for something that is not one, or is too long; and
    for a `for` that is neither: whoever asked for something is never read as
    having asked for everybody."""
    if said is None:
        return None
    text = said.get("text") if isinstance(said, dict) else None
    if not isinstance(text, str):
        raise BloobRefused("A Bloob is its words.")
    text = _whole(text)
    if not text.strip():
        return None
    if _units(text) > MAX_TEXT:
        raise BloobRefused(f"A Bloob holds {MAX_TEXT:,} letters \u2014 this one is {_units(text):,}.")
    who = said.get("for", "all")
    if who not in WHO:
        raise BloobRefused("A Bloob goes with its post ('all') or is just for its maker ('me').")
    doc = {"v": 1, "look": _look(said.get("look"))}
    if said.get("comes") in COMES:
        doc["comes"] = said["comes"]
    way = _writing(said.get("as"), text)
    if way is not None:
        try:
            if len(json.dumps(way, separators=(",", ":"), allow_nan=False)) <= MAX_BYTES:
                doc["as"] = way
        except (TypeError, ValueError):
            pass
    return {"text": text, "for": who, "place": _place(said.get("place")), "doc": doc,
            "front": front_of(said.get("front"), who, drawing) if isinstance(drawing, dict) else None}


# ---- Kept, moved, let go ----------------------------------------------------

def keep_bloob(post_id, got):
    """The words of a post being made (check_bloob's), in the caller's
    savepoint, after the post is flushed. Answers who they are for once they
    are kept; None where there are none, or no table here (the header)."""
    if not got or not bloobs_ready():
        return None
    # (A statement names only the columns this site keeps; the clock is the model's own default.)
    where = {"place": got.get("place")} if places_ready() else {}
    if fronts_ready():
        where.update(front=got.get("front"), comes=got["doc"].get("comes"))
    if lines_ready():
        where["lines"] = lines_of(got["doc"].get("as"), got["text"])
    session().execute(sa.insert(SkriblPostBloob.__table__).values(
        post_id=post_id, text=got["text"], doc_json=got["doc"], who=got["for"], **where))
    return got["for"]


def kept_for(post_id):
    """Who the words of a post just made are for, "all" or "me", as its maker
    is told; None where none are kept, so an editor knows to go on keeping
    them."""
    if not bloobs_ready():
        return None
    return session().query(SkriblPostBloob.who).filter(SkriblPostBloob.post_id == post_id).scalar()


def move_bloob(old_id, new_id):
    """A changed drawing's words are its newest version's (the header). To be
    asked only where the change said nothing of them."""
    if bloobs_ready():
        t = SkriblPostBloob.__table__
        session().execute(sa.update(t).where(t.c.post_id == old_id).values(post_id=new_id))


def drop_bloob(post_id):
    """They go with their post (deletion.py), said and not left to the FK."""
    if bloobs_ready():
        t = SkriblPostBloob.__table__
        session().execute(sa.delete(t).where(t.c.post_id == post_id))


# ---- Read -------------------------------------------------------------------

def _owns(post, viewer_id):
    return (viewer_id is not None and post.user_id is not None
            and normalise_user_id(post.user_id) == normalise_user_id(viewer_id))


def bloob_shown(post, who, viewer_id):
    """Whether the person looking is told there is something on this paper's
    back, `who` being its row's own (None: no row): "all"; "me", its maker
    alone; or None. (Anything that is not "all" is its maker's.)"""
    if who is None:
        return None
    return "all" if who == "all" else "me" if _owns(post, viewer_id) else None


def columns():
    """A card's columns of a post's words, for a query that has joined them: who they are for, where a name stands on them, which side is in front, and
    of those in front how they begin, by what way they came and how many lines they are. Never the words of any that are not in front: nobody is shown those
    before they turn the paper over."""
    b, fronts = SkriblPostBloob, fronts_ready()
    close = sa.func.replace(sa.func.replace(b.text, "\n\n", "\n"), "\n\n", "\n")      # (verses without the empty lines between them)
    typed = sa.func.length(close) - sa.func.length(sa.func.replace(close, "\n", "")) + 1      # (a row from before they were counted)
    return (b.who.label("who"), (b.place if places_ready() else sa.null()).label("place"), (b.front if fronts else sa.null()).label("front"),
            (sa.case((b.front.is_not(None), sa.func.substr(b.text, 1, 2 * SAID)), else_=None) if fronts else sa.null()).label("begins"),
            (b.comes if fronts else sa.null()).label("comes"),
            (sa.case((b.front.is_not(None), sa.func.coalesce(b.lines, typed) if lines_ready() else typed), else_=None) if fronts else sa.null()).label("lines"))


#: WHAT A PICTURE OF WORDS IN FRONT STANDS ON, where that is not the drawing's own ground: the evening's sky, as it is once it is night
#: (lib/evening.js `edge` at 1; verify_bloobfront holds the two together). A CSS background, for a host that puts a card in a box of another shape.
GROUNDS = {"evening": "linear-gradient(rgb(21,15,62),rgb(36,24,100) 56%,rgb(59,38,150))"}


def in_front(who, front):
    """What is kept of which side is in front, as a page is told: "bloob", "alone" or None. (Words that are just for their maker are in front of nobody.)"""
    return front if who == "all" and front in ("bloob", "alone") else None


def says(begins):
    """How a Bloob in front begins, on one line, for somebody who can't see it; None for nothing said."""
    text = " ".join((begins or "").split())
    if len(text) > SAID:
        cut = text[:SAID]
        text = (cut[:cut.rindex(" ")] if " " in cut else cut).rstrip(",;:- ") + "\u2026"
    return text or None


def bloob_told(post, viewer_id):
    """What the link page is told of a post's words (skribl_player.html):
    `bloob`, as bloob_shown says it, whether the drawing is wrapped in paper,
    its ground where it is a plain colour, where its maker's name stands, which side is in front and how that
    begins. Empty where there is nothing for this viewer to be told."""
    if not bloobs_ready():
        return {}
    row = session().query(*columns()).filter(SkriblPostBloob.post_id == post.id).first()
    shown = row and bloob_shown(post, row.who, viewer_id)
    if not shown:
        return {}
    wrapped = papers_ready() and session().query(SkriblPostPaper.post_id).filter_by(post_id=post.id).first() is not None
    ground = post.ground if isinstance(post.ground, str) and _HEX.fullmatch(post.ground) else None
    front = in_front(row.who, row.front)
    return {"bloob": shown, "bloob_wrapped": wrapped, "bloob_ground": ground, "name_at": place_of(row.place),
            "bloob_front": front, "bloob_says": says(row.begins) if front else None}


def bloob_for(public_id, viewer_id):
    """(post, words) for the person looking, the drawing left in the database:
    the one reader. (None, None) for a post that is not there or that they may
    not see; (post, None) for one with no words, and for one whose words are
    just for its maker, to anybody who is not: the same answer, so nobody is
    told there is one.

    Its maker is handed all of it, who it is for, where their name stands, which
    side is in front and the look to open it again with; anybody else, the words
    and how they were written."""
    if not isinstance(public_id, str) or not public_id or len(public_id) > 32:
        return None, None
    q = session().query(SkriblPost)
    ready = bloobs_ready()
    if ready:
        q = q.add_entity(SkriblPostBloob).outerjoin(SkriblPostBloob, SkriblPostBloob.post_id == SkriblPost.id)
        q = q.options(*(defer(c) for c, here in ((SkriblPostBloob.place, places_ready), (SkriblPostBloob.front, fronts_ready), (SkriblPostBloob.lines, lines_ready)) if not here()))
    got = q.options(defer(SkriblPost.payload_json)).filter(SkriblPost.public_id == public_id).first()
    post, row = (got if ready else (got, None)) if got is not None else (None, None)
    if post is None or not post.visible_to(viewer_id):
        return None, None
    # (Anything that is not for everybody is its maker's: a word this code does not know opens nothing.)
    if row is None or bloob_shown(post, row.who, viewer_id) is None:
        return post, None
    doc = row.doc_json if isinstance(row.doc_json, dict) else {}
    words = {"v": doc.get("v", 1), "text": row.text}
    if isinstance(doc.get("as"), dict):
        words["as"] = doc["as"]
    if doc.get("comes") in COMES:
        words["comes"] = doc["comes"]
    if _owns(post, viewer_id):
        words["look"] = doc.get("look") or {}
        words["for"] = row.who
        place = place_of(row.place) if places_ready() else None
        if place:
            words["place"] = place
        # (Which side is in front, as it is said to a post and as the sheet asks it: "bloob", or "skribl", the drawing, picked as it was by being left so.)
        words["front"] = "bloob" if fronts_ready() and in_front(row.who, row.front) else "skribl"
    return post, words


def read_bloob(public_id, *, viewer_id=None):
    """A HOST'S SEAM: a post's words as the person looking may read them, or
    None: no such post, one they may not see, one with none, and one whose
    words are its maker's alone, one answer for all four (bloob_for). A host
    that makes a new post of an old one (its maker's own) has them here, with
    the look they are opened again with."""
    return bloob_for(public_id, viewer_id)[1]


# ---- Found ------------------------------------------------------------------

#: A SEARCH READS WORDS AS SOMEBODY REMEMBERS THEM, in a Bloob and in what is
#: asked alike. These are put aside: a phone's keyboard curls an apostrophe, a
#: desk's leaves it straight, somebody in a hurry leaves it out, and a line may
#: be asked for in quotation marks...
_ASIDE = "'\u2019\u2018\"\u201c\u201d"
#: ...and each of these is only a space between two words: nobody remembers a
#: poem's commas, or where its lines ended.
_GAPS = "\n\t\u00a0\u2028,.;:!?\u2026-\u2013\u2014()"
#: How much of a long line a result shows before what was found, and in all.
_LEAD, _SHOWN = 28, 160


def _asked(q):
    """The words of a search, as those of a Bloob are read by one."""
    return "".join(" " if c in _GAPS else c for c in str(q or "") if c not in _ASIDE).split()


def remembered(q):
    """The pattern of a search in a Bloob, for the database that finds it and for the page that shows where; "" where nothing is asked."""
    aside, gap = f"[{re.escape(_ASIDE)}]*", f"[\\s{re.escape(_ASIDE + _GAPS)}]+"
    return gap.join(aside.join(map(letter, letters(w))) for w in _asked(q))


def search_bloobs(q, *, viewer_id=None, link_only=False):
    """WHAT A BLOOB SAYS, FOUND (FUTURE.md 6az, step 5): the drawings whose
    own words hold `q`, as a SUBQUERY for a host to join to its own posts, so
    its search is one query on its own rows, by its own rules, paged by its
    own cursor. One row per drawing: its public id as `skribl_id`, `text` (all
    its words; bloob_line says which of them were found) and `just_me`.

    NEVER ONE THAT IS JUST FOR ITS MAKER, EXCEPT TO ITS MAKER: `viewer_id` is
    the person looking, as the host hands Skribl its current user id, or None
    for nobody, and `just_me` is True on those of theirs, so a page can say
    that nobody else is shown it. For anybody else there is no row, and
    nothing says that there might have been.

    link_only   of the ones that go with their drawing, the link-only
                (unlisted) ones too, and not only the public: FOR A HOST THAT
                JOINS THEM TO POSTS OF ITS OWN, whose rows say who is shown a
                post. In no list otherwise: that is what link-only is.

    What is private, or a host holds back, is its maker's alone. (A drawing
    that was changed has its words on its newest version: move_bloob.)
    describe_posts, for the ones a host shows, applies the visibility policy
    as every read does.

    HOW IT READS THEM: as somebody remembers them. `q` anywhere, in any case
    and with any accents (finding.py), whatever commas, dashes and line ends
    there are between its words, its apostrophes put aside (_ASIDE, _GAPS).
    Nothing asked finds nothing, and so does a site where the table is not
    there.

        said = skribl.search_bloobs("the moss", viewer_id=me.id, link_only=True)
        rows = (sa.select(Post, said.c.text, said.c.just_me)
                .join(said, said.c.skribl_id == Post.skribl_id)
                .order_by(Post.created_at.desc()))
    """
    p, b, like = SkriblPost, SkriblPostBloob, remembered(q)
    if not like or not bloobs_ready():      # (the same three columns, and no row: the table is not named where it is not there)
        return (sa.select(p.public_id.label("skribl_id"), p.public_id.label("text"), sa.false().label("just_me"))
                .where(sa.false()).subquery("skribl_bloobs_found"))
    own = p.user_id == normalise_user_id(viewer_id) if viewer_id is not None else sa.false()
    listed = p.visibility.in_(("public", "unlisted") if link_only else ("public",))
    return (sa.select(p.public_id.label("skribl_id"), b.text.label("text"), (b.who != "all").label("just_me"))
            .join(b, b.post_id == p.id)
            .where(b.text.regexp_match(like), sa.or_(own, sa.and_(b.who == "all", listed)))
            .subquery("skribl_bloobs_found"))


def _found(text, q):
    """Where `q` first stands in the words, (start, end), read as search_bloobs
    reads them; None where it does not."""
    like = remembered(q)
    hit = re.search(like, text) if like else None
    return hit.span() if hit else None


def bloob_line(text, q):
    """THE LINE THAT WAS FOUND, for a search's result (search_bloobs):
    {"before", "said", "after"}, which side by side are the line, `said` the
    words as they were written, and "at": [start, end], where those stand in
    the whole, counted as a browser counts (UTF-16), so the page that shows
    the drawing can light them (skribl_inline's `bloob_at`).

    A long line (a story has no lines to break it) is shown from a few words
    before what was found, "\u2026" for the rest; and what was found across
    two has " / " where the first one ended, as a poem is quoted. Where `q` is
    not to be found again, the first line there is, with nothing `said` and
    None for "at"."""
    hit = _found(text, q)
    if hit is None:
        a = b = len(text) - len(text.lstrip())
    else:
        a, b = hit
    end = text.find("\n", b)
    before, after = text[text.rfind("\n", 0, a) + 1:a].lstrip(), text[b:len(text) if end < 0 else end].rstrip()
    if len(before) > _LEAD:
        cut = before[-_LEAD:]
        before = "\u2026" + (cut[cut.index(" ") + 1:] if " " in cut.rstrip() else cut)
    room = max(0, _SHOWN - len(before) - (b - a))
    if len(after) > room:
        cut = after[:room]
        after = (cut[:cut.rindex(" ")] if " " in cut.strip() else cut).rstrip() + "\u2026"
    return {"before": before, "said": re.sub(r"\s*\n\s*", " / ", text[a:b]), "after": after,
            "at": [_units(text[:a]), _units(text[:b])] if hit else None}


def said_for_all(post_ids):
    """{post_id: the words} that everybody who sees each post can read, for
    whoever looks at a report: words can hurt. Never one just for its maker:
    nobody can have reported it, and nobody else is told of it."""
    ids = list(post_ids)
    if not ids or not bloobs_ready():
        return {}
    return dict(session().query(SkriblPostBloob.post_id, SkriblPostBloob.text)
                .filter(SkriblPostBloob.post_id.in_(ids), SkriblPostBloob.who == "all").all())

