"""Creating a Skribl post, once, for both callers.

    from skribl import create_post, SkriblRejected

    try:
        made = create_post(payload, author_id=current_user.id)
    except SkriblRejected as exc:
        flash(exc.message)
    else:
        db.session.add(MyFeedRow(skribl_id=made.public_id))
        db.session.commit()

WHY THIS MODULE EXISTS. `POST /api/skribls` is a JSON endpoint, and for a host
whose composer is a browser that is the whole story. It is NOT the whole story
for a host whose composer is a server-side FORM: that host has the payload in
`request.form` on its own view, has already authenticated the author, has
already checked its own CSRF token, and wants the Skribl to land in the SAME
transaction as the feed row that points at it. Telling that host to have its
server POST to its own JSON endpoint means a second request, a second CSRF
dance, a second authentication, and — the part that actually breaks — a
separate transaction, so a failure between the two leaves a Skribl with no post
or a post with no Skribl.

WHAT THIS IS NOT. It is not a second creation path. Everything below used to
live in the body of `create_skribl` in routes.py and was MOVED here, not
retyped; the route now calls this function and does nothing to the payload
itself. That direction matters and is the reason this module is worth its
weight: two functions that both "validate a payload and insert a post" is
precisely the shape of the bug `editor_post.js` records as its own BUG B, where
a post-time step silently stopped running on one of two paths while the
metadata looked identical. `verify_txcontract.py` and `verify_apiedges.py` are
what hold the route to this function.

WHAT STAYED IN THE ROUTE, and why each is HTTP rather than domain:

  * the IP rate limiter — it counts REQUESTS TO SKRIBL'S ENDPOINT. A host
    calling a Python function from its own view is not that. It is also not
    merely inadvisable but IMPOSSIBLE: `_client_ip()` reads the Flask
    `request`, and the reservation's bookkeeping is parked on `g` and resolved
    in a Flask teardown, so a create_post called from a management command or a
    worker has no request to charge and no teardown to settle up in. Proved
    rather than asserted — the mutation that made create_post charge the
    limiter died on "Working outside of request context" before reaching the
    test for it (verify_createpost.py's header). THE HOST OWNS ABUSE CONTROL ON
    ITS OWN PATH.
    This is stated rather than defaulted-to, because a host that assumes it
    inherited Skribl's limiter has an unlimited posting endpoint and no
    indication of it. See docs/INTEGRATION.md.
  * CSRF — the host's form already carried its own token, and Skribl's
    validator is wired to inspect a `request`.
  * the `Idempotency-Key` header, and turning the result into JSON.

TRANSACTIONS ARE UNCHANGED AND STILL THE HOST'S. This function flushes; it
never commits and never rolls back the outer transaction. Each id attempt runs
in its own SAVEPOINT (`begin_nested`), so a public_id collision discards that
attempt's rows and nothing the host had pending. The host commits, and its
feed row commits with the Skribl or neither does.
"""
import json
import re
import secrets

from flask import current_app, has_app_context
from sqlalchemy.exc import IntegrityError

from .core import MAX_CAPTION_CHARS, MAX_TITLE_CHARS, MEDIA_CLAIM_TTL, resolve_request_limit
from .bloobs import BloobRefused, check_bloob, drop_bloob, keep_bloob, kept_for, move_bloob
from .models import (SkriblIdempotency, SkriblPost, SkriblPostMedia,
                     SkriblPendingMedia, SkriblReport, SkriblView,
                     normalise_user_id, session, visibility_values, SkriblSong)
from .deletion import SkriblNotFound, hash_delete_token, in_hand
from .mediameta import STRIPPED, strip_payload
from .deletion import SkriblRefused
from .papers import drop_paper, keep_paper, paper_draws_ready, paper_tune_ready
from .wrapping import check_paper, check_tune, paper_recording, without_fade
from .pictures import clean_sharp, drop_pictures, keep_pictures
from .telling import ToldRefused, check_told, inks_of
from .storage import _MEDIA_LABEL_RE, claim_media, drop_media, externalise_payload, installed_store, pending_media_ready
from .validation import (_iter_media_items, _payload_has_audio,
                         _payload_canvas, _payload_kind, _payload_pages,
                         _payload_line, _payload_sittings, _payload_ground, _payload_on_photo,
                         _validate_payload_complexity, _validate_payload_extra,
                         _validate_payload_media, media_refusal,
                         MAX_IMAGE_BYTES, _validate_media_data_url)


def _installed_media_store():
    """The media store of the registered Skribl blueprint (storage.installed_store),
    and an error where there is none. The alternative (defaulting to a
    fresh InlineStore) is worse than failing: photos and audio would be inlined
    into the JSON column on the host's path while the endpoint externalised
    them to disk, so two posts made the same afternoon would be stored two
    different ways and only one of them sweepable.
    """
    store = installed_store()
    if store is None:
        raise RuntimeError(
            "skribl.create_post: no Skribl blueprint is registered on this "
            "application, so there is no media store. Call init_skribl(app) "
            "first, or pass media_store= explicitly.")
    return store


