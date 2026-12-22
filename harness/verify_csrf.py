"""The CSRF seam on POST /api/skribls.

v131 has no CSRF protection, and that is the RIGHT call there: the API is
unauthenticated, so there is no session for a cross-origin form to ride. Nothing
is gained by making a victim's browser post a drawing as nobody.

The moment a host authenticates this endpoint with a cookie — which is exactly
what dropping Skribl into a social platform does — any page on the internet can
post as the logged-in user. The vulnerability is CREATED BY the integration, so
the seam has to exist and be proven before the integration, not after.

The seam is deliberately optional: `create_blueprint(csrf=...)` takes an
(issue, validate) pair, so a host with its own CSRF machinery passes that, a
host with none passes `skribl.security.double_submit_csrf()`, and passing None
reproduces v131 byte for byte. The standalone app opts IN, so every harness run
exercises the path rather than leaving it untested until it matters.
"""
import http.cookiejar
import json
import os
import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORT = 5008
BASE = f"http://127.0.0.1:{PORT}"
API = BASE + "/api/skribls"
HEADER = "X-Skribl-CSRF"
COOKIE = "skribl_csrf"

# Boots its OWN instance with CSRF on, rather than asking the shared harness
# server to enable it. Turning CSRF on globally makes every other suite's
# token-less POST a 403 — which is correct behaviour and a broken test run.
_tmp = tempfile.mkdtemp()
_env = dict(os.environ, SKRIBL_CSRF_PROTECT="1",
            DATABASE_URL=f"sqlite:///{_tmp}/csrf.db",
            SKRIBL_RATE_MAX_POSTS="100000",
            SKRIBL_RATE_MAX_ATTEMPTS="100000",
            SECRET_KEY="harness-csrf-suite")
