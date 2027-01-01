"""The Skribl site, beside Skribl in the same app (docs/SOCIAL-SITE.md).

THREE LAYERS. Skribl owns everything about a drawing: Pad, Flip, the players,
the Gallery, the posting API. The site owns everything about people: in time,
accounts, profiles, follows, feeds, safety. Hosts mount Skribl. The site is a
host of Skribl like any other, and this package is the site.

PHASE 1, PIECE 1: THE FRAME, READ-ONLY. The Sketchbook look the owner said
"all yes" to (Nov 10), the bar along the bottom of a phone and the rail down
the left of a desk, and three things to do there:

    /                   Home. For now the first visit, for everyone: Blooby
                        draws his card, "Drawings that draw themselves", Make a
                        skribl and Look around, and under it the Gallery of
                        everyone's six newest (since Nov 14, gallery.py; the
                        newest public skribls, Skribl's own section, until
                        then).
    /explore            Explore, the Gallery of everyone (since the map's step
                        3, gallery.py): the site's own posts as their
                        drawings, Following | Everyone, New and Hot, a search.
    Make                a small sheet with two doors, Draw into Skribl's Pad
                        and Flip into Skribl's Flip, from the bar, the rail or
                        Home's button. It is not a page. Signed in (since
                        Nov 14, part two of the map), Make is THE COMPOSER on
                        every page, the sheet a post is made in (compose.py).

PHASE 1, PIECE 2: SIGN-IN, invite-only, with passkeys (accounts.py; the
owner's "all yes", Nov 10). Given the host's database session, the site has
accounts: /join#<code>, /signin, /you, /invites (admins), /recover#<code>,
the bar's You (Sign in until then), and its own tables, social_..., built by
a migration chain of their own (social/migrations, social/alembic.ini, its
stamp in social_alembic_version), so Skribl's chain stays Skribl's alone.
Without a session it is the frame alone, as in piece 1.

PHASE 1, PIECE 3: PROFILES WITH DRAWN FACES (profiles.py). /@<handle> is a
person's profile: their face, a skribl they drew of themselves in the Pad's
face mode, drawing itself once (Skribl's face player), their name, handle and
bio, and their tabs since the map's step 4: Posts · Gallery, and on your own
page Likes · Drafts, yours alone (profiles.py). You is your
own profile, with Edit profile, Draw your face (Redraw my face) and the gear
to the account page (/you, Settings). A face is a skribl the site posts,
unlisted, through Skribl's create_post in the same transaction as the row
that names it; a new one replaces it, and the old one goes through
delete_post.

PHASE 2, COMMENTS (comments.py; the comments mock, the owner's "all yes on
both", Nov 12). A post's own page holds its comments, newest first, each with
its answers one level under it; the box on top for somebody who may comment;
Home's card says how many. So does a drawing's own page (/b/<id>), since the
owner's yes the same day: whatever is opened has them. Deleting a post, a
drawing or an account takes its comments, in code.

PHASE 2, NOTIFICATIONS (activity.py; the notifications mock, the owner's
"all yes", Nov 12). /activity is who said something on your posts and who
answered you, worked out from the comments; a bell at the top right of a
phone's Home and Explore and Activity in a desk's rail take you there, each
with a dot when something is new since you last looked.

PHASE 2, LIKES (likes.py; the likes mock, the owner's "I like d.", Nov 13). A
heart on Home's cards and on a post's or a drawing's own page: everyone sees
how many (nothing at zero), the heart is full only for whoever liked it, and
who liked it is the maker's alone ("Liked by…"). Each like keeps where the
drawing was when it was tapped, through Skribl's playhead seam. Likes wait in
Activity; they never light the bell's dot.

PHASE 2, FOLLOWS (follows.py; the follow mock, the owner's "Yes to all", B,
Nov 13). Follow on a person's page, Following once tapped; every profile
says how many ("3 followers · 2 following", or "New here"; the map's step
5), and who follows you and whom you follow is yours alone (your own page's
counts open the lists). Home's
pill, Following | Everyone: the people you follow and you, newest first,
then everyone's, so Home never runs out. Follows wait in Activity; they
never light the bell's dot.

PHASE 2, MUTES (mutes.py; the mute mock, the owner's "Yes to all", C, Nov
13). "Mute @theo" in the ⋯ on their page and on their posts: nothing asked
first, a toast with Undo. What comes to you goes quiet (their posts leave
Home and the Gallery, their comments fold to a line with Show,
they leave Activity); what you go to stays (their page, which says "You
muted Theo · Unmute" to you alone, and their posts). Nobody is told, no
number changes, and a mute never touches a follow. Settings lists them.

BOOKMARKS (bookmarks.py; the map, part two, item 2: the bookmarks mock, the
owner's "All yes", Nov 14). "Bookmark" at the top of a post's or a drawing's
⋯, "Remove bookmark" once kept, the site's toast with Undo; your own page's
Bookmarks tab keeps them, newest first. Yours alone: nobody is told, and
there is no count anywhere.

REPOSTS AND QUOTE POSTS (reposts.py; the map, part two, item 3: the reposts
mock, the owner's "All yes", Nov 14). The row under a post: comment · repost
· heart · ⋯ (no Open ›: a tap on a card opens it), Share in the ⋯; a tap on the repost raises a small
sheet, Repost (Undo repost once yours) and Quote. A repost shows the
original's own card with "Mira Lopez reposted" at its top, on Home's
Following and the reposter's Posts tab: one drawing, one conversation. A
quote is a post with the original small inside it, from the composer. The
original's author is told in Activity; neither lights the bell's dot.

MENTIONS (mentions.py; the map, part two, item 4: the mentions mock, the
owner's "All yes", Nov 15). An @handle in a post's or a comment's words that
is somebody is a link to their page, in the small violet ink; typing an @ in
the composer or a comment's box shows a list of people under the line, the
people you follow first. The person mentioned is told in Activity ("Rook
mentioned you"), and it lights the bell's dot, as a comment does.

ONE SKRIBL, SHARED, PEOPLE TOO. The host hands Skribl the site's signed-in
person as its current user (current_user_id() below) and names them with
describe_author(), so a drawing made in the Pad while signed in is theirs.
The demo's app.py composes both with its own stand-in identity.

ONE SKRIBL, SHARED. init_social() plugs the site into the app Skribl is
already mounted on, so a drawing made in its Pad is a skribl on the site. It is
not a second Skribl beside the first (the stand-in at /host is that, on
purpose, as skribls.net would be).

IT REACHES SKRIBL ONLY THROUGH THE SEAMS ANY HOST USES (docs/INTEGRATION.md):
the in-post player's macros, the Gallery section's macros, the face player's
macros, Skribl's signature, the skribl_asset() global init_skribl adds, url_for
of Skribl's pages (the Pad's with its documented compose flags, and the
editors' with ?draft=<id>), and from the package only documented names:
create_post and delete_post with their exceptions (piece 3, a face), and
since, describe_posts, recent_plays and list_drafts (and list_public_posts until Nov
20, for More from). Skribl never imports it. Anything the site needs
from Skribl, every host gets (docs/SOCIAL-SITE.md, section 1). verify_social
section 8 reads both directions, and the Skribl templates and files the site
names.

    import skribl, social
    skribl.init_skribl(app, session=lambda: db.session, ...)
    social.init_social(app, session=lambda: db.session)   # after it; at the top

The demo's app.py does exactly this (SKRIBL_SOCIAL=0 leaves the site out).
"""
import functools
import hashlib
import importlib.util
import os
import secrets