class SkriblRejected(Exception):
    """The payload will not be stored, and the reason is safe to show a user.

    `.message` is the SAME string the JSON endpoint puts in its `error` field,
    so a host rendering it into a form has the wording Skribl's own composer
    shows. `.status` is the code the endpoint answers with — 400 for every
    rejection raised here — and exists so the route does not have to map
    exception types back onto numbers.
    """

    status = 400

    def __init__(self, message, detail=None):
        super().__init__(message)
        self.message = message
        # The field's version of a refusal written for the person (a photo too
        # big to post): what an API caller matches on. None when the message
        # is already both.
        self.detail = detail


class SkriblIdempotencyRace(SkriblRejected):
    """A concurrent request committed first under the same idempotency key.

    Raised INSTEAD of resolving the winner here, because resolving it means
    building a response, which is the route's job and not this module's. The
    route catches this and replays the winner exactly as it does on the fast
    path. A host that passes no idempotency key can never see it.
    """

    status = 409

    def __init__(self):
        super().__init__("A concurrent request is already using this "
                         "idempotency key.")


class SkriblUnavailable(Exception):
    """The post cannot be completed right now, and retrying may work.

    Two causes, both infrastructure rather than the caller's payload, which is
    why they share a 503 and not SkriblRejected's 400: five id attempts all
    collided, or the media reservation could not be written.
    """

    status = 503
    message = "Could not allocate a unique id; please retry."

    def __init__(self, message=None):
        if message:
            self.message = message
        super().__init__(self.message)


class CreatedPost:
    """What a successful creation hands back.

    `post` is the flushed SkriblPost — it HAS an `id` (the insert was flushed
    to get one for the media associations) and it is NOT committed. A host that
    wants to point its own row at the Skribl uses `public_id`; one that wants a
    foreign key uses `post.id`; either way the row it adds afterwards commits in
    the same transaction.

    There is deliberately no `url` here. Building one needs `url_for`, which
    needs an application context and, outside a request, a configured
    SERVER_NAME — neither of which this function should require. The route
    builds the URL from `.skribl_player`, which is also the only way it stays
    correct under a url_prefix, and a host that wants one calls url_for the
    same way.

    `delete_token` is the ONE moment the raw revocation secret exists. It is
    set only for a post with no author (an owned post is authorised by its
    owner and does not need a second, weaker credential), only the SHA-256 of
    it is stored, and it is never recoverable afterwards — losing it means the
    post can no longer be withdrawn. A caller that wants anonymous users to be
    able to take a post back must hand this to them and let them keep it; the
    standalone app stores it beside the local "Your Skribls" entry AND accepts
    one back there, which is the half that makes keeping it worth anything —
    a credential a product can only issue is not a recovery story. See
    `skribl/deletion.py`.

    `bloob` is who the drawing's own words are for, "all" or "me", ONCE THEY
    ARE KEPT with it (bloobs.py); None where it has none and where they were
    not kept, so whoever has them goes on having them. Tell the editor. And
    `front`, where they are the side people meet first: "bloob", or "alone" with
    nothing drawn behind them; None for a drawing in front.
    """

    __slots__ = ("public_id", "post", "media_keys", "delete_token", "bloob", "front")

    def __init__(self, public_id, post, media_keys, delete_token=None, bloob=None, front=None):
        self.public_id = public_id
        self.post = post
        self.media_keys = media_keys
        self.delete_token = delete_token
        self.bloob = bloob
        self.front = front


# A capability the CLIENT minted and holds: 32-128 urlsafe-base64 characters,
# which is what secrets.token_urlsafe(32) and the browser's getRandomValues
# both produce. Anything else is ignored and the server mints as before, so a
# careless client is never worse off than one that sent nothing.
CLIENT_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{32,128}$")



def _take_wrap_paper(payload):
    """(payload without `wrapPaper`, `wrapPaperDrawing` and `wrapPaperTune`,
    the paper's picture or None, its ground, its recording, the gift's tune):
    Wrap, steps 2, 3 and 4.

    The picture is checked as any image a drawing carries; `wrap.paper` is
    checked by wrapping.check_paper. A paper without its picture, or a
    picture without `wrap.paper`, is no paper: the wrap keeps its moment or
    page and nothing more, so a post is never refused for it. A paper that
    draws itself (Before Play) keeps its ground and, one of the artist's own,
    the recording sent beside it as `wrapPaperDrawing`, checked as any
    drawing is (wrapping.paper_recording); with none to draw from, or on a
    site that keeps neither, it is Still. The gift's tune (step 4) rides
    beside it as `wrapPaperTune`, checked as any song is (wrapping.check_tune),
    and the paper as stored says it plays one (`"tune": true`) where it is
    kept, with how it fades (`"fade"`); on a site that keeps none, the paper
    plays none and keeps no fade."""
    picture = payload.get("wrapPaper")
    drawing = payload.get("wrapPaperDrawing")
    tune = payload.get("wrapPaperTune")
    wrap = payload.get("wrap")
    if ("wrapPaper" not in payload and "wrapPaperDrawing" not in payload and "wrapPaperTune" not in payload
            and not (isinstance(wrap, dict) and "paper" in wrap)):
        return payload, None, None, None, None
    payload = dict(payload)
    payload.pop("wrapPaper", None)
    payload.pop("wrapPaperDrawing", None)
    payload.pop("wrapPaperTune", None)
    paper = wrap.get("paper") if isinstance(wrap, dict) else None
    if paper is not None and picture:
        err = _validate_media_data_url(picture, "image", MAX_IMAGE_BYTES, "wrapPaper")
        if err:
            raise SkriblRejected(err)
        try:
            paper = check_paper(paper)
            ground, recording = paper_recording(paper, drawing)
            tune = check_tune(tune, "wrapPaperTune") if tune is not None else None
        except SkriblRefused as exc:
            raise SkriblRejected(exc.message)
        if paper.get("before") and (not ground or not paper_draws_ready()):
            paper = {k: v for k, v in paper.items() if k != "before"}
            ground = recording = None
        if tune and paper_tune_ready():
            paper["tune"] = True
        else:
            tune = None
            paper = without_fade(paper)   # nothing to fade
        payload["wrap"] = {**wrap, "paper": paper}
        return payload, picture, ground, recording, tune
    if isinstance(wrap, dict) and "paper" in wrap:
        rest = {k: v for k, v in wrap.items() if k != "paper"}
        if rest:
            payload["wrap"] = rest
        else:
            payload.pop("wrap", None)
    return payload, None, None, None, None


