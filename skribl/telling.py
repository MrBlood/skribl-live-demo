"""WHAT A DRAWING SHOWS, FOR SOMEBODY WHO CAN'T SEE IT. THE ONE PLACE ON THE
SERVER THAT KNOWS IT (FUTURE.md 6ay, B07; DECISIONS.md, "Describe a drawing":
the owner's Yes to A of its three ways, Dec 30).

Two things, and both are HEARD, never shown:

    told    the few words its maker wrote: "A cat sitting up very straight,
            looking sideways, as if she hasn't noticed you."
            SkriblPost.told; None where nobody has written any.
    inks    what the drawing knows by itself: the colors it is drawn in, by how
            much of it each one is, off its own recording.
            SkriblPost.inks: "black pink purple"; "" where there are none (a
            photo and no line), None where nobody has looked yet.

SO EVERY DRAWING SAYS SOMETHING. With words of its maker's it says those, and
then what a press does: "A cat sitting up very straight... Play Theo's drawing,
drawn in 32 seconds." With none, what it knows: "Theo's drawing, in black, pink
and purple, drawn in 32 seconds. Play."

NO COMPUTER GUESSES AT IT. That would send a drawing to somebody else, and cost,
and be wrong about a doodle: its maker knows what they drew.

THE WORDS ARE THE DRAWING'S, for everybody who may see it (a Bloob, the words on
its back, can be just for its maker: bloobs.py). They ride in a post's payload as
`told`, taken out before anything measures the drawing (creation.py _take_told),
in a draft and a file under the same name, and are changed on a drawing that is
posted without its being a new version (describe_drawing): nothing anybody sees
has changed.

A WRAPPED DRAWING TELLS NOTHING UNTIL IT IS OPENED, its words nor its colors: it
is a surprise to whoever sees it, and so to whoever hears it.

  * check_told(said)       what somebody wrote, as it is kept; ToldRefused
  * inks_of(payload)       a drawing's colors, for its column
  * ink_name("#7c5cff")    "purple": lib/describe.js has the same rule, for the
                           line that tells a maker what is heard if they write
                           nothing (verify_told holds the two together)
  * heard(item, whose)     what a player says at rest, and what a press does
  * heard_words(item, whose)  the same where a post's own words are in front
  * heard_as(name, item)   a tile's name, or a link's, with what it shows
  * knows(item)            ", in black and pink, drawn in 32 seconds", for a
                           name that says whose it is already
  * describe_drawing(...)  its maker's words on a drawing that is posted
"""
import math
import re

from .deletion import SkriblNotFound, SkriblRefused, _authorised_post, take_newest
from .models import SkriblPost, session

#: Letters somebody may write, counted as a browser counts them (UTF-16): a
#: post's own number, and room for a drawing of many parts.
MAX_TOLD = 500

#: Colors named, the most of it first; what is left is "other colors".
SAY = 3
#: Less of it than this is a slip of the pen, and is not named.
LEAST = 0.01

#: What no voice can say: a control character of a paste, and the marks that
#: turn a line of text around.
_UNSAID = re.compile("[\x00-\x1f\x7f-\x9f\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
#: The two ways a point says its color (lib/recolorplay.js hexOf): "#rrggbb", an
#: alpha after it or not, and "rgba(r, g, b, a)", which is every see-through ink:
#: Watercolor, Marker, Pencil, Airbrush, and any pen with its Opacity down.
_HEX = re.compile(r"#([0-9a-fA-F]{6})(?:[0-9a-fA-F]{2})?")
_RGBA = re.compile(r"rgba?\( *([0-9]{1,3}) *, *([0-9]{1,3}) *, *([0-9]{1,3}) *(?:, *([0-9.]{1,20}) *)?\)", re.I)


class ToldRefused(ValueError):
    """What was handed for a drawing's description is not one, or is too long,
    in words for the person."""

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def check_told(said):
    """What somebody wrote, as it is kept: one line, its spaces tidied (it is
    read aloud, and a voice has no paragraphs), or None for nothing."""
    if said is None:
        return None
    if not isinstance(said, str):
        raise ToldRefused("A drawing's description is words.")
    text = said.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "ignore")      # (half a character, cut in two by a paste)
    text = " ".join(_UNSAID.sub(" ", text).split())
    if len(text) + sum(1 for c in text if ord(c) > 0xFFFF) > MAX_TOLD:
        raise ToldRefused(f"That description is a little long: {MAX_TOLD} characters at most.")
    return text or None


