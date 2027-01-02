"""Payload validation: media data URLs, and structural complexity limits.

Moved verbatim from app.py. No database or Flask coupling here at all.
"""
import base64
import json
import math
import re

from .core import MAX_CARD_BYTES, _DATA_URL_IMAGE_RE, _DATA_URL_SHARP_RE, _env_int

def _decode_data_url_image(data_url, sharp=False):
    # Returns (raw_bytes, mimetype) for a PNG or JPEG data URL, or None if the
    # value is missing/malformed/an unsupported type (webp, gif, svg, …) so the
    # caller falls back to the static card. `sharp`: a WebP one too, the
    # player's sharp picture (skribl/pictures.py), which no unfurl is given.
    if not isinstance(data_url, str):
        return None
    m = (_DATA_URL_SHARP_RE if sharp else _DATA_URL_IMAGE_RE).match(data_url.strip())
    if not m:
        return None
    try:
        raw = base64.b64decode(m.group(2), validate=True)
    except Exception:
        return None
    return raw, "image/" + m.group(1)


def _decode_data_url_audio(data_url):
    # Returns (raw_bytes, mimetype) for a song kept as a data URL (the gift's
    # tune, skribl/papers.py), of a type a post may carry, or None for anything
    # else, so the caller answers 404.
    if not isinstance(data_url, str):
        return None
    m = _MEDIA_DATA_URL_RE.match(data_url.strip())
    if not m or m.group(1).lower() != "audio" or m.group(2).lower() not in ALLOWED_AUDIO_SUBTYPES:
        return None
    try:
        raw = base64.b64decode(m.group(3), validate=True)
    except Exception:
        return None
    return (raw, "audio/" + m.group(2).lower()) if raw else None


def _payload_has_audio(payload):
    # Whether a posted Skribl carries actual audio bytes. Frame-aware: audio lives
    # at the top level on a legacy Skribl, or inside a frame on a frame-format one
    # (a classic Skribl is a 1-frame Skribl). A settings-only/empty music dict
    # ({}) doesn't count. Pure + import-light so it can be unit-tested headless.
    if not isinstance(payload, dict):
        return False
    music = payload.get("music")
    if not isinstance(music, dict) or not music.get("data"):
        music = None
        frames = payload.get("frames")
        if isinstance(frames, list):
            for frame in frames:
                if isinstance(frame, dict):
                    m = frame.get("music")
                    if isinstance(m, dict) and m.get("data"):
                        music = m
                        break
    return bool((music or {}).get("data"))


def _payload_pages(payload):
    """How many frames a posted Skribl has. A classic Skribl is a 1-frame one."""
    if not isinstance(payload, dict):
        return 1
    frames = payload.get("frames")
    return max(1, len(frames)) if isinstance(frames, list) else 1


def _payload_kind(payload):
    """'flip' or 'pad' — WHICH EDITOR MADE IT, as the players decide it.

    THE SAME TEST inlineplayer.js's isFlip() and app.js use, ported rather than
    invented: an explicit `playbackMode` wins, and otherwise more than one frame
    means flip. A one-page Flip document replays as a still, which is what it
    is, so this answers 'pad' for it — and so does every player. A second
    definition here would let a tile's badge disagree with the drawing under it.

    WHY IT IS STORED AT ALL. The listing endpoint defers `payload_json` on
    purpose (measured: 9.75 ms against 1.04 ms), so a tile cannot look. The
    gallery therefore showed no pen and no book and there was no way to tell
    which a post was . Denormalised at post time like `has_audio`
    beside it, from the same payload, in the same tick.

    Pure + import-light so it can be unit-tested headless.
    """
    if not isinstance(payload, dict):
        return "pad"
    mode = payload.get("playbackMode")
    if mode:
        return "flip" if mode == "flip" else "pad"
    return "flip" if _payload_pages(payload) > 1 else "pad"


# THE IN-POST LINE (v322): what the line under a post says before anybody
# presses play -- "Drawn in 15 sec · watching at 1×" -- and the shape its
# scrubber shows. LINE_SHAPE_BINS columns of ink, one character each.
LINE_SHAPE_BINS = 128
_LINE_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
# inlineplayer.js PAUSE_CAPS, and its default: a payload with no pauseMode
# replays Tight, so its line has to measure Tight too. None is Keep (no cap).
_PAUSE_CAPS = {"keep": None, "trim": 250, "tight": 50}
# LET IT DRY KEEPS ITS SECOND (W1, the owner's "All yes", Dec 19; app.js
# LET_DRY_MS, word for word): the pause after a Let it dry (a watercolour
# 'done' moment the take goes on after: a Done's next point is a new take, a
# gap back in time) is kept up to a second whatever the pause setting, so
# every replay shows the paper drying in it.
_LET_DRY_MS = 1000


def _let_dry(p):
    """A Let it dry's point (or a Done's: only a gap forward follows a Let it dry)."""
    return isinstance(p, dict) and bool(p.get("start")) and p.get("pen") == "water" \
        and isinstance(p.get("wc"), dict) and p["wc"].get("do") == "done"


def _line_num(p, key):
    # Finite and in range, or nothing: a stored row from before the bound on
    # `t` (POINT_T_LIMIT, below) must not overflow the line's arithmetic.
    v = p.get(key) if isinstance(p, dict) else None
    return v if _finite(v) and abs(v) <= POINT_T_LIMIT else None


# lib/recolorplay.js RUN: the replay time a recolour's colour takes to run
# along its line, which every replay of a Pad drawing waits at the moment.
_RECOLOR_RUN_MS = 380


def _whole(v, lo, hi):
    # lib/recolorplay.js whole(): a number with no fraction, lo..hi. JSON's
    # true is not 1 here, as typeof true is not 'number' there.
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    try:
        f = float(v)
    except OverflowError:   # an integer past a double is Infinity in JS
        return False
    return math.isfinite(f) and f.is_integer() and lo <= f <= hi


def _recolor_moments(pts, src):
    """lib/recolorplay.js moments(), for the timing only: the `n` of each
    recolour moment in the order the replay meets them.

    An entry counts when it is an object whose `k` is a whole number from 0
    and whose `n` is a whole number from 1 to the points there are; entries
    sharing a `k` are one moment, at the `n` of the first; moments go by `n`,
    then by where they first appear. What a moment paints does not enter: a
    replay waits its RUN whether or not its lines can be painted."""
    lst = src.get("recolors") if isinstance(src, dict) else None
    if not isinstance(lst, list) or not pts:
        return []
    seen, out = set(), []
    for i, e in enumerate(lst):
        if not isinstance(e, dict):
            continue
        k, n = e.get("k"), e.get("n")
        if not _whole(k, 0, math.inf) or not _whole(n, 1, len(pts)):
            continue
        if float(k) in seen:
            continue
        seen.add(float(k))
        out.append((int(n), i))
    out.sort()
    return [n for n, _ in out]


def _follow_of(payload):
    """How long a drawing's music makes its replay: its song's `follow` with
    its times (lib/holdtiming.js lay()), {at, ms} for one that follows it,
    where its lines go, or {ms} for one that rests under a whole song until
    the song is over; or None."""
    frames = payload.get("frames")
    first = frames[0] if isinstance(frames, list) and frames and isinstance(frames[0], dict) else {}
    song = first.get("music") or payload.get("music")
    follow = song.get("follow") if isinstance(song, dict) else None
    if not isinstance(follow, dict) or not follow.get("ms") or _validate_follow(follow):
        return None
    return follow


def _lines_of(pts, moments):
    """Where each line of a replay starts: a `start`, or a recolour's moment,
    which the replay never draws through."""
    broken = set(moments)
    return [i for i, p in enumerate(pts) if not i or (isinstance(p, dict) and p.get("start")) or i in broken]