def _take_sharp(payload):
    """(payload without `thumbnailLarge`, the sharp picture or None).

    THE SHARP ONE (the owner, Dec 13, of a drawing at rest in the feed: "The
    resolution on the feed images is poor compared to what they actually look
    like. Can that be fixed?"): the drawing alone as its card shows it, up to
    1600 pixels on its long side, sent by the editors beside the card and kept
    beside the post (pictures.keep_pictures), never in the drawing, so it is
    taken out before anything measures the drawing. Checked as a card is and
    cleaned as a photo is (pictures.clean_sharp); ONE THAT FAILS IS DROPPED,
    NEVER THE POST: the drawing rests on its card, as every drawing did
    before."""
    if "thumbnailLarge" not in payload:
        return payload, None
    payload = dict(payload)
    return payload, clean_sharp(payload.pop("thumbnailLarge"))


def _take_bloob(payload, takes, author_id):
    """(payload without `bloob`, the words to keep or None): the words on the
    back of a drawing's paper (FUTURE.md 6az; bloobs.py, which checks them and
    says what they are). THE ONE PLACE THAT LETS THEM IN, and only for a caller
    whose posts take them: a draft's are its maker's own, and a draft's payload
    is handed here in more places than one (a face, a letter, a comment's
    drawing, a wrapping paper), so a private thing does not become a public one
    because nobody thought of it. Taken out before anything measures the
    drawing, and never in what is stored of it."""
    if "bloob" not in payload:
        return payload, None
    payload = dict(payload)
    said = payload.pop("bloob")
    if not takes:
        return payload, None
    try:
        got = check_bloob(said, payload)
    except BloobRefused as exc:
        raise SkriblRejected(exc.message)
    # JUST FOR WHOM? With nobody signed in there is nobody to show them to ever
    # again, so they are not taken: the editor that has them goes on having them.
    if got and got["for"] == "me" and author_id is None:
        raise SkriblRejected("A Bloob just for you needs you signed in.")
    return payload, got


def _take_told(payload, takes):
    """(payload without `told`, the few words that say what the drawing shows, or
    None): for somebody who can't see it (telling.py). Let in where a caller's
    posts take a drawing's own words, as its Bloob is, and taken out before
    anything measures the drawing."""
    if "told" not in payload and "toldWas" not in payload:
        return payload, None
    payload = dict(payload)
    said = payload.pop("told", None)
    payload.pop("toldWas", None)      # (a change's own: replace_post)
    if not takes:
        return payload, None
    try:
        return payload, check_told(said)
    except ToldRefused as exc:
        raise SkriblRejected(exc.message)