from flask import (Blueprint, abort, current_app, g, has_app_context, has_request_context,
                   jsonify, redirect, render_template, request, url_for)
from werkzeug.exceptions import MethodNotAllowed

from . import addresses
from .brand import current as brand_now, flows_ui
from .models import PERSON_PREFIX, attach_to_metadata

__all__ = ["init_social", "current_user_id", "describe_author", "signed_link", "hidden_authors", "muted_authors",
           "letter_readable", "LETTER", "attach_to_metadata", "PERSON_PREFIX", "ready"]

@functools.lru_cache(maxsize=None)
def _chain():
    """The site's own migration chain (social/migrations), read once a
    process: (its head, every revision it knows). A cache, not a list filled
    in place: gunicorn's eight threads can ask at once, and a list filled by
    each first ask held the chain twice over and said it could not be read
    until the worker restarted (verify_health, eight first asks at once)."""
    from alembic.config import Config
    from alembic.script import ScriptDirectory
    script = ScriptDirectory.from_config(
        Config(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alembic.ini")))
    return script.get_current_head(), frozenset(r.revision for r in script.walk_revisions())


def ready():
    """(True, None) when the site's database can serve this code, or (False,
    why), `why` one plain sentence. For a deployment's health check (app.py,
    /healthz; the owner's "All yes", Nov 29, to an outside review: a deploy
    whose site tables did not come up to date served on, said so only in its
    log, and the site's sign-in rested). Asks: does the database answer; are
    the site's tables there; and where its chain is stamped
    (social_alembic_version, as every deploy's is), is it behind this code?

    BEHIND IS WHAT FAILS, NOT "ANYTHING BUT THE HEAD". Behind means nothing
    stamped, or only revisions this code's chain knows and none of them its
    head: a migration that did not run. A revision this code does not know is
    a newer one: a deploy still running while its successor has migrated, or
    the deploy a Render rollback leaves (its tables all there, and more).
    Failing those would have Render restart the one and refuse the other.
    Tables made from the metadata (flask init-db, the harness's fresh
    databases) have no chain, and pass on their tables alone. A few small
    reads; it changes nothing."""
    import sqlalchemy as sa
    from .security import site
    sess = site().session()
    try:
        look = sa.inspect(sess.get_bind())
        have_people, have_chain = look.has_table("social_people"), look.has_table("social_alembic_version")
        at = set(sess.execute(sa.text("select version_num from social_alembic_version")).scalars()) \
            if have_chain else None
    except Exception:        # noqa: BLE001 -- whatever the database said, the answer is "not ready"
        sess.rollback()
        return False, "the database did not answer"
    if not have_people:
        return False, "the site's tables are missing"
    if at is not None:
        try:
            head, known = _chain()
        except Exception:    # noqa: BLE001 -- a chain that cannot be read cannot be said to be met
            return False, "the site's migration chain could not be read"
        if head not in at and at <= known:
            return False, "the site's tables are not up to date"
    return True, None

#: The visibility a drawn letter's drawing has in Skribl (letters.py): the
#: state a host teaches Skribl, held, with letter_readable as its policy.
LETTER = "letter"


def current_user_id():
    """The public id of the person signed in to the site in this request, or
    None (nobody, no request, or no site with accounts on this app). What a
    host hands Skribl as its current user."""
    if not has_request_context() or "social" not in current_app.extensions:
        return None
    from .security import current_user_id as _who
    return _who()


def describe_author(user_id):
    """For Skribl's author resolver: one of the site's people as
    {"username": handle, "display_name": name, "url": their profile, and
    "face": {"id", "w", "h"} once they have drawn one}, else None."""
    if not has_app_context() or "social" not in current_app.extensions:
        return None
    from .accounts import describe_author as _describe
    return _describe(user_id)


def signed_link(skribl_id):
    """For Skribl's signature resolver: the name of whoever made this drawing, as
    the page its link opens draws it (signature.py); of None, the name of whoever
    is looking, for the Post sheet. None where it is nobody's."""
    if not has_request_context() or "social" not in current_app.extensions:
        return None
    from .signature import signed_link as _signed
    return _signed(skribl_id)


def hidden_authors(viewer_id):
    """For Skribl's feed filter and visibility policy (the host installs them,
    as app.py does; docs/SOCIAL-SITE.md "A block reaches Skribl's pages"):
    the public ids of everybody whose drawings Skribl's own pages hide from
    `viewer_id`: a block either way, and anybody an admin has taken down
    (for everybody but themselves). Empty where the site is not running."""
    if not has_app_context() or "social" not in current_app.extensions:
        return frozenset()
    from .safety import hidden_authors as _hidden
    return _hidden(viewer_id)


def muted_authors(viewer_id):
    """For the host's feed filter (docs/SOCIAL-SITE.md "Built: mutes"): the
    public ids of everybody `viewer_id` muted, which a listing of
    everybody's leaves out (Skribl's own /gallery, as the site's first visit
    did while it held Skribl's section, until Nov 14) and a listing
    of one person's own keeps (their page's Gallery): what comes to you goes
    quiet, and what you go to stays. Never for the visibility policy: a mute
    hides no page. Empty where the site is not running."""
    if not has_app_context() or "social" not in current_app.extensions:
        return frozenset()
    from .mutes import muted_authors as _muted
    return _muted(viewer_id)

def letter_readable(post, viewer_id):
    """For the host's visibility policy (app.py installs it, beside the block
    rule; docs/SOCIAL-SITE.md, "Drawn letters"): a drawn letter's drawing is
    its two people's to read and nobody else's (True or False); None for any
    other drawing, and where the site is not running (an unknown state is
    then its author's alone, as Skribl decides)."""
    if getattr(post, "visibility", None) != LETTER:
        return None
    if not has_app_context() or "social" not in current_app.extensions:
        return None
    from .letters import readable
    return readable(post, viewer_id)

#: The globals init_skribl() puts in the app's Jinja environment that the
#: site's pages use: skribl_asset for the player's and the Gallery's files,
#: skribl_csrf and skribl_report for the Gallery's report sheet.
_SKRIBL_GLOBALS = ("skribl_asset", "skribl_csrf", "skribl_report")

#: The site's ground in each theme (the editors' column's, since the owner's
#: "Yes, A", Nov 14; the light one Skribl's lilac since the owner's "Go for
#: it", Nov 27). base.html's theme-color metas say it to the browser's own
#: bar, and the Home Screen app's manifest says the dark one.
SITE_GROUND = {"light": "#f7f5fa", "dark": "#0f1218"}


def shared_folder(*urls):
    """The deepest folder all of URLS sit in: "/" and "/skribl-pad" share
    "/", and "/app/site/" and "/app/flip" share "/app/". A URL's last part is
    its page, never a folder of its own ("/app/site/" is the folder
    "/app/site/"; "/flip" is a page in "/")."""
    parts = [u.split("?", 1)[0].split("/")[:-1] for u in urls]
    common = []
    for segs in zip(*parts):
        if any(s != segs[0] for s in segs):
            break
        common.append(segs[0])
    return "/".join(common) + "/"

#: THE SITE'S OWN POLICY, ON ITS OWN PAGES (docs/INTEGRATION.md, "Your site's
#: security headers": Skribl's pages carry Skribl's, and a host's pages keep
#: the host's). Every script here is a file but one: Skribl's theme boot
#: (skribl/_skribl_theme_boot.html, docs/INTEGRATION.md "Skribl's theme on
#: your pages"), which must run inline in <head>, before the first paint, so
#: the page opens in the chosen theme (Settings, after v330). It carries the
#: page's own nonce, made for each response (site_csp below), and nothing else
#: inline may run: no 'unsafe-inline'. The rest is what Skribl's player and
#: Gallery section need on any page: style attributes, and data: and blob: for
#: images, sound and fetches. The demo's standalone baseline would otherwise
#: give these pages Skribl's policy with an empty nonce, which Chrome reports
#: on every load as an invalid source.
_SITE_CSP = (
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob:",
    "media-src 'self' data: blob:",
    "connect-src 'self' data: blob:",
    "font-src 'self'",
    "worker-src 'self' blob:",
    "base-uri 'self'",
    "form-action 'self'",
    "object-src 'none'",
    "frame-ancestors 'self'",
)


def site_csp(nonce=None):
    """The site's policy for one response: script-src with the page's nonce
    when a page of the site's was rendered (the theme boot carries it), and
    'self' alone when none was (a redirect's body, say)."""
    return "; ".join((d + f" 'nonce-{nonce}'") if nonce and d == "script-src 'self'" else d for d in _SITE_CSP)


#: The policy of a response that rendered no page of the site's.
SITE_CSP = site_csp()


def page_nonce():
    """This request's nonce for the one inline script a page of the site's
    carries (Skribl's theme boot), made the first time it is asked for."""
    n = g.get("social_nonce")
    if not n:
        n = g.social_nonce = secrets.token_urlsafe(16)
    return n


#: The most a request to the site's own pages may send (64 KiB).
SITE_MAX_BODY = 64 * 1024


def init_social(app, *, session=None, url_prefix="", skribl_blueprint="skribl"):
    """Register the site on `app`, where Skribl is mounted already. Returns
    the blueprint.

    `url_prefix` is where its pages are: nothing, the top of the app's
    address ("One house at blooby.app", the owner, Dec 21: "/" is Home, so
    Skribl is mounted without its own, index_route=False), or a folder
    ("/community"), and then everything of the site's is in it. At the top
    its own files, and its pages' old addresses, are in a folder all the
    same (addresses.py).

    `session` is a callable returning the host's SQLAlchemy session (the one
    Skribl was handed): with it the site has accounts and its own tables;
    without it, the frame alone. The host owns the transaction, as it does
    for Skribl: the site flushes and never commits a request's work.

    `skribl_blueprint` is the name Skribl was registered under, for a host
    that renamed it; the macros take it as `bp` and url_for builds Skribl's
    pages from it. Everything that can fail is asked before the blueprint is
    registered, so a site that does not start leaves the app as it was.
    """
    url_prefix = url_prefix or ""
    if skribl_blueprint not in app.blueprints:
        raise RuntimeError(
            "init_social(app) needs Skribl mounted on the same app first: call "
            "skribl.init_skribl(app, ...) before it. The site is a host of "
            "Skribl, not a second Skribl (docs/SOCIAL-SITE.md).")
    missing = [n for n in _SKRIBL_GLOBALS if n not in app.jinja_env.globals]
    if missing:
        raise RuntimeError(
            "init_social(app) needs the template globals init_skribl() adds "
            f"({', '.join(missing)} missing); was Skribl mounted with init_skribl?")
    # THE TOP IS ONE PAGE'S. Two rules for "/" and the first one made wins, with
    # nothing said: Home would be there and never seen.
    if not url_prefix.strip("/") and any(r.rule == "/" for r in app.url_map.iter_rules()):
        raise RuntimeError(
            "init_social(app) puts Home at the top of the address, and something already "
            "answers \"/\" there. Mount Skribl without its own (init_skribl(app, ..., "
            "index_route=False)), or give the site a folder (url_prefix=\"/community\").")
    site = None
    if session is not None:
        # Passkeys are checked by py_webauthn (constraints.txt); without it
        # the site does not start, rather than offering a sign-in that fails.
        if importlib.util.find_spec("webauthn") is None:
            raise RuntimeError("the site's sign-in needs the webauthn package "
                               "(pip install -r constraints.txt --require-hashes)")
        from .security import Site
        site = Site(app, session, url_prefix)

    # THE FOLDER THE SITE'S OWN FILES ARE IN (addresses.py): the site's own
    # where it has one, else FOLDER, the top's /static, /sw.js and
    # /manifest.webmanifest being the app's and Skribl's.
    files = "" if url_prefix.strip("/") else addresses.FOLDER
    bp = Blueprint("social", __name__, url_prefix=url_prefix,
                   template_folder="templates", static_folder="static",
                   static_url_path=files + "/static")
    if files:
        addresses.register(bp)

    # THE SITE'S OWN FILES, BUSTED BY THEIR CONTENT, the way skribl_asset()
    # busts Skribl's: a changed file gets a new ?v=, so a phone never runs
    # yesterday's script against today's page, and a busted file can be kept
    # for a year. Keyed on (mtime, size) so a request does not re-read it.
    digests = {}

    def digest(filename):
        path = os.path.join(bp.static_folder, filename)
        try:
            st = os.stat(path)
        except OSError:
            return None
        key = (st.st_mtime_ns, st.st_size)
        hit = digests.get(filename)
        if hit is None or hit[0] != key:
            with open(path, "rb") as fh:
                hit = (key, hashlib.sha256(fh.read()).hexdigest()[:8])
            digests[filename] = hit
        return hit[1]

    def social_asset(filename):
        v = digest(filename)
        return url_for("social.static", filename=filename, **({"v": v} if v else {}))

    @bp.get("/")
    def home():
        """The site's Home. Signed in (piece 4): "Say something, then draw
        it...", then everyone's posts, newest first. Otherwise the first visit:
        Blooby's card above the Gallery's six newest (gallery.first_visit).
        Without accounts there are no posts: the first visit says so."""
        if site is not None:
            from . import gallery, posts
            page = posts.home_page(skribl_blueprint)
            if page is not None:
                return page
            return gallery.first_visit()
        return render_template("social/home.html", here="home", fresh=[])

    # BLOOBY ON THE HOME SCREEN (the owner, Nov 15: "Let's do the home icon so
    # I can get full screen on my iPhone"; the map's step 7). The manifest
    # every page of the site's links (base.html): a route, as Skribl's own is
    # (skribl/routes.py, skribl_manifest), so its URLs follow both mount
    # points through url_for. It opens on Home. Its scope is the folder the
    # site and Skribl's pages share, so the Pad, Flip and the Library that a
    # post or Make opens stay inside the app, full screen, rather than in a
    # browser's sheet over it. The icon is blooby.app's own (the owner's pick,
    # Nov 13; harness/tools/blooby.py site-icon draws it into the site's
    # static files). Skribl's manifest and icons stay Skribl's: added from the
    # Pad, the app is Skribl, on the white star, and opens the Pad.
    @bp.get(files + "/manifest.webmanifest")
    def manifest():
        """The site's web app manifest: the product's name (social/brand.py),
        opening on Home, full screen."""
        home_url = url_for("social.home")
        # WHAT THE APP IS KNOWN BY, never opened: the folder this manifest is
        # in, which was Home's own address when the first ones were added to
        # a Home Screen. A browser that keeps an installed app up to date
        # finds it by this, so it stays though Home is at the top now.
        known_by = url_for("social.manifest").rsplit("/", 1)[0] + "/"
        skribl_pages = [url_for(skribl_blueprint + e)
                        for e in (".skribl_editor", ".skribl_flip", ".skribl_library")]
        resp = jsonify({
            "id": known_by,
            "name": brand_now().app_name,
            "short_name": brand_now().app_name,
            "start_url": home_url,
            "scope": shared_folder(home_url, *skribl_pages),
            "display": "standalone",
            "background_color": SITE_GROUND["dark"],
            "theme_color": SITE_GROUND["dark"],
            # The Home Screen's icon, Gw2 (the owner's "Yes", Dec 15): Blooby holding up "blooby."
            # (harness/tools/blooby.py home-icon). The pages' small Blooby keeps the waving icon.
            "icons": [
                {"src": social_asset("blooby-home-192.png"), "sizes": "192x192", "type": "image/png"},
                {"src": social_asset("blooby-home-512.png"), "sizes": "512x512", "type": "image/png"},
            ],
        })
        resp.mimetype = "application/manifest+json"
        return resp

    @bp.get("/explore")
    def explore():
        """Explore, the Gallery of everyone (gallery.py): the site's own posts
        as their drawings. Without accounts there are no posts: its page, empty."""
        if site is not None:
            from . import gallery
            return gallery.explore_page()
        return render_template("social/explore.html", here="explore", tiles=[], next=None,
                               show="everyone", sort="new", pick="everyone", q="", more_url=None)

    if site is not None:
        from . import (accounts, activity, bookmarks, comments, compose, first, follows, gallery, how, letters, likes,
                       mentions, mutes, pins, posts, problems, profiles, push, reports, reposts, rules, running, safety, studio,
                       watch, quiet)
        accounts.register(bp)
        gallery.register(bp)
        profiles.register(bp, skribl_blueprint)
        posts.register(bp, skribl_blueprint)
        compose.register(bp, skribl_blueprint)
        comments.register(bp, skribl_blueprint)
        likes.register(bp)
        bookmarks.register(bp)
        pins.register(bp)
        reposts.register(bp)
        mentions.register(bp)
        follows.register(bp)
        letters.register(bp, skribl_blueprint)
        mutes.register(bp)
        activity.register(bp, skribl_blueprint)
        push.register(bp, skribl_blueprint, files)
        from . import nosignal
        nosignal.register(bp, files)   # Blooby's own no-signal page, where the site is at the top
        safety.register(bp)
        watch.register(bp)
        first.register(bp, skribl_blueprint)
        quiet.register(bp)
        reports.register(bp, skribl_blueprint)
        problems.register(bp, skribl_blueprint)
        running.register(bp)   # Running Blooby, the admin's one page (FUTURE.md 6ay, 19)
        rules.register(bp)
        how.register(bp)
        studio.register(bp, skribl_blueprint)

        @bp.before_request
        def _small_bodies():
            """A passkey's answer is a few kilobytes and a form's fields fewer:
            anything sent to the site past 64 KiB is refused (413) before it
            is read, rather than parsed at the app's 25 MB limit. By the
            length it declares, whichever page it was sent to (some never
            read their body), and by what is read where it declares none.
            Two pages take more: a drawn face (piece 3) is a whole drawing
            and its share card, up to FACE_MAX_BODY, and a post (piece 4) is
            a whole drawing, a Flip's music included, up to POST_MAX_BODY;
            so is a drawing answer (phase 2, comments), on a post or on a
            drawing."""
            if request.endpoint in ("social.lost", "social.was"):
                return None          # a wrong address reads nothing: its 404 is its answer, as before;
                #                      and an old one keeps nothing: what was sent goes on to where it lands
            if request.method == "POST":
                cap = {"social.face_save": profiles.FACE_MAX_BODY,
                       "social.post_new": posts.POST_MAX_BODY,
                       "social.post_edit": posts.POST_MAX_BODY,
                       "social.comment_new": posts.POST_MAX_BODY,
                       "social.bloob_comment_new": posts.POST_MAX_BODY,
                       "social.letter_send": posts.POST_MAX_BODY}.get(request.endpoint, SITE_MAX_BODY)
                request.max_content_length = cap
                if (request.content_length or 0) > cap:
                    abort(413)

    # A PERSON'S FIRST NAME in a sentence (models.first_name), as a filter so
    # a macro imported without the page's context has it too.
    from .models import first_name as _first_name

    @bp.app_template_filter("first_name")
    def _first_name_filter(name):
        return _first_name(name)

    # HOW LONG A PERSON'S FACE TAKES TO DRAW ITSELF, their pick (models.face_secs),
    # a filter on the person for the same reason; and the ones to pick from.
    from .models import FACE_SECS, face_secs as _face_secs
    bp.add_app_template_filter(_face_secs, "face_secs")
    bp.add_app_template_global(FACE_SECS, "FACE_SECS")

    # WHAT THEIR FACE DOES WHEN IT BLINKS (blink.py): asked only by the pages where
    # it draws itself, a filter on the person as its pace is.
    from .blink import said_of as _said_of
    bp.add_app_template_filter(_said_of, "face_blink")

    # A PERSON'S LINK as the page says it (accounts.link_shown: no https://
    # in front), a filter for the same reason.
    from .accounts import link_shown as _link_shown

    @bp.app_template_filter("link_shown")
    def _link_shown_filter(link):
        return _link_shown(link)

    # ONE BOOK OF WORDS (words.py): the site's words said in more than one
    # place, each written once; app-wide, as first_name is, so a macro
    # imported without its page's context says them too.
    from .cards import HELP_CARDS
    from .words import MAKE_WORDS, SITE_WORDS, heard as _heard, heard_as as _heard_as, said_inks as _said_inks
    bp.add_app_template_global(SITE_WORDS, "site_words")
    # ...and what a drawing shows, for somebody who can't see it, each half and
    # whole (Skribl's telling.py): a player's, a tile's, a small picture's.
    from skribl import MAX_TOLD as _told_max, told_in as _told_in
    bp.add_app_template_global(_heard, "heard")
    bp.add_app_template_global(_told_max, "told_max")      # (the most a drawing's description can be: Skribl's own number)
    bp.add_app_template_global(_heard_as, "heard_as")
    bp.add_app_template_global(_told_in, "told_in")
    bp.add_app_template_global(_said_inks, "said_inks")
    # THE NAMES (the owner's naming brief, Dec 16; social/brand.py): the
    # product's and the mascot's, the homepage's headline and title, read at
    # each use, so every page, its tab and its preview say the one source.
    from .brand import said as _brand_said
    bp.add_app_template_global(_brand_said, "brand")
    bp.add_app_template_global(HELP_CARDS, "help_cards")
    bp.add_app_template_global(MAKE_WORDS, "make_words")

    # WHERE THE PULL TO REFRESH ASKS WHETHER THE PAGE CAN COME BACK (base.html's
    # mark, data-pull-ask; Skribl's lib/pullrefresh.js): the host's health
    # check, where it has one (app.py's /healthz, open while the site is
    # locked and cheap by design), and nothing where it has none, so a host
    # without one reloads without asking, as the pull did at first.
    def _pull_ask():
        return url_for("healthz") if "healthz" in current_app.view_functions else ""
    bp.add_app_template_global(_pull_ask, "pull_ask")

    # Context for the site's own pages only (a blueprint processor, not an
    # app-wide one): Skribl's pages never see these names.
    @bp.context_processor
    def _site_context():
        ctx = {"social_asset": social_asset,
               "skribl_bp": skribl_blueprint,
               # Skribl's theme boot, inline in every page's <head>, reads its
               # nonce under this name, as on Skribl's own pages.
               "csp_nonce": page_nonce(),
               # Make's two doors, Skribl's own pages, from its own routes.
               "pad_url": url_for(skribl_blueprint + ".skribl_editor"),
               "flip_url": url_for(skribl_blueprint + ".skribl_flip"),
               # What Skribl's own worker stands behind when it answers the Pad (the first of its places; _compose.html).
               "pad_scope": current_app.blueprints[skribl_blueprint].skribl_worker_scopes()[0],
               # The browser's bar in the page's ground (base.html).
               "site_ground": SITE_GROUND,
               # THE FULL-SCREEN FEED'S WAY IN (the owner's notes v3; brand.py):
               # its name and mark, Flows, or the name on trial where the
               # app's BLOOBTOOB_PREVIEW is True. Home's row, the Gallery's
               # title and the viewer's tab and heading read it.
               "flows_ui": flows_ui(current_app.config),
               "accounts": site is not None,
               "me": None}
        if site is not None:
            from .activity import dot_for_request
            from .models import as_utc
            from .safety import REASONS
            from .security import current_person
            ctx["me"] = current_person()
            # A DRAWING'S OWN WORDS (compose.py takes_bloobs): whether Make's Pad and Flip have a second side.
            from .compose import bloob_door, takes_bloobs
            ctx["post_bloobs"] = takes_bloobs()
            # ...and whether Make opens on one, its third door (compose.py bloob_door).
            ctx["bloob_door"] = bloob_door()
            # THE COMPOSER, on every page of somebody signed in (compose.py):
            # its Post sends the page's token, so every such page carries one
            # (a page that passes its own still wins: a context processor's
            # names give way to the page's).
            if ctx["me"] is not None:
                from .security import csrf_token
                ctx["token"] = csrf_token()
                # THE TV'S TIP, for people who knew where the feed's way in was
                # (brand.py tv_tip): base.html writes it for them alone.
                from .brand import tv_tip
                ctx["tv_tip"] = tv_tip(ctx["me"].created_at)
                # NUDGES (push.py), on every page of somebody signed in: the
                # key a device subscribes with, the service worker, and this
                # sign-in's mark (push.js asks /push/state once a new one).
                from .push import page_mark, public_key
                worker = url_for("social.push_worker")
                # `scope`, the worker's own folder, which its devices' nudges
                # are held under; `at`, Home's address, which its asks go from.
                ctx["push"] = {"key": public_key(), "mark": page_mark(), "sw": worker,
                               "scope": worker.rsplit("/", 1)[0] + "/", "at": url_for("social.home")}
                # BLOOBY'S OWN NO-SIGNAL PAGE (nosignal.py): the worker a signed-in
                # person's page asks for, and what it stands behind; None where
                # the site is in a folder, or it is turned off.
                from .nosignal import asked_from
                ctx["nosignal"] = asked_from()
            # Activity's dot (notifications): asked only by a page that shows
            # the bell or the rail, and then once a request.
            ctx["activity_dot"] = dot_for_request
            # Letters' envelope its own dot (drawn letters): once a request.
            from .letters import dot_for_request as letters_dot
            ctx["letters_dot"] = letters_dot
            # What each kind of report may say, in its sheet's order (piece 5).
            ctx["report_reasons"] = REASONS
            # A post's or a comment's words as a page shows them: escaped, each
            # @handle it keeps as a mention a link to that person (mentions).
            from .mentions import said
            ctx["said"] = said
            # Times are kept in UTC; a page writes them so (an ISO stamp
            # for you.js to show in the person's own zone, and a plain
            # UTC day for a page without scripts).
            ctx["when_iso"] = lambda t: as_utc(t).isoformat() if t else ""
            ctx["when_day"] = lambda t: f"{as_utc(t):%b} {as_utc(t).day}, {as_utc(t).year}" if t else ""
        return ctx

    # A WRONG ADDRESS (the owner, Nov 20: "there's no back button on so many
    # screens. You end up stranded a lot"; their "All yes" to the way back's
    # mock: "a kind page for a wrong address"). An address under the site that
    # nothing else answers was the app's bare "Not Found": no bar, no way
    # home, nothing on it at all.
    #
    # A ROUTE OF THE SITE'S OWN, NOT A HANDLER ON THE APP: whatever nothing
    # else under the site's prefix answers lands here, so it is the site's
    # request (its person, its page's frame, its headers), and a host that
    # mounts the site keeps its own 404s and its own handler. It reads nothing
    # and does nothing, whatever was sent and however.
    #
    # WHAT ROUTING GIVES UP FOR IT, and it is said: an address the site has
    # under another verb (a form's address gone to by hand, a page posted to)
    # used to answer 405 and answers 404 now, as a page that is not there.
    #
    # AT THE TOP IT ANSWERS FOR THE WHOLE ADDRESS, the only house there: a
    # wrong address anywhere on it is the kind page. Not for an address that
    # is somebody else's in this app, asked with a verb they have not got
    # (Skribl's API above all): that is 405, and which verbs it takes, as it
    # was before the site was at the top.
    @bp.route("/<path:rest>", endpoint="lost", provide_automatic_options=False,
              methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
    def _lost(rest):
        theirs = addresses.answered_elsewhere()
        if theirs:
            g.social_hidden = True          # not the site's: its headers are the app's
            raise MethodNotAllowed(valid_methods=theirs)
        tidy = addresses.tidied()
        if tidy:                            # a slash too many: on to the page, as anywhere else in the app
            return redirect(tidy, 308)
        g.social_lost = True
        abort(404)

    def _asks_for_a_page():
        """A browser going somewhere says text/html by name. A script's
        fetch says */* or JSON: what it reads stays the bare 404 it read."""
        return (request.method in ("GET", "HEAD")
                and any(m.lower() in ("text/html", "application/xhtml+xml") for m, _q in request.accept_mimetypes))

    @bp.errorhandler(404)
    def _not_here(err):
        """Every 404 a view of the site's raises, the wrong address's among
        them. To a browser going there: the kind page, the same for an
        address that was never one and for a page the asker may not know is
        there (accounts._admin, reports._admin), with the site's headers on
        both, so neither can be told from the other. To anything else: the
        bare answer as it was, and a wrong address's without the site's
        headers, which is how the app's own 404 left before this route."""
        if _asks_for_a_page():
            try:
                resp = current_app.response_class(render_template("social/lost.html", here="lost"),
                                                  status=404, mimetype="text/html")
            except Exception:        # noqa: BLE001 -- a page that cannot be drawn is still a 404, never a 500
                current_app.logger.debug("the wrong address's page could not be drawn", exc_info=True)
            else:
                resp.headers["Cache-Control"] = "no-store"
                g.social_hidden = False
                return resp
        if g.get("social_lost"):
            g.social_hidden = True
        return err

    @bp.errorhandler(500)
    def _broke(err):
        """Something broke in one of the site's own views (the owner's "yes
        to everything", Nov 28, the Bluesky diagnostic's kind error page):
        it was a bare "Internal Server Error", with no bar and no way back.
        Flask has logged it already. To a browser going there: the kind
        card, Try again and a way home, never blaming the person; whatever
        the request had begun is rolled back first, so the page's own reads
        can run. To a script's fetch: the bare answer it always read, so a
        page's own words for a failure still say it."""
        if not _asks_for_a_page():
            return err
        try:
            from .security import site as _site
            _site().session().rollback()
        except Exception:        # noqa: BLE001 -- nothing begun, or nothing more to undo
            pass
        try:
            resp = current_app.response_class(render_template("social/broke.html", here="broke"),
                                              status=500, mimetype="text/html")
        except Exception:        # noqa: BLE001 -- a page that cannot be drawn leaves as the bare 500
            current_app.logger.debug("the kind error page could not be drawn", exc_info=True)
            return err
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @bp.after_request
    def _headers(resp):
        if g.get("social_hidden"):
            # A page the asker may not know is there (Invites, to anyone but
            # an admin): its 404 leaves as a missing page's does.
            return resp
        if resp.mimetype == "text/html":
            # A page that holds the Gallery carries a CSRF token for its
            # report sheet, which makes it somebody's (docs/INTEGRATION.md):
            # no shared cache keeps it. no-cache, not no-store, so the back
            # button still restores it whole.
            resp.headers.setdefault("Cache-Control", "private, no-cache")
            # Before any app-wide handler, which a blueprint's always is, so
            # a host's own setdefault leaves this one standing. The nonce is
            # the one the page was rendered with, if it was one of the site's.
            resp.headers.setdefault("Content-Security-Policy", site_csp(g.get("social_nonce")))
        return resp

    if files:
        @app.after_request
        def _their_own_verbs(resp):
            """An address of Skribl's or the app's asked which verbs it takes
            (OPTIONS) says its own: Flask answers with every verb any rule
            there would take, and the wrong address's rule takes them all."""
            if (request.method == "OPTIONS" and "Allow" in resp.headers
                    and not (request.endpoint or "social.").startswith("social.")):
                resp.headers["Allow"] = ", ".join(addresses.answered_elsewhere())
            return resp

    # THE SITE'S OWN FILES GO OUT AS SKRIBL'S DO: kept for a year by their
    # content, and without the notes they are written in (Dec 21, the owner's
    # phone on data: skribl/security.py pack_static).
    from skribl import pack_static
    pack_static(app, bp)
    app.register_blueprint(bp)
    # The site's own files by their content, for a page of the site's that
    # leaves through a seam of the host's on any address (the lock's,
    # social/lock.py page), where this blueprint's context is not asked.
    app.extensions["social_asset"] = social_asset
    if site is not None:
        from .cli import group
        from .security import finish_cookie
        app.extensions["social"] = site
        # App-wide, so a cookie whose sign-in ended elsewhere is cleared on
        # whichever page notices (a Skribl one included), and so the site's
        # own pages set theirs. One look at `g` on every other response.
        app.after_request(finish_cookie)
        if "social" not in app.cli.commands:
            app.cli.add_command(group)
    return bp
