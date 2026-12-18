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
  workers, and the deploy's health check. Everything else is closed: every
  page, every drawing's link and picture, the Pad and Flip, the API, invites
  and joining, the stand-in at /host.
- WHAT A VISITOR SEES (page): the splash the Blooby app opens with, played
  once (the word draws itself, the lamp comes up, Blooby jumps, the period
  winks) and resting on its last frame, with one quiet line under it, "Coming
  soon." (locked.html; splash-boot.js and splash.js, THE REST). A link's
  preview says the name and nothing else. Search engines are asked to leave
  it out (noindex), and no cache keeps it (no-store).
- ANYTHING ELSE (refused): a request that is not a page (the API, a .json, a
  form's post) gets 403 and {"error": "locked"}.

verify_lock.py holds all of it.
"""
from flask import current_app, jsonify, make_response, render_template, request

#: The endpoints anybody may reach while the site is locked (see above).
OPEN = frozenset({
    # the deploy's health check (app.py, _health): Render asks it of every
    # deploy, at whatever address it uses
    "healthz",
    # the files: the app's, Skribl's and the site's own
    "static", "skribl.static", "social.static",
    # the two apps on a Home Screen
    "social.manifest", "skribl.skribl_manifest", "social.push_worker", "skribl.skribl_sw",
    # signing in, and the sign-in page's ask for a way back in
    "social.signin", "social.signin_options", "social.signin_verify", "social.signin_ask",
    # a one-time link's way back in, for a lost passkey (an admin's, or the CLI's)
    "social.recover", "social.recover_check", "social.recover_options", "social.recover_verify",
    # signing out
    "social.signout", "social.signout_everywhere",
})

#: What a link's preview, a search engine and every cache are told of the
#: lock's own answers.
UNSEEN = "noindex, nofollow"


def is_open(endpoint):
    """Whether anybody may reach this endpoint while the site is locked."""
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
    rule = request.url_rule.rule if request.url_rule is not None else request.path
    return "/api/" not in rule and not rule.endswith(".json")


def _unseen(resp):
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Robots-Tag"] = UNSEEN
    return resp


def page():
    """The splash, resting, with "Coming soon." (locked.html)."""
    from . import site_csp
    asset = current_app.extensions["social_asset"]
    resp = make_response(render_template("social/locked.html", social_asset=asset), 200)
    # Its own policy, as the site's pages carry (it has no script in the page:
    # splash-boot.js and splash.js are files). On Skribl's own addresses
    # Skribl puts its own back as the response leaves, which allows the same.
    resp.headers["Content-Security-Policy"] = site_csp()
    return _unseen(resp)


def refused():
    """403, {"error": "locked"}, for anything that is not a page."""
    resp = jsonify({"error": "locked"})
    resp.status_code = 403
    return _unseen(resp)


def answer():
    """The lock's answer to a request that does not pass: the splash for a
    page, else refused()."""
    return page() if wants_page() else refused()
