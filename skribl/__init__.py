"""Skribl as a Flask blueprint.

    from skribl import init_skribl
    init_skribl(app, session=lambda: db.session)

`init_skribl` is the whole integration contract. What the host must supply:

  session          callable returning the host's SQLAlchemy Session. Skribl uses
                   the host's session so a Skribl post and a host feed row commit
                   in ONE transaction. Required.
  url_prefix       where the surfaces mount. None (default) reproduces v131's
                   root-level URLs exactly; "/skribl" is the likely host value.
  static_url_path  URL for Skribl's own static files, DEFAULT "/static/skribl"
                   so v131 asset URLs are byte-identical. A host that wants them
                   under the prefix passes "/static".
  current_user_id  callable returning the signed-in user's id, or None.
                   DEFAULTS TO ANONYMOUS (`lambda: None`). It used to default to
                   `lambda: 1`; once visible_to() started consulting it that made
                   every visitor user 1, so user 1's private posts were readable
                   by everyone. It is both the author stamp on POST and the
                   viewer identity for authorisation, so it must be the truth.
                   Skribl never imports flask_login.

What the host does NOT need to give up: its own CSP (Skribl's is attached to the
blueprint, not the app), its own error handlers, its own template namespace
(everything lives under templates/skribl/), or its own static route.

Tables: `skribl.models.SkriblBase.metadata` covers exactly Skribl's thirteen
tables (posts, rate events, post-media associations, the pictures kept beside
each post, the wrapping paper kept beside a wrapped one, the words on the back of one, idempotency keys, pending-media claims, reports, views, saved
drafts, and the wrapping papers an artist keeps), so the host can migrate them with
its own Alembic setup.
"""
import hashlib
import os
from urllib.parse import urlsplit

from flask import Blueprint, url_for

from . import helppages
from .bloobink import bloob_drawing
from .bloobs import bloob_line, read_bloob, search_bloobs
from .finding import any_accent
from .brand import page_words, set_brand_resolver
from .core import SKRIBL_VERSION
from .creation import (CreatedPost, ReplacedPost, SkriblIdempotencyRace, SkriblRejected,
                       SkriblUnavailable, create_post, replace_post)
from .deletion import (SkriblChanged, SkriblNotFound, SkriblRefused, delete_post,
                       set_post_visibility)
from .describing import describe_posts, list_public_posts, recent_plays, shared_skribls
from .room import give_room_back, room_taken
from .storage import put_songs_away, songs_inside
from .describing import line_of, read_payload
from .drafts import list_drafts, max_drafts, search_drafts
from .drafts import drop_draft
from .drafts import draft_from_post
from .leaving import delete_author
from .describing import author_skribls
from .moderation import close_reports, list_reports
from .models import (NO_SESSION, SkriblBase, bind_session, create_all,
                     session, set_card_url, set_gallery_source, set_signature_resolver, set_visibility_policy, visibility_held)
from .telling import MAX_TOLD, ToldRefused, describe_drawing, heard, heard_as, heard_words, knows, said_inks, told_in
from .posttarget import problem_url, set_post_target, set_problem_url
from .moved import set_moved
from .moving import claim as moving_claim
from .moving import read as moving_read
from .studiolink import set_studio
from .routes import register_routes
from .security import pack_static, register_security
from .views import count_play, purge_views

