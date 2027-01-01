"""Profiles with drawn faces (phase 1, piece 3; docs/SOCIAL-SITE.md section 5,
build order item 3, the owner's "all yes" on the phase 1 mocks).

    /@<handle>      a person's profile: their drawn face, big, drawing itself
                    once (Skribl's face player, 4x, still under Reduce
                    Motion), their name, @handle, their counts ("3 followers
                    · 2 following", or "New here"; follows.counts) and a few
                    lines about them, and their tabs, Posts first. Handles
                    are case-insensitive; nobody by that name (never made,
                    or deleted) is one kind not-found.
    /@<handle>/gallery, /likes, /bookmarks, /drafts
                    the same page on another tab: each tab is a link with
                    its own address, so the back button and a shared link
                    land on it. Likes, Bookmarks and Drafts are the owner's
                    alone: anybody else is sent to the person's page.
    /@<handle>/more a tab's first page, or its next (?tab=, ?before=), as
                    its cards or tiles (JSON {html, next, tab}), for the
                    switch and Load more (tabs.js).

A PROFILE'S TABS (the map's step 4, docs/SOCIAL-SITE.md section 16; the
owner's "Yes" to its mock, Nov 14): Posts · Gallery · Likes · Bookmarks ·
Drafts on your own page (Bookmarks since the map's part two, the owner's "All
yes", Nov 14), Posts · Gallery on anybody else's, Posts opening first.
  Posts     their posts as Home's one card, newest first (posts.person_page).
  Gallery   every drawing and Flip they shared, as the Gallery's tiles: a
            post's opens its post, one shown outside a post its own page
            (gallery.person_page). A face never; a drawing kept link-only,
            and a post's drawing its maker hid from the Gallery, only on
            their own page, faded, with THE EYE (the owner's "Yes, the eye
            in view", Nov 14): each of your tiles has one at its top right,
            to hide it from the Gallery or show it again (posts.py's
            /p/<id>/gallery and /b/<id>/gallery; eye.js). Nobody else sees
            it, in the page or its source.
  Likes     yours alone: the posts you liked, newest liked first, as cards
            (likes.liked_page).
  Bookmarks yours alone: the posts and the drawings you kept, newest kept
            first, as cards (bookmarks.marked_page).
  Drafts    yours alone: the drafts Skribl keeps on your account, as tiles,
            each opening the editor that made it with ?draft=<id>, the
            editors' own hand-off (Skribl's list_drafts, docs/INTEGRATION.md
            "A person's drafts on your own page").
Blocks, takedowns and mutes are the profile's own rules, kept as they were:
somebody who blocked you, or anybody taken down, is nobody's page; to
somebody you blocked, their page shows nothing of theirs, tabs included; a
mute hides nothing on the page you went to.
    /you/edit       Edit profile: your name and a few lines about you.
    /you/signature  your name as you signed it, kept, put back or left for
                    later (JSON; signature.py).
    /you/face       Draw your face: the drawing the Pad hands back in its face
                    mode (?compose=1&face=1, through lib/composehost.js on your
                    profile), kept as your face (JSON).
    /you/face-pace  How long your face takes to draw itself on your profile:
                    2, 3 or 5 seconds, picked in Your face (JSON).

"FACES THAT DRAW THEMSELVES: everyone's picture is a skribl they draw of
themselves." A face is a skribl like any other, posted through Skribl's
create_post (docs/INTEGRATION.md, "When your composer is a form") in the same
request, and so the same transaction, as the row that names it: the two are
kept together or not at all. It is UNLISTED: a face is somebody's picture, not
a gallery post, so no listing shows it (Skribl's own, or the profile's, which
asks for the public ones only). Redrawing replaces it, and the old face is
deleted through Skribl's delete_post, as its author. Deleting the account
takes it too (accounts.delete_person).

THROUGH SKRIBL'S SEAMS ONLY: create_post, delete_post, list_drafts and their
exceptions from the package (documented names, verify_social section 8), the
face player's macros, the Pad's address with its documented compose flags,
and the editors' with ?draft=<id>. Nothing posts here that is not the
person's own, and every state-changing request shows the site's token and
Origin, and is limited per person (security.LIMITS), before it reads anything
through the request's session (security.over).
"""
import json
from datetime import datetime, timezone

