"""Your papers: the wrapping papers an artist drew and kept (SkriblPaper).

WRAP, STEP 2 (DECISIONS.md, "Wrap, mocked", answers 2 and 3): the Post
sheet's shelf is New, Yours and Ready-made. A paper drawn with Draw on it
waits under New until the artist taps "Save to your papers"; then it is
theirs, on every device, to wrap any drawing in. Kept with the account
(answer 3), Skribl's own, never a host's; signed out, the editors keep it on
the device and join it to the account at sign-in (lib/wrappaper.js).

LIKE A DRAFT, NOT A POST: nobody but its owner lists, reads or deletes it,
and anybody else's is the same NotFound one that is not there gets. A paper
is not changed once kept: drawing on it again makes a new one (answer 2: "a
ready-made paper drawn on becomes a new paper of yours"), so there is no
overwrite and no conflict to answer.

BOUNDED: SKRIBL_MAX_PAPERS per owner (default 30) and SKRIBL_MAX_PAPER_BYTES
together (default 60 MB). The picture is checked as any image a drawing
carries, the thumbnail as a draft's, the drawing as a draft's payload.

WHERE THE TABLE IS NOT THERE (a host that took this code and has not run the
revision), the list is empty and a save is refused kindly, asked once per
engine as papers.py asks.

NO COMMIT HERE, as everywhere in this package: the host owns the transaction.
"""
import json
import secrets
import weakref

import sqlalchemy as sa

from .core import _env_int
from .drafts import MAX_THUMBNAIL_CHARS, _thumbnail_ok
from .models import SkriblPaper, normalise_user_id, session
from .validation import (MAX_IMAGE_BYTES, _validate_media_data_url,
                         _validate_payload_complexity, _validate_payload_extra,
                         media_refusal)


def max_papers():
    return _env_int("SKRIBL_MAX_PAPERS", 30, minimum=1)


def max_paper_bytes():
    return _env_int("SKRIBL_MAX_PAPER_BYTES", 60 * 1024 * 1024, minimum=64 * 1024)


class PaperRejected(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


class PaperNotFound(Exception):
    message = "Paper not found."
    status = 404


_ready = weakref.WeakKeyDictionary()


def your_papers_ready():
    """Whether skribl_papers exists, asked once per engine on the session's
    own connection (pictures.pictures_ready says why)."""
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
            hit = sa.inspect(conn).has_table(SkriblPaper.__tablename__)
        except Exception:
            hit = False
        try:
            _ready[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def _owner(author_id):
    if author_id is None:
        raise PaperRejected("Sign in to keep your papers with your account.", status=401)
    return normalise_user_id(author_id)


def _summary(p):
    return {"id": p.public_id, "thumbnail": p.thumbnail, "sizeBytes": p.size_bytes,
            "createdAt": p.created_at.isoformat() if p.created_at else None}


def list_papers(author_id):
    """The owner's papers, newest first: each its id and thumbnail, no
    picture and no drawing (the shelf shows tiles; a paper chosen is asked
    for alone)."""
    owner = _owner(author_id)
    if not your_papers_ready():
        return []
    rows = (session().query(SkriblPaper)
            .options(sa.orm.defer(SkriblPaper.picture), sa.orm.defer(SkriblPaper.drawing_json))
            .filter(SkriblPaper.user_id == owner)
            .order_by(SkriblPaper.created_at.desc(), SkriblPaper.id.desc()).all())
    return [_summary(p) for p in rows]


def _find(owner, public_id):
    if not isinstance(public_id, str) or not public_id or len(public_id) > 32 or not your_papers_ready():
        raise PaperNotFound()
    p = session().query(SkriblPaper).filter(SkriblPaper.public_id == public_id).first()
    if p is None or p.user_id != owner:
        raise PaperNotFound()
    return p


def get_paper(author_id, public_id):
    p = _find(_owner(author_id), public_id)
    out = _summary(p)
    out["picture"] = p.picture
    out["drawing"] = p.drawing_json
    return out


def save_paper(author_id, picture, *, thumbnail, drawing=None):
    """Keep a new paper for its owner; its summary."""
    owner = _owner(author_id)
    if not your_papers_ready():
        raise PaperRejected("Papers can't be kept here yet.", status=409)
    if not isinstance(picture, str) or _validate_media_data_url(picture, "image", MAX_IMAGE_BYTES, "picture"):
        raise PaperRejected("The paper's picture could not be used.")
    if (not isinstance(thumbnail, str) or len(thumbnail) > MAX_THUMBNAIL_CHARS
            or not _thumbnail_ok(thumbnail)):
        raise PaperRejected("The paper's tile could not be used.")
    if drawing is not None:
        if not isinstance(drawing, dict):
            raise PaperRejected("The paper's drawing must be a JSON object.")
        error = _validate_payload_complexity(drawing)
        if not error:
            media = media_refusal(drawing, verb="save")
            error = media[0] if media else _validate_payload_extra(drawing)
        if error:
            raise PaperRejected(error)
    size = len(picture) + len(thumbnail) + (len(json.dumps(drawing, separators=(",", ":"))) if drawing else 0)
    s = session()
    count, held = (s.query(sa.func.count(SkriblPaper.id),
                           sa.func.coalesce(sa.func.sum(SkriblPaper.size_bytes), 0))
                   .filter(SkriblPaper.user_id == owner).one())
    if count >= max_papers():
        raise PaperRejected(
            f"You have {count} papers, which is the most there is room for. Delete one to keep another.",
            status=409)
    if held + size > max_paper_bytes():
        raise PaperRejected("Your papers are using all the space they have. Delete one to keep another.",
                            status=409)
    p = SkriblPaper(public_id=secrets.token_urlsafe(12), user_id=owner, picture=picture,
                    thumbnail=thumbnail, drawing_json=drawing, size_bytes=size)
    s.add(p)
    s.flush()
    return _summary(p)


def delete_paper(author_id, public_id):
    p = _find(_owner(author_id), public_id)
    session().delete(p)
    session().flush()
