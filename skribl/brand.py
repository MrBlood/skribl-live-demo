"""A host's brand on Skribl's own editors (docs/INTEGRATION.md, "Your brand
on Skribl's editors (`brand_resolver`)").

The Pad and Flip wear Skribl's mark at the top and say Skribl's hello the
first time they open. A host that serves them at an address of its own may
give them its own instead, PER REQUEST: the mark at the top (its own markup,
or a template it names), the label that names it, and a first-open hello of
its own with the key a browser remembers it by. The host decides by whatever
the request carries (the address it came to, say). Answering nothing is
Skribl as it is, byte for byte: the editors' templates take today's branch
whenever the answer is None.

    skribl.init_skribl(app, ..., brand_resolver=fn)    # or set_brand_resolver(fn, app=app)

`fn()` is called in the request, once for each editor page (the Pad, Flip,
and the Pad at "/" where the host asked for that route) and once for How it
works' pages, which the page asks for once it is up (helppages.py), and answers
None or a mapping of:

    mark           the host's own markup for the mark (an <svg>, or an <img>),
                   trusted as the host's own HTML. An <svg> drawn in paths
                   also stands under the drawing on the card a drawing posted
                   from that page shows when shared, in place of Skribl's star
                   and name (lib/postedcard.js); any other markup leaves the
                   card Skribl's; or
    mark_template  the name of a template the app's loader finds, rendered
                   in the request in its place;
    label          what names it, 1 to 40 characters: the lockup and the
                   page's heading read "<label> Pad" and "<label> Flip", the
                   hello is "<label>'s signature", and the words that name
                   the app the person is in say it (the tab, Post, the post
                   sheet, How it works, the menu's editors, the empty canvas;
                   the tool's own words stay Skribl's). Required with any of
                   the others;
    hello          the hello's drawing: a Skribl payload (a Flip, as
                   harness/tools/make_hello.py makes Skribl's), as a path on
                   this site, since Skribl's pages fetch from their own origin
                   only (connect-src 'self');
    hello_key      the key the browser remembers the host's hello as seen by:
                   letters, digits, ".", "_" and "-", up to 64, and not
                   Skribl's own, so somebody who met Skribl's hello still
                   meets the host's once. Given with `hello`, never without.

and, any of them with or without the five above, the host's own places:

    back           True: the Pad's and Flip's own pages lead with a back
                   arrow, in the place and at the size of the close they lead
                   with in a host's composer, going back where the person
                   came from: shown only when the page before was this
                   site's and there is a step back to take
                   (_skribl_back_boot.html); never in a composer;
    library        the ☰'s Library tile goes to the host's own page for a
                   person's drawings: a mapping of `href` (a path on this
                   site), `label` (its word, 1 to 24 characters) and `name`
                   (what it is called aloud, 1 to 60); the tile wears a
                   person, for a person's own page. Skribl's Library
                   (/library) sends people there;
    gallery        the ☰'s Public gallery goes to the host's own: `href`,
                   `label` (1 to 24) and `sub` (its second line, 1 to 60).
                   Skribl's Gallery (/gallery) sends people there, and a
                   drawing's link page's ⋯ names it as the ☰ does;
    home           a drawing's link page leads with the way home to the
                   host (`href`, and `label`, 1 to 24: "‹ <label>"), the
                   pill create_blueprint's home_url gives, for this request;
    make           its "Make your own Skribl" goes to the host's own place
                   to make one and says so: `href` and `label` (1 to 40);
    own_app        True: the brand dresses Skribl's own app too, opened from
                   Skribl's own Home Screen icon (below), as it does a
                   browser; without it, that app stays Skribl's;
    door           in that app, where an icon's first screen has no way back,
                   the ☰'s way to the host, before Settings: `href`, `label`
                   (1 to 24), `sub` (its second line, 1 to 60) and `icon` (a
                   path on this site to a square picture, the host's own
                   icon). Shown in Skribl's own app alone, and only with
                   `own_app`;
    app            the host's own Home Screen app, so an icon added from the
                   Pad or Flip at this address is the host's (one icon, one
                   sign-in): `manifest` (a path on this site to the host's
                   web app manifest), `name` (what the Home Screen calls it,
                   1 to 24) and `icon` (a path on this site to its square
                   icon). The page links the host's manifest and icon in
                   place of Skribl's, and the ☰'s Add to Home Screen, its card
                   and its steps say the host's name with its icon;
    how            the host's own How it works: the Pad's and Flip's own end
                   with a line to it, `href` and `label` (1 to 40, "How
                   <label> works", say);
    credit         a credit at the end of a GIF or a video made on the Pad or
                   Flip (I28): `label` (1 to 40, the name it was drawn on:
                   "drawn on <label>"), `icon` (a path on this site to a
                   square picture, beside the words) and, for somebody signed
                   in, `who` (1 to 40, how the host names them: "@ana") and
                   `name` (1 to 40, the name they go by, "Ana": what a video's
                   opening writes for them unless they type another). The
                   Export sheet then offers Ending, Credit or None, Credit
                   first, and the files end with it (lib/exportcredit.js); a
                   PNG never. Without it there is no such row, and every file
                   ends as it always has;
    blank          what the host has about a blank paper: one to four paths on
                   this site to scripts of its own, in the order they run. The
                   Pad and Flip bring them only once the page is up, no finger,
                   pen or key has moved for two and a half seconds, and there is
                   still nothing on the paper, so nobody who opens it and draws
                   ever waits for them, or has them. A new drawing's or a new
                   flip's paper alone: never a face's, a wrapping paper's, a
                   tune's or a letter's. What they put there is the host's to
                   take away again: it may catch no touch, and it is no part of
                   the drawing.

THE MARK IS DRAWN IN SKRIBL'S HAND and stands in the slot Skribl's own takes,
so nothing in the header moves: the hand is 30 units tall
(_skribl_brand_mark.html: the baseline at 23.4, a pen 2.3 wide), drawn at the
signature's scale (36px to 30 units, 26 on a phone); a box taller than the
hand hangs the rest below the line, read from the markup's own viewBox; and
the slot keeps the signature's 65 units of width, so the mode word beside it
stays where it was. It wears the signature's press, and its currentColor is
Skribl's purple; what the markup colours itself keeps its own colour
(styles.css and flip.css, A HOST'S OWN MARK).

SKRIBL'S OWN APP IS SKRIBL'S, UNLESS THE HOST SAYS `own_app`. Opened from
Skribl's own Home Screen icon (its manifest's start address carries ?app=1,
and the rest of that app's visit keeps it in a cookie: routes.py,
skribl_manifest and _keep_own_app), the Pad and Flip on their own pages wear
Skribl's mark and say Skribl's hello, their ☰ keeps Skribl's Library and
Gallery, and those pages are Skribl's own: the host's answer there counts
only when it says `own_app` (the owner's yes, Dec 13: at the site's own
address, the Pad is the site's in Skribl's icon too), and then its `door` is
the app's way to the host. In a host's composer (compose=1) the answer counts
as ever: that is the host's page, wherever it was opened.

FAILS LOUDLY. A wrong answer (an unknown key, a hello without its key, a key
or an address Skribl cannot put in the page safely, a box drawn at another
scale) raises at once, on the first page that asks, rather than half-applying
a brand. A resolver that raises is not caught either, as a feed filter's is
not.

Skribl knows nothing of any host: nothing here is named for one.
"""
import re
from collections.abc import Mapping