import sqlalchemy as sa
from flask import jsonify, redirect, render_template, request, url_for

from .accounts import (HANDLE_RE, _json_error, _page, _rests, check_bio, check_link, check_name, drop_face,
                       profile_url)
from .models import FACE_SECS, FACE_SECS_FIRST, Person, as_utc
from . import blink
from .safety import between, i_blocked
from .security import csrf_token, current_person, origin_ok, over, public_origin, site, token_ok
from .signature import standing

#: A profile's tabs, in their order (the map's step 4): Posts opens first;
#: the last three, Likes, Bookmarks and Drafts, are yours alone (tabs_for).
TABS = ("posts", "gallery", "likes", "bookmarks")

#: What each tab is called.
TAB_NAMES = {"posts": "Posts", "gallery": "Gallery", "likes": "Likes", "bookmarks": "Bookmarks"}

#: A draft's own small picture, as Skribl keeps it (a raster data: URL it
#: checked when it was saved); anything else is shown as no picture.
_THUMB_KINDS = ("data:image/jpeg;base64,", "data:image/png;base64,", "data:image/webp;base64,")


def tabs_for(mine):
    """The tabs a profile shows: everybody's two, and on your own page the
    two that are yours alone, on nobody else's page nor in its source. (Your
    drafts were a third until Dec 12: they moved into the Studio, studio.py.)"""
    return TABS if mine else TABS[:2]


def tab_url(handle, tab):
    """A tab's own address: the profile's own for Posts, which opens first."""
    if tab == "posts":
        return url_for("social.profile", handle=handle)
    return url_for("social.profile_tab", handle=handle, tab=tab)


def saved_ago(when, now=None):
    """How long ago a draft was saved, in the drafts' one vocabulary (Skribl's
    lib/posted.js ago(), which the editors' Your drafts and the Library say,
    its Math.round as x + 0.5 floored): "just now", "4 min ago", "2 hours
    ago", "3 days ago", "last week", "3 weeks ago", "2 months ago", "a year
    ago"."""
    now = now or datetime.now(timezone.utc)
    s = max(0.0, (now - as_utc(when)).total_seconds())

    def r(x):
        return int(x + 0.5)
    if s < 90:
        return "just now"
    m = s / 60
    if m < 60:
        return f"{r(m)} min ago"
    h = m / 60
    if h < 24:
        return f"{r(h)} hour ago" if r(h) == 1 else f"{r(h)} hours ago"
    d = h / 24
    if d < 7:
        return f"{r(d)} day ago" if r(d) == 1 else f"{r(d)} days ago"
    if d < 14:
        return "last week"
    if d < 56:
        return f"{r(d / 7)} weeks ago"
    if d < 365:
        return f"{max(2, r(d / 30.44))} months ago"
    y = r(d / 365.25)
    return "a year ago" if y == 1 else f"{y} years ago"


def _iso(text):
    """A time Skribl wrote (isoformat; SQLite's without a zone, which is
    UTC), or None."""
    try:
        return as_utc(datetime.fromisoformat(str(text)))
    except (TypeError, ValueError):
        return None


