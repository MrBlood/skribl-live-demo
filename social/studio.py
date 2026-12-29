"""THE STUDIO (the owner's big idea, Dec 12 evening: "We're artists first. We
need to create a world away from the social media part, where artists can be
alone creating art... You're safe from the masses, until you're ready").
DECISIONS.md, "The Studio, the owner's big idea", has the owner's words, the
two rounds of mocks and their "All yes"; docs/SOCIAL-SITE.md section 109 is
what this page is.

ONE PERSON'S OWN, AND NOBODY ELSE'S. /studio is the signed-in person's: there
is no address for anybody else's, and signed out it is the way in (Sign in,
coming back here). Its works in progress are Skribl's drafts (list_drafts, the
seam the Drafts tab read before it moved in here), never a post; its Released
is what they put out as art (their Gallery tab's own read, gallery.person_page,
mine), the drawings they hid from the Gallery among them, since it is theirs.

C, THE EASEL (round one's pick): the piece last saved stands big at the top,
played by Skribl's own in-post player from its own payload (studio.js, as the
composer plays a draft), its title, when it was started, and Keep drawing,
which opens it in the editor that made it (?draft=<id>, the editors' own
hand-off); then the rest of the work in progress on the Gallery's wall ("Also
working on"), then Released, then Make's Draw and Flip ("Start something").
Empty, Draw and Flip come first, with one quiet line. Quiet: no counts, no
bell, and an arrow that goes back where you came from; and Blooby's own bar
(the owner's yes, Dec 13: "artist only, but ... be a part of blooby"), so it
is never a dead end.
"""
import re

import sqlalchemy as sa
from flask import jsonify, make_response, redirect, render_template, request, url_for

from .accounts import _json_error, _page, _rests
from .security import current_person, is_https, origin_ok, over, site, token_ok


#: Released, a page at a time: the newest art, then Load more for the rest,
#: here in the Studio (the one Studio's shelf, the owner's "Yes", Dec 13: the
#: Library's list, every posted drawing, moves in; no "See all" off to the
#: Gallery tab).
RELEASED = 24

#: THE SEARCH (the one Studio's shelf): it shows once there are more than this
#: many pieces, work in progress and released together, or with a search on.
FIND_FROM = 12

#: A search looks through the newest this many released pieces, and every
#: piece in progress, by name and by what is written on the back of them (the
#: owner's "All yes", Dec 29: "let the Studio's search look through your
#: words").
FIND_MAX = 400


def _named(name, q):
    """Whether a piece's name holds the words looked for, whatever their
    capitals and their accents."""
    from skribl import any_accent
    return re.search(any_accent(q), name or "") is not None


def _says(text, q):
    """A tile's line for a piece found by its words and not by its name: the
    line of them that holds `q`, as Search shows it, so nobody wonders why it
    is there."""
    from skribl import bloob_line
    line = bloob_line(text, q)
    return "\u201c" + " ".join((line["before"] + line["said"] + line["after"]).split()) + "\u201d"


def _ago(when):
    from .profiles import saved_ago
    return saved_ago(when) if when else None


def _iso(v):
    from .profiles import _iso as iso
    return iso(v)


