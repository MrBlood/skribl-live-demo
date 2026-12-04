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

ONE WRITER AT POST TIME, ONE AT WRAP IT AGAIN, THREE READERS:

  * keep_paper(post_id, picture, ground, drawing) -- creation.py, in the
    post's own savepoint.
  * set_paper(post_id, picture, ground, drawing) -- wrapping.py: a new paper,
    or none.
  * paper_for(public_id) -- /s/<id>/paper's one statement;
    paper_recording_for(public_id) -- /s/<id>/paper.json's; the link page's
    own statement reads the ground.
  * drop_paper(post_id) -- deletion.py, beside the pictures.

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), nothing here touches it, asked once per engine as pictures.py asks
(on PostgreSQL one missing-table error aborts the host's whole transaction):
a drawing posted there keeps its paper in its pictures only, and the link page
shows the drawing at rest, as before Wrap. Where the table is there and the
revision that adds the ground and the recording has not run
(paper_draws_ready), a paper is kept and is Still.
"""
import re
import weakref

import sqlalchemy as sa
from sqlalchemy.orm import defer

from .models import SkriblPost, SkriblPostPaper, session

_ready = weakref.WeakKeyDictionary()
_draws = weakref.WeakKeyDictionary()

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


def paper_draws_ready():
    """Whether skribl_post_papers keeps a paper's ground and recording (the
    revision after Wrap, step 3's Before Play), asked once per engine as
    papers_ready asks for the table. Where it does not, a paper is Still."""
    if not papers_ready():
        return False
    try:
        conn = session().connection()
        engine = conn.engine
    except Exception:
        return False
    try:
        hit = _draws.get(engine)
    except TypeError:
        hit = None
    if hit is None:
        try:
            cols = {c["name"] for c in sa.inspect(conn).get_columns(SkriblPostPaper.__tablename__)}
            hit = {"ground", "drawing_json"} <= cols
        except Exception:
            hit = False
        try:
            _draws[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def _row(post_id, picture, ground, drawing):
    if paper_draws_ready():
        return SkriblPostPaper(post_id=post_id, picture=picture, ground=ground, drawing_json=drawing)
    return SkriblPostPaper(post_id=post_id, picture=picture)


def keep_paper(post_id, picture, *, ground=None, drawing=None):
    """Add the row for a post being made, when it is wrapped in paper: its
    picture, and for a paper that draws itself its ground and (one of the
    artist's own) its recording. Flushed with the post by the caller's
    savepoint."""
    if picture and papers_ready():
        session().add(_row(post_id, picture, ground, drawing))


def set_paper(post_id, picture, *, ground=None, drawing=None):
    """Wrap it again: the drawing's new paper, or none (the row goes)."""
    if not papers_ready():
        return
    s = session()
    row = s.get(SkriblPostPaper, post_id)
    if not picture:
        if row is not None:
            s.delete(row)
    elif row is None:
        s.add(_row(post_id, picture, ground, drawing))
    else:
        row.picture = picture
        if paper_draws_ready():
            row.ground, row.drawing_json = ground, drawing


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


def drop_paper(post_id):
    """Delete a post's paper, for deletion.py, before the post itself."""
    if not papers_ready():
        return
    (session().query(SkriblPostPaper)
     .filter(SkriblPostPaper.post_id == post_id)
     .delete(synchronize_session=False))
