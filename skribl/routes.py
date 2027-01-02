"""The seven Skribl routes, as a blueprint.

Route BODIES are unchanged from v131. The mechanical edits are: `@app.get` ->
`@bp.get`, `db.session` -> `session()`, `Model.query` -> `session().query(Model)`,
and `first_or_404()` -> an explicit `abort(404)` (that helper is a
flask_sqlalchemy extension, and Skribl no longer owns a SQLAlchemy instance).

Endpoint names are unchanged, so they become `skribl.home`, `skribl.skribl_player`
and so on once registered. Nothing in the templates or the client JS refers to a
route by literal path any more — see the context processor in __init__.py.
"""
import base64
import binascii
import re
from datetime import datetime, timedelta, timezone

from flask import (abort, current_app, g, jsonify, make_response, redirect,
                   render_template, request, url_for)
import hashlib

import sqlalchemy as sa

from .core import (HOT_DAYS, MAX_REPORT_NOTE_CHARS, REPORT_REASONS,
                   MAX_CARD_BYTES,
                   OG_DEFAULT_TITLE, THEME_GROUND, _og_meta, _valid_public_id)
from .models import (SkriblIdempotency, SkriblPost, SkriblPostMedia, SkriblPostPaper, SkriblReport, SkriblView,
                     _visibility_policy, as_utc, normalise_user_id,
                     session, apply_feed_filter, author_dict, gallery_holds, signed_for, sources_for, visibility_held)
from .views import count_view, purge_views
from .pictures import copy_pictures, picture_for, sharp_for
from .bloobs import bloob_for, bloob_told, kept_for
from .brand import APP_PARAM, keep_own_app, page_brand, page_words, shown_title
from .posttarget import page_post_target
from .moved import app_moving, send_on
from .moving import MovingRefused
from .moving import pack as moving_pack
from .studiolink import page_studio
from .describing import song_gone, with_songs
from .mediameta import STRIPPED, strip_payload
from .storage import KEY_RE, learned, put_away
from .ratelimit import (_client_ip, _rate_commit_post, _rate_key, _rate_limited,
                        _rate_release_post, _rate_reserve_post)
from .telling import heard, inks_of, knows, told_in
from .validation import _decode_data_url_audio, _decode_data_url_image, _payload_on_photo
from .creation import (CLIENT_TOKEN_RE, SkriblIdempotencyRace, SkriblRejected,
                       SkriblUnavailable, create_post, replace_post)
from .drafts import (DraftBusy, DraftConflict, DraftNotFound, DraftRejected, delete_draft, get_draft, rename_draft,
                     list_drafts, save_draft)
from .drafts import max_drafts as _max_drafts
from .yourpapers import (PaperNotFound, PaperRejected, delete_paper, get_paper, list_papers,
                         max_papers, save_paper)
from .deletion import (SkriblNotFound, SkriblRefused, _token_matches, delete_post, hold_newest,
                       set_post_visibility)
from .papers import GROUND_RE, paper_draws_ready, paper_for, paper_recording_for, paper_tune_for
from .wrapping import set_post_wrap


# How long a shared cache may hold an authorisation-dependent response, when a
# deployment has opted into public caching at all.
#
# THIS NUMBER IS THE REVOCATION WINDOW, and it used to be a year. /media/<key>
# answered `public, max-age=31536000, immutable` and the share card
# `public, max-age=86400`, on the reasoning that content-addressed bytes never
# change — which is true of the BYTES and irrelevant to the question a cache is
# actually being asked. What can change is who may read them. An audit of v278
# put it plainly: a one-year immutable response is incompatible with deletion,
# moderation, privacy requests and takedowns, because a CDN keeps serving the
# object without ever reaching Flask again.
#
# `immutable` was the worst of it. It tells a cache not to revalidate even when
# the user reloads, so the one recovery path a person has left is closed too.
# Dropped.
#
# Five minutes is chosen to be short enough that "I deleted it" is true in any
# human timeframe, and long enough to absorb the burst a shared link produces —
# which is the whole reason the opt-in exists. A deployment that needs longer
# needs a CDN purge hook, not a bigger number here, and should keep the default
# (no shared caching at all) until it has one.
PUBLIC_MEDIA_MAX_AGE = 300

# How a browser keeps a picture anybody may see: a drawing's poster (every
# tile, face and player at rest) and its card, and the site's two pictures of
# its own, both hands and an answer's tile (social/posts.py, the same words).
#
# SHOWN AT ONCE, ASKED AGAIN QUIETLY (the owner, Dec 1: "it takes a long time
# already for the front page to load", then "Make good decisions and follow
# through"). Since the speed check (Nov 29) such a picture was `private,
# no-cache`: kept, and asked "still the same?" before every showing, so on a
# revisit each tile stood blank until its answer came, and Home's 54 answers
# queued (about 2 s for all of Explore, measured on the live site). Now the
# browser shows what it kept for a minute without asking, and after that
# shows it at once and asks in the background (stale-while-revalidate, for a
# week from the last answer; a browser that does not know the word asks
# first after the minute, as before). The answer is what it was: a 304 only
# after visible_to has run again for that viewer, the fallback otherwise,
# which replaces the kept copy.
#
# WHAT IT COSTS, said plainly: a phone that already showed a picture can
# show it again, where a page still shows it, after the drawing went
# private, was taken down or deleted, or its maker blocked that viewer: for
# up to a minute, and after that once, until the quiet ask replaces it. A
# page made after the change does not show it (the listing runs visible_to),
# so in practice that is a page kept whole and shown again by Back, which
# could already show it (docs/INTEGRATION.md, "Shared-cache opt-in"). The
# bytes kept are bytes the whole world may have; a picture only some may see
# is `private, no-store`, kept by nobody; and `private`, so no shared cache
# keeps one.
PICTURE_KEPT = "private, max-age=60, stale-while-revalidate=604800"

# --- feed cursors -----------------------------------------------------------
# Opaque to clients on purpose: an obviously-decodable "offset=40" invites
# clients to construct their own, which then breaks the moment the pagination
# strategy changes. This encodes the sort tuple, nothing secret, so it needs no
# signing — a forged cursor can only select a different page of data the caller
# is already allowed to see.
def _encode_cursor(post):
    raw = f"{post.created_at.isoformat()}|{post.id}".encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


# A cursor's numbers are bound before they reach a query: an id or a score
# past a 64-bit integer made SQLite raise OverflowError, a 500 for a cursor
# anyone can type (v321 preflight, PF-015). Out of range is unusable, a 400.
_CURSOR_INT_MAX = 2 ** 63 - 1
# A CURSOR IS SHORT, so a long one is refused before it is decoded (the
# PRE-331 review's performance notes: the whole string was base64-decoded
# first). The longest this server writes is about 80 characters, a Hot
# cursor of 19-digit numbers and its moment; 120 leaves room and reads no
# further.
_CURSOR_MAX_CHARS = 120


def _cursor_int(text):
    n = int(text)
    if not 0 <= n <= _CURSOR_INT_MAX:
        raise ValueError("cursor number out of range")
    return n


def _decode_cursor(cursor):
    """-> (datetime, int), or None if the cursor is unusable."""
    if len(cursor) > _CURSOR_MAX_CHARS:
        return None
    try:
        pad = "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(cursor + pad).decode("utf-8")
        created, _, ident = raw.rpartition("|")
        return datetime.fromisoformat(created), _cursor_int(ident)
    except (ValueError, TypeError, binascii.Error, UnicodeDecodeError):
        return None


# HOT'S CURSOR (v304) is its own shape -- "hot|<score>|<id>" -- because the
# keyset it pages by is (seven-day plays, id), not (created_at, id). A cursor
# from one sort handed to the other decodes as unusable, which is a 400, the
# same answer a mangled cursor gets.
MAX_QUERY_CHARS = 80
# HOW MANY IDS /api/skribls/meta will answer for in one request. The browser's
# list is capped at lib/posted.js's LIMIT of 200 plus any older entry still
# holding a key, so a full reconcile is a handful of requests rather than one;
# a cap is what stops the endpoint being a way to walk the table. 50 keeps the
# IN () clause small on every engine.
META_MAX_IDS = 50
# HOT_DAYS moved to skribl.core at v305 so skribl/views.py's purge reads the
# same window it must never delete inside of. Imported below with the rest.


# HOT HOLDS STILL FOR ONE SCROLL-THROUGH (the PRE-331 review's 6; the
# owner, Nov 3: "all yes"). Its order is plays in the last seven days, and
# plays arrive while somebody scrolls: a post that climbed past the cursor
# between two pages was never shown in that pass. So the first page notes
# the moment it ranked at, its cursor carries it ("as of", in microseconds
# since 1970), and every later page counts plays up to that moment only:
# one order for the whole pass. A fresh first page (a refresh) is a new
# moment. A cursor written before this (three parts) still pages, ranked
# as of now, as it always was.
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _encode_hot_cursor(score, post_id, as_of):
    tick = (as_of - _EPOCH) // timedelta(microseconds=1)
    raw = f"hot|{int(score)}|{int(post_id)}|{int(tick)}".encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _decode_hot_cursor(cursor):
    """-> (score, id, as_of or None), or None."""
    if len(cursor) > _CURSOR_MAX_CHARS:
        return None
    try:
        pad = "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(cursor + pad).decode("utf-8")
        parts = raw.split("|")
        if parts[0] != "hot" or len(parts) not in (3, 4):
            return None
        as_of = (_EPOCH + timedelta(microseconds=_cursor_int(parts[3]))
                 if len(parts) == 4 else None)
        return _cursor_int(parts[1]), _cursor_int(parts[2]), as_of
    except (ValueError, TypeError, OverflowError, binascii.Error, UnicodeDecodeError):
        return None


