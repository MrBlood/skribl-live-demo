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

ONE WRITER AT POST TIME, ONE AT WRAP IT AGAIN, ONE READER:

  * keep_paper(post_id, picture) -- creation.py, in the post's own savepoint.
  * set_paper(post_id, picture) -- wrapping.py: a new paper, or none.
  * paper_for(public_id) -- the route's one statement.
  * drop_paper(post_id) -- deletion.py, beside the pictures.

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), nothing here touches it, asked once per engine as pictures.py asks
(on PostgreSQL one missing-table error aborts the host's whole transaction):
a drawing posted there keeps its paper in its pictures only, and the link page
shows the drawing at rest, as before Wrap.
"""
import weakref

import sqlalchemy as sa

from .models import SkriblPost, SkriblPostPaper, session

_ready = weakref.WeakKeyDictionary()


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


def keep_paper(post_id, picture):
    """Add the row for a post being made, when it is wrapped in paper.
    Flushed with the post by the caller's savepoint."""
    if picture and papers_ready():
        session().add(SkriblPostPaper(post_id=post_id, picture=picture))


def set_paper(post_id, picture):
    """Wrap it again: the drawing's new paper, or none (the row goes)."""
    if not papers_ready():
        return
    s = session()
    row = s.get(SkriblPostPaper, post_id)
    if not picture:
        if row is not None:
            s.delete(row)
    elif row is None:
        s.add(SkriblPostPaper(post_id=post_id, picture=picture))
    else:
        row.picture = picture


def paper_for(public_id):
    """(post, picture) for /s/<id>/paper in one statement, the payload left
    in the database; picture is None where the drawing has no paper (or the
    table is not there). (None, None) for a post that is not there."""
    from sqlalchemy.orm import defer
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


def drop_paper(post_id):
    """Delete a post's paper, for deletion.py, before the post itself."""
    if not papers_ready():
        return
    (session().query(SkriblPostPaper)
     .filter(SkriblPostPaper.post_id == post_id)
     .delete(synchronize_session=False))
