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
    whose picture is kept beside it (skribl/papers.py), sent as `paper`.
    Since step 3 the paper may say how it comes off (`"off"`) and that it
    draws itself before Play (`"before": "draws"`); one of the artist's own
    that draws itself comes with its recording, sent as `paperDrawing` and
    kept beside it too. Since step 4 a paper may play the gift's tune as it
    comes off (`"tune": true`, written by the server when it keeps one): the
    song is sent as `paperTune` and kept beside the paper (check_tune).
    Checked against the drawing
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
import base64

from .core import MAX_CARD_BYTES
from .deletion import SkriblRefused, _authorised_post, take_newest
from .mediameta import _strip_data_url
from .models import SkriblPost, session
from .papers import GROUND_RE, PAPER_OFF, paper_draws_ready, paper_tune_ready, papers_ready, set_paper
from .pictures import pictures_ready, set_pictures
from .validation import (_MEDIA_DATA_URL_RE, MAX_IMAGE_BYTES, _audio_duration_seconds,
                         _validate_media_data_url, _validate_payload_complexity,
                         _validate_payload_extra, media_refusal)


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

# HOW THE PAPER COMES OFF ("Wrap, mocked", 5): PAPER_OFF, imported above from
# skribl/papers.py, which keeps it beside the paper (`comes_off`).

# BEFORE PLAY ("Wrap, mocked", 6): Still until the artist picks Draws itself,
# so a paper carries `before` only for that one. A paper that draws itself is
# drawn from its own recording when it first comes into view (lib/wrapopen.js):
# a ready-made one from skribl/static/papers/<name>.json, one of the artist's
# own from the recording kept beside the post (skribl/papers.py), on its
# ground, the colour it was drawn on, which the link page shows at once.
PAPER_BEFORE = ("still", "draws")
# The cream every ready-made paper was drawn on (their recordings' own
# background), so the six share one ground.
READY_GROUND = "#f6f2ea"

# THE TUNE'S FADE (the owner's B, Dec 5: "I like the wrapping functions to all
# be on the card"): how long the gift's tune takes to glide into the drawing's
# own music, or with none, how long its end fades, in milliseconds, 0 to 4 s
# (the Post sheet's Fade, under the tune). Kept only with a tune that plays:
# a paper without one has nothing to fade. A post made before it says none,
# and plays as it always did (lib/gifttune.js: 1.8 s over, 1.2 s at its end).
PAPER_FADE_MAX = 4000


def check_paper(paper):
    """A wrap's paper as it will be stored: `{ "see": n }` with `"ready"` when
    it is one of Skribl's own, `"off"` when it comes off other than by
    peeling, `"before": "draws"` when it draws itself before Play, and
    `"fade"` (ms, PAPER_FADE_MAX at most) for how its tune fades;
    SkriblRefused for anything else. A paper may say it plays the gift's tune
    (`"tune": true`, as the link page was handed it); that is the caller's to
    write, and only when the tune itself came and is kept (check_tune), and
    the caller drops `fade` where no tune plays (without_fade)."""
    if (not isinstance(paper, dict) or not paper
            or not set(paper) <= {"see", "ready", "off", "before", "tune", "fade"}
            or ("tune" in paper and paper["tune"] is not True)
            or not _is_int(paper.get("see", 0)) or not 0 <= paper.get("see", 0) <= 100
            or ("ready" in paper and (not isinstance(paper["ready"], str)
                                      or paper["ready"] not in READY_PAPERS))
            or ("off" in paper and paper["off"] not in PAPER_OFF)
            or ("before" in paper and paper["before"] not in PAPER_BEFORE)
            or ("fade" in paper and (not _is_int(paper["fade"]) or not 0 <= paper["fade"] <= PAPER_FADE_MAX))):
        raise SkriblRefused("A wrap's paper says how see-through it is (0 to 100), how it comes off,"
                            " whether it draws itself, and whether it plays a tune and how it fades (0 to 4 s).")
    out = {"see": paper.get("see", 0)}
    if "ready" in paper:
        out["ready"] = paper["ready"]
    if paper.get("off", "peel") != "peel":
        out["off"] = paper["off"]
    if paper.get("before") == "draws":
        out["before"] = "draws"
    if "fade" in paper:
        out["fade"] = paper["fade"]
    return out


def without_fade(paper):
    """A paper as stored (check_paper) that plays no tune: its `fade` dropped,
    since there is nothing to fade."""
    return {k: v for k, v in paper.items() if k != "fade"}


def paper_recording(paper, drawing):
    """(the paper's ground, its recording to keep) for a paper, as stored
    (check_paper), that draws itself: a ready-made one's ground and no
    recording (its own is skribl/static/papers/<name>.json); one of the
    artist's own, its recording as the Pad made it, one page, checked as any
    drawing is, and the colour it was drawn on (white where it says none).
    (None, None) for a paper that is Still. SkriblRefused for a recording
    that is not one; one that is missing makes the paper Still (the caller
    drops `before`), so a post is never refused for it."""
    if not isinstance(paper, dict) or paper.get("before") != "draws":
        return None, None
    if paper.get("ready"):
        return READY_GROUND, None
    if drawing is None:
        return None, None
    frames = drawing.get("frames") if isinstance(drawing, dict) else None
    if (not isinstance(drawing, dict) or drawing.get("playbackMode") == "flip"
            or not isinstance(frames, list) or len(frames) != 1 or not isinstance(frames[0], dict)):
        raise SkriblRefused("A paper that draws itself comes with its recording, one page.")
    # What the paper never plays is not kept: a paper has no sound, and its
    # pictures are the post's. All of them: the Pad that drew it sends the
    # two a draw-back sends (thumbnailOwn, thumbnailTile; the layer is one,
    # the drawing faint under the pen), and those were kept here and served
    # with the recording until Dec 4 (lib/drawpaper.js recordingOf says so).
    drawing = {k: v for k, v in drawing.items() if k != "music" and not k.startswith("thumbnail")}
    drawing["frames"] = frames = [{k: v for k, v in frames[0].items() if k != "music"}]
    error = _validate_payload_complexity(drawing)
    if not error:
        media = media_refusal(drawing)
        error = media[0] if media else _validate_payload_extra(drawing)
    if error:
        raise SkriblRefused(error)
    bg = frames[0].get("background")
    color = bg.get("color") if isinstance(bg, dict) else None
    return (color if isinstance(color, str) and GROUND_RE.match(color) else "#ffffff"), drawing