def create_post(payload, *, author_id=None, media_store=None,
                idempotency=None, delete_token=None, bloob=False):
    """Validate `payload` and insert a Skribl post on the host's session.

    payload       the client's JSON object (see serializeSkribl). Visibility,
                  title and caption are read from it, exactly as the endpoint
                  reads them, so a host composes one dict rather than learning
                  a second argument spelling. Note the default is "unlisted",
                  NOT "public" — a host feed wanting listed posts sets
                  payload["visibility"] = "public" itself.
    author_id     the signed-in user's id, or None for anonymous. The endpoint
                  passes its `current_user_id()` resolver's answer; a host
                  passes its own. There is no default resolver here on purpose:
                  a function that guesses the author is how every visitor
                  became user 1 once already (see init_skribl's docstring).
    media_store   where photo/audio bytes are externalised to. Defaults to the
                  blueprint's store when one is installed.
    idempotency   optional (key_hash, request_fingerprint) pair. The endpoint
                  derives these from its header; a host that has its own
                  double-submit guard passes None and no row is written.
    delete_token  optional revocation capability the CLIENT minted (SK-AUD-001).
                  Anonymous only, and only when it matches CLIENT_TOKEN_RE;
                  otherwise the server mints one as before. The point is a
                  lost response: a token the client already holds survives
                  the answer never arriving, where one the server minted and
                  returned exactly once does not. Stored as a hash either way.
    bloob         whether this caller's posts take a drawing's own words, its
                  Bloob (payload["bloob"]; bloobs.py). False, and they are
                  left out as if they had not been sent: what makes a face or
                  a letter of a drawing says nothing here and takes none.
                  AND WHAT IT SHOWS, for somebody who can't see it, by the same
                  word (payload["told"]; telling.py): a post that takes a
                  drawing's words takes those.

    Returns CreatedPost. Raises SkriblRejected for anything the caller can fix,
    SkriblIdempotencyRace when a concurrent request won the key, and
    SkriblUnavailable when five id attempts all collide.
    """
    # ---- shape ------------------------------------------------------------
    # Permissive: the frontend contract is a JSON object. Reject only gross
    # type violations so version bumps and unknown keys keep working; the
    # request body size is capped by MAX_CONTENT_LENGTH on the HTTP path, and
    # a host calling in-process has already chosen to trust its own form.
    if not isinstance(payload, dict):
        raise SkriblRejected("Body must be a JSON object.")
    # ITS WRAPPING PAPER (papers.py; Wrap, step 2): the paper's picture rides
    # the post as `wrapPaper` and is kept beside it, never in the drawing, so
    # it is taken out before anything measures the drawing. `wrap.paper` says
    # how see-through it is; a paper without its picture is no paper. The
    # gift's tune (step 4) rides beside it the same way, `wrapPaperTune`.
    payload, wrap_paper, paper_ground, paper_drawing, paper_tune = _take_wrap_paper(payload)
    # ITS SHARP PICTURE (the owner, Dec 13: "The resolution on the feed images
    # is poor"), the same way: `thumbnailLarge`, kept beside it, never in it.
    payload, sharp = _take_sharp(payload)
    # ITS WORDS, its Bloob, the same way: kept beside it, never in it.
    payload, words = _take_bloob(payload, bloob, author_id)
    # ...and what it shows, for somebody who can't see it.
    payload, told = _take_told(payload, bloob)
    for key in ("strokes", "strokeGroups"):
        if key in payload and not isinstance(payload[key], list):
            raise SkriblRejected(f"'{key}' must be a list.")
    for key in ("photo", "music", "background", "canvasSize"):
        if key in payload and payload[key] is not None and not isinstance(payload[key], dict):
            raise SkriblRejected(f"'{key}' must be an object or null.")
    if payload.get("baseSnapshot") is not None and not isinstance(payload.get("baseSnapshot"), str):
        raise SkriblRejected("'baseSnapshot' must be a string or null.")
    # Review #1: these went straight to .strip() below, so {"title": 123}
    # raised AttributeError and returned 500 instead of a 400.
    for key in ("title", "caption"):
        value = payload.get(key)
        if value is not None and not isinstance(value, str):
            raise SkriblRejected(f"'{key}' must be a string or null.")
    # Review #2/#8: structure is capped BEFORE the media walk, so the walk can
    # safely visit every frame without an arbitrary cutoff.
    complexity_error = _validate_payload_complexity(payload)
    if complexity_error:
        raise SkriblRejected(complexity_error)
    # Media: type + per-item size caps. See _validate_payload_media. This is
    # the only place a data URL is vetted before it lands in the JSON column.
    media_error = media_refusal(payload)
    if media_error:
        raise SkriblRejected(*media_error)
    # AND EVERYTHING NEITHER OF THEM LOOKED AT. The two checks above bound the
    # keys the schema knows; this bounds the rest, which is what actually rides
    # into the column. It runs AFTER them so the cheap structural refusals still
    # come first and a hostile body is rejected before anything is serialised.
    extra_error = _validate_payload_extra(payload)
    if extra_error:
        raise SkriblRejected(extra_error)
    # Frame-format Skribls carry the drawing under frames[] (a classic Skribl
    # is a 1-frame Skribl). Only a gross type check — keep unknown keys working.
    if "frames" in payload and not isinstance(payload["frames"], list):
        raise SkriblRejected("'frames' must be a list.")

    # ---- visibility, author, text ------------------------------------------
    # Defaults to "unlisted", NOT "public": that is exactly what a v131 post
    # already was — reachable by its share link, listed nowhere — so existing
    # clients that never send this field keep their current behaviour instead
    # of silently becoming feed content.
    visibility = payload.get("visibility", "unlisted")
    # models.visibility_values() = Skribl's three plus anything the host
    # registered with set_visibility_values().
    if visibility not in visibility_values():
        raise SkriblRejected("Unknown visibility.")
    # "private" means "the author only", so it is meaningless without an
    # author. Allowing it anonymously creates a post nobody can ever read —
    # including the person who just made it, since visible_to(None) denies a
    # post whose user_id is None.
    if visibility == "private" and author_id is None:
        raise SkriblRejected("A private Skribl needs a signed-in author.")

    # REJECT, don't truncate. [:80] returned 201 for an over-length title and
    # stored half a sentence, so the caller was told it succeeded and the user
    # lost text with nothing to see.
    # .strip() FIRST, then default: "   " used to survive as '', so the
    # player fell back to the product name while the library said
    # "Untitled Skribl" — one post, two names.
    title = (payload.get("title") or "").strip() or "Untitled Skribl"
    caption = (payload.get("caption") or "").strip()
    for _field, _value, _cap in (("title", title, MAX_TITLE_CHARS),
                                 ("caption", caption, MAX_CAPTION_CHARS)):
        if len(_value) > _cap:
            # The editors show this string to the user as-is (editor_post.js
            # and flip.js surface e.error), so it is written for them, not for
            # a log: no quoted field name. It still names the field in lower
            # case and states both numbers, because the API's callers match on
            # those (verify_apiedges reads "caption"; verify_hostconfig reads
            # the limit AND the length) and a person pasting 81 characters is
            # helped by hearing how far over they are.
            raise SkriblRejected(
                f"A {_field} can be up to {_cap} characters "
                f"\u2014 this one is {len(_value)}.")
    # True only when there are actual audio bytes, whether stored top-level
    # (legacy) or inside a frame (frame-format). See _payload_has_audio.
    has_audio = _payload_has_audio(payload)

    idem_hash, idem_fp = idempotency if idempotency else (None, None)

    # ---- what a post must not carry ----------------------------------------
    # Where a photo was taken and what a file was called (skribl/mediameta.py).
    # After validation, so only proven media is walked; before storage, so no
    # stored post ever holds either. The flag tells the reader it was done.
    # AND WHEN SOMEBODY DREW (the Studio's sittings, Dec 12): the Pad's takes
    # say each take's start by the clock, and Flip's each stretch of work
    # (M4, Dec 19); the post keeps only how many sittings and over how long
    # (its line, below), never the times.
    _sittings = _payload_sittings(payload)
    payload = dict(strip_payload(payload))
    payload.pop("takes", None)
    payload[STRIPPED] = True

    # ---- externalise, then insert -----------------------------------------
    # Externalise media AFTER validation: validation decodes, signature-checks
    # and size-caps every data URL first, so nothing unproven is ever written
    # to the store.
    if media_store is None:
        media_store = _installed_media_store()
    # (Songs kept in this database are put there WITH the post, in the savepoint it
    # is made in, below: one that comes to nothing leaves none, whatever stopped it.)
    rides = getattr(media_store, "rides", False)
    stored_payload, media_keys = (payload, []) if rides else externalise_payload(
        payload, media_store, _iter_media_items)

    # Reserve the objects we just wrote BEFORE the association commits (H3).
    # The claim is committed on its own connection, so the orphan sweeper sees
    # it immediately and spares these objects during the window between the
    # bytes landing and this transaction committing.
    #
    # THIS FAILS THE POST RATHER THAN DEGRADING, and it used to do the
    # opposite. The claim was wrapped in `except Exception: pass` and described
    # as best-effort, "degrades to the pre-v266 age re-check". An audit of v278
    # pointed out what that sentence is actually promising: storage.py's own
    # note says the age re-check does NOT close the window — "the sweeper can
    # still delete AFTER a successful utime" — which is precisely why this
    # claim was introduced. So the fallback was a mechanism the tree already
    # documents as insufficient, and the swallow meant a post could be
    # published, committed and durable while pointing at media a concurrent
    # sweep had deleted.
    #
    # The trade is not close. An externalised object nobody ends up
    # referencing is collected safely by the next sweep; a published post with
    # missing media is permanent, user-visible damage that no later job
    # repairs. 503 rather than 400 because nothing is wrong with the payload —
    # the same request is expected to succeed on retry.
    #
    # AND THE COUNT IS CHECKED, NOT JUST THE EXCEPTION (EXT-P0-1). The
    # try/except above this line was written to enforce all of the above and
    # enforced nothing: storage.claim_media ended `except Exception: return 0`,
    # so it could not raise and this handler was unreachable, while the return
    # value went unread. An external audit of v305 found it. The swallow v278
    # removed from here had moved one function down, which is why the rule is
    # now stated as an assertion about the RESULT rather than as trust in a
    # helper's failure mode: claim_media raises on a real failure, returns 0
    # only for its designed no-ops, and a short count is refused here whatever
    # the reason for it.
    # (One that rides in this very transaction needs none: it is there when the
    # post is. And SQLite, whose one writer this transaction now is, would keep
    # the claim's own connection waiting: storage.DatabaseStore.)
    if media_keys and not rides:
        bind = session().get_bind()
        wanted = len(dict.fromkeys(k for k in media_keys if k))
        try:
            claimed = claim_media(bind, media_keys, MEDIA_CLAIM_TTL)
        except Exception as exc:
            raise SkriblUnavailable(
                "Media could not be reserved for this post; please retry."
            ) from exc
        # 0 is legitimate ONLY where no sweeper consults claims: the table is
        # absent, so there is nothing to race with this post's commit. Anywhere
        # the table exists, a short count means the reservation this post
        # depends on is not there.
        if claimed != wanted and pending_media_ready(bind):
            raise SkriblUnavailable(
                "Media could not be reserved for this post; please retry.")

    # MINTED ONLY FOR A POST NOBODY OWNS. An owned post is authorised by its
    # owner; issuing a capability alongside that would be a second credential
    # to leak for no gain. 32 urlsafe bytes is ~256 bits — this is the whole
    # authorisation for a destructive operation, so it is sized like a secret
    # rather than like the 8-byte public id, which only has to be unguessable
    # enough not to be enumerated.
    # THE CLIENT MAY MINT IT (SK-AUD-001). The create response is the one
    # moment the raw secret is handed over, and a response lost in transit
    # left an unlisted post live with nobody holding its key. A token the
    # client minted, sent with the request and kept until the server confirms
    # is held BEFORE the answer, so the answer can be lost and the retry (which
    # replays to the same post) still ends with the author holding the key that
    # deletes it. Same entropy, same hash-only storage, same constant-time
    # comparison; the only change is who rolled the dice.
    delete_token_hash = None
    if author_id is None:
        if not (isinstance(delete_token, str) and CLIENT_TOKEN_RE.match(delete_token)):
            delete_token = secrets.token_urlsafe(32)
        delete_token_hash = hash_delete_token(delete_token)
    else:
        delete_token = None

    # Read once, outside the retry loop: five public_id attempts should not
    # re-walk the payload five times to reach the same two numbers.
    _canvas = _payload_canvas(payload)
    _line = _payload_line(payload)
    if _sittings:
        # "9 sittings", "over 3 weeks"; a Flip's alone, which has no line
        # of its own (its page count is the post's, SkriblPost.line).
        _line = dict(_line or {}, **_sittings)
    # What it is painted on (after v330): its ground, "" for none a page could
    # use, and whether it is made on a picture, by the player's own rules, so
    # a page of a feed reads two small columns and never the drawing
    # (describe_posts). One place for both editors: the Pad and Flip post here.
    _ground_col = _payload_ground(payload)
    _on_photo = _payload_on_photo(payload)
    # ...and the colors it is drawn in, which is what it says of itself aloud
    # where nobody has described it (telling.py).
    _inks = inks_of(payload)

    for _attempt in range(5):
        candidate = secrets.token_urlsafe(8)
        try:
            # A SAVEPOINT per attempt, not a commit: the transaction belongs to
            # the HOST (docs/INTEGRATION.md). A public_id collision surfaces at
            # flush — the UNIQUE violation does not wait for commit — and
            # rolling back to the savepoint discards only this attempt's rows,
            # never whatever the host has pending on the same session.
            with session().begin_nested():
                if rides:
                    stored_payload, media_keys = externalise_payload(payload, media_store, _iter_media_items)
                post = SkriblPost(
                    public_id=candidate,
                    # ANONYMOUS (None) when the caller has no author — not 1,
                    # which would have made every visitor the owner of user 1's
                    # private posts.
                    user_id=normalise_user_id(author_id),
                    title=title,
                    caption=caption,
                    payload_json=stored_payload,
                    has_audio=has_audio,
                    kind=_payload_kind(payload),
                    pages=_payload_pages(payload),
                    canvas_w=_canvas[0],
                    canvas_h=_canvas[1],
                    line_json=(json.dumps(_line, separators=(",", ":"))
                               if _line else None),
                    ground=_ground_col,
                    on_photo=_on_photo,
                    told=told,
                    inks=_inks,
                    visibility=visibility,
                    delete_token_hash=delete_token_hash,
                )
                session().add(post)
                # Flush to get the post id, then record one association row per
                # stored object — under the SAME savepoint, so a failed attempt
                # leaves neither behind. An orphan association would authorise
                # an object on behalf of a post that does not exist.
                session().flush()
                for _key in media_keys:
                    session().add(SkriblPostMedia(post_id=post.id,
                                                  media_key=_key))
                # ITS PICTURES, KEPT BESIDE IT (pictures.py), from the payload
                # as stored, under the same savepoint: the poster reads them
                # without the drawing, and a failed attempt leaves neither.
                keep_pictures(post.id, stored_payload, large=sharp)
                _wrap = stored_payload.get("wrap")
                keep_paper(post.id, wrap_paper, ground=paper_ground, drawing=paper_drawing,
                           stored=_wrap.get("paper") if isinstance(_wrap, dict) else None, tune=paper_tune)
                kept_words = keep_bloob(post.id, words)
                # The pending-media claim has done its job the moment the
                # association is in this transaction: from here the association
                # is what protects the object, so drop the claim IN THE SAME
                # SAVEPOINT. On commit the claim is gone and does not linger to
                # protect the object after the post is later deleted; on
                # rollback the delete reverts with everything else and the claim
                # survives as the crashed-poster backstop until its TTL. (v266.)
                # Gate on the table existing: where the v203 migration has NOT
                # been applied skribl_pending_media is absent, no claim was ever
                # written, and there is nothing to clear — but the DELETE runs
                # on the HOST session, so on PostgreSQL a missing-table error
                # here aborts the whole transaction.
                # (AND NOT OF A SONG THAT RODE IN WITH THE POST: none was claimed, and to
                # ask takes a second connection while this one has the song half
                # written. SQLite's file is shut by then: the first song anybody posted
                # after a start waited five seconds for itself.)
                if media_keys and not rides and pending_media_ready(session().get_bind()):
                    session().query(SkriblPendingMedia).filter(
                        SkriblPendingMedia.media_key.in_(media_keys)
                    ).delete(synchronize_session=False)
                if idem_hash is not None:
                    # Same savepoint, same (host-owned) transaction as the post:
                    # durable together or not at all, which is the property a
                    # retry needs.
                    session().add(SkriblIdempotency(
                        key_hash=idem_hash, post_id=post.id,
                        request_fingerprint=idem_fp))
                session().flush()
        except IntegrityError as ie:
            # RETRY BOUNDARY. Retrying is only correct for the ONE violation a
            # fresh public_id can cure. This handler used to retry on ANY
            # IntegrityError — which is how the media-key dedup bug burned five
            # attempts on a constraint no new id could satisfy and surfaced as
            # "Could not allocate a unique id": five wasted inserts and a
            # diagnosis pointing at the wrong table.
            diag = str(getattr(ie, "orig", ie))
            if idem_hash is not None and "key_hash" in diag:
                # The idempotency index refused the KEY: a concurrent duplicate
                # won. The CALLER resolves to the winner, because resolving
                # means building a response.
                raise SkriblIdempotencyRace()
            if "public_id" not in diag:
                # Some other constraint. A new candidate cannot fix it; let the
                # caller's generic handler report THIS error.
                raise
            continue
        return CreatedPost(candidate, post, media_keys, delete_token, kept_words, words["front"] if kept_words else None)

    raise SkriblUnavailable()