def _like_escape(text):
    """A LIKE pattern from what a person typed: their % and _ are letters."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _idempotency_hash(raw_key, viewer_id, client_id=None):
    """sha256('<scope>|<key>'), or None when the header is absent/unusable.

    Scoped so one client's key can never resolve to another's post: by the
    author when there is one, by the client's own capability when there is not.
    Keys are bounded (1-200 chars) — an unbounded header would otherwise be a
    free write amplifier into an indexed column.
    """
    if not raw_key or not isinstance(raw_key, str):
        return None
    raw_key = raw_key.strip()
    if not raw_key or len(raw_key) > 200:
        return None
    if viewer_id is None:
        # AN ANONYMOUS CALLER IS SCOPED BY A CLIENT CAPABILITY, OR NOT AT ALL.
        # v200 scoped every anonymous client to one literal namespace, which
        # made the header a shared capability: two strangers sending the same
        # key resolved to the SAME post, the second receiving the first's id
        # and share URL — a disclosure for unlisted posts (v200 follow-up
        # review, F2). "One client's key can never resolve to another's post"
        # needs an identity to scope by, and for a while the answer was that an
        # anonymous request has none, so a lost-response retry duplicated the
        # post: "an annoyance, not a leak". The acquisition audit of v302 named
        # what that comment missed (SK-AUD-001): the lost response also carried
        # the ONLY copy of the revocation key, so the first post was left live
        # with nobody able to withdraw it.
        # The identity is X-Skribl-Client: a random secret the browser minted
        # once and keeps (lib/posted.js). It is a capability, not a claim —
        # nobody can guess another client's — so scoping by it restores exactly
        # the property F2 demanded, and a request without one, or with a
        # malformed one, gets no namespace and behaves as before.
        cid = _client_capability(client_id)
        if cid is None:
            return None
        return hashlib.sha256(f"c{cid}|{raw_key}".encode()).hexdigest()
    return hashlib.sha256(f"u{viewer_id}|{raw_key}".encode()).hexdigest()


def _client_capability(raw):
    """A client-minted secret from a header, or None when absent/malformed.

    Shared by the idempotency scope (X-Skribl-Client) and the client-minted
    revocation key (X-Skribl-Delete-Token): 32-128 urlsafe-base64 characters,
    the shape secrets.token_urlsafe and getRandomValues both produce. Bounded
    so a header cannot be a write amplifier into an indexed column.
    """
    if not raw or not isinstance(raw, str):
        return None
    raw = raw.strip()
    return raw if CLIENT_TOKEN_RE.match(raw) else None


def _idempotent_replay(idem_hash, fingerprint):
    """The stored response for this key, or None if the key is unused.

    200, not 201: the post already existed when THIS request arrived. The body
    matches the original create response, so a client that missed the first
    answer can proceed identically. A mapping whose post has been deleted
    (the FK cascades) simply no longer exists, and the retry creates anew —
    which is right: the thing the key named is gone.
    """
    row = (session().query(SkriblIdempotency)
           .filter_by(key_hash=idem_hash).first())
    if row is None:
        return None
    if (row.request_fingerprint is not None
            and fingerprint is not None
            and row.request_fingerprint != fingerprint):
        # The key exists but names a DIFFERENT request (v201 review, F4).
        # Refuse rather than silently answer with the old post; a NULL stored
        # fingerprint is a pre-v202 row and replays as originally promised.
        return jsonify({"error": "This Idempotency-Key was already used with "
                                 "a different request body."}), 409
    post = session().query(SkriblPost).options(
        sa.orm.defer(SkriblPost.payload_json)).filter_by(id=row.post_id).first()
    if post is None:
        return None
    body = {
        "id": post.public_id,
        "url": url_for(".skribl_player", public_id=post.public_id),
        "idempotentReplay": True,
    }
    # The same post found again answers as it did the first time.
    body.update(_as_shown(post))
    return jsonify(body), 200


def _as_shown(post):
    """What a page needs to show a post it has just made, as the listing will.

    WHETHER IT HAS SOUND, from the server's own reading of the payload: the
    client that just posted cannot be trusted to answer this and was never
    asked (lib/posted.js stored no audio flag at all, so every browser-kept
    row rendered `has_audio` as undefined and the profile labelled every one
    SILENT, music and all). And THE DRAWING'S SIZE AND LINE, so the box takes
    the drawing's shape and says "Drawn in 15 sec" at once: /feed put a post
    it had just made in with its id alone, so it sat in the 16:9 box with the
    card's ground at its sides and a line that only said "watching at 1x",
    until a reload (the owner's phone, after #786). Every value is the
    listing's own for the row (feed_dict), so the two cannot disagree; none
    of them reads the payload.
    """
    listed = post.feed_dict()
    shown = {"hasAudio": bool(post.has_audio), "canvas_w": listed["canvas_w"],
             "canvas_h": listed["canvas_h"], "line": listed["line"]}
    # WHO ITS WORDS ARE FOR, once they are kept (bloobs.py): said to whoever
    # made it, so their editor knows it may stop keeping them.
    words = kept_for(post.id)
    if words:
        shown["bloob"] = words
    return shown


def register_routes(bp, *, index_route=False):
    @bp.teardown_request
    def _finish_parked_reservation(exc):
        """Resolve the parked post-slot reservation — promote on success,
        release on failure — WITHOUT assuming teardown ordering.

        On the SUPPORTED topology (host commits before the response), success
        finds the host transaction closed and both operations are cheap. On
        failure paths the host's rollback may not have run yet — Flask runs
        blueprint teardowns before app teardowns — so the limiter's write can
        collide with the host's still-open SQLite transaction. That collision
        is made FAST (bounded busy_timeout on the limiter's SQLite sessions)
        and CONTAINED (caught, logged) rather than divined away: introspecting
        the host session's transaction state under autobegin is guesswork, a
        bounded failed write is mechanics. Quota can leak only downward,
        briefly, only while the limiter's own store is failing or locked, and
        the log line says which (v202 review, F1+F2).

        The RELEASE side no longer costs the poster that wait (v207 review F2,
        owner decision (a)): when the delete cannot be delivered the limiter
        records the release in memory and stops counting the row immediately,
        deleting it on the next request that can get a writer. The exception
        still arrives here and is still logged — the degradation is now a
        deferred delete rather than a held slot. See ratelimit._tombstone_store
        for the scope this does and does not cover.
        """
        reservation = g.pop("_skribl_post_reservation", None)
        if reservation is None:
            return
        ip, token, succeeded = reservation
        try:
            if succeeded and exc is None:
                _rate_commit_post(token)
            else:
                _rate_release_post(ip, token)
        except Exception:
            # The failure-path collision this contains: Flask runs BLUEPRINT
            # teardowns before APP teardowns, so a host whose rollback lives
            # in app teardown (app.py's does) still holds its SQLite write
            # transaction when this fires — and the limiter's write from a
            # second connection hits the lock. The limiter's SQLite sessions
            # carry a SHORT busy_timeout (see _rate_sessionmaker) precisely so
            # that collision resolves in milliseconds as an exception, which
            # lands here, is LOGGED, and leaves the row pending — the
            # RATE_PENDING_TTL reconciliation is the documented and actual
            # degradation. Nothing raises out of teardown: a post the host
            # already committed stays a success, and an original request
            # exception is never masked by bookkeeping (v202 review, F1+F2).
            current_app.logger.exception(
                "skribl: limiter bookkeeping failed in teardown; reservation "
                "%s left pending for TTL recovery.", token)

    # errorhandler, NOT app_errorhandler: the app_ variant is APPLICATION-WIDE by
    # Flask's own definition, so a host's unrelated oversized upload would have
    # received Skribl's JSON "This Skribl is too large to post" message. Scoped
    # here, it answers only for Skribl's routes.
    @bp.errorhandler(413)
    def _payload_too_large(_error):
        return jsonify({
            "error": "This Skribl is too large to post. Try a smaller photo or a shorter audio loop."
        }), 413

    # A body nested deeply enough overflows the JSON parser's recursion, and
    # get_json(silent=True) swallows only ValueError -- so it was a 500 on
    # every JSON route (v317, security review). It is a bad request.
    @bp.errorhandler(RecursionError)
    def _too_deep(_error):
        return jsonify({"error": "That request is nested too deeply to read."}), 400

    # Registered ONLY when the host asks for it. Unconditionally claiming "/"
    # meant mounting Skribl silently replaced a host application's homepage —
    # Flask resolves duplicate rules by registration order and the blueprint
    # wins. See create_blueprint(index_route=...).
    if index_route:
        @bp.get("/")
        def home():
            """Standalone-site root, registered only when index_route=True."""
            return render_template("skribl/skribl_editor.html", signed=signed_for(None), skribl_brand=page_brand(),
                                   post_target=page_post_target(), skribl_studio=page_studio(),
                                   skribl_moving=app_moving())

    def _composing_for(compose):
        """What a host's composer says about the drawing it asks for (the Skribl site's comment box:
        its owner's yes, Dec 12, to three taps for a drawing in a comment). ?lines=1: the host shows
        where viewers start and what shows before Play under the drawing itself, so Add, and the
        Pad's Done, hand the drawing straight back without the Post sheet (lib/postsheet.js press),
        as a draw-back's underlay `lines` does; the host's own lines open the sheet. ?into=comment:
        the sheet, opened, says the drawing goes into a comment, not a post. Only with compose=1,
        and never for a face, a wrapping paper or a tune, which hand back something else."""
        if not compose:
            return False, None
        return (request.args.get("lines") == "1",
                "comment" if request.args.get("into") == "comment" else None)

    def _takes_words(compose):
        """WHETHER THIS PAPER HAS A BACK INSIDE A HOST'S POST: the drawing's own words, its Bloob (FUTURE.md 6az, step 3). Only
        where the host says its posts take them, ?bloob=1 (docs/INTEGRATION.md, "A drawing's own words"), so nobody writes
        something here that what it goes into cannot hold. The host leaves it out for a comment, a letter and a draw-back
        (lib/composehost.js does, for a host that says `bloob`)."""
        return bool(compose) and request.args.get("bloob") == "1"

    def _words_first():
        """A PAPER THAT OPENS ON ITS WORDS' SIDE, ready to write: ?side=bloob (FUTURE.md 6az, "WHERE ONE IS BEGUN"; the Skribl
        site's third door, a Bloob beside Draw and Flip: its owner's "Yes, a third door in Make", Dec 31). The same paper and
        the same page; only what its first frame shows is the other side, and its files come with the page and not after it
        (_skribl_words_first.html). The Pad's alone: a flip's words are its pill's. And only where the paper has two sides, which
        the page knows (skribl_editor.html two_sides)."""
        return request.args.get("side") == "bloob"

    def _rewrap_id(other_mode):
        """WRAP IT AGAIN (lib/rewrap.js): ?wrap=<id> opens the editor on that
        posted drawing, its sheet wrap-only. Only a well-formed id, and never
        with another mode of the page; whether it is yours is the server's to
        say when the drawing is asked for and when the wrap is saved."""
        wid = request.args.get("wrap")
        return wid if (not other_mode and wid and _valid_public_id(wid)) else None

    def _reedit_id(other_mode):
        """EDIT (lib/reedit.js; the Edit post mock's fifth answer, the owner's
        "all yes, build it", Dec 9): ?edit=<id> opens the editor on that
        posted drawing to change it, its link kept. Only a well-formed id, never
        with another mode of the page nor with ?wrap=; whether it is yours is
        the server's to say when it is asked for and when it is saved."""
        eid = request.args.get("edit")
        return eid if (not other_mode and not request.args.get("wrap") and eid and _valid_public_id(eid)) else None

    @bp.get("/skribl-pad")
    def skribl_editor():
        """Pad — the record-and-replay editor."""
        # COMPOSE MODE. ?compose=1 is the Pad opened from a host's post
        # composer — an overlay over their feed, not a page somebody navigated
        # to. It ends in "Add to post", which hands the finished drawing back to
        # the composer and PUBLISHES NOTHING: the host holds the payload on
        # their draft, so re-opening to change it is free and abandoning the
        # draft leaves nothing behind. The single POST happens when the host
        # posts, once. See skribl/static/editor_compose.js.
        #
        # A query flag rather than a separate route: it is the same editor, with
        # the same drawing surface and the same post-time payload work, ending
        # differently. A second route would be a second page to keep in step.
        #
        # YOUR HAND. ?letters=1 is the Pad as a page where a person draws their
        # own letters, one at a time on the real canvas with the real pen, so
        # each keeps its speed and pressure, and changes any of them later
        # (skribl/static/editor_letters.js). It began as the owner's letter
        # sheet; the owner made it everyone's. A query flag for the reason
        # compose is one, and never both at once.
        #
        # THE GALLERY CHOICE. ?gallery=1 (with compose=1) is a host that keeps
        # its own feed asking the author whether the drawing also goes in the
        # Skribls gallery: the sheet shows "Show in the Skribls gallery", off,
        # and a gallery caption under it once it is on (the owner's pick A,
        # FUTURE 6ah). The payload then says so, and the host keeps what it
        # says (examples/host_app/app.py compose). Without it, the host's
        # composer decides alone, as Skribl's own /feed does.
        #
        # A FACE. ?face=1 (with compose=1, after v330) is a host asking for
        # somebody's picture rather than a post's drawing (the face player,
        # _skribl_face.html): the Pad starts square, its words say it is your
        # face, and its sheet asks nothing a face does not use (no title, no
        # "Viewers start at", no gallery tick, no switch to Flip). It still
        # hands the payload back and posts nothing: the host keeps it.
        #
        # A HOST'S BRAND. Where the host gives one for this request (its own
        # address, say), the header wears its mark and the first open says its
        # hello; None is Skribl's own, byte for byte (skribl/brand.py). Flip
        # and the root ask the same, once a page.
        compose = request.args.get("compose") == "1"
        face = compose and request.args.get("face") == "1"
        # A WRAPPING PAPER (Wrap, step 2: "Draw on it", lib/drawpaper.js):
        # the Pad over the Post sheet's own editor, the drawing faint under
        # the pen, handing back the paper and posting nothing, as a face does.
        paper = compose and not face and request.args.get("paper") == "1"
        # A GIFT'S TUNE (Wrap, step 4: "Add a tune", lib/drawpaper.js): the
        # Pad's own music drawer in the same layer, handing back the stretch
        # of a song chosen there and posting nothing. The drawing's own music,
        # in the editor under the layer, is never touched.
        tune = compose and not face and not paper and request.args.get("tune") == "1"
        letters = not compose and request.args.get("letters") == "1"
        # YOUR HAND, OVER AN EDITOR. ?over=1 (with letters=1) is Your hand
        # opened in a layer over the Pad or Flip inside a host's post
        # (lib/handover.js), where going to it used to lose the drawing. The
        # page says the drawing is waiting, leaves out Post your letters (it
        # posts to Skribl, not to that post), and asks to be closed where it
        # used to go somewhere. over=face is the same over a face's Pad, where
        # there is no post to name. Anything else is Your hand as it was.
        over = request.args.get("over")
        # WHERE A HOST'S PEOPLE POST (skribl/posttarget.py): the plain Pad
        # alone, never one in a composer, Your hand or Wrap it again.
        rewrap = _rewrap_id(compose or face or letters)
        reedit = _reedit_id(compose or face or letters or paper or tune)
        straight, into = _composing_for(compose and not (face or paper or tune))
        return render_template("skribl/skribl_editor.html", signed=signed_for(None), compose=compose, straight=straight, into=into,
                               bloob=_takes_words(compose and not (face or paper or tune or straight or into)), words_first=_words_first(),
                               skribl_brand=page_brand(composing=compose), rewrap=rewrap, reedit=reedit,
                               post_target=None if (compose or letters or rewrap or reedit) else page_post_target(),
                               # A HOST'S STUDIO (skribl/studiolink.py): the ☰'s Library tile goes there.
                               skribl_studio=None if (compose or letters) else page_studio(),
                               # WHERE SKRIBL MOVED, in its own app (moved.py, moving.py): the note.
                               skribl_moving=None if letters else app_moving(compose),
                               gallery_choice=(compose and not face and not paper and not tune
                                               and request.args.get("gallery") == "1"),
                               face=face, paper=paper, tune=tune,
                               letters=letters,
                               letters_over=(letters and {"1": "post", "face": "face"}.get(over)) or None)

    @bp.get("/skribl-pad/files")
    def skribl_pad_files():
        """The scripts and styles the Pad's page asks for before it can be drawn on, one address a line."""
        # FOR A HOST'S PAGE THAT BRINGS THEM AHEAD OF IT (docs/INTEGRATION.md,
        # "The Pad's files, ahead of the Pad"; the Skribl site's splash).
        # READ OFF THE PAGE ITSELF, as this same request would be given it
        # (?compose=1 and all), so the list names nothing the page does not
        # and forgets nothing it does. AS TEXT, so no token goes out with it
        # (security.py _hands_out_the_token): it is asked for quietly behind
        # another page, and an answer that set the cookie could land after the
        # Pad's own, whose token would then no longer match it.
        named = re.findall(r'<(?:script[^>]*? src|link rel="stylesheet" href)="(/[^"]+\?v=[0-9a-f]+)"', skribl_editor())
        resp = make_response("\n".join(dict.fromkeys(named)))
        resp.mimetype = "text/plain"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @bp.get("/flip")
    def skribl_flip():
        """Flip — the frame-by-frame animator."""
        # Flip Mode — the frame-by-frame animation editor (standalone page for now;
        # folds into the pad as an in-app mode in a later phase).
        # ?compose=1 is Flip opened inside a host's post composer, as the Pad's
        # is (see skribl_editor above): "Add to post" hands the animation back
        # and publishes nothing. Reached from the Pad's ⋯ "Flip Mode" row while
        # composing, so a host needs one Skribl button, not two (owner, v316).
        # ?gallery=1 is the host's gallery choice, as on the Pad.
        compose = request.args.get("compose") == "1"
        rewrap = _rewrap_id(compose)
        reedit = _reedit_id(compose)
        straight, into = _composing_for(compose)
        return render_template("skribl/skribl_flip.html", signed=signed_for(None), compose=compose, straight=straight, into=into,
                               bloob=_takes_words(compose and not (straight or into)),
                               skribl_brand=page_brand(composing=compose), rewrap=rewrap, reedit=reedit,
                               post_target=None if (compose or rewrap or reedit) else page_post_target(),
                               skribl_studio=None if compose else page_studio(),
                               skribl_moving=app_moving(compose),
                               gallery_choice=compose and request.args.get("gallery") == "1")

    @bp.get("/library")
    def skribl_library():
        """The profile's Skribls tab: what you posted, with a full transport that goes full screen."""
        # Real posts, one payload at a time, played by the shared in-post
        # player -- verify_library.py pins all three. It was a mock until v275,
        # and this comment went on calling it a concept preview of demo drawings
        # for twenty releases after; an outside audit read the comment as
        # current and graded the product on it (SK-AUD-011).
        #
        # WHOSE (v304). Until the gallery, this page read the public listing
        # and called it "Your skribls" -- true only because nothing posted from
        # the editors was ever public, so the page was empty. The gallery made
        # that false the day somebody ticked the box. It is the PROFILE's tab
        # now, and a profile is somebody's: with a host's signed-in user it is
        # GET /api/skribls?user_id=<me> (the listing's own author filter); with
        # no accounts, which is the standalone app, it is what this browser
        # posted -- the same list "Your Skribls" in the menu keeps
        # (lib/posted.js), unlisted posts included, because they are yours.
        # The gallery is the public page; this one never was.
        #
        # A HOST'S OWN PLACE (skribl/brand.py `library`): where a host's brand
        # names its own page for a person's drawings at this address, the
        # Library sends people there, as the ☰'s tile does. In Skribl's own
        # app only where the host says `own_app`: elsewhere this page is
        # Skribl's there.
        brand = page_brand()
        if brand and brand["library"]:
            return redirect(brand["library"]["href"], 302)
        return render_template("skribl/skribl_library.html",
                               library_user_id=bp.skribl_current_user_id())

    @bp.get("/gallery")
    def skribl_gallery():
        """The public gallery: every Skribl its author chose to show, newest first."""
        # Opt-in, and only opt-in (v304). GET /api/skribls lists posts whose
        # visibility is "public", and the two editors' post sheets send that
        # value only when the author ticks "Show in the public gallery" — a
        # post made without the tick stays unlisted, reachable by its link and
        # listed nowhere. So this page is the listing every host feed reads,
        # rendered on the in-post player, with nothing of its own to filter or
        # invent: what it shows is what people chose. verify_gallery.py drives
        # the choice from both sheets and reads the page.
        # The report sheet's reasons are the API's closed set, rendered from
        # the same tuple, so the sheet cannot offer one the server refuses:
        # the section reads them from the app-wide `skribl_report` global
        # (init_skribl), which a host's Skribls page has too (after v330, B).
        #
        # A HOST'S OWN GALLERY (skribl/brand.py `gallery`): sent there, as
        # the ☰'s row is, where the host's brand names one; Skribl's own in
        # Skribl's own app, unless the host says `own_app`.
        brand = page_brand()
        if brand and brand["gallery"]:
            return redirect(brand["gallery"]["href"], 302)
        return render_template("skribl/skribl_gallery.html")

    @bp.get("/feed")
    def skribl_feed():
        """The demo host page: the in-post player and composer over the real listing."""
        # PREVIEW ROUTE for the in-post player — the smallest honest host. It
        # renders no posts of its own: the page fetches GET /api/skribls and
        # clones the skribl_inline() macro for each item, so what it shows is
        # whatever this deployment actually has, under the same visibility rules
        # every other reader gets. /library above plays real posts too, the
        # signed-in author's own; this is the public listing, as a feed shows it.
        #
        # Registered so the component can be seen and driven live
        # (harness/verify_inline.py drives this page). A host does not need this
        # route to embed the player — the two macros in
        # templates/skribl/_skribl_inline_player.html are the product; this is
        # the demonstration of them. Reads no request state and touches no
        # database, so leaving it unlinked is enough if you do not want it.
        return render_template("skribl/skribl_feed.html")

    @bp.before_request
    def _sent_on():
        """WHERE SKRIBL HAS MOVED TO (moved.py, the host's `set_moved`): a
        browser on one of Skribl's own pages there goes on to the same page at
        the new address; its own app, a composer's page, a drawing's link page
        and the API answer here as ever."""
        return send_on((request.endpoint or "").rsplit(".", 1)[-1])

    @bp.after_request
    def _keep_own_app(response):
        """SKRIBL'S OWN APP, KEPT FOR ITS VISIT (brand.in_own_app): opened at
        its start address (?app=1), the rest of the visit is Skribl's too."""
        return keep_own_app(response, url_for(".skribl_editor").rsplit("/", 1)[0] + "/")

    @bp.get("/manifest.webmanifest")
    def skribl_manifest():
        """The web app manifest a Home Screen install reads: name, icons, colours and where it opens."""
        # A route, not a static file (SK-AUD-013): every URL in it has to
        # follow the blueprint's mount point, and only url_for knows that. The
        # scope is the mount point itself, so the installed app owns Flip, the
        # library and every shared link as well as the Pad it opens on.
        # The icons go through the blueprint's cache-busting asset helper,
        # reached as bp.skribl_asset_url: asset_url lives in __init__, which
        # imports this module, so it is handed across on the blueprint like
        # skribl_media_store rather than imported (verify_seam resolves every
        # name at module level, and a function-local import is invisible to it).
        # SKRIBL'S OWN APP SAYS SO (brand.in_own_app): it opens the Pad with
        # ?app=1, so the editors in it are Skribl's wherever a host brands
        # them. Its id is the Pad's own address, the one an install made
        # before this had for its start, so an installed copy is the same app.
        start = url_for(".skribl_editor")
        body = {
            "id": start,
            "name": "Skribl",
            "short_name": "Skribl",
            "description": "Draw a post that plays.",
            "start_url": url_for(".skribl_editor", **{APP_PARAM: 1}),
            "scope": start.rsplit("/", 1)[0] + "/",
            "display": "standalone",
            "background_color": THEME_GROUND["dark"],
            "theme_color": THEME_GROUND["dark"],
            "icons": [
                {"src": bp.skribl_asset_url("icon-192.png"), "sizes": "192x192",
                 "type": "image/png"},
                {"src": bp.skribl_asset_url("icon-512.png"), "sizes": "512x512",
                 "type": "image/png"},
            ],
        }
        resp = jsonify(body)
        resp.mimetype = "application/manifest+json"
        return resp

    def worker_scopes():
        """WHAT SKRIBL'S SERVICE WORKER STANDS BEHIND (lib/offline.js asks for
        each, sw.js knows them): the folder Skribl is mounted in, where that
        folder is Skribl's own. Mounted at the root of a host with a homepage
        (index_route False, no folder), the folder is the host's whole site,
        and a worker behind every page of it would be woken by each one for
        nothing; there it stands behind its own pages alone, a scope each.
        (Asked of a host's page too: the Skribl site's, before the Pad.)"""
        folder = url_for(bp.name + ".skribl_sw")[:-len("sw.js")]
        if index_route or bp.url_prefix:
            return [folder]
        return [url_for(f"{bp.name}.{p}") for p in ("skribl_editor", "skribl_flip", "skribl_library")]
    bp.skribl_worker_scopes = worker_scopes

    @bp.get("/sw.js")
    def skribl_sw():
        """The service worker that opens the editors with no signal (network first, always)."""
        # At the mount point, not under /static: a worker controls only URLs
        # under its own path, and the pages are siblings of this route. A route
        # rather than a file for the manifest's reason: the page URLs and the
        # static prefix it matches against are url_for's, wherever the
        # blueprint is mounted. no-cache, so a phone checks for a new worker
        # every time it opens a page; the browser enforces that anyway after a
        # day, and a stale worker is the one thing here that must not linger.
        pages = [url_for(".skribl_editor"), url_for(".skribl_flip"),
                 url_for(".skribl_library")]
        if index_route:
            pages.append(url_for(".home"))
        # The folder every asset_url points into: url_for of a one-character
        # name, less the name.
        static_prefix = url_for(".static", filename="_")[:-1]
        resp = make_response(render_template("skribl/sw.js", pages=pages, scopes=worker_scopes(),
                                             static_prefix=static_prefix))
        resp.mimetype = "text/javascript"
        resp.headers["Cache-Control"] = "no-cache"
        return resp

    @bp.get("/build.json")
    def skribl_build():
        """The build the server is serving now (skribl.build_id), for the Home
        Screen app's "new version" check. Never cached: it is the question."""
        resp = jsonify({"build": bp.skribl_build_id()})
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @bp.get("/s/<public_id>")
    def skribl_player(public_id):
        """The public player a shared link opens."""
        # Server-render Open Graph / Twitter card metadata so shared links unfurl
        # with the Skribl's title + caption — social scrapers don't run the client
        # JS that fills those in. The lookup is best-effort: on a missing post or a
        # transient DB error we fall back to generic tags and still render the same
        # shell, so the existing client flow (which handles missing/invalid) is
        # unchanged. The SHELL is render-always; the STATUS is not (v290, v287
        # audit SK-BUG-005): a Skribl that is not there, or that this viewer may
        # not see, renders the same page with a 404, so a crawler or a link
        # preview does not cache a 200 for a page with no content and monitoring
        # can tell missing from fine. A failed read is not a missing post — the
        # database's trouble is not the link's — so that path keeps the 200.
        title = caption = None
        found = None            # True: the post is here; False: it is not; None: could not tell
        pre = None              # what the page can lay out before the drawing arrives
        ground = None           # the ground of a paper that draws itself
        kind = None             # "pad" or "flip", for the page's words (page_words)
        bloob = {}              # whether there is something on its back for whoever is looking (bloobs.py)
        signed = None           # ...and its maker's name, where a host gives one (models.set_signature_resolver)
        wrapped = None          # whether it is wrapped in paper: then it says nothing of what is in it until it is opened
        aloud = {}              # what it shows, for somebody who can't see it (telling.py)
        try:
            # A savepoint, not a rollback: this route is render-always by
            # design, so a database error must not take the page down — but the
            # old `session().rollback()` recovery threw away the HOST's pending
            # work along with our failed read (docs/INTEGRATION.md). Rolling
            # back to a savepoint reopens the transaction for whoever owns it
            # while touching nothing the host had already done.
            with session().begin_nested():
                post = None
                if _valid_public_id(public_id):
                    # Same reason as the feed: this route renders a shell with
                    # the title and caption in the Open Graph tags and nothing
                    # else. The template never references the payload — the
                    # client fetches it separately from /api/skribls/<id> — so
                    # loading it here pulled the whole drawing and its base64
                    # media over the database connection for every view of
                    # every shared link, to discard it.
                    q = (session().query(SkriblPost)
                         .options(sa.orm.defer(SkriblPost.payload_json))
                         .filter(SkriblPost.public_id == public_id))
                    if paper_draws_ready():
                        # A PAPER THAT DRAWS ITSELF (Wrap, step 3, Before
                        # Play) is never seen finished before it draws: the
                        # page shows its ground, the colour it was drawn on,
                        # where the post's picture (made with the paper on)
                        # would be. Read in the same statement, and only where
                        # the site keeps it (skribl/papers.py).
                        got = (q.add_columns(SkriblPostPaper.ground, SkriblPostPaper.post_id)
                               .outerjoin(SkriblPostPaper, SkriblPostPaper.post_id == SkriblPost.id)
                               .first())
                        post, ground, wrapped = got if got is not None else (None, None, None)
                    else:
                        post = q.first()
                # Treat a post the viewer may not read as absent: the shell
                # still renders (this route is render-always by design), the
                # client's fetch 404s, and the visitor gets the standard error
                # panel. What must NOT happen is a private Skribl's title and
                # caption being served to a social scraper in the Open Graph
                # tags.
                if post is not None and not post.visible_to(bp.skribl_current_user_id()):
                    post = None
                # AN EARLIER VERSION'S LINK OPENS THE NEWEST (creation.
                # replace_post; models.py, SkriblPost.replaced_by): a link
                # somebody was sent keeps working after its drawing changes,
                # and shows it as it is now.
                if post is not None and post.replaced_by:
                    return _onward(post, always=True)
                found = post is not None
                if post is None or not (isinstance(ground, str) and GROUND_RE.match(ground)):
                    ground = None
                if post is not None:
                    title, caption, kind = post.title, post.caption, post.kind
                    item = {"told": post.told, "inks": post.inks, "line": post.line, "wrap": {} if wrapped is not None else None}
                    aloud = {"told": told_in(item), "knows": "" if told_in(item) else knows(item),
                             "later": heard(item)["told"] if item["wrap"] is not None else None}
                    bloob = bloob_told(post, bp.skribl_current_user_id())
                    # THE PAGE AT ONCE (the posting mock's 2b, B). A long
                    # drawing's payload takes seconds to arrive and to paint,
                    # and the page stood blank all that time. Its size is a
                    # column (canvas_w/canvas_h, the tile's reason), so the
                    # page lays out its box and shows the post's own picture
                    # before the payload comes. The line's numbers come too
                    # (line_json, the in-post player's reason), so the line
                    # under the track is laid out at its own height and the
                    # box does not move when the drawing comes.
                    #
                    # A FLIP'S TOO (FUTURE 6x, the owner's "all yes" to B).
                    # Its card is its poster page and its link rests on that
                    # page (lib/holdtiming.js posterOf, one rule for both), so
                    # the picture is the page it gives way to. Its line says
                    # only the speed it plays at, 1x (a Flip has no artist's
                    # time and no Fit), so its words, and their height, are
                    # known before its data. Measured on a phone at about 12
                    # Mbps, a 9.2 MB Flip's box stood black 2 to 5 s and then
                    # jumped 144 px.
                    if post.kind in ("pad", "flip") and post.canvas_w and post.canvas_h:
                        line = {"drawn": 0, "play": 0, "speed": 1} if post.kind == "flip" else post.line
                        pre = {"w": post.canvas_w, "h": post.canvas_h,
                               # `begins`: where each sitting after the first began (round
                               # four's A), the breaks in its strip from its first paint.
                               "line": {k: line[k] for k in ("drawn", "play", "speed", "intime", "over", "begins") if k in line}
                                       if "drawn" in line else None}
                    # (With nothing behind its words there is nothing for a name to turn to, and none stands there.)
                    signed = signed_for(post.public_id) if bloob and bloob.get("bloob_front") != "alone" else None
                    if signed and bloob.get("name_at"):
                        signed = dict(signed, at=bloob["name_at"])
        except Exception:
            # The savepoint has already unwound; the outer transaction — and
            # anything the host had pending on it — is untouched and remains
            # the host's to finish.
            ground = None
        # A HOST'S OWN PLACES ON A DRAWING'S LINK (skribl/brand.py `home`,
        # `make` and `gallery`; the cohesion review's fifth decision, the
        # owner's "All yes", Dec 9): the way home to the host as the pill
        # home_url gives, "Make your own" to the host's own place to make one,
        # and the ⋯'s gallery named as the ☰ names it. Skribl's own in
        # Skribl's own app unless the host says `own_app`, and wherever the
        # host answers nothing.
        brand = page_brand()
        # AND ITS WORDS (brand.py page_words; the owner's yes, Dec 13, item 15
        # of "totally integrated"): where the host's brand names the app, the
        # tab, the preview and the foot say its name, and a drawing kept with
        # no name (the engine's "Untitled Skribl") says the page's words for
        # one, "Untitled drawing" ("Untitled flip" for a Flip). Skribl's own,
        # every word as it was.
        words = page_words(brand, flip=kind == "flip")
        title = shown_title(title, words)
        og_title, og_description = _og_meta(title, caption)
        if og_title == OG_DEFAULT_TITLE:
            og_title = words["app"] + " Pad"
        places = {}
        if brand and brand["home"]:
            places["skribl_home"] = {"url": brand["home"]["href"], "label": brand["home"]["label"]}
        return render_template(
            "skribl/skribl_player.html",
            player_make=brand["make"] if brand else None,
            player_gallery=brand["gallery"] if brand else None, **places,
            public_id=public_id,
            og_title=og_title,
            og_description=og_description,
            # Per-Skribl card: the card route serves the drawing's own thumbnail
            # (stored at post time) and falls back to the static branded card on a
            # miss, so this URL always resolves — and being unique per id, it also
            # stops every shared link from unfurling with the same generic image.
            og_image=url_for(".skribl_card", public_id=public_id, _external=True),
            og_url=url_for(".skribl_player", public_id=public_id, _external=True),
            pre=pre, pre_title=title, pre_caption=caption, paper_ground=ground,
            skribl_brand=brand, post_kind=kind, signed=signed, aloud=aloud, **bloob,
        ), (404 if found is False else 200), ({"Cache-Control": "private, no-store"} if bloob.get("bloob") == "me" else {})

    def _onward(post, always=False):
        """Where a request for an EARLIER VERSION of a drawing goes on to
        (creation.replace_post; models.py, SkriblPost.replaced_by): the same
        address with the newest's id, its query kept. An emptied one sends
        every request on; one kept whole (a draw-back keeps the drawing it
        answered) is still served as it is, its drawing and its pictures,
        and only its link page (`always`) opens the newest. None where there
        is nowhere to go. Never kept: the newest can change again."""
        if post is None or not post.replaced_by or not _valid_public_id(post.replaced_by):
            return None
        if not always and post.payload_json:
            return None
        where = dict(request.view_args or {})
        where["public_id"] = post.replaced_by
        where.update(request.args.to_dict(flat=True))
        resp = redirect(url_for(request.endpoint, **where))
        resp.headers["Cache-Control"] = "no-store"
        return resp

    def _thumbnail_response(public_id, small=False, sharp=False):
        """The post's own thumbnail as a response, or None for the caller's fallback.

        `small`: the card at half its size where the editor made one
        (`thumbnailSmall`, for the tiles: /s/<id>/poster?w=s), else the card
        itself, so a drawing posted before there was one still shows.

        `sharp`: the drawing alone, up to 1600 pixels on its long side, where
        the editor made one (`thumbnailLarge`, for the player at rest:
        /s/<id>/poster?w=l), else None; never the card, which frames the
        drawing differently (pictures.sharp_for). A PNG, a JPEG or a WebP.

        One reader for two routes. /s/<id>/card.png is what a link unfurls
        with, and /s/<id>/poster is what the in-post player and the library
        tile show idle; both serve the thumbnail generated client-side at post
        time and stored in the payload, and they part only in what they serve
        when there is none. Best-effort and never an error: on a missing post,
        a missing or malformed thumbnail, or a transient DB error this returns
        None and each route redirects to ITS static fallback, so neither URL
        ever 404s. The visibility check, the externalised-store resolution,
        the size cap and the cache rule are all here, once.
        """
        try:
            # Savepoint for the same reason as the player shell above: recover
            # from OUR failed read without rolling back the host's transaction.
            with session().begin_nested():
                post = thumb = kept = None
                if _valid_public_id(public_id):
                    # THE PICTURE ALONE, KEPT BESIDE THE DRAWING (pictures.py;
                    # the owner, Dec 1: "all the drawings take forever to
                    # load"). The payload is the whole drawing, routinely
                    # megabytes. Since the speed check (Nov 29) the picture
                    # was read out of it by its JSON path, which on
                    # PostgreSQL still re-parsed the whole drawing for every
                    # tile; now it is its own row, read with the post in one
                    # statement (the small one where it has one, else the
                    # card). Where the table is not there, by the JSON path
                    # as before.
                    if sharp:
                        post, thumb = sharp_for(public_id)
                        kept = True
                    else:
                        post, thumb, kept = picture_for(public_id, small)
                viewer = bp.skribl_current_user_id()
                # The thumbnail IS the drawing. Serving it for a private post leaks
                # the content itself, not merely its existence — so fall through to
                # the generic branded card exactly as for a missing post.
                if post is not None and not post.visible_to(viewer):
                    post = None
                if post is not None and post.replaced_by:
                    onward = _onward(post)
                    if onward is not None:
                        return onward
                if post is not None and kept is False:
                    # A DRAWING FROM BEFORE, asked for by somebody who may
                    # see it: its pictures are read out of the payload this
                    # once and kept (pictures.copy_pictures), so its next
                    # ask is a row like any other.
                    thumb = copy_pictures(post, small)
                if post is not None:
                    decoded = _decode_data_url_image(thumb, sharp=sharp)
                    if decoded is None and isinstance(thumb, str):
                        # EXTERNALISED thumbnail. With an externalising store
                        # the payload holds the STORED URL, not a data URL —
                        # so every card on such a deployment silently fell
                        # back to the generic branded image. Resolution goes
                        # through this post's OWN association rows, matching
                        # each key's presentation URL by equality (v200
                        # follow-up review, F8): parsing a key out of the URL
                        # string reintroduced exactly the derive-authz-from-
                        # presentation mistake put_data_url() was changed to
                        # avoid, and broke silently for any custom store whose
                        # URLs carry a CDN path or query string. A store whose
                        # URLs are non-deterministic (signed, expiring) simply
                        # falls back to the branded card — documented, and
                        # strictly no worse than v199. Bounded by the post's
                        # association fan-out, and still under the visibility
                        # check made above and the size cap below.
                        _store = bp.skribl_media_store
                        if (callable(getattr(_store, "read", None))
                                and callable(getattr(_store, "url_for_key",
                                                     None))):
                            _keys = [row[0] for row in
                                     session().query(SkriblPostMedia.media_key)
                                     .filter_by(post_id=post.id).all()]
                            for _key in _keys:
                                try:
                                    if _store.url_for_key(_key) != thumb:
                                        continue
                                    _got = _store.read(_key)
                                except Exception:
                                    break
                                if isinstance(_got, tuple):
                                    decoded = (_got[0], _got[1])
                                break
                    # Size cap: see MAX_CARD_BYTES. Oversize → static fallback below.
                    if decoded is not None and len(decoded[0]) > MAX_CARD_BYTES:
                        decoded = None
                    if decoded is not None:
                        data, mimetype = decoded
                        resp = current_app.response_class(data, mimetype=mimetype)
                        # Immutable once posted; let scrapers/CDNs cache by URL.
                        # NEVER `public` for a post that is not public. A shared
                        # CDN or proxy would cache the authorised author's thumbnail
                        # and then serve it to unauthorised viewers without ever
                        # re-running visible_to(). The thumbnail IS the drawing.
                        # Public caching only behind the same deployment
                        # opt-in as /media/<key>, for the same reason:
                        # visibility is revocable and a shared cache does not
                        # re-check. visible_to(None) — the ONE predicate again
                        # — so a host policy refusing this post refuses the
                        # cache hint too.
                        #
                        # KEPT, SHOWN AT ONCE AND ASKED AGAIN QUIETLY, WHERE
                        # ANYBODY MAY SEE IT (PICTURE_KEPT, above: the speed
                        # check of Nov 29 kept it and asked first; Dec 1, it
                        # is shown first). The ETag rides it, and the 304 is
                        # only ever answered here, after visible_to has run
                        # again for this viewer; refused, they get the
                        # fallback, never a 304, and the kept copy is
                        # replaced. Kept bytes are bytes the whole world may
                        # have. A picture only some may see (the author's
                        # own, a drawn letter's) stays `private, no-store`,
                        # kept by nobody.
                        anybody = viewer is None or post.visible_to(None)
                        if (post.visibility == "public" and anybody
                                and bp.skribl_public_media_cache):
                            resp.headers["Cache-Control"] = (
                                f"public, max-age={PUBLIC_MEDIA_MAX_AGE}")
                        elif anybody:
                            resp.headers["Cache-Control"] = PICTURE_KEPT
                        else:
                            resp.headers["Cache-Control"] = "private, no-store"
                            return resp
                        resp.add_etag()
                        return resp.make_conditional(request)
        except Exception:
            # The savepoint already unwound; the host's transaction is intact.
            pass
        return None

    @bp.get("/s/<public_id>/card.png")
    def skribl_card(public_id):
        """The share-card image link unfurls use."""
        # No thumbnail: the branded card. For an unfurl that is the right
        # picture — a link to Skribl, with nothing of the post to show.
        return (_thumbnail_response(public_id)
                or redirect(url_for(".static", filename="og-card.png")))

    @bp.get("/s/<public_id>/poster")
    def skribl_poster(public_id):
        """The idle poster the in-post player and the library tiles show: the drawing, or a blank canvas — never the branded card."""
        # No thumbnail: a blank canvas, 1200x630 like the card so the poster
        # crop (lib/sharecard.js band()) lands the same. The branded card here
        # was the v287 audit's SK-BUG-006: cropped to the drawing's band, every
        # API-created post's tile read "ibl Pad / that replay in time with
        # music", a fragment of an advert where the person's picture belongs.
        # A blank is what "the drawing on its canvas" degrades to when there
        # is no drawing to show.
        #
        # ?w=s, THE SMALL ONE (the speed check, Nov 29): the card at half its
        # size, 600x315, for a tile, a face and a drawn comment, which show
        # it at a few hundred pixels; the card where a drawing has none. Any
        # other ?w is the card: one cache entry each, no room to make more.
        # A small one that is there and cannot be shown falls back to the
        # card, as a drawing with none does.
        #
        # ?w=l, THE SHARP ONE (the owner, Dec 13: "The resolution on the feed
        # images is poor compared to what they actually look like"): the
        # drawing alone, up to 1600 pixels on its long side, which the player
        # lays WHOLE on its box at rest where describe_posts says there is
        # one. One gone since (a wrap saved without one) is the blank, NEVER
        # THE CARD: laid whole, a card shows its margins and a cut of the mark
        # under the drawing, the fragment SK-BUG-006 was. The drawing comes
        # when it plays, and the card again at the next look.
        w = request.args.get("w")
        if w == "l":
            return (_thumbnail_response(public_id, sharp=True)
                    or redirect(url_for(".static", filename="poster-blank.svg")))
        return ((w == "s" and _thumbnail_response(public_id, small=True))
                or _thumbnail_response(public_id)
                or redirect(url_for(".static", filename="poster-blank.svg")))

    @bp.get("/s/<public_id>/paper")
    def skribl_paper(public_id):
        """The drawing's wrapping paper alone (skribl/papers.py), which the
        link page lays over the drawing until Play. 404 for a drawing with
        none, and for one this viewer may not see: the paper is the artist's
        own drawing too. Kept and asked again quietly where anybody may see
        the drawing, as its poster is; never kept otherwise."""
        try:
            with session().begin_nested():
                post = picture = None
                if _valid_public_id(public_id):
                    post, picture = paper_for(public_id)
                viewer = bp.skribl_current_user_id()
                if post is not None and post.visible_to(viewer):
                    decoded = _decode_data_url_image(picture)
                    if decoded is not None:
                        resp = current_app.response_class(decoded[0], mimetype=decoded[1])
                        if viewer is None or post.visible_to(None):
                            resp.headers["Cache-Control"] = PICTURE_KEPT
                            resp.add_etag()
                            return resp.make_conditional(request)
                        resp.headers["Cache-Control"] = "private, no-store"
                        return resp
        except Exception:
            pass
        return jsonify({"error": "No paper here."}), 404

    @bp.get("/s/<public_id>/paper.json")
    def skribl_paper_recording(public_id):
        """The recording one of the artist's own papers draws itself from
        (Wrap, step 3, Before Play; skribl/papers.py), which the link page
        plays into the paper when it first comes into view. A ready-made
        paper's is Skribl's own (skribl/static/papers/<name>.json). 404 where
        there is none, and for a drawing this viewer may not see; kept as
        /s/<id>/paper is."""
        try:
            with session().begin_nested():
                post = recording = None
                if _valid_public_id(public_id):
                    post, recording = paper_recording_for(public_id)
                viewer = bp.skribl_current_user_id()
                if post is not None and isinstance(recording, dict) and post.visible_to(viewer):
                    resp = jsonify(recording)
                    if viewer is None or post.visible_to(None):
                        resp.headers["Cache-Control"] = PICTURE_KEPT
                        resp.add_etag()
                        return resp.make_conditional(request)
                    resp.headers["Cache-Control"] = "private, no-store"
                    return resp
        except Exception:
            pass
        return jsonify({"error": "No recording here."}), 404

    @bp.get("/s/<public_id>/paper/tune")
    def skribl_paper_tune(public_id):
        """The gift's tune alone (Wrap, step 4; skribl/papers.py), which the
        players ask for when the gift is opened and play as its paper comes
        off. 404 for a drawing whose paper plays none, and for one this viewer
        may not see; kept as /s/<id>/paper is."""
        try:
            with session().begin_nested():
                post = tune = None
                if _valid_public_id(public_id):
                    post, tune = paper_tune_for(public_id)
                viewer = bp.skribl_current_user_id()
                if post is not None and post.visible_to(viewer):
                    decoded = _decode_data_url_audio(tune)
                    if decoded is not None:
                        resp = current_app.response_class(decoded[0], mimetype=decoded[1])
                        if viewer is None or post.visible_to(None):
                            resp.headers["Cache-Control"] = PICTURE_KEPT
                            resp.add_etag()
                            return resp.make_conditional(request)
                        resp.headers["Cache-Control"] = "private, no-store"
                        return resp
        except Exception:
            pass
        return jsonify({"error": "No tune here."}), 404

    @bp.get("/s/<public_id>/bloob.json")
    def skribl_bloob(public_id):
        """The words on the back of a post's paper, its Bloob (bloobs.py), for
        whoever turns it over. AN ADDRESS OF THEIR OWN THAT ASKS WHO IS ASKING:
        words just for their maker are 404 to anybody else, as a drawing with
        none is and one this viewer may not see, so nobody is told there are
        any. Never kept by a cache: they can be changed, and taken back. An
        earlier version's are the newest's (creation.replace_post)."""
        post = words = None
        if _valid_public_id(public_id):
            post, words = bloob_for(public_id, bp.skribl_current_user_id())
        onward = _onward(post, always=True)
        if onward is not None:
            return onward
        resp = jsonify(words if words is not None else {"error": "No words here."})
        resp.headers["Cache-Control"] = "private, no-store"
        return (resp, 200) if words is not None else (resp, 404)

    @bp.post("/api/skribls")
    def create_skribl():
        """Create a post."""
        # Two budgets (review #7). The ATTEMPT budget is charged on every request
        # and exists to stop request floods; the POST budget is charged only when
        # a post commits, so a burst of malformed bodies can no longer exhaust a
        # shared IP's legitimate posting allowance. Both are checked before any
        # body parsing. 429 is a 4xx, so the composer's existing error path
        # surfaces this verbatim and refuses to fake a success (see sendSkribl).
        #
        # CSRF FIRST (v317, third review): a request another site forged is
        # refused before it is charged, or any page the author visits could
        # spend their connection's budget with auto-submitting forms and lock
        # them out of posting for the hour. The check reads a header and a
        # cookie, never the body, so it costs less than the charge does.
        # It goes through the same pair the destructive routes use (an inline
        # copy of the rule until v299). See _csrf_ok, below, for when it is
        # enforced at all.
        if not _csrf_ok():
            return _csrf_refusal()
        client_ip = _client_ip()
        if _rate_limited(client_ip, "attempts"):
            return jsonify({
                "error": ("Too many requests from this connection. Nothing was "
                          "lost — wait a little and try again.")
            }), 429
        # NOTE: the post cap is enforced by _rate_reserve_post immediately before
        # the insert, not here. Checking here and recording after the commit left a
        # window where concurrent requests all saw room and all committed.
        # (Review round 2, #2)

        # IDEMPOTENCY (outside review, P1). A response lost in transit leaves
        # the client unable to tell "never happened" from "happened and I
        # missed the answer"; a bare retry then duplicates the post. With an
        # Idempotency-Key header the retry resolves to the SAME post. The
        # lookup runs BEFORE the post-slot reservation, so a replayed success
        # costs no second quota slot. Scoped per author (see
        # SkriblIdempotency); opt-in, so clients without the header behave
        # exactly as before.
        author_id = bp.skribl_current_user_id()
        idem_hash = _idempotency_hash(request.headers.get("Idempotency-Key"),
                                      author_id,
                                      request.headers.get("X-Skribl-Client"))
        idem_fp = None
        if idem_hash is not None:
            # The fingerprint binds the key to THIS body (v201 review, F4):
            # same key + same fingerprint replays, same key + different
            # fingerprint is refused — never a silent replay of an older post
            # under a reused key. Raw post-inflate bytes: exactly what the
            # parser will see.
            idem_fp = hashlib.sha256(request.get_data(cache=True)).hexdigest()
            prior = _idempotent_replay(idem_hash, idem_fp)
            if prior is not None:
                return prior

        payload = request.get_json(silent=True)
        # A HOST'S HELD STATE (models.set_visibility_values' `held`) is made
        # by the host's own code alone, never through this route: refused as
        # a state nobody taught Skribl is.
        if isinstance(payload, dict) and payload.get("visibility") in visibility_held():
            return jsonify({"error": "Unknown visibility."}), 400

        # Reserve a post slot atomically, right before the only database write.
        # Released below if no row is produced, so a failed insert doesn't burn
        # quota. This makes the single-process limiter internally correct; it is
        # still not distributed (#13). (Review round 2, #2)
        post_token = _rate_reserve_post(client_ip)
        if post_token is None:
            return jsonify({
                # Says the limit, and says the work is safe. The old copy —
                # "you're posting too fast, please wait" — reads as a scolding
                # and leaves the real question ("did I just lose my animation?")
                # unanswered, which is the part that actually alarms someone.
                "error": ("You've hit the posting limit for now. Your Skribl is "
                          "still here — try again in a little while.")
            }), 429

        # EVERYTHING THE PAYLOAD ITSELF DECIDES IS create_post's, not this
        # route's — validation, visibility, title, media externalisation, the
        # insert and its savepoints. This route contributes only what is HTTP:
        # the two rate budgets, CSRF, the Idempotency-Key header, and JSON. See
        # skribl/creation.py's header for why the split runs exactly there.
        #
        # try/finally, not a single release on the id-exhaustion path: ANY other
        # exception (operational error, lost connection, disk full) used to
        # return 500 with the slot still held for the full window.
        # (Review round 3, #1)
        created = False
        try:
            made = create_post(payload,
                               author_id=author_id,
                               media_store=bp.skribl_media_store,
                               idempotency=((idem_hash, idem_fp)
                                            if idem_hash is not None else None),
                               # The client's own revocation key, if it minted
                               # one (SK-AUD-001; see create_post). Anonymous
                               # only; create_post ignores it for an owner.
                               delete_token=_client_capability(
                                   request.headers.get("X-Skribl-Delete-Token")),
                               bloob=True)
        except SkriblIdempotencyRace:
            # A concurrent request committed first under this key. Resolve to
            # the winner — same fingerprint rule as the fast path, so a
            # concurrent DIFFERENT body under the same key gets the 409, not
            # the other request's post.
            prior = _idempotent_replay(idem_hash, idem_fp)
            if prior is not None:
                return prior
            return jsonify({"error": "A concurrent request is already using "
                                     "this idempotency key."}), 409
        except SkriblRejected as rejected:
            body = {"error": rejected.message}
            if getattr(rejected, "detail", None):
                body["detail"] = rejected.detail
            return jsonify(body), rejected.status
        except SkriblUnavailable as unavailable:
            return jsonify({"error": unavailable.message}), unavailable.status
        except Exception:
            # No rollback here: the session and its transaction are the host's
            # (see docs/INTEGRATION.md). create_post's savepoints have already
            # unwound this route's own rows; deciding the fate of the outer
            # transaction — including whatever the host had pending before this
            # request — is the host's teardown's job, and app.py does exactly
            # that for the standalone deployment.
            raise
        else:
            created = True
            public_id = made.public_id
            # ALL post-slot bookkeeping happens in TEARDOWN, after the host's
            # transaction has closed (see _finish_parked_reservation for the
            # full why): the rows are FLUSHED, not committed, and on SQLite the
            # host's open write transaction and the limiter's own session cannot
            # both hold the write lock — a promote or release issued now
            # deadlocks the very request it accounts for. So the reservation is
            # parked with its outcome, and teardown promotes on success or
            # releases on failure.
            g._skribl_post_reservation = (client_ip, post_token, True)
        finally:
            if not created and post_token is not None:
                # Parked for teardown, NOT released here: on the failure path
                # the host session may hold this request's flushed-then-
                # poisoned writes, and a limiter delete on a second SQLite
                # connection blocks against that open transaction. Teardown
                # runs after the host transaction ends, where the release is
                # cheap and safe.
                g._skribl_post_reservation = (client_ip, post_token, False)

        body = {
            "id": public_id,
            # Was f"/s/{public_id}" — a root literal, which returned the wrong
            # path the moment Skribl mounted under a prefix. The client trusts
            # this value for the share link, so it has to be built from the
            # route, not from a string. (verify_prefix.py pins it.)
            "url": url_for(".skribl_player", public_id=public_id)
        }
        # THE ONLY TIME THIS VALUE EXISTS. An anonymous post gets a revocation
        # capability; only its SHA-256 is stored, so this response is the sole
        # opportunity to hand the raw token to whoever made the post. A client
        # that discards it has published something it can never withdraw, which
        # is why the standalone app writes it into the local "Your Skribls"
        # entry in the same tick.
        #
        # Absent for an owned post: that one is authorised by its owner and a
        # second credential would only be something else to leak.
        # WHETHER IT HAS SOUND, ITS SIZE AND ITS LINE: what a page needs to
        # show the post at once, the listing's own values (_as_shown says why).
        body.update(_as_shown(made.post))
        if made.delete_token:
            body["deleteToken"] = made.delete_token
        return jsonify(body), 201

    @bp.get("/media/<key>")
    def media(key):
        """Serve a content-addressed blob.

        Any store that can `read` a key is served HERE, through the
        authorisation below — including S3. The gate used to be
        `isinstance(store, LocalDiskStore)`, with a docstring saying an
        S3-backed deployment "hands out bucket URLs and never routes through
        here". That is precisely the shape of the bug this route was written to
        close: externalising media had made a private Skribl's audio and images
        retrievable by anyone holding the URL. A bucket URL cannot ask who is
        looking, so an S3 store returns an app URL and arrives here like the
        rest. See the note above S3Store.
        """
        store = bp.skribl_media_store
        if not callable(getattr(store, "read", None)) or not KEY_RE.match(key or ""):
            abort(404)

        # AUTHORISE, do not merely validate the key shape.
        #
        # This route previously served any object whose key was well-formed and
        # present on disk, with no reference to the post that owns it. So with
        # SKRIBL_MEDIA_BACKEND=local, a private Skribl's audio and images were
        # retrievable by anyone holding the URL — and the URL is handed out in
        # the payload. Externalising media silently routed around the visibility
        # rule the other three surfaces enforce.
        #
        # A key is content-addressed, so the same object can be referenced by
        # several posts; the viewer needs only ONE of them to be readable.
        viewer = bp.skribl_current_user_id()
        # Indexed equality join through skribl_post_media. This was a
        # CAST(payload_json AS TEXT) LIKE '%key%' scan, which was FORGEABLE (the
        # API preserves unknown JSON fields, so anyone could paste a private
        # object's key into their own public post and be granted a "reference"),
        # unindexed (a full scan of every payload on every blob request), and
        # capped at 25 rows with no ORDER BY (so a widely-referenced object could
        # 404 for someone genuinely authorised). See SkriblPostMedia.
        # Authorisation as a single EXISTS. No rows are materialised at all,
        # so the cost is constant no matter how many posts reference a
        # content-addressed object.
        #
        # This has now been wrong twice in the same way. `.limit(25)` on whole
        # posts, then `.limit(1000)` on two columns — both arbitrary caps with no
        # ORDER BY, so an authorised private reference sitting beyond the cap
        # produced a false 404 for its own owner. A cap is not a fix for
        # unbounded fan-out; not materialising the fan-out is.
        # ONE predicate for all four surfaces. Payload, card and player ask
        # SkriblPost.visible_to(); this route used to hard-code a
        # public/unlisted/owner allowlist in SQL instead — so a host's
        # visibility policy (set_visibility_policy) was consulted everywhere
        # EXCEPT here. A policy granting its own 'draft' state got a 404 for
        # the media of a post it had just served, and — the dangerous
        # direction — a policy REVOKING readability (moderated, blocked) was
        # ignored and the media served anyway. (Outside review, P0.)
        #
        # With no policy installed, the built-in rule is still evaluated as a
        # single EXISTS — no rows materialised, constant cost regardless of
        # fan-out (the .limit(25)/.limit(1000) false-404 history above). With a
        # policy installed the rule is host Python, so the referencing posts
        # are streamed (payload deferred, batched, no arbitrary cap) and
        # visible_to() is asked post by post, short-circuiting on the first
        # grant. The worst case — every reference refused — walks the full
        # fan-out; that is the honest cost of a Python policy, and it is paid
        # only by deployments that installed one.
        if _visibility_policy() is None:
            readable = sa.select(SkriblPostMedia.id).join(
                SkriblPost, SkriblPost.id == SkriblPostMedia.post_id).where(
                SkriblPostMedia.media_key == key,
                # Allowlist, not "!= private": this must agree with
                # SkriblPost.visible_to, which refuses states it does not know.
                # A query that says "anything but private" would hand out the
                # media of a host-defined 'draft' post while the post itself
                # was refused.
                sa.or_(SkriblPost.visibility.in_(("public", "unlisted")),
                       # Normalised for the same reason every other comparison
                       # is: the column is text and an integer host passes 42.
                       sa.and_(SkriblPost.user_id == normalise_user_id(viewer),
                               sa.literal(viewer is not None))))
            granted = session().query(readable.exists()).scalar()
        else:
            granted = False
            refs = (session().query(SkriblPost)
                    .join(SkriblPostMedia,
                          SkriblPost.id == SkriblPostMedia.post_id)
                    .filter(SkriblPostMedia.media_key == key)
                    .options(sa.orm.defer(SkriblPost.payload_json))
                    .yield_per(100))
            for ref in refs:
                if ref.visible_to(viewer):
                    granted = True
                    break
        if not granted:
            # Either referenced by no post at all (orphaned) or by none this
            # viewer may read. Same 404 either way: a different answer for the
            # two cases would confirm the object exists.
            abort(404)

        found = store.read(key)
        if found is None:
            abort(404)
        raw, content_type = found
        resp = current_app.response_class(raw, mimetype=content_type)
        # Content-addressed, so the bytes at this URL can never change; who may
        # read them can, so the window is short (PUBLIC_MEDIA_MAX_AGE).
        # Only cache publicly when EVERY referencing post is public. Content
        # addressing makes the bytes immutable, but it does not make them
        # public, and a shared cache does not re-check authorisation.
        # Cache policy: a second, independent EXISTS. Public only when NO
        # referencing post is non-public.
        # ...and only behind the deployment's explicit opt-in. Visibility is
        # REVOCABLE: a post can go public -> private, and a shared cache never
        # re-runs visible_to(), so "public, immutable" turns a revocation into
        # a promise the cache keeps breaking until it expires. The default is
        # therefore private, no-store for EVERYTHING served through an
        # authorisation check; a deployment that accepts the revocation window
        # says so with public_media_cache=True / SKRIBL_PUBLIC_MEDIA_CACHE=1.
        # (Outside review, P0: no shared-public cache responses for
        # viewer-dependent or revocable authorisation without a declaration.)
        public_only = False
        if bp.skribl_public_media_cache:
            if _visibility_policy() is None:
                non_public = sa.select(SkriblPostMedia.id).join(
                    SkriblPost, SkriblPost.id == SkriblPostMedia.post_id).where(
                    SkriblPostMedia.media_key == key,
                    SkriblPost.visibility != "public")
                public_only = not session().query(non_public.exists()).scalar()
            else:
                # A policy can refuse a 'public' post, so under a policy the
                # question is asked the only way it can be answered: is every
                # referencing post readable by an ANONYMOUS viewer? First
                # refusal wins. AND PUBLIC (the PRE-331 review's 8): an
                # unlisted post is readable by whoever holds its link, so
                # asked only that, its media went out `public` behind any
                # policy, where with none it stayed private. Both branches
                # now ask what the share card asks: public, and readable by
                # anyone.
                public_only = True
                refs = (session().query(SkriblPost)
                        .join(SkriblPostMedia,
                              SkriblPost.id == SkriblPostMedia.post_id)
                        .filter(SkriblPostMedia.media_key == key)
                        .options(sa.orm.defer(SkriblPost.payload_json))
                        .yield_per(100))
                for ref in refs:
                    if ref.visibility != "public" or not ref.visible_to(None):
                        public_only = False
                        break
        if public_only:
            # Bounded, and NOT immutable — see PUBLIC_MEDIA_MAX_AGE. The bytes
            # are immutable; the permission to read them is not, and only the
            # second one matters to a cache.
            resp.headers["Cache-Control"] = (
                f"public, max-age={PUBLIC_MEDIA_MAX_AGE}")
        elif content_type.startswith("audio/") and (viewer is None or _anybody_may(key)):
            # A SONG ANYBODY MAY HEAR IS KEPT BY THE ONE WHO HEARD IT, AND ASKED
            # ABOUT EVERY TIME: `no-cache` is "ask first", so what is above is
            # asked again at every play, and a song taken back is a 404 as it
            # always was; where the answer is still yes it is 304 and not three
            # megabytes again. One only some may hear is kept by nobody.
            resp.headers["Cache-Control"] = "private, no-cache"
        else:
            resp.headers["Cache-Control"] = "private, no-store"
        # Never let a stored blob be re-interpreted as something executable.
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Content-Disposition"] = "inline"
        # Named by what is in it, so the name is the ETag. AND A PIECE OF IT WHERE A
        # PIECE IS ASKED FOR (206): an <audio> in Safari asks for the first two
        # bytes before it asks for a song, and plays nothing from a server that
        # answers with the whole.
        resp.set_etag(key)
        return resp.make_conditional(request, accept_ranges=True, complete_length=len(raw))

    def _anybody_may(key):
        """Whether somebody signed out may read any post with this in it, as a
        picture is asked (PICTURE_KEPT): then its bytes are the whole world's already."""
        refs = (session().query(SkriblPost)
                .join(SkriblPostMedia, SkriblPost.id == SkriblPostMedia.post_id)
                .filter(SkriblPostMedia.media_key == key)
                .options(sa.orm.defer(SkriblPost.payload_json)).yield_per(100))
        return any(ref.visible_to(None) for ref in refs)

    @bp.get("/api/skribls")
    def list_skribls():
        """Feed-shaped listing: metadata only, cursor-paginated.

        NOT offset-paginated. OFFSET makes the database walk and discard every
        skipped row, so page 50 costs fifty times page 1, and a post created
        mid-scroll shifts every subsequent page and duplicates an item. A
        keyset cursor on (created_at, id) is O(log n) at any depth and stable
        under concurrent writes, which a live feed always has.

        The payload is deliberately absent — see SkriblPost.feed_dict.
        """
        viewer = bp.skribl_current_user_id()

        try:
            limit = int(request.args.get("limit", 20))
        except (TypeError, ValueError):
            return jsonify({"error": "limit must be a number."}), 400
        # Capped: the limit is attacker-controlled, and an uncapped one is a
        # request for the entire table.
        limit = max(1, min(limit, 100))

        # DEFER THE PAYLOAD. feed_dict() already refuses to serialise it — its
        # docstring is explicit that a feed of fifty multi-megabyte payloads is
        # a hundred megabytes of JSON — but the RESPONSE being clean did nothing
        # about the QUERY, which loaded every payload from the database and threw
        # it away. Measured on twelve modest posts: 3,046,610 B read per request,
        # 9.75 ms against 1.04 ms deferred. At the 100-row cap with real posts
        # that is hundreds of megabytes over the database connection, per feed
        # request, to render metadata.
        q = session().query(SkriblPost).options(sa.orm.defer(SkriblPost.payload_json))
        # THE NEWEST VERSION OF EACH, never one before it (creation.replace_post).
        q = q.filter(SkriblPost.replaced_by.is_(None))

        # ONE AUTHOR'S PUBLIC SKRIBLS, FOR EVERYBODY, THE AUTHOR TOO (after
        # v330, a profile's Gallery section: skribl_gallery_section author=).
        # `visibility=public` narrows an author's own listing (below) to what
        # anyone is shown, so a person looking at their own profile sees what
        # their visitors see: not their unlisted posts, nor the face they drew
        # for it (a face is unlisted, never a gallery post). It is the only
        # value it takes, and it can only ever narrow: anything else is a 400.
        only = request.args.get("visibility")
        if only is not None and only != "public":
            return jsonify({"error": "visibility may only be public."}), 400

        author = request.args.get("user_id")
        if author is not None:
            # NO int() COERCION. It used to parse this and 400 on anything
            # non-numeric, which made the endpoint unusable for a host whose
            # user ids are UUIDs, ULIDs or an OAuth subject — the identities
            # docs/INTEGRATION.md invites, since `current_user_id` is
            # documented as returning "your user id". The column is text now,
            # so the filter compares text; a bounded length is all the
            # validation an opaque identifier can honestly get.
            if len(author) > 255:
                return jsonify({"error": "user_id is too long."}), 400
            author = normalise_user_id(author)
            q = q.filter(SkriblPost.user_id == author)
            # AN AUTHOR'S OWN LISTING SHOWS EVERYTHING THEY OWN (EXT-P1-12).
            # This used to be in_(("public", "private")) under a comment
            # reasoning that "unlisted stay out of listings entirely — they are
            # reachable by link, which is what unlisted means". That is true of
            # PUBLIC listings and false of this one. Unlisted is what a post
            # gets when its author does not tick "Show in the public gallery",
            # which is the default and therefore most posts; the signed-in
            # profile is the page that asks "what have I made"; so the
            # authenticated profile hid nearly everything its owner had, and
            # anyone who lost a link had no way back to their own work.
            #
            # It also split the product in two. With no accounts, "Your
            # Skribls" is what this browser posted, unlisted included, because
            # they are yours (see the /library route). The same sentence has to
            # be true when a host signs somebody in, or "yours" means one thing
            # standalone and another thing mounted.
            #
            # Still only ever for the owner: the branch is already gated on a
            # viewer who IS this author, and the else below is unchanged, so
            # nothing unlisted or private reaches anybody else's request.
            #
            # Unless the request asks for the public ones only (`only`, above).
            if only is None and viewer is not None and author == normalise_user_id(viewer):
                q = q.filter(SkriblPost.visibility.in_(
                    ("public", "unlisted", "private")))
            else:
                q = q.filter(SkriblPost.visibility == "public")
        else:
            # MANY PEOPLE'S: public alone, or what the host's gallery source
            # says the listing holds (set_gallery_source), never past what
            # anybody with a link can open.
            q = q.filter(gallery_holds(viewer))

        # SEARCH (v304): a substring of the title or caption, case-folded,
        # bounded, with the person's own % and _ escaped so they are letters.
        # The keyset is unchanged, so a search pages exactly as the listing
        # does; the gallery's box sends it.
        needle = (request.args.get("q") or "").strip()
        if len(needle) > MAX_QUERY_CHARS:
            return jsonify({"error": f"q is longer than {MAX_QUERY_CHARS} characters."}), 400
        if needle:
            pat = "%" + _like_escape(needle) + "%"
            q = q.filter(sa.or_(SkriblPost.title.ilike(pat, escape="\\"),
                                SkriblPost.caption.ilike(pat, escape="\\")))

        # HOT (v304): plays in the last seven days, most first, newest id
        # breaking ties -- computed from skribl_views, never from the
        # running total, so an old post with a big total does not sit on
        # top forever. The default stays New.
        sort = request.args.get("sort", "new")
        if sort not in ("new", "hot"):
            return jsonify({"error": "sort must be new or hot."}), 400
        score = None
        cursor = request.args.get("cursor")
        hot_cursor, as_of = None, None
        if sort == "hot":
            # The moment this pass ranks at: the cursor's, or now on a first
            # page (see _encode_hot_cursor).
            if cursor:
                hot_cursor = _decode_hot_cursor(cursor)
                if hot_cursor is None:
                    return jsonify({"error": "Invalid cursor."}), 400
                as_of = hot_cursor[2]
            if as_of is None:
                as_of = datetime.now(timezone.utc)
            since = as_of - timedelta(days=HOT_DAYS)
            recent = (session().query(SkriblView.post_id.label("pid"),
                                      sa.func.count(SkriblView.id).label("n"))
                      .filter(SkriblView.created_at >= since,
                              SkriblView.created_at <= as_of)
                      .group_by(SkriblView.post_id).subquery())
            q = q.outerjoin(recent, recent.c.pid == SkriblPost.id)
            score = sa.func.coalesce(recent.c.n, 0)

        if cursor and sort == "hot":
            c_score, c_id, _ = hot_cursor
            q = q.filter(sa.or_(score < c_score,
                                sa.and_(score == c_score, SkriblPost.id < c_id)))
        elif cursor:
            parsed = _decode_cursor(cursor)
            if parsed is None:
                return jsonify({"error": "Invalid cursor."}), 400
            c_created, c_id = parsed
            # Strict keyset comparison on the same tuple the sort uses, so a row
            # is never skipped or repeated when timestamps collide.
            q = q.filter(sa.tuple_(SkriblPost.created_at, SkriblPost.id)
                         < sa.tuple_(c_created, c_id))

        # HOST AUTHORIZATION, IN SQL. Everything above filters on the
        # visibility COLUMN. The host's visibility policy — which guards the
        # payload endpoint, the player, the share card and media — was never
        # consulted here, so a post the policy denies still disclosed its
        # existence, title, caption, author and public id through the listing
        # (outside review #3). It has to be part of the QUERY: this feed is
        # keyset-paginated, and dropping rows after the fetch returns short
        # pages and a next_cursor pointing at a row the viewer never saw.
        # A filter that names `author` is told the one author this listing is
        # narrowed to (a profile's), or None for everybody's (the gallery, a
        # search): models.set_feed_filter, "WHICH LISTING IT IS".
        q = apply_feed_filter(q, viewer, author=author)

        if score is not None:
            q = q.add_columns(score.label("hot")).order_by(score.desc(), SkriblPost.id.desc())
        else:
            q = q.order_by(SkriblPost.created_at.desc(), SkriblPost.id.desc())

        # Over-fetch by one to learn whether another page exists, without a
        # second COUNT query over the whole filtered set.
        fetched = q.limit(limit + 1).all()

        # THE POLICY HAS THE LAST WORD (the PRE-331 review's 3). The feed
        # filter above is how a host keeps the listing in step with its
        # visibility policy, in SQL; a host that installed a policy and no
        # matching filter listed the titles, captions, authors and ids of
        # posts the policy refuses. So under a policy every row is asked
        # visible_to too, and a page that loses rows is filled from the rows
        # after them, a window at a time. The cursor is always taken from a
        # row the viewer was shown, never from one they were not: a cursor
        # names its row's time and id. Where filter and policy agree nothing
        # is dropped and this costs one call per row. Bounded: past eight
        # windows of refusals the page ends with what it has, and the log
        # says once what to install.
        if _visibility_policy() is not None:
            def _post(row):
                return row[0] if score is not None else row

            def _after(row):
                if score is not None:
                    return q.filter(sa.or_(score < row[1], sa.and_(
                        score == row[1], SkriblPost.id < row[0].id)))
                return q.filter(sa.tuple_(SkriblPost.created_at, SkriblPost.id)
                                < sa.tuple_(row.created_at, row.id))

            batch, kept, windows = fetched, [], 1
            while True:
                kept += [row for row in batch if _post(row).visible_to(viewer)]
                if len(kept) > limit or len(batch) <= limit or windows >= 8:
                    break
                batch = _after(batch[-1]).limit(limit + 1).all()
                windows += 1
            if windows > 1 or len(kept) < len(fetched):
                ext = current_app.extensions.setdefault("skribl", {})
                if not ext.get("feed_policy_warned"):
                    ext["feed_policy_warned"] = True
                    current_app.logger.warning(
                        "skribl: the listing held posts the visibility policy "
                        "refuses; they were left out and the page filled from "
                        "the rows after them. Install a feed_filter that "
                        "matches the policy (docs/INTEGRATION.md) so this is "
                        "done in the query. Said once.")
            fetched = kept

        has_more = len(fetched) > limit
        fetched = fetched[:limit]
        if score is not None:
            rows = [r[0] for r in fetched]
            scores = [int(r[1] or 0) for r in fetched]
            items = []
            for post, n in zip(rows, scores):
                d = post.feed_dict()
                d["views_recent"] = n
                items.append(d)
            nxt = _encode_hot_cursor(scores[-1], rows[-1].id, as_of) if (rows and has_more) else None
        else:
            rows = fetched
            items = [r.feed_dict() for r in rows]
            nxt = _encode_cursor(rows[-1]) if (rows and has_more) else None

        _attach_authors(items)
        # WHERE EACH ONE WAS POSTED, when the host says (models.set_source_
        # resolver): "From a post" on a page of skribls, linking to it. One
        # call with the page's ids, so one query on the host's side, not one
        # per tile. Absent means made in the app, and the key is left out.
        found = sources_for([item.get("id") for item in items])
        for item in items:
            if item.get("id") in found:
                item["source"] = found[item["id"]]
        resp = jsonify({"items": items, "next_cursor": nxt})
        # NEVER STORED, for two reasons. It is read through visibility (an
        # author's own listing carries their private posts, and a host's
        # feed_filter decides per viewer), so no cache another viewer shares
        # may keep it, as PF-017 said of the payload GET. And the browser kept
        # its OWN copy: a Back to the gallery read this from disk without
        # asking, because a history load prefers a stored response whether or
        # not it is fresh, so a drawing deleted in the Library a moment before
        # was listed again. no-store is the one directive a history load cannot
        # reuse. (verify_gallery, "a drawing taken down".)
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    def _attach_authors(items):
        """Describe each item's author, resolving each DISTINCT user_id once.

        WHY THE LISTING AND NOT JUST THE POST. `GET /api/skribls/<id>` has
        carried `author` since the resolver landed, but the gallery renders
        from the LISTING and never fetches a payload until somebody presses
        play -- so a grid of tiles had a user_id and no way to turn it into a
        name. The owner's ask ("there needs to be a place on the card where it
        says who created the skribl with their avatar") is a listing feature.

        MEMOISED PER REQUEST, and that is not a micro-optimisation. The
        resolver is the HOST'S function (models.set_author_resolver) and a
        host's natural implementation is a SELECT. A page of 50 tiles from one
        author would call it 50 times and issue 50 queries for one row; a feed
        is exactly the shape where that bites. Distinct ids only.

        A post with no author (`user_id` is NULL -- every post made without a
        signed-in host, which is all of them standalone) gets NO `author` key
        at all rather than `{"id": null}`. The client renders the absence as
        nothing, and "nothing" is the honest answer: an anonymous post has no
        name to print. An empty object would have to be told apart from a real
        author with no name, which is a distinction nobody wants to make
        client-side.
        """
        seen = {}
        for item in items:
            uid = item.get("user_id")
            if uid is None:
                continue
            if uid not in seen:
                seen[uid] = author_dict(uid)
            item["author"] = seen[uid]

    @bp.get("/api/skribls/meta")
    def get_skribl_meta():
        """Metadata for ids the caller already holds. No payload, NO PLAY.

        WHY IT EXISTS. The browser's "Your Skribls" list is a local record, and
        rows written before a field existed do not have it — `kind`, `pages` and
        `has_audio` were all added after posts were already being made, so the
        owner's own library showed no pen, no book and no sound note on
        everything they had. The database was backfilled by a migration; this is
        how the BROWSER gets backfilled.

        AND IT MUST NOT BE `GET /api/skribls/<id>`. That endpoint answers with
        the whole payload — megabytes, which is the cost this whole design
        avoids — and it COUNTS A PLAY, because it is the fetch a player makes.
        Reconciling a list of thirty rows through it would have pulled thirty
        payloads and added thirty plays to somebody's own counts, silently. A
        listing is not a play.

        KNOWING THE ID IS THE CAPABILITY, which is the same rule the rest of
        this API follows: `visible_to` already answers True for public AND
        unlisted, because an unlisted post is readable by whoever holds its
        link. Ids that are not visible are simply absent from the answer —
        never 403, which would confirm they exist.

        CAPPED, so it cannot be walked. Ids are 11 characters of URL-safe
        base64; a caller who can guess them does not need this endpoint.
        """
        # CUT BEFORE IT IS SPLIT (the PRE-331 review's performance notes):
        # the whole string was split, then kept to fifty, so a long one made
        # a list as long as its commas. Fifty of the longest ids there can be
        # (core._PUBLIC_ID_RE: 64 characters), each with a comma and a space,
        # is all that is read.
        raw = (request.args.get("ids") or "")[:META_MAX_IDS * 66].strip()
        if not raw:
            return jsonify({"items": []})
        ids = [i for i in (p.strip() for p in raw.split(",")) if i][:META_MAX_IDS]
        ids = [i for i in ids if _valid_public_id(i)]
        if not ids:
            return jsonify({"items": []})
        # feed_dict is metadata only, so the payload is not read (v317, security
        # review: this unauthenticated route loaded up to 50 whole drawings).
        rows = (session().query(SkriblPost)
                .options(sa.orm.defer(SkriblPost.payload_json))
                .filter(SkriblPost.public_id.in_(ids))
                .all())
        viewer = bp.skribl_current_user_id()
        resp = jsonify({"items": [r.feed_dict() for r in rows if r.visible_to(viewer)]})
        # Read through visible_to(), as the listing is, so never kept by a
        # cache another viewer shares (after v326, the server review: a
        # private post's title came back here with no Cache-Control at all).
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.get("/api/skribls/<public_id>")
    def get_skribl(public_id):
        """Fetch one post as JSON."""
        if not _valid_public_id(public_id):
            return jsonify({"error": "Skribl not found."}), 404
        post = session().query(SkriblPost).filter_by(public_id=public_id).first()
        # Was first_or_404(), a flask_sqlalchemy Query extension. Skribl no
        # longer owns a SQLAlchemy instance, so the 404 is raised explicitly.
        # Same status, same body, same behaviour.
        if post is None:
            abort(404)
        # 404, NOT 403: a 403 would confirm the id exists, which is a disclosure
        # in itself. An unauthorised reader gets the same answer as for an id
        # that was never issued.
        if not post.visible_to(bp.skribl_current_user_id()):
            abort(404)
        # AN EMPTIED EARLIER VERSION (creation.replace_post) is the newest's
        # to answer; one kept whole is answered as it is (a draw-back plays
        # the drawing it answered).
        # (TO BE CHANGED, it is the newest's whatever the earlier one keeps: an editor that was
        # handed the old one had its save refused, and would have been handed it again.)
        onward = _onward(post, always=request.args.get("for") in ("wrap", "edit"))
        if onward is not None:
            return onward

        # Shallow-copy so we don't mutate the SQLAlchemy-tracked JSON column
        # (which could otherwise be flushed back to the DB on this GET).
        payload = dict(post.payload_json or {})
        # ...its song in it, wherever that is kept (describing.with_songs).
        payload = with_songs(payload)
        if song_gone(payload):
            # ITS MAKER HAS PUT ANOTHER SONG IN, IN THIS VERY MOMENT (describing.song_gone):
            # the newest is played, and not this one with no sound.
            try:
                session().refresh(post)
            except sa.exc.InvalidRequestError:
                abort(404)      # (or taken it back)
            onward = _onward(post, always=True)
            if onward is not None:
                return onward
            payload = with_songs(dict(post.payload_json or {}))
        # A POST STORED BEFORE v321 still holds what strip_payload removes --
        # a photo's location, a file's name -- so it is removed on the way
        # out instead, with no migration to run and nothing for an operator to
        # remember. A post stored since carries STRIPPED and costs nothing here.
        if not payload.get(STRIPPED):
            payload = strip_payload(payload)
        payload["title"] = post.title
        payload["caption"] = post.caption
        # The share-card thumbnail is served by /s/<id>/card.png, so the player
        # doesn't need it in the envelope — drop it to keep the GET lean.
        # Its small one (/s/<id>/poster?w=s) the same.
        payload.pop("thumbnail", None)
        payload.pop("thumbnailSmall", None)
        # THE COLORS IT IS DRAWN IN (telling.py), for a post from before they
        # were kept: the drawing is in hand here, and never in a feed. Once.
        # (Written last, with the song: storage.learned.)
        late = {} if post.inks is not None else {"inks": inks_of(payload)}
        # ...AND THAT IT IS NOT ON A PHOTO, where it says so and isn't: until Jan 1 the canvas a take began on, which every take keeps, was
        # counted as one (validation._payload_on_photo), and its tile had a blurred copy of its lines at its sides. Put right the same way.
        if post.on_photo and not _payload_on_photo(payload):
            late["on_photo"] = False

        # ITS OWN WORDS, for its maker about to change it (?for=edit; bloobs.py), with the look they are opened again with: the
        # one place a drawing is handed out with them, and to nobody else. (A change that says nothing of them leaves them.)
        if request.args.get("for") == "edit":
            words = bloob_for(public_id, bp.skribl_current_user_id())[1]
            if words and "look" in words:
                payload["bloob"] = words
            # ...and what it shows, for somebody who can't see it, "" for nothing said; twice, so that a change which never touched it is known by it
            # (creation.replace_post).
            payload["told"] = payload["toldWas"] = post.told or ""

        body = {
            "id": post.public_id,
            "title": post.title,
            "caption": post.caption,
            "hasAudio": post.has_audio,
            "createdAt": as_utc(post.created_at).isoformat(),
            # Skribl has no user table. It used to answer "demo-user" for
            # every author in every deployment while returning the real id
            # beside it (outside review #8); a host now supplies whatever it
            # knows through models.set_author_resolver().
            "author": author_dict(post.user_id),
            "skribl": payload
        }
        # Where it was posted, as the listing says it (set_source_resolver).
        src = sources_for([post.public_id]).get(post.public_id)
        if src:
            body["source"] = src
        # WHETHER A CHANGE TO IT CAN BE SAVED HERE (lib/reedit.js asks as the
        # editor opens on it, before anybody draws, so a change that could not
        # be saved is never started): edit_skribl's own rules, with the key
        # the editor holds, sent in a header so no address or log keeps it.
        # Only where it is asked; the answer is this caller's, and the
        # response is never stored (below).
        if request.args.get("for") == "edit" and "X-Skribl-Delete-Token" in request.headers:
            body["changeHere"] = bool(not src and post.replaced_by is None
                                      and _token_matches(request.headers.get("X-Skribl-Delete-Token"),
                                                         post.delete_token_hash))
            if src:
                body["changeWhere"] = "post"
        resp = jsonify(body)
        # Read through visible_to(), so never kept by a cache another viewer
        # shares -- what docs/INTEGRATION.md has always said of every response
        # behind an authorisation check, and what this one did not send
        # (v321 preflight, PF-017).
        resp.headers["Cache-Control"] = "private, no-store"
        # A PLAY, COUNTED (v304). This is the fetch every player makes to
        # play a post -- the in-post player on a tap, the /s/<id> page on
        # load -- so it is where a view is honest. One row per (post, client
        # hash, UTC day), unique, inside a savepoint so a lost race is a
        # duplicate and not a poisoned transaction; the post's running total
        # moves only when a row is new. No address is stored. The host owns
        # the commit, as on every write here; a host that does not commit on
        # GET simply does not count plays.
        # NOT A PLAY: the editor fetching its author's drawing to wrap it again
        # (lib/rewrap.js, ?for=wrap). Only what is fetched to be watched counts.
        # Nor its author fetching it to change it (Edit post, ?for=edit).
        # LAST, NOW THAT THE ANSWER IS MADE (Jan 1). Counting takes the drawing's
        # row (views.py), so it waits for a change being saved that moment, and
        # whoever wants the row next waits for this: with the answer still to be
        # made, for as long as three megabytes take; and what the answer was to be
        # made of could have gone meanwhile.
        if request.args.get("for") not in ("wrap", "edit"):
            count_view(post)
        # AND LAST OF ALL WHAT AN OLDER ONE DOES NOT KNOW OF ITSELF YET (above), and ITS
        # SONG, where songs are kept once and this is from before they were
        # (storage.learned, put_away), now that the answer is made: nothing of it is
        # changed if its maker took the drawing back in the meantime. It goes a tenth
        # of a second later for that, the once.
        if late:
            learned(post, late)
        put_away(post)
        return resp

    @bp.post("/api/skribls/<public_id>/report")
    def report_skribl(public_id):
        """Report a post: one reason from a closed set, into the operator's queue."""
        # REPORT ON EVERY TILE (v304), and what a report IS: a row in a queue
        # an operator reads (`python -m skribl.takedown --reports`), never an
        # action on the post. Nothing here hides anything, so a flood of
        # reports cannot take a drawing down; it can only fill a queue, and
        # the attempts bucket bounds even that.
        #
        # 404 for a malformed id, an unknown id AND a post the reporter may
        # not read -- the same rule as GET, for the same reason: a 403 would
        # confirm the id exists. You can only report what you could see.
        if not _valid_public_id(public_id):
            return jsonify({"error": "Skribl not found."}), 404
        if not _csrf_ok():
            return _csrf_refusal()
        client_ip = _client_ip()
        if _rate_limited(client_ip, "attempts"):
            return jsonify({"error": "Too many requests. Try again later."}), 429
        post = session().query(SkriblPost).filter_by(public_id=public_id).first()
        if post is None or not post.visible_to(bp.skribl_current_user_id()):
            return jsonify({"error": "Skribl not found."}), 404
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify({"error": "Send a JSON object."}), 400
        reason = body.get("reason")
        if reason not in REPORT_REASONS:
            return jsonify({"error": "reason must be one of: "
                                     + ", ".join(REPORT_REASONS) + "."}), 400
        note = body.get("note")
        if note is not None and not isinstance(note, str):
            return jsonify({"error": "note must be text."}), 400
        note = (note or "").strip()[:MAX_REPORT_NOTE_CHARS] or None
        # WHO, without knowing who: the rate limiter's salted hash of the
        # client, the one identity this package already keeps. One reporter,
        # one post, one row -- a second report from the same hash is answered
        # exactly like the first and writes nothing (ix_report_unique backs
        # the read below against a race, inside a savepoint so a lost race
        # cannot poison the host's transaction).
        who = _rate_key(client_ip)
        s = session()
        # On the drawing as it is now (deletion.hold_newest), though it was changed while
        # the page was open, or is being changed this moment: a report that stayed with
        # the old version had an operator take down what nobody was shown any more.
        about = hold_newest(post)
        if about is None:
            return jsonify({"error": "Skribl not found."}), 404
        existing = (s.query(SkriblReport)
                    .filter(SkriblReport.post_id == about,
                            SkriblReport.reporter_hash == who)
                    .first())
        created = False
        if existing is None:
            try:
                with s.begin_nested():
                    s.add(SkriblReport(post_id=about, reason=reason, note=note,
                                       reporter_hash=who, state="open"))
                    s.flush()
                created = True
            except sa.exc.IntegrityError:
                created = False
        # NO COMMIT HERE, as on every other write in this file: the host owns
        # the per-request commit (verify_txcontract.py).
        return jsonify({"status": "received", "new": created}), 202

    # ---- taking one back ---------------------------------------------------
    # REGISTERED UNCONDITIONALLY SINCE v279, and the reasoning changed rather
    # than being abandoned. v278 gated these on `skribl_has_identity` because a
    # DELETE on an unauthenticated API is a button marked "erase any Skribl in
    # this deployment". That is still true of an UNAUTHORISED delete — and the
    # gate's cost was that the standalone product, which is the deployed one,
    # could not revoke anything at all. An audit called that out: the mechanism
    # existed and the product contract did not.
    #
    # What makes the route safe without an identity is not the absence of the
    # route, it is the capability. An anonymous post carries a 256-bit secret
    # minted at creation, returned once, stored only as a hash. No token, no
    # deletion — and `_authorised_post` refuses a NULL-owner post to a merely
    # authenticated caller just as firmly as to an anonymous one. So a stranger
    # with a public id still cannot delete anything; the person who made it can.
    #
    # CSRF: create_blueprint refuses to build a blueprint with current_user_id
    # and no explicit csrf decision. An anonymous deployment has no ambient
    # authority to abuse — the token is a bearer credential in the BODY, not a
    # cookie, so a third-party page cannot cause a deletion it does not already
    # hold the secret for.
    #
    # BE PRECISE ABOUT THE OWNED-POST CASE, because this comment used to wave
    # at it with "an authenticated deployment has already settled it" and that
    # is not what settles it. An owned post is authorised by the session
    # cookie, which is exactly the ambient authority CSRF exists to protect.
    #
    # THE VALIDATOR IS NOW CONSULTED HERE TOO, and until v299 it was not: it
    # ran on POST and nowhere else. What protected these two in the meantime
    # was the request SHAPE — DELETE and PATCH with `Content-Type:
    # application/json` are not simple requests, so a cross-origin caller gets
    # a CORS preflight, and this blueprint sends no Access-Control-Allow-*
    # header anywhere (SKRIBL_EMBED_ORIGINS is CSP frame-ancestors, not CORS).
    # The browser refuses before the real request leaves, and a <form> cannot
    # issue either verb at all.
    #
    # THAT PROTECTION WAS REAL AND IT WAS NOT THE ONE NAMED, which is why it
    # is no longer the only one. It lives outside this file and three ordinary
    # changes remove it without touching a line here: adding CORS headers,
    # accepting the token from a query string or form encoding, or a host
    # mounting the blueprint behind something that reflects Origin. An outside
    # review drove the third case end to end — cookie identity, no CSRF header
    # — and got 200 on PATCH and 204 on DELETE against a post it did not own.
    # The clients already send the header (lib/postedui.js, lib/recoverykey.js),
    # so the fix cost one `if` on each route and nothing on the client.
    #
    # Still only enforced when the host WIRED a validator, exactly as POST does:
    # an unauthenticated deployment has no ambient authority to abuse, and
    # refusing a request from a client that was never given a token would break
    # the standalone app for nothing.

    def _csrf_ok():
        return not bp.skribl_csrf or bp.skribl_csrf[2](request)

    def _csrf_refusal():
        return jsonify({"error": "Request could not be verified. "
                                 "Please reload the page and try again."}), 403

    def _submitted_delete_token():
        """The capability from the body, or None.

        Read with silent=True and type-checked: a DELETE with no body at
        all is the ordinary owned-post case, and a non-object root must not
        reach an index. The same shape mistake that made PATCH answer 500
        in v278.
        """
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return None
        tok = data.get("deleteToken")
        return tok if isinstance(tok, str) and tok else None

    # ---- drafts saved to the author's account (v316; skribl/drafts.py) ----
    # Owner only, every verb: someone else's draft is the same 404 as a
    # missing one. Signed-out is 401, which is the editors' cue to keep drafts
    # in the browser instead. Writes are CSRF-checked exactly as posts are, and
    # nothing here commits: the host owns the transaction.
    def _draft_body():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise DraftRejected("Body must be a JSON object.")
        return data

    def _draft_error(exc):
        body = {"error": exc.message}
        if getattr(exc, "detail", None):
            body["detail"] = exc.detail
        if isinstance(exc, DraftConflict):
            body.update(conflict=True, current=exc.current)
        if isinstance(exc, DraftBusy):
            body["busy"] = True
        return jsonify(body), getattr(exc, "status", 404)

    @bp.get("/api/drafts")
    def list_saved_drafts():
        """The signed-in author's saved drafts: a list, no payloads."""
        try:
            resp = jsonify({"items": list_drafts(bp.skribl_current_user_id()),
                            "limit": _max_drafts()})
        except DraftRejected as exc:
            return _draft_error(exc)
        resp.headers["Cache-Control"] = "private, no-store"   # one person's, as above
        return resp

    @bp.get("/api/drafts/<draft_id>")
    def get_saved_draft(draft_id):
        """Open one of your saved drafts, with its payload."""
        try:
            resp = jsonify(get_draft(bp.skribl_current_user_id(), draft_id))
        except (DraftRejected, DraftNotFound) as exc:
            return _draft_error(exc)
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.post("/api/drafts")
    def create_saved_draft():
        """Save a draft to the signed-in author's account."""
        # Draft writes spend the same attempts budget posts do (v317, security
        # review): each is up to a full payload of validation and a row rewrite.
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        try:
            data = _draft_body()
            out = save_draft(bp.skribl_current_user_id(), data.get("payload"),
                             kind=data.get("kind"), title=data.get("title"),
                             thumbnail=data.get("thumbnail"))
            return jsonify(out), 201
        except (DraftRejected, DraftNotFound) as exc:
            return _draft_error(exc)

    @bp.put("/api/drafts/<draft_id>")
    def update_saved_draft(draft_id):
        """Overwrite one of your saved drafts; 409 with conflict:true if it changed since `baseUpdatedAt`, or busy:true if another write held the database."""
        # Draft writes spend the same attempts budget posts do (v317, security
        # review): each is up to a full payload of validation and a row rewrite.
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        try:
            data = _draft_body()
            return jsonify(save_draft(bp.skribl_current_user_id(), data.get("payload"),
                                      kind=data.get("kind"), title=data.get("title"),
                                      thumbnail=data.get("thumbnail"), public_id=draft_id,
                                      base_updated_at=data.get("baseUpdatedAt")))
        except (DraftRejected, DraftNotFound) as exc:
            return _draft_error(exc)

    @bp.patch("/api/drafts/<draft_id>")
    def rename_saved_draft(draft_id):
        """Give one of your saved drafts a new name, its drawing as it was (drafts.rename_draft)."""
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        try:
            return jsonify(rename_draft(bp.skribl_current_user_id(), draft_id, _draft_body().get("title")))
        except (DraftRejected, DraftNotFound) as exc:
            return _draft_error(exc)

    @bp.post("/api/moving")
    def skribl_moving():
        """Pack what Skribl's own app holds for where Skribl has moved: its drawings' keys and its drafts (moving.pack)."""
        # Only in Skribl's own app at an address the host says Skribl moved
        # from, and only where the host says where the drawings are received
        # (moved.py `bring`); anywhere else there is nothing to pack for.
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        where = app_moving()
        if where is None or not where["bring"]:
            return jsonify({"error": "Skribl has not moved from here."}), 404
        # PACKING STORES WHAT IT PARKS, as a post stores a drawing, so it
        # spends a post's slot too (anybody can say they are Skribl's own app:
        # ?app=1); given back if nothing is packed, as a post's is.
        client_ip = _client_ip()
        post_token = _rate_reserve_post(client_ip)
        if post_token is None:
            return jsonify({"error": "That's a lot of packing for now. Your drawings are still here: "
                                     "try again in a little while."}), 429
        g._skribl_post_reservation = (client_ip, post_token, False)
        body = request.get_json(silent=True)
        body = body if isinstance(body, dict) else {}
        try:
            got = moving_pack(body.get("posts"), body.get("drafts"))
        except MovingRefused as exc:
            return jsonify({"error": str(exc)}), 400
        g._skribl_post_reservation = (client_ip, post_token, True)
        resp = jsonify({"href": where["href"] + where["bring"] + "?bring=" + got["token"],
                        "posts": got["posts"], "drafts": got["drafts"]})
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @bp.delete("/api/drafts/<draft_id>")
    def delete_saved_draft(draft_id):
        """Delete one of your saved drafts."""
        # Draft writes spend the same attempts budget posts do (v317, security
        # review): each is up to a full payload of validation and a row rewrite.
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        try:
            delete_draft(bp.skribl_current_user_id(), draft_id)
            return "", 204
        except (DraftRejected, DraftNotFound) as exc:
            return _draft_error(exc)

    # ---- your papers (Wrap, step 2; skribl/yourpapers.py) ----
    # A draft's rules: the owner only, every verb (anybody else's is the
    # same 404 as a missing one); signed-out is 401, the editors' cue to keep
    # papers on the device; writes CSRF-checked and spending the attempts
    # budget; nothing commits here.
    def _paper_error(exc):
        return jsonify({"error": exc.message}), exc.status

    @bp.get("/api/papers")
    def list_your_papers():
        """The signed-in artist's wrapping papers: id and tile, newest first."""
        try:
            resp = jsonify({"items": list_papers(bp.skribl_current_user_id()), "limit": max_papers()})
        except PaperRejected as exc:
            return _paper_error(exc)
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.get("/api/papers/<paper_id>")
    def get_your_paper(paper_id):
        """One of your papers: its picture and its drawing."""
        try:
            resp = jsonify(get_paper(bp.skribl_current_user_id(), paper_id))
        except (PaperRejected, PaperNotFound) as exc:
            return _paper_error(exc)
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.post("/api/papers")
    def save_your_paper():
        """Keep a paper you drew with your account."""
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Body must be a JSON object."}), 400
        try:
            out = save_paper(bp.skribl_current_user_id(), data.get("picture"),
                             thumbnail=data.get("thumbnail"), drawing=data.get("drawing"))
            return jsonify(out), 201
        except PaperRejected as exc:
            return _paper_error(exc)

    @bp.delete("/api/papers/<paper_id>")
    def delete_your_paper(paper_id):
        """Delete one of your papers."""
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        try:
            delete_paper(bp.skribl_current_user_id(), paper_id)
            return "", 204
        except (PaperRejected, PaperNotFound) as exc:
            return _paper_error(exc)

    @bp.delete("/api/skribls/<public_id>")
    def delete_skribl(public_id):
        """Take a post down — by its author, or with the revocation key issued at post time."""
        # The id shape is checked first so a malformed one cannot reach the
        # query, exactly as GET does.
        if not _valid_public_id(public_id):
            return jsonify({"error": "Skribl not found."}), 404
        if not _csrf_ok():
            return _csrf_refusal()
        # THE ATTEMPTS BUDGET, AS EVERY OTHER WRITE SPENDS IT (the PRE-331
        # review's 7): a take-down is a lookup and a key check, and nothing
        # bounded how many one connection could ask for. After CSRF, so a
        # forged one spends nothing, as on the drafts' routes.
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        try:
            delete_post(public_id,
                        author_id=bp.skribl_current_user_id(),
                        delete_token=_submitted_delete_token())
        except SkriblNotFound as exc:
            # 404 for "no such post" AND for "not yours" — the module
            # raises one exception for both so this route cannot leak the
            # difference even by accident.
            return jsonify({"error": exc.message}), 404
        # NO COMMIT HERE. The first version of this route called
        # session().commit(), and verify_txcontract.py failed it by name —
        # correctly. A commit on the SHARED session commits everything
        # pending on it, so a host with an uncommitted row of its own,
        # mid-request, would have that row made durable by a Skribl
        # deletion. That is the P0 an earlier outside review found and this
        # package was rewritten to stop doing; the fact that deletion is
        # the newest route does not exempt it.
        #
        # The HOST owns the per-request commit — app.py does it in
        # after_request for the standalone deployment, skipping 5xx, with a
        # teardown rollback behind it. delete_post has flushed, so the row
        # is gone as far as this transaction is concerned, and it becomes
        # durable when the host says so.
        #
        # 204: there is nothing left to describe.
        return "", 204

    @bp.patch("/api/skribls/<public_id>")
    def update_skribl_visibility(public_id):
        """Revoke, or re-publish. The only field a post may change."""
        if not _valid_public_id(public_id):
            return jsonify({"error": "Skribl not found."}), 404
        if not _csrf_ok():
            return _csrf_refusal()
        # The attempts budget, as on delete_skribl above (the review's 7).
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        # THE SHAPE IS CHECKED BEFORE ANYTHING IS INDEXED, and the first
        # version of this route did not do that. `"visibility" in body`
        # is true for the JSON array ["visibility"] and for the JSON
        # string "visibility" — membership works on both — and the
        # `body["visibility"]` that followed then raised TypeError, so a
        # malformed-but-valid request came back 500 instead of 400.
        # Reproduced on both roots before this was written.
        #
        # The exact-key test is the other half. The docstring above says
        # visibility is the only field a post may change, and
        # {"visibility": "private", "extra": 1} was accepted with a 200,
        # so the route was looser than its own description. A contract
        # stated in a docstring and not enforced is not a contract.
        body = request.get_json(silent=True)
        # "visibility" is required; "deleteToken" is the optional
        # capability an anonymous author presents instead of ownership.
        # Anything else is refused, so the route stays as narrow as its
        # docstring claims.
        if (not isinstance(body, dict)
                or "visibility" not in body
                or not set(body) <= {"visibility", "deleteToken"}):
            # Deliberately NOT a general-purpose PATCH. Title and caption
            # are part of the posted artefact; visibility is a decision
            # about it, and it is the one the review asked for. Widening
            # this later is a decision, not a default.
            return jsonify({
                "error": "Only 'visibility' can be changed."}), 400
        try:
            new = set_post_visibility(
                public_id, body["visibility"],
                author_id=bp.skribl_current_user_id(),
                delete_token=body.get("deleteToken"))
        except SkriblRefused as exc:
            return jsonify({"error": exc.message}), 400
        except SkriblNotFound as exc:
            return jsonify({"error": exc.message}), 404
        # Flushed, not committed — see the note in delete_skribl above.
        return jsonify({"id": public_id, "visibility": new})

    @bp.put("/api/skribls/<public_id>")
    def edit_skribl(public_id):
        """The Library's Edit: a posted drawing changed, its link kept, only with its own key.

        EDIT (lib/reedit.js; the Edit post mock's fifth answer, the owner's
        "all yes, build it", Dec 9): the author changes a drawing they posted,
        and its link keeps working (creation.replace_post: the drawing's newest
        version has an id of its own, and the old link sends people on to it).

        ONLY WITH ITS OWN KEY, the one an author without an account was given
        and this browser keeps (lib/posted.js), never by being signed in as
        its author. A drawing made with an account is its host's to change,
        because a host's post holding it has to follow it to its new id, and
        only the host can write that (the site's Edit post, social/posts.py
        post_edit). Skribl cannot see a host's posts; it can see a key, and a
        drawing made with an account has none (creation.create_post), so no
        host's drawing is ever changed here. A host that says where its
        drawings were posted (set_source_resolver) has those refused first,
        409, saying where. Wrap it again stays the author's too: it changes a
        drawing in its place, so a post holding it keeps up by itself."""
        if not _valid_public_id(public_id):
            return jsonify({"error": "Skribl not found."}), 404
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("payload"), dict) or not set(body) <= {"payload", "deleteToken"}:
            return jsonify({"error": "Send the drawing, and nothing else."}), 400
        if sources_for([public_id]).get(public_id):
            return jsonify({"error": "This drawing is in a post. Change it from the post.", "where": "post"}), 409
        token = body.get("deleteToken")
        try:
            # author_id None: the key alone authorises (deletion._authorised_post).
            made = replace_post(public_id, body["payload"], author_id=None,
                                delete_token=token if isinstance(token, str) and token else None,
                                media_store=bp.skribl_media_store, bloob=True)
        except SkriblRejected as exc:
            return jsonify({"error": exc.message}), exc.status if 400 <= exc.status < 500 else 400
        except SkriblUnavailable:
            return jsonify({"error": "Couldn't save it just now. Try again in a moment."}), 503
        except SkriblRefused as exc:
            return jsonify({"error": exc.message}), 400
        except SkriblNotFound as exc:
            return jsonify({"error": exc.message}), 404
        # Flushed, not committed: the host's teardown commits, as for a post.
        # (`bloob`: who its words are for, where it has some kept, as a post's answer says it: _as_shown.)
        return jsonify({"id": made.public_id, "was": public_id, **({"bloob": made.bloob} if made.bloob else {}),
                        "url": url_for(".skribl_player", public_id=made.public_id, _external=True)})

    @bp.put("/api/skribls/<public_id>/wrap")
    def wrap_skribl(public_id):
        """Wrap it again (skribl/wrapping.py): the author changes what shows
        before Play, and its pictures (the card, its small one and the sharp
        one). Nothing else about a post changes here, so the body is exactly
        these keys."""
        if not _valid_public_id(public_id):
            return jsonify({"error": "Skribl not found."}), 404
        if not _csrf_ok():
            return _csrf_refusal()
        if _rate_limited(_client_ip(), "attempts"):
            return jsonify({"error": "Too many requests. Try again in a little while."}), 429
        body = request.get_json(silent=True)
        if (not isinstance(body, dict) or "wrap" not in body or "thumbnail" not in body
                or not set(body) <= {"wrap", "thumbnail", "thumbnailSmall", "thumbnailLarge", "paper",
                                     "paperDrawing", "paperTune", "deleteToken"}):
            return jsonify({"error": "Send the wrap and its picture, and nothing else."}), 400
        token = body.get("deleteToken")
        try:
            stored = set_post_wrap(public_id, body["wrap"], body["thumbnail"], body.get("thumbnailSmall"),
                                   large=body.get("thumbnailLarge"),
                                   paper=body.get("paper"), paper_drawing=body.get("paperDrawing"),
                                   paper_tune=body.get("paperTune"),
                                   author_id=bp.skribl_current_user_id(),
                                   delete_token=token if isinstance(token, str) and token else None)
        except SkriblRefused as exc:
            return jsonify({"error": exc.message}), 400
        except SkriblNotFound as exc:
            return jsonify({"error": exc.message}), 404
        # Flushed, not committed — see the note in delete_skribl above.
        return jsonify({"id": public_id, "wrap": stored})
