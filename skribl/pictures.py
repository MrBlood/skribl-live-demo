"""A drawing's two pictures, kept beside it (SkriblPostPicture).

The owner, Dec 1: "it takes a long time already for the front page to load
because all the drawings take forever to load", and then "Make good decisions
and follow through". Every tile, face, drawn comment and player at rest shows
/s/<id>/poster, and a link unfurls with /s/<id>/card.png. Since the speed check
(Nov 29) both read the picture out of the drawing's payload by its JSON path:
the megabytes stayed in the database, but on PostgreSQL the payload is plain
`json` and every path read re-parses the whole drawing (v309's lesson), so the
bigger the drawing, the slower its picture, however small the picture. On the
live site the biggest drawings' pictures took 0.73 to 0.85 s each, and Home
asks for 54 at once. Kept here, a picture is read alone.

ONE WRITER AT POST TIME, ONE COPY FOR THE DRAWINGS FROM BEFORE, ONE READER:

  * keep_pictures(post, payload) -- creation.py, in the post's own savepoint:
    the payload's `thumbnail` and `thumbnailSmall` as it stores them (a data:
    URL, or an externalising store's URL), so the row and the payload cannot
    disagree.
  * picture_for(public_id, small) -- the poster's one statement: the post with
    its kept row, the payload left in the database.
  * copy_pictures(post, small) -- a drawing from before has no row: the first
    time somebody who may see its picture asks for it, the two keys are read
    out of the payload by their JSON paths (as the poster read them until now)
    and kept. After that, never again. A COMMAND WOULD HAVE TO BE RUN ON THE
    HOST BY HAND and a revision may not read payloads (v309), so the copy
    rides the first ask instead, as a play is counted on a read (views.py):
    in a savepoint of its own, best effort, the host owning the commit. A
    database that refuses the write serves the picture all the same, and says
    so once.
  * drop_pictures(post_id) -- deletion.py, explicitly, beside the media rows
    and the reports; the foreign key's ON DELETE CASCADE is the net.

THE SHARP ONE (the owner, Dec 13: "The resolution on the feed images is poor
compared to what they actually look like. Can that be fixed?"): `large`, the
drawing alone as its card shows it, up to 1600 pixels on its long side, kept
at post time by keep_pictures (never in the payload) where its column is
(large_ready), and read alone by sharp_for for /s/<id>/poster?w=l. A drawing
from before has none: there is nothing to copy it from.

A ROW MEANS "COPIED", whatever it holds: NULL where the drawing has no such
picture, so a drawing with none is not read again either.

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), nothing here touches it: pictures_ready() asks once per engine, as
storage.pending_media_ready does for the same reason (on PostgreSQL one
missing-table error aborts the host's whole transaction), and the poster reads
the payload by its JSON paths as it did before.
"""
import weakref

import sqlalchemy as sa
from flask import current_app
from sqlalchemy.orm import defer

from .core import MAX_CARD_BYTES, _DATA_URL_SHARP_RE
from .mediameta import _strip_data_url
from .models import SkriblPost, SkriblPostPicture, session
from .validation import _validate_media_data_url

# Keyed weakly by engine, as storage._pending_media_ready is: a disposed engine
# does not pin its entry, and two databases in one process each ask their own.
_ready = weakref.WeakKeyDictionary()


def pictures_ready():
    """Whether skribl_post_pictures exists, asked once per engine.

    ASKED ON THE SESSION'S OWN CONNECTION, inside whatever transaction it is
    in: every caller is mid-request, mid-transaction (a post being made, a
    picture being read, a post being deleted). Asked of the engine instead,
    the inspector checks a connection out of the pool and resets it on the
    way back, and where the pool hands out ONE connection (an in-memory
    SQLite database, StaticPool) that reset rolled back the post being made:
    its savepoint gone, then the picture's row refused by its foreign key
    (verify_integration found it, a host on `sqlite://`). A catalogue read
    on the connection in use changes nothing it holds.

    Re-checked only on restart, which every deploy performs: a database that
    gains the table mid-process picks it up on the next start, and until then
    the payload is read as it was.
    """
    try:
        conn = session().connection()
        engine = conn.engine
    except Exception:
        return False
    try:
        hit = _ready.get(engine)
    except TypeError:                                    # unhashable or no weakref
        hit = None
    if hit is None:
        try:
            hit = sa.inspect(conn).has_table(SkriblPostPicture.__tablename__)
        except Exception:
            hit = False
        try:
            _ready[engine] = hit
        except TypeError:
            pass
    return bool(hit)