# ---- What it knows by itself -------------------------------------------------

def _oklch(color):
    """How light a color is, how strong, and which way round the wheel (OKLab:
    distances in it are the ones an eye sees)."""
    def lin(at):
        c = int(color[at:at + 2], 16) / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = lin(1), lin(3), lin(5)
    q = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    x = 1.9779984951 * q - 2.4285922050 * m + 0.4505937099 * s
    y = 0.0259040371 * q + 0.7827717662 * m - 0.8086757660 * s
    return (0.2104542553 * q + 0.7936177850 * m - 0.0040720468 * s, math.hypot(x, y),
            math.degrees(math.atan2(y, x)) % 360)


def ink_name(color):
    """What people call a color, in one of twelve plain words. CALIBRATED on
    what people do call them (a survey of 949 named colors, Dec 30): of the 624
    whose name ends in one of these words, 86 in a hundred are given that very
    word, and 96 a word of the name ("orange pink" said as red, "blue purple" as
    blue). Every color of the Pad's own row is right, and so is its ink, which
    is a very dark violet and which everybody calls black.

    lib/describe.js inkName is this, line for line."""
    light, strong, way = _oklch(color)
    if (light < 0.27 and strong < 0.07) or (light < 0.2 and strong < 0.09) or light < 0.13:
        return "black"
    if strong < (0.035 if 0.3 < light < 0.9 else 0.025):
        return "white" if light > 0.93 else "gray"
    if way < 24 or way >= 338:
        if light > 0.66 or (strong > 0.1 and light > 0.55 and (way >= 338 or way < 10)):
            return "pink"
        return "purple" if 338 <= way < 352 and light < 0.5 else "red"
    if way < 45:
        if light > 0.76:
            return "pink"
        if strong < 0.1 or (light < 0.42 and way > 30):
            return "brown"
        return "red" if way < 36 else "orange" if light > 0.54 else "brown"
    if way < 78:
        if (strong > 0.15 and light > 0.54) or (strong >= 0.105 and light > 0.66):
            return "orange"
        return "brown" if light < 0.66 else "tan"
    if way < 112:
        if light < 0.64:
            return "brown" if way < 104 else "green"
        return "yellow" if strong >= 0.095 else "tan"
    if way < 193:
        return "green"
    if way < 278:
        return "blue"
    if way < 292:
        return "blue" if light < 0.5 or light > 0.8 else "purple"
    if way < 326:
        return "purple"
    return "purple" if light < 0.56 or (strong < 0.1 and light < 0.7) else "pink"


def _ink(said):
    """"#rrggbb" for a color as a point says it; None for one that says none, or
    that nobody could see."""
    got = _HEX.fullmatch(said)
    if got:
        return "#" + got[1].lower()
    got = _RGBA.fullmatch(said)
    if not got or got[4] is not None and not got[4].strip("0."):
        return None
    return "#" + "".join(f"{min(255, int(n)):02x}" for n in got.group(1, 2, 3))