__all__ = ["create_blueprint", "init_skribl", "SKRIBL_VERSION",
           "SkriblBase", "create_all", "session",
           # RETENTION for the rows Hot is computed from. A maintenance
           # entrypoint like sweep_orphans: the host schedules it and owns the
           # commit. The route that writes a view also calls it
           # opportunistically, so a host that schedules nothing still does
           # not accumulate for ever. See skribl/views.py.
           "purge_views",
           # A PLAY A HOST SERVES, counted as Skribl's own player's fetch is:
           # for a drawing the host composes and plays through the player's
           # `api` seam (Blooby's two-hands Both). See skribl/views.py.
           "count_play",
           # Server-side creation, for a host whose composer is a FORM rather
           # than a browser calling POST /api/skribls. Same validation, same
           # media handling, same transaction as the host's own rows. See
           # skribl/creation.py's header, and docs/INTEGRATION.md.
           "create_post", "CreatedPost", "SkriblRejected",
           "SkriblIdempotencyRace", "SkriblUnavailable",
           # Changing one, by its author: a new version in its place, the
           # version before kept whole where the host names it (a draw-back
           # keeps the drawing it answered). See creation.replace_post and
           # docs/INTEGRATION.md, "Changing a posted drawing".
           "replace_post", "ReplacedPost",
           # Taking one back. A host owns the authorisation, so these are the
           # contract rather than an endpoint — see skribl/deletion.py's header
           # for why an unauthenticated DELETE route would be a mistake, and
           # docs/INTEGRATION.md for wiring them up.
           "delete_post", "set_post_visibility",
           "SkriblNotFound", "SkriblChanged", "SkriblRefused",
           # The visibility states this application's host HOLDS
           # (set_visibility_values' `held`): made by the host's own code
           # alone, never set or left by an author. A host asks before
           # offering what needs one (docs/INTEGRATION.md, "Three smaller
           # seams alongside it").
           "visibility_held",
           # Reading them for a host's own feed: each skribl's size, line and
           # plays by public id, for the person looking (skribl/describing.py,
           # docs/INTEGRATION.md "Putting a Skribl inside your own posts").
           "describe_posts", "read_payload",
           # ...and the words on the back of one, its Bloob, as the person
           # looking may read them (skribl/bloobs.py; docs/INTEGRATION.md,
           # "A drawing's own words").
           "read_bloob",
           # ...and those words as a drawing, every letter a line of the pen's,
           # for a host that draws on them (skribl/bloobink.py;
           # docs/INTEGRATION.md, "Drawing on somebody's words").
           "bloob_drawing",
           # ...and the drawings whose words say something, as a subquery a
           # host joins to its own posts, and the line of them that does: a
           # host's search (skribl/bloobs.py; docs/INTEGRATION.md, "Finding
           # what a Bloob says"). Never one that is just for its maker,
           # except to its maker.
           "search_bloobs", "bloob_line", "any_accent",
           # ...and what a drawing shows, for somebody who can't see it: what a
           # player says of it (`heard`), what a tile is called (`heard_as`;
           # `told_in`, `said_inks` and `knows` are what it is made of), and its maker's
           # few words put on one that is posted (skribl/telling.py;
           # docs/INTEGRATION.md, "What it shows, for somebody who can't see
           # it").
           "heard", "heard_as", "heard_words", "told_in", "said_inks", "knows", "describe_drawing", "ToldRefused", "MAX_TOLD",
           # What its things take of the database, by kind, for a host's page
           # for whoever runs it (skribl/room.py; docs/INTEGRATION.md, "What
           # takes up the room").
           "room_taken",
           # ...and the songs of drawings from before each was kept once, moved
           # where songs are (skribl/storage.py DatabaseStore;
           # docs/INTEGRATION.md, "Songs in your own database, each once").
           "songs_inside", "put_songs_away",
           # ...and the room that leaves, given back to the disk a little at a
           # time (skribl/room.py).
           "give_room_back",
           # ...and the line of a drawing a host builds and serves itself
           # (skribl/describing.py line_of; docs/INTEGRATION.md, "A drawing
           # of several hands").
           "line_of",
           # ...and the newest public ones, by author (skribl/describing.py,
           # docs/INTEGRATION.md "A feed of your own people's drawings").
           "list_public_posts",
           # ...and how many plays each had in the last seven days, as a
           # subquery a host joins to its own posts: the gallery's Hot, for a
           # host's own list (skribl/describing.py, docs/INTEGRATION.md
           # "What is played most, among your own posts").
           "recent_plays",
           # ...and the skribls people shared, public ones (and on a page that
           # is an author's alone, their link-only ones too), as a subquery a
           # host reads beside its own posts: a gallery of everything its
           # people shared, in a post or not, in one order
           # (skribl/describing.py, docs/INTEGRATION.md "Your people's
           # drawings beside your own posts").
           "shared_skribls",
           # The report queue, for a host's own Reports page: read it, and
           # close a drawing's reports once looked at (skribl/moderation.py,
           # docs/INTEGRATION.md "Your own reports page").
           "list_reports", "close_reports",
           # A person's saved drafts, for a page of the host's that is theirs
           # alone: newest first, no payloads; each opens in the editor that
           # made it with ?draft=<id>, as the editors' own Your drafts does
           # (skribl/drafts.py, docs/INTEGRATION.md "A person's drafts on
           # your own page").
           "list_drafts", "search_drafts",
           # ...how many one person may keep, so that page can say how many
           # more fit near the limit (the Studio's "92 of 100 drafts", M4).
           "max_drafts",
           # ...and one of them let go once it has become a post, in the
           # host's own transaction (the Studio's Release, Dec 12).
           "drop_draft",
           # ...and the other way: a drawing its author posted, made a draft
           # of theirs again, in the host's own transaction, so the host can
           # let the post go (Back to your Studio, Dec 20).
           "draft_from_post",
           # EVERYTHING OF ONE AUTHOR'S, for a host whose person deletes their
           # account: every skribl they made, at every visibility, as a
           # subquery for the page that says what goes (author_skribls), and
           # all of it taken away with their drafts and kept papers, in the
           # host's own transaction (delete_author; skribl/leaving.py,
           # docs/INTEGRATION.md "A person who leaves").
           "author_skribls", "delete_author",
           # Speed: do every file's strip-and-compress before the first
           # visitor (gunicorn.conf.py calls it in each worker); and give a
           # host's own scripts and styles the same treatment
           # (security.pack_static, with asset_url for their addresses;
           # docs/INTEGRATION.md).
           "warm_assets", "pack_static", "asset_url",
           # A host's brand on Skribl's own editors, per request: its mark at
           # the top of the Pad and Flip, the label that names it, and a
           # first-open hello of its own (skribl/brand.py, docs/INTEGRATION.md
           # "Your brand on Skribl's editors"). Also init_skribl's
           # brand_resolver=.
           "set_brand_resolver",
           # Where a card of the Gallery opens on a host's page, per request:
           # the drawing's page on the host's site, with __ID__ for its id
           # (skribl/models.py, docs/INTEGRATION.md "Where a Gallery card
           # opens"). Also init_skribl's card_url=.
           "set_card_url",
           # Whose name stands on a drawing that has words, on the page its
           # link opens, in place of the paper's two tabs (skribl/models.py,
           # docs/INTEGRATION.md "Their maker's name, in place of the tabs").
           # Also init_skribl's signature_resolver=.
           "set_signature_resolver",
           # What Skribl's listing of many people's drawings (its Gallery,
           # search, a host's feed) holds at a host's address, in place of
           # public alone, never past what a link opens (skribl/models.py,
           # docs/INTEGRATION.md "What your Gallery holds"). Also
           # init_skribl's gallery_source=.
           "set_gallery_source",
           # Where a host's people post from Skribl's own editor pages, per
           # request: signed out, the Post sheet asks them to sign in; signed
           # in, it offers the host's two ways (skribl/posttarget.py,
           # docs/INTEGRATION.md "Posting from Skribl's own pages"). Also
           # init_skribl's post_target=.
           "set_post_target",
           # Where Report a problem sends, on the Pad's and Flip's sheet and
           # in the menu of Skribl's other pages; without it the sheet copies
           # the details (skribl/posttarget.py, docs/INTEGRATION.md "Report a
           # problem"). Also init_skribl's problem_url=.
           "set_problem_url",
           # Where a person's Studio is, per request, on the Pad's and Flip's
           # own pages (in Skribl's own app too): the ☰'s Library tile goes
           # there (skribl/studiolink.py, docs/INTEGRATION.md "Your Studio on
           # Skribl's menu").
           "set_studio",
           "set_moved",
           # What Skribl's own app at an address it moved from brings along
           # (skribl/moving.py, docs/INTEGRATION.md "Bringing an old app's
           # drawings along"): the host reads a token and claims it for the
           # person signed in at the new address.
           "moving_read",
           "moving_claim"]