def _follow_times(play_t, play, pts, moments, follow):
    """lib/holdtiming.js lay(), for the timing only: ([play_t, ...], play),
    each time the drawing is drawn, with each line where its music has it, or
    None for a `follow` that does not name every line as many times as it is
    drawn, which is not this drawing's. With no `at`, as it was drawn, resting
    until its song is over."""
    at, ms, lines = follow.get("at"), float(follow["ms"]), _lines_of(pts, moments)
    if not at:
        return [play_t], max(ms, play)
    n = len(lines)
    turns, over = divmod(len(at) // 2, n)
    if over or not 1 <= turns <= MAX_FOLLOW_TURNS or (turns > 1 and turns * len(pts) > MAX_FOLLOW_LAID):
        return None
    out = []
    for r in range(turns):
        one = list(play_t)
        for k in range(n):
            a, b = lines[k], (lines[k + 1] if k + 1 < n else len(pts)) - 1
            s, e, span = float(at[2 * (r * n + k)]), float(at[2 * (r * n + k) + 1]), play_t[b] - play_t[a]
            for i in range(a, b + 1):
                one[i] = s + ((e - s) * (play_t[i] - play_t[a]) / span if span > 0 else 0)
        out.append(one)
    return out, max(ms, float(at[-1]) + play - play_t[-1])


def _play_times(payload):
    """THE REPLAY'S CLOCK AT EVERY POINT of a Pad drawing, as the player runs
    it at 1x (inlineplayer.js buildTimeline): (points, drawn, play_t, play,
    moments, again), or None for a Flip and a drawing of fewer than two points.

      drawn    every positive gap between consecutive points, uncapped
      play_t   when each point is laid down in the replay: the same gaps, each
               capped by the payload's pauseMode (Tight when it has none),
               each recolour moment adding its RUN from the point it was made
      play     how long the whole replay runs, the runs after the last point
               included
      moments  the recolour moments (_recolor_moments), for the line's shape
      again    a short drawing that draws itself again under its song: each
               time after the first, as play_t; else none

    A drawing that follows its music has its lines where the music has them,
    and runs as long as it; one under a whole song it does not follow rests
    until the song is over (_follow_times).

    One function for the line under a drawing (_payload_line) and for where
    each sitting began in it (_payload_sittings), so the two cannot disagree
    about where a moment of the drawing is."""
    if not isinstance(payload, dict) or _payload_kind(payload) == "flip":
        return None
    frames = payload.get("frames")
    if isinstance(frames, list) and frames:
        first = frames[0]
        pts = first.get("strokes") if isinstance(first, dict) else None
    else:
        pts = payload.get("strokes")
    if not isinstance(pts, list) or len(pts) < 2:
        return None
    mode = payload.get("pauseMode")
    cap = _PAUSE_CAPS[mode] if isinstance(mode, str) and mode in _PAUSE_CAPS else _PAUSE_CAPS["tight"]
    drawn = 0.0
    play_t = [0.0]
    for i in range(1, len(pts)):
        a, b = _line_num(pts[i - 1], "t"), _line_num(pts[i], "t")
        gap = (b - a) if (a is not None and b is not None) else 0
        if gap > 0:
            drawn += gap
            c = cap if cap is None or not _let_dry(pts[i - 1]) else max(cap, _LET_DRY_MS)
            play_t.append(play_t[-1] + (gap if c is None else min(gap, c)))
        else:
            play_t.append(play_t[-1])
    moments = _recolor_moments(pts, first if isinstance(frames, list) and frames else payload)
    shift = j = 0
    for i in range(len(play_t)):
        while j < len(moments) and moments[j] <= i:
            shift += _RECOLOR_RUN_MS
            j += 1
        play_t[i] += shift
    play = play_t[-1] + _RECOLOR_RUN_MS * (len(moments) - j)   # the runs after the last point
    follow, again = _follow_of(payload), []
    if follow:
        (play_t, *again), play = _follow_times(play_t, play, pts, moments, follow) or ([play_t], play)
    return pts, drawn, play_t, play, moments, again


def _payload_line(payload):
    """The in-post line's summary for a Pad Skribl, as a dict, or None.

        {"drawn": ms, "play": ms, "speed": <playSpeed or None>, "shape": "0a3f..."},
        and "intime": True for one that follows its music

    WHY IT IS STORED, for the fifth time on this row and for the same measured
    reason as `kind`, `pages` and the canvas size: the listing defers
    `payload_json` on purpose, so a post in a feed cannot look inside itself --
    and the line under it (the owner's pick for the in-post player, "all
    yes") has to say how long the drawing took before anybody asks for it.

    EVERY NUMBER IS A PORT, never a second definition, so the line under a post
    cannot disagree with the line under the same drawing once it plays:
      drawn  lib/replayline.js drawnMs(): every positive gap between
             consecutive points, uncapped -- the artist's time.
      play   inlineplayer.js buildTimeline(): the same gaps, each capped by the
             payload's pauseMode (Tight when it has none, as the player
             replays it; a Let it dry's kept up to a second, _LET_DRY_MS) -- how long the replay runs at 1x, which Fit's number
             and "long pauses skipped" are worked out from. Each recolour
             moment adds lib/recolorplay.js's RUN where it was made (the
             points after it wait for the colour to run along its line), by
             that file's rule (_recolor_moments).
      speed  the author's `playSpeed`, as posted, or None (plays as drawn);
             lib/replayline.js fromPost() turns it into where a viewer starts.
             None too for an Auto under a whole song it does not follow, which
             the players start at 1x however long it took, so the song is
             heard through.
      shape  lib/replayline.js scrub()'s bins at a fixed LINE_SHAPE_BINS: the
             ink laid down in each stretch of the replay, square-rooted against
             the most in any one, as a base-36 digit (0 is no ink; any ink is
             at least 1, so a light stretch still shows). The scrubber shows
             this both before and after the payload arrives, so pressing play
             changes nothing under the drawing. A recolour's RUN lays no ink,
             and the replay starts a line again after one, so the point
             following a moment lays none either.

    None for a Flip (its line counts pages, and `pages` is already a column)
    and for a drawing with fewer than two points. The frames come out the way
    the players find them (inlineplayer.js framesOf): `frames[0]` when there
    are frames, the top level otherwise.

    Pure + import-light so it can be unit-tested headless.
    """
    timed = _play_times(payload)
    if timed is None:
        return None
    pts, drawn, play_t, play, moments, again = timed
    total = play or 1
    n = LINE_SHAPE_BINS
    ink = [0.0] * n
    broken = set(moments)
    for k in range(1, len(pts)):
        p, q = pts[k], pts[k - 1]
        if (isinstance(p, dict) and p.get("start")) or k in broken:
            continue
        x1, y1, x0, y0 = (_line_num(p, "x"), _line_num(p, "y"),
                          _line_num(q, "x"), _line_num(q, "y"))
        if None in (x1, y1, x0, y0):
            continue
        for laid in [play_t] + again:
            ink[min(n - 1, int(math.floor(laid[k] / total * n)))] += math.hypot(x1 - x0, y1 - y0)
    top = max(ink)
    shape = "".join(
        _LINE_DIGITS[max(1, int(round(math.sqrt(v / top) * 35)))] if (top and v) else "0"
        for v in ink)
    speed = payload.get("playSpeed")
    if speed is not None and _validate_play_speed(speed):
        speed = None
    line = {"drawn": int(round(drawn)), "play": int(round(play)),
            "speed": speed, "shape": shape}
    follow = _follow_of(payload)
    if follow and not follow.get("at"):
        if speed == "auto" and play <= float(follow["ms"]):
            line["speed"] = None
    elif follow and _follow_times([0.0] * len(pts), 0.0, pts, moments, follow):
        line["intime"] = True      # it follows its music: "in time with its music" (lib/replayline.js)
    return line


#: Two takes this close are one sitting: a break to look, a drink, a call.
SITTING_GAP_MS = 30 * 60 * 1000

#: Where each sitting began is kept for a piece of fewer sittings than this
#: (_payload_sittings `begins`): a line rides in every listing of the drawing.
MAX_SITTING_BEGINS = 200


def _payload_sittings(payload):
    """THE SITTINGS (the Studio's, the owner's "All yes" to round two, Dec
    12): how many sittings a Pad drawing took and over how long, from its
    `takes` (app.js: each take's start by the clock on the wall, and the first
    point it laid down), as {"sittings": n, "over": ms, "begins": [ms, ...]},
    or None; `begins` only where there is more than one sitting.

    A take's points count their time from its own start, so it ends at its
    start plus its last point's time; two takes with no more than
    SITTING_GAP_MS between one's end and the next's start are one sitting.
    Points before the first take it knows (a drawing begun before takes were
    kept) are one sitting more, its day unknown. `over` runs from the first
    take's start to the last one's end.

    A FLIP'S TAKES (M4, the owner's "Yes", Dec 19: Flip keeps its sittings
    as the Pad does) are stretches of work, {"at": ms, "end": ms} by the
    same clock (flip.js flipTakes): Flip draws on any page in any order, so
    a take names no point. _flip_sittings counts them by the same half
    hour, with no `begins`: a Flip's pages play in their order, not in the
    order they were drawn, so there is nowhere true to place a sitting.
    Told apart by their shape, never by the kind: a Flip of one page posts
    as a replay (flip.js, the post's playbackMode) and keeps its sittings.

    Only these numbers ever leave a draft: a post keeps them in its line
    and lets the times go (creation.py, "what a post must not carry"), so
    nobody can read when somebody drew. None for a drawing without takes,
    for takes that name no point, and for a Flip with nothing drawn."""
    if not isinstance(payload, dict):
        return None
    takes = payload.get("takes")
    if not isinstance(takes, list) or not takes:
        return None
    if any(isinstance(k, dict) and "end" in k and "from" not in k for k in takes[:2000]):
        return _flip_sittings(payload, takes)
    if _payload_kind(payload) == "flip":
        return None
    frames = payload.get("frames")
    if isinstance(frames, list) and frames:
        pts = frames[0].get("strokes") if isinstance(frames[0], dict) else None
    else:
        pts = payload.get("strokes")
    if not isinstance(pts, list) or not pts:
        return None
    kept = []
    for k in takes[:2000]:
        if not isinstance(k, dict):
            continue
        at, frm = k.get("at"), k.get("from")
        if (isinstance(at, bool) or isinstance(frm, bool) or not isinstance(at, (int, float))
                or not isinstance(frm, (int, float)) or not math.isfinite(at) or not math.isfinite(frm)):
            continue
        at, frm = int(at), int(frm)
        if at <= 0 or frm < 0 or frm >= len(pts) or (kept and frm < kept[-1][1]):
            continue
        if kept and frm == kept[-1][1]:
            kept.pop()                     # an empty take, continued: the later one
        kept.append((at, frm))
    if not kept:
        return None
    ends = []
    for i, (at, frm) in enumerate(kept):
        to = kept[i + 1][1] if i + 1 < len(kept) else len(pts)
        last = max((_line_num(p, "t") or 0) for p in pts[frm:to])
        ends.append(at + max(0, int(last)))
    starts = [kept[0][1]] if kept[0][1] > 0 else []
    for i in range(1, len(kept)):
        if kept[i][0] - ends[i - 1] > SITTING_GAP_MS:
            starts.append(kept[i][1])
    out = {"sittings": 1 + len(starts), "over": max(0, ends[-1] - kept[0][0])}
    # WHERE EACH SITTING BEGAN (round four's A, the owner's "Yes", Dec 13): the
    # point each sitting after the first started at, said as where the replay
    # reaches it at 1x (_play_times), so the strip under the drawing can break
    # there like chapters and its words can say "sitting 4 of 9" before the
    # drawing is fetched. A place in the drawing, never a time on the clock.
    # A piece of more than MAX_SITTING_BEGINS sittings keeps its count alone.
    timed = _play_times(payload) if starts and len(starts) < MAX_SITTING_BEGINS else None
    if timed is not None:
        play_t = timed[2]
        out["begins"] = [int(round(play_t[i])) for i in starts]
    return out


def _flip_sittings(payload, takes):
    """A FLIP'S SITTINGS (_payload_sittings says why they differ): its takes,
    each {"at", "end"} a whole stretch of work, put in order and counted by
    SITTING_GAP_MS, {"sittings": n, "over": ms} or None. A take that ends
    before it begins ends where it began; one that is not a stretch is not
    read; a Flip with no line on any page (and no page made from two) has
    none to tell. {"at": 0, "end": 0} is the work from before its takes were
    kept (flip.js puts it first, on a Flip that had lines and no takes): one
    sitting more, its day unknown, as the Pad counts the points before its
    first take, and nothing in `over`; alone, it tells nothing."""
    frames = payload.get("frames")
    if not isinstance(frames, list) or not any(
            isinstance(f, dict) and ((isinstance(f.get("strokes"), list) and f["strokes"]) or f.get("gen"))
            for f in frames):
        return None
    spans, before = [], False
    for k in takes[:2000]:
        if not isinstance(k, dict):
            continue
        at, end = k.get("at"), k.get("end")
        if (isinstance(at, bool) or isinstance(end, bool) or not isinstance(at, (int, float))
                or not isinstance(end, (int, float)) or not math.isfinite(at) or not math.isfinite(end)):
            continue
        at = int(at)
        if at == 0 and int(end) == 0:
            before = True                  # the work from before its takes were kept
            continue
        if at <= 0:
            continue
        spans.append((at, max(at, int(end))))
    if not spans:
        return None
    spans.sort()
    n, reach = 1 + (1 if before else 0), spans[0][1]
    for at, end in spans[1:]:
        if at - reach > SITTING_GAP_MS:
            n += 1
        reach = max(reach, end)
    return {"sittings": n, "over": reach - spans[0][0]}


def _payload_canvas(payload):
    """The drawing's own size, as (w, h), or (None, None) when it has none.

    WHY IT IS STORED, and this is the third column on this row for the same
    reason. The listing defers `payload_json` deliberately (9.75 ms against
    1.04 ms for a page of fifty), so a tile cannot look inside the post -- and
    the tile needs this one to frame its idle poster.

    THE BANDS THIS EXISTS TO REMOVE. A tile shows the share card until somebody
    presses play, and the card CONTAINS the drawing: a 4:3 drawing in a
    1200x630 card leaves 110px of card ground and the card's plate border on
    each side of the picture, which the tile then shows as a frame around a
    frame. The client can crop the card back to just the drawing -- the
    arithmetic is lib/sharecard.js drawingRect() and has been there since the
    card was written -- but only if it knows the shape of the drawing, which
    until now lived nowhere a listing could reach.

    `canvasSize` is OPTIONAL in a payload and always has been: a Skribl
    authored before Pad had a size picker simply has none, and
    lib/canvassizes.js supplies the default at play time. So this answers
    (None, None) rather than guessing, and a null renders as today's band crop
    -- the same rule `kind` and `has_audio` follow on the same row.

    Pure + import-light so it can be unit-tested headless. MAX_CANVAS_EDGE is
    defined further down this file and read at CALL time, which is why this
    reads correctly from up here; nothing may call this during module import.
    """
    if not isinstance(payload, dict):
        return (None, None)
    cs = payload.get("canvasSize")
    if not isinstance(cs, dict):
        return (None, None)
    w, h = cs.get("cssWidth"), cs.get("cssHeight")
    for v in (w, h):
        # THE SAME TEST _validate_payload_complexity applies on the way in,
        # written again rather than trusted: a host constructing SkriblPost
        # directly never passes through that function, and this one decides
        # what a tile will use for geometry. MAX_CANVAS_EDGE is read live here
        # and FROZEN in the v309 migration, which is the difference between a
        # rule the app enforces now and a rule a revision enforced then.
        if isinstance(v, bool) or not isinstance(v, int) \
                or v < 1 or v > MAX_CANVAS_EDGE:
            return (None, None)
    return (w, h)


# WHAT THE DRAWING IS PAINTED ON, two more columns on this row for the same
# reason as the four above (after v330, the owner's "Yes to both, build them",
# Nov 14): a host's tile lays the box around a drawing in the drawing's own
# ground, and a drawing made on a picture (a photo, or the picture the Pad
# began on) keeps that picture, blurred, at its sides. Both used to be read out
# of the payload by the database on every page of a feed, and on PostgreSQL the
# payload is plain `json`, so every path read re-parses the whole drawing
# (measured on PG 16, 24 drawings: the ground's two reads 80-260 ms a page,
# four more for the picture 310-425 ms). Written once at post time now
# (creation.py), from the payload, by the player's own rules; describe_posts
# reads the columns, and only a row from before them reads the drawing, until
# `python -m skribl.backfill_ground` fills it in.

#: A ground a host may lay a box in: a hex colour, three or six digits, as the
#: editors' swatches and colour picker write one (#0d0f14, the Pad's dark).
_GROUND = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})")


