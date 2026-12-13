"""A host's Studio on Skribl's menu (docs/INTEGRATION.md, "Your Studio on
Skribl's menu"; first for the Skribl site's own Studio, the owner's "Yes",
Dec 12: "The Pad's way in: the Library tile becomes Studio").

A host whose people keep their work in a Studio of the host's own (their
works in progress, and what they have released) may say, PER REQUEST, where
it is:

    skribl.set_studio(fn, app=app)

`fn()` is called on the Pad's and Flip's own pages, in Skribl's own app too
(where a host's brand counts only with `own_app`: a Studio is the person's
own work, not a look), never in a host's composer, and answers None (the ☰ keeps
Skribl's Library, or the host's own place for a person's drawings,
brand.py `library`) or a mapping of:

    href    a path on this site: the person's Studio

Answered, the ☰'s Library tile is the Studio: "Studio", with the Pad's own
nib, named "Your Studio" aloud (_skribl_menu.html).

FAILS LOUDLY, as a brand and a post target do: an answer that is not a
mapping, a key it does not know, or an address that is not a path on this
site raises on the first page that asks.

Skribl knows nothing of any host: nothing here is named for one.
"""
from collections.abc import Mapping

from flask import current_app

from .posttarget import _path

_UNSET = object()
_STUDIO = None


def set_studio(fn, app=None):
    """Install `fn() -> None | {"href": path}` for where a person's Studio is
    (see the module docstring). With `app`, for that application alone."""
    if fn is not None and not callable(fn):
        raise TypeError("studio must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["studio"] = fn
        return
    global _STUDIO
    _STUDIO = fn


def _resolver():
    fn = _STUDIO
    try:
        local = current_app.extensions.get("skribl", {}).get("studio", _UNSET)
        if local is not _UNSET:
            fn = local
    except RuntimeError:          # no application here: the process-wide one
        pass
    return fn


def page_studio():
    """The host's Studio for this request's editor page, checked: {"href"},
    or None for none."""
    fn = _resolver()
    if fn is None:
        return None
    got = fn()
    if got is None:
        return None
    if not isinstance(got, Mapping):
        raise TypeError(f"studio: answer None or a mapping, not {type(got).__name__}")
    stray = sorted(set(got) - {"href"})
    if stray:
        raise ValueError(f"studio: unknown key(s) {stray}; the key is 'href'")
    try:
        href = _path("href", got.get("href"))
    except ValueError:
        raise ValueError(f"studio href: a path on this site, starting with '/'. Got {got.get('href')!r}.") from None
    return {"href": href}