_ASSET_CACHE = {}


def asset_url(bp, filename):
    """url_for the blueprint's static file, cache-busted by its CONTENT.

    The cache-bust used to be a hand-typed query string: styles.css?v=124,
    app.js?v=121, audioloop.js?v=102, flip.js?v=131 — four numbers, maintained by
    memory, that nothing checked. verify_version.py explicitly SKIPS them, and
    Playwright starts every run with a cold cache, so a stale bust is invisible
    to the harness by construction. A returning user would silently run old JS
    against a new server.

    This is the same fix already applied to SKRIBL_VERSION, which drifted nine
    releases for the same reason: single-source it, derive it, stop trusting
    anyone to remember. Keyed on (mtime, size) so a rebuilt file re-hashes but a
    served request does not re-read the file every time.

    THE ENDPOINT IS ABSOLUTE (`bp.name + ".static"`), NOT RELATIVE (".static").
    It was relative until the in-post player landed, which was fine while every
    caller was a template Skribl itself rendered — a leading dot resolves
    against `request.blueprint`,
    and that was always this one. The in-post player broke that assumption: its
    macros render inside the HOST's templates, on the host's own views, where
    `request.blueprint` is theirs or None and a dot raises BuildError. Naming the
    blueprint outright resolves identically inside Skribl's own pages and also
    works everywhere else, so this is strictly more general.
    """
    path = os.path.join(bp.static_folder, filename)
    try:
        st = os.stat(path)
        key = (path, st.st_mtime_ns, st.st_size)
    except OSError:
        # Missing file: let url_for produce the URL and let the 404 be visible,
        # rather than masking it with a fabricated bust.
        return url_for(bp.name + ".static", filename=filename)
    cached = _ASSET_CACHE.get(path)
    if cached is None or cached[0] != key:
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()[:8]
        _ASSET_CACHE[path] = (key, digest)
        cached = _ASSET_CACHE[path]
    return url_for(bp.name + ".static", filename=filename, v=cached[1])


def warm_assets(app, tick=None):
    """Strip and compress every Skribl script, style and other compressible
    file now, so the first visitor after the server starts does not wait on it.

    The server strips a busted file's comments and gzips it once per file
    version, then keeps the bytes (security._cache_and_compress). The first
    visitor after each start paid for all of it: the Pad's files took 3 s of a
    worker on the dev box and about 9 s on the live demo, where a warm cache
    answers the same files in 0.1 s. Each worker process has its own caches,
    so each warms its own (gunicorn.conf.py calls this in every worker before
    it takes a request).

    THROUGH THE APP ITSELF, one GET per file by its own test client, at the URL
    a page builds (asset_url) with gzip accepted. Only that makes the keys and
    the bytes certainly the ones a visitor's request will find; a second copy
    of the strip-and-compress logic would drift from it. A host's own request
    hooks run for each GET as they do for any visitor's. AND EVERY BLUEPRINT
    WHOSE FILES ARE PACKED BESIDE THEM (security.pack_static), Skribl's first.

    `tick` is called after each file: gunicorn's worker.notify, so a warm-up
    longer than its worker timeout is not taken for a hung worker. Returns the
    number of files asked for (0 for anything that is not a Flask app with
    Skribl mounted)."""
    import mimetypes
    from .security import _COMPRESSIBLE
    bp = getattr(app, "blueprints", {}).get("skribl")
    if bp is None or not hasattr(app, "test_client"):
        return 0
    names = []
    for each in (bp, *app.extensions.get("skribl", {}).get("packs", ())):
        for root, dirs, files in os.walk(each.static_folder):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for f in sorted(files):
                if f.startswith("."):
                    continue
                if f.endswith((".js", ".css")) or _COMPRESSIBLE.match(mimetypes.guess_type(f)[0] or ""):
                    names.append((each, os.path.relpath(os.path.join(root, f), each.static_folder).replace(os.sep, "/")))
    with app.test_request_context():
        urls = [asset_url(each, n) for each, n in names]
    client = app.test_client()
    for u in urls:
        client.get(u, headers={"Accept-Encoding": "gzip"})
        if tick is not None:
            tick()
    return len(urls)


