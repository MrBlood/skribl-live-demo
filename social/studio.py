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
from flask import redirect, url_for

from .accounts import _page, _rests
from .security import current_person


#: Released, the first of it: the newest art, as many as the Gallery tab's
#: first page; "See all" opens that tab for the rest.
RELEASED = 12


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


def works(me, skribl_blueprint="skribl"):
    """The person's works in progress, newest saved first: each {id, kind,
    title, thumbnail, url (the editor that made it, ?draft=<id>), release
    (the same, its Post sheet up: &release=1), line, began, label (a screen
    reader's words for the link), ar (its shape)}. Their drafts, as the
    Drafts tab listed them (profiles.draft_tiles), with when each was started
    and what its line knows (skribl.list_drafts "line", THE SITTINGS, round
    two's "All yes"): a tile's line "3 sittings · 52 min" and the easel's
    "Started 3 weeks ago · 9 sittings" where the takes were kept; otherwise
    "Pad · saved 2 hours ago" and "Started 3 weeks ago" (a Flip, and a draft
    saved before the takes were)."""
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
        n, drawn = line.get("sittings"), line.get("drawn")
        tile, easel_line = d["line"], began
        if isinstance(n, int) and n > 0:
            sat = f"{n} sitting" + ("" if n == 1 else "s")
            tile = sat + (f" · {duration_words(drawn)}" if isinstance(drawn, int) and drawn > 0 else "")
            easel_line = f"{began} · {sat}"
        # RELEASE (round two, "All yes"): the same editor, the Post sheet up on Post as art
        # (&release=1, lib/savedrafts.js), and what it posts lets this draft go (posts.py).
        # What its pill hears from the server (studio.js): over how long it was made.
        told = {"over": line["over"]} if isinstance(line.get("over"), int) else {}
        out.append(dict(d, line=tile, began=easel_line, told=told, ar=aspect(d.get("thumbnail")),
                        release=d["url"] + "&release=1", release_label=f"Release {d['title']}"))
    return out


def released(me):
    """What the person put out as art, newest first (their Gallery tab's
    tiles, without its eye: the Studio shows, it does not sort), each with its
    line, "Released 3 days ago", in the drafts' own words for a time (the
    time it took to draw stays on the drawing itself: a tile's line has room
    for one fact); and whether there is more than this page (then "See all"
    opens the Gallery tab)."""
    from . import gallery
    entries, nxt = gallery.person_page(me, me, None, limit=RELEASED)
    tiles = gallery.tiles(entries, me) if entries else []
    for t in tiles:
        ago = _ago(t.get("at"))
        t["line"] = f"Released {ago}" if ago else "Released"
    return tiles, bool(nxt)


def register(bp, skribl_blueprint="skribl"):
    """Add the Studio's page to the site's blueprint."""

    @bp.get("/studio")
    @_rests()
    def studio():
        """Your Studio: your work in progress, the piece last saved on the
        easel, and what you have released. Signed out, Sign in, back here."""
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=url_for("social.studio")), 302)
        mine = works(me, skribl_blueprint)
        out, more = released(me)
        easel = mine[0] if mine else None
        return _page("studio.html", here="studio", easel=easel, rest=mine[1:], released=out,
                     more=more, gallery_url=url_for("social.profile_tab", handle=me.handle, tab="gallery"),
                     profile_url=url_for("social.profile", handle=me.handle),
                     draft_api=(url_for(skribl_blueprint + ".get_saved_draft", draft_id=easel["id"])
                                if easel else None),
                     draw_url=url_for(skribl_blueprint + ".skribl_editor"),
                     flip_url=url_for(skribl_blueprint + ".skribl_flip"))

    return bp
