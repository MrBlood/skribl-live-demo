"""A drawing's wrapping paper, kept beside it (SkriblPostPaper).

WRAP, STEP 2 (DECISIONS.md, "Wrap, mocked", answer 2): the artist wraps the
drawing in paper, a ready-made one or their own, and says how see-through it
is. What shows before Play is then the paper over the drawing (or over its
wrapped moment, or page). Two halves, each where it is read:

  * `wrap.paper` in the stored drawing: `{ "see": 0..100 }`, how see-through
    (0 solid), and `"ready": <name>` when it is one of Skribl's ready-made
    papers. Checked by wrapping.check_wrap with the rest of the wrap.
  * The paper's picture, alone, stretched to the drawing's shape: here, one
    row per wrapped drawing, so neither the listing nor a play of the
    drawing carries it. The link page asks for it alone (/s/<id>/paper);
    every tile, card and unfurl already shows the paper, because the
    drawing's two pictures (pictures.py) are made with it on.

A PAPER THAT DRAWS ITSELF (Wrap, step 3; "Wrap, mocked", answer 6: Before
Play, Still or Draws itself) keeps two more things in its row, both NULL for
a Still paper: its `ground`, the colour it was drawn on, which the link page
shows at once (read in the statement it already makes for the post), and,
for one of the artist's own, its recording (`drawing_json`), which the link
page asks for alone (/s/<id>/paper.json). A ready-made paper's recording is
Skribl's own (static/papers/<name>.json). `"before": "draws"` in the stored
wrap says which it is (wrapping.check_paper).

WHAT A CARD KNOWS OF IT AT REST (Wrap, step 3, on a card): its `see` and
`ready`, copied from the drawing's `wrap.paper` as stored, so a card, which
shows its drawing without fetching it, can draw a solid paper that draws
itself on its ground, and let one the drawing shows through rest finished
(describing.describe_posts hands them over).

THE GIFT'S TUNE (Wrap, step 4; "Wrap, mocked", answers 9 and 10): the song
the gift plays as its paper comes off, a data: URL in its `tune`, checked by
wrapping.check_tune; NULL for a paper that plays none. It belongs to this
wrap, so the same paper plays different songs on different drawings, and the
drawing's `wrap.paper` says `"tune": true` where it is kept. The players ask
for it alone (/s/<id>/paper/tune) when the gift is opened; a card knows it is
there from describe_posts.

ONE WRITER AT POST TIME, ONE AT WRAP IT AGAIN, THREE READERS:

  * keep_paper(post_id, picture, ground, drawing, stored) -- creation.py, in
    the post's own savepoint.
  * set_paper(post_id, picture, ground, drawing, stored) -- wrapping.py: a new
    paper, or none.
  * paper_for(public_id) -- /s/<id>/paper's one statement;
    paper_recording_for(public_id) -- /s/<id>/paper.json's;
    paper_tune_for(public_id) -- /s/<id>/paper/tune's; the link page's own
    statement reads the ground.
  * drop_paper(post_id) -- deletion.py, beside the pictures.

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), nothing here touches it, asked once per engine as pictures.py asks
(on PostgreSQL one missing-table error aborts the host's whole transaction):
a drawing posted there keeps its paper in its pictures only, and the link page
shows the drawing at rest, as before Wrap. Where the table is there and the
revision that adds the ground and the recording has not run
(paper_draws_ready), a paper is kept and is Still; where the one after it has
not (paper_rest_ready), every paper rests finished on a card; and where the
one that adds the tune has not (paper_tune_ready), a paper plays no tune; and
where the one that keeps how it comes off has not (paper_off_ready), no
Gallery tile turns its paper's corner back. The row is written naming only
the columns the site keeps (verify_createpost 14).
"""
import re
import weakref

import sqlalchemy as sa
from sqlalchemy.orm import defer

from .models import SkriblPost, SkriblPostPaper, session