def _ground(raw):
    """A drawing's ground as `describe_posts` hands it: "#rrggbb", lowercase,
    or None for anything else (none written, a number, a name, a gradient,
    words after the colour). A page lays it in as a value of its own CSS, so
    nothing but a colour ever gets through."""
    m = _GROUND.fullmatch(raw) if isinstance(raw, str) else None
    if not m:
        return None
    h = m.group(1).lower()
    return "#" + (h if len(h) == 6 else "".join(c * 2 for c in h))


def _js_truthy(v):
    """Whether a value read from a payload is true to the player's JavaScript:
    anything but null, false, 0 (and NaN) and the empty string. An empty list
    or object is true there, as it is not in Python."""
    if v is None or v is False:
        return False
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return v == v and v != 0
    if isinstance(v, str):
        return v != ""
    return True


def _first_page(payload):
    """The page the player lays first (inlineplayer.js framesOf): frames[0]
    when `frames` is a list with something in it (a page that is not an object
    is a page with nothing on it), else the payload's own top level, the way a
    payload from before pages carries the drawing."""
    frames = payload.get("frames")
    if isinstance(frames, list) and frames:
        return frames[0] if isinstance(frames[0], dict) else {}
    return payload


def _payload_ground(payload):
    """The `ground` column: the colour the player paints the first page on,
    "#rrggbb", or "" when the drawing has none a page could use.

    inlineplayer.js lays its underlay with `(f0.background &&
    f0.background.color) || (payload.background || {}).color`: the first
    page's colour, else the payload's own, an empty or false one passed over
    as `||` does. What it finds goes through _ground, the rule describe_posts
    hands a host: a hex colour, lowercase, six digits, or nothing ("") for a
    name, a number, eight digits or words after a colour. Pure; a host
    constructing SkriblPost directly never passes through here, and a NULL
    column is read from the drawing (describe_posts)."""
    if not isinstance(payload, dict):
        return ""
    picks = []
    for page in (_first_page(payload), payload):
        bg = page.get("background")
        if isinstance(bg, dict):
            picks.append(bg.get("color"))
    raw = next((c for c in picks if _js_truthy(c)), None)
    return _ground(raw) or ""


def _payload_on_photo(payload):
    """The `on_photo` column: whether the drawing is made on a photo, as the
    player finds one: its first page's (inlineplayer.js `ph.data`; for a
    payload from before pages, the top level's), true as JavaScript reads it
    (_js_truthy). One that will not load is still the drawing's photo, as the
    player still tries it. Pure.

    NOT THE CANVAS IT BEGAN ON (Jan 1; it counted, from Nov 14). Every take
    kept that one, `baseSnapshot`, blank or not (until that same evening: app.js
    beginRecording), so nearly every drawing made in the Pad said it was on a
    picture, and a tile of a plain tall one had a blurred copy of its lines at
    its sides: the haze a plain drawing was never to have."""
    if not isinstance(payload, dict):
        return False
    photo = _first_page(payload).get("photo")
    return bool(isinstance(photo, dict) and _js_truthy(photo.get("data")))


# --- Server-side media validation (INTEGRATION §7) ---------------------------
# The post endpoint is public and unauthenticated, and every media item arrives as
# a base64 data URL inside payload_json. Until now the only limit was
# MAX_CONTENT_LENGTH on the whole request, so a single post could carry ~24 MB of
# arbitrary blob — any type, valid base64 or not — straight into the JSON column.
# At the current rate limit that is ~480 MB/hour/IP into a free-tier Postgres.
#
# These caps are per-item and deliberately generous: a trimmed loop is a couple of
# MB (see the v102 note: a 42s WAV with an 8s loop posts 1.41 MB) and a background
# photo is well under 8 MB. They are env-tunable so a deploy can tighten them
# without a code change.
#
# Type handling is an ALLOW-LIST of top-level types (audio/*, image/*) with SVG
# explicitly excluded — SVG is the one image type that carries script, and nothing
# the client produces is SVG. Subtypes are otherwise left open on purpose: `music`
# is whatever audio file the user picked (mpeg/wav/ogg/mp4/flac/…), and narrowing
# that would reject legitimate uploads for no security gain.
#
# Dimensions and audio duration are covered too, as far as they can be read from
# a header without a decoder — see the resource-limit section below for exactly
# where that stops.
MAX_AUDIO_BYTES = _env_int("SKRIBL_MAX_AUDIO_BYTES", 12_000_000, minimum=1024)
MAX_IMAGE_BYTES = _env_int("SKRIBL_MAX_IMAGE_BYTES", 8_000_000, minimum=1024)

_MEDIA_DATA_URL_RE = re.compile(r"^data:([a-zA-Z]+)/([a-zA-Z0-9.+-]+);base64,(.*)$", re.DOTALL)


