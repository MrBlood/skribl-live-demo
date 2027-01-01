"""Drafts saved to the author's account (v316).

The owner's words: "a way to save skribl drafts (not on my machine as a file),
so I could just click the pen to add a skribl to the post, load the saved
skribl, then add it to post." A draft is the editor's own draft serialisation
(the object a .skribl backup holds) stored against a signed-in author.

WHAT A DRAFT IS NOT. It is not a post: no share link, no player, no listing, no
visibility. Nobody but its author can list, read, overwrite or delete it, and
every refusal of somebody else's draft is the same NotFound a missing one gets,
so the routes cannot leak which ids exist.

THE SAME BOUNDS A POST HAS. A draft passes the three payload checks a post
passes (structure, media, everything else), because a draft is a post that has
not happened yet and the column it lands in is the same kind of column. On top
of that, SKRIBL_MAX_DRAFTS per author (default 100 since Dec 12: room for a
Studio, the owner's "All yes"; 25 before), because drafts carry their
photo and music inline and would otherwise grow without anyone noticing.

NO COMMIT HERE, as everywhere in this package: the host owns the transaction
(docs/INTEGRATION.md, "Transaction ownership").
"""
import base64
import binascii
import copy
import hashlib
import json
import re
import secrets
from datetime import datetime, timezone

import sqlalchemy as sa

from .core import MAX_CARD_BYTES, MAX_TITLE_CHARS, _env_int
from .creation import SkriblRejected
from .deletion import SkriblNotFound, take_newest
from .describing import read_payload
from .models import SkriblDraft, SkriblPost, normalise_user_id, session
from .bloobs import bloob_for, only_words, remembered
from .pictures import picture_for
from .studiolink import page_studio
from .validation import (MAX_AUDIO_BYTES, MAX_IMAGE_BYTES, _media_words, _payload_kind, _payload_line,
                         _payload_pages, _payload_sittings, _validate_media_data_url,
                         _validate_payload_complexity, _validate_payload_extra,
                         media_refusal)
from .wrapping import MAX_TUNE_BYTES

DRAFT_KINDS = ("pad", "flip")
# A list thumbnail, not a picture: a JPEG data URL a few kilobytes long. The
# cap refuses anything that is clearly not that.
MAX_THUMBNAIL_CHARS = 200_000


def max_drafts():
    """How many drafts one person may keep (SKRIBL_MAX_DRAFTS, 100 unless a
    site sets it). A HOST'S SEAM TOO (skribl.__all__; M4, the owner's "Yes",
    Dec 19): a page of the host's that lists a person's drafts (list_drafts)
    can say, near it, how many more fit, as the Skribl site's Studio says "92
    of 100 drafts" from ten short of it. Reads the setting only."""
    return _env_int("SKRIBL_MAX_DRAFTS", 100, minimum=1)


def full_words():
    """WHAT A SAVE PAST THE LIMIT SAYS (M4, the owner's "Yes", Dec 19: one
    voice for one wall, and it names the ways out): where the person's host
    keeps a Studio for them (studiolink, the ☰'s Studio), the Studio's own
    words, Release among the ways out (a released piece's draft goes, so it
    makes room as a deletion does); with none, Skribl's alone."""
    if page_studio():
        return "Your Studio is full. Release a piece, or delete one, to make room for this one."
    return "Your drafts are full. Delete one to make room for this one."


def max_draft_bytes():
    """One author's drafts together (v317, security review). The count cap
    alone let 25 drafts of the full payload size sit in the database -- about
    625 MB for one account. 200 MB is ten drafts at the post-size ceiling and
    hundreds of ordinary ones."""
    return _env_int("SKRIBL_MAX_DRAFT_BYTES", 200 * 1024 * 1024, minimum=64 * 1024)


