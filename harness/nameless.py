"""A SITE THAT NAMES NOBODY, for the rows about Skribl's own two tabs.

Blooby gives every drawing that has words its maker's name (social/signature.py), and since Dec 29 it is everybody's, so no page of it has the paper's two
tabs any more. A host that gives no name still does: that is Skribl's part of the bargain (docs/INTEGRATION.md, "Their maker's name, in place of the
tabs"), and nothing else about a drawing's words turns on it. So a suite that holds the tabs serves this site with its names taken away, in its own process:

    import nameless
    nameless.on()              # once the app is there, and for all of the suite
    with nameless.host():      # or for some rows of it: whatever page is asked for in there
        ...
"""
import contextlib

import social.signature as _signature

_WAS = {}
_NOBODY = {"signature_of": lambda who: None, "asks": lambda me: False}


def on():
    for name, fn in _NOBODY.items():
        _WAS.setdefault(name, getattr(_signature, name))
        setattr(_signature, name, fn)


def off():
    while _WAS:
        name, fn = _WAS.popitem()
        setattr(_signature, name, fn)


@contextlib.contextmanager
def host():
    on()
    try:
        yield
    finally:
        off()