# THE GIFT'S TUNE (Wrap, step 4; DECISIONS.md, "Wrap, mocked", answers 9 and
# 10): the song a wrap in paper plays as the paper comes off, chosen on the Post
# sheet as a drawing's music is and baked as its posted loop is
# (lib/postedaudio.js: the part chosen, one channel, at most twenty seconds,
# lib/looptrim.js). Its bounds are that loop's: a WAV of twenty seconds at the
# source rate is under two megabytes at 48 kHz, so four is room for any rate a
# browser decodes at and for a compressed one a host sends; and a WAV says its
# length, so one over twenty seconds (and the rounding of its last sample) is
# refused. A compressed one says none cheaply: its bytes are its bound, and the
# players play no more than twenty seconds of any (lib/gifttune.js).
MAX_TUNE_BYTES = 4_000_000
MAX_TUNE_SECONDS = 21


def check_tune(tune, label):
    """The gift's tune as it will be kept: a song, checked as any song a
    drawing carries (its declared type, its container, its bytes), at most
    MAX_TUNE_BYTES and, where its container says, MAX_TUNE_SECONDS, with
    what it says of where and what it was (a file's tags) taken out as a
    drawing's music is (skribl/mediameta.py). SkriblRefused for one that is
    not."""
    err = _validate_media_data_url(tune, "audio", MAX_TUNE_BYTES, label)
    if err is None and tune is None:
        err = f"'{label}' must be a data URL string."
    if err:
        raise SkriblRefused(err)
    m = _MEDIA_DATA_URL_RE.match(tune.strip())
    seconds = _audio_duration_seconds(m.group(2).lower(), base64.b64decode(m.group(3)))
    if seconds is not None and seconds > MAX_TUNE_SECONDS:
        raise SkriblRefused(f"'{label}' is too long for a gift's tune ({int(seconds)}s; limit 20s).")
    return _strip_data_url(tune.strip(), "music")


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


def set_post_wrap(public_id, wrap, card, small=None, *, large=None, paper=None, paper_drawing=None,
                  paper_tune=None, author_id=None, delete_token=None):
    """Change a posted drawing's wrap and its pictures, and its paper's
    picture (`paper`, with a wrap in paper; none without), for one of the
    artist's own papers that draws itself its recording (`paper_drawing`),
    and the gift's tune (`paper_tune`, with a wrap in paper; a wrap sent
    without one plays none). Returns the wrap as stored (None: no wrap).

    `large`, THE SHARP ONE (pictures.py): the drawing alone as its new card
    shows it. It is replaced with the card, and a wrap sent without one keeps
    none, since the old one shows the old wrap; one that fails its check is
    none, never a refusal (pictures.clean_sharp): the drawing rests on its
    card."""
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
    if paper_tune is not None:
        paper_tune = check_tune(paper_tune, "paperTune")
    post = take_newest(_authorised_post(public_id, author_id, True, delete_token))
    # A DRAWING THAT HAS BEEN CHANGED SINCE, in another tab: these pictures are of it as
    # it was. Put on the version that is gone, the wrap was answered as saved and seen
    # by nobody (until Jan 1).
    if post.replaced_by or post.public_id != public_id:
        raise SkriblRefused("This drawing has been changed since you opened it. Open it again to wrap it.")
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
    if paper_tune and not (stored and "paper" in stored):
        raise SkriblRefused("A gift's tune comes with a wrap in paper.")
    ground, recording = paper_recording(stored and stored.get("paper"), paper_drawing)
    if stored and "paper" in stored and stored["paper"].get("before") and (not ground or not paper_draws_ready()):
        # Nothing to draw it from here (no recording came, or this site keeps
        # none): it is Still.
        stored = {**stored, "paper": {k: v for k, v in stored["paper"].items() if k != "before"}}
        ground = recording = None
    # The gift's tune: the paper plays it where it came and this site keeps it;
    # its fade goes with it.
    if not (paper_tune and paper_tune_ready()):
        paper_tune = None
        if stored and "paper" in stored and "fade" in stored["paper"]:
            stored = {**stored, "paper": without_fade(stored["paper"])}
    else:
        stored = {**stored, "paper": {**stored["paper"], "tune": True}}
    if stored != payload.get("wrap"):
        changed = dict(payload)      # a new object, so the JSON column knows it changed
        if stored is None:
            changed.pop("wrap", None)
        else:
            changed["wrap"] = stored
        post.payload_json = changed
    s = session()
    set_pictures(post.id, card, small, large)
    set_paper(post.id, paper, ground=ground, drawing=recording, stored=stored and stored.get("paper"),
              tune=paper_tune)
    s.flush()
    return stored