# STRICT image allow-list (review round 2, #1). The first pass matched prefixes
# only and left unknown subtypes unchecked, which meant image/avif or image/tiff
# with arbitrary bytes was stored unverified, and a RIFF/WAVE body passed as WebP
# because only the first four bytes were compared. Both are closed: an unlisted
# subtype is now REJECTED, and WebP is checked as a container (RIFF....WEBP), not
# a prefix.
# BMP was dropped in v116 rather than added to the Pad's pickers: the Pad drawers
# only ever offered jpeg/png/gif/webp, so keeping BMP meant two policies wearing
# one comment. Nothing the client produces is BMP. (Review round 6, #6)
ALLOWED_IMAGE_SUBTYPES = {"png", "jpeg", "jpg", "gif", "webp"}


def _valid_image_signature(sub_type, raw):
    """Header/container check ONLY — deliberately not full image validation.

    This proves the declared subtype matches the leading bytes. It does NOT prove
    the file decodes, and a truncated b"\x89PNG\r\n\x1a\n" with no IHDR passes.
    Completeness and decompression cost are still NOT checked; that needs a real
    decoder (Pillow) with resource limits. Declared DIMENSIONS are checked, but
    separately and from the header only — see _image_dimensions. The error
    message says "does not match the declared container" for that reason.
    (Review round 4, #3; dimensions added in v224.)
    """
    if sub_type == "png":
        return raw.startswith(b"\x89PNG\r\n\x1a\n")
    if sub_type in ("jpeg", "jpg"):
        return raw.startswith(b"\xff\xd8\xff")
    if sub_type == "gif":
        return raw.startswith((b"GIF87a", b"GIF89a"))
    if sub_type == "webp":
        # RIFF is a generic container: WAV and AVI share the first four bytes.
        # The format is only established by the WEBP fourcc at offset 8.
        return len(raw) >= 12 and raw.startswith(b"RIFF") and raw[8:12] == b"WEBP"
    return False
# Audio the client can decode. Narrower than 'any audio/*' per review #6, but
# deliberately generous — these are the containers a file picker actually yields.
ALLOWED_AUDIO_SUBTYPES = {
    "wav", "x-wav", "wave", "vnd.wave", "mpeg", "mp3", "mp4", "x-m4a", "m4a",
    "aac", "ogg", "opus", "webm", "flac", "x-flac",
}


def _valid_audio_signature(sub_type, raw):
    """Container check for declared audio. (Review round 4, #2)

    Round 3 allow-listed subtypes but never looked at the bytes, so
    b"this is not a WAV" passed as audio/wav. Like the image checks, this proves
    the CONTAINER, not that a complete file decodes — see the note on
    _valid_image_signature.

    Two of these are container-FAMILY checks, not proof of audio, and should be
    described that way (review round 5, #4):
      - webm: the EBML magic identifies Matroska/WebM generally. A video-only
        WebM or a Matroska file declared audio/webm will pass.
      - mp4/x-m4a/m4a/aac: the `ftyp` box identifies ISO Base Media Format. A
        video MP4 or an HEIF/HEIC container declared audio/mp4 will pass.
    Distinguishing tracks and codecs needs a real media parser, which is out of
    scope here. What these DO close is the arbitrary-bytes case.
    """
    if sub_type in ("wav", "x-wav", "wave", "vnd.wave"):
        return len(raw) >= 12 and raw.startswith(b"RIFF") and raw[8:12] == b"WAVE"
    if sub_type in ("flac", "x-flac"):
        return raw.startswith(b"fLaC")
    if sub_type in ("ogg", "opus"):
        return raw.startswith(b"OggS")
    if sub_type == "webm":
        return raw.startswith(b"\x1a\x45\xdf\xa3")          # EBML
    if sub_type in ("mpeg", "mp3"):
        # ID3 tag, or an MPEG audio frame sync (11 set bits).
        return raw.startswith(b"ID3") or (len(raw) >= 2 and raw[0] == 0xFF and (raw[1] & 0xE0) == 0xE0)
    if sub_type in ("mp4", "x-m4a", "m4a"):
        return len(raw) >= 12 and raw[4:8] == b"ftyp"
    if sub_type == "aac":
        # ADTS sync, or an MP4/ftyp container mislabelled as aac by a picker.
        return (len(raw) >= 2 and raw[0] == 0xFF and (raw[1] & 0xF0) == 0xF0) or \
               (len(raw) >= 12 and raw[4:8] == b"ftyp")
    return False


# --- Media resource limits (outside review, #5) ------------------------------
# The container checks above prove the declared type matches the leading bytes.
# They say nothing about what DECODING the file costs. A 40 kB PNG can declare
# 30000x30000 in its IHDR — the classic decompression bomb — and every browser
# that opens the post then allocates ~3.6 GB for it. Bytes are not a proxy for
# that: the whole point of a bomb is that it is small.
#
# Dimensions sit in the header of all four accepted image formats, so they can be
# read WITHOUT a decoder and without a new dependency. The parsers below are
# fixed-offset (png/gif/webp) or bounded-scan (jpeg), read-only, and never
# allocate beyond the slice they were handed — a crafted file cannot turn the
# scan into the denial of service the scan exists to prevent.
#
# Where this stops, stated as plainly as the signature checks state theirs:
#   - A parser that cannot locate the header returns None and the item is
#     ACCEPTED. These caps reject DECLARED bombs, not malformed files. A file
#     whose header will not parse does not decode either, and rejecting on
#     "unparseable" would turn every rarer corner of these formats into a 400.
#   - The declared size is not proof of the encoded size. A truncated PNG still
#     declares its full dimensions; that is exactly the case this rejects.
#   - Audio duration is parseable for WAV ONLY, whose header states the byte rate
#     outright. For compressed audio (mp3/aac/ogg/opus/flac/webm) duration is
#     bounded ONLY by MAX_AUDIO_BYTES, because deriving it needs a real decoder.
#     A 12 MB Opus file can be an hour long and is accepted by design.
MAX_IMAGE_EDGE = _env_int("SKRIBL_MAX_IMAGE_EDGE", 8192, minimum=16)
MAX_IMAGE_PIXELS = _env_int("SKRIBL_MAX_IMAGE_PIXELS", 40_000_000, minimum=1024)
MAX_AUDIO_SECONDS = _env_int("SKRIBL_MAX_AUDIO_SECONDS", 900, minimum=1)


def _png_dimensions(raw):
    # IHDR is mandatory and must be the FIRST chunk, so the offsets are fixed.
    if len(raw) < 24 or raw[12:16] != b"IHDR":
        return None
    return (int.from_bytes(raw[16:20], "big"), int.from_bytes(raw[20:24], "big"))


def _gif_dimensions(raw):
    # Logical screen descriptor, little-endian, immediately after the signature.
    if len(raw) < 10:
        return None
    return (int.from_bytes(raw[6:8], "little"), int.from_bytes(raw[8:10], "little"))


def _webp_dimensions(raw):
    # Three sub-formats share the RIFF/WEBP container and each states its size
    # differently. VP8X (extended: animation, alpha) is checked first because its
    # CANVAS size is what a decoder allocates, whatever the frames inside do.
    if len(raw) < 21:
        return None
    fourcc = raw[12:16]
    if fourcc == b"VP8X":
        if len(raw) < 30:
            return None
        return (int.from_bytes(raw[24:27], "little") + 1,
                int.from_bytes(raw[27:30], "little") + 1)
    if fourcc == b"VP8 ":
        # Lossy: 3-byte frame tag, the 0x9d012a start code, then 14-bit w/h.
        if len(raw) < 30 or raw[23:26] != b"\x9d\x01\x2a":
            return None
        return (int.from_bytes(raw[26:28], "little") & 0x3FFF,
                int.from_bytes(raw[28:30], "little") & 0x3FFF)
    if fourcc == b"VP8L":
        if len(raw) < 25 or raw[20] != 0x2F:
            return None
        bits = int.from_bytes(raw[21:25], "little")
        return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
    return None


# Sentinel: the scan gave up at a resource cap before reaching an SOF, so the
# dimensions are UNKNOWN AND THE FILE IS SUSPICIOUS. This is not the same as
# None. None means "there is no readable SOF here" — a truncated or structurally
# broken file, which a browser cannot decode into a bomb either, so it is
# accepted (see the section note). _UNSCANNABLE means "an SOF may well sit just
# past where we stopped looking", which is exactly the shape of the outside
# review's bypass: 64 empty APP0 segments followed by an SOF0 declaring
# 65535x65535. The browser has no 64-segment limit and decodes the bomb; our
# bounded scan quit one segment early and, returning None, ACCEPTED it. A scan
# that stops at its own safety cap must fail CLOSED, or the cap is the bypass.
_UNSCANNABLE = object()

# A JPEG states its size in an SOF segment, which sits after an arbitrary number
# of metadata segments (EXIF, ICC, comments). The walk is bounded twice — by
# segment count and by byte offset — so the scan cost stays flat regardless of
# what the file claims. A real photo reaches its SOF in a handful of segments
# and a few KB; the caps are set far above that, so hitting one is itself the
# signal that the file is not a real photo.
_JPEG_MAX_SEGMENTS = 128
_JPEG_MAX_SCAN = 1 << 20            # 1 MB of headers before an SOF is already absurd
# 0xC0-0xCF are SOF markers EXCEPT C4 (Huffman tables), C8 (reserved) and CC
# (arithmetic coding conditioning), which are not frame headers.
_JPEG_SOF_MARKERS = frozenset(
    list(range(0xC0, 0xC4)) + list(range(0xC5, 0xC8))
    + list(range(0xC9, 0xCC)) + list(range(0xCD, 0xD0))
)