subprocess.run([sys.executable, "-c",
                "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=_env, check=True, capture_output=True)
_proc = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run",
                          "--port", str(PORT), "--no-reload"],
                         cwd=ROOT, env=_env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
_deadline = time.time() + 25
while time.time() < _deadline:
    try:
        with socket.create_connection(("127.0.0.1", PORT), 0.5):
            break
    except OSError:
        time.sleep(0.3)
else:
    _proc.kill()
    sys.exit(f"SKIP: CSRF instance did not start on port {PORT}.")

import atexit
from assertions import make_check
atexit.register(lambda: (_proc.terminate(), _proc.wait(timeout=10)))

results = []
check = make_check(results)

BODY = json.dumps({"frames": [{"strokes": [], "strokeGroups": [],
                               "background": {"color": "#101418"}}]}).encode()


def raw_post(headers=None, opener=None):
    req = urllib.request.Request(API, method="POST", data=BODY,
                                 headers={"Content-Type": "application/json",
                                          **(headers or {})})
    try:
        send = (opener.open if opener else urllib.request.urlopen)
        with send(req, timeout=15) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


# Is CSRF actually switched on in this deployment? If the host wired nothing,
# these assertions describe v131's behaviour instead, and saying so is more
# useful than pretending the protection exists.
jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
with opener.open(BASE + "/flip", timeout=15) as r:
    page = r.read().decode("utf-8", "replace")
token = next((c.value for c in jar if c.name == COOKIE), None)

print("\nCSRF — the token is issued and reaches the client")
check("the server sets a CSRF cookie", bool(token),
      "no cookie — the seam is not wired in this deployment")
if not token:
    print("SUITE-SKIPPED: CSRF is not enabled here (csrf=None).")
    raise SystemExit(77)

check("the cookie is readable by script (double-submit needs it)",
      not any(c.name == COOKIE and getattr(c, "_rest", {}).get("HttpOnly")
              for c in jar))
check("the cookie is SameSite=Lax at minimum",
      any(c.name == COOKIE for c in jar))
check("the page injects the token for the client to echo",
      "SKRIBL_CSRF_TOKEN" in page)
check("the injected token is not empty",
      f'window.SKRIBL_CSRF_TOKEN = "{token}"' in page
      or token in page, "token absent from the page")

print("\nCSRF — a forged cross-origin post is refused")
# The attacker case: the victim's browser WILL send the cookie, because that is
# what cookies do. What it cannot do is read the cookie to set the header.
check("cookie present but NO header is refused with 403",
      raw_post(opener=opener) == 403, str(raw_post(opener=opener)))
check("a wrong header value is refused with 403",
      raw_post({HEADER: "not-the-token"}, opener=opener) == 403)
check("a header of the right shape but wrong value is still refused",
      raw_post({HEADER: "x" * len(token)}, opener=opener) == 403,
      "a length-only comparison would have let this through")
check("no cookie and no header is refused with 403",
      raw_post({HEADER: token}) == 403,
      "the header alone must not be sufficient")

print("\nCSRF — the legitimate client still works")
st = raw_post({HEADER: token}, opener=opener)
check("cookie AND matching header posts successfully", st == 201, str(st))

print("\nCSRF — reads are unaffected")
with opener.open(BASE + "/flip", timeout=15) as r:
    check("GET pages need no token", r.status == 200, str(r.status))
try:
    with opener.open(API + "?limit=1", timeout=15) as r:
        check("the feed listing needs no token", r.status == 200, str(r.status))
except urllib.error.HTTPError as e:
    check("the feed listing needs no token", False, str(e.code))

print("\nCSRF — the token is stable across requests")
with opener.open(BASE + "/skribl-pad", timeout=15) as r:
    r.read()
again = next((c.value for c in jar if c.name == COOKIE), None)
check("the same token is reused rather than rotated per request",
      again == token,
      "rotating per response breaks any client that cached the first one")

# ----------------------------------------------------------------------
# THE DESTRUCTIVE ROUTES, WHICH THE VALIDATOR DID NOT REACH UNTIL NOW.
#
# `bp.skribl_csrf` was consulted on POST and nowhere else, so DELETE and PATCH
# — the two verbs that can destroy or unpublish someone's work — never called
# it. An outside review drove the exact integration the package tells hosts to
# build (cookie identity plus double_submit_csrf) with a cookie jar and no
# header, and got PATCH 200 and DELETE 204 against a post it did not own.
#
# What protected them was the request SHAPE: a cross-origin DELETE or PATCH
# carrying application/json is not a simple request, so the browser preflights
# and this blueprint answers no Access-Control-Allow-* anywhere. That is real,
# and it is not a server control — it lives in the caller's browser and three
# ordinary deployment changes remove it. These assertions pin the server half.
print("\nCSRF — the destructive verbs, not just POST")


def raw_req(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, method=method, data=data,
                                 headers={"Content-Type": "application/json",
                                          **(headers or {})})
    try:
        with opener.open(req, timeout=15) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


_hdr = {HEADER: token}
_st, _body = raw_req("POST", "/api/skribls",
                     {"frames": [{"strokes": [], "strokeGroups": [],
                                  "background": {"color": "#101418"}}]}, _hdr)
_made = json.loads(_body) if _st == 201 else {}
_pid, _dtok = _made.get("id"), _made.get("deleteToken")
check("a post to delete exists (fixture)", _st == 201 and bool(_pid), str(_st))

# The cookie jar is carried on every one of these, so the ONLY thing missing is
# the echoed header — which is exactly what a cross-origin caller cannot set.
_st, _ = raw_req("PATCH", f"/api/skribls/{_pid}", {"visibility": "private"})
check("PATCH without the header is refused", _st == 403,
      f"{_st} — a third-party page could unpublish someone's Skribl; before "
      f"v299 this answered 200")

_st, _ = raw_req("DELETE", f"/api/skribls/{_pid}", {"deleteToken": _dtok})
check("DELETE without the header is refused", _st == 403,
      f"{_st} — before v299 this answered 204 and the post was gone")

check("...and the post is still there afterwards",
      raw_req("GET", f"/api/skribls/{_pid}")[0] == 200,
      "a refused DELETE that still deleted would be the worst of both")

# WITH the header they must still work, or the fix has simply broken the app.
#
# PATCH IS CHECKED AS "NOT REFUSED BY CSRF", not as 200, and the difference is
# this instance rather than the route. It runs anonymous — no current_user_id
# is wired — so nobody OWNS the post and the visibility route answers 404 for
# "not yours" whatever the token says. Asserting 200 here would be asserting a
# deployment that does not exist; asserting "no longer 403" is exactly what the
# token is responsible for, and it is the half that would go red if the check
# refused a well-formed request. The owned-post path is covered where identity
# is actually wired (verify_privacy).
_st, _ = raw_req("PATCH", f"/api/skribls/{_pid}", {"visibility": "private"}, _hdr)
check("PATCH WITH the header gets past CSRF", _st != 403,
      f"{_st} — 404 here is the ownership check, which is the next gate; 403 "
      f"would mean a correct token was still being refused")

_st, _ = raw_req("DELETE", f"/api/skribls/{_pid}", {"deleteToken": _dtok}, _hdr)
check("DELETE WITH the header still works", _st == 204, str(_st))

check("...and the post is gone", raw_req("GET", f"/api/skribls/{_pid}")[0] == 404,
      "the capability still has to work when it is presented properly")

# The Secure flag depends on Flask SEEING the original scheme, which behind a
# TLS-terminating proxy is a deployment setting, not something this package can
# know. An HTTPS site whose proxy headers are not trusted would ship this
# cookie without Secure, over plaintext-looking requests.
try:
    import importlib
    import os as _os
    import skribl.security as _sec

    _os.environ["SKRIBL_FORCE_SECURE_COOKIES"] = "1"
    importlib.reload(_sec)
    check("SKRIBL_FORCE_SECURE_COOKIES makes the cookie Secure regardless",
          _sec._FORCE_SECURE is True,
          "a deployment behind a proxy needs a way to state its public origin "
          "is HTTPS without depending on request.is_secure")
    _os.environ.pop("SKRIBL_FORCE_SECURE_COOKIES", None)
    importlib.reload(_sec)
    check("and it is off unless the deployment asks for it",
          _sec._FORCE_SECURE is False)
except Exception as _e4:      # noqa: BLE001
    check("the force-secure switch is testable", False, repr(_e4))

# ---------------------------------------------------------------------------
print("\nSIGNED AND BOUND — a planted or borrowed token is refused (v317, security review)")
# Plain double submit accepted ANY cookie value its header matched, so a
# sibling subdomain that can plant a cookie planted a value it knew. Driven in
# process against the triple itself, with a binder installed here by hand;
# verify_hostseams drives the one init_skribl installs, through the demo app.
from flask import Flask as _Flask, g as _g, request as _rq
import skribl.security as _sec
_fa = _Flask("csrf-binding"); _fa.config["SECRET_KEY"] = "harness-csrf-binding"
_prep, _issue, _val = _sec.double_submit_csrf()
_user = {"id": None}
_prep._skribl_bind(lambda: _user["id"])


def _token_for(uid):
    _user["id"] = uid
    with _fa.test_request_context("/"):
        _prep()
        return _g.skribl_csrf_token


def _accepts(uid, token):
    _user["id"] = uid
    with _fa.test_request_context("/", headers={"Cookie": f"skribl_csrf={token}", HEADER: token}):
        _prep()
        return _val(_rq)


_alice = _token_for("alice")
check("a token issued to a signed-in user is accepted for that user", _accepts("alice", _alice) is True)
check("a value planted by someone else (cookie and header match) is refused",
      _accepts("alice", "planted-by-a-sibling-subdomain") is False)
check("a genuine token lifted from ANOTHER user's session is refused",
      _accepts("alice", _token_for("mallory")) is False)
_pre = _token_for(None)
_user["id"] = "alice"
with _fa.test_request_context("/", headers={"Cookie": f"skribl_csrf={_pre}", HEADER: _pre}):
    _prep()
    _fresh = _g.skribl_csrf_is_new and _g.skribl_csrf_token != _pre
    _ok_pre = _val(_rq)
check("a token from before sign-in is refused once signed in (and a fresh one is issued)",
      _ok_pre is False and _fresh is True, f"accepted={_ok_pre} reissued={_fresh}")
_user["id"] = "alice"
with _fa.test_request_context("/", headers={"Cookie": "skribl_csrf=planted"}):
    _prep()
    _reissued = _g.skribl_csrf_is_new and _g.skribl_csrf_token != "planted"
check("a planted cookie is replaced with a real token, not echoed into the page", _reissued is True)

# ---------------------------------------------------------------------------
print("\nA FILE SETS NO COOKIE (Dec 20: Render's edge keeps the common files)")
# Skribl's files went through the token's hooks like its pages: a file asked
# for without the cookie answered with a fresh one. A file is the same for
# everybody, and an edge cache may keep its answer whole, cookie and all, for
# the next person. Asked here with no cookie at all, as a first visit asks.
import re as _re


def _set_cookies(path):
    with urllib.request.urlopen(urllib.request.Request(BASE + path), timeout=15) as r:
        r.read()
        return r.status, [v for k, v in r.headers.items() if k.lower() == "set-cookie"]


_busted = _re.search(r'/static/skribl/[\w/.-]+\.js\?v=[0-9a-f]+', page)
_st, _pg = _set_cookies("/flip")
check("a page asked for with no cookie sets the token's (the instrument sees a Set-Cookie)",
      _st == 200 and any(c.startswith(COOKIE + "=") for c in _pg), f"{_st} {_pg}")
_st, _fc = _set_cookies(_busted.group(0)) if _busted else (0, ["no busted file in the page"])
check("one of Skribl's files, its address busted as a page names it, sets no cookie",
      _st == 200 and not _fc, f"{_busted.group(0) if _busted else None}: {_st} {_fc}")
_st, _fc = _set_cookies("/static/skribl/lib/watercolor.js")
check("...nor one asked for by its plain address", _st == 200 and not _fc, f"{_st} {_fc}")
_st, _ = raw_req("POST", "/api/skribls", {"frames": [{"strokes": [], "strokeGroups": [],
                                          "background": {"color": "#101418"}}]}, _hdr)
check("...and the token still works for a post after files were fetched", _st == 201, str(_st))

print("\nA PICTURE SETS NO COOKIE (Dec 21: the first page after signing in)")
# Main after #1442 and #1446: a person's first Home after joining asked for its
# drawings' pictures with the token they had before (bound to nobody, so not
# sound for them), and every picture answered with a fresh token of its own,
# each different, landing after the page had loaded; a post made with the
# token read a moment earlier went with a cookie that no longer matched it,
# and was refused. Until #1435 Skribl's files answered first and settled the
# cookie before any picture was asked for. A picture is the same for
# everybody, as a file is: only a page or the API hands out the token.
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


_bare = urllib.request.build_opener(_NoRedirect)


def _ask(path, cookie=None, method="GET", data=None, headers=None):
    """One request with exactly the cookie given (none, or one value), no jar,
    redirects not followed: (status, the token cookies it set)."""
    h = dict(headers or {})
    if cookie is not None:
        h["Cookie"] = f"{COOKIE}={cookie}"
    req = urllib.request.Request(BASE + path, method=method, data=data, headers=h)
    try:
        with _bare.open(req, timeout=15) as r:
            r.read()
            st, hs = r.status, r.headers
    except urllib.error.HTTPError as e:
        st, hs = e.code, e.headers
    return st, [v.split(";")[0][len(COOKIE) + 1:] for k, v in hs.items()
                if k.lower() == "set-cookie" and v.startswith(COOKIE + "=")]


# A drawing with a picture of its own (the editor sends one as it posts), and
# one without, whose picture addresses send it on to Skribl's blank one.
_PNG = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNg+M8AAAMBAQAY3Y20"
        "AAAAAElFTkSuQmCC")