def draft_tiles(me, skribl_blueprint="skribl"):
    """Your drafts as the Drafts tab's tiles (yours alone): Skribl's own list
    (list_drafts, its seam), newest saved first, each with its picture, its
    title, "Pad · saved 2 hours ago" (or Flip), and the editor that made it,
    at its address with ?draft=<id>, where it opens as the editors' own Your
    drafts opens one. That address is the tile's link, for a new tab; a tap
    on the tile opens the draft inside a post instead (compose.js, draft:
    the owner's "All yes", Nov 19), where "Keep drawing" is still true ("Keep
    writing", of one that is words and nothing else: `keep`)."""
    from skribl import list_drafts
    out = []
    for d in list_drafts(me.public_id):
        flip = d.get("kind") == "flip"
        # A DRAWING KEPT WITH NO NAME (item 15 of "totally integrated", the
        # owner's yes, Dec 13): Skribl keeps "Untitled Skribl" as its title,
        # and Blooby says "Untitled drawing" ("Untitled flip" for a Flip), as
        # the Pad and Flip say here (skribl/brand.py page_words).
        title = str(d.get("title") or "").strip()
        words = bool((d.get("line") or {}).get("words"))      # (a Bloob on its own: nothing of it is drawn)
        if not title or title == "Untitled Skribl":
            title = "Untitled flip" if flip else "Untitled Bloob" if words else "Untitled drawing"
        keep = "Keep writing" if words else "Keep drawing"
        when = _iso(d.get("updatedAt") or d.get("createdAt"))
        ago = saved_ago(when) if when else None
        editor, where = ("Flip", "Flip") if flip else ("Pad", "the Pad")
        thumb = d.get("thumbnail")
        out.append({"id": d["id"], "kind": "flip" if flip else "pad", "title": title,
                    "thumbnail": thumb if isinstance(thumb, str) and thumb.startswith(_THUMB_KINDS) else None,
                    "url": url_for(skribl_blueprint + (".skribl_flip" if flip else ".skribl_editor"), draft=d["id"]),
                    "line": f"{editor} · saved {ago}" if ago else editor,
                    "keep": keep, "label": f"{keep} {title} in {where}" + (f", saved {ago}" if ago else ""),
                    # The composer's picker (compose.py): a tap opens it over
                    # the composer, to add to the post.
                    "pick_label": f"Use {title}, from {where}" + (f", saved {ago}" if ago else "")})
    return out


def sorted_as(who, args):
    """NEW | MOVING over a person's posts, and what Moving counts over
    (Draw-backs, round two: the owner's "default yes", Nov 30, to the mock):
    (sort, over) as the address asks (?sort=moving&over=week), each word it
    does not know left at its start: New, and what the page's owner picked in
    Settings (Person.moving_over), all time until they pick."""
    from .posts import OVERS
    sort = args.get("sort")
    over = args.get("over")
    own = who.moving_over if who.moving_over in OVERS else "all"
    return (sort if sort in ("new", "moving") else "new"), (over if over in OVERS else own)


def tab_view(who, me, mine, tab, before=None, skribl_blueprint="skribl", sort="new", over="all"):
    """What a tab shows `me` on `who`'s page, a page at a time: {"tab",
    "cards" (Posts, Likes, Bookmarks), "tiles" (Gallery), "drafts" (always
    empty since the Drafts tab moved into the Studio, Dec 12), "next" (the
    cursor of the page after, or None), and for Posts "sort" and "over"
    (sorted_as)}. Likes and Bookmarks are asked only on your own page (the
    caller's to see)."""
    from . import bookmarks, gallery, likes, posts
    out = {"tab": tab, "cards": [], "tiles": [], "drafts": [], "next": None, "sort": sort, "over": over}
    if tab == "posts" and sort == "moving":
        # MOVING: their posts drawn back on most, one page (posts.person_moving_page);
        # the pin is New's, so it does not lead here.
        if not before:
            entries, out["next"] = posts.person_moving_page(who, me, over)
            out["cards"] = posts.cards(entries, me) if entries else []
    elif tab == "posts":
        # PIN THIS POST (pins.py): their pinned post first, on the first page,
        # with "Pinned"; never again further down.
        from .pins import lead
        first = lead(who, me)
        entries, out["next"] = posts.person_page(who, me, before, skip=first["post"].id if first else None)
        if first is not None and not before:
            entries = [first] + list(entries)
        out["cards"] = posts.cards(entries, me) if entries else []
    elif tab == "gallery":
        entries, out["next"] = gallery.person_page(who, me, before)
        # THE EYE on each tile, your own page alone (gallery.tiles).
        out["tiles"] = gallery.tiles(entries, me, eye=mine)
    elif tab == "likes" and mine:
        entries, out["next"] = likes.liked_page(me, before)
        out["cards"] = posts.cards(entries, me) if entries else []
    elif tab == "bookmarks" and mine:
        entries, out["next"] = bookmarks.marked_page(me, before)
        out["cards"] = posts.cards(entries, me) if entries else []
    return out