def _jpeg_dimensions(raw):
    # The cap check is INSIDE the loop and returns the sentinel, so the reason
    # the walk ended is preserved: ran out of data (truncated -> None -> accept)
    # is distinguished from hit a safety cap (-> _UNSCANNABLE -> reject). The
    # old `while ... and segments < CAP` folded both into a single fall-through
    # None, which is the bypass.
    i, segments, n = 2, 0, len(raw)
    while i + 9 <= n:
        if segments >= _JPEG_MAX_SEGMENTS or i >= _JPEG_MAX_SCAN:
            return _UNSCANNABLE                  # gave up before an SOF — refuse
        if raw[i] != 0xFF:
            return None                          # not where a marker should be
        marker = raw[i + 1]
        if marker == 0xFF:                       # fill byte; markers may be padded
            i += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD8:
            i += 2                               # standalone: carries no length
            continue
        if marker in (0xD9, 0xDA):
            return None                          # entropy data begins; no SOF seen
        length = int.from_bytes(raw[i + 2:i + 4], "big")
        if length < 2:
            return None
        if marker in _JPEG_SOF_MARKERS:
            # SOF payload: length(2) precision(1) height(2) width(2).
            return (int.from_bytes(raw[i + 7:i + 9], "big"),
                    int.from_bytes(raw[i + 5:i + 7], "big"))
        i += 2 + length
        segments += 1
    return None                                  # ran out of data, no SOF — accept


def _image_dimensions(sub_type, raw):
    """(width, height) read from the header, or None when it cannot be read.

    None means ACCEPT — see the section note. Callers must not treat it as zero.

    A non-positive result reads as UNPARSEABLE, not as a rejection. A 0x0 image
    is degenerate, not a bomb: the client draws nothing and moves on, while a
    header full of zeros is exactly what a stub fixture or a truncated file
    looks like. Rejecting it would spend a 400 on the one case that costs
    nothing to render.
    """
    if sub_type == "png":
        dims = _png_dimensions(raw)
    elif sub_type == "gif":
        dims = _gif_dimensions(raw)
    elif sub_type == "webp":
        dims = _webp_dimensions(raw)
    elif sub_type in ("jpeg", "jpg"):
        dims = _jpeg_dimensions(raw)
    else:
        return None
    if dims is _UNSCANNABLE:
        return _UNSCANNABLE                      # propagate: caller must refuse
    if dims is None or dims[0] < 1 or dims[1] < 1:
        return None
    return dims


_WAV_MAX_CHUNKS = 32


def _wav_duration_seconds(raw):
    """Seconds from the WAV header, or None when it cannot be read cheaply.

    `fmt ` states the byte rate outright, so duration is data-chunk size over
    byte rate with nothing decoded. The chunk walk is bounded like the JPEG one.
    """
    n, i, chunks = len(raw), 12, 0
    byte_rate = data_bytes = None
    while i + 8 <= n and chunks < _WAV_MAX_CHUNKS:
        cid = raw[i:i + 4]
        size = int.from_bytes(raw[i + 4:i + 8], "little")
        body = i + 8
        if cid == b"fmt " and size >= 16 and body + 16 <= n:
            byte_rate = int.from_bytes(raw[body + 8:body + 12], "little")
        elif cid == b"data":
            # A streamed WAV declares 0, and a crafted one can declare a size
            # past the end. What actually ARRIVED is the honest number for both.
            data_bytes = min(size, n - body) if size else (n - body)
            break
        i = body + size + (size & 1)             # RIFF chunks are word-aligned
        chunks += 1
    if not byte_rate or data_bytes is None:
        return None
    return data_bytes / float(byte_rate)


def _audio_duration_seconds(sub_type, raw):
    """Seconds, or None when the container does not state it cheaply (see above).

    None means ACCEPT: for every compressed container the only cap is bytes.
    """
    if sub_type in ("wav", "x-wav", "wave", "vnd.wave"):
        return _wav_duration_seconds(raw)
    return None


def _validate_media_data_url(value, expected_type, max_bytes, label):
    # Returns None if acceptable, else a human-readable error string. Pure and
    # import-light (re + base64) so it can be unit-tested headless.
    if value is None:
        return None
    if not isinstance(value, str):
        return f"'{label}' must be a data URL string."
    m = _MEDIA_DATA_URL_RE.match(value.strip())
    if not m:
        return f"'{label}' must be a base64 data URL."
    top, sub_type, b64 = m.group(1).lower(), m.group(2).lower(), m.group(3)
    if top != expected_type:
        return f"'{label}' must be {expected_type}/*, got {top}/{sub_type}."
    if top == "image" and sub_type in ("svg+xml", "svg"):
        return f"'{label}' may not be SVG."
    # Size from the base64 length before decoding, so an oversize payload is
    # rejected without spending the CPU to decode it.
    approx = (len(b64) * 3) // 4
    if approx > max_bytes:
        return f"'{label}' is too large ({approx // 1000} kB; limit {max_bytes // 1000} kB)."
    try:
        raw = base64.b64decode(b64, validate=True)
    except Exception:
        return f"'{label}' is not valid base64."
    # Review #6: syntax + declared type + size said nothing about the BYTES.
    # 'data:image/png;base64,' (empty) and b'not a png' declared as PNG both
    # sailed through. Reject empty payloads and check the magic number, so the
    # declared container has to match what was actually sent.
    if not raw:
        return f"'{label}' is empty."
    if top == "image":
        if sub_type not in ALLOWED_IMAGE_SUBTYPES:
            return f"'{label}' has an unsupported image format ({sub_type})."
        if not _valid_image_signature(sub_type, raw):
            return f"'{label}' does not match the declared {sub_type} container."
        dims = _image_dimensions(sub_type, raw)
        if dims is _UNSCANNABLE:
            # The header could not be scanned within the bomb-check's own cost
            # bounds. A real photo never needs that many segments; refusing is
            # the whole point of the bounded scan (outside review of v263, H1).
            return (f"'{label}' declares more header than can be scanned; "
                    f"refused as a potential decompression bomb.")
        if dims is not None:
            w, h = dims
            if w > MAX_IMAGE_EDGE or h > MAX_IMAGE_EDGE:
                return (f"'{label}' is too large ({w}x{h}; limit "
                        f"{MAX_IMAGE_EDGE} px per side).")
            if w * h > MAX_IMAGE_PIXELS:
                return (f"'{label}' has too many pixels ({w * h}; limit "
                        f"{MAX_IMAGE_PIXELS}).")
    if top == "audio":
        if sub_type not in ALLOWED_AUDIO_SUBTYPES:
            return f"'{label}' has an unsupported audio format ({sub_type})."
        if not _valid_audio_signature(sub_type, raw):
            return f"'{label}' does not match the declared {sub_type} container."
        seconds = _audio_duration_seconds(sub_type, raw)
        if seconds is not None and seconds > MAX_AUDIO_SECONDS:
            return (f"'{label}' is too long ({int(seconds)}s; limit "
                    f"{MAX_AUDIO_SECONDS}s).")
    return None


def _iter_media_items(payload):
    # Yields (value, expected_type, max_bytes, label) for every media item in a
    # payload, top-level and per-frame. Frame-format Skribls carry media on their
    # frames (a classic Skribl is a 1-frame Skribl), so both must be walked.
    def scan(container, where):
        if not isinstance(container, dict):
            return
        for key, kind, cap in (("music", "audio", MAX_AUDIO_BYTES),
                               ("photo", "image", MAX_IMAGE_BYTES)):
            item = container.get(key)
            if isinstance(item, dict) and item.get("data") is not None:
                yield item["data"], kind, cap, f"{where}{key}.data"
        # baseSnapshot: Pad serialises the pre-recording canvas as a data URL
        # at the root, and the frame format reserves the same slot per frame
        # (f0.baseSnapshot falls back to payload.baseSnapshot in the player).
        # It used to be walked by NOTHING — the one media slot that was neither
        # validated, capped, nor externalised, so an uncapped inline image rode
        # every such payload into the row and back out of every GET. Same
        # image rules and cap as `photo`, since it is one. (Outside review, P1.)
        snap = container.get("baseSnapshot")
        if snap is not None:
            yield snap, "image", MAX_IMAGE_BYTES, f"{where}baseSnapshot"

    yield from scan(payload, "")
    thumb = payload.get("thumbnail")
    if thumb is not None:
        yield thumb, "image", MAX_CARD_BYTES, "thumbnail"
    # THE SMALL ONE (the speed check, Nov 29): the same card at half its
    # size, made by the editors beside it for the tiles
    # (/s/<id>/poster?w=s). An image, capped as the card is, and walked
    # here so it is validated, externalised and left out of the remainder
    # exactly as the card is, never a key the schema does not know.
    small = payload.get("thumbnailSmall")
    if small is not None:
        yield small, "image", MAX_CARD_BYTES, "thumbnailSmall"
    frames = payload.get("frames")
    if isinstance(frames, list):
        # No slice here any more. The old frames[:200] silently skipped media on
        # frame 201+, so an oversize payload could smuggle unvalidated media past
        # the check entirely. The frame COUNT is now capped up front by
        # _validate_payload_complexity, which runs before this. (Review #2)
        for i, frame in enumerate(frames):
            yield from scan(frame, f"frames[{i}].")


