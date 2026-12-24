"""THE SITE, LOCKED: ONLY ITS OWNER GETS PAST THE SPLASH (the owner, Dec 18:
"Can we make it so no one can see anything if they go to blooby app or the
render site. I want it to only be a splash screen for everyone but me.";
then "All yes" to the lock mock's four picks: the splash with one quiet line,
"Coming soon."; only the owner, signed in, gets in; the Render address sends
everyone to blooby.app; and it turns on by itself once deployed).

What the lock shows, what it leaves open and who passes. Where and when it is
on are the host's (app.py, _site_lock): at the site's own address, the Render
address sending everyone there, on wherever SKRIBL_SOCIAL_HOME_HOSTS is set
unless BLOOBY_LOCK is 0.

- WHO PASSES: the site's admin, signed in. The first person to join is the
  admin and nobody else ever becomes one (accounts.py, join_verify), so that
  is the owner. Anybody else, signed in or not, sees the splash; nothing of
  theirs is touched, and the day the lock comes off it is all there.
- WHAT STAYS OPEN (OPEN): the splash and what it is made of (the site's,
  Skribl's and the app's own files: pictures and code, no drawing of
  anybody's), the sign-in page and its passkey ceremony, the way back in for a
  lost passkey (a one-time link's page and its ceremony, and the sign-in
  page's ask for one), signing out, the two apps' manifests and service
  workers, and the deploy's health check; and the address any of those had
  before the site was at the top (addresses.py: the owner's own bookmark of
  the sign-in page, a one-time link already sent), which goes on to it.
  Everything else is closed: every
  page, every drawing's link and picture, the Pad and Flip, the API, invites
  and joining, the stand-in at /host.
- WHAT A VISITOR SEES (page): the splash the Blooby app opens with, played
  once (the word draws itself, the lamp comes up, Blooby jumps, the period
  winks) and resting on its last frame, with one quiet line under it, "Coming
  soon." (locked.html; splash-boot.js and splash.js, THE REST). No cache
  keeps it (no-store).
- IN GOOGLE AS "COMING SOON" (the owner, Dec 18, of blooby.app's listing:
  "Keep blooby.app in Google as 'coming soon'"): the front page alone (the
  site's address with no path, front()) may be listed: its title the
  homepage's ("Blooby — Draw, Animate & Share"), its description SOON and
  the homepage's own, its address the public website's, and Blooby's icon,
  so a search for the name still finds it while nothing of anybody's shows.
  A link to it in a message reads the same. Every other address says the
  name alone and asks search engines to leave it out (noindex).
- ANYTHING ELSE (refused): a request that is not a page (the API, a .json, a
  form's post) gets 403 and {"error": "locked"}.

verify_lock.py holds all of it.
"""
from flask import current_app, jsonify, make_response, render_template, request

from . import addresses

#: The endpoints anybody may reach while the site is locked (see above).
OPEN = frozenset({
    # the deploy's health check (app.py, _health): Render asks it of every
    # deploy, at whatever address it uses
    "healthz",
    # Blooby's icon where some apps and crawlers look for a site's (app.py,
    # _site_favicon)
    "favicon",
    # the files: the app's, Skribl's and the site's own
    "static", "skribl.static", "social.static",
    # the two apps on a Home Screen
    "social.manifest", "skribl.skribl_manifest", "social.push_worker", "skribl.skribl_sw",
    # ...and the worker that answers a page with no signal (nosignal.py): its
    # script holds one page of words and Blooby asleep, nothing of anybody's
    "social.nosignal_worker",
    # signing in, and the sign-in page's ask for a way back in
    "social.signin", "social.signin_options", "social.signin_verify", "social.signin_ask",
    # a one-time link's way back in, for a lost passkey (an admin's, or the CLI's)
    "social.recover", "social.recover_check", "social.recover_options", "social.recover_verify",
    # signing out
    "social.signout", "social.signout_everywhere",
})

#: What a search engine is told of every answer of the lock's but the front
#: page's (front).
UNSEEN = "noindex, nofollow"
#: The lock's one line, under the splash and first in the front page's
#: description.
SOON = "Coming soon."


def is_open(endpoint, args=None, method="GET"):
    """Whether anybody may reach this endpoint (with the `args` in its
    address, by this verb) while the site is locked. An address from before
    the site was at the top is as open as the page it leads to, and a closed
    one gives the splash as every closed page does, never saying where it
    would have led."""
    if endpoint == "social.was":
        endpoint = addresses.leads_to((args or {}).get("rest"), method)
    return endpoint in OPEN


def may_pass():
    """Whether this request's person gets past the lock: the site's admin,
    signed in."""
    from .security import current_person
    me = current_person()
    return me is not None and bool(me.is_admin)


def wants_page():
    """Whether the request asks for a page, so the lock answers with the
    splash: a GET or a HEAD of anything but the API or a .json."""
    if request.method not in ("GET", "HEAD"):
        return False
    # An address nothing answers is the site's wrong address, and an old one
    # its forwarding: their rule says "anything", so the address itself is read.
    rule = request.path if request.url_rule is None or request.endpoint in ("social.lost", "social.was") \
        else request.url_rule.rule
    return "/api/" not in rule and not rule.endswith(".json")


def _unseen(resp, listed=False):
    resp.headers["Cache-Control"] = "no-store"
    if not listed:
        resp.headers["X-Robots-Tag"] = UNSEEN
    return resp


def front():
    """Whether this request is for the front page, the one address of the
    lock's a search engine may list: the site's own address with no path (a
    query or none). The host's lock only answers here at the site's own
    address (app.py, _site_lock)."""
    return request.path == "/"


def page():
    """The splash, resting, with "Coming soon." (locked.html): at the front
    page, as Google may list it; anywhere else, the name alone and noindex."""
    from . import site_csp
    from .brand import current
    asset = current_app.extensions["social_asset"]
    listed = front()
    resp = make_response(render_template(
        "social/locked.html", social_asset=asset, soon=SOON, listed=listed,
        description=f"{SOON} {current().home_description}"), 200)
    # Its own policy, as the site's pages carry (it has no script in the page:
    # splash-boot.js and splash.js are files). On Skribl's own addresses
    # Skribl puts its own back as the response leaves, which allows the same.
    resp.headers["Content-Security-Policy"] = site_csp()
    return _unseen(resp, listed)


def refused():
    """403, {"error": "locked"}, for anything that is not a page."""
    resp = jsonify({"error": "locked"})
    resp.status_code = 403
    return _unseen(resp)


def answer():
    """The lock's answer to a request that does not pass: the splash for a
    page, else refused()."""
    return page() if wants_page() else refused()
