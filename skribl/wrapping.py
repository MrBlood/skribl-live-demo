"""Wrap it again: a posted drawing's wrap, changed by its author.

THE OWNER, Dec 2 (DECISIONS.md, "Wrap, mocked", answer 11): "Wrap it again",
the first line of your own post's menu, opens the drawing in the editor it was
made in with the Post sheet wrap-only, and "Save the wrap" changes what shows
before Play, everywhere at once; the drawing, its title, caption and everything
people gave it stay as they are. The owner's two 194-page Flips are the first
to want it.

WHAT CHANGES, AND WHERE IT IS KEPT
  * The wrap itself, `wrap` in the stored drawing: `{ "at": n }` (the Pad: how
    many of its points show, ending a line) or `{ "page": i }` (Flip), or no
    `wrap` at all (the end, or the poster page). Since Wrap, step 2, either may
    come with `"paper": { "see": 0..100, "ready": <name> }` (or the paper
    alone, over the end or the poster page): the drawing's wrapping paper,
    whose picture is kept beside it (skribl/papers.py), sent as `paper`. Checked against the drawing
    as stored, so a wrap that is not a moment or a page of THIS drawing is
    refused. The link page reads it from the drawing it plays.
  * The two pictures, in the drawing's row of skribl_post_pictures (#1202,
    skribl/pictures.py): every tile, card, face and unfurl reads them from
    there. The row is the truth from then on; the copies inside the stored
    drawing, made at post time, are left as they were (on a store that keeps
    pictures outside the database, writing a data URL back into the drawing
    would break the rule that its media lives outside), and nothing reads
    them while the row is there. A drawing with no row yet gets one.

WHO MAY: whoever may delete the post (deletion.py _authorised_post: its
author, or the anonymous author's key). Anyone else learns nothing: the same
"not found" as for a post that is not there.

Flushes; never commits (the host commits, as for every route of Skribl's).
"""
from .core import MAX_CARD_BYTES
from .deletion import SkriblRefused, _authorised_post
from .models import SkriblPost, SkriblPostPicture, session
from .papers import papers_ready, set_paper
from .pictures import pictures_ready
from .validation import MAX_IMAGE_BYTES, _validate_media_data_url


def _strokes(payload):
    frames = payload.get("frames")
    if isinstance(frames, list) and frames and isinstance(frames[0], dict):
        pts = frames[0].get("strokes")
    else:
        pts = payload.get("strokes")
    return pts if isinstance(pts, list) else []


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


# SKRIBL'S OWN PAPERS, in the shelf's order, by the names the sheet says
# (skribl/static/papers/<name>.webp, each drawn through the real Pad and shown
# to the owner; Blooby stars, Hearts and Kraft with string joined the shelf
# on Dec 3: "I like your choices"). The Post sheet's tiles are made from this
# (the `skribl_papers` the templates see); lib/wrappaper.js's READY is the
# same list, and verify_wrappaper holds the two together.
READY_PAPERS = {"confetti": "Confetti", "stars": "Stars", "plaid": "Plaid",
                "blooby": "Blooby stars", "hearts": "Hearts", "kraft": "Kraft with string"}

# HOW THE PAPER COMES OFF ("Wrap, mocked", 5): the artist's pick, Peel until
# they choose, so a paper that names none comes off by peeling and a post
# carries `off` only for the other three (lib/wrappaper.js json(); the link
# page's lib/wrapopen.js plays it).
PAPER_OFF = ("lift", "slide", "peel", "unwrap")


def check_paper(paper):
    """A wrap's paper as it will be stored: `{ "see": n }` with `"ready"` when
    it is one of Skribl's own, and `"off"` when it comes off other than by
    peeling; SkriblRefused for anything else."""
    if (not isinstance(paper, dict) or not paper or not set(paper) <= {"see", "ready", "off"}
            or not _is_int(paper.get("see", 0)) or not 0 <= paper.get("see", 0) <= 100
            or ("ready" in paper and (not isinstance(paper["ready"], str)
                                      or paper["ready"] not in READY_PAPERS))
            or ("off" in paper and paper["off"] not in PAPER_OFF)):
        raise SkriblRefused("A wrap's paper says how see-through it is (0 to 100), and how it comes off.")
    out = {"see": paper.get("see", 0)}
    if "ready" in paper:
        out["ready"] = paper["ready"]
    if paper.get("off", "peel") != "peel":
        out["off"] = paper["off"]
    return out