# --- Structural complexity limits (review #8) --------------------------------
# MAX_CONTENT_LENGTH caps BYTES, which says nothing about rendering cost: a small
# payload can still describe a canvas or a point count that will pin a phone.
# These are deliberately far above anything the editors produce — they exist to
# stop hand-built payloads, not to constrain real drawings.
MAX_FRAMES = _env_int("SKRIBL_MAX_FRAMES", 200, minimum=1)
MAX_POINTS_PER_FRAME = _env_int("SKRIBL_MAX_POINTS_PER_FRAME", 20_000, minimum=1)
MAX_TOTAL_POINTS = _env_int("SKRIBL_MAX_TOTAL_POINTS", 200_000, minimum=1)
MAX_GROUPS_PER_FRAME = _env_int("SKRIBL_MAX_GROUPS_PER_FRAME", 5_000, minimum=1)
# A PAD DRAWING IS ONE FRAME, AND IT MAY SPEND THE WHOLE DOCUMENT'S BUDGET (the
# owner's pick for the Pad plan, step 4: about 2 h 25 min of drawing at the pace
# measured). The two caps above were set for a Flip PAGE, which plays many times
# a second; at 20,000 points a Pad drawing stopped posting at about 15 minutes,
# which is "far above anything the editors produce" for a page and not for a
# drawing. Measured on a two-hour drawing (170,717 points): it loads in 1.9 s on
# a desk and 5.8 s on a CPU slowed 4x, plays at Fit at 60 fps, and scrubs from
# the nearest copy (lib/seekcache.js). MAX_TOTAL_POINTS still binds it.
#
# STROKES SCALE WITH IT, at the page's own ratio of four points a stroke, or a
# drawing of short strokes would meet a stroke cap the owner never chose.
#
# ITS OWN VARIABLES, NOT SKRIBL_MAX_POINTS_PER_FRAME. .env.example sets that one
# to 20000, uncommented, so a deployment configured from the example would have
# held the Pad at 15 minutes whatever this file said. lib/pointbudget.js
# mirrors both; verify_sharedrules.py pins the pair.
MAX_POINTS_PER_PAD = _env_int("SKRIBL_MAX_POINTS_PER_PAD", MAX_TOTAL_POINTS, minimum=1)
MAX_GROUPS_PER_PAD = _env_int("SKRIBL_MAX_GROUPS_PER_PAD", 50_000, minimum=1)
# 8, because that is what the CLIENTS obey — lib/holdtiming.js clamps with
# Math.min(h, MAX_HOLD) and flip.js and app.js both read it from there. This was
# 8, so a payload with a hold of 5 to 8 posted cleanly and then played at up to
# half the duration it was written with, in every player, with nothing anywhere
# saying so. A limit enforced in one place and silently truncated in another is
# not a limit. Raising this means raising lib/holdtiming.js in the same change;
# verify_sharedrules.py fails if they part company again.
MAX_HOLD = _env_int("SKRIBL_MAX_HOLD", 8, minimum=1)
MAX_CANVAS_EDGE = _env_int("SKRIBL_MAX_CANVAS_EDGE", 4096, minimum=16)
# A LOOPED STRETCH of pages (lib/holdtiming.js loopOf): the same bounds the
# clients obey, for the same reason MAX_HOLD is shared -- a loop accepted here
# and dropped there would play differently than it was posted, silently.
# verify_sharedrules.py fails if the two part company.
MAX_LOOP_TIMES = 8
LOOP_MS_MIN = 500
LOOP_MS_MAX = 30_000
COORD_LIMIT = 100_000
MAX_BRUSH = 500
# A point's time `t`, in ms (after v326, the server review): the Pad writes
# milliseconds since its take began, Flip the page's clock. Bounded, because
# an unbounded one answered 500 (1e400 is infinity, and the gap between -1e308
# and 1e308 is too) or was stored as NaN, which no browser can read back, so
# the post could never play. A million million ms is over thirty years.
POINT_T_LIMIT = 1e12


def _finite(n):
    # An int is finite however long it is; math.isfinite() raises on one too
    # big for a float (a 400-digit x answered 500), so only floats ask it.
    if isinstance(n, bool) or not isinstance(n, (int, float)):
        return False
    return isinstance(n, int) or math.isfinite(n)


def _validate_points(points, label, budget, cap=None):
    cap = cap or MAX_POINTS_PER_FRAME
    if not isinstance(points, list):
        return f"'{label}' must be a list.", budget
    if len(points) > cap:
        return (f"'{label}' has too many points ({len(points)}; limit "
                f"{cap}).", budget)
    budget -= len(points)
    if budget < 0:
        return f"Too many points overall (limit {MAX_TOTAL_POINTS}).", budget
    for index, p in enumerate(points):
        # Non-object entries used to be skipped (round 2, #6), and coordinates
        # used to be optional (round 6, #1) — so {} and {"x": 10} were "valid"
        # while every renderer dereferences p.x/p.y directly (drawDot, drawLine,
        # nib positioning), turning them into undefined mid-canvas. Both editors
        # always emit x and y, verified against real serialised payloads, so
        # requiring them costs nothing legitimate.
        if not isinstance(p, dict):
            return f"'{label}[{index}]' must be an object.", budget
        for axis in ("x", "y"):
            if axis not in p:
                return f"'{label}[{index}].{axis}' is required.", budget
            v = p[axis]
            # NaN/Infinity arrive via hand-built JSON and imported drafts, and
            # poison every downstream bounds calculation silently.
            if not _finite(v):
                return f"'{label}[{index}].{axis}' must be finite.", budget
            if abs(v) > COORD_LIMIT:
                return f"'{label}[{index}].{axis}' is out of range.", budget
        size = p.get("size")
        if size is not None and (not _finite(size) or size <= 0 or size > MAX_BRUSH):
            return f"'{label}' has an out-of-range brush size.", budget
        # A POINT'S TIME IS A NUMBER (the PRE-331 review's 1): it was range-
        # checked only when it already was one, so "not-a-time", [], {} and
        # true passed, and a replay subtracting neighbouring times got NaN.
        # Absent or null (what JSON.stringify writes for NaN) is still fine.
        t = p.get("t")
        if t is not None and (not _finite(t) or abs(t) > POINT_T_LIMIT):
            return f"'{label}[{index}].t' must be a number of milliseconds in range.", budget
        # WATERCOLOR'S OWN (lib/watercolor.js): a water line's first point
        # says its paint, and only a water line's; every replay paints the
        # drawing again from it, so it is checked, never just measured.
        water = p.get("pen") == "water"
        if water or "wc" in p:
            why = _water_error(p.get("wc")) if water else "belongs to a water line's first point"
            if why:
                return f"'{label}[{index}].wc' {why}.", budget
    return None, budget


def _validate_stroke_groups(groups, label, stroke_count, cap=None):
    """Group entries are per-stroke point counts; they must account for exactly
    the points present. Applied to BOTH the classic root-level payload and each
    frame — round 3 only covered frames, so a classic Pad payload could carry
    `strokeGroups: [{"unexpected": "object"}]` unchecked. (Review round 4, #1)

    Entries must be STRICTLY POSITIVE. v114 allowed 0 on the theory that a
    degenerate stroke could emit one; that was wrong, and checking the editors
    disproves it — Flip sets curCount=1 at stroke start (flip.js:428) before
    pushing it (flip.js:460), and the Pad only pushes under
    `currentStroke.length > 0` (app.js:610, 627). Neither can emit a zero.

    Worse, a zero is actively harmful: Flip's undo does
    `splice(strokes.length - n, n)`, so n=0 removes nothing while still consuming
    a group — a no-op undo entry. `strokeGroups: [0, 1]` passes an exact-sum check
    against one point, and `[0,0,0,0]` passes against an empty frame, which would
    let a crafted payload plant thousands of dead undo steps.
    (Review round 5, #1)
    """
    if groups is None:
        # Optional only for an empty strokes array. Otherwise the stroke
        # boundaries that undo and reconstruction depend on would simply be
        # absent, which a crafted payload could do deliberately. Both editors
        # always serialise the array. (Review round 6, #2)
        if stroke_count == 0:
            return None
        return f"'{label}' is required when its strokes array contains points."
    if not isinstance(groups, list):
        return f"'{label}' must be a list."
    if len(groups) > (cap or MAX_GROUPS_PER_FRAME):
        return f"'{label}' has too many entries."
    total = 0
    for index, value in enumerate(groups):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            return f"'{label}[{index}]' must be a positive whole number of points."
        total += value
        if total > stroke_count:
            return f"'{label}' describes more points than its strokes array."
    if total != stroke_count:
        return (f"'{label}' accounts for {total} points, but the strokes array "
                f"contains {stroke_count}.")
    return None


# WHERE A VIEWER STARTS: the author's pick (lib/replayline.js fromPost()).
# Absent is every post from before it existed, and plays as drawn.
PLAY_SPEEDS = ("auto", "drawn", "fit")
PLAY_RATES = (0.25, 0.5, 1, 2, 4, 8, 16)


def _validate_play_speed(v):
    if v is None or v in PLAY_SPEEDS:
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v in PLAY_RATES:
        return None
    return "'playSpeed' must be 'auto', 'drawn', 'fit' or one of 0.25, 0.5, 1, 2, 4, 8, 16."


# PLAYS, ON A LOOP: the artist's pick (the Post sheet's Plays; inlineplayer.js
# starts its ⟲ pressed). True, or left out: absent is Once, as every drawing
# played before the pick existed, and one way to say each keeps the schema
# meaning something (a 1 or a "yes" is refused, not read as a loop).
def _validate_play_loop(v):
    if v is None or v is True:
        return None
    return "'playLoop' must be true, or left out."


# FOLLOW THE MUSIC: a song's `follow` (lib/musicfit.js). `at` and `ms` are what a
# player reads (`ms` alone is how long the song is, for a drawing under a whole
# song it does not follow, and for a Flip whose pages go round under one:
# lib/holdtiming.js lay()); `near`, `times` and `marks` are how the artist set it, so an
# edit opens on it; `off` is a draft's (its settings kept, its lines its own).
# `marks`: [line, the second of the song it was put at, which time round (from 0,
# left out for the first)].
MAX_FOLLOW_MS = 15 * 60 * 1000
MAX_FOLLOW_MARKS = 500
#: How many times a short drawing may draw itself under its song, and how long
#: the list that makes (lib/holdtiming.js lay()).
MAX_FOLLOW_TURNS = 99
MAX_FOLLOW_LAID = 200_000
MAX_SONG_SECONDS = 24 * 60 * 60