# HOW THE PAPER COMES OFF ("Wrap, mocked", 5): the artist's pick, Peel until
# they choose, so a paper that names none comes off by peeling and a post
# carries `off` only for the other three (lib/wrappaper.js json(); the link
# page's lib/wrapopen.js plays it). Here, beside the store that keeps it
# (`comes_off`), so this module reads it without importing wrapping.py, which
# imports this one; wrapping.check_paper holds a post to it.
PAPER_OFF = ("lift", "slide", "peel", "unwrap")

_ready = weakref.WeakKeyDictionary()
_draws = weakref.WeakKeyDictionary()
_rests = weakref.WeakKeyDictionary()
_tunes = weakref.WeakKeyDictionary()
_offs = weakref.WeakKeyDictionary()

# A paper's ground as kept and as the link page is handed it: one colour,
# #rrggbb, so it can go straight into the page's first paint.
GROUND_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def papers_ready():
    """Whether skribl_post_papers exists, asked once per engine on the
    session's own connection (pictures.pictures_ready says why)."""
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
            hit = sa.inspect(conn).has_table(SkriblPostPaper.__tablename__)
        except Exception:
            hit = False
        try:
            _ready[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def _columns(cache, names):
    # Whether the table has these columns, asked once per engine as
    # papers_ready asks for the table.
    if not papers_ready():
        return False
    try:
        conn = session().connection()
        engine = conn.engine
    except Exception:
        return False
    try:
        hit = cache.get(engine)
    except TypeError:
        hit = None
    if hit is None:
        try:
            cols = {c["name"] for c in sa.inspect(conn).get_columns(SkriblPostPaper.__tablename__)}
            hit = set(names) <= cols
        except Exception:
            hit = False
        try:
            cache[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def paper_draws_ready():
    """Whether skribl_post_papers keeps a paper's ground and recording (the
    revision after Wrap, step 3's Before Play), asked once per engine as
    papers_ready asks for the table. Where it does not, a paper is Still."""
    return _columns(_draws, ("ground", "drawing_json"))


def paper_rest_ready():
    """Whether skribl_post_papers keeps what a card knows of a paper at rest,
    its `see` and `ready` (the revision after paper_draws_ready's), asked the
    same way. Where it does not, every paper rests finished on a card."""
    return _columns(_rests, ("see", "ready"))


def paper_tune_ready():
    """Whether skribl_post_papers keeps the gift's tune (Wrap, step 4's
    revision), asked the same way. Where it does not, a paper plays none."""
    return _columns(_tunes, ("tune",))


def paper_off_ready():
    """Whether skribl_post_papers keeps how a paper comes off (the revision
    after the tune's: the Gallery's turned corner), asked the same way. Where
    it does not, no tile turns its paper's corner back."""
    return _columns(_offs, ("comes_off",))


def _rest(paper):
    # The stored wrap.paper's see and ready (wrapping.check_paper made them),
    # or None for either that is not there.
    if not isinstance(paper, dict):
        return None, None
    see, ready = paper.get("see", 0), paper.get("ready")
    return (see if type(see) is int and 0 <= see <= 100 else None,
            ready if isinstance(ready, str) and 0 < len(ready) <= 16 else None)


def _off(paper):
    # How the stored wrap.paper comes off: its `off`, Peel where it names
    # none (wrapping.check_paper keeps `off` for the other three alone).
    off = paper.get("off") if isinstance(paper, dict) else None
    return off if off in PAPER_OFF else "peel"


def _values(picture, ground, drawing, stored, tune):
    # The row's values, naming only the columns this site keeps. Written as
    # statements, never as a model object: the ORM names every column the
    # model maps in its INSERT (NULL where unset) and in what it loads, and a
    # site that has run only the table's own revision has no `ground`, so
    # every paper posted there was a 500.
    out = {"picture": picture}
    if paper_draws_ready():
        out["ground"], out["drawing_json"] = ground, drawing
    if paper_rest_ready():
        out["see"], out["ready"] = _rest(stored)
    if paper_tune_ready():
        out["tune"] = tune or None
    if paper_off_ready():
        out["comes_off"] = _off(stored)
    return out


def keep_paper(post_id, picture, *, ground=None, drawing=None, stored=None, tune=None):
    """Add the row for a post being made, when it is wrapped in paper: its
    picture, for a paper that draws itself its ground and (one of the
    artist's own) its recording, what a card knows of it at rest and how it
    comes off, from `stored`, the drawing's wrap.paper as stored, and the
    gift's tune. In the caller's savepoint, after the post is flushed (the
    row names it)."""
    if picture and papers_ready():
        session().execute(sa.insert(SkriblPostPaper.__table__)
                          .values(post_id=post_id, **_values(picture, ground, drawing, stored, tune)))


def set_paper(post_id, picture, *, ground=None, drawing=None, stored=None, tune=None):
    """Wrap it again: the drawing's new paper and its tune, or none (the row
    goes)."""
    if not papers_ready():
        return
    s, t = session(), SkriblPostPaper.__table__
    mine = t.c.post_id == post_id
    if not picture:
        s.execute(sa.delete(t).where(mine))
    elif s.execute(sa.select(t.c.post_id).where(mine)).first() is None:
        s.execute(sa.insert(t).values(post_id=post_id, **_values(picture, ground, drawing, stored, tune)))
    else:
        s.execute(sa.update(t).where(mine).values(**_values(picture, ground, drawing, stored, tune)))


def paper_for(public_id):
    """(post, picture) for /s/<id>/paper in one statement, the payload left
    in the database; picture is None where the drawing has no paper (or the
    table is not there). (None, None) for a post that is not there."""
    s = session()
    if not papers_ready():
        post = (s.query(SkriblPost).options(defer(SkriblPost.payload_json))
                .filter(SkriblPost.public_id == public_id).first())
        return post, None
    got = (s.query(SkriblPost, SkriblPostPaper.picture)
           .outerjoin(SkriblPostPaper, SkriblPostPaper.post_id == SkriblPost.id)
           .options(defer(SkriblPost.payload_json))
           .filter(SkriblPost.public_id == public_id).first())
    if got is None:
        return None, None
    return got[0], got[1]


def paper_recording_for(public_id):
    """(post, recording) for /s/<id>/paper.json, the drawing's own payload left
    in the database: the recording one of the artist's own papers draws itself
    from, or None where there is none. (None, None) for a post not there."""
    s = session()
    if not paper_draws_ready():
        post = (s.query(SkriblPost).options(defer(SkriblPost.payload_json))
                .filter(SkriblPost.public_id == public_id).first())
        return post, None
    got = (s.query(SkriblPost, SkriblPostPaper.drawing_json)
           .outerjoin(SkriblPostPaper, SkriblPostPaper.post_id == SkriblPost.id)
           .options(defer(SkriblPost.payload_json))
           .filter(SkriblPost.public_id == public_id).first())
    if got is None:
        return None, None
    return got[0], got[1]


def paper_tune_for(public_id):
    """(post, tune) for /s/<id>/paper/tune, the drawing's own payload left in
    the database: the gift's tune, or None where the paper plays none (or
    this site keeps none). (None, None) for a post not there."""
    s = session()
    if not paper_tune_ready():
        post = (s.query(SkriblPost).options(defer(SkriblPost.payload_json))
                .filter(SkriblPost.public_id == public_id).first())
        return post, None
    got = (s.query(SkriblPost, SkriblPostPaper.tune)
           .outerjoin(SkriblPostPaper, SkriblPostPaper.post_id == SkriblPost.id)
           .options(defer(SkriblPost.payload_json))
           .filter(SkriblPost.public_id == public_id).first())
    if got is None:
        return None, None
    return got[0], got[1]


def drop_paper(post_id):
    """Delete a post's paper, for deletion.py, before the post itself."""
    if not papers_ready():
        return
    (session().query(SkriblPostPaper)
     .filter(SkriblPostPaper.post_id == post_id)
     .delete(synchronize_session=False))