def inks_of(payload):
    """The colors a drawing is drawn in, the most of it first, as its column
    keeps them: "black pink purple"; "" for a drawing with no line.

    HOW MUCH OF IT a color is: how far its lines go times how wide they are, a
    dot its own width across; every page of a Flip. What was rubbed out is not
    ink, and neither is a line in the paper's own color, which is how some
    people rub out (over a photo it is seen, and is: a Flip's one photo is under
    every page, and its first says so); nor clear water, which has no paint in it
    (Watercolor's: lib/watercolor.js). A see-through ink is the color it was picked
    as: blue, laid thin, is blue. Pure, and one walk of the points.
    lib/describe.js inksOf is this, line for line."""
    if not isinstance(payload, dict):
        return ""
    frames = payload.get("frames")
    pages = [f for f in frames if isinstance(f, dict)] if isinstance(frames, list) and frames else [payload]
    photo = any(page.get("photo") for page in pages)
    much, read = {}, {}
    for page in pages:
        points, ground = page.get("strokes"), page.get("background")
        ground = ground.get("color") if isinstance(ground, dict) else None
        ground = _ink(ground) if isinstance(ground, str) and not photo else None
        last, clear = None, False
        for p in points if isinstance(points, list) else ():
            if not isinstance(p, dict):
                last = None
                continue
            x, y, size, color = p.get("x"), p.get("y"), p.get("size"), p.get("color")
            if not (isinstance(x, (int, float)) and isinstance(y, (int, float)) and isinstance(size, (int, float))
                    and isinstance(color, str)):
                last = None
                continue
            if p.get("start") or last is None:
                clear = isinstance(p.get("wc"), dict) and not p["wc"].get("p")
            go = size if p.get("start") or last is None else math.hypot(x - last[0], y - last[1])
            last = (x, y)
            if not p.get("erase") and not clear:
                if color not in read:
                    read[color] = _ink(color)
                color = read[color]
                if color and color != ground:
                    much[color] = much.get(color, 0.0) + go * size
    named = {}
    for color, n in much.items():
        if math.isfinite(n) and n > 0:
            name = ink_name(color)
            named[name] = named.get(name, 0.0) + n
    whole = sum(named.values())
    return " ".join(k for k, n in sorted(named.items(), key=lambda e: (-e[1], e[0])) if n >= whole * LEAST)


def said_inks(inks):
    """"black", "black and pink", "black, pink and purple", "black, pink,
    purple and other colors"; "" for none, and where nobody has looked."""
    names = (inks or "").split()
    if len(names) > SAY:
        names = names[:SAY] + ["other colors"]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1] if names else ""


# ---- How it is said ----------------------------------------------------------

def _count(n, one):
    return f"{n} {one}" + ("" if n == 1 else "s")