from flask import current_app, render_template, request
from markupsafe import Markup

from .security import _FORCE_SECURE

#: The key Skribl's own hello is remembered as seen by. The page's head reads
#: it (_skribl_hello_boot.html) and lib/hello.js marks it, both by default.
HELLO_KEY = "skribl.hello.v2"

#: What the engine keeps as the title of a drawing posted or saved with no
#: name (creation.py, drafts.py), and what Skribl's own pages say for one.
#: Data, so it stays as it is; a host's page says its own words for it
#: (page_words, shown_title).
UNTITLED = "Untitled Skribl"

#: The height of the hand Skribl's mark is drawn in, in its own units.
HAND_UNITS = 30.0

#: A box this far from the hand (half to twice it) is a mark drawn at another
#: scale: in the header it would stand at a size nobody chose.
UNITS_RANGE = (15.0, 60.0)

#: SKRIBL'S OWN APP: the query its manifest's start address carries, and the
#: cookie that keeps it for the rest of that app's visit (in_own_app).
APP_PARAM = "app"
APP_COOKIE = "skribl_app"

_LOOK = ("mark", "mark_template", "label", "hello", "hello_key")
#: A host's own places (the ☰'s Library and Public gallery): the words each
#: takes, the address first, and how long each of the others may be.
_PLACES = {"library": (("href", 0), ("label", 24), ("name", 60)),
           "gallery": (("href", 0), ("label", 24), ("sub", 60)),
           "home": (("href", 0), ("label", 24)),
           "make": (("href", 0), ("label", 40)),
           # a 0 is an address (a path on this site): the door's icon
           "door": (("href", 0), ("label", 24), ("sub", 60), ("icon", 0)),
           "app": (("manifest", 0), ("name", 24), ("icon", 0)),
           "how": (("href", 0), ("label", 40))}
