"""BLOOBY'S OWN NO-SIGNAL PAGE (the owner's yes, Dec 24, "I like all your
ideas", to D on the page "Blooby, walked").

Walked first-hand that morning: with no signal, a tap on a page of Blooby's
(Home, the Gallery, a post) landed on the phone's own grey error page, with
none of Blooby around it; and the Home Screen app opened with no signal was
the same. The Pad, Flip and the Library open with no signal already
(Skribl's own worker, behind those three pages alone).

A SERVICE WORKER BEHIND THE SITE'S PAGES, WHICH DOES ONE THING. Its script is
at the top (/no-signal.js) and it stands behind the whole address ("/"); a
page that has a worker of its own nearer (the Pad's, Flip's, the Library's)
keeps that one. It answers a PAGE asked for with GET, and only when the
network cannot be reached at all: the page is always asked of the network,
with no timeout and nothing kept, so a phone with a signal is never shown
anything old; when that asking fails, the answer is the one page it carries,
PAGE. Everything else (a file, the API, a form's post, a drawing) it does
not touch, and reaches the network exactly as it would with no worker; a
page inside a frame (an editor over Make) it hands on and never answers:
with no signal that fails as it would with no worker, and the site's own
page says what happened (social.js padOver).

A TAP DOES NOT WAIT FOR THE WORKER: where a browser can (navigation preload),
the page is asked of the network while the worker wakes, and the worker
hands on what came. Measured here on a phone's page with the processor
slowed four times (Chromium; not an iPhone): a worker put to sleep takes
about 15 ms to start, one awake 0 to 4.

THE PAGE IS THE WORKER'S OWN, WHOLE: its words, its styles and Blooby asleep
(the kind cards' own picture, N5) are inside the script, so nothing has to be
fetched to show it. It follows the phone's light or dark, not the person's
own pick in Settings (that is kept by a script, and this page runs none: its
Try again is a link to the same address). Its policy lets nothing else load.

ONLY IN THE HOME SCREEN APP, as Skribl's own worker is (lib/offline.js): a
browser's tab has the browser's own page for no signal and its own way to
try again, and a worker answers a page before anything else that watches the
page's requests can (every suite that fakes or blocks one). In the app the
phone's error was the whole screen. social.js asks for it there, from the
page of somebody signed in (base.html's meta).

ONLY WHERE THE SITE IS AT THE TOP OF ITS ADDRESS (addresses.py; blooby.app):
in a folder of its own, that folder's worker is the nudges' (push.py), one
worker to a scope. The script itself is open to anybody (lock.py OPEN), so a
browser that has it can always ask whether there is a newer one.

OFF WITH ONE SETTING: BLOOBY_NO_SIGNAL=0. No page asks for it then, and the
script served is one that takes itself away from every device that has it,
the next time each opens a page with a signal. (A worker is asked for again
at every page a browser opens, so this reaches a phone in one page.)

verify_socialapp2.py holds it (verify_socialapp.py's section 21).
"""
import base64
import hashlib
import json
import os
from pathlib import Path

from flask import current_app, render_template, request, url_for

from .brand import current

_HERE = Path(__file__).resolve().parent


def on():
    """Whether the site offers its no-signal page (BLOOBY_NO_SIGNAL=0: no)."""
    return (os.environ.get("BLOOBY_NO_SIGNAL") or "1").strip() != "0"


#: The worker. ON and PAGE are written in as it is served.
WORKER = """/* Blooby's own no-signal page (social/nosignal.py says what and why). */
'use strict';
var ON = %(on)s;
var PAGE = %(page)s;
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  var reg = self.registration;
  /* Turned off (BLOOBY_NO_SIGNAL=0): it takes itself away. */
  if (!ON) { e.waitUntil(reg.unregister()); return; }
  /* THE PAGE IS ASKED FOR WHILE THE WORKER WAKES (navigation preload), where
     a browser can: a worker put to sleep takes a moment to start, and a tap
     must not wait for it. */
  if (reg.navigationPreload) e.waitUntil(reg.navigationPreload.enable().catch(function () {}));
});
self.addEventListener('fetch', function (e) {
  var r = e.request;
  /* A page of its own, asked for plainly: nothing else is this worker's. Not
     a page inside a frame (an editor over Make: the site's own page says
     what happened to that, social.js padOver). */
  if (!ON || r.mode !== 'navigate' || r.method !== 'GET') return;
  var own = !r.destination || r.destination === 'document';
  e.respondWith(Promise.resolve(e.preloadResponse).then(function (ahead) {
    return ahead || fetch(r);
  }).catch(function () {
    /* A page inside a frame fails as it would with no worker (it is handed
       on, all the same, so what was asked for ahead is used and not asked
       for twice). */
    if (!own) return Response.error();
    return new Response(PAGE, { status: 503, statusText: 'No signal', headers: {
      'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store',
      'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'",
      'X-Content-Type-Options': 'nosniff' } });
  }));
});
"""


def page_html():
    """The page, whole: Blooby asleep inside it as a data: picture."""
    asleep = base64.b64encode((_HERE / "static" / "brand" / "kind-sleep.webp").read_bytes()).decode("ascii")
    from . import SITE_GROUND
    return render_template("social/nosignal.html", brand=current(), ground=SITE_GROUND,
                           asleep="data:image/webp;base64," + asleep)


def register(bp, files):
    """Add the worker's route, where the site is at the top (`files`: the
    folder its own files are in there, addresses.FOLDER)."""
    if not files:
        return

    made = {}

    @bp.get("/no-signal.js")
    def nosignal_worker():
        """The worker (see the module's words). no-cache, as every worker's
        script: a browser asks whether there is a newer one at each page it
        opens through it. SO THE ASKING IS CHEAP: the script is made once for
        what it says (on or off, the brand's name), and carries a tag for its
        bytes, so a browser that has it is told "the same" with no body."""
        key = (on(), current().app_name)
        if key not in made:
            made.clear()
            body = WORKER % {"on": "true" if key[0] else "false", "page": json.dumps(page_html() if key[0] else "")}
            made[key] = (body, hashlib.sha256(body.encode("utf-8")).hexdigest()[:32])
        body, tag = made[key]
        resp = current_app.response_class(body, mimetype="text/javascript")
        resp.headers["Cache-Control"] = "no-cache"
        resp.set_etag(tag)
        return resp.make_conditional(request)


def asked_from():
    """Where a signed-in person's page asks for the worker, and what it
    stands behind ({"sw", "scope"}); None where there is none to ask for."""
    if not on() or "social.nosignal_worker" not in current_app.view_functions:
        return None
    return {"sw": url_for("social.nosignal_worker"), "scope": url_for("social.home")}