_BUILD_CACHE = {}


def build_id(bp):
    """A fingerprint of everything a page is built from: the blueprint's static
    files and templates, by CONTENT.

    The Home Screen app is kept alive in the background by iOS, so coming back
    to it shows the page it already had -- a new build reaches it only when the
    app is killed and reopened, which nobody knows to do (WORKING-AGREEMENTS:
    "it doesn't show on my phone" is a stale page until proven otherwise). The
    page carries this id; lib/offline.js asks /build.json for the server's when
    the app comes back to the front, and offers a reload when they differ.

    Content, not process start or SKRIBL_VERSION: a free host restarts the
    process after idling, which must not look like a new build, and the
    version moves only at a seal while merges land between seals. Walking the
    two folders' stats is cheap; files are re-read only when a stat changes."""
    stats = []
    for root in (bp.static_folder, os.path.join(bp.root_path, bp.template_folder)):
        for dirpath, _dirs, files in os.walk(root):
            for name in files:
                path = os.path.join(dirpath, name)
                try:
                    st = os.stat(path)
                except OSError:
                    continue
                stats.append((path, st.st_mtime_ns, st.st_size))
    stats.sort()
    key = tuple(stats)
    cached = _BUILD_CACHE.get(bp.name)
    if cached is None or cached[0] != key:
        h = hashlib.sha256()
        for path, _m, _s in stats:
            h.update(os.path.relpath(path, bp.root_path).encode())
            with open(path, "rb") as fh:
                h.update(hashlib.sha256(fh.read()).digest())
        _BUILD_CACHE[bp.name] = (key, h.hexdigest()[:12])
        cached = _BUILD_CACHE[bp.name]
    return cached[1]


_HAND_CACHE = {}


def _js_num(v):
    """A number as JavaScript writes it into a string (57.0 is "57")."""
    v = float(v)
    return str(int(v)) if v.is_integer() else repr(v)


def hand_words(bp, text):
    """THE WORDS ALREADY WRITTEN (the owner's "calm open": "it has to be subtle
    cuz it happens a lot. And the letters drawing themselves is already
    starting to get annoying. I like the font though."): the empty canvas's
    words drawn whole in the owner's hand, for the editors to put straight into
    the page, so they are there on the first frame with no script to wait for.

    Drawn from lib/handwords.js's own recording (the line between MARK:BEGIN
    and MARK:END, harness/tools/make_handwords.py's), point for point the path
    that module draws when the words are whole, so one recording serves both
    and the module takes over the drawing it finds without a pixel moving.
    Returns {"svg": the drawing, "width": its px} or None for words it has no
    recording of (or a file it cannot read): those keep their typed letters."""
    from markupsafe import Markup, escape
    path = os.path.join(bp.static_folder, "lib", "handwords.js")
    try:
        st = os.stat(path)
    except OSError:
        return None
    cached = _HAND_CACHE.get(path)
    if cached is None or cached[0] != (st.st_mtime_ns, st.st_size):
        import json
        import re
        words, scale = {}, 0.31
        try:
            with open(path, encoding="utf-8") as fh:
                src = fh.read()
            line = src.split("// MARK:BEGIN", 1)[1].split("\n", 2)[1].strip()
            words = json.loads(line[len("var WORDS = "):].rstrip(";"))
            m = re.search(r"var SCALE = ([\d.]+);", src)
            scale = float(m.group(1)) if m else scale
        except (IndexError, ValueError):
            words = {}
        # ...and the words no browser is sent but in the page that says them (the same tool's, `server`).
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handwords.json"), encoding="utf-8") as fh:
                words = {**json.load(fh), **words}
        except (OSError, ValueError):
            pass
        drawn = {}
        for said, mark in words.items():
            d = []
            for s in mark["strokes"]:
                d.append(f"M{_js_num(s[0])} {_js_num(s[1])}")
                if len(s) == 3:
                    d.append(f"L{_js_num(s[0])} {_js_num(s[1])}")    # a stroke of one point is a dot
                    continue
                for j in range(3, len(s), 3):
                    d.append(f"L{_js_num(s[j])} {_js_num(s[j + 1])}")
            w, h = mark["box"]
            svg = (f'<svg class="canvas-empty-hand" viewBox="0 0 {_js_num(w)} {_js_num(h)}" aria-hidden="true" focusable="false">'
                   f'<path fill="none" stroke="currentColor" stroke-width="{_js_num(mark["size"])}" stroke-linecap="round" '
                   f'stroke-linejoin="round" d="{"".join(d)}"/></svg><span class="vis-hidden">{escape(said)}</span>')
            drawn[said] = {"svg": Markup(svg), "width": round(w * scale)}
        cached = ((st.st_mtime_ns, st.st_size), drawn)
        _HAND_CACHE[path] = cached
    return cached[1].get(text)