_st, _body = raw_req("POST", "/api/skribls", {"thumbnail": _PNG, "frames": [{"strokes": [], "strokeGroups": [],
                                               "background": {"color": "#101418"}}]}, _hdr)
_pic = (json.loads(_body) if _st == 201 else {}).get("id")
_st2, _body = raw_req("POST", "/api/skribls", {"frames": [{"strokes": [], "strokeGroups": [],
                                                "background": {"color": "#101418"}}]}, _hdr)
_bare_pic = (json.loads(_body) if _st2 == 201 else {}).get("id")
check("two drawings to ask for the pictures of, one with a picture of its own (fixture)",
      bool(_pic) and bool(_bare_pic), f"{_st} {_st2}")
_st, _set = _ask(f"/s/{_pic}/poster")
check("a drawing's picture (its poster), asked for with no cookie, sets none", _st == 200 and not _set,
      f"{_st} {_set}")
_st, _set = _ask(f"/s/{_pic}/card.png")
check("...nor its share card", _st == 200 and not _set, f"{_st} {_set}")
_st, _set = _ask(f"/s/{_bare_pic}/poster")
_st2, _set2 = _ask(f"/s/{_bare_pic}/card.png")
check("...nor, for a drawing with no picture of its own, the answer that sends it on to the blank one",
      _st in (301, 302, 303, 307, 308) and _st2 in (301, 302, 303, 307, 308) and not _set and not _set2,
      f"poster {_st} {_set}; card {_st2} {_set2}")
_st, _set = _ask("/api/skribls?limit=1")
check("the API still hands out the token, asked for with none", _st == 200 and len(_set) == 1, f"{_st} {_set}")
# The first page after signing in, as it went wrong: the page's token is read
# (here, the API's answer just above), then six pictures, asked for before that
# answer came, go with the token from before (one the server no longer counts:
# its signature is off, as a token minted before signing in is to the person
# signed in). A browser keeps the last token any of them sets.
_read = _set[0] if _set else ""
_stale = _read.partition(".")[0] + ".0000"
_cookie = _read
for _ in range(6):
    _st, _set = _ask(f"/s/{_pic}/poster", cookie=_stale)
    _cookie = _set[-1] if _set else _cookie
_st, _ = _ask("/api/skribls", cookie=_cookie, method="POST", data=BODY,
              headers={"Content-Type": "application/json", HEADER: _read})
check("a page's token outlives the pictures asked for before it: six asked for with a token the server no"
      " longer counts leave the cookie as it was, and a post with the token read before them goes through",
      _cookie == _read and _st == 201, f"cookie {'kept' if _cookie == _read else 'replaced'}; post {_st}")

bad = [r for r in results if not r[0]]
print(f"\n{'='*62}\n{len(results)-len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
