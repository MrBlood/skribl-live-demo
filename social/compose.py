"""The composer (docs/SOCIAL-SITE.md section 17, part two's first piece; the
owner's "Yes", Nov 14 at about 8 AM MST, to the mock drawn beside Bluesky's
new-post screen, B: one "Yours" in the tools; then, about 2:45 PM, one
drawing, one conversation).

    /make/yours     "Use one you made": a page of the picker's tiles, as
                    {html, next, tab} (JSON), yours alone. ?tab=drafts, the
                    drafts Skribl keeps on your account (list_drafts), each
                    opening in the editor that made it, over the composer;
                    ?tab=drawings (?before= for the next page), the drawings
                    you shared outside a post, as the Gallery's tiles
                    (gallery.loose_page), each attached as it is, its hearts
                    and comments coming with it when it is posted
                    (posts.post_new).

ONE COMPOSER, EVERYWHERE. Make, in the bar on a phone and the rail on a
desk, opens it on every page of the site with the bar (_compose.html, which
base.html carries for somebody signed in); Home's row ("Say something, then
draw it…") opens the same sheet. A phone's sheet rises almost to the top; a
desk's is a card in the middle. Cancel at the top left, Post at the top
right, dim until a drawing is attached (a post is words and one drawing,
the words optional). Your face beside "Say something…", the field taking
the keyboard as the sheet rises. Under the words the drawing, playing, with
Edit drawing and Remove (an older drawing has no Edit: it is posted as it
is, so its conversation can come with it). Along the bottom Draw, Flip and
Yours, and the characters left. compose.js holds the moving parts.

Every share from Make is a post. The composer is built so a quote post can
open it with the post attached (part two's item 3): what is attached is one
thing of a kind (a drawing made here, a draft, an older drawing; a post,
then), and compose.js asks each kind for what Post sends.

Signed out there is no composer (no account to post as): Make keeps its two
doors into Skribl's own Pad and Flip (_make.html), whose own share stays
Skribl's, so "No account needed to look, or to make one" stays true.

THROUGH SKRIBL'S SEAMS ONLY: list_drafts (documented, verify_social section
8), the editors' addresses with their documented compose flags and
?draft=<id>, and lib/composehost.js's openDraft.
"""
from flask import jsonify, render_template, request

from .accounts import _json_error, _rests
from .security import current_person

#: The picker's two lists, in its pill's order.
TABS = ("drafts", "drawings")

#: What the Pad and Flip say signed out, on their own pages at the site's
#: address (round nine's sheet, the owner's "I'll say yes to all", Dec 8), and
#: the line under Add to a post there, where it goes into Make. Said there
#: alone; the words Make says too are the book's (words.py).
def sign_in_to_post():
    """Those words, the product's name in them from the brand (social/brand.py)."""
    from .brand import current
    app = current().app_name
    return {
        "signin_title": f"Post it on {app}",
        "signin_line": "Sign in first. Your drawing stays right here while you do.",
        "signin_button": "Sign in with a passkey",
        "signin_how": "Face ID, Touch ID or Windows Hello. No password.",
        "signin_new": f"New to {app}? It’s invite-only for now: a friend on {app} can send you a link.",
        "keep": "Keep drawing",
        "post_line": "It goes into Make, where you add your words",
    }


def takes_bloobs():
    """WHETHER A POST HERE TAKES ITS DRAWING'S OWN WORDS, its Bloob (FUTURE.md
    6az, step 3), so whether the editors offer it: the second tab in a post's
    Pad and Flip, and the Post sheet's "Goes with it" or "Just for me".
    On, since a post shows them too (step 4). SKRIBL_SOCIAL_BLOOBS=0 in the
    app's config or its environment puts it away without a deploy: no post is
    offered any then, and what posts have already is read as before.

    NOR WHERE SKRIBL IS NOT TOLD WHO IS ASKING (app.py: the site's people are
    Skribl's only with SKRIBL_CSRF_PROTECT on, as blooby.app has it). Words
    are read at Skribl's own address, which asks; and words "Just for me",
    kept there and let go of by the editor, nobody could ever have read again
    (a lab's server, Dec 27: "There's nothing on the back anymore" to the
    person who had just written them)."""
    import os
    from flask import current_app
    from .security import current_user_id
    me = current_user_id()
    if me and not any(getattr(b, "skribl_current_user_id", lambda: None)() == me for b in current_app.blueprints.values()):
        return False
    v = current_app.config.get("SKRIBL_SOCIAL_BLOOBS")
    if v is None:
        v = os.environ.get("SKRIBL_SOCIAL_BLOOBS", "")
    return str(v).strip().lower() not in ("0", "off", "false", "no")