# ---- A POSTED DRAWING, CHANGED BY ITS AUTHOR ---------------------------------
# Edit post (DECISIONS.md, "Edit post, built": the owner's "all yes, build it",
# Dec 9, to the Edit post mock, standing on the Nov 25 answer "posted drawings
# don't change; an edit makes a new version, and a draw-back keeps the version
# it answered"). The change is a new version: a new row, made by create_post
# exactly as a post is, so nothing about a drawing's checks, media, pictures or
# paper has a second path. The row before it names the newest
# (SkriblPost.replaced_by, which says what an earlier version is and why the
# newest has an address of its own).

class ReplacedPost:
    """What a change hands back.

    `public_id` and `post` are the NEWEST version, flushed and not committed,
    as CreatedPost's are; `previous_id` the version it replaced, kept whole
    where the caller asked (`kept`) and emptied otherwise. A host points its
    own row at `public_id` in the same transaction, and leaves whatever of
    its own named `previous_id` naming it. `bloob` is CreatedPost's."""

    __slots__ = ("public_id", "post", "previous_id", "kept", "bloob")

    def __init__(self, public_id, post, previous_id, kept, bloob=None):
        self.public_id = public_id
        self.post = post
        self.previous_id = previous_id
        self.kept = kept
        self.bloob = bloob


