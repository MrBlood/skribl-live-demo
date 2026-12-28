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
      "for":   "all" or "me" }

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
  * said_for_all(post_ids)     the words everybody can read, for a report

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), nothing here touches it, asked once per engine as papers.py asks. A
post made there keeps no words, and nothing in its answer says it does
(kept_for), so an editor goes on keeping them itself: nothing is said to be
posted that is not.
"""
import json
import re
import weakref

import sqlalchemy as sa
from sqlalchemy.orm import defer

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
WHO = ("all", "me")

_STYLES = ("yours", "skribl", "blooby", "print", "script")
_SIDES = ("left", "center", "right")
_HEX = re.compile(r"#[0-9a-fA-F]{6}")
#: What a text holds that is no letter of any: a control character of a paste
#: (its lines and its tabs apart), which one database will not keep and no
#: screen can show.
_CONTROL = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f]")
_ready = weakref.WeakKeyDictionary()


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
                        for line in one)):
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
    return {"page": page, "cap": cap, "pace": pace, "pens": [[_color(p[0]), p[1], p[2]] for p in pens],
            "letters": letters, "lines": out}


def check_bloob(said):
    """What a post was handed for its words, as it will be kept: {"text",
    "for", "doc"}, or None where there are no words in it. BloobRefused, in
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
    way = _writing(said.get("as"), text)
    if way is not None:
        try:
            if len(json.dumps(way, separators=(",", ":"), allow_nan=False)) <= MAX_BYTES:
                doc["as"] = way
        except (TypeError, ValueError):
            pass
    return {"text": text, "for": who, "doc": doc}


# ---- Kept, moved, let go ----------------------------------------------------

def keep_bloob(post_id, got):
    """The words of a post being made (check_bloob's), in the caller's
    savepoint, after the post is flushed. Answers who they are for once they
    are kept; None where there are none, or no table here (the header)."""
    if not got or not bloobs_ready():
        return None
    session().execute(sa.insert(SkriblPostBloob.__table__).values(
        post_id=post_id, text=got["text"], doc_json=got["doc"], who=got["for"]))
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


def bloob_told(post, viewer_id):
    """What the link page is told of a post's words (skribl_player.html):
    `bloob`, as bloob_shown says it, whether the drawing is wrapped in paper,
    and its ground where it is a plain colour. Empty where there is nothing
    for this viewer to be told."""
    if not bloobs_ready():
        return {}
    row = session().query(SkriblPostBloob.who).filter_by(post_id=post.id).first()
    shown = row and bloob_shown(post, row.who, viewer_id)
    if not shown:
        return {}
    wrapped = papers_ready() and session().query(SkriblPostPaper.post_id).filter_by(post_id=post.id).first() is not None
    ground = post.ground if isinstance(post.ground, str) and _HEX.fullmatch(post.ground) else None
    return {"bloob": shown, "bloob_wrapped": wrapped, "bloob_ground": ground}


def bloob_for(public_id, viewer_id):
    """(post, words) for the person looking, the drawing left in the database:
    the one reader. (None, None) for a post that is not there or that they may
    not see; (post, None) for one with no words, and for one whose words are
    just for its maker, to anybody who is not: the same answer, so nobody is
    told there is one.

    Its maker is handed all of it, who it is for and the look to open it again
    with; anybody else, the words and how they were written."""
    if not isinstance(public_id, str) or not public_id or len(public_id) > 32:
        return None, None
    q = session().query(SkriblPost)
    ready = bloobs_ready()
    if ready:
        q = q.add_entity(SkriblPostBloob).outerjoin(SkriblPostBloob, SkriblPostBloob.post_id == SkriblPost.id)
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
    if _owns(post, viewer_id):
        words["look"] = doc.get("look") or {}
        words["for"] = row.who
    return post, words


def read_bloob(public_id, *, viewer_id=None):
    """A HOST'S SEAM: a post's words as the person looking may read them, or
    None: no such post, one they may not see, one with none, and one whose
    words are its maker's alone, one answer for all four (bloob_for). A host
    that makes a new post of an old one (its maker's own) has them here, with
    the look they are opened again with."""
    return bloob_for(public_id, viewer_id)[1]


def said_for_all(post_ids):
    """{post_id: the words} that everybody who sees each post can read, for
    whoever looks at a report: words can hurt. Never one just for its maker:
    nobody can have reported it, and nobody else is told of it."""
    ids = list(post_ids)
    if not ids or not bloobs_ready():
        return {}
    return dict(session().query(SkriblPostBloob.post_id, SkriblPostBloob.text)
                .filter(SkriblPostBloob.post_id.in_(ids), SkriblPostBloob.who == "all").all())