_KEYS = _LOOK + ("back", "own_app", "credit", "blank") + tuple(_PLACES)
_HELLO_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")
_VIEWBOX = re.compile(r"<svg\b[^>]*?\bviewBox\s*=\s*([\"'])([^\"']*)\1", re.I | re.S)
_UNSET = object()
_RESOLVER = None


def set_brand_resolver(fn, app=None):
    """Install `fn() -> None | mapping` for the editors' brand (see the module
    docstring). With `app`, for that application alone; without, for every
    application in the process that has none of its own (one app per process
    only: another app's address would get this one's brand)."""
    if fn is not None and not callable(fn):
        raise TypeError("brand resolver must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["brand_resolver"] = fn
        return
    global _RESOLVER
    _RESOLVER = fn


def _resolver():
    fn = _RESOLVER
    try:
        local = current_app.extensions.get("skribl", {}).get("brand_resolver", _UNSET)
        if local is not _UNSET:
            fn = local
    except RuntimeError:          # no application here: the process-wide one
        pass
    return fn


def _units(markup):
    """The mark's box height in the hand's units: its own viewBox's, or the
    hand's when it has none (an <img>, say)."""
    m = _VIEWBOX.search(markup)
    if not m:
        return HAND_UNITS
    nums = re.split(r"[\s,]+", m.group(2).strip())
    try:
        h = float(nums[3])
    except (IndexError, ValueError):
        raise ValueError(f"brand mark: its viewBox {m.group(2)!r} is not four numbers") from None
    if not UNITS_RANGE[0] <= h <= UNITS_RANGE[1]:
        raise ValueError(
            f"brand mark: its viewBox is {h:g} units tall; draw it in Skribl's hand, "
            f"{HAND_UNITS:g} units tall (a box between {UNITS_RANGE[0]:g} and "
            f"{UNITS_RANGE[1]:g}, the part past {HAND_UNITS:g} hanging below the line)")
    return h


def _path(url, what="hello"):
    """An address as given (the hello's, a place's), if it is a path on this
    site Skribl can put in the page; else ValueError."""
    u = url.strip() if isinstance(url, str) else ""
    if (not u.startswith("/") or u.startswith("//") or len(u) > 2048
            or any(c in u for c in " \\\"'<>`") or any(ord(c) < 32 or ord(c) == 127 for c in u)):
        raise ValueError(
            f"brand {what}: a path on this site, starting with '/' (Skribl's pages fetch "
            f"from their own origin only). Got {url!r}.")
    return u


def _place(key, got):
    """A host's own place for the ☰'s Library or Public gallery, checked:
    every word it takes, nothing else, the address a path on this site."""
    parts = _PLACES[key]
    names = [n for n, _cap in parts]
    if not isinstance(got, Mapping):
        raise TypeError(f"brand resolver: `{key}` is a mapping of {names}, not {type(got).__name__}")
    if set(got) != set(names):
        raise ValueError(f"brand resolver: `{key}` takes {names}, every one; got {sorted(got)}")
    out = {}
    for name, cap in parts:
        v = got[name]
        if not cap:
            out[name] = _path(v, f"{key} {name}")
            continue
        if not isinstance(v, str) or not 1 <= len(v.strip()) <= cap:
            raise ValueError(f"brand resolver: `{key}`'s `{name}` is 1 to {cap} characters. Got {v!r}.")
        out[name] = v.strip()
    return out


def _credit(got):
    """The host's credit for the end of a file (`credit`), checked: its label
    and icon, and whom it names, and by what name, when somebody is signed in."""
    if not isinstance(got, Mapping):
        raise TypeError(f"brand resolver: `credit` is a mapping of label, icon and who, not {type(got).__name__}")
    if not {"label", "icon"} <= set(got) or set(got) - {"label", "icon", "who", "name"}:
        raise ValueError("brand resolver: `credit` takes `label` and `icon`, and `who` and `name` for somebody signed in; "
                         f"got {sorted(got)}")
    out = {"label": None, "icon": _path(got["icon"], "credit icon"), "who": None, "name": None}
    for name in ("label", "who", "name"):
        v = got.get(name)
        if name != "label" and v is None:
            continue
        if (not isinstance(v, str) or not 1 <= len(v.strip()) <= 40
                or any(ord(c) < 32 or ord(c) == 127 for c in v)):
            raise ValueError(f"brand resolver: `credit`'s `{name}` is 1 to 40 characters on one line. Got {v!r}.")
        out[name] = v.strip()
    return out


def _blank(got):
    """The host's scripts about a blank paper (`blank`), checked: one to four
    paths on this site, in order."""
    if isinstance(got, (str, bytes)) or not isinstance(got, (list, tuple)) or not 1 <= len(got) <= 4:
        raise ValueError(f"brand resolver: `blank` is a list of one to four paths to scripts on this site. Got {got!r}.")
    return [_path(u, "blank") for u in got]


def in_own_app():
    """Is this request in Skribl's own installed app, opened from Skribl's own
    Home Screen icon? Its start address says so (?app=1), and the cookie the
    first page of that visit set keeps saying it (routes.py _keep_own_app).
    On a phone a Home Screen app keeps cookies of its own, apart from the
    browser and from a host's own app, so it is that app alone."""
    return request.args.get(APP_PARAM) == "1" or request.cookies.get(APP_COOKIE) == "1"


def keep_own_app(response, path):
    """The first page of Skribl's own app's visit (?app=1) sets the cookie that
    keeps it (in_own_app) for the rest of the visit: Flip, the Library, the
    Pad again. For the visit alone (no expiry), on Skribl's own path; read by
    the server only, so a page's scripts never see it."""
    if (request.args.get(APP_PARAM) == "1" and request.cookies.get(APP_COOKIE) != "1"
            and response.status_code == 200):
        response.set_cookie(APP_COOKIE, "1", path=path, httponly=True, samesite="Lax",
                            secure=_FORCE_SECURE or request.is_secure)
    return response


def page_brand(composing=False):
    """The host's brand for this request's editor page, checked; or None for
    Skribl's own. Called by the editors' routes, once a page, by the
    Library's and the Gallery's, which a host's own places send on, and by a
    drawing's link page, which a host's places lead home from. In Skribl's
    own app those pages are Skribl's, unless the page is a host's
    composer's, or the host says `own_app`."""
    own = not composing and in_own_app()
    fn = _resolver()
    if fn is None:
        return None
    got = fn()
    if got is None:
        return None
    if not isinstance(got, Mapping):
        raise TypeError(f"brand resolver: answer None or a mapping, not {type(got).__name__}")
    if not got:
        return None
    stray = sorted(set(got) - set(_KEYS))
    if stray:
        raise ValueError(f"brand resolver: unknown key(s) {stray}; the keys are {list(_KEYS)}")
    if "mark" in got and "mark_template" in got:
        raise ValueError("brand resolver: give `mark` or `mark_template`, not both")
    if ("hello" in got) != ("hello_key" in got):
        raise ValueError("brand resolver: `hello` and `hello_key` go together (a hello of "
                         "the host's own is remembered by a key of its own)")
    out = {"label": None, "mark": None, "units": HAND_UNITS, "hello": None, "hello_key": None,
           "back": False, "own_app": False, "library": None, "gallery": None, "home": None, "make": None,
           "door": None, "app": None, "how": None, "credit": None, "blank": None}
    for flag in ("back", "own_app"):
        if flag in got:
            if not isinstance(got[flag], bool):
                raise ValueError(f"brand resolver: `{flag}` is True or False. Got {got[flag]!r}.")
            out[flag] = got[flag]
    if "door" in got and not out["own_app"]:
        raise ValueError("brand resolver: a `door` is Skribl's own app's way to the host; it goes with "
                         "`own_app`")
    for key in _PLACES:
        if key in got:
            out[key] = _place(key, got[key])
    if "credit" in got:
        out["credit"] = _credit(got["credit"])
    if "blank" in got:
        out["blank"] = _blank(got["blank"])
    # SKRIBL'S OWN APP: the answer counts there only when the host said so,
    # and the door is that app's alone (a browser has its own way back).
    if own and not out["own_app"]:
        return None
    if not own:
        out["door"] = None
    if not set(got) & set(_LOOK):
        return out
    label = got.get("label")
    if not isinstance(label, str) or not 1 <= len(label.strip()) <= 40:
        raise ValueError(f"brand resolver: `label` names the brand, 1 to 40 characters. Got {label!r}.")
    if not ({"mark", "mark_template", "hello"} & set(got)):
        raise ValueError("brand resolver: a `label` names a mark or a hello; give one")
    out["label"] = label.strip()
    if "mark_template" in got:
        name = got["mark_template"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"brand resolver: `mark_template` is a template's name. Got {name!r}.")
        out["mark"] = Markup(render_template(name))
    elif "mark" in got:
        if not isinstance(got["mark"], str) or not got["mark"].strip():
            raise ValueError("brand resolver: `mark` is the host's markup, a non-empty string")
        out["mark"] = Markup(got["mark"])
    if out["mark"] is not None:
        out["units"] = _units(str(out["mark"]))
    if "hello" in got:
        key = got["hello_key"]
        if not isinstance(key, str) or not _HELLO_KEY.match(key):
            raise ValueError(
                "brand resolver: `hello_key` is letters, digits, '.', '_' and '-', up to 64 "
                f"(it is written into the page's head). Got {key!r}.")
        if key == HELLO_KEY:
            raise ValueError(
                f"brand resolver: `hello_key` {key!r} is Skribl's own; somebody who met "
                "Skribl's hello would never meet the host's")
        out["hello"], out["hello_key"] = _path(got["hello"]), key
    return out


def page_words(brand=None, flip=False):
    """THE WORDS A PAGE SAYS FOR THE APP AND FOR WHAT YOU MAKE (the owner's
    yes, Dec 13, item 15 of "totally integrated": the host's name on screen,
    Skribl in the code; and "drawing", "flip" in Flip, for what you make).

    Where a host's brand names the app (a `label`, with its mark), the page
    says that name wherever it names the app ("<label> Pad · v331", "heard by
    <label>", "<label> purple") and calls what you make a drawing, or in Flip
    a flip ("New drawing", "Post your flip", "Untitled drawing"). Anywhere
    else, every word is Skribl's, as it was. The .skribl file, the /s/ links
    and the code keep Skribl's name.

    `brand` is page_brand()'s answer for the request (None for Skribl's own);
    `flip` is True on Flip, and on the link page of a Flip. The answer:

        app       the app's name: "Skribl", or the host's label
        piece     what you make here: "Skribl", or "drawing" ("flip" in Flip)
        Piece     the same, starting a sentence
        pieces    more than one
        any       what you make in either editor: "Skribl", or "drawing", for
                  the words that speak of the Pad and Flip both
        how       the editor's own How it works, as the ☰ names it: "How it
                  works", or where a host names the app (which has one of its
                  own) "How the Pad works", "How Flip works"
        untitled  one with no name: "Untitled Skribl", or "Untitled drawing"
        library   the place your drawings are kept, as the ☰ and How it works
                  name it: "Your Skribl Library"; the host's own (its
                  `library` place's `name`), or "Your <label> Library" where
                  the host keeps Skribl's
        gallery   where everybody's are, as the menus name it: "Public
                  gallery", or the host's own (its `gallery` place's `label`)
        site      the host's name where people post ON it (it has a `gallery`
                  of its own), and None where a post is a link of Skribl's.
                  Every place that teaches posting asks this and nothing else:
                  How it works, its answers, the Post button's card, the book

    The templates ask it as skribl_words(skribl_brand, is_flip); the page's
    scripts read the same answer as window.SKRIBL_WORDS
    (_skribl_words_boot.html)."""
    hosted = bool(brand and brand.get("mark") and brand.get("label"))
    if not hosted:
        return {"app": "Skribl", "piece": "Skribl", "Piece": "Skribl", "pieces": "Skribls",
                "any": "Skribl", "untitled": UNTITLED, "library": "Your Skribl Library",
                "how": "How it works", "gallery": "Public gallery", "site": None}
    piece = "flip" if flip else "drawing"
    place, everybodys = brand.get("library"), brand.get("gallery")
    return {"app": brand["label"], "gallery": everybodys["label"] if everybodys else "Public gallery",
            "site": brand["label"] if everybodys else None, "piece": piece, "Piece": piece.capitalize(), "pieces": piece + "s",
            "any": "drawing", "untitled": "Untitled " + piece,
            "how": "How Flip works" if flip else "How the Pad works",
            "library": place["name"] if place else "Your " + brand["label"] + " Library"}


def shown_title(title, words):
    """A drawing's title as the page shows it: its own, or, where it is the
    engine's for one kept with no name (UNTITLED), the page's words for one
    ("Untitled drawing" where a host names the app). Nothing else changes, so
    on Skribl's own pages it is the title as it was."""
    if isinstance(title, str) and title.strip() == UNTITLED:
        return words["untitled"]
    return title