def create_blueprint(session=None, url_prefix=None,
                     static_url_path="/static/skribl", current_user_id=None,
                     csrf=None, media_store=None, index_route=False,
                     player_target="_blank", public_media_cache=False,
                     home_url=None, home_label=None):
    """Build the Skribl blueprint. See the module docstring for the contract.

    `session` is REQUIRED. It defaulted to None, which made the documented
    contract unenforced: models.session() falls back to the process-wide
    binding when an app has none of its own, so a second application
    initialised without one could reach whichever database the last app to
    pass a session had bound. That is the cross-application coupling the
    per-app extension storage exists to prevent, reached through the door left
    open for it. A missing session now fails at startup rather than surfacing
    later as a query against somebody else's data.

    Construction without one, for tests that never touch the database, is
    explicit: pass `session=False`.

    `index_route` defaults to FALSE, and that default is the drop-in contract.
    The blueprint used to register `GET /` unconditionally — a second copy of
    the Pad editor, there so the standalone demo had a landing page. Mounted
    into a host application without a url_prefix, that route SILENTLY REPLACED
    the host's own homepage: Flask resolves duplicate rules by registration
    order, and the blueprint is registered first. A host lost its front page by
    installing a drawing widget, with no error to explain it.

    The demo asks for it explicitly (see app.py). A host that genuinely wants
    Skribl at its root passes `index_route=True` and means it.

    `player_target` decides where "watch it" goes after posting, and defaults to
    `_blank` for the same reason `index_route` defaults to False. Pad's watch
    button did `location.href = url`, which inside a host application navigates
    the HOST'S top-level document away from whatever page Skribl was embedded
    in — a drawing widget unilaterally deciding the surrounding app should stop
    being on screen. Flip's equivalent was already an anchor with
    `target="_blank"`, as is the posted-list link in `lib/postedui.js`, so two
    of the three paths opened a tab and one did not. That was drift, not a
    decision: the difference is that one is a <button> and the others are <a>.

    `_blank` is now the default for all three. A host that routes the player
    itself — an SPA that renders `/s/<id>` inside its own shell, say — passes
    `player_target="_self"` and takes over. No other value is accepted, because
    a named target would let one embed steal another's tab.

    That last paragraph was written when it was true of two paths out of three.
    The posted-list link HARDCODED `target="_blank"` until v281 — the right
    default by accident, and deaf to a host that asked for `_self` — because it
    is built in JavaScript while the other two are server-rendered, which is
    the same seam the drift above came through. `verify_delivery.py` covered
    the two that were correct; `verify_posted.py` covers this one now, by
    setting the global to `_self` and reading the rendered anchor, because with
    the default configured a hardcoded `_blank` and a correct read look
    identical.

    `home_url` is the site Skribl lives in, and `home_label` what to call it
    ("skribls.net"): once a drawing has posted, the sheet offers "Back to
    skribls.net", and the link page a way back (the owner: "if this sits in a
    social media site, how do you get back to the timeline?"). Unset, there is
    no such button, which is right for standalone Skribl: it has no home but
    itself. The address is the host's own, given once here, never read from a
    request, so no link can send a person somewhere the host did not name. An
    https:// address or a path on this site; the label defaults to an
    address's host name.
    """
    home = _home_link(home_url, home_label)
    if player_target not in ("_blank", "_self"):
        raise ValueError(
            "player_target must be '_blank' (open the player in a new tab, the "
            "default) or '_self' (navigate in place, for a host that routes the "
            f"player itself). Got {player_target!r}.")
    _declared_no_session = session is False
    if session is False:
        session = None          # deliberate, not forgotten
    elif session is None:
        raise ValueError(
            "skribl needs a database session: pass session=lambda: db.session "
            "to init_skribl()/create_blueprint(). For a test blueprint that "
            "never queries, pass session=False to say so explicitly.")
    if session is not None:
        # Process-global default: last-writer-wins, kept for no-app-context
        # callers (maintenance scripts, the harness's direct calls).
        bind_session(session)

    bp = Blueprint(
        "skribl", __name__,
        template_folder="templates",
        static_folder="static",
        static_url_path=static_url_path,
        url_prefix=url_prefix,
    )
    # Defaults to ANONYMOUS, not to user 1.
    #
    # It used to default to `lambda: 1`, a stand-in for v131's hardcoded
    # user_id=1 on POST. That was fine as an author stamp and catastrophic as a
    # viewer identity: once `visible_to()` started consulting it, EVERY visitor
    # to the standalone app was user 1, so every private post owned by user 1 was
    # readable by everyone — and anyone could request user 1's feed. "Private"
    # was enforced correctly against an identity that was a lie.
    #
    # None means "nobody is signed in", which is the truth for an unauthenticated
    # deployment, and it is what the authorization rule is written against.
    bp.skribl_current_user_id = current_user_id or (lambda: None)
    # THE FLAG THAT USED TO GATE DELETE AND PATCH IS GONE, and so is the claim
    # that it still does. It read: "it is what register_routes() uses to decide
    # whether DELETE and PATCH exist at all" — while the note beside those very
    # routes says REGISTERED UNCONDITIONALLY SINCE v279 and explains why. Two
    # comments in one tree describing opposite mechanisms; this was the false
    # one, and nothing anywhere read the flag it described.
    #
    # What makes those routes safe without an identity is the capability, not
    # the absence of the route: an anonymous post carries a 256-bit secret
    # returned once and stored only as a hash. routes.py holds that reasoning,
    # once, where the routes are.
    # csrf is a THREE-element tuple: (prepare, issue, validate).
    #
    #   prepare()            called in before_request. Resolves the token and
    #                        puts it on `g` so the TEMPLATE can render it. It
    #                        must happen here: a token established in
    #                        after_request arrives after the template has already
    #                        rendered, so the page ships an empty token and every
    #                        post is then refused.
    #   issue(response)      called in after_request. Sets the cookie. Returns
    #                        the response.
    #   validate(request)    -> bool. Called before any mutating handler.
    #
    # It began life as a two-element (issue, validate) pair and grew `prepare`
    # when the ordering bug above was found; the docs kept saying "pair", so a
    # host following them would have hit an IndexError. Use
    # skribl.security.double_submit_csrf(), which returns the triple.
    #
    # None keeps v131 behaviour exactly: no token issued, no check performed,
    # which is right for an UNAUTHENTICATED deployment and wrong the moment one
    # authenticates.
    # csrf=False is the EXPLICIT "not applicable" — a bearer-token host with no
    # cookie to ride. It is not a validator, so it stores as None; what it does
    # is record that the integrator decided, which is the difference between a
    # considered choice and an omission.
    _csrf_declined = (csrf is False)
    if _csrf_declined:
        csrf = None
    bp.skribl_csrf = csrf
    # Skribl's own double-submit triple signs its token for the signed-in user
    # (security.double_submit_csrf, v317), so a token planted or lifted from
    # another session is refused. A host's own validator is left alone.
    _binder = getattr(csrf[0], "_skribl_bind", None) if csrf else None
    if _binder is not None and current_user_id is not None:
        _binder(current_user_id)
    if current_user_id is not None and csrf is None and not _csrf_declined:
        # FAIL CLOSED (outside review #4). This used to be a warning, on the
        # reasoning that a bearer-token host does not need CSRF and should not
        # be refused. That reasoning is right and the mechanism was wrong: a
        # log line is easy to miss, the failure mode is "any page on the
        # internet can post as your logged-in user", and the safe state was the
        # one you got by NOT noticing. A host that genuinely does not need it
        # says so once, in code, with csrf=False.
        raise RuntimeError(
            "skribl: current_user_id is configured but csrf is not. If your "
            "authentication uses cookies, any third-party page can post as the "
            "logged-in user. Pass csrf=skribl.security.double_submit_csrf(...) "
            "to create_blueprint()/init_skribl(), or csrf=False to declare that "
            "your authentication is not cookie-based (see DECISIONS.md #2).")
    # Where media lives. Defaults to inline, i.e. exactly v131: the data URL
    # stays in payload_json. A storage change to a system holding real posts is
    # opted into, never inherited by upgrading.
    from .storage import InlineStore
    # F1 (v200 follow-up review): record_once installs this blueprint's own
    # session choice into the registering app the moment register_blueprint()
    # runs, making direct registration genuinely equivalent to init_skribl():
    # every registered app is app-local; the module global serves only code
    # running outside any application. F6 (v201 review): session=False records
    # the NO_SESSION sentinel, so a query on a declared-database-less
    # blueprint raises app-locally instead of falling through to whichever
    # other app bound the module global last — fail closed, as declared.
    _recorded = NO_SESSION if _declared_no_session else session
    bp.record_once(lambda state: state.app.extensions
                   .setdefault("skribl", {}).setdefault("session", _recorded))
    bp.skribl_media_store = media_store or InlineStore()
    # Cache opt-in for authorisation-dependent responses (/media/<key>, the
    # share card). Default OFF: visibility is REVOCABLE — a post can go from
    # public to private — and a shared cache never re-runs visible_to(). So
    # `Cache-Control: public` on anything whose readability depends on a
    # visibility check is a decision only a deployment can make, by declaring
    # that it accepts serving formerly-public bytes from caches until they
    # expire. The standalone app wires this to SKRIBL_PUBLIC_MEDIA_CACHE.
    bp.skribl_public_media_cache = bool(public_media_cache)
    # Registered on the blueprint's Jinja environment, which is what Skribl's
    # OWN pages read. The BuildError this used to warn about — an app-wide
    # helper calling url_for(".static") from outside the blueprint — is gone:
    # asset_url() names the blueprint outright now. init_skribl() therefore also
    # adds skribl_asset as an app-wide global so the in-post player's macros
    # work in a host's template; this context processor still wins here, so
    # these pages are unchanged.
    # The same helper, reachable from a ROUTE (the manifest's icon URLs): routes
    # cannot import this module, which imports them.
    bp.skribl_asset_url = lambda filename: asset_url(bp, filename)
    bp.skribl_build_id = lambda: build_id(bp)

    @bp.context_processor
    def _expose_asset_helper():
        # skribl_limits so the editors' maxlength attributes render from the
        # same constants the API enforces and the columns hold, rather than
        # being typed into the HTML and drifting (they had, to 60/280 against
        # an 80/300 column — outside review, low severity).
        from .core import MAX_CAPTION_CHARS, MAX_TITLE_CHARS, THEME_GROUND
        from .telling import MAX_TOLD
        from .wrapping import READY_PAPERS
        return {"skribl_asset": lambda filename: asset_url(bp, filename),
                "skribl_problem_url": problem_url,
                # The ready-made wrapping papers, name: words, in the shelf's
                # order (the Post sheet's tiles; wrapping.py).
                "skribl_papers": READY_PAPERS,
                # The page's build, for lib/offline.js's "new version" check.
                "skribl_build": build_id(bp),
                # What its service worker stands behind (routes.py), a space
                # between each.
                "skribl_worker_scopes": lambda: " ".join(bp.skribl_worker_scopes()),
                "skribl_limits": {"title": MAX_TITLE_CHARS,
                                  "caption": MAX_CAPTION_CHARS,
                                  "told": MAX_TOLD},
                # The two grounds _skribl_app_identity.html stamps on its
                # theme-color meta (SK-AUD-013).
                "skribl_theme_ground": THEME_GROUND,
                # WHETHER A HOST LETS SHARED CACHES KEEP PUBLIC MEDIA (opt-in,
                # off by default; routes.py's 300-second window). A delete is
                # then not instant everywhere, and the confirmation says so
                # (owner's pick; SK-AUD-011).
                "skribl_shared_cache": bool(bp.skribl_public_media_cache),
                # WHETHER ANYBODY IS SIGNED IN, so copy can stop describing the
                # wrong ownership model (EXT-P1-13). The help drawer explained
                # that Your Skribls is what this browser posted and that Delete
                # works because this browser holds the key -- true standalone,
                # false the moment a host signs somebody in, where the posts
                # are the ACCOUNT'S and survive clearing site data. A boolean,
                # not the id: templates only ever need to pick which sentence
                # is true, and putting a user id into every rendered page is a
                # disclosure nothing here asks for.
                "skribl_signed_in": bp.skribl_current_user_id() is not None,
                # The empty canvas's words, already written in the owner's
                # hand (hand_words above; lib/handwords.js takes them over).
                "skribl_hand_words": lambda text: hand_words(bp, text),
                # The words a page says for the app and for what you make:
                # Skribl's, or where a host's brand names the app, the host's
                # name and "drawing" ("flip" in Flip). brand.py page_words.
                "skribl_words": page_words,
                # Where the page asks for How it works' pages (helppages.py).
                "skribl_help_pages": lambda which, brand, studio: helppages.address(bp, which, brand, studio)}
    register_routes(bp, index_route=index_route)
    helppages.register(bp)
    register_security(bp, SKRIBL_VERSION, player_target=player_target, home=home)
    return bp