def _media_slot(payload, label, value):
    """Put `value` in the media slot `label` names (storage._MEDIA_LABEL_RE's
    grammar, the one externalise_payload writes by)."""
    m = _MEDIA_LABEL_RE.match(label)
    if m is None:
        raise RuntimeError(f"replace_post has no setter for media label {label!r}")
    box = payload
    if m.group("frame") is not None:
        box = box["frames"][int(m.group("frame"))]
    if m.group("snap"):
        box[m.group("snap")] = value
    else:
        box[m.group("slot")]["data"] = value


def _carried_media(old, payload, media_store):
    """(the payload with the media the drawing already has taken out of it,
    [(label, address, key)]).

    THE PHOTO AND THE MUSIC COME BACK AS THEIR ADDRESSES. An editor that
    opened a posted drawing holds its media by the address the store gave
    them (app.js keeps `_draftData` as it was loaded), and sends them back
    so: re-sending a song's bytes to keep it would cost the person its whole
    upload again. An address is kept only where it is one of THIS drawing's
    own (its association rows, read through the store's url_for_key), so
    nobody can attach somebody else's media by naming its address; anything
    else in a media slot meets create_post's checks as ever, which want a
    data URL. Taken out before those checks and put back after, with the new
    version's own association rows, so the sweeper keeps them."""
    if media_store is None or not getattr(media_store, "externalises", False):
        return payload, []
    keys = [k for (k,) in session().query(SkriblPostMedia.media_key)
            .filter(SkriblPostMedia.post_id == old.id)]
    by_address = {}
    for key in keys:
        try:
            by_address[media_store.url_for_key(key)] = key
        except Exception:    # noqa: BLE001 -- a key the store cannot name is simply not carried
            continue
    if not by_address:
        return payload, []
    carried = [(label, value, by_address[value])
               for value, _kind, _cap, label in _iter_media_items(payload)
               if isinstance(value, str) and value in by_address]
    if not carried:
        return payload, []
    payload = json.loads(json.dumps(payload))   # rebuilt, never the caller's
    for label, _address, _key in carried:
        _media_slot(payload, label, None)
    return payload, carried


