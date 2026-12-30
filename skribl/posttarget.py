"""Where a host's people post from Skribl's own editor pages (docs/INTEGRATION.md,
"Posting from Skribl's own pages (`post_target`)").

The Pad and Flip on their own pages post to Skribl: a drawing of nobody's, or
of the person a host signs in, shown by its link. A host whose people post on
its own site may say, PER REQUEST, that the editors' Post goes there instead:

    skribl.init_skribl(app, ..., post_target=fn)    # or set_post_target(fn, app=app)

`fn()` is called in the request, once for each plain editor page (the Pad,
Flip, and the Pad at "/" where the host asked for that route; never one opened
in a host's composer, Your hand, a face, a paper, a tune or Wrap it again),
and answers None (Skribl's own Post, as it is) or a mapping of:

    signed_in   whether the person is signed in to the host
    post_url    a path on this site the art goes to: a JSON POST of
                {"art": true, "title", "payload", "key"}, answered
                {"ok": true, "go": <a path>} or {"error": <a word>}; and
                "draft", the person's saved draft, when the editor was opened
                to release it (?draft=<id>&release=1, a host's own Studio:
                lib/savedrafts.js), so the host may let it go with the post
                (skribl.drop_draft)
    token       {"header": <a header name>, "value": <its value>}, sent with it
    signin_url  a path on this site that signs the person in and comes back
    add_url     a path on this site where a drawing handed over is added to a
                post (lib/handoff.js holds it for the page there)
    bloob       (may be left out) True where the host's posts take a drawing's
                own words, its Bloob (skribl/bloobs.py): the sheet then asks who
                they are for and sends them, `payload["bloob"]`, and the
                host's answer says "bloob" once they are kept, or the editor
                goes on keeping them. Without it they stay with their maker,
                and the sheet says so. The sheet asks what the drawing shows
                too, for somebody who can't see it (skribl/telling.py):
                `payload["told"]`, and "told" in the answer once it is kept
    words       the host's words, each a string: art, post (the sheet's two
                ways), line, post_line (the line under each), button, busy,
                untitled; signin_title, signin_line, signin_button, signin_how,
                signin_new, keep (the sheet signed out); and refused, a mapping
                of the host's error words (and "failed") to what the sheet says

SIGNED OUT the Post sheet asks the person to sign in, the drawing kept (the
editor's own autosave keeps it while they go: never the host's); SIGNED IN it
offers the host's two ways, Post as art and Add to a post, as a host's
composer does (lib/postsheet.js offerArt): art goes to `post_url` and opens
where the host answers; a post's drawing goes to `add_url`, handed over in the
browser (lib/handoff.js). The editor still never writes to the host: it asks
the host's own address, with the host's own token, as the host's own page
would. lib/posttarget.js is the page's side.

FAILS LOUDLY, as a brand does: a wrong answer (a key it does not know, an
address that is not a path on this site, a header Skribl cannot send, words
that are not strings) raises on the first page that asks.

Skribl knows nothing of any host: nothing here is named for one.
"""
import re
from collections.abc import Mapping

from flask import current_app

#: WHERE A PROBLEM IS TOLD (set_problem_url): the process-wide answer.
_PROBLEM_URL = None


def set_problem_url(url, app=None):
    """WHERE REPORT A PROBLEM SENDS (docs/INTEGRATION.md, "Report a problem"):
    a path on this site, or a function that answers one (or None) for the
    request it is asked in. The Pad's and Flip's sheet then has a box for what
    happened and Send, and POSTs {"words", "details", "place"} there as JSON,
    answered {"ok": true} (and "named": whether you know who it is from) or
    {"error": <a word>}; and Skribl's other pages' menus open it (a GET, with
    ?from=<the page>) as a page of your own. With none, the sheet copies the
    details for somebody to send themselves, as it always has: Skribl has
    nobody to send them to. With `app`, for that application alone."""
    if not callable(url):
        _own(url)
    if app is not None:
        app.extensions.setdefault("skribl", {})["problem_url"] = url
        return
    global _PROBLEM_URL
    _PROBLEM_URL = url


def _own(url):
    if url is not None and not (isinstance(url, str) and url.startswith("/") and not url.startswith("//") and "\\" not in url):
        raise ValueError("a problem's address is a path on this site, or None")
    return url