# Whether skribl_post_pictures keeps the sharp picture (its own revision, after
# v331), asked once per engine as pictures_ready asks for the table.
_large = weakref.WeakKeyDictionary()


def large_ready():
    """Whether skribl_post_pictures has `large`, the sharp picture (the owner,
    Dec 13: "The resolution on the feed images is poor"). Where it does not, a
    sharp picture sent is not kept and every drawing rests on its card."""
    if not pictures_ready():
        return False
    try:
        conn = session().connection()
        engine = conn.engine
    except Exception:
        return False
    try:
        hit = _large.get(engine)
    except TypeError:
        hit = None
    if hit is None:
        try:
            hit = "large" in {c["name"] for c in sa.inspect(conn).get_columns(SkriblPostPicture.__tablename__)}
        except Exception:
            hit = False
        try:
            _large[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def _text(value):
    """A picture as the payload holds it: a non-empty string, or None."""
    return value if isinstance(value, str) and value else None


def clean_sharp(value):
    """The sharp picture as it is kept, or None: a PNG, a JPEG or a WebP (what
    /s/<id>/poster?w=l serves), checked as a card is (its bytes what it says,
    at most MAX_CARD_BYTES), and anything a photo would carry about where it
    was taken is taken off it as from a photo (mediameta). One that fails is
    None, never a refusal: the drawing rests on its card, as every drawing
    did before (creation.py _take_sharp at post time, wrapping.set_post_wrap
    at Wrap it again)."""
    if not isinstance(value, str) or not _DATA_URL_SHARP_RE.match(value.strip()):
        return None
    if _validate_media_data_url(value, "image", MAX_CARD_BYTES, "thumbnailLarge"):
        return None
    return _strip_data_url(value.strip(), "photo")


def _values(card, small, large=None):
    """The row's values, naming only the columns this site keeps. WRITTEN AS
    STATEMENTS, NEVER AS A MODEL OBJECT (papers.py's lesson, Dec 4): the ORM
    names every column the model maps in its INSERT (NULL where unset) and in
    what it loads, and a site that has not run the sharp one's revision has
    no `large`, so every drawing posted there would have been a 500 (found by
    verify_createpost 17 before it shipped)."""
    out = {"card": card, "small": small}
    if large_ready():
        out["large"] = large
    return out


def keep_pictures(post_id, payload, large=None):
    """Add the row for a post being made, from the payload as it is STORED
    (after externalising), and `large`, the sharp picture, which is never in
    the payload (creation.py _take_sharp). In the caller's savepoint, after
    the post is flushed (the row names it). Nothing where the table is not
    there; the sharp one only where its column is (_values)."""
    if not pictures_ready():
        return
    payload = payload if isinstance(payload, dict) else {}
    session().execute(sa.insert(SkriblPostPicture.__table__).values(
        post_id=post_id, **_values(_text(payload.get("thumbnail")), _text(payload.get("thumbnailSmall")),
                                   _text(large))))


def set_pictures(post_id, card, small=None, large=None):
    """Wrap it again (wrapping.set_post_wrap): the drawing's pictures, its
    card, its small one and its sharp one, replaced, its row made where it
    has none; a sharp one not sent, or not fit (clean_sharp), is none, since
    the old one shows the old wrap. Named columns only (_values)."""
    s, t = session(), SkriblPostPicture.__table__
    mine = t.c.post_id == post_id
    vals = _values(card, small or None, clean_sharp(large))
    if s.execute(sa.select(t.c.post_id).where(mine)).first() is None:
        s.execute(sa.insert(t).values(post_id=post_id, **vals))
    else:
        s.execute(sa.update(t).where(mine).values(**vals))


def _by_path(small):
    """The payload's picture by its JSON path, read in the database: the
    small one where there is one (else the card: one coalesce), or the card."""
    picture = SkriblPost.payload_json["thumbnail"].as_string()
    if small:
        picture = sa.func.coalesce(SkriblPost.payload_json["thumbnailSmall"].as_string(), picture)
    return picture


def sharp_for(public_id):
    """(post, the sharp picture or None) for /s/<id>/poster?w=l, in one
    statement, the payload left in the database; (None, None) for a post that
    is not there. A drawing with no sharp picture answers None, never its
    card: a page asks for it only where describe_posts said there is one
    (`sharp`), and lays it whole, where a card would show its margins and a
    cut of the mark under the drawing; the route stands the blank in."""
    s = session()
    if not large_ready():
        post = (s.query(SkriblPost).options(defer(SkriblPost.payload_json))
                .filter(SkriblPost.public_id == public_id).first())
        return post, None
    got = (s.query(SkriblPost, SkriblPostPicture.large)
           .outerjoin(SkriblPostPicture, SkriblPostPicture.post_id == SkriblPost.id)
           .options(defer(SkriblPost.payload_json))
           .filter(SkriblPost.public_id == public_id).first())
    if got is None:
        return None, None
    return got[0], got[1]


def picture_for(public_id, small=False):
    """(post, picture, kept) for /s/<id>/poster and /s/<id>/card.png, in one
    statement, the payload left in the database.

    kept is True when the post's row was there (picture is from it: its
    small one where it has one, else its card); False when the table is
    there and this drawing has not been copied yet (picture is None: nothing
    is read before the caller has asked whether this viewer may see it); None
    where the table is not there, and the picture is read by its JSON path,
    as it was before. (None, None, None) for a post that is not there.
    """
    s = session()
    if pictures_ready():
        got = (s.query(SkriblPost, SkriblPostPicture.post_id, SkriblPostPicture.card,
                       SkriblPostPicture.small)
               .outerjoin(SkriblPostPicture, SkriblPostPicture.post_id == SkriblPost.id)
               .options(defer(SkriblPost.payload_json))
               .filter(SkriblPost.public_id == public_id).first())
        if got is None:
            return None, None, None
        post, kept_id, card, small_one = got
        if kept_id is None:
            return post, None, False
        return post, (small_one if small and small_one is not None else card), True
    got = (s.query(SkriblPost, _by_path(small))
           .options(defer(SkriblPost.payload_json))
           .filter(SkriblPost.public_id == public_id).first())
    if got is None:
        return None, None, None
    return got[0], got[1], None


def copy_pictures(post, small=False):
    """A drawing from before: read its two pictures out of its payload by
    their JSON paths, keep them, and return the one asked for (the small one
    where there is one, else the card). Called only after the viewer's
    visibility check, so a refused ask reads nothing.

    The write is best effort and never the reader's cost, as a play's count
    is (views.count_view): in a savepoint of its own, so a lost race (two
    first asks at once: the second one's insert meets the first one's row)
    or a database that will not take the write unwinds the copy alone and
    the picture is served all the same. Said once per app in the log.
    """
    s = session()
    got = (s.query(SkriblPost.payload_json["thumbnail"].as_string(),
                   SkriblPost.payload_json["thumbnailSmall"].as_string())
           .filter(SkriblPost.id == post.id).first())
    card, small_one = (_text(got[0]), _text(got[1])) if got is not None else (None, None)
    if got is not None:
        try:
            with s.begin_nested():
                # A statement naming its columns (_values: no sharp one, a
                # drawing from before has none to copy).
                s.execute(sa.insert(SkriblPostPicture.__table__).values(post_id=post.id, card=card, small=small_one))
        except sa.exc.SQLAlchemyError as exc:
            try:
                ext = current_app.extensions.setdefault("skribl", {})
                if not ext.get("picture_copy_warned"):
                    ext["picture_copy_warned"] = True
                    current_app.logger.warning(
                        "skribl: a drawing's pictures could not be kept beside it (%s); its "
                        "picture was served from the drawing instead. Said once.",
                        type(exc).__name__)
            except Exception:                           # pragma: no cover
                pass
    return small_one if small and small_one is not None else card


def drop_pictures(post_id):
    """Delete a post's row, for deletion.py, before the post itself.
    Nothing where the table is not there."""
    if not pictures_ready():
        return
    (session().query(SkriblPostPicture)
     .filter(SkriblPostPicture.post_id == post_id)
     .delete(synchronize_session=False))
