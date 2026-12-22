"""Skribl mounted under a url_prefix — the whole point of the blueprint.

Every other suite drives Skribl at the ROOT prefix, which is exactly why the
hardcoded route literals in flip.js survived so long: they were correct at the
root and would have 404'd anywhere else, with all 632 assertions still green.

This suite is the missing coverage. It boots a SECOND server with
SKRIBL_URL_PREFIX=/skribl on its own port, and drives it with a real browser.
It is self-contained — it does not use the runner's server on 5001 — so it can
prove the mount without disturbing any other suite.
"""
import json, os, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/skribl"
PORT = 5007
BASE = f"http://127.0.0.1:{PORT}"

results = []
check = make_check(results)

def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'='*62}\n{len(results)-len(bad)}/{len(results)} passed" +
          ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    # exit 1 on any failure, like every other summarising suite. This line was
    # `sys.exit(0)` unconditionally — the only suite with that defect — so a
    # prefix regression would have been recorded as "ok — 29/33 passed" in a
    # PASS run. Found by mutation-testing the P0-1 navigation pin: the mutant
    # failed 4 assertions and the aggregate still said PASS.
    sys.exit(1 if bad else 0)

# ---------- boot a prefixed instance on its own port ----------
tmp = tempfile.mkdtemp()
env = dict(os.environ,
           SKRIBL_URL_PREFIX=PREFIX,
           DATABASE_URL=f"sqlite:///{tmp}/prefix.db",
           SKRIBL_RATE_MAX_POSTS="100000",
           SECRET_KEY="harness-prefix-suite")