def problem_url():
    """That address for this request, or None (the templates' skribl_problem_url)."""
    url = current_app.extensions.get("skribl", {}).get("problem_url", _PROBLEM_URL)
    return _own(url()) if callable(url) else url


_KEYS = ("signed_in", "post_url", "token", "signin_url", "add_url", "words")
_MAY = ("bloob",)
_WORDS = ("art", "post", "line", "post_line", "button", "busy", "untitled",
          "signin_title", "signin_line", "signin_button", "signin_how", "signin_new", "keep")
_HEADER = re.compile(r"[A-Za-z0-9-]{1,64}\Z")
_UNSET = object()
_TARGET = None


def set_post_target(fn, app=None):
    """Install `fn() -> None | mapping` for where the editors' own pages post
    (see the module docstring). With `app`, for that application alone."""
    if fn is not None and not callable(fn):
        raise TypeError("post target must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["post_target"] = fn
        return
    global _TARGET
    _TARGET = fn


def _resolver():
    fn = _TARGET
    try:
        local = current_app.extensions.get("skribl", {}).get("post_target", _UNSET)
        if local is not _UNSET:
            fn = local
    except RuntimeError:          # no application here: the process-wide one
        pass
    return fn


def _path(name, url):
    """A path on this site Skribl can put in the page and go to; else ValueError."""
    u = url if isinstance(url, str) else ""
    if (not u.startswith("/") or u.startswith("//") or len(u) > 2048
            or any(c in u for c in " \\\"'<>`") or any(ord(c) < 32 or ord(c) == 127 for c in u)):
        raise ValueError(f"post target {name}: a path on this site, starting with '/'. Got {url!r}.")
    return u


def _text(name, value, limit=240):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"post target words.{name}: a string of 1 to {limit} characters. Got {value!r}.")
    return value


def page_post_target():
    """The host's post target for this request's editor page, checked; or None
    for Skribl's own Post. Called by the editors' routes, once a page."""
    fn = _resolver()
    if fn is None:
        return None
    got = fn()
    if got is None:
        return None
    if not isinstance(got, Mapping):
        raise TypeError(f"post target: a mapping or None. Got {type(got).__name__}.")
    unknown = set(got) - set(_KEYS) - set(_MAY)
    if unknown or set(_KEYS) - set(got):
        raise ValueError(f"post target: exactly {', '.join(_KEYS)}, and {', '.join(_MAY)} if you like. "
                         f"Unknown {sorted(unknown)}, missing {sorted(set(_KEYS) - set(got))}.")
    if not isinstance(got["signed_in"], bool):
        raise ValueError("post target signed_in: True or False.")
    if not isinstance(got.get("bloob", False), bool):
        raise ValueError("post target bloob: True or False.")
    tok = got["token"]
    if (not isinstance(tok, Mapping) or set(tok) != {"header", "value"}
            or not isinstance(tok["header"], str) or not _HEADER.match(tok["header"])
            or not isinstance(tok["value"], str) or len(tok["value"]) > 512
            or any(ord(c) < 32 or ord(c) == 127 for c in tok["value"])):
        raise ValueError("post target token: {'header': a header name, 'value': a string a header can carry}.")
    words = got["words"]
    if not isinstance(words, Mapping):
        raise ValueError("post target words: a mapping.")
    if set(words) - set(_WORDS) - {"refused"} or set(_WORDS) - set(words) or "refused" not in words:
        raise ValueError(f"post target words: exactly {', '.join(_WORDS)} and refused.")
    refused = words["refused"]
    if not isinstance(refused, Mapping) or "failed" not in refused:
        raise ValueError("post target words.refused: a mapping of the host's error words, with 'failed'.")
    return {
        "signed_in": got["signed_in"],
        "post_url": _path("post_url", got["post_url"]),
        "token": {"header": tok["header"], "value": tok["value"]},
        "signin_url": _path("signin_url", got["signin_url"]),
        "add_url": _path("add_url", got["add_url"]),
        "bloob": got.get("bloob", False),
        "words": dict({k: _text(k, words[k]) for k in _WORDS},
                      refused={_text("refused key", k, 40): _text(f"refused.{k}", v) for k, v in refused.items()}),
    }