def _validate_follow(v):
    """An error for a song's `follow`, or None."""
    def num(x, lo, hi):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and lo <= x <= hi
    if not isinstance(v, dict):
        return "'music.follow' must be an object."
    at, ms = v.get("at"), v.get("ms")
    if at is not None and ms is None:
        return "'music.follow' must have both 'at' and 'ms', or no 'at'."
    if ms is not None and not num(ms, 100, MAX_FOLLOW_MS):
        return "'music.follow.ms' must be a number of milliseconds, 15 minutes at the most."
    if at is not None:
        if not isinstance(at, list) or not at or len(at) % 2 or len(at) > 2 * MAX_TOTAL_POINTS:
            return "'music.follow.at' must be each line's start and end, in pairs."
        last = 0
        for x in at:
            if not num(x, last, MAX_FOLLOW_MS):
                return "'music.follow.at' must be times in order, within its music."
            last = x
    if v.get("near") is not None and not num(v["near"], 0, 100):
        return "'music.follow.near' must be a number from 0 to 100."
    if v.get("times") is not None and not (num(v["times"], 1, 999) and float(v["times"]).is_integer()):
        return "'music.follow.times' must be a whole number from 1 to 999."
    if v.get("turns") is not None and not (num(v["turns"], 1, MAX_FOLLOW_TURNS) and float(v["turns"]).is_integer()):
        return f"'music.follow.turns' must be a whole number from 1 to {MAX_FOLLOW_TURNS}."
    if v.get("off") is not None and v["off"] is not True:
        return "'music.follow.off' must be true, or left out."
    marks = v.get("marks")
    if marks is not None:
        if not isinstance(marks, list) or len(marks) > MAX_FOLLOW_MARKS:
            return f"'music.follow.marks' must be a list of at most {MAX_FOLLOW_MARKS}."
        for m in marks:
            if not (isinstance(m, list) and len(m) in (2, 3, 4) and num(m[0], 0, MAX_TOTAL_POINTS)
                    and float(m[0]).is_integer() and num(m[1], 0, MAX_SONG_SECONDS)
                    and all(num(x, 0, 999) and float(x).is_integer() for x in m[2:])):
                return "'music.follow.marks' must be a line, its second of the song, which time round, and which time it is drawn."
    return None


def _validate_payload_complexity(payload):
    """Bytes are capped elsewhere; this caps STRUCTURE. Returns an error or None."""
    for box in [payload] + (payload["frames"] if isinstance(payload.get("frames"), list) else []):
        song = box.get("music") if isinstance(box, dict) else None
        if isinstance(song, dict) and song.get("follow") is not None:
            follow_error = _validate_follow(song["follow"])
            if follow_error:
                return follow_error
    speed_error = _validate_play_speed(payload.get("playSpeed"))
    if speed_error:
        return speed_error
    loop_error = _validate_play_loop(payload.get("playLoop"))
    if loop_error:
        return loop_error
    cs = payload.get("canvasSize")
    if cs is not None:
        # "huge", [], {}, and half-specified objects used to pass. The client
        # ignores them, but these are public persisted payloads and the schema
        # should mean something. (Review round 6, #8)
        if not isinstance(cs, dict):
            return "'canvasSize' must be an object."
        missing = {"cssWidth", "cssHeight"} - set(cs)
        if missing:
            return "'canvasSize' must contain cssWidth and cssHeight."
        for key in ("cssWidth", "cssHeight"):
            v = cs.get(key)
            # Pixel counts, so whole numbers only — 0.5 and 4095.75 were
            # accepted before and left the client to coerce. (Review round 4, #6)
            if isinstance(v, bool) or not isinstance(v, int) or v < 1 or v > MAX_CANVAS_EDGE:
                return (f"'canvasSize.{key}' must be a whole number between 1 and "
                        f"{MAX_CANVAS_EDGE}.")
    budget = MAX_TOTAL_POINTS
    # Which editor made it, as every player decides it: a Pad drawing's frame
    # may hold the whole budget (MAX_POINTS_PER_PAD), a Flip page a page's.
    pad = _payload_kind(payload) == "pad"
    pcap = MAX_POINTS_PER_PAD if pad else MAX_POINTS_PER_FRAME
    gcap = MAX_GROUPS_PER_PAD if pad else MAX_GROUPS_PER_FRAME
    root_strokes = payload.get("strokes", [])
    err, budget = _validate_points(root_strokes, "strokes", budget, pcap)
    if err:
        return err
    if isinstance(root_strokes, list):
        err = _validate_stroke_groups(payload.get("strokeGroups"), "strokeGroups",
                                      len(root_strokes), gcap)
        if err:
            return err
    frames = payload.get("frames")
    if frames is None:
        return None
    if not isinstance(frames, list):
        return "'frames' must be a list."
    if len(frames) == 0:
        # No editor produces an empty list: Pad sends no frames key at all and
        # Flip always has at least a page. An empty list only arrives hand-made.
        return "'frames' must contain at least one frame."
    # fps rides beside frames, so it is validated here. The player reads
    # payload.fps || 12, so a bad fps does not crash — a negative one silently
    # freezes the post on page one forever. Flip's editor only produces 6/12/24;
    # 1..60 is the accepted band, bools excluded (a bool IS an int in Python).
    fps = payload.get("fps")
    if fps is not None:
        if isinstance(fps, bool) or not isinstance(fps, (int, float)) \
                or not _finite(fps) or fps < 1 or fps > 60:
            return "'fps' must be a number between 1 and 60."
    if len(frames) > MAX_FRAMES:
        return f"At most {MAX_FRAMES} frames are allowed (got {len(frames)})."
    err = (_validate_loop(payload.get("loop"), len(frames))
           or _validate_under(payload.get("under"), len(frames))
           or _validate_beat(payload.get("beat")))
    if err:
        return err
    for i, frame in enumerate(frames):
        # Non-dict entries used to be skipped in silence by the media walker.
        if not isinstance(frame, dict):
            return f"'frames[{i}]' must be an object."
        frame_strokes = frame.get("strokes", [])
        err, budget = _validate_points(frame_strokes, f"frames[{i}].strokes", budget, pcap)
        if err:
            return err
        if isinstance(frame_strokes, list):
            err = _validate_stroke_groups(frame.get("strokeGroups"),
                                          f"frames[{i}].strokeGroups", len(frame_strokes), gcap)
            if err:
                return err
        hold = frame.get("hold")
        if hold is not None:
            # Integer only — fractional holds are not a supported concept and the
            # finite-range check alone allowed 1.5. (Review round 2, #6)
            if isinstance(hold, bool) or not isinstance(hold, int):
                return f"'frames[{i}].hold' must be a whole number."
            if hold < 1 or hold > MAX_HOLD:
                return f"'frames[{i}].hold' must be between 1 and {MAX_HOLD}."
    return None


def _is_int(n):
    return isinstance(n, int) and not isinstance(n, bool)


# Flip's Beat speed (owner, of the mock: "all yes"): how long a round of the
# pages lasts, in bars of the song, so a reopened Flip keeps Beat as its speed.
# The speed itself rides in `fps`, checked above; flip.js BEAT_BARS offers the
# same four, and verify_sharedrules holds the two together.
BEAT_BARS = (0.25, 0.5, 1, 2)


def _validate_beat(beat):
    # Absent is the default and every post before Beat existed.
    if beat is None:
        return None
    if not isinstance(beat, dict):
        return "'beat' must be an object."
    unknown = set(beat) - {"bars"}
    if unknown:
        return f"'beat' has an unknown key: {sorted(unknown)[0]!r}."
    bars = beat.get("bars")
    if isinstance(bars, bool) or not isinstance(bars, (int, float)) or bars not in BEAT_BARS:
        return "'beat.bars' must be one of 0.25, 0.5, 1 or 2."
    return None


def _validate_loop(loop, n_frames):
    # Absent is the default and every post before loops existed. Present, it
    # names pages by 0-based index, inclusive, and carries exactly one of
    # times / ms / forever -- the shape lib/holdtiming.js loopOf() accepts.
    if loop is None:
        return None
    if not isinstance(loop, dict):
        return "'loop' must be an object."
    unknown = set(loop) - {"from", "to", "times", "ms", "forever"}
    if unknown:
        return f"'loop' has an unknown key: {sorted(unknown)[0]!r}."
    a, b = loop.get("from"), loop.get("to")
    if not (_is_int(a) and _is_int(b)) or a < 0 or b < a or b >= n_frames:
        return "'loop.from' and 'loop.to' must be page indices with from <= to."
    kinds = [k for k in ("times", "ms", "forever") if k in loop]
    if len(kinds) != 1:
        return "'loop' must carry exactly one of 'times', 'ms' or 'forever'."
    k = kinds[0]
    v = loop[k]
    if k == "forever" and v is not True:
        return "'loop.forever' must be true."
    if k == "times" and not (_is_int(v) and 2 <= v <= MAX_LOOP_TIMES):
        return f"'loop.times' must be a whole number from 2 to {MAX_LOOP_TIMES}."
    if k == "ms" and not (_is_int(v) and LOOP_MS_MIN <= v <= LOOP_MS_MAX):
        return f"'loop.ms' must be a whole number from {LOOP_MS_MIN} to {LOOP_MS_MAX}."
    return None


def _validate_under(under, n_frames):
    # THE PAGE UNDERNEATH: page `page` painted beneath pages from..to (0-based,
    # inclusive) -- the shape lib/holdtiming.js underOf() accepts, exactly.
    # Absent is the default and every post before it existed.
    if under is None:
        return None
    if not isinstance(under, dict):
        return "'under' must be an object."
    unknown = set(under) - {"page", "from", "to"}
    if unknown:
        return f"'under' has an unknown key: {sorted(unknown)[0]!r}."
    p, a, b = under.get("page"), under.get("from"), under.get("to")
    if not (_is_int(p) and _is_int(a) and _is_int(b)) or not 0 <= p < n_frames \
            or a < 0 or b < a or b >= n_frames:
        return "'under.page', 'under.from' and 'under.to' must be page indices with from <= to."
    if a <= p <= b:
        return "'under.page' cannot be one of the pages it sits under."
    return None


def _validate_payload_media(payload):
    # First error wins; returns None when everything is acceptable.
    for value, kind, cap, label in _iter_media_items(payload):
        err = _validate_media_data_url(value, kind, cap, label)
        if err:
            return err
    return None