# A thumbnail is shown in an <img>, so an SVG could not run there -- but it is
# stored for the author and could be anything that starts "data:image/". Only
# the three raster types the editors make, their bytes checked, as posts do.
_THUMB = re.compile(r"^data:image/(jpeg|png|webp);base64,([A-Za-z0-9+/]+={0,2})$")
_THUMB_MAGIC = {"jpeg": (b"\xff\xd8\xff",), "png": (b"\x89PNG\r\n\x1a\n",), "webp": (b"RIFF",)}
_PNG_END = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def _thumbnail_ok(thumbnail):
    """WHOLE, NOT ONLY ITS FIRST BYTES (the PRE-331 review's 11): the check
    decoded the first 48 bytes, so a PNG cut off after its signature (26
    bytes, the reviewer's) was stored. A thumbnail is made by an editor's
    canvas and is always whole, so it is decoded whole (it is at most
    MAX_THUMBNAIL_CHARS) and must end as its kind ends: a PNG its IEND chunk
    after an IHDR first, a JPEG its end-of-image marker, a WebP the length
    its RIFF header states. A post's image is held to less on purpose
    (validation.py: an unreadable header is accepted there); a draft's
    thumbnail is only ever ours."""
    m = _THUMB.match(thumbnail)
    if not m:
        return False
    try:
        raw = base64.b64decode(m.group(2), validate=True)
    except (binascii.Error, ValueError):
        return False
    kind = m.group(1)
    if not raw.startswith(_THUMB_MAGIC[kind]):
        return False
    if kind == "png":
        return raw[12:16] == b"IHDR" and raw.endswith(_PNG_END)
    if kind == "jpeg":
        return raw.endswith(b"\xff\xd9")
    return raw[8:12] == b"WEBP" and int.from_bytes(raw[4:8], "little") + 8 == len(raw)


def _one_save_at_a_time(owner):
    """ONE SAVE AT A TIME PER AUTHOR (the PRE-331 review's 2). A save reads
    the author's draft count and bytes, then writes, and nothing held the
    two together: on PostgreSQL saves at once could each see room for one
    more and all write. verify_postgres measured it: twelve 40 KB saves at
    once under a budget one fits stored two to four. A transaction-scoped
    advisory lock keyed on the author, as ratelimit takes on a poster, makes
    each save's reads and write one step; it is held on the host's session
    until the request commits, so the next save counts this one. Taken after
    the drawing is validated, so the slow part does not queue. On SQLite the
    file's one writer already serialises the writes."""
    s = session()
    if s.get_bind().dialect.name != "postgresql":
        return
    n = int.from_bytes(hashlib.sha256(("skribl-drafts:" + str(owner)).encode()).digest()[:8], "big", signed=True)
    s.execute(sa.text("SELECT pg_advisory_xact_lock(:n)"), {"n": n})