#: The most a face may weigh on its way here: the Pad's whole payload, its
#: share card and any photo under the drawing included (Skribl's own caps on
#: each part still apply in create_post). Every other request to the site
#: stops at 64 KiB (social.SITE_MAX_BODY).
FACE_MAX_BODY = 16 * 1024 * 1024

#: The notes a profile says once, on the way back from saving (?note=).
NOTES = ("saved", "face", "blink")


def _person_by_handle(handle):
    """The person a handle names, however it is written, or None (a handle
    that could never be one included)."""
    h = (handle or "").strip()
    if not HANDLE_RE.fullmatch(h):
        return None
    return site().session().execute(
        sa.select(Person).where(Person.handle_key == h.lower())).scalar_one_or_none()


def register(bp, skribl_blueprint="skribl"):
    """Add the profile pages to the site's blueprint. `skribl_blueprint` is
    the name Skribl was registered under (init_social's), for the Pad's
    address."""

    def whose(handle):
        """(who, me, mine, blocked_them, refusal): the person a profile's
        address names, as `me` may see them. A refusal is the kind 404: nobody
        by that name, or to anybody else a block they made or a takedown."""
        who = _person_by_handle(handle)
        if who is None:
            # Said back only when it could be a handle: a page must not
            # repeat whatever an address was made to say.
            said = handle if HANDLE_RE.fullmatch(handle or "") else None
            return None, None, False, False, _page("nobody.html", 404, here="nobody", handle=said)
        me = current_person()
        mine = me is not None and me.id == who.id
        # A BLOCK (piece 5): to somebody you blocked, your profile is nobody's,
        # the same page as a handle never made; to you, theirs says you
        # blocked them, with Unblock, and shows nothing they made.
        blocked_them = not mine and i_blocked(me, who)
        if not mine and ((not blocked_them and between(me, who)) or who.taken_down_at is not None):
            # A block they made, or a takedown: nobody's, to anybody else.
            return who, me, False, blocked_them, _page("nobody.html", 404, here="nobody", handle=who.handle)
        return who, me, mine, blocked_them, None

    @bp.get("/@<handle>")
    @_rests()
    def profile(handle):
        """A person's profile: their face drawing itself, their name, handle
        and bio, and their tabs, Posts first."""
        return profile_page(handle, "posts")

    @bp.get("/@<handle>/gallery", defaults={"tab": "gallery"})
    @bp.get("/@<handle>/likes", defaults={"tab": "likes"})
    @bp.get("/@<handle>/bookmarks", defaults={"tab": "bookmarks"})
    @bp.get("/@<handle>/drafts", defaults={"tab": "drafts"})
    @_rests()
    def profile_tab(handle, tab):
        """A person's profile on another of its tabs, at its own address."""
        return profile_page(handle, tab)

    @bp.get("/@<handle>/more")
    @_rests(json_answer=True)
    def profile_more(handle):
        """A tab's first page (a switch), or its next (?before=, Load more):
        {html, next, tab}. The page's own rules: nothing for anybody a
        refusal or a block stands for, and Likes, Bookmarks and Drafts the
        owner's alone."""
        who, me, mine, blocked_them, refusal = whose(handle)
        tab = request.args.get("tab")
        if refusal is not None or blocked_them or tab not in tabs_for(mine):
            return _json_error("gone", 404)
        before = request.args.get("before") or None
        if before and len(before) > 200:
            before = "?"
        sort, over = sorted_as(who, request.args)
        view = tab_view(who, me, mine, tab, before, skribl_blueprint, sort, over)
        html = render_template("social/_profile_panel.html", p=view, who=who, mine=mine, items_only=bool(before))
        resp = jsonify({"html": html, "next": view["next"], "tab": tab})
        # One person's own (Likes, Bookmarks, Drafts), and the viewer's view of anybody:
        # no cache keeps it.
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    def _may_write(me, who):
        from .letters import enabled, pair_ok
        return me is not None and enabled() and pair_ok(me, who)

    def profile_page(handle, tab):
        who, me, mine, blocked_them, refusal = whose(handle)
        if refusal is not None:
            return refusal
        if tab == "drafts" and mine:
            # THE DRAFTS TAB MOVED INTO THE STUDIO (the owner's "All yes",
            # Dec 12): its old address, on your own page, goes there.
            return redirect(url_for("social.studio"), 302)
        if tab not in tabs_for(mine):
            # LIKES, BOOKMARKS AND DRAFTS ARE YOURS ALONE: anybody else
            # (signed out too) is sent to the person's page, which shows none
            # of them.
            return redirect(profile_url(who.handle), 302)
        note = request.args.get("note") if mine else None
        # FOLLOWS: the counts on every profile, counted for whoever looks
        # (the quick-patterns mock's A), none on somebody you blocked, whose
        # page shows nothing of theirs; on somebody else's page whether you
        # follow them; on your own, who follows you and whom you follow, the
        # lists your counts open, for your eyes and nobody else's.
        from .follows import counts, for_owner, is_following
        fo_n = counts(me, who) if not blocked_them else None
        # MUTES (C): their page is what you go to, so it stays; to you alone it
        # says "You muted Theo · Unmute", and its ⋯ says Unmute.
        from .mutes import i_muted
        # THE TABS (the map's step 4): the chosen one's first page; nothing
        # of theirs on somebody you blocked. Each tab's own address.
        here_url = tab_url(who.handle, tab)
        tabs = [(t, TAB_NAMES[t], tab_url(who.handle, t)) for t in tabs_for(mine)]
        sort, over = sorted_as(who, request.args)
        view = None if blocked_them else tab_view(who, me, mine, tab, None, skribl_blueprint, sort, over)
        # Your own profile is You's page; somebody else's is none of the
        # bar's places, so no tab says it is. The page's token for everybody:
        # Report is anybody's, Block anybody's signed in (piece 5).
        return _page("profile.html", here="you" if mine else "profile", who=who, mine=mine,
                     blocked_them=blocked_them,
                     following=not mine and not blocked_them and is_following(me, who),
                     # FOLLOW BACK: they follow you (Talking, mocked, the owner's "all yes").
                     follows_you=bool(me) and not mine and not blocked_them and is_following(who, me),
                     muted=not mine and not blocked_them and i_muted(me, who),
                     # WRITE beside Following, only where you follow each
                     # other (drawn letters, the mock's choice 1 and 3).
                     can_write=not mine and not blocked_them and _may_write(me, who),
                     fo_n=fo_n, fl=for_owner(me, fo_n) if mine else None,
                     tab=tab, tabs=tabs, p=view,
                     signin_here=url_for("social.signin", next=here_url),
                     share_url=public_origin() + profile_url(who.handle),
                     canonical=public_origin() + here_url,
                     token=csrf_token(),
                     note=note if note in NOTES else None,
                     face_compose=(url_for(skribl_blueprint + ".skribl_editor", compose=1, face=1)
                                   if mine else None))

    @bp.get("/you/page")
    @_rests()
    def your_page():
        """Your page, whoever you are: your profile, or Sign in first and then your profile."""
        # WHERE SKRIBL'S LIBRARY GOES AT THE SITE'S OWN ADDRESS (the cohesion
        # review's second decision, the owner's "All yes", Dec 9; app.py
        # _site_brand): the ☰'s "Your page" and Skribl's /library come here,
        # which knows nobody's handle before the person is known. Signed out,
        # Sign in brings you back here, and so to your page.
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=request.path), 303)
        return redirect(url_for("social.profile", handle=me.handle), 303)

    @bp.get("/you/edit")
    @_rests()
    def edit_profile():
        """Edit profile: your name, a few lines about you and your link."""
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=request.path), 303)
        row = site().session().get(Person, me.id)
        return _page("edit.html", here="you", who=row, form_name=row.display_name,
                     form_bio=row.bio or "", form_link=row.link or "", errors={}, token=csrf_token(), sign=standing(row))

    @bp.post("/you/edit")
    @_rests()
    def edit_profile_save():
        """Save your name, bio and link, or say kindly what to change."""
        if not origin_ok() or not token_ok():
            return _page("stale.html", 403, here="stale", hide_nav=True)
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=url_for("social.edit_profile")), 303)
        if over("profile-edit", "person|" + me.public_id):
            return _page("limited.html", 429, here="limited", hide_nav=True)
        raw_name, raw_bio, raw_link = request.form.get("name"), request.form.get("bio"), request.form.get("link")
        name, name_err = check_name(raw_name)
        bio, bio_err = check_bio(raw_bio)
        link, link_err = check_link(raw_link)
        errors = {k: v for k, v in (("name", name_err), ("bio", bio_err), ("link", link_err)) if v}
        sess = site().session()
        row = sess.get(Person, me.id)
        if errors:
            # What they typed comes back as they typed it, with what to
            # change said under its field.
            return _page("edit.html", 400, here="you", who=row,
                         form_name=raw_name if isinstance(raw_name, str) else "",
                         form_bio=raw_bio if isinstance(raw_bio, str) else "",
                         form_link=raw_link if isinstance(raw_link, str) else "", errors=errors,
                         token=csrf_token(), sign=standing(row))
        row.display_name, row.bio, row.link = name, bio, link
        # The ways they are found (finding people), written again with the
        # name: its new words find them, and its old ones never again.
        from .people import write_words
        write_words(row)
        sess.flush()
        return redirect(profile_url(row.handle) + "?note=saved", 303)

    @bp.post("/you/face")
    @_rests(json_answer=True)
    def face_save():
        """Keep the drawing the Pad's face mode handed back as your face: a
        skribl, posted unlisted, its id on your row, in one commit; the old
        face deleted (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("face", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        payload = body.get("payload") if isinstance(body, dict) else None
        if not isinstance(payload, dict):
            return _json_error("no_face", 400)
        from skribl import SkriblRejected, SkriblUnavailable, create_post
        sess = site().session()
        row = sess.get(Person, me.id)
        drawing = dict(payload)
        # A FACE IS NOBODY'S GALLERY POST, whatever the payload says: unlisted
        # (reachable by its own link, listed nowhere), titled as a face, no
        # caption. The Pad's face mode asks none of these; a body can say
        # anything, so they are set here, not trusted.
        drawing["visibility"] = "unlisted"
        drawing["title"] = f"{row.display_name}’s face"
        drawing["caption"] = ""
        # A FACE CARRIES NO PHOTO (Trace a photo, the owner's yes, Nov 11):
        # in the Pad's face mode a photo is a guide to trace, and the Pad
        # leaves it out of the drawing and its card. One sent anyway is
        # dropped here, from every frame and the legacy mirror, so a face is
        # the person's own lines. (The card is the browser's picture, as
        # every skribl's is.)
        drawing["photo"] = None
        if isinstance(drawing.get("frames"), list):
            drawing["frames"] = [dict(f, photo=None) if isinstance(f, dict) else f
                                 for f in drawing["frames"]]
        try:
            made = create_post(drawing, author_id=row.public_id)
        except SkriblRejected as exc:
            return _json_error("rejected", exc.status if 400 <= exc.status < 500 else 400,
                               message=exc.message)
        except SkriblUnavailable:
            return _json_error("busy", 503)
        old = row.face_id
        row.face_id = made.public_id
        row.face_w = made.post.canvas_w
        row.face_h = made.post.canvas_h
        sess.flush()
        if old and old != made.public_id:
            drop_face(row.public_id, old)
        # THE EYES DRAWN CLOSED OVER IT (blink.py) are of one face. One they only
        # added to brings its own along, moved with it (profile.js); a new one
        # starts with its eyes open.
        blinks = blink.check(body.get("blink"), row.face_w, row.face_h)
        if blinks:
            blink.keep(row.id, made.public_id, blinks)
        else:
            blink.drop(row.id)
        return jsonify({"ok": True, "face": made.public_id,
                        "go": profile_url(row.handle) + "?note=face"})

    @bp.post("/you/signature")
    @_rests(json_answer=True)
    def signature_save():
        """YOUR NAME, AS YOU SIGNED IT (the signature, Dec 28; signature.py): {"name": what is kept of one (its header), or null, and you are
        written in the Skribl hand again}: the answer says how it stands now and what there `was`, to be put back; or {"later": true}, asked
        and not now. It is on everything you have posted with words from the next page on, and off it: a drawing has its maker's name as it
        is now."""
        from . import signature as names
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("signature", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        body = body if isinstance(body, dict) else {}
        if body.get("later") is True:
            names.asked(me)
            return jsonify({"ok": True})
        name = names.check(body.get("name"))
        if "name" not in body or name is None and body["name"] is not None:
            return _json_error("bad", 400)
        was = names.keep(me.id, name) if name else names.signed_as(me.id)
        if not name:
            names.drop(me.id)
        names.asked(me)
        return jsonify({"ok": True, **names.standing(me), "was": json.loads(was) if was else None})

    @bp.post("/you/face-blink")
    @_rests(json_answer=True)
    def face_blink():
        """YOUR FACE BLINKS (moving profile pictures, Dec 31; blink.py): {"face":
        the one it was drawn over, "blink": what was drawn}, or "blink" null, and
        its eyes stay open. The answer says where to look at it."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("blink", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        body = body if isinstance(body, dict) else {}
        row = site().session().get(Person, me.id)
        if not row.face_id or body.get("face") != row.face_id:
            # (Another face since, on another page of theirs: these eyes are not its.)
            return _json_error("another", 409)
        if body.get("blink", 0) is None:
            blink.drop(row.id)
            return jsonify({"ok": True, "go": profile_url(row.handle)})
        kept = blink.check(body.get("blink"), row.face_w, row.face_h)
        if kept is None:
            return _json_error("bad", 400)
        blink.keep(row.id, row.face_id, kept)
        return jsonify({"ok": True, "go": profile_url(row.handle) + "?note=blink"})

    @bp.post("/you/face-pace")
    def face_pace():
        """HOW FAST YOUR PROFILE PICTURE DRAWS (the owner, Dec 21: "Also add
        choose how fast your profile pic draws"; to 2, 3 or 5 seconds,
        everybody starting at 3, "Your picks!"): {"secs": one of FACE_SECS},
        kept with the account, not the drawing, so a new face keeps it; where
        everybody starts is kept as None."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        want = body.get("secs") if isinstance(body, dict) else None
        if type(want) is not int or want not in FACE_SECS:
            return _json_error("bad", 400)
        sess = site().session()
        sess.get(Person, me.id).face_secs = None if want == FACE_SECS_FIRST else want
        sess.flush()
        return jsonify({"ok": True, "secs": want})

    return bp