def bloob_door():
    """WHETHER MAKE HAS ITS THIRD DOOR, a Bloob beside Draw and Flip, and the
    Studio with it (FUTURE.md 6az; the owner's "Yes, a third door in Make",
    Dec 31): it opens the same paper on its words' side, ready to write.

    THE SITE'S ADMIN ALONE, for now. It is built in five pieces, and until what
    it opens can be posted, met on Home, in the Gallery and answered, a door
    there for everybody would lead nowhere. Then everybody has it, and this
    goes, with the longer lines two doors have room for. Never where a post
    takes no words (takes_bloobs). SKRIBL_SOCIAL_BLOOB_DOOR=1 in the app's
    config or its environment is everybody (a practice site, a check), 0 is
    nobody."""
    import os
    from flask import current_app
    from .security import current_person
    if not takes_bloobs():
        return False
    v = current_app.config.get("SKRIBL_SOCIAL_BLOOB_DOOR")
    if v is None:
        v = os.environ.get("SKRIBL_SOCIAL_BLOOB_DOOR", "")
    v = str(v).strip().lower()
    if v:
        return v in ("1", "on", "true", "yes")
    me = current_person()
    return me is not None and bool(me.is_admin)


def skribl_post_target(editor_path):
    """WHERE THE SITE'S PEOPLE POST FROM SKRIBL'S OWN PAGES (the map, part
    three, decision 8: Skribl's own app at blooby.app; docs/SOCIAL-SITE.md
    section 86). Skribl's post target for the Pad or Flip on its own page at
    the site's address (skribl/posttarget.py; app.py _site_post_target asks
    it there): whether the person is signed in; art goes to Make's own
    address with the browser's token, as Make sends it; signing in comes
    back to the same editor with ?post=1, which opens its sheet again; a
    post's drawing goes into Make (?make=handed: compose.js takes it from
    lib/handoff.js); and the words, Make's own (words.py MAKE_WORDS, which
    Make's sheet says too) and the site's for a request that went wrong."""
    from flask import url_for
    from .security import CSRF_HEADER, csrf_token, current_person
    from .words import MAKE_WORDS as W, SITE_WORDS
    me = current_person()
    refused = dict({k: W[k] for k in ("title_long", "title_chars", "no_drawing", "limited", "stale",
                                      "signed_out", "too_big", "taken_down")},
                   network=SITE_WORDS["network"], failed=SITE_WORDS["failed"])
    return {
        "signed_in": me is not None,
        "post_url": url_for("social.post_new"),
        "token": {"header": CSRF_HEADER, "value": csrf_token() if me is not None else ""},
        "signin_url": url_for("social.signin", next=editor_path + "?post=1"),
        "add_url": url_for("social.home", make="handed"),
        "bloob": takes_bloobs(),
        "words": dict(sign_in_to_post(), art=W["art_as"], post=W["art_add"], line=W["art_line"],
                      button=W["art_as"], busy=W["posting"], untitled=W["art_untitled"], refused=refused),
    }


def register(bp, skribl_blueprint="skribl"):
    """Add the composer's route to the site's blueprint."""

    @bp.get("/make/yours")
    @_rests(json_answer=True)
    def compose_yours():
        """A page of "Use one you made": your drafts, or your drawings shared
        outside a post (?before=, the next page of them), as the picker's
        tiles: {html, next, tab}. Yours alone: nobody signed in is a 401."""
        from . import gallery, profiles
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        tab = request.args.get("tab")
        if tab not in TABS:
            return _json_error("bad", 400)
        before = request.args.get("before") or None
        drafts, tiles, nxt = [], [], None
        if tab == "drafts":
            if not before:
                drafts = profiles.draft_tiles(me, skribl_blueprint)
        else:
            entries, nxt = gallery.loose_page(me, before)
            tiles = gallery.tiles(entries, me) if entries else []
        html = render_template("social/_compose_tiles.html", tab=tab, drafts=drafts, tiles=tiles,
                               items_only=bool(before))
        resp = jsonify({"html": html, "next": nxt, "tab": tab})
        # One person's own: no cache keeps it.
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    return bp