class DraftRejected(Exception):
    def __init__(self, message, status=400, detail=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.detail = detail   # as SkriblRejected's: the field's version


class DraftConflict(DraftRejected):
    """A save made from an older copy than the one stored (the v321 audit's
    SK-AUD-004): the same draft open on two devices, and the second save
    would have replaced the first without a word. `current` is the stored
    draft's summary, so the client can say what happened."""
    def __init__(self, current):
        super().__init__("This draft was changed somewhere else since you opened it.", status=409)
        self.current = current


class DraftBusy(DraftRejected):
    """Another write held the database while this save was being made (SQLite's
    one writer at a time: the v328 audit's AUD-002). Nothing was saved and
    nothing was lost; saving again a moment later goes through, or meets a
    real conflict and is answered as one."""
    def __init__(self):
        super().__init__("Another save is being made right now. Try again in a moment.", status=409)


class DraftNotFound(Exception):
    message = "Draft not found."


def _owner(author_id):
    if author_id is None:
        raise DraftRejected("Sign in to save drafts to your account.", status=401)
    return normalise_user_id(author_id)


def _validate(payload, kind, title, thumbnail):
    if not isinstance(payload, dict):
        raise DraftRejected("The draft must be a JSON object.")
    if kind not in DRAFT_KINDS:
        raise DraftRejected("Unknown draft kind.")
    if title is not None and not isinstance(title, str):
        raise DraftRejected("The title must be text.")
    title = (title or "").strip() or "Untitled Skribl"
    if len(title) > MAX_TITLE_CHARS:
        raise DraftRejected(f"That title is longer than {MAX_TITLE_CHARS} characters.")
    if thumbnail is not None:
        if (not isinstance(thumbnail, str) or len(thumbnail) > MAX_THUMBNAIL_CHARS
                or not _thumbnail_ok(thumbnail)):
            raise DraftRejected("The draft's picture could not be used.")
    error = _validate_payload_complexity(payload)
    if error:
        raise DraftRejected(error)
    media = media_refusal(payload, verb="save")
    if media:
        raise DraftRejected(media[0], detail=media[1])
    refused = _wrap_refusal(payload)
    if refused:
        raise DraftRejected(refused[0], detail=refused[1])
    error = _validate_payload_extra(_without_kept_wrap(payload))
    if error:
        raise DraftRejected(error)
    return title


# A DRAFT WRAPPED IN A NEW PAPER (Wrap, step 2; found Dec 4). A draft keeps a
# paper the artist drew and has not kept with Yours whole, as
# lib/wrappaper.js keep() writes it: the wrap's paper { fresh: { picture,
# thumb, drawing } }, its picture, the shelf's tile of it and its recording.
# One New paper, as the Pad makes it, measured 760,963 characters (the
# picture 333,775, the recording 413,639), and every one of them counted as
# what no check bounds (validation.py, MAX_PAYLOAD_EXTRA_BYTES, 256,000): on a
# site with accounts, "Save draft" with a new paper was refused, in words
# nobody should read. Each part is checked as what it is instead, as a
# drawing's own photo is, and left out of that measure: the picture and its
# tile as pictures, the recording as a drawing of one page (all of it, its
# pictures included: the draft is kept as it came).
#
# AND THE GIFT'S TUNE (Wrap, step 4), kept with the wrap as See-through is
# ({ tune: { data, seconds, name, of, song?, start?, end?, tempo? } }): the
# stretch that plays, a song checked as a posted tune is (MAX_TUNE_BYTES),
# and the whole song it was cut from, so Change opens it again as it was,
# checked as a drawing's own music is (MAX_AUDIO_BYTES). A draft is the
# author's own, and the song's name with it; a post carries neither.
_KEPT_FRESH = ("picture", "thumb", "drawing")
_KEPT_TUNE = (("data", MAX_TUNE_BYTES), ("song", MAX_AUDIO_BYTES))


def _kept(payload, key):
    wrap = payload.get("wrap")
    paper = wrap.get("paper") if isinstance(wrap, dict) else None
    part = paper.get(key) if isinstance(paper, dict) else None
    return part if isinstance(part, dict) else None


def _fresh_paper(payload):
    return _kept(payload, "fresh")


def _wrap_refusal(payload):
    """(words for the person, detail) for a kept wrap that is not one, or None."""
    tune = _kept(payload, "tune")
    for key, cap in (_KEPT_TUNE if tune is not None else ()):
        label = f"wrap.paper.tune.{key}"
        err = _validate_media_data_url(tune.get(key), "audio", cap, label)
        if err is None and key == "data" and tune.get(key) is None:
            err = f"'{label}' must be a data URL string."
        if err:
            return _media_words(label, err, "save"), err
    fresh = _fresh_paper(payload)
    if fresh is None:
        return None
    for key, cap in (("picture", MAX_IMAGE_BYTES), ("thumb", MAX_CARD_BYTES)):
        label = f"wrap.paper.fresh.{key}"
        err = _validate_media_data_url(fresh.get(key), "image", cap, label)
        if err is None and key == "picture" and fresh.get(key) is None:
            err = f"'{label}' must be a data URL string."
        if err:
            return _media_words(label, err, "save"), err
    drawing = fresh.get("drawing")
    if drawing is None:
        return None
    frames = drawing.get("frames") if isinstance(drawing, dict) else None
    if not isinstance(frames, list) or len(frames) != 1 or not isinstance(frames[0], dict):
        err = "'wrap.paper.fresh.drawing' must be a drawing of one page."
        return "The wrapping paper's drawing couldn't be read.", err
    err = _validate_payload_complexity(drawing)
    if err:
        return err, err
    media = media_refusal(drawing, verb="save")
    if media:
        return media
    err = _validate_payload_extra(drawing)
    return (err, err) if err else None


def _without_kept_wrap(payload):
    """The payload as the measure of what no check bounds reads it: a new
    paper's picture, tile and recording, and the tune's two songs, left out,
    checked above."""
    fresh, tune = _fresh_paper(payload), _kept(payload, "tune")
    if fresh is None and tune is None:
        return payload
    wrap, paper = payload["wrap"], dict(payload["wrap"]["paper"])
    if fresh is not None:
        paper["fresh"] = {k: ("" if k in _KEPT_FRESH else v) for k, v in fresh.items()}
    if tune is not None:
        paper["tune"] = {k: ("" if k in dict(_KEPT_TUNE) else v) for k, v in tune.items()}
    return {**payload, "wrap": {**wrap, "paper": paper}}


def _with_kept_bloob(payload, stored):
    """THE WORDS ON THE BACK OF A DRAWING ARE NOT LOST TO A PAGE THAT NEVER
    HEARD OF THEM (FUTURE.md 6az, step 1). A drawing's own words, its Bloob,
    ride in its draft as `bloob`. A page from before there was one (a phone not
    yet on the new version) opens the draft, shows its drawing, and saves it
    again with no word of them: written over as it came, the draft would lose
    them. So a save that says NOTHING of them leaves the ones the draft has;
    every page that knows of them says what there is, `null` where there is
    none (editor_menu.js), and that is taken at its word.
    AND WHAT IT SHOWS, for somebody who can't see it (`told`; telling.py), the
    same way: "" is none, and nothing said leaves what is there."""
    quiet = [k for k in ("bloob", "told") if k not in payload]
    if not quiet:
        return payload
    if isinstance(stored, str):
        try:
            stored = json.loads(stored)
        except ValueError:
            return payload
    kept = {k: copy.deepcopy(stored[k]) for k in quiet if stored.get(k)} if isinstance(stored, dict) else None
    return {**payload, **kept} if kept else payload


def _draft_line(payload):
    """A draft's line as text for its column, or None: how long it took to
    draw and, from its takes (the Pad's, and Flip's since M4), in how many
    sittings over how long (validation._payload_line and _payload_sittings,
    a post's own rules), so a list says them without reading the drawing (the
    Studio's, Dec 12). A draft keeps its takes' times; only these numbers
    leave it."""
    line = _payload_line(payload) or {}
    out = {"drawn": line["drawn"]} if isinstance(line.get("drawn"), int) else {}
    out.update(_payload_sittings(payload) or {})
    # A FLIP'S PAGES where it has sittings (M4, the owner's "Yes", Dec 19):
    # its tile says "3 sittings · 3 pages" where a Pad's says how long.
    if out.get("sittings") and _payload_kind(payload) == "flip":
        out["pages"] = _payload_pages(payload)
    # AND THE REPLAY'S OWN LENGTH where it has sittings to place on it: a
    # player places a sitting at `begins` over `play`, both by the same clock
    # (validation._play_times), as a post's line does (the Studio's easel,
    # the owner's "Yes" to a released piece's line on a piece in progress).
    if out.get("begins") and isinstance(line.get("play"), int) and line["play"] > 0:
        out["play"] = line["play"]
    # AND WHETHER IT IS WORDS AND NOTHING ELSE, a Bloob on its own, so a list
    # calls it what it is ("Keep writing", and not "Keep drawing").
    if only_words(payload):
        out["words"] = True
    return json.dumps(out, separators=(",", ":")) if out else None


def _line_of(d):
    try:
        got = json.loads(d.line_json) if d.line_json else None
    except (TypeError, ValueError):
        return None
    return got if isinstance(got, dict) else None


def _summary(d):
    return {"id": d.public_id, "kind": d.kind, "title": d.title,
            "thumbnail": d.thumbnail, "sizeBytes": d.size_bytes,
            "createdAt": d.created_at.isoformat() if d.created_at else None,
            "updatedAt": d.updated_at.isoformat() if d.updated_at else None,
            "line": _line_of(d)}


def list_drafts(author_id):
    """The author's drafts, newest first, WITHOUT payloads.

    A HOST'S SEAM TOO (skribl.__all__; Nov 14, for the Skribl site's profile,
    its Drafts tab): a page of the host's that is the person's own lists
    their drafts with this, by the id its current_user_id hands Skribl for
    them, and links each to the editor that made it with ?draft=<id> (the
    editors' own hand-off, which asks before replacing work on the canvas).
    Each is {id, kind ("pad" or "flip"), title, thumbnail (the editor's own
    small picture, a data: URL, or None), sizeBytes, createdAt, updatedAt},
    newest saved first. Reads only, on the host's session: it flushes and
    commits nothing. Nobody (None) is refused (DraftRejected, 401), as the
    route refuses them: a page of drafts is somebody's own."""
    owner = _owner(author_id)
    # The list carries no payloads, so none is read: a drafts sheet opened at
    # the cap pulled every full drawing over the database connection to discard
    # it (v317, security review).
    rows = (session().query(SkriblDraft).options(sa.orm.defer(SkriblDraft.payload_json))
            .filter(SkriblDraft.user_id == owner)
            .order_by(SkriblDraft.updated_at.desc(), SkriblDraft.id.desc()).all())
    return [_summary(d) for d in rows]


def search_drafts(q, author_id):
    """{draft id: its words}, for the author's drafts whose own words, on the
    back of their paper, hold `q`, read as somebody remembers them (bloobs.py
    search_bloobs, which is this for what is posted; bloob_line says which line
    of them it was). A host's seam: the Skribl site's Studio looks through what
    is in progress with it.

    The words are read where they lie, in the database: no drawing crosses to
    be read here, and only a search reads them at all."""
    owner, like = _owner(author_id), remembered(q)
    if not like:
        return {}
    said = SkriblDraft.payload_json[("bloob", "text")].as_string()
    return dict(session().query(SkriblDraft.public_id, said).filter(SkriblDraft.user_id == owner, said.regexp_match(like)).all())


def _find(owner, public_id):
    if not isinstance(public_id, str) or not public_id or len(public_id) > 32:
        raise DraftNotFound()
    d = session().query(SkriblDraft).filter(SkriblDraft.public_id == public_id).first()
    if d is None or d.user_id != owner:
        raise DraftNotFound()
    return d


def get_draft(author_id, public_id):
    d = _find(_owner(author_id), public_id)
    out = _summary(d)
    out["payload"] = d.payload_json
    return out


def _instant(v):
    """A timestamp as one instant, whatever its spelling. SQLite hands back the
    naive UTC it stored and a fresh row carries the aware value (PF-006), so a
    draft's own updatedAt read twice can differ as TEXT while naming the same
    moment; compared as text, a device conflicted with its own last save."""
    if isinstance(v, str):
        try:
            v = datetime.fromisoformat(v.replace("Z", "+00:00"))
        except ValueError:
            return None
    if v is None:
        return None
    return v if v.tzinfo else v.replace(tzinfo=timezone.utc)


def save_draft(author_id, payload, *, kind, title=None, thumbnail=None, public_id=None,
               base_updated_at=None):
    """Create a draft, or overwrite the author's own when `public_id` is given.

    `base_updated_at` is the updatedAt of the copy the client opened. Given,
    the overwrite happens only if the stored draft is still that copy, and
    raises DraftConflict otherwise. Two saves arriving together cannot both
    pass it: on PostgreSQL the row is locked for the comparison, and on SQLite
    the file's one writer lets one write and the other is DraftBusy (below).
    Absent (an older client, a host's own code), the overwrite is
    unconditional, as it always was."""
    owner = _owner(author_id)
    title = _validate(payload, kind, title, thumbnail)
    _one_save_at_a_time(owner)
    if public_id is not None and base_updated_at is not None:
        if not isinstance(base_updated_at, str):
            raise DraftRejected("'baseUpdatedAt' must be the draft's updatedAt.")
        locked = (session().query(SkriblDraft).filter(SkriblDraft.public_id == public_id)
                  .with_for_update().populate_existing().first())
        if locked is None or locked.user_id != owner:
            raise DraftNotFound()
        if _instant(locked.updated_at) != _instant(base_updated_at):
            raise DraftConflict(_summary(locked))
    if public_id is not None and not ("bloob" in payload and "told" in payload):
        payload = _with_kept_bloob(payload, _find(owner, public_id).payload_json)
    # The thumbnail is stored beside the payload, so it counts too (the
    # PRE-331 review's 10: up to MAX_THUMBNAIL_CHARS a draft, outside the
    # quota). A draft saved before this keeps its old size until saved again.
    size = len(json.dumps(payload, separators=(",", ":"))) + len(thumbnail or "")
    now = datetime.now(timezone.utc)
    s = session()
    held = (s.query(sa.func.coalesce(sa.func.sum(SkriblDraft.size_bytes), 0))
            .filter(SkriblDraft.user_id == owner)
            .filter(SkriblDraft.public_id != (public_id or "")).scalar())
    if held + size > max_draft_bytes():
        raise DraftRejected(
            "Your saved drafts are using all the space they have. Delete one to save another.",
            status=409)
    if public_id is not None:
        d = _find(owner, public_id)
        # A SAVE THAT MEETS ANOTHER WRITE IS TOLD SO, NEVER A 500 (the v328
        # audit's AUD-002). On SQLite every request is a real transaction
        # (models.py's BEGIN recipe), so its reads hold the file's read lock
        # until it ends; two saves that have both read and then both write
        # deadlock, and SQLite fails one of them, at once or after its busy
        # timeout. The row lock above is PostgreSQL's alone. The lock is the whole file's,
        # so what this save met may be any write, not another save of this
        # draft: it is answered as busy, not as a conflict, and the editor says
        # so and keeps the drawing. A Save after it meets the stored draft as
        # it then is, and a real conflict is answered as one.
        # One UPDATE statement, not the ORM's flush: a flush that fails marks
        # the host's session for rollback, and the host's commit after this
        # answer would then be the 500 instead.
        try:
            s.query(SkriblDraft).filter(SkriblDraft.id == d.id).update(
                {SkriblDraft.kind: kind, SkriblDraft.title: title,
                 SkriblDraft.payload_json: payload, SkriblDraft.thumbnail: thumbnail,
                 SkriblDraft.line_json: _draft_line(payload),
                 SkriblDraft.size_bytes: size, SkriblDraft.updated_at: now},
                synchronize_session="evaluate")
        except sa.exc.OperationalError as exc:
            if "locked" not in str(exc.orig).lower():
                raise
            raise DraftBusy()
        return _summary(d)
    count = s.query(SkriblDraft).filter(SkriblDraft.user_id == owner).count()
    if count >= max_drafts():
        raise DraftRejected(full_words(), status=409)
    d = SkriblDraft(public_id=secrets.token_urlsafe(12), user_id=owner, kind=kind,
                    title=title, payload_json=payload, thumbnail=thumbnail,
                    line_json=_draft_line(payload),
                    size_bytes=size, created_at=now, updated_at=now)
    s.add(d)
    s.flush()
    return _summary(d)


def rename_draft(author_id, public_id, title):
    """ONE OF YOUR DRAFTS GIVEN A NEW NAME, its drawing as it was (the one
    Studio's ⋯ on a piece in progress, the owner's "Yes", Dec 13: Rename, as
    the editors' Your drafts names a drawing). The name the drawing carries
    inside it changes with the list's, so the editor that opens it next says
    the same; when it was saved is not moved (the drawing did not change).
    The draft's summary, as the list gives it."""
    if title is not None and not isinstance(title, str):
        raise DraftRejected("The title must be text.")
    title = (title or "").strip() or "Untitled Skribl"
    if len(title) > MAX_TITLE_CHARS:
        raise DraftRejected(f"That title is longer than {MAX_TITLE_CHARS} characters.")
    d = _find(_owner(author_id), public_id)
    d.title = title
    raw = d.payload_json
    try:
        # A COPY, NEVER THE STORED DICT CHANGED IN PLACE: the column is JSON,
        # and a dict changed in place and handed back is the same object, so
        # the database is never told (the name inside stayed the old one).
        inner = json.loads(raw) if isinstance(raw, str) else copy.deepcopy(raw)
    except ValueError:
        inner = None
    if isinstance(inner, dict) and "title" in inner:
        inner["title"] = title
        d.payload_json = json.dumps(inner, separators=(",", ":")) if isinstance(raw, str) else inner
        # Its size counted again, as save_draft counts it: the space the
        # drafts hold (max_draft_bytes) is the sum of these.
        d.size_bytes = len(json.dumps(inner, separators=(",", ":"))) + len(d.thumbnail or "")
    session().flush()
    return _summary(d)


#: DRAFTS ON THEIR WAY (moving.py; the owner's yes, Dec 13: the old icon's
#: "Bring my drawings"): Skribl's own app at an address it moved from parks
#: its drafts under a name of their own, this and a nonce, until the person
#: they are for claims them at the new address. Nobody signs in as one.
PARKED = "moving:"


def adopt_drafts(from_owner, to_owner):
    """ONE OWNER'S DRAFTS MOVED TO ANOTHER, as many as fit (moving.claim: the
    old icon's parked drafts into the person's own): newest first, within the
    person's count and the room their drafts have; the rest stay where they
    were. The drawings and when they were saved are as they were. (moved, left)."""
    src, dst = normalise_user_id(from_owner), _owner(to_owner)
    s = session()
    have = s.query(SkriblDraft).filter(SkriblDraft.user_id == dst).count()
    held = (s.query(sa.func.coalesce(sa.func.sum(SkriblDraft.size_bytes), 0))
            .filter(SkriblDraft.user_id == dst).scalar())
    moved = left = 0
    for d in (s.query(SkriblDraft).filter(SkriblDraft.user_id == src)
              .order_by(SkriblDraft.updated_at.desc(), SkriblDraft.id.desc()).all()):
        if have + 1 > max_drafts() or held + (d.size_bytes or 0) > max_draft_bytes():
            left += 1
            continue
        d.user_id = dst
        have, held, moved = have + 1, held + (d.size_bytes or 0), moved + 1
    s.flush()
    return moved, left


def drop_parked(before):
    """Parked drafts nobody claimed by `before` (a datetime): gone. moving.pack
    tidies so on each new parking. How many went."""
    return (session().query(SkriblDraft)
            .filter(SkriblDraft.user_id.like(PARKED + "%"), SkriblDraft.updated_at < before)
            .delete(synchronize_session=False))


def delete_draft(author_id, public_id):
    d = _find(_owner(author_id), public_id)
    session().delete(d)
    session().flush()


def drop_draft(author_id, public_id):
    """A HOST'S SEAM (the Studio's Release, the owner's "All yes", Dec 12):
    the person's draft that has just become a post, let go in the host's own
    transaction, so the piece is in one place, never both and never neither.
    True when it was theirs and is gone; False when it was not there or was
    somebody else's (nothing changes and nothing is said: the post stands all
    the same). Flushes, never commits."""
    try:
        delete_draft(author_id, public_id)
        return True
    except (DraftNotFound, DraftRejected):
        return False


def draft_from_post(public_id, author_id):
    """A HOST'S SEAM (Back to your Studio: the owner's "Yes", Dec 20, to its
    mock's A): a drawing its author posted, made a draft of theirs again,
    so a host can let the post go and keep the drawing, in the host's own
    transaction (flushes, never commits). The host lets the post go in that
    same transaction: the piece in one place, never both and never neither,
    as drop_draft keeps it the other way round.

    THE DRAFT IS THE DRAWING WHOLE: its payload as read_payload hands it
    back, stripped as the payload route strips one, with its picture and its
    music as data, as a draft keeps them; its title; the editor that made it
    (_payload_kind, as every player decides it); and its own small picture
    as the draft's, where the post kept one the drafts' rule allows. Saved
    through save_draft, so the drafts' own limits hold (max_drafts, the
    bytes) and their words say it.

    Returns the new draft's id. Raises SkriblNotFound for a post that is not
    there or not the author's (one answer for both, as delete_post gives),
    and SkriblRejected, its message safe to show and its status the drafts'
    (409 when they are full), when the drafts will not take it."""
    if not isinstance(public_id, str) or not public_id or len(public_id) > 32 or author_id is None:
        raise SkriblNotFound()
    owner = normalise_user_id(author_id)
    post = session().query(SkriblPost).options(sa.orm.defer(SkriblPost.payload_json)).filter_by(public_id=public_id).first()
    if post is None or post.user_id != owner:
        raise SkriblNotFound()
    # In hand before it is read, and as somebody's other tab has just saved it
    # (deletion.hold_newest): a change saved in the same moment was in neither the
    # draft nor the post.
    post = take_newest(post, leaving=True)
    public_id = post.public_id
    payload = read_payload(public_id, viewer_id=author_id, inline_media=True)
    if payload is None:
        raise SkriblNotFound()
    # AND ITS WORDS, whoever they were for (bloobs.py): they are the piece's,
    # and its maker's own again, as a draft keeps them; and WHO THEY WERE FOR,
    # so words that were just for their maker are not everybody's the next time
    # it is posted, because nobody thought of it. (Not how they were written:
    # the editor writes them from their look.)
    words = bloob_for(public_id, author_id)[1]
    if words:
        payload["bloob"] = {k: words[k] for k in ("v", "text", "look", "for", "comes", "place", "front") if k in words}
    # ...and what it shows, for somebody who can't see it (telling.py).
    if post.told:
        payload["told"] = post.told
    # ITS OWN SMALL PICTURE, as the tiles show it (pictures.picture_for: the
    # one kept beside the drawing, else the payload's own), when the drafts'
    # rule for a picture allows it; else none, and the Studio plays it.
    kept = post.payload_json if isinstance(post.payload_json, dict) else {}
    seen = [kept.get("thumbnailSmall"), kept.get("thumbnail")]
    try:
        with session().begin_nested():
            seen.insert(0, picture_for(public_id, True)[1])
    except sa.exc.SQLAlchemyError:
        pass
    thumbnail = next((t for t in seen
                      if isinstance(t, str) and len(t) <= MAX_THUMBNAIL_CHARS and _thumbnail_ok(t)), None)
    try:
        made = save_draft(author_id, payload, kind=_payload_kind(payload), title=post.title, thumbnail=thumbnail)
    except DraftRejected as no:
        refused = SkriblRejected(no.message, detail=no.detail)
        refused.status = no.status
        raise refused from None
    return made["id"]