def aspect(thumbnail):
    """THE EASEL'S SHAPE FROM THE FIRST PAINT: a draft's small picture is its
    canvas, made smaller (the editors' own, editor_menu.js), so its width and
    height are the drawing's shape. Read off the picture's own header (PNG,
    JPEG or WebP, the three the editors make and drafts.py lets in), as "w /
    h" for CSS; the Pad's own 4 / 3 when it cannot be read. The player shapes
    its box to the drawing once it has it; this holds that shape before, so
    nothing moves when it does."""
    import base64
    import binascii
    import struct
    try:
        head, _, data = str(thumbnail or "").partition(",")
        raw = base64.b64decode(data[:4096] + "=" * (-len(data[:4096]) % 4), validate=False)
    except (binascii.Error, ValueError):
        return "4 / 3"
    w = h = 0
    try:
        if raw[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", raw[16:24])
        elif raw[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(raw):
                if raw[i] != 0xFF:
                    i += 1
                    continue
                marker, size = raw[i + 1], struct.unpack(">H", raw[i + 2:i + 4])[0]
                if marker in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", raw[i + 5:i + 9])
                    break
                i += 2 + size
        elif raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
            kind = raw[12:16]
            if kind == b"VP8 ":
                w, h = (struct.unpack("<H", raw[26:28])[0] & 0x3FFF), (struct.unpack("<H", raw[28:30])[0] & 0x3FFF)
            elif kind == b"VP8L":
                b = raw[21:25]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            elif kind == b"VP8X":
                w = 1 + int.from_bytes(raw[24:27], "little")
                h = 1 + int.from_bytes(raw[27:30], "little")
    except (IndexError, struct.error):
        w = h = 0
    if not (w > 0 and h > 0) or not (0.25 <= w / h <= 4):
        return "4 / 3"
    return f"{w} / {h}"


#: How near the limit the Studio says how many drafts there are: ten short of it (M4, the owner's "Yes", Dec 19).
ROOM_NEAR = 10


def room_left(have):
    """THE ROOM LEFT (M4, the owner's "Yes" to "92 of 100 drafts", Dec 19):
    {have, most, near_at, near, full}. The Studio keeps no counts (the one Studio's
    mock), so it says how many only from ten short of the limit (skribl's
    max_drafts, its seam), quietly beside the shelf's heading, and at the
    limit says what makes room."""
    from skribl import max_drafts
    most = max_drafts()
    return {"have": have, "most": most, "near_at": most - ROOM_NEAR, "near": have >= most - ROOM_NEAR, "full": have >= most}


def works(me, skribl_blueprint="skribl"):
    """The person's works in progress, newest saved first: each {id, kind,
    title, thumbnail, url (the editor that made it, ?draft=<id>), release
    (the same, its Post sheet up: &release=1), line, began, label (a screen
    reader's words for the link), ar (its shape)}. Their drafts, as the
    Drafts tab listed them (profiles.draft_tiles), with when each was started
    and what its line knows (skribl.list_drafts "line", THE SITTINGS, round
    two's "All yes"): a tile's line "3 sittings · 52 min" and the easel's
    "Started 3 weeks ago · 9 sittings" where the takes were kept, a Flip's
    tile "3 sittings · 3 pages" (M4); otherwise "Pad · saved 2 hours ago"
    and "Started 3 weeks ago" (a draft saved before the takes were)."""
    from skribl import list_drafts
    from .gallery import duration_words
    from .profiles import draft_tiles
    listed = {d["id"]: d for d in list_drafts(me.public_id)}
    out = []
    for d in draft_tiles(me, skribl_blueprint):
        meta = listed.get(d["id"]) or {}
        began = _ago(_iso(meta.get("createdAt")))
        began = f"Started {began}" if began else "Started"
        line = meta.get("line") or {}
        n, drawn, pages = line.get("sittings"), line.get("drawn"), line.get("pages")
        tile, easel_line = d["line"], began
        if isinstance(n, int) and n > 0:
            sat = f"{n} sitting" + ("" if n == 1 else "s")
            # ...and how long, or a Flip's pages (M4, the owner's "Yes", Dec 19): "3 sittings · 3 pages".
            more = (duration_words(drawn) if isinstance(drawn, int) and drawn > 0
                    else f"{pages} page" + ("" if pages == 1 else "s") if isinstance(pages, int) and pages > 0 else "")
            tile = sat + (f" · {more}" if more else "")
            easel_line = f"{began} · {sat}"
        # RELEASE (round two, "All yes"): the same editor, the Post sheet up on Post as art
        # (&release=1, lib/savedrafts.js), and what it posts lets this draft go (posts.py).
        # What its pill hears from the server (studio.js): over how long it was made.
        told = {"over": line["over"]} if isinstance(line.get("over"), int) else {}
        # AND WHERE EACH SITTING BEGAN (watching the sittings, on the easel: the owner's "Yes" to a released
        # piece's line on a piece in progress, Dec 13 evening): places in the replay, never when.
        if (isinstance(line.get("begins"), list) and all(isinstance(v, int) for v in line["begins"])
                and isinstance(line.get("play"), int) and line["play"] > 0):
            told.update(begins=line["begins"], play=line["play"])
        # A, THE EASEL TAKES ANY PIECE (the owner's "A on th easel", Dec 13): a tile shows its piece, on the easel
        # (a desk) or in the sheet (a phone), so it is named for the piece; Keep drawing keeps "Keep drawing …".
        out.append(dict(d, line=tile, began=easel_line, told=told, ar=aspect(d.get("thumbnail")),
                        tile_label=f"{d['title']}, {tile}",
                        release=d["url"] + "&release=1", release_label=f"Release {d['title']}"))
    return out


def released(me, before=None, q=""):
    """What the person put out as art, newest first: their Gallery tab's tiles
    WITH ITS EYE (the one Studio's shelf, the owner's "Yes", Dec 13: one tap
    hides a drawing from the Gallery, and a hidden one fades and says Hidden,
    as on the tab; the Library's own switch, moved in), each with its line,
    "Released 3 days ago", in the drafts' own words for a time (the time it
    took to draw stays on the drawing itself: a tile's line has room for one
    fact); and the next page's cursor, or None. With `q`, the ones whose name
    or whose own words hold it (words just for their maker too: these are
    theirs), among the newest FIND_MAX, and no next page."""
    from . import gallery
    entries, nxt = gallery.person_page(me, me, None if q else before, limit=FIND_MAX if q else RELEASED)
    tiles = gallery.tiles(entries, me, eye=True) if entries else []
    said = {}
    if q:
        from skribl import search_bloobs
        found = search_bloobs(q, viewer_id=me.public_id, link_only=True)
        said = dict(site().session().execute(sa.select(found.c.skribl_id, found.c.text).where(
            found.c.skribl_id.in_([t["sk"]["id"] for t in tiles]))).all()) if tiles else {}
        nxt = None
    out = []
    for t in tiles:
        named, words = not q or _named(t.get("title") or t.get("what"), q), said.get(t["sk"]["id"])
        if named or words:
            ago = _ago(t.get("at"))
            t["line"] = _says(words, q) if not named else f"Released {ago}" if ago else "Released"
            out.append(t)
    return out, nxt


def piece(me, kind, key):
    """ONE RELEASED PIECE FOR THE STUDIO'S PLAYER (the one Studio, the owner's
    "Yes" to the player, Dec 13): on a phone it grows out of its tile and plays
    over the shelf; on a desk it plays on the stage beside it (studio.js). Its
    card (posts.cards, the one a post's own page plays) and its words, or None:
    yours alone (a post of yours, `kind` "p", or a drawing of yours shown
    outside a post, "s"), never anybody else's, nothing taken down, nothing
    whose drawing Skribl no longer gives."""
    from datetime import datetime

    import sqlalchemy as sa

    from .models import Post, as_utc
    from .posts import _entry, bloob, cards
    from .security import site
    entry = None
    if kind == "p":
        post = site().session().execute(sa.select(Post).where(Post.public_id == key, Post.person_id == me.id)
                                        ).scalar_one_or_none()
        if post is not None and post.taken_down_at is None:
            entry = _entry(post, me)
    elif kind == "s":
        got = bloob(key, me)
        if got is not None and got[1].id == me.id:
            sk, who = got
            entry = {"kind": "s", "at": as_utc(datetime.fromisoformat(sk["created_at"])), "key": "s" + sk["id"],
                     "sk": sk, "who": who}
    card = (cards([entry], me) or [None])[0] if entry else None
    if not card or not card.get("sk") or card.get("down"):
        return None
    if kind == "p":
        where = "not in your Gallery" if getattr(card["post"], "gallery_hidden_at", None) else "in your Gallery"
    else:
        where = "in your Gallery" if card["sk"].get("visibility") == "public" else "link only"
    ago = _ago(entry["at"])
    title = card.get("title") or (getattr(card["post"], "words", "") or "").split("\n", 1)[0].strip() or "Untitled"
    # ITS ⋯ (the one Studio's third answer): the post's own Edit (a post's alone), its Delete, and whether it is in
    # your Gallery, for Hide from your Gallery and Show in your Gallery (the tile's own eye does the telling).
    from flask import url_for
    edit = url_for("social.post_edit_info", public_id=card["post"].public_id) if kind == "p" else None
    return card, {"title": title, "line": (f"Released {ago}" if ago else "Released") + " · " + where,
                  "edit": edit, "delete": card.get("delete"), "hidden": where != "in your Gallery"}


#: WHAT SKRIBL'S OLD APP SENDS ALONG (skribl/moving.py; the owner's yes,
#: Dec 13: the old icon's "Bring my drawings"): its token, at most this long,
#: kept through signing in for half an hour in a cookie of the Studio's own.
BRING_MAX = 8192
BRING_COOKIE = "social_bring"
BRING_AGE = 30 * 60


def _coming(token, skribl_blueprint):
    """What the token brings, for the Studio to ask about once: {"items": [{title,
    what, pic}], "posts": n, "drafts": n}; {"gone": True} where it is not one or
    has run out; None where everything in it has come already."""
    from skribl import moving_read
    got = moving_read(token)
    if got is None:
        return {"gone": True}
    if not got["posts"] and not got["drafts"]:
        return None
    # A drawing's picture is its poster cut to its plate, as the site's tiles
    # cut it (_gallery.html plate_frame); a draft's, its own thumbnail.
    items = [{"title": p["title"], "what": "Posted, in the Gallery" if p["visibility"] == "public" else "Posted, link only",
              "pic": url_for(skribl_blueprint + ".skribl_poster", public_id=p["id"], w="s"),
              "plate": {"canvas_w": p.get("canvas_w"), "canvas_h": p.get("canvas_h")}} for p in got["posts"]]
    items += [{"title": d["title"], "what": "A draft", "pic": d.get("thumbnail"), "plate": None} for d in got["drafts"]]
    return {"items": items, "posts": len(got["posts"]), "drafts": len(got["drafts"])}


def register(bp, skribl_blueprint="skribl"):
    """Add the Studio's page to the site's blueprint."""

    @bp.get("/studio")
    @_rests()
    def studio():
        """Your Studio: your work in progress, the piece last saved on the
        easel, and what you have released. Signed out, Sign in, back here.
        ?q= finds pieces by name and by their own words, in progress and
        released alike. ?bring=
        what Skribl's old app sent along, asked about once."""
        me = current_person()
        token = (request.args.get("bring") or "")[:BRING_MAX]
        if me is None:
            resp = redirect(url_for("social.signin", next=url_for("social.studio")), 302)
            if token:
                # THE OLD ICON'S DRAWINGS, KEPT THROUGH SIGNING IN: a token is
                # longer than a way back may be (_safe_next), so it waits here.
                resp.set_cookie(BRING_COOKIE, token, max_age=BRING_AGE, path=url_for("social.studio"),
                                secure=is_https(), httponly=True, samesite="Lax")
            return resp
        held = request.cookies.get(BRING_COOKIE)
        token = token or (held or "")[:BRING_MAX]
        coming = _coming(token, skribl_blueprint) if token else None
        q = (request.args.get("q") or "").strip()[:80]
        mine = works(me, skribl_blueprint)
        room = room_left(len(mine))
        if q:
            from skribl import search_drafts
            said, found = search_drafts(q, me.public_id), []
            for d in mine:
                if _named(d.get("title"), q):
                    found.append(d)
                elif d["id"] in said:
                    line = _says(said[d["id"]], q)
                    found.append(dict(d, line=line, tile_label=f"{d['title']}, {line}"))
            mine = found
        out, nxt = released(me, q=q)
        easel = mine[0] if mine else None
        page = _page("studio.html", here="studio", easel=easel, rest=mine[1:], released=out,
                     next=nxt, more_url=url_for("social.studio_more"), q=q,
                     find=bool(q) or nxt is not None or len(mine) + len(out) > FIND_FROM,
                     profile_url=url_for("social.profile", handle=me.handle),
                     draft_api=(url_for(skribl_blueprint + ".get_saved_draft", draft_id=easel["id"])
                                if easel else None),
                     draw_url=url_for(skribl_blueprint + ".skribl_editor"),
                     flip_url=url_for(skribl_blueprint + ".skribl_flip"),
                     coming=coming, bring_token=token if coming else None,
                     bring_url=url_for("social.studio_bring"), room=room)
        if held is not None:
            page = make_response(page)
            page.delete_cookie(BRING_COOKIE, path=url_for("social.studio"), secure=is_https(), httponly=True,
                               samesite="Lax")
        return page

    @bp.post("/studio/bring")
    @_rests(json_answer=True)
    def studio_bring():
        """Bring what Skribl's old app sent into your Studio (skribl.moving_claim): its drawings become yours, its drafts join yours, as many as fit. {posts, drafts, left}."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        token = body.get("token") if isinstance(body, dict) else None
        from skribl import moving_claim
        got = moving_claim(token if isinstance(token, str) else None, me.public_id)
        if got is None:
            return _json_error("gone", 410)
        resp = jsonify(dict(got, ok=True))
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.get("/studio/piece/<kind>/<key>")
    @_rests(json_answer=True)
    def studio_piece(kind, key):
        """A released piece of yours in the Studio's player: {html, title,
        url}, its own player and line, its words and its two buttons
        (_studio_piece.html). Anything not yours to show here, a kind 404."""
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if kind not in ("p", "s") or not key or len(key) > 64:
            return _json_error("gone", 404)
        got = piece(me, kind, key)
        if got is None:
            return _json_error("gone", 404)
        card, words = got
        from .security import public_origin
        html = render_template("social/_studio_piece.html", c=card, me=me, kind=kind, key=key,
                               share=public_origin() + card["url"], **words)
        resp = jsonify({"html": html, "title": words["title"], "url": card["url"]})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.get("/studio/more")
    @_rests(json_answer=True)
    def studio_more():
        """Released's next page (?before=, its Load more): {html, next}, its
        tiles alone. Yours alone, and kept by no cache."""
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        before = request.args.get("before") or None
        if before and len(before) > 200:
            before = "?"
        out, nxt = released(me, before=before)
        resp = jsonify({"html": render_template("social/_studio_tiles.html", released=out), "next": nxt})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    return bp
