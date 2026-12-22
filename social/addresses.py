"""WHERE THE SITE'S PAGES ARE, AND WHERE THEY WERE (the owner, Dec 21: "One
house at blooby.app with bloobtoob forwarding in for now.", to Cal's plan of
that afternoon, every page at the top; FUTURE.md 6bd).

THE SITE IS AT THE TOP OF ITS ADDRESS: blooby.app is Home, blooby.app/@mira a
person, blooby.app/studio the Studio. From Nov 10 to Dec 21 its pages were in a
folder, /social/..., "for now" (the owner's yes, Nov 11), and Home was a
redirect away from the top. A host that wants the site in a folder of its own
still says so (init_social's `url_prefix`), and then all of this is the
folder's and nothing here is used.

FOLDER is that folder, and two things are left in it:

- THE SITE'S OWN FILES: static/, its service worker (sw.js) and its manifest.
  Nobody types these. The top has Skribl's own of each already (/static,
  /sw.js, /manifest.webmanifest); a device that takes nudges holds them under
  the worker's folder, so a worker that moved would leave every phone to be
  asked again; and an app already on a Home Screen is known by the manifest's
  id, which is this folder.
- EVERY PAGE'S OLD ADDRESS, WHICH GOES ON TO ITS NEW ONE (`was`): the same
  page, what it was asked with kept (what follows a # the browser keeps by
  itself, so an old invite still opens). Whatever the verb: a page left open
  across the change still posts to the old address, and its post is sent on
  whole.

ON FOR NOW, NOT FOR GOOD (302, and 307 where a body goes with it; never kept
by a browser): a permanent one is remembered for good, and were the deploy
before this one ever put back, whose top sends people to the folder, a browser
that remembered would be sent round and round between the two.
"""
import re
from urllib.parse import quote

from flask import current_app, redirect, request

#: Where the site's pages were, and where its own files still are.
FOLDER = "/social"
#: The addresses that changed their name as well as their place: Home's next
#: page was /feed, which at the top is Skribl's own feed page.
RENAMED = {"feed": "home/more"}
#: Every verb a page of the site's was ever asked with.
VERBS = ["GET", "POST", "PUT", "PATCH", "DELETE"]


def _path(rest):
    """An old address's path (what came after the folder) at the top. One
    slash at its front, whatever was asked: "//name" and "/\\name" are other
    people's addresses to a browser, never a page of this one."""
    rest = (rest or "").lstrip("/\\")
    return "/" + RENAMED.get(rest, rest)


def told(path):
    """A path of this app's as a browser is told it: quoted, and under the
    folder the whole app is mounted in, if it is."""
    return quote(request.script_root + path, safe="/@:!$&'()*+,;=~-._")


def with_query(where):
    """`where`, with what this request was asked with."""
    asked = request.query_string.decode("latin-1")
    return where + ("?" + asked if asked else "")


def leads_to(rest, method="GET"):
    """The endpoint an old address lands on, or None where nothing answers
    there. For the lock (social/lock.py): an old address is open to whoever
    the page it leads to is open to."""
    from werkzeug.exceptions import HTTPException
    from werkzeug.routing import RequestRedirect
    try:
        return current_app.create_url_adapter(request).match(path_info=_path(rest), method=method)[0]
    except (HTTPException, RequestRedirect):
        return None


def tidied():
    """This request's address with each run of slashes made one, where that is
    an address somebody answers (blooby.app//p/<id>, a link put together with a
    slash too many), else None. Werkzeug does this by itself for an address
    nothing matches; the site's wrong address matches every one at the top, so
    it is done here."""
    from werkzeug.exceptions import HTTPException
    from werkzeug.routing import RequestRedirect
    path = re.sub(r"/{2,}", "/", request.path)
    if path == request.path:
        return None
    try:
        endpoint = current_app.create_url_adapter(request).match(path_info=path, method=request.method)[0]
    except (HTTPException, RequestRedirect):
        return None
    return None if endpoint == "social.lost" else with_query(told(path))


def answered_elsewhere():
    """The verbs under which some other part of the app (Skribl, the host)
    answers this request's address, sorted. The site's wrong-address page
    takes every verb, so at the top it would answer for them: Skribl's own
    address asked with a verb it has not got said 405 and which it takes, and
    still does (social/__init__.py, _lost)."""
    from werkzeug.exceptions import HTTPException
    from werkzeug.routing import RequestRedirect
    adapter, out = current_app.create_url_adapter(request), set()
    for verb in ["HEAD", "OPTIONS"] + VERBS:
        try:
            endpoint = adapter.match(path_info=request.path, method=verb)[0]
        except (HTTPException, RequestRedirect):
            continue
        if not endpoint.startswith("social."):
            out.add(verb)
    return sorted(out)


def register(bp):
    """The old addresses, on the site's blueprint (only where it is at the
    top: init_social)."""

    @bp.route(FOLDER, methods=VERBS, strict_slashes=False)
    @bp.route(FOLDER + "/<path:rest>", methods=VERBS)
    def was(rest=""):
        """A page's address before it was at the top: on to the one it has."""
        # What was sent is read and let go: the browser sends it again to
        # where it is told, and one still sending when the answer comes and
        # the line closes would see neither.
        while request.stream.read(1 << 16):
            pass
        resp = redirect(with_query(told(_path(rest))), 302 if request.method in ("GET", "HEAD") else 307)
        resp.headers["Cache-Control"] = "no-store"
        return resp