def _weigh_carried(carried, payload, media_store):
    """A CHANGE MAY NAME A SONG IT HAS IN NO MORE PLACES THAN IT COULD HAVE SENT IT.
    Where songs are kept once, whoever is handed the drawing is handed the song in
    every place that names it (describing.with_songs): a hundred pages that name one
    of three megabytes, in a change of two hundred kilobytes, were four hundred
    megabytes for anybody who asked for it (the cold read, Jan 1). So it is weighed
    as it will be handed out, against what a request may be: a drawing that could
    never have been posted is not made by changing one."""
    if not carried or not getattr(media_store, "rides", False):
        return
    sizes = dict(session().query(SkriblSong.key, SkriblSong.size).filter(SkriblSong.key.in_({k for _l, _a, k in carried})).all())
    weight = sum(-(-sizes.get(key, 0) // 3) * 4 for _label, _address, key in carried)
    limit = resolve_request_limit(current_app.config.get("MAX_CONTENT_LENGTH") if has_app_context() else None)
    if weight and weight + len(json.dumps(payload)) > limit:
        raise SkriblRejected("This drawing is too big with its music on so many pages. Put it on fewer of them, and try again.")


def _empty_version(row):
    """An earlier version nobody's row names: its drawing, pictures, paper
    and media let go (the sweeper collects bytes nothing else holds), the
    row kept so its old link still finds the newest. (Its words have gone to
    the newest already, or gone: replace_post.)"""
    drop_media(row.id)
    drop_pictures(row.id)
    drop_paper(row.id)
    row.payload_json = {}
    row.has_audio = False
    row.line_json = None


def replace_post(public_id, payload, *, author_id=None, delete_token=None,
                 require_author=True, keep_previous=False, media_store=None, bloob=False):
    """Change a posted drawing: `payload` becomes its newest version.

    Authorised as deleting it is (deletion.in_hand: its author, the
    anonymous author's key, or `require_author=False` for a host that has
    checked already), and only the newest version can be changed: an earlier
    one raises SkriblNotFound, as a drawing that is not yours does (SkriblChanged,
    which says why: deletion.in_hand). A
    withheld one (an operator's) is not changed either (SkriblRefused).

    WHAT STAYS THE DRAWING'S: its date, its plays (and the rows Hot reads),
    its reports, who may see it and its key, all moved to the newest; the
    payload's own `visibility` is not read. WHAT IS NEW: everything the
    payload is, checked by create_post as a post is (so a refusal raises
    SkriblRejected with the same words), its media bar those it already had
    (_carried_media), its pictures and its paper.

    ITS WORDS (`bloob`, as create_post has it; bloobs.py). A change that says
    something of them says what they are now, None for none. One that says
    nothing, from a page that does not know of them or a caller that takes
    none, leaves the drawing the words it has, for whom they were: the rule its
    drafts have (drafts._with_kept_bloob). And they are the newest version's
    alone: one kept because a draw-back answered it keeps its drawing, and no
    words its maker has changed or taken back.
    ITS DESCRIPTION, for somebody who can't see it (`told`; telling.py), goes by
    that rule too; and a change that says beside it what it was as the drawing
    was fetched to be changed (`toldWas`: ?for=edit), and has it the same, says
    nothing of it: it may have been written since, from somewhere else
    (describe_drawing).

    keep_previous  keep the version before it whole, because something of
                   the host's names it (a draw-back keeps the drawing it
                   answered); else it is emptied (_empty_version).

    Flushes; never commits. Returns ReplacedPost."""
    # (In hand before anything of it is copied, its row before its songs. Where two change it at once
    # it is the one somebody has just made of it: the last one kept is what it is.)
    old = in_hand(public_id, author_id=author_id, require_author=require_author, delete_token=delete_token)
    if old.visibility == SkriblPost.WITHHELD:
        raise SkriblRefused("This drawing was taken down, so it can't be changed.")
    if not isinstance(payload, dict):
        raise SkriblRejected("Body must be a JSON object.")
    if media_store is None:
        media_store = _installed_media_store()
    payload, carried = _carried_media(old, payload, media_store)
    payload = dict(payload)
    # Who may see it is the drawing's, never the change's; its title and its
    # caption are its own where the change does not say them.
    payload["visibility"] = old.visibility if old.visibility in visibility_values() else "unlisted"
    if "title" not in payload:
        payload["title"] = old.title
    if "caption" not in payload and old.caption:
        payload["caption"] = old.caption
    said = bloob and "bloob" in payload
    described = bloob and "told" in payload and not ("toldWas" in payload and (payload["told"] or "") == (payload["toldWas"] or ""))
    _weigh_carried(carried, payload, media_store)
    made = create_post(payload, author_id=old.user_id, media_store=media_store, bloob=bloob)
    new = made.post
    # WHAT IT SHOWS, by the same rule: a change that says nothing of it leaves
    # it, and it is the newest version's alone.
    if not described:
        new.told = old.told
    old.told = None
    s = session()
    if said:
        drop_bloob(old.id)
    else:
        move_bloob(old.id, new.id)
    if carried:
        stored = json.loads(json.dumps(new.payload_json))
        for label, address, _key in carried:
            _media_slot(stored, label, address)
        new.payload_json = stored
        new.has_audio = _payload_has_audio(stored)
        new.on_photo = _payload_on_photo(stored)
        for key in sorted({k for _label, _address, k in carried} - set(made.media_keys or ())):
            s.add(SkriblPostMedia(post_id=new.id, media_key=key))
    new.created_at = old.created_at
    new.views_total = old.views_total
    new.delete_token_hash = old.delete_token_hash
    new.visibility = old.visibility
    # Its plays (the rows Hot is read from) and its reports go with it.
    (s.query(SkriblView).filter(SkriblView.post_id == old.id)
     .update({SkriblView.post_id: new.id}, synchronize_session=False))
    (s.query(SkriblReport).filter(SkriblReport.post_id == old.id)
     .update({SkriblReport.post_id: new.id}, synchronize_session=False))
    # Every earlier version names the newest: one step from anywhere.
    (s.query(SkriblPost).filter(SkriblPost.replaced_by == old.public_id)
     .update({SkriblPost.replaced_by: new.public_id}, synchronize_session=False))
    old.replaced_by = new.public_id
    if not keep_previous:
        _empty_version(old)
    s.flush()
    return ReplacedPost(new.public_id, new, old.public_id, bool(keep_previous), kept_for(new.id))