def check_wrap(payload, wrap):
    """The wrap as it will be stored, or None for no wrap; SkriblRefused for
    one that is not a moment or a page of this drawing, or a paper that is
    not one."""
    if wrap is None:
        return None
    if (not isinstance(wrap, dict) or not wrap or not set(wrap) <= {"at", "page", "paper"}
            or ("at" in wrap and "page" in wrap)):
        raise SkriblRefused("A wrap is a moment ('at') or a page ('page'), and its paper.")
    out = {"paper": check_paper(wrap["paper"])} if "paper" in wrap else {}
    frames = payload.get("frames") if isinstance(payload.get("frames"), list) else []
    flip = payload.get("playbackMode") == "flip" or len(frames) > 1
    if "page" in wrap:
        page = wrap["page"]
        if not flip or not _is_int(page) or not 0 <= page < len(frames):
            raise SkriblRefused("That page is not a page of this drawing.")
        out = {"page": page, **out}
    if "at" in wrap:
        at, pts = wrap["at"], _strokes(payload)
        if (flip or not _is_int(at) or not 0 < at < len(pts)
                or not isinstance(pts[at], dict) or not pts[at].get("start")):
            raise SkriblRefused("That moment is not the end of a line in this drawing.")
        out = {"at": at, **out}
    return out


def set_post_wrap(public_id, wrap, card, small=None, *, paper=None, author_id=None, delete_token=None):
    """Change a posted drawing's wrap and its two pictures, and its paper's
    picture (`paper`, with a wrap in paper; none without). Returns the wrap as
    stored (None: no wrap)."""
    # The pictures are checked before the lookup, as set_post_visibility checks
    # its value: a bad request fails the same way whether or not the post is there.
    for value, label in ((card, "thumbnail"), (small, "thumbnailSmall")):
        if label == "thumbnail" and not value:
            raise SkriblRefused("The wrap's picture is missing.")
        err = _validate_media_data_url(value, "image", MAX_CARD_BYTES, label)
        if err:
            raise SkriblRefused(err)
    if paper is not None:
        err = _validate_media_data_url(paper, "image", MAX_IMAGE_BYTES, "paper")
        if err:
            raise SkriblRefused(err)
    post = _authorised_post(public_id, author_id, True, delete_token)
    if post.visibility == SkriblPost.WITHHELD:
        raise SkriblRefused("This Skribl was withdrawn by the site, so its wrap can't be changed.")
    # Refused before anything is changed: a refusal answers 400, and the host
    # commits what a 4xx request flushed.
    if not pictures_ready():
        raise SkriblRefused("This site keeps no pictures beside its drawings yet, so a wrap can't be changed here.")
    payload = post.payload_json if isinstance(post.payload_json, dict) else {}
    stored = check_wrap(payload, wrap)
    if bool(stored and "paper" in stored) != bool(paper):
        raise SkriblRefused("A wrap in paper comes with the paper's picture, and only then.")
    if stored and "paper" in stored and not papers_ready():
        raise SkriblRefused("This site keeps no wrapping paper beside its drawings yet.")
    if stored != payload.get("wrap"):
        changed = dict(payload)      # a new object, so the JSON column knows it changed
        if stored is None:
            changed.pop("wrap", None)
        else:
            changed["wrap"] = stored
        post.payload_json = changed
    s = session()
    row = s.get(SkriblPostPicture, post.id)
    if row is None:
        s.add(SkriblPostPicture(post_id=post.id, card=card, small=small or None))
    else:
        row.card, row.small = card, small or None
    set_paper(post.id, paper)
    s.flush()
    return stored