def _home_link(url, label):
    """create_blueprint's home_url and home_label as the pages read them,
    {"url", "label"}, or None. Refused at startup rather than at the button:
    anything but an http(s) address or a path on this site, an address with a
    space or a backslash in it (a browser reads "/\\x" as "//x"), or a path
    with nothing to call it."""
    if url is None:
        if label is not None:
            raise ValueError("home_label names the home_url; pass both, or neither.")
        return None
    u = str(url).strip()
    parts = urlsplit(u)
    absolute = parts.scheme in ("http", "https") and bool(parts.netloc)
    local = not parts.scheme and not parts.netloc and u.startswith("/") and not u.startswith("//")
    if not (absolute or local) or any(c in u for c in " \\\t\r\n"):
        raise ValueError(
            "home_url must be an http(s) address or a path on this site starting "
            f"with '/'. Got {url!r}.")
    name = str(label).strip() if label is not None else (parts.hostname or "")
    if label is None and name.startswith("www."):
        name = name[4:]
    if not name or len(name) > 40:
        raise ValueError(
            "home_label is what the button calls home, 1 to 40 characters; a "
            f"home_url that is a path needs one. Got {label!r}.")
    return {"url": u, "label": name}


def init_skribl(app, **kwargs):
    """Build the blueprint and register it on `app`. Returns the blueprint."""
    # App-local visibility policy (see models.set_visibility_policy): popped
    # here because create_blueprint has no app to hang it on.
    _policy = kwargs.pop("visibility_policy", None)
    # The v224 seams, all app-local for the same reason the policy is: a
    # process mounting two Skribl apps must not have one host's feed rules,
    # visibility states or author names decide the other host's posts.
    _feed = kwargs.pop("feed_filter", None)
    _vis_values = kwargs.pop("visibility_values", None)
    _author = kwargs.pop("author_resolver", None)
    _source = kwargs.pop("source_resolver", None)
    # A host's brand on the editors, per request (skribl/brand.py): app-local
    # for the same reason, so one host's address never wears another's mark.
    _brand = kwargs.pop("brand_resolver", None)
    # Where a card of the Gallery opens, per request (models.set_card_url):
    # app-local too, so one host's pages never open another's.
    _cards = kwargs.pop("card_url", None)
    # Whose name stands on a drawing that has words, on its own link page
    # (models.set_signature_resolver): app-local, as the authors' names are.
    _signed = kwargs.pop("signature_resolver", None)
    # What the listing of many people's drawings holds, per request
    # (models.set_gallery_source): app-local, so one host's Gallery never
    # decides another's.
    _gallery = kwargs.pop("gallery_source", None)
    # Where a host's people post from Skribl's own editor pages, per request
    # (posttarget.set_post_target): app-local, as a brand is.
    _post_target = kwargs.pop("post_target", None)
    # Where a problem somebody tells of is sent (posttarget.set_problem_url).
    _problem_url = kwargs.pop("problem_url", None)
    bp = create_blueprint(**kwargs)
    # THE FIRST NAME SKRIBL PUTS IN THE HOST'S JINJA ENVIRONMENT, and it is here
    # because the in-post player needs it. _skribl_inline_player.html's macros
    # render inside the HOST's post template, on the host's own view, where the
    # blueprint context processor below (which is what supplies skribl_asset to
    # Skribl's own pages) does not run at all. Without this the macros cannot
    # build a cache-busted URL for inlineplayer.js and the embed does not work.
    #
    # The objection recorded on that context processor — that an app-wide
    # helper builds a RELATIVE endpoint from outside the blueprint and raises
    # BuildError — was answered by making asset_url() name the blueprint
    # outright (see its docstring). What is left is namespace: `skribl_`-
    # prefixed globals (this one and the three below), each added rather than
    # overwritten, so a host that already defines a name keeps theirs and
    # simply cannot use the macros until they rename. Inside Skribl's own
    # templates the context processor still wins, so nothing about those pages
    # changes.
    if "skribl_asset" not in app.jinja_env.globals:
        app.add_template_global(lambda filename: asset_url(bp, filename),
                                "skribl_asset")
    # AND THREE MORE, FOR THE GALLERY SECTION (after v330, the owner's B: a
    # host's Skribls page holds Skribl's own Gallery, _skribl_gallery_section
    # .html). Its report sheet needs the reasons the API accepts and a CSRF
    # token, its cards where they open, and a host's page gets none of these
    # from Skribl's context processors. Added the same way, never overwriting
    # a host's own name.
    #   skribl_csrf()   the page's token (security.page_csrf_token); on a
    #                   host's page the hook below sets the cookie it pairs with.
    #   skribl_report   the report's closed set of reasons and the note's limit.
    if "skribl_csrf" not in app.jinja_env.globals:
        from .security import issue_page_csrf, page_csrf_token
        app.add_template_global(lambda: page_csrf_token(bp), "skribl_csrf")
        app.after_request(lambda response: issue_page_csrf(bp, response))
    if "skribl_report" not in app.jinja_env.globals:
        from .core import MAX_REPORT_NOTE_CHARS, REPORT_REASONS
        app.add_template_global({"reasons": REPORT_REASONS,
                                 "note_max": MAX_REPORT_NOTE_CHARS},
                                "skribl_report")
    #   skribl_card_url()  where this page's cards open: the host's address
    #                      for a card (set_card_url, asked per request), or
    #                      None for Skribl's own Gallery as it was.
    if "skribl_card_url" not in app.jinja_env.globals:
        from .models import page_card_url
        app.add_template_global(page_card_url, "skribl_card_url")
    if _policy is not None:
        from .models import set_visibility_policy
        set_visibility_policy(_policy, app=app)
    if _feed is not None:
        from .models import set_feed_filter
        set_feed_filter(_feed, app=app)
    if _vis_values is not None:
        from .models import set_visibility_values
        set_visibility_values(_vis_values, app=app)
    if _author is not None:
        from .models import set_author_resolver
        set_author_resolver(_author, app=app)
    if _source is not None:
        from .models import set_source_resolver
        set_source_resolver(_source, app=app)
    if _brand is not None:
        set_brand_resolver(_brand, app=app)
    if _cards is not None:
        set_card_url(_cards, app=app)
    if _signed is not None:
        set_signature_resolver(_signed, app=app)
    if _gallery is not None:
        set_gallery_source(_gallery, app=app)
    if _post_target is not None:
        set_post_target(_post_target, app=app)
    if _problem_url is not None:
        set_problem_url(_problem_url, app=app)
    # Store the session factory PER APPLICATION. A module-level global meant the
    # most recently initialised app won for the whole process; see
    # skribl.models.session().
    _sess = kwargs.get("session")
    app.extensions.setdefault("skribl", {})["session"] = (
        NO_SESSION if _sess is False else _sess)
    app.register_blueprint(bp)
    # Make the foreign key this package declares actually apply on SQLite, which
    # ignores ON DELETE CASCADE unless the pragma is set per connection. Done
    # HERE rather than at import time so a process that merely imports skribl
    # without mounting it does not have its host's behaviour changed underneath
    # it, and AFTER the session is registered so the pragma can be attached to
    # the engine Skribl was actually given rather than to every engine in the
    # process. Idempotent, inert on PostgreSQL, opt-out with
    # SKRIBL_SQLITE_FOREIGN_KEYS=0 — see skribl.models for the scope note.
    from .models import enable_sqlite_foreign_keys
    enable_sqlite_foreign_keys(app)
    return bp