def spoken(ms):
    """How long a drawing took, for a voice: the line's own number
    (lib/replayline.js words(), whose rounding is half up), its words whole.
    "32 seconds", "4 minutes", "1 hour 5 minutes"."""
    ms = max(0, float(ms or 0))
    s, m = int(ms / 1000 + 0.5), int(ms / 60000 + 0.5)
    if s < 60:
        return _count(max(1, s), "second")
    if m < 60:
        return _count(m, "minute")
    return _count(m // 60, "hour") + (" " + _count(m % 60, "minute") if m % 60 else "")


def _over(ms):
    """"over 3 weeks", where a drawing was made across days (lib/replayline.js
    madeOver)."""
    d = float(ms or 0) / 864e5
    if d < 2:
        return ""
    half = lambda v: int(v + 0.5)  # noqa: E731 -- Math.round
    n, one = ((half(d), "day") if d < 14 else (half(d / 7), "week") if d < 61 else (half(d / 30.44), "month") if d < 730
              else (half(d / 365.25), "year"))
    return "over " + _count(n, one)


def _took(item, hands=False):
    """"drawn in 32 seconds", "12 pages", "drawn in 2 hours, over 3 weeks"; ""
    where a drawing does not say. One of several hands (docs/INTEGRATION.md, "A
    drawing of several hands") has a line of its host's own, which its player
    says ("Ana + Theo, 20 sec"): only with `hands` is it said here, the hands'
    time together."""
    line = item.get("line") or {}
    if (line.get("parts") or line.get("by")) and not hands:
        return ""
    pages, drawn = line.get("pages"), line.get("drawn")
    said = (f"{pages} pages" if isinstance(pages, int) and pages > 1
            else f"drawn in {spoken(drawn)}" if isinstance(drawn, (int, float)) and drawn > 0 else "")
    over = _over(line.get("over")) if said else ""
    return f"{said}, {over}" if over else said


def _sentence(words):
    """What somebody wrote, ending as a sentence does, so a voice draws breath
    before it says what a press does."""
    return words if any(c in ".!?\u2026" for c in words[-2:]) else words.rstrip(" ,;:-\u2013\u2014") + "."


def _wrapped(item):
    return isinstance(item.get("wrap"), dict)


def _in_front(item):
    """WHERE A POST'S OWN WORDS ARE IN FRONT (describe_posts' `front`) they are
    what a picture of it shows, so they are all that is said of one: nothing of
    the drawing behind them, which nobody has been shown."""
    return bool((item or {}).get("front"))


def told_in(item):
    """The words of a drawing somebody may be told of, as a sentence (its own,
    where they are in front); None for one with none, and for a wrapped one."""
    told = (item or {}).get("says" if _in_front(item) else "told")
    return _sentence(told) if told and not _wrapped(item) else None


def _known(item, hands=False):
    inks, took = "" if _wrapped(item) else said_inks(item.get("inks")), _took(item, hands)
    return (f", in {inks}" if inks else "") + (f", {took}" if took else "")


def knows(item):
    """What a drawing knows by itself, to go on from a name that has said whose
    it is: ", in black, pink and purple, drawn in 32 seconds", or part of that,
    or "". Of a wrapped one the time alone, as its tag says."""
    return _known(item, hands=True) if item and not _in_front(item) else ""


def heard_as(name, item):
    """A name with what it shows: what a tile, or any link with a drawing in
    it, is called. "Our cat, art by Theo. A cat sitting up very straight. Drawn
    in 32 seconds", or with no words of its maker's "Our cat, art by Theo, in
    black, pink and purple, drawn in 32 seconds"."""
    told = told_in(item)
    if not told:
        more = knows(item)
        return (name[:-1] if more and name.endswith(".") and not name.endswith("..") else name) + more
    took = "" if _in_front(item) else _took(item, hands=True)
    return f"{_sentence(name)} {told}" + (f" {took[:1].upper()}{took[1:]}" if took else "")


def heard_words(item, whose="this Bloob"):
    """The same two for a post whose own words are in front (describe_posts'
    `front`): what they say, as anybody who sees them reads them, and then the
    press, which writes them out. `whose` is "Theo's Bloob"."""
    return {"told": _sentence(item["says"]) if item.get("says") else None, "label": f"Play {whose}"}


def heard(item, whose="this Skribl"):
    """{"told", "label"} for a drawing's player (skribl_inline's own two):
    `told` is what is said before the press, or None; `label` what a press does,
    which begins with Play. `item` is describe_posts' own, or None; `whose` is
    the host's words for it: "Theo's drawing".

    HOW LONG IT TOOK is said here, its words whole, wherever `told` is; else its
    player says it, as it always has, and for one of several hands too, whose line
    is its host's (_took). A WRAPPED ONE keeps `told` until its paper is off, and
    says then the colors it is drawn in where its maker said nothing: "In black and
    pink. Play Theo's drawing, drawn in 32 seconds"."""
    play = f"Play {whose}"
    if not item:
        return {"told": None, "label": play}
    told, inks, took = item.get("told"), said_inks(item.get("inks")), _took(item)
    if told or (inks and _wrapped(item)):
        return {"told": _sentence(told or f"In {inks}"), "label": play + (f", {took}" if took else "")}
    if not inks:
        return {"told": None, "label": play}
    return {"told": whose[:1].upper() + whose[1:] + _known(item) + ".", "label": "Play"}


# ---- Its maker's words, on a drawing that is posted --------------------------

def describe_drawing(public_id, said, *, author_id=None, require_author=True):
    """Put its maker's words on a drawing that is posted already, or take them
    off (None, or nothing but spaces): the words as they are kept, or None.

    Authorised as changing it is (deletion._authorised_post). NOT A NEW VERSION
    of it, as a change to the drawing is (creation.replace_post): what everybody
    sees is what it was, so its link, its date and its pictures are as they
    were. Raises SkriblNotFound, SkriblRefused (one that was taken down) or
    ToldRefused. Flushes; never commits."""
    told = check_told(said)
    post = _authorised_post(public_id, author_id, require_author, None)
    if post.replaced_by:
        raise SkriblNotFound()
    post = take_newest(post)
    if post.visibility == SkriblPost.WITHHELD:
        raise SkriblRefused("This drawing was taken down, so it can't be changed.")
    post.told = told
    session().flush()
    return told