# THE PERSON READS THE REFUSAL (after v326, the server review). The editors
# show a refusal's words as they are, and these named the field: "Couldn't
# post. 'frames[0].photo.data' is too large (8200 kB; limit 8000 kB)." on a
# Flip with a big screenshot. media_refusal() says it in plain words and hands
# the field's version back as the detail, for an API caller to match on.
_MEDIA_SLOT = (("music", "The music"), ("photo", "The photo"),
               ("baseSnapshot", "The drawing's picture"), ("thumbnail", "The card's picture"),
               ("wrap.paper.tune", "The gift's music"), ("wrap.paper", "The wrapping paper"))


def _media_words(label, err, verb="post"):
    slot = next((name for key, name in _MEDIA_SLOT if key in label), "A file")
    m = re.search(r"too large \((\d+) kB; limit (\d+) kB\)", err)
    if m:
        return (f"{slot} is too big to {verb} ({int(m.group(1)) / 1000:.1f} MB; up to "
                f"{int(m.group(2)) / 1000:g} MB). Try a smaller one.")
    m = re.search(r"too large \((\d+)x(\d+); limit (\d+) px", err)
    if m:
        return (f"{slot} is too big to {verb} ({m.group(1)}\u00d7{m.group(2)}; up to "
                f"{m.group(3)} px a side). Try a smaller one.")
    if "too many pixels" in err:
        return f"{slot} has too many pixels to {verb}. Try a smaller one."
    m = re.search(r"too long \((\d+)s; limit (\d+)s\)", err)
    if m:
        return (f"{slot} is too long to {verb} ({m.group(1)} s; up to {m.group(2)} s). "
                f"Try a shorter one.")
    if "SVG" in err:
        return f"{slot} can't be an SVG file. Try a PNG or a JPEG."
    return f"{slot} couldn't be read. Try another file."


def media_refusal(payload, verb="post"):
    """(words for the person, detail for an API caller), or None. `verb` is
    what the person was doing: posting, or saving a draft to their account."""
    for value, kind, cap, label in _iter_media_items(payload):
        err = _validate_media_data_url(value, kind, cap, label)
        if err:
            return _media_words(label, err, verb), err
    return None


# --- Everything the checks above do NOT bound --------------------------------
# THE CAPS ABOVE ARE EXCELLENT WHERE A CAP EXISTS, AND ABSENT ONE KEY AWAY.
# _iter_media_items walks four slots; _validate_payload_complexity walks points,
# frames, groups, hold and canvasSize. Every OTHER key rides into payload_json
# verbatim, and creation.py preserves unknown keys on purpose so a client version
# bump does not need a server release. Nothing measured what that costs.
#
# Measured, against this tree: gzip of {"strokes":[],"junk":"A"*24_000_000} is
# 23,387 bytes on the wire, returns 201 in 0.43s, and writes a 24 MB row that
# GET hands back in full. At 20 posts/hour/IP that is ~480 MB/hour/IP, from an
# anonymous client, with no CSRF on the standalone default. The note at the head
# of this section names that exact figure as the reason the media caps exist --
# and it is still achievable by using a key the schema does not know.
#
# A CAP ON THE WHOLE PAYLOAD WOULD BE THE WRONG CONTROL, and the arithmetic is
# why: MAX_TOTAL_POINTS is 200,000 and a point serialises to ~87 bytes, so a
# structurally VALID drawing can legitimately reach ~17 MB. Any total-size cap
# loose enough to admit that is too loose to stop the attack, and any cap tight
# enough to stop it rejects real work. So this measures the REMAINDER: the
# payload with the parts other validators already bound removed. For a real
# Skribl that remainder is a few hundred bytes of metadata whatever the drawing
# weighs, which is what makes a tight limit safe here and nowhere else.
MAX_PAYLOAD_EXTRA_BYTES = _env_int("SKRIBL_MAX_PAYLOAD_EXTRA_BYTES",
                                   256_000, minimum=1024)


# THE PENS A PAPER CHANGES (lib/brushes.js PENS), and Watercolor's (lib/
# watercolor.js), the one word a line's first point may carry beyond the
# rule's keys.
PENS = ("ink", "pencil", "water")

# WATERCOLOR (lib/watercolor.js; the owner's "All yes", Dec 16, to its mock):
# a water line's first point carries its paint and its brush's settings in
# `wc`, and a paper's moment (Wet paper, Dry paper, a tilt, a take's end) is
# a one-point line whose `wc` says which. Bounded here key by key, so it is
# never the measured remainder, and anything else under `wc` is refused.
WATER_PAINTS = frozenset(("hansa", "ochre", "cadred", "rose", "violet", "ultra", "phthalo",
                          "cerulean", "indigo", "pgreen", "sap", "sienna", "payne", "white"))
WATER_SETTINGS = {"w": (1, 12), "b": (0, 100), "g": (10, 100), "e": (0, 100)}
WATER_MOMENTS = ("wet", "dry", "tilt", "done")


def _water_error(wc):
    """Why a point's `wc` is not Watercolor's, or None. A brush's: `p`, at
    most two paints, each [one of WATER_PAINTS, its share in (0, 1]] (none is
    clear water), and its four settings in their ranges. A moment's: `do`,
    one of WATER_MOMENTS, and for a tilt `a`, its degrees, 0 to 60."""
    if not isinstance(wc, dict):
        return "must be an object"
    if "do" in wc:
        if wc["do"] not in WATER_MOMENTS:
            return "names no moment of the paper's"
        if set(wc) - {"do", "a"}:
            return "carries more than a moment"
        if "a" in wc and wc["do"] != "tilt":
            return "gives degrees to a moment that is not a tilt"
        if wc["do"] == "tilt" and (not _finite(wc.get("a")) or not 0 <= wc["a"] <= 60):
            return "has a tilt out of range"
        return None
    if set(wc) - {"p", *WATER_SETTINGS}:
        return "carries more than a brush's paint and settings"
    paints = wc.get("p")
    if not isinstance(paints, list) or len(paints) > 2:
        return "must name at most two paints"
    for pair in paints:
        if not (isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], str)
                and pair[0] in WATER_PAINTS and _finite(pair[1]) and 0 < pair[1] <= 1):
            return "names a paint it has not got"
    for key, (lo, hi) in WATER_SETTINGS.items():
        v = wc.get(key)
        if not _finite(v) or not lo <= v <= hi:
            return f"has its '{key}' out of range"
    return None


def _point_remainder(p):
    """What a stroke point carries that no validator bounds, or None.

    x, y and size are bounded by _validate_points. The rest of a point the
    editors write (lib/pointwrite.js) is a short colour, a time, two flags and,
    on a line's first point, the pen that drew it (`pen`, one of PENS: the
    pens on the papers, lib/grain.js) and a water line's paint (`wc`, checked
    by _validate_points), and those are bounded here by their type; anything
    else, or any of those holding something other than its type, is the
    remainder and is measured.

    POINTS WERE THE KEY ONE LEVEL DOWN (v321 preflight, PF-014). The skeleton
    used to blank strokes entirely, on the reasoning that points are bounded;
    their COUNT and coordinates are, their other keys never were. One point
    carrying a 3 MB string, gzipped to 3 KB on the wire, was stored and served
    whole -- the attack the section above describes, one level down."""
    rest = None
    for k, v in p.items():
        if k in ("x", "y", "size"):
            continue
        if k == "t" and isinstance(v, (int, float)) and not isinstance(v, bool):
            continue
        if k in ("start", "erase") and isinstance(v, bool):
            continue
        if k == "pen" and v in PENS:
            continue
        if k == "wc" and p.get("pen") == "water" and _water_error(v) is None:
            continue
        if k == "color" and isinstance(v, str) and len(v) <= 32:
            continue
        if rest is None:
            rest = {}
        rest[k] = v
    return rest


def _payload_skeleton(payload):
    """The payload with every already-bounded container emptied.

    Shallow copies of the containers, except strokes: each point is visited
    once for what it carries beyond the bounded keys (_point_remainder), and a
    real drawing's points contribute nothing.
    """
    def strip(node):
        if not isinstance(node, dict):
            return node
        out = dict(node)
        # Bounded by _validate_points / _validate_stroke_groups, except what a
        # point carries beyond them.
        if "strokes" in out:
            pts = out["strokes"]
            out["strokes"] = ([r for r in (_point_remainder(p) for p in pts
                                           if isinstance(p, dict)) if r]
                              if isinstance(pts, list) else [])
        if "strokeGroups" in out:
            out["strokeGroups"] = []
        # Bounded by _validate_payload_media, per item and by type.
        for key in ("music", "photo"):
            item = out.get(key)
            if isinstance(item, dict) and "data" in item:
                shrunk = dict(item)
                shrunk["data"] = ""
                out[key] = shrunk
        if "baseSnapshot" in out:
            out["baseSnapshot"] = ""
        return out

    out = strip(payload)
    for key in ("thumbnail", "thumbnailSmall"):
        if key in out:
            out[key] = ""
    frames = out.get("frames")
    if isinstance(frames, list):
        out["frames"] = [strip(f) for f in frames]
    return out


def _validate_payload_extra(payload):
    """Caps what no other validator bounds. Returns an error or None."""
    try:
        # allow_nan=False: a NaN or an Infinity anywhere a browser cannot read
        # back is refused here rather than stored (Python's json reads them).
        extra = len(json.dumps(_payload_skeleton(payload), separators=(",", ":"),
                               default=str, allow_nan=False))
    except (TypeError, ValueError, RecursionError):
        # Unserialisable or pathologically nested. It arrived as JSON, so this
        # is not a shape we produced -- refuse it rather than carry it into the
        # column and find out at render time.
        return "Drawing data could not be read."
    if extra > MAX_PAYLOAD_EXTRA_BYTES:
        return (f"Drawing data carries too much extra content "
                f"({extra} bytes; limit {MAX_PAYLOAD_EXTRA_BYTES}).")
    return None
