"""Where Skribl has moved to (docs/INTEGRATION.md, "Where Skribl moved
(`set_moved`)"; first for the Skribl site, the owner's yes, Dec 13, to the
Pad mock's table: the demo's own address points people to the site's, its
pages opening the same place there, and old drawing links keep working).

A host that served Skribl at one address and now serves it at another may
say so, PER REQUEST:

    skribl.set_moved(fn, app=app)

`fn()` is called on Skribl's own pages (the Pad, Flip, the Library, the
Gallery, and the top where Skribl has it) and answers None (Skribl as it is,
byte for byte) or a mapping of:

    href    the new address: "https://" or "http://", a host, a port if
            it has one, and nothing after it
    name    what the new address is called on the page, 1 to 60 characters
    bring   (optional) a path at the new address where Skribl's own app's
            drawings are received (moving.py): with it, that app offers
            "Bring my drawings", and goes there with a token
    line    (optional) the host's own line under the note's title in that
            app ("Skribl lives at <name> now"), 1 to 140 characters

Answered, a browser there is sent on to the same page at `href`, its path
and query kept (302: an old address may serve again). Never:

  - in Skribl's own app, opened from Skribl's own Home Screen icon
    (brand.in_own_app): an installed app sent to another address would
    leave its own window; it is told where Skribl lives now instead;
  - a page of a host's composer (compose=1), which is the host's own page;
  - a drawing's link page, nor anything but those pages: an old link keeps
    playing where it is, and the API answers as it did.

FAILS LOUDLY, as a brand and a Studio do: an answer that is not a mapping,
a key it does not know, an address that is not a bare http(s) origin, or a
name of the wrong length raises on the first page that asks.

Skribl knows nothing of any host: nothing here is named for one.
"""
import re
from collections.abc import Mapping

from flask import current_app, redirect, request

from .brand import in_own_app
from .posttarget import _path

_UNSET = object()
_MOVED = None
_ORIGIN = re.compile(r"https?://[A-Za-z0-9.-]+(:[0-9]{1,5})?\Z")
#: The pages a browser is sent on from: the editors, the Library and the
#: Gallery, and the top where the host asked Skribl to have it.
PAGES = ("skribl_editor", "skribl_flip", "skribl_library", "skribl_gallery", "home")


def set_moved(fn, app=None):
    """Install `fn() -> None | {"href", "name"}` for where Skribl has moved to
    (see the module docstring). With `app`, for that application alone."""
    if fn is not None and not callable(fn):
        raise TypeError("moved must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["moved"] = fn
        return
    global _MOVED
    _MOVED = fn


def _resolver():
    fn = _MOVED
    try:
        local = current_app.extensions.get("skribl", {}).get("moved", _UNSET)
        if local is not _UNSET:
            fn = local
    except RuntimeError:          # no application here: the process-wide one
        pass
    return fn


def page_moved():
    """The host's answer for this request, checked: {"href", "name"}, or None."""
    fn = _resolver()
    if fn is None:
        return None
    got = fn()
    if got is None:
        return None
    if not isinstance(got, Mapping):
        raise TypeError(f"moved: answer None or a mapping, not {type(got).__name__}")
    if not {"href", "name"} <= set(got) or set(got) - {"href", "name", "bring", "line"}:
        raise ValueError(f"moved: the keys are 'href' and 'name', and 'bring' and 'line' if you like; got {sorted(got)}")
    href, name = got["href"], got["name"]
    if not isinstance(href, str) or not _ORIGIN.match(href):
        raise ValueError(f"moved href: 'https://' or 'http://', a host and a port if it has one, nothing after. "
                         f"Got {href!r}.")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 60:
        raise ValueError(f"moved name: 1 to 60 characters. Got {name!r}.")
    out = {"href": href, "name": name.strip(), "bring": None, "line": None}
    if "bring" in got:
        try:
            out["bring"] = _path("bring", got["bring"])
        except ValueError:
            raise ValueError(f"moved bring: a path at the new address, starting with '/'. Got {got['bring']!r}.") from None
    if "line" in got:
        line = got["line"]
        if not isinstance(line, str) or not 1 <= len(line.strip()) <= 140:
            raise ValueError(f"moved line: 1 to 140 characters. Got {line!r}.")
        out["line"] = line.strip()
    return out


def send_on(endpoint_name):
    """For a page of Skribl's own (`endpoint_name`, the view's own name):
    where to send a browser, as a response, or None to answer it here."""
    if request.method != "GET" or endpoint_name not in PAGES:
        return None
    if in_own_app() or request.args.get("compose") == "1":
        return None
    got = page_moved()
    if got is None:
        return None
    return redirect(got["href"] + request.full_path.rstrip("?"), code=302)


def app_moving(composing=False):
    """IN SKRIBL'S OWN APP at an address the host says Skribl moved from: the
    answer, for that app's note and its "Bring my drawings" (moving.py), or
    None anywhere else (a browser there was sent on already)."""
    if composing or not in_own_app():
        return None
    return page_moved()