subprocess.run([sys.executable, "-c",
                "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=env, check=True, capture_output=True)
proc = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run",
                         "--port", str(PORT), "--no-reload"],
                        cwd=ROOT, env=env,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def wait_ready(timeout=25):
    end = time.time() + timeout
    while time.time() < end:
        if proc.poll() is not None:
            return False
        try:
            with socket.create_connection(("127.0.0.1", PORT), 0.5):
                return True
        except OSError:
            time.sleep(0.3)
    return False

try:
    if not wait_ready():
        sys.exit(f"SKIP: prefixed instance did not start on port {PORT}.")

    def get(path):
        try:
            with urllib.request.urlopen(BASE + path, timeout=10) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    print("\nPREFIX — the surfaces answer under /skribl and NOT at the root")
    for path, label in [("/", "Pad"), ("/skribl-pad", "Pad (alias)"), ("/flip", "Flip")]:
        st, _ = get(PREFIX + path)
        check(f"{label} serves 200 at {PREFIX}{path}", st == 200, str(st))
    for path in ("/flip", "/api/skribls"):
        st, _ = get(path)
        check(f"root {path} is NOT served (would be the host's)", st == 404, str(st))
    st, body = get("/")
    check("root / is the host's own page (Blooby's Home, at the top since Dec 21), never the Pad",
          st == 200 and b"/social/static/social.css" in body and b"/static/app.js" not in body, str(st))

    print("\nASSETS — blueprint static follows the prefix")
    for f in ("app.js", "flip.js", "styles.css"):
        st, _ = get(f"{PREFIX}/static/{f}")
        check(f"{PREFIX}/static/{f} serves 200", st == 200, str(st))

    print("\nSEAM — the injected config carries the prefixed routes")
    for path, label in [("/", "Pad"), ("/flip", "Flip")]:
        st, body = get(PREFIX + path)
        html = body.decode("utf-8", "replace")
        api = f'window.SKRIBL_API_BASE = "{PREFIX}/api/skribls"'
        check(f"{label} injects the prefixed API base", api in html,
              "missing" if api not in html else "")
        check(f"{label} carries no bare /api/skribls literal",
              'window.SKRIBL_API_BASE = "/api/skribls"' not in html)

    print("\nOFFLINE — the service worker follows the prefix")
    st, body = get(PREFIX + "/sw.js")
    sw = body.decode("utf-8", "replace")
    check(f"the worker is served at {PREFIX}/sw.js", st == 200, str(st))
    check("...and answers for the prefixed pages, not the root's",
          f'"{PREFIX}/skribl-pad"' in sw and '"/skribl-pad"' not in sw.replace(f'"{PREFIX}/skribl-pad"', ""),
          "missing" if f'"{PREFIX}/skribl-pad"' not in sw else "a root page listed")
    st, body = get(PREFIX + "/")
    html = body.decode("utf-8", "replace")
    check(f"the Pad registers it with the scope {PREFIX}/",
          f'data-scope="{PREFIX}/"' in html and f'data-sw="{PREFIX}/sw.js"' in html)

    # ---------- a real post, end to end, through the browser ----------
    from playwright.sync_api import sync_playwright

    print("\nEND TO END — posting and replaying under the prefix")
    frame = {"strokes": [], "strokeGroups": [], "background": {"color": "#101418"}}
    payload = {"title": "prefix probe", "frames": [frame]}
    req = urllib.request.Request(
        BASE + PREFIX + "/api/skribls", method="POST",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        created = json.loads(r.read())
    check("POST under the prefix returns 201", r.status == 201, str(r.status))
    sid = created.get("id")
    check("the response carries a public id", bool(sid), str(sid))
    check("the returned url is prefixed, not rooted",
          str(created.get("url", "")).startswith(PREFIX + "/s/"), str(created.get("url")))

    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        failed = []
        pg.on("requestfailed", lambda r: failed.append(r.url))

        pg.goto(f"{BASE}{PREFIX}/s/{sid}", wait_until="load")
        pg.wait_for_timeout(2500)
        check("player page loads under the prefix with no JS errors",
              not errors, "; ".join(errors[:2]))
        check("no request failed while loading the player",
              not failed, "; ".join(failed[:2]))
        loaded = pg.evaluate(
            "() => !!(window.SKRIBL_PLAYER_ID && window.SKRIBL_API_BASE)")
        check("the player's config globals are present", loaded)
        api_base = pg.evaluate("() => window.SKRIBL_API_BASE")
        check("player API base is prefixed", api_base == PREFIX + "/api/skribls", str(api_base))

        # Flip is the surface that had no config block at all before v132.
        ferrors = []
        fp = b.new_page()
        fp.on("pageerror", lambda e: ferrors.append(str(e)))
        fp.goto(f"{BASE}{PREFIX}/flip", wait_until="load")
        fp.wait_for_timeout(2000)
        check("Flip loads under the prefix with no JS errors",
              not ferrors, "; ".join(ferrors[:2]))
        check("Flip's API base is prefixed (the bug this refactor closes)",
              fp.evaluate("() => window.SKRIBL_API_BASE") == PREFIX + "/api/skribls",
              str(fp.evaluate("() => window.SKRIBL_API_BASE")))
        check("Flip's player base is prefixed",
              fp.evaluate("() => window.SKRIBL_PLAYER_BASE") == PREFIX + "/s",
              str(fp.evaluate("() => window.SKRIBL_PLAYER_BASE")))

        # ---------- NAVIGATION stays under the prefix (external review P0-1) --
        # This suite proved every ROUTE resolves under /skribl by navigating to
        # each one directly — which is exactly how four hardcoded hrefs
        # (Pad→Flip, Flip→Pad, both player CTAs) stayed green while escaping
        # the prefix on every real click. A route test proves the destination
        # exists; only a CLICK proves the link points at it. So: click, then
        # assert the URL, not the dialog — the verify_layout lesson applied to
        # its neighbour.
        print("\nPREFIX — clicked navigation stays under the prefix")
        # Flip → Pad is the guard-free direction: one real click.
        back_href = fp.evaluate(
            "() => { const a = document.querySelector('a[aria-label^=\"Back to Skribl Pad\"]');"
            " return a ? a.getAttribute('href') : null; }")
        check("Flip's back link is prefix-derived", 
              back_href is not None and back_href.startswith(PREFIX + "/"),
              str(back_href))
        fp.click("#moreBtn"); fp.wait_for_timeout(400)   # v293: the link is a ⋯ menu row
        fp.click('a[aria-label^="Back to Skribl Pad"]')   # its name begins so; it goes on to say what the Pad is
        # The page it leaves is already loaded: wait for the ADDRESS to change
        # (the switch glides its pill first, lib/editorswitch.js), then load.
        fp.wait_for_url(lambda u: "/flip" not in u, timeout=5000)
        fp.wait_for_load_state("load")
        check("clicking it lands under the prefix",
              fp.url.startswith(BASE + PREFIX + "/"), fp.url)
        # Pad → Flip goes through guardFlipNavigation, which navigates via
        # flipBtn.getAttribute('href') — assert the attribute it will read.
        pad_flip_href = fp.evaluate(
            "() => { const a = document.getElementById('flipBtn');"
            " return a ? a.getAttribute('href') : null; }")
        check("Pad's Flip link is prefix-derived (the href the guard navigates to)",
              pad_flip_href == PREFIX + "/flip", str(pad_flip_href))
        b.close()

    # ---------- static gate: no internal root-literal hrefs, ever ------------
    # The four links above were each individually obvious and each individually
    # missed. The class is cheaper to refuse than the instances are to find:
    # a Skribl template may not contain href="/..." at all. External links are
    # absolute (https:) and fragment/JS hrefs don't match, so no allowlist is
    # needed today; if one ever is, add the specific file+line here with why.
    print("\nPREFIX — templates contain no internal root-literal hrefs")
    import re as _re
    _tpl_dir = ROOT / "skribl" / "templates"
    _bad = []
    for _t in sorted(_tpl_dir.rglob("*.html")):
        for _i, _line in enumerate(_t.read_text(encoding="utf-8").splitlines(), 1):
            if _re.search(r'href="/', _line):
                _bad.append(f"{_t.relative_to(ROOT)}:{_i}")
    check("no template hardcodes an internal root URL", not _bad, "; ".join(_bad[:4]))

    print("\nCSP — the policy still applies under the prefix")
    import urllib.request as _u
    r = _u.urlopen(BASE + PREFIX + "/flip", timeout=10)
    csp = r.headers.get("Content-Security-Policy", "")
    check("Flip carries a CSP under the prefix", "default-src 'self'" in csp, csp[:60])
    check("and it is the restrictive default", "frame-ancestors 'self'" in csp)
    ra = _u.urlopen(BASE + PREFIX + "/static/app.js", timeout=10)
    check("prefixed static assets carry the security headers",
          ra.headers.get("X-Content-Type-Options") == "nosniff",
          str(ra.headers.get("X-Content-Type-Options")))

finally:
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()


# ---- the documented session contract is now enforced -----------------------
# The package docs say the host MUST provide a session callable, but
# create_blueprint(session=None) accepted it and models.session() fell through
# to the process-wide binding. An app initialised WITHOUT a session could
# therefore reach whichever database the last app to pass one had bound — the
# cross-application coupling the per-app extension storage was written to end,
# reintroduced through the door left open for it. Failing at startup is safer
# than discovering the wrong database mid-request.
try:
    import sys as _sys, pathlib as _pl
    # this suite drives a subprocess server, so the package is not on
    # the path here the way it is in suites that import it directly
    _sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
    import flask
    import skribl

    _raised = None
    try:
        skribl.init_skribl(flask.Flask("no_session_app"))
    except Exception as _e1:      # noqa: BLE001
        _raised = _e1
    check("initialising without a session is refused at startup",
          isinstance(_raised, (TypeError, RuntimeError, ValueError)),
          f"got {_raised!r} — a missing session must not be discoverable only "
          "later, as a query against another application's database")
    check("and the refusal names what the host has to do",
          _raised is not None and "session" in str(_raised).lower(),
          f"message was {str(_raised)!r}")

    _app_ok = flask.Flask("with_session_app")
    _sentinel = object()
    skribl.init_skribl(_app_ok, session=lambda: _sentinel)
    with _app_ok.app_context():
        from skribl.models import session as _sess
        check("an app that supplies one resolves its own session",
              _sess() is _sentinel)
except Exception as _e2:          # noqa: BLE001
    check("the session contract is testable", False, repr(_e2))


summarise_and_exit()
