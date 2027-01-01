"""Standalone host for Skribl.

Everything that was Skribl now lives in the `skribl` package as a blueprint.
What is left here is the HOST's job, and it is exactly the job the social-media
site will do instead: own the Flask app, own the database, own the secret key,
and register the blueprint.

The blueprint is registered with no url_prefix and the default static_url_path,
so every URL of Skribl's here is identical to v131's but one: the top, "/", is
Blooby's Home since Dec 21 ("One house at blooby.app"), and the Pad's own
address is /skribl-pad, as it always was too. Moving Skribl under /skribl is
a one-line change here — see init_skribl's arguments — and requires no edit to
any template, any client script, or any route.
"""
import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

import skribl
import skribl.models
import skribl.security
import skribl.storage
from skribl.core import _env_int

# The ONLY SQLAlchemy instance in the tree. Skribl no longer owns one; it is
# handed this one's session below, which is what a host app will do too.
db = SQLAlchemy()


# Markers that say "this is not somebody's laptop". Detection used to be
# `RENDER` or `FLASK_ENV=production` — two names for one platform and one
# convention — so a deployment on Fly, Heroku, Cloud Run, App Service, ECS or a
# plain gunicorn on a VM silently got an EPHEMERAL SECRET_KEY, different in
# every worker. Nothing announces that; it shows up as sessions that drop,
# CSRF tokens rejected by the worker that did not mint them, and a rate limiter
# whose identity HMAC differs per process. (Outside review, low severity.)
#
# The detection is deliberately POSITIVE — it looks for evidence of a
# deployment rather than for evidence of a laptop. A missing marker therefore
# still gets the permissive dev path, which is what keeps `python -c "from app
# import app"` and one-off scripts working. Adding a marker tightens; it never
# loosens.
_PLATFORM_MARKERS = (
    "RENDER",                       # Render
    "DYNO",                         # Heroku
    "FLY_APP_NAME",                 # Fly.io
    "K_SERVICE",                    # Google Cloud Run
    "WEBSITE_SITE_NAME",            # Azure App Service
    "KUBERNETES_SERVICE_HOST",      # any Kubernetes pod
    "ECS_CONTAINER_METADATA_URI",   # AWS ECS
    "ECS_CONTAINER_METADATA_URI_V4",
    "AWS_EXECUTION_ENV",            # AWS Lambda / Fargate
)

#: Application servers that mean "more than one worker is plausible". The
#: Werkzeug dev server is deliberately absent: it is the one that means the
#: opposite. The ASGI names are here because this app is reachable through an
#: adapter, and a deployment that bothered with one is not a laptop.
_APP_SERVERS = ("gunicorn", "uwsgi", "waitress", "mod_wsgi", "hypercorn",
                "uvicorn")


# The demo's sign-in page (see create_app: /demo-login). Self-contained and
# small: the app's own tokens for paper, card, ink and accent, the stored
# theme read before first paint as _skribl_theme_boot.html does, the Home
# Screen icon and the skribl signature. The key field is 17px: under 16px
# iOS magnifies the page (WORKING-AGREEMENTS).
_SIGNIN_PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex"><title>Sign in \u00b7 Skribl</title>
<script nonce="{{ nonce }}">(function(){try{var t=null;try{t=localStorage.getItem('skribl_theme_v1');}catch(e){}if(t!=='light'&&t!=='dark'){t=(window.matchMedia&&matchMedia('(prefers-color-scheme: light)').matches)?'light':'dark';}if(t==='light'){document.documentElement.setAttribute('data-theme','light');}}catch(e){}})();</script>
<style>
:root{color-scheme:dark;--ground:#17142a;--card:#231e3b;--line:rgba(167,146,255,.12);--ink:#e7e9ea;--soft:#b7bfcc;--accent-ink:#c1b2ff;--fill:#6d4cf0;--field:#17142a;--field-line:rgba(167,146,255,.45);--tint:rgba(124,92,255,.18);--drop:0 1px 0 rgba(255,255,255,.04) inset,0 6px 18px rgba(0,0,0,.35)}
:root[data-theme=light]{color-scheme:light;--ground:#f3f0ff;--card:#fff;--line:rgba(124,92,255,.34);--ink:#1f252f;--soft:#3f4756;--accent-ink:#4c31c4;--field:#fff;--field-line:rgba(124,92,255,.55);--tint:rgba(124,92,255,.12);--drop:0 1px 2px rgba(60,40,140,.08),0 6px 18px rgba(60,40,140,.09)}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;min-height:100dvh;display:grid;place-items:center;background:var(--ground);color:var(--ink);font:16px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;padding:24px max(16px,env(safe-area-inset-right)) 24px max(16px,env(safe-area-inset-left))}
main{width:100%;max-width:360px;background:var(--card);border:1px solid var(--line);border-radius:24px;box-shadow:var(--drop);padding:28px 24px 24px;display:grid;gap:14px;text-align:center}
.icon{width:64px;height:64px;border-radius:15px;margin:0 auto}
.brand-mark{height:30px;width:auto;margin:-4px auto 0;display:block}
.brand-grad-a{stop-color:#7c5cff}.brand-grad-b{stop-color:#5b8cff}
h1{font-size:21px;font-weight:700;margin:4px 0 0;letter-spacing:-.01em;text-wrap:balance}
form{display:grid;gap:10px;text-align:left;margin:0}
label{font-size:15px;font-weight:600;color:var(--soft)}
input{font:inherit;font-size:17px;width:100%;min-height:48px;padding:10px 14px;border-radius:14px;border:1.5px solid var(--field-line);background:var(--field);color:var(--ink)}
input:focus-visible,button:focus-visible,a:focus-visible{outline:2px solid var(--accent-ink);outline-offset:2px}
.go{display:flex;align-items:center;justify-content:center;width:100%;min-height:48px;border:0;border-radius:14px;background:var(--fill);color:#fff;font:inherit;font-weight:650;text-decoration:none;cursor:pointer}
.quiet{width:100%;min-height:44px;border-radius:14px;border:1px solid var(--line);background:transparent;color:var(--accent-ink);font:inherit;font-weight:600;cursor:pointer}
.note{margin:0;padding:10px 12px;border-radius:12px;background:var(--tint);color:var(--ink);font-size:15px}
.soft{margin:0;color:var(--soft);font-size:14px}
</style></head><body><main>
<img class="icon" src="{{ icon }}" alt="" width="64" height="64">
{% with brand_sweep=65 %}{% include 'skribl/_skribl_brand_mark.html' %}{% endwith %}
{% if who %}
<h1>You\u2019re signed in as {{ who }}.</h1>
<a class="go" href="{{ pad }}">Open Skribl Pad</a>
<form method="post" action="/demo-logout"><button class="quiet" type="submit">Sign out</button></form>
{% else %}
<h1>Sign in</h1>
{% if note %}<p class="note" role="status">{{ note }}</p>{% endif %}
<form method="post" action="/demo-login">
<label for="key">Your key</label>
<input id="key" name="key" type="password" autocomplete="current-password" required autofocus>
<button class="go" type="submit">Sign in</button>
</form>
<p class="soft">Your browser can remember it for next time.</p>
{% endif %}
</main></body></html>"""


def _looks_like_production():
    # PURE DETECTION. This used to return False when
    # SKRIBL_ALLOW_EPHEMERAL_SECRET=1, which coupled two unrelated decisions:
    # the flag is a promise about the SECRET KEY ("this is single-process, an
    # ephemeral key is fine"), but folding it in here also silently reverted the
    # rate limiter to the per-process memory backend on a real multi-worker
    # deploy — N times the configured budget, with no signal. (Outside review of
    # v263, M1.) The flag is now consulted ONLY where the secret is chosen, so a
    # deployment that opts into an ephemeral secret still gets the shared rate
    # backend it needs. A genuine single-process throwaway on a laptop is not
    # detected as production here anyway, so it keeps the light memory backend.
    if os.environ.get("SKRIBL_ENV", "").strip().lower() == "production":
        return True
    if os.environ.get("FLASK_ENV", "").strip().lower() == "production":
        return True
    if any(os.environ.get(name) for name in _PLATFORM_MARKERS):
        return True
    # gunicorn and uWSGI both advertise themselves here, and both have already
    # imported this module by the time create_app() runs under them.
    software = os.environ.get("SERVER_SOFTWARE", "").lower()
    if any(name in software for name in _APP_SERVERS):
        return True
    import sys
    return any(name in sys.modules for name in ("gunicorn", "uwsgi"))


def create_app():
    app = Flask(__name__)

    # SECRET_KEY: never fall back to a shared, guessable constant. Require it
    # wherever this looks like a real deployment; in local/dev generate a strong
    # random per-process key so `flask run` still works without configuration.
    import secrets
    secret_key = os.environ.get("SECRET_KEY")
    # A PLACEHOLDER is as dangerous as an empty value, and more so, because it
    # passes the `if not secret_key` guard and boots. `.env.example` ships
    # `SECRET_KEY=change-me`; copied verbatim it is a PUBLICLY KNOWN signing
    # key, and anyone who has read this repo can forge a session cookie or a
    # CSRF token against a deployment running it. So production must reject the
    # known placeholders too, not only the empty string. (Outside review of
    # v263, H2.) Match is case-insensitive and trims quotes/space a .env leaves.
    _placeholder = (secret_key or "").strip().strip("'\"").lower() in {
        "", "change-me", "changeme", "change_me", "changemetoo",
        "your-secret-key", "your-secret-key-here", "secret", "secret-key",
        "replace-me", "todo", "xxx", "placeholder",
    }
    if _placeholder:
        # The ephemeral opt-out lives HERE, not in _looks_like_production, so it
        # affects only the secret and never the rate backend (M1).
        _opt_out = os.environ.get("SKRIBL_ALLOW_EPHEMERAL_SECRET") == "1"
        if _looks_like_production() and not _opt_out:
            raise RuntimeError(
                "SECRET_KEY must be set to a real secret in production. This "
                "process looks like a real deployment (see "
                "_looks_like_production), and either an empty value or the "
                "known placeholder from .env.example is unsafe: a shared or "
                "guessable key lets anyone forge a Flask session, a CSRF "
                "double-submit token, or the rate limiter's identity HMAC. "
                "Generate one, e.g. `python -c \"import secrets; "
                "print(secrets.token_urlsafe(32))\"`, or set "
                "SKRIBL_ALLOW_EPHEMERAL_SECRET=1 if this really is a "
                "single-process throwaway.")
        secret_key = secrets.token_urlsafe(32)
    app.config["SECRET_KEY"] = secret_key

    # RATE LIMITER: the library defaults to the in-memory backend, which is
    # per-PROCESS. Behind two gunicorn workers that is two independent limiters
    # granting twice the configured budget, and it resets on every deploy. The
    # library keeps that default because it is right for a single-process
    # unauthenticated dev run and changing it would alter existing deployments;
    # choosing for a DEPLOYMENT is the host's job, and this is the host.
    #
    # So: where this looks like production and the operator has not chosen, pick
    # the durable shared backend. An explicit SKRIBL_RATE_BACKEND always wins,
    # including an explicit "memory". (Outside review, low severity.)
    if _looks_like_production() and not os.environ.get("SKRIBL_RATE_BACKEND"):
        app.config["SKRIBL_RATE_BACKEND"] = "db"

    # NO DATABASE IN PRODUCTION IS A REFUSAL, NOT A SQLITE FILE (v321
    # preflight, PF-022). Unset, this fell back to a SQLite file -- on a host
    # whose disk is rebuilt on every deploy, so every post vanished at the next
    # push, with nothing in any log to say why. Where this looks like a real
    # deployment, an unset DATABASE_URL stops the boot; a deployment that
    # really means a local file says so with SKRIBL_ALLOW_SQLITE=1.
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        if _looks_like_production() and os.environ.get("SKRIBL_ALLOW_SQLITE") != "1":
            raise RuntimeError(
                "DATABASE_URL is not set, and this process looks like a real "
                "deployment (see _looks_like_production). Without it every "
                "post would be written to a SQLite file on this host's disk, "
                "which most hosts rebuild on every deploy. Point DATABASE_URL at "
                "the database, or set SKRIBL_ALLOW_SQLITE=1 if a local file on a "
                "disk that survives deploys is really what you want.")
        database_url = "sqlite:///skribl_demo.db"

    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    elif database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    # Free-tier Postgres drops idle connections; pre_ping checks liveness and
    # transparently reconnects instead of erroring on the first stale request.
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
    app.config["MAX_CONTENT_LENGTH"] = _env_int("MAX_CONTENT_LENGTH", 25_000_000, minimum=1024)
    # BLOOBTOOB, LIVE (the owner, Dec 16: "I want bloobtoob live"): the
    # full-screen feed's name on trial (notes v3) is its name on the site.
    # The switch and both names are social/brand.py's (PREVIEW, flows_ui);
    # this line is the whole of turning it on, and taking it away is taking
    # this line away. A Python True, set here and nowhere else: nothing on
    # the host turns it on or off.
    app.config["BLOOBTOOB_PREVIEW"] = True

    db.init_app(app)

    # The integration contract, exercised by the standalone host exactly as a
    # host application would exercise it.
    # Where Skribl mounts. Unset (the default) reproduces v131's root-level URLs
    # exactly. A host application passes its own prefix here — this is the entire
    # change required to move Skribl, because no template and no client script
    # refers to a route by literal path any more.
    url_prefix = os.environ.get("SKRIBL_URL_PREFIX") or None
    if url_prefix:
        # Blueprint static must move with it, or the assets 404 under the prefix.
        static_url_path = "/static"
    else:
        static_url_path = "/static/skribl"

    # CSRF is OPT-IN, and off by default. Standalone Skribl is unauthenticated,
    # so there is no session to protect and turning it on only breaks existing
    # API clients — which is exactly what happened when it was defaulted on:
    # every harness suite that posts without a token got a 403. A host that
    # authenticates this endpoint MUST switch it on; nobody else should.
    # verify_csrf.py boots its own instance with SKRIBL_CSRF_PROTECT=1.
    csrf = None
    if os.environ.get("SKRIBL_CSRF_PROTECT", "0") == "1":
        csrf = skribl.security.double_submit_csrf()

    # ---- a demo identity, so the gallery card has an author to show --------
    #
    # SKRIBL HAS NO USER TABLE, deliberately: a host signs people in and tells
    # Skribl who they are (docs/INTEGRATION.md). This demo has no accounts, so
    # every post it has ever taken carries `user_id = NULL` and every gallery
    # card renders with no author -- which is the honest answer for an
    # anonymous post and a useless one for looking at the feature.
    #
    # SKRIBL_DEMO_IDENTITY stands in for the host. Set it to a handle and this
    # app behaves the way skribls.net will: one signed-in user, whose id goes
    # on new posts, described by the same `set_author_resolver` hook a real
    # host uses. OFF by default -- unset, nothing here runs and the demo is
    # exactly as anonymous as it was. Posts made BEFORE it is set stay
    # anonymous, because their user_id is already NULL and this invents
    # nothing retroactively.
    #
    # The optional companions are all display: _NAME, _AVATAR, _URL, _VERIFIED.
    #
    # ONLY THE BROWSER THAT HOLDS THE KEY IS SIGNED IN (v317, security review).
    # This used to be `current_user_id = lambda: _demo_id` for EVERY request:
    # any stranger was the owner, able to delete and hide the owner's posts,
    # read and overwrite their drafts, and post under their name. CSRF never
    # protected against that -- the attacker was not borrowing a cookie, they
    # simply were the user. Now SKRIBL_DEMO_LOGIN_KEY must be set too, and a
    # browser is signed in only after posting that key from the /demo-login
    # page, which puts a mark of it in Flask's signed session cookie; the
    # page's Sign out button (a POST to /demo-logout) takes it out. The identity set without a key FAILS SAFE: the demo boots anonymous
    # and says why in the log, rather than refusing to boot a live service.
    _demo_id = (os.environ.get("SKRIBL_DEMO_IDENTITY") or "").strip()
    _demo_key = (os.environ.get("SKRIBL_DEMO_LOGIN_KEY") or "").strip()
    current_user_id = None
    _demo_author_resolver = None
    # The site's people are named "site:..." (social.PERSON_PREFIX), and a
    # drawing's author is that name: a demo identity that began the same way
    # could one day be somebody else's. Refused here, in the demo's words.
    if _demo_id.startswith(_SITE_PERSON_PREFIX):
        raise RuntimeError(
            f"SKRIBL_DEMO_IDENTITY may not start with {_SITE_PERSON_PREFIX!r}: that is how the "
            "site names its people (docs/SOCIAL-SITE.md), and a drawing's author "
            "must never be two people. Pick another handle.")
    # Said only when the demo does boot: with CSRF off it refuses just below,
    # and the log said it would run anonymous first (after v326, the server
    # review). verify_hostseams pins the refusal; verify_hostconfig the order.
    if _demo_id and len(_demo_key) < 16 and csrf is not None:
        app.logger.warning(
            "SKRIBL_DEMO_IDENTITY is set but SKRIBL_DEMO_LOGIN_KEY is %s: nobody "
            "is signed in and the demo runs anonymous. Set a key of 16+ "
            "characters, then open /demo-login and enter it to sign in as %s.",
            "missing" if not _demo_key else "shorter than 16 characters", _demo_id)
    if _demo_id:
        if csrf is None:
            # init_skribl raises on this pairing and is right to (an id from a
            # cookie with no CSRF means any page can post as the signed-in
            # user). Said here in the demo's own words, naming the demo's own
            # switch, because its message cannot know about this env var.
            raise RuntimeError(
                "SKRIBL_DEMO_IDENTITY signs a user in, so this demo needs CSRF "
                "on as well: set SKRIBL_CSRF_PROTECT=1. (Skribl refuses the "
                "pairing itself -- see init_skribl -- because a cookie identity "
                "without CSRF lets any page post as the signed-in user.)")
        if len(_demo_key) >= 16:
            import hmac
            from flask import abort, redirect, request, session
            # The session cookie now carries a sign-in: never sent by another
            # site's request, and HTTPS-only unless a local run opts out.
            # (Assigned, not setdefault: Flask's own defaults are already in
            # the config, so a setdefault silently did nothing -- the
            # harness's cookie check caught it.)
            app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
            app.config["SESSION_COOKIE_SECURE"] = (
                (os.environ.get("SKRIBL_DEMO_INSECURE_COOKIE") or "").strip() != "1")

            from skribl.ratelimit import _client_ip, _rate_limited
            # What the cookie holds is a MAC of the handle AND the key, not the
            # handle (third review). A bare handle outlived the key: rotating a
            # leaked SKRIBL_DEMO_LOGIN_KEY signed nobody out, because every
            # cookie it had ever issued still said the same name. Now a new key
            # is a new value, and every sign-in made with the old one is void.
            # (Replaying a cookie copied before signing out still works until
            # the key or SECRET_KEY changes: Flask's session lives in the
            # cookie, so there is no server-side record to strike it from.)
            _demo_mark = hmac.new(
                app.config["SECRET_KEY"].encode(),
                ("skribl-demo|" + _demo_id + "|" + _demo_key).encode(),
                "sha256").hexdigest()

            # A KEY IN THE ADDRESS SIGNS NOBODY IN, AND SIGNING OUT IS A
            # BUTTON (the PRE-331 review's 5 and 14; the owner, Nov 3: "all
            # yes"). The key travelled as /demo-login?key=..., so it sat in
            # history, proxy logs and referrers; and /demo-logout was a link,
            # so another site could sign the owner out with one image tag.
            # Now /demo-login is a small page whose form POSTs the key (the
            # browser can remember it, as any password), and signing out is
            # that page's button, POSTed: the session cookie is SameSite=Lax,
            # so another site's form arrives without it and signs nobody out.
            # The page says a sign-in exists, which the old 404 did not; the
            # key (16+ characters, the attempts budget on every try) is what
            # keeps it, as it always was.
            import secrets
            from flask import g, render_template_string, url_for
            _demo_shown = (os.environ.get("SKRIBL_DEMO_IDENTITY_NAME") or "").strip() or _demo_id

            def _signin_page(status=200, note=None):
                # The app-wide CSP reads g.csp_nonce as the response leaves
                # (skribl.security), so the theme script carries this one.
                g.csp_nonce = secrets.token_urlsafe(16)
                resp = app.response_class(render_template_string(
                    _SIGNIN_PAGE, who=_demo_shown if current_user_id() else None, note=note,
                    nonce=g.csp_nonce, pad=url_for("skribl.skribl_editor"),
                    icon=url_for("skribl.static", filename="apple-touch-icon.png")),
                    status=status, mimetype="text/html")
                resp.headers["Cache-Control"] = "no-store"
                return resp

            @app.route("/demo-login", methods=["GET", "POST"])
            def demo_login():
                if request.method == "GET":
                    # An old bookmark with ?key= in it lands here and is shown
                    # the form: the address is never read.
                    return _signin_page(note="You\u2019re signed out." if request.args.get("out") == "1" else None)
                # Guesses spend the attempts budget every write spends, so the
                # key cannot be tried at request speed.
                if _rate_limited(_client_ip(), "attempts"):
                    return _signin_page(429, "Lots of tries from this connection. Wait a little, then try again.")
                given = request.form.get("key", "")
                # Constant-time, so a wrong key says nothing about the right one.
                if not hmac.compare_digest(given.encode(), _demo_key.encode()):
                    return _signin_page(403, "That key didn\u2019t match. Try again?")
                session["skribl_demo"] = _demo_mark
                session.permanent = True
                return redirect(url_for("skribl.skribl_editor"), 303)

            @app.route("/demo-logout", methods=["GET", "POST"])
            def demo_logout():
                if request.method == "POST":
                    session.pop("skribl_demo", None)
                    return redirect("/demo-login?out=1", 303)
                # A link signs nobody out; it shows the page with the button.
                return redirect("/demo-login", 303)

            def current_user_id():
                mark = session.get("skribl_demo")
                if isinstance(mark, str) and hmac.compare_digest(mark, _demo_mark):
                    return _demo_id
                return None

        _demo_author = {"username": _demo_id}
        _name = (os.environ.get("SKRIBL_DEMO_IDENTITY_NAME") or "").strip()
        _avatar = (os.environ.get("SKRIBL_DEMO_IDENTITY_AVATAR") or "").strip()
        _url = (os.environ.get("SKRIBL_DEMO_IDENTITY_URL") or "").strip()
        if _name:
            _demo_author["display_name"] = _name
        if _avatar:
            _demo_author["avatar_url"] = _avatar
        if _url:
            _demo_author["url"] = _url
        if (os.environ.get("SKRIBL_DEMO_IDENTITY_VERIFIED") or "").strip().lower() \
                in ("1", "true", "yes"):
            _demo_author["verified"] = True

        def _resolve_author(user_id, _who=_demo_id, _d=_demo_author):
            """The one identity this demo knows. Anybody else stays a bare id.

            A resolver that described EVERY user_id with this one name would be
            a lie the moment a second author existed, and `author_dict` puts
            the real id back over anything returned here -- so the mismatch
            would be visible in the response and confusing rather than wrong.
            One id, one answer.
            """
            return dict(_d) if user_id == _who else None

        # Installed below, after the site, which names its own people first.
        _demo_author_resolver = _resolve_author

    # ---- ONE SKRIBL, SHARED: the site's people post as themselves ----------
    #
    # docs/SOCIAL-SITE.md, phase 1, piece 2. While somebody is signed in to the
    # site, the Pad and Flip post as them (Skribl's current user is
    # their public id, "site:..."); while nobody is, the demo's own stand-in
    # identity is asked, as before, so the owner's /demo-login still works.
    # Only where CSRF is on: the site's sign-in is a cookie, and Skribl rightly
    # refuses a cookie identity without CSRF (init_skribl raises on it).
    # Where it is off (the harness's shared server, and the live demo until
    # the owner sets SKRIBL_CSRF_PROTECT=1 on Render: read off the live
    # /gallery on Nov 10, its data-skribl-csrf empty) the site's people still
    # sign in, and the Pad posts as nobody, as it always has there.
    _site_on = os.environ.get("SKRIBL_SOCIAL", "1").strip() != "0"
    if _site_on and csrf is not None:
        _demo_who = current_user_id

        def current_user_id():
            if app.extensions.get("social") is not None:
                import social
                who = social.current_user_id()
                if who:
                    return who
            return _demo_who() if _demo_who is not None else None
    elif _site_on:
        # Said where it matters: a deployment (the live demo runs with CSRF
        # off today), where the owner reads the log; quietly elsewhere (the
        # harness's shared server runs with it off on purpose).
        (app.logger.warning if _looks_like_production() else app.logger.info)(
            "the site signs people in, but SKRIBL_CSRF_PROTECT is off, so Skribl "
            "is not told who they are: the Pad and Flip post as nobody until it is 1.")

    # Media backend. 'database' (what this site runs) is each song once, in a
    # table of its own, and everything else in its drawing (the owner's "Yes",
    # Jan 1; storage.DatabaseStore). 'inline' is v131: base64 data URLs stay
    # inside payload_json. 'local' externalises them to content-addressed files
    # served by the blueprint. An S3 deployment subclasses MediaStore and passes it in.
    #
    # SONGS ARE PUT THERE ONCE SKRIBL_SONGS_ONCE IS 1. Until then what is in the
    # table is read, carried along and let go, and a new song stays in its
    # drawing: so the version before that is one this can go back to, and nobody's
    # song is lost by it (FUTURE.md 6bq).
    media_store = None
    _backend = os.environ.get("SKRIBL_MEDIA_BACKEND", "database")
    if _backend == "database":
        from flask import url_for
        media_store = skribl.storage.DatabaseStore(
            lambda key: url_for("skribl.media", key=key),
            takes=("audio/",) if os.environ.get("SKRIBL_SONGS_ONCE", "0") == "1" else ())
    elif _backend == "local":
        from flask import url_for
        media_store = skribl.storage.LocalDiskStore(
            os.environ.get("SKRIBL_MEDIA_ROOT",
                           os.path.join(app.instance_path, "media")),
            lambda key: url_for("skribl.media", key=key))
    elif _backend == "s3":
        # Objects are served through /media/<key> so the visibility check on
        # that route still applies — see the note above S3Store. Credentials
        # come from the environment and are never logged.
        from flask import url_for
        media_store = skribl.storage.S3Store(
            os.environ.get("SKRIBL_S3_BUCKET"),
            lambda key: url_for("skribl.media", key=key),
            region=os.environ.get("SKRIBL_S3_REGION", "us-east-1"),
            endpoint=os.environ.get("SKRIBL_S3_ENDPOINT"),
            access_key=os.environ.get("AWS_ACCESS_KEY_ID"),
            secret_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
            session_token=os.environ.get("AWS_SESSION_TOKEN"),
            prefix=os.environ.get("SKRIBL_S3_PREFIX", ""))
    elif _backend != "inline":
        # An unrecognised backend used to leave media_store None, which is the
        # 'inline' path — so `SKRIBL_MEDIA_BACKEND=S3` or a typo silently stored
        # every blob back in the database instead of the bucket the operator
        # asked for, discovered only when payload_json started ballooning.
        # Fail fast on an unknown value. (Outside review of v263, M3.)
        raise RuntimeError(
            f"Unknown SKRIBL_MEDIA_BACKEND {_backend!r}; expected one of "
            f"'database', 'inline', 'local', 's3'.")

    skribl.init_skribl(app, session=lambda: db.session,
                       url_prefix=url_prefix, static_url_path=static_url_path,
                       csrf=csrf, media_store=media_store,
                       # None unless SKRIBL_DEMO_IDENTITY named somebody; see
                       # the block above. A host passes its real one here.
                       current_user_id=current_user_id,
                       # Shared-cache opt-in for /media and the share card.
                       # OFF unless the deployment declares it: visibility is
                       # revocable, and `public` cache headers outlive a
                       # revocation. See docs/INTEGRATION.md.
                       public_media_cache=os.environ.get(
                           "SKRIBL_PUBLIC_MEDIA_CACHE", "").strip().lower()
                           in ("1", "true", "yes"),
                       # Where "Back to ..." goes once a drawing has posted.
                       # Unset here, as a standalone site has no home but
                       # itself; a host names its own (docs/INTEGRATION.md).
                       home_url=os.environ.get("SKRIBL_HOME_URL") or None,
                       home_label=os.environ.get("SKRIBL_HOME_LABEL") or None,
                       # The top is the site's Home (_mount_social), so
                       # Skribl is mounted without its own, as any host with a
                       # homepage mounts it. With the site left out on purpose
                       # this is Skribl standing alone, and the Pad is its
                       # homepage; and in a folder of its own Skribl keeps the
                       # top of that folder, which is nobody else's.
                       index_route=bool(url_prefix) or not _site_on)

    # The site, beside Skribl in this same app (see _mount_social below).
    _mount_social(app)
    if _site_on and "social" not in app.blueprints:
        _top_without_the_site(app)
    _health(app)

    # WHO DREW IT: the site names its own people (name and handle), the demo
    # its one stand-in identity; anybody else stays a bare id, as Skribl's
    # own default answers. First answer wins; each answers only for its own.
    _resolvers = []
    if app.extensions.get("social") is not None:
        import social
        _resolvers.append(social.describe_author)
    if _demo_author_resolver is not None:
        _resolvers.append(_demo_author_resolver)
    if _resolvers:
        def _resolve_any_author(user_id, _fns=tuple(_resolvers)):
            for fn in _fns:
                got = fn(user_id)
                if got:
                    return got
            return None
        skribl.models.set_author_resolver(_resolve_any_author, app)

    # WHOSE NAME IS ON IT: a drawing with words on its back, opened by its own
    # link, has its maker's name in its corner as its post has (signature.py).
    if app.extensions.get("social") is not None:
        import social
        skribl.models.set_signature_resolver(social.signed_link, app)

    # WHO SEES WHOM: a block on the site (both ways, quietly), and a person an
    # admin took down, reach Skribl's own pages too, through the two seams
    # docs/INTEGRATION.md gives a host for a block list: the listings
    # (Skribl's own /gallery, and More from's drawings; the site's Gallery reads
    # its people's through shared_skribls by its own rules since Nov 14) leave out the
    # people the site hides from the viewer, and a drawing's link page, card,
    # picture and payload are not theirs (visible_to). Anybody else is
    # decided as before: the policy says nothing (None) and Skribl's rules stand.
    # A MUTE on the site (C, quiet everywhere) leaves the people this viewer
    # muted out of a listing of everybody's (Skribl's own /gallery; the site's
    # first visit too while it held Skribl's section, until Nov 14), never out of one person's own (their page's Gallery, More
    # from): Skribl tells the filter which, by `author` (docs/INTEGRATION.md,
    # "The feed does not call your policy"). The policy never hears of mutes:
    # a mute hides no page.
    if app.extensions.get("social") is not None:
        import social
        from skribl.models import SkriblPost

        def _hide_blocked(query, viewer_id, author=None):
            hidden = social.hidden_authors(viewer_id)
            if author is None:
                hidden = hidden | social.muted_authors(viewer_id)
            return query.filter(SkriblPost.user_id.notin_(sorted(hidden))) if hidden else query

        def _deny_blocked(post, viewer_id):
            if post.user_id in social.hidden_authors(viewer_id):
                return False
            # A DRAWN LETTER (social/letters.py): its two read it, nobody
            # else; nobody across a block. Held, so no author changes it
            # through Skribl's own routes, and the listings never show it
            # (the built-in feed and this filter list public drawings).
            return social.letter_readable(post, viewer_id)

        skribl.models.set_feed_filter(_hide_blocked, app)
        skribl.models.set_visibility_policy(_deny_blocked, app)
        skribl.models.set_visibility_values((social.LETTER,), app, held=(social.LETTER,))

    # So a single db.create_all() covers Skribl's tables too. Optional — see
    # skribl.models.attach_to_metadata; an Alembic host would migrate
    # SkriblBase.metadata separately instead.
    skribl.models.attach_to_metadata(db.metadata)

    # Standalone only: Skribl is the entire site here, so an unrouted 404 is
    # still Skribl's and must carry the restrictive default. A host application
    # owns its own 404s and must not call this.
    skribl.security.install_standalone_security(app)

    # TRANSACTION OWNERSHIP (docs/INTEGRATION.md): this app — the HOST — owns
    # the per-request transaction. Skribl's routes flush and use savepoints but
    # never commit or roll back the shared session; the db-backed rate limiter
    # runs on its own sessions entirely. So the commit that makes a POST's rows
    # durable happens HERE, once, per request:
    #
    #   * after_request, not teardown_request: teardown runs after the response
    #     has left, so a commit failure there could not change the status the
    #     client already received. Here it raises before the response is sent
    #     and the client gets the 500 it deserves.
    #   * skipped for 5xx: the request already failed; its pending rows must
    #     die, and the teardown rollback below is what kills them.
    #   * the teardown rollback is a no-op after a successful commit and the
    #     safety net after everything else — including exceptions that never
    #     reached after_request at all.
    @app.after_request
    def _commit_request_transaction(response):
        if response.status_code < 500:
            db.session.commit()
        return response

    @app.teardown_request
    def _rollback_request_transaction(exc):
        db.session.rollback()

    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        print("Initialized database.")

    return app


# ---- THE SITE, AT THE TOP ----------------------------------------------------
#
# docs/SOCIAL-SITE.md: the Skribl social site is its own package, social/, a
# host of Skribl through the same public seams any host uses. It is at the top
# of the address (the owner, Dec 21: "One house at blooby.app"); from Nov 10
# to then its pages were at /social/..., and each of those still lands on its
# page (social/addresses.py). It
# SHARES this app's Skribl -- one Skribl, one database -- so a drawing made in
# the Pad is a skribl on the site. Hence init_social(app) on this app, after
# init_skribl, and not a second app beside it the way the stand-in below is.
# Phase 1, piece 1 is its frame: Home, Explore, and Make's sheet into the Pad
# and Flip. Piece 2 is sign-in: invite-only, with passkeys, in tables of the
# site's own (social_..., on a migration chain of its own, which
# gunicorn.conf.py runs at each start; `flask init-db` makes them too, beside
# Skribl's). It is handed this app's database session, as Skribl is.
#
# A site that fails to start is logged and left out, as the stand-in is: the
# demo never depends on it. init_social asks everything that can fail before
# it registers anything, so a site left out leaves the app as it was.
# SKRIBL_SOCIAL=0 leaves it out on purpose.
#: social.PERSON_PREFIX, said here too because the demo checks its own
#: identity against it whether or not the site starts (verify_socialauth
#: holds the two equal).
_SITE_PERSON_PREFIX = "site:"


def _mount_social(app):
    if os.environ.get("SKRIBL_SOCIAL", "1").strip() == "0":
        return
    try:
        import social
        social.init_social(app, session=lambda: db.session)
        # So `flask init-db` (and the harness's fresh databases) make the
        # site's tables beside Skribl's; a deploy migrates them instead.
        social.attach_to_metadata(db.metadata)
    except Exception:
        app.logger.exception("the site did not start; the demo runs without it")
        return
    _site_brand(app)
    _site_cards(app)
    _site_gallery(app)
    _site_post_target(app)
    _site_studio(app)
    _site_moved(app)
    _site_favicon(app)
    _site_lock(app)


def _health(app):
    """THE DEPLOY'S HEALTH CHECK, AT /healthz (the owner's "All yes", Nov 29,
    to an outside review). Without it, a deploy whose site tables did not
    come up to date (gunicorn.conf.py's on_starting logs that and serves on)
    took the traffic, and the site's sign-in rested.

    RENDER ASKS TWO THINGS WITH ONE PATH. Its Health Check Path, set to
    /healthz, sends a new deploy traffic only once this answers 200, and keeps
    the deploy before it serving meanwhile (15 minutes, then the new one is
    called failed). And of an instance already serving, a 503 for 15 seconds
    takes its traffic away, and for 60 restarts it: with one instance, the
    whole demo. So 503 is kept for what a deploy can get wrong, and what
    stays true while it runs: the site meant to start and not started, its
    tables missing, or behind this code (social.ready, which says why behind
    and nothing else fails). Meant: SKRIBL_SOCIAL is not 0 and the package
    has the site (social/alembic.ini), the two things gunicorn.conf.py asks
    before it migrates.

    A DATABASE THAT DOES NOT ANSWER IS 200, SAYING SO. The start command's
    own `alembic upgrade head` reaches the database before gunicorn starts,
    so a deploy that cannot reach it never answers here at all; once serving,
    a database that stops answering (a restart, maintenance) would have the
    whole demo pulled and restarted over and over, where today the Pad and
    Flip draw on and only posting waits. Anybody may ask, signed in or not;
    nothing is cached, nothing is written, and the answer names no address,
    table data or secret."""
    import sqlalchemy as sa

    meant = (os.environ.get("SKRIBL_SOCIAL", "1").strip() != "0"
             and os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "social", "alembic.ini")))

    def answer(status, text):
        resp = app.response_class(text, status=status, mimetype="text/plain")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/healthz", methods=["GET"])
    def healthz():
        try:
            db.session.execute(sa.text("select 1"))
        except Exception:    # noqa: BLE001 -- whatever the database said, it did not answer
            db.session.rollback()
            return answer(200, "ok, though the database did not answer: the editors draw on, "
                               "and posting waits for it\n")
        why = None
        if meant:
            if app.extensions.get("social") is None:
                why = "the site did not start"
            else:
                import social
                _, why = social.ready()
        return answer(200, "ok\n") if why is None else answer(503, f"not ready: {why}\n")


def _site_homes():
    """The addresses SKRIBL_SOCIAL_HOME_HOSTS names (comma-separated, no
    scheme; a port only where the address has one), as a request's host is
    compared with them: any case, no trailing dot."""
    raw = os.environ.get("SKRIBL_SOCIAL_HOME_HOSTS", "")
    return {h.strip().lower().rstrip(".") for h in raw.split(",") if h.strip()}


def _at_home(host, homes):
    """Whether a request's host (its Host header, a port or none) is one of
    `homes`, with its port or without."""
    host = host.lower()
    bare = host.rsplit(":", 1)[0] if host.count(":") == 1 else host
    return host.rstrip(".") in homes or bare.rstrip(".") in homes


def _top_without_the_site(app):
    """THE TOP WHEN THE SITE DID NOT START: on to the Pad, so an address
    somebody types still opens something. (With the site it is Blooby's Home,
    the site's own page; with the site left out on purpose, SKRIBL_SOCIAL=0,
    it is the Pad itself.) Never kept by a browser: the next start may have
    the site."""
    from flask import redirect, url_for

    @app.get("/")
    def top():
        resp = redirect(url_for("skribl.skribl_editor"), 302)
        resp.headers["Cache-Control"] = "no-store"
        return resp


#: The site's hello, in the site's own files (social/static), drawn through
#: the real Flip editor by harness/tools/make_hello.py --site.
SITE_HELLO = "brand/blooby-hello.json"
#: The key a browser remembers the site's hello as seen by: its own, so
#: somebody who met Skribl's hello on the demo still meets the site's once.
SITE_HELLO_KEY = "blooby.hello.v1"


def _site_brand(app):
    """THE SITE'S NAME ON SKRIBL'S EDITORS AT ITS OWN DOMAIN (the owner's yes,
    Nov 12: "On blooby.app, Draw and Flip say 'blooby.' too, at the top and in
    the first-open hello where the blush dot drops, splats and becomes the
    period. The Skribl demo, and skribls.net if they take Pad and Flip, keep
    'skribl'."; since Nov 15 the blush falls and pops back as skribl's i-dot
    does, as on the Blooby app's splash: make_hello.py). Through the seam Skribl gives any host for this
    (skribl.set_brand_resolver, docs/INTEGRATION.md): at an address
    SKRIBL_SOCIAL_HOME_HOSTS names, the Pad and Flip wear the site's wordmark
    (social/_blooby_mark.html) in place of skribl's, named Blooby, and their
    first open says the site's hello, remembered by its own key. Every other
    address, the demo's own name among them, gets nothing, which is Skribl as
    it is. No setting of its own: the site's own addresses.
    Only once the site has started, as the lines that call it say."""
    homes = _site_homes()
    if not homes:
        return
    import hashlib

    from flask import request, url_for
    folder = app.blueprints["social"].static_folder
    seen = {}

    def busted(filename):
        # Busted by its content, as the site's own files are (social_asset),
        # so a new drawing or icon is never an old one from a cache. None
        # when the file is not there.
        path = os.path.join(folder, filename)
        try:
            st = os.stat(path)
        except OSError:
            return None
        key = (st.st_mtime_ns, st.st_size)
        if seen.get(filename, (None,))[0] != key:
            with open(path, "rb") as fh:
                seen[filename] = (key, hashlib.sha256(fh.read()).hexdigest()[:8])
        return url_for("social.static", filename=filename, v=seen[filename][1])

    def hello_url():
        # None when the file is not there: the mark alone, and Skribl's hello.
        return busted(SITE_HELLO)

    def door():
        # THE WAY TO BLOOBY FROM SKRIBL'S OWN ICON (the owner's yes to the Pad
        # mock's A, Dec 13: "a Blooby row, since an icon's first screen has no
        # ‹ to go back with"): Home, signed in; signed out, signing in, and
        # back to the page it was asked from. Blooby's own icon, small.
        from social.brand import current as brand_now
        from social.security import current_person
        icon = busted("blooby-icon-192.png")
        if not icon:
            return None
        app_name = brand_now().app_name
        if current_person() is not None:
            return {"href": url_for("social.home"), "label": app_name,
                    "sub": "Home, your page and friends", "icon": icon}
        return {"href": url_for("social.signin", next=request.path), "label": f"Sign in to {app_name}",
                "sub": "For your Studio, and to post there", "icon": icon}

    def drawing_home():
        # A DRAWING'S LINK LEADS BACK TO ITS POST (the owner's "All yes" to the
        # link mock, Dec 9): on Skribl's player page, its drawing's place on
        # the site for this viewer (social.posts.drawing_home), else Home.
        if not (request.endpoint or "").endswith(".skribl_player"):
            return None
        from social.posts import drawing_home as where
        from social.security import current_person
        return where((request.view_args or {}).get("public_id"), current_person())

    def brand():
        if not _at_home(request.host, homes):
            return None
        # THE PRODUCT'S NAME, from the site's one source (social/brand.py, the
        # owner's naming brief, Dec 16): what Skribl's pages say for the site
        # here, "<name> Pad" at their top and in their tab among it.
        from social.brand import current as brand_now
        app_name = brand_now().app_name
        # SKRIBL'S PAGES USE BLOOBY'S PLACES HERE (the cohesion review's
        # second decision, the owner's "All yes" to its mock, Dec 9): the Pad's
        # and Flip's own pages lead with a way back where Make's close is, the
        # ☰'s Library is your page and its Public gallery Blooby's Gallery, and
        # Skribl's Library and Gallery send people to them (skribl/brand.py).
        # AND IN SKRIBL'S OWN ICON TOO (the owner's yes to the Pad mock's A,
        # Dec 13: "Blooby's Pad, the same everywhere"): `own_app`, and in its
        # ☰ the door to Blooby.
        out = {"mark_template": "social/_blooby_mark.html", "label": app_name, "back": True,
               "own_app": True,
               # ONE STUDIO (the owner's "Yes", Dec 13): Skribl's Library, its
               # /library, is the Studio here; signed out, the Studio asks them
               # to sign in and comes back.
               "library": {"href": url_for("social.studio"), "label": "Studio",
                           "name": "Your Studio"},
               "gallery": {"href": url_for("social.explore"), "label": "Gallery",
                           "sub": f"Everyone\u2019s art on {app_name}"},
               # A DRAWING'S LINK HERE SHOWS THE WAY TO BLOOBY (the fifth
               # decision): Skribl's own way home, "‹ Blooby", to the drawing's
               # post (Home for one in no post), and "Make your own" opening
               # Make on Home (compose.js, ?make=open).
               "home": {"href": drawing_home() or url_for("social.home"), "label": app_name},
               "make": {"href": url_for("social.home", make="open"), "label": "Make your own"},
               # HOW IT WORKS, BOTH WAYS (item 16 of "totally integrated", the
               # owner's yes, Dec 13): the Pad's and Flip's own How it works
               # ("How the Pad works", "How Flip works") end with a line to
               # Blooby's, and Blooby's ends with a line to them (how.html).
               "how": {"href": url_for("social.how"), "label": f"How {app_name} works"}}
        url = hello_url()
        if url:
            out.update(hello=url, hello_key=SITE_HELLO_KEY)
        way = door()
        if way:
            out["door"] = way
        # BLOOBY'S ICON ONLY (the owner's yes, Dec 13, item 14 of "totally
        # integrated", and "I'd pick adding Blooby" for the Pad's own Add to
        # Home Screen): an icon added from the Pad or Flip here is Blooby's,
        # the Home Screen's Gw2 (the owner's "Yes", Dec 15), as from his pages.
        icon = busted("blooby-home-180.png")
        if icon:
            out["app"] = {"manifest": url_for("social.manifest"), "name": app_name, "icon": icon}
        # A CREDIT AT THE END (I28: the owner's "Yes to all", Dec 18, to its
        # mock's B): a GIF or a video from the Pad or Flip here ends with
        # Blooby's icon and "drawn on Blooby · @ana" under the drawing, so a
        # drawing shared somewhere else leads back; signed out, "drawn on
        # Blooby" alone. The Export sheet's Ending turns it off.
        mark = busted("blooby-icon-192.png")
        if mark:
            from social.security import current_person
            me = current_person()
            out["credit"] = {"label": app_name, "icon": mark, **({"who": "@" + me.handle, "name": (me.display_name or "").strip()[:40].strip() or None} if me is not None else {})}
        return out

    skribl.set_brand_resolver(brand, app=app)


def _site_cards(app):
    """EVERY CARD OPENS ITS POST (the owner's "I thought on card?", Nov 13):
    on the site's own pages (the first visit's newest until Nov 14, when it
    became the Gallery's six; a profile's Skribls until the map's step 4
    made it the site's own tabs: no page of the site holds Skribl's section
    now, and this answers for any that does again), a card of
    Skribl's Gallery opens the drawing's page on the site,
    /b/<id>, which goes on to the post where the drawing is a post's
    (social/posts.py, bloob_page). Through the seam Skribl gives any host for
    this (skribl.set_card_url, docs/INTEGRATION.md "Where a Gallery card
    opens"), asked per request: Skribl's own pages (/gallery) get nothing,
    which is Skribl's own Gallery as it was. Only once the site has started,
    with its pages, as _site_brand."""
    if "social.bloob_page" not in app.view_functions:
        return
    from flask import request, url_for

    def where():
        if request.blueprint != "social":
            return None
        return url_for("social.bloob_page", skribl_id="__ID__")

    skribl.set_card_url(where, app=app)


def _site_gallery(app):
    """SKRIBL'S GALLERY HOLDS THE SITE'S (the map, part three, decision 9:
    the owner's "all yes, go", Dec 8, and "yes to all" to its mock, round
    nine, that evening; docs/SOCIAL-SITE.md section 86). At an address
    SKRIBL_SOCIAL_HOME_HOSTS names, Skribl's listing of many people's
    drawings (its own Gallery at /gallery, the Gallery's search, its feed)
    holds what the site's Gallery holds (social.gallery.gallery_skribls):
    its art, and the drawings waiting to be made art; never a drawing in a
    post with words, a face's, a comment's or a letter's, never anybody
    taken down; the viewer's blocks and mutes are the feed filter's, as
    ever. Through the seam Skribl gives any host for this
    (skribl.set_gallery_source, docs/INTEGRATION.md "What your Gallery
    holds"), asked per request: every other address, the demo's own name
    among them, gets nothing, which is Skribl's own Gallery as it is
    (decision 10). Only once the site has started, as _site_brand."""
    homes = _site_homes()
    if not homes:
        return
    from flask import request
    from skribl.models import SkriblPost
    from social.gallery import gallery_skribls

    def holds(viewer_id):
        if not _at_home(request.host, homes):
            return None
        return SkriblPost.public_id.in_(gallery_skribls())

    skribl.set_gallery_source(holds, app=app)


def _site_post_target(app):
    """SKRIBL'S OWN APP AT BLOOBY.APP POSTS ON THE SITE (the map, part three,
    decision 8: the owner's "all yes, go", Dec 8, and "I'll say yes to all"
    to its mock, round nine; docs/SOCIAL-SITE.md section 86). At an address
    SKRIBL_SOCIAL_HOME_HOSTS names, the Pad and Flip on their own pages (the
    app Skribl's own Home Screen icon opens) post on the site: signed out,
    the Post sheet asks the person to sign in, the drawing kept; signed in,
    it offers Make's two ways, Post as art and Add to a post
    (social.compose.skribl_post_target). Through the seam Skribl gives any
    host for this (skribl.set_post_target, docs/INTEGRATION.md "Posting from
    Skribl's own pages"), asked per request: every other address, the demo's
    own name among them, gets nothing, which is Skribl's own Post as it is
    (decision 10). Only once the site has started, as _site_brand."""
    homes = _site_homes()
    if not homes:
        return
    from flask import request
    from social.compose import skribl_post_target

    def target():
        if not _at_home(request.host, homes):
            return None
        return skribl_post_target(request.path)

    skribl.set_post_target(target, app=app)

    # ...AND WHERE THEY SAY THAT SOMETHING WENT WRONG (social/problems.py):
    # the sheet in the Pad and Flip sends to the site, at the site's address.
    from flask import url_for
    skribl.set_problem_url(lambda: url_for("social.problems") if _at_home(request.host, homes) else None, app=app)


def _site_studio(app):
    """THE PAD'S WAY INTO THE STUDIO (the owner's "Yes", Dec 12: "The Pad's
    way in: the Library tile becomes Studio", then "Yes to you": in Safari at
    blooby.app too). At an address SKRIBL_SOCIAL_HOME_HOSTS names, signed in,
    the Pad's and Flip's ☰ has Studio where its Library was, in Skribl's own
    app as in a browser (skribl.set_studio, docs/INTEGRATION.md "Your Studio
    on Skribl's menu"): the person's Studio (social/studio.py). Signed out
    there, and at every other address (the demo's own name among them), the
    tile is as it was. Only once the site has started, as _site_post_target.

    ONE STUDIO, SIGNED OUT TOO (the owner's "Yes", Dec 13: the Library and the
    Studio become one place): signed out at the site's address the tile is
    the Studio as well, and the Studio asks them to sign in and comes back."""
    homes = _site_homes()
    if not homes:
        return
    from flask import request, url_for

    def studio():
        if not _at_home(request.host, homes):
            return None
        return {"href": url_for("social.studio")}

    skribl.set_studio(studio, app=app)


def _site_moved(app):
    """THE DEMO'S ADDRESS POINTS TO BLOOBY.APP (the owner's yes, Dec 13, to the
    Pad mock's table: "In a browser, its pages (the Pad, the Library, the
    Gallery) open the same place at blooby.app"; "Old drawing links keep
    working"). At an address SKRIBL_SOCIAL_MOVED_HOSTS names (comma-separated,
    as SKRIBL_SOCIAL_HOME_HOSTS: the demo's own onrender name, once the site's
    home is blooby.app), Skribl's own pages send a browser on to the same page
    at the first address SKRIBL_SOCIAL_HOME_HOSTS names (skribl.set_moved,
    docs/INTEGRATION.md "Where Skribl moved"); a drawing's link there keeps
    playing, the API answers, and Skribl's own app, the old icon, stays where
    it is. Nothing set, nothing moves. Only once the site has started, as the
    site's other seams.

    THE TOP GOES ON TOO, as it did while it was Skribl's: it is the site's
    Home since Dec 21, which Skribl's own rule no longer reaches, so it is
    said here (in Skribl's own app, on to its Pad: no icon opens the top, and
    that app has no way back from another address). NOT FOR SOMEBODY SIGNED IN
    THERE: a passkey belongs to the address it was made at, so for them the
    other one is a Home they are signed out of, and may have no key to; theirs
    stays Home, as it was at /social/ (the cold review, Dec 21)."""
    order = [h.strip().lower().rstrip(".") for h in os.environ.get("SKRIBL_SOCIAL_HOME_HOSTS", "").split(",")
             if h.strip()]
    moved = {h.strip().lower().rstrip(".") for h in os.environ.get("SKRIBL_SOCIAL_MOVED_HOSTS", "").split(",")
             if h.strip()}
    if not order or not moved:
        return
    home = order[0]
    from flask import redirect, request, url_for
    from skribl.brand import in_own_app
    from social.security import current_person

    @app.before_request
    def _the_top_goes_on():
        if request.path != "/" or request.method not in ("GET", "HEAD"):
            return None
        there = where()
        if there is None:
            return None
        asked = request.full_path[1:].rstrip("?")
        if in_own_app():
            return redirect(url_for("skribl.skribl_editor") + asked, 302)
        if current_person() is not None:
            return None
        return redirect(there["href"] + "/" + asked, 302)

    def where():
        if not _at_home(request.host, moved):
            return None
        host = home
        # A port only where the site's address has none and this request one
        # (a test's own server; Render's addresses have none).
        if ":" not in home and request.host.count(":") == 1:
            host += ":" + request.host.rsplit(":", 1)[1]
        # THE OLD ICON'S NOTE (part B, the owner's yes, Dec 13): its drawings
        # are brought into the Studio there, and the note says why to go.
        return {"href": f"{request.scheme}://{host}", "name": home, "bring": url_for("social.studio"),
                "line": "Draw there and everything you make waits in your Studio, just you, until you "
                        "release it."}

    skribl.set_moved(where, app=app)


def _site_favicon(app):
    """BLOOBY AT /favicon.ico (with the owner's "Keep blooby.app in Google
    as 'coming soon'", Dec 18): the waving Blooby every page of the site's
    names as its icon (base.html, locked.html), where some apps and crawlers
    look for a site's icon without reading a page, at the addresses
    SKRIBL_SOCIAL_HOME_HOSTS names. Every other address answers as it did (a
    missing page): Skribl's own pages name their own icon. Anybody may ask,
    the site locked or not (social/lock.py, OPEN): it is everybody's file."""
    homes = _site_homes()
    if not homes:
        return
    from flask import abort, request, send_from_directory
    folder = app.blueprints["social"].static_folder

    @app.route("/favicon.ico", methods=["GET"])
    def favicon():
        if not _at_home(request.host, homes):
            abort(404)
        return send_from_directory(folder, "blooby-icon-192.png", mimetype="image/png", max_age=86400)


def _lock_on():
    """THE LOCK'S SWITCH (the owner's "All yes", Dec 18, to the lock mock's
    fourth pick: "by itself once it's deployed, with nothing for you to set
    on Render. Opening the site again later is one setting on Render or one
    merge"): on wherever the site has an address of its own
    (SKRIBL_SOCIAL_HOME_HOSTS, blooby.app on Render), unless BLOOBY_LOCK is
    0, the one setting that opens it; BLOOBY_LOCK=1 locks it at every
    address, a home of its own or none."""
    flag = os.environ.get("BLOOBY_LOCK", "").strip()
    if flag == "0":
        return False
    return flag == "1" or bool(_site_homes())


def _kept_private(said):
    """A Cache-Control no shared cache may keep (_site_lock): as it was where
    it says private or no-store already; else private, without public and
    s-maxage, its own max-age kept (a browser may keep its own copy as long),
    and no-cache where nothing else is left."""
    parts = [p.strip() for p in (said or "").split(",") if p.strip()]
    if any(p.lower() in ("private", "no-store") for p in parts):
        return ", ".join(parts)
    kept = [p for p in parts if p.lower() != "public" and not p.lower().startswith("s-maxage")]
    return ", ".join(["private"] + (kept or ["no-cache"]))


def _site_lock(app):
    """THE SITE, LOCKED: ONLY ITS OWNER GETS PAST THE SPLASH (the owner, Dec
    18: "Can we make it so no one can see anything if they go to blooby app
    or the render site. I want it to only be a splash screen for everyone but
    me.", then "All yes" to the lock mock's four picks). What it shows, what
    stays open and who passes are the site's (social/lock.py); here, where
    and when (_lock_on).

    - AT THE SITE'S OWN ADDRESS (those SKRIBL_SOCIAL_HOME_HOSTS names; with
      none, every address): anybody but the site's admin, signed in, is
      answered by the lock, the splash for a page and 403 for anything else,
      except what social/lock.py leaves open (the sign-in page among it).
    - EVERY OTHER ADDRESS (the Render one) SENDS EVERYONE TO THE FIRST, the
      same path and query, whoever they are (the mock's third pick: the
      owner's passkey works only at blooby.app, so the owner signs in there);
      302, as the lock is for now. A request that is not a GET or a HEAD is
      refused there instead.
    - /healthz ANSWERS AT EVERY ADDRESS: Render asks it of every deploy.
    - FIRST: the lock's check runs before every other check of a request's
      (the site's, Skribl's, the moved address's), so nothing behind it says
      anything, a missing page's 404 included; and the stand-in at /host,
      an app of its own that this app's checks never see, is held by the
      same verdict (_lock_stand_in).
    - NO SHARED CACHE KEEPS WHAT PASSES: Render answers through Cloudflare
      (server: cloudflare, read off the demo's own name on Dec 18), and a
      cache like it keeps a file by its name (a .png, a .js) for anybody
      unless it is told otherwise; so whatever the admin is answered past
      the lock is private, and varies by the cookie. What stays open is
      everybody's alike and keeps its own.

    Only once the site has started, as the site's other seams: a deploy
    whose site did not start never takes Render's traffic (/healthz answers
    503 there)."""
    if not _lock_on():
        return
    from urllib.parse import quote

    from flask import g, redirect, request

    import social.lock as lock
    from social.security import is_https

    order = [h.strip().lower().rstrip(".") for h in os.environ.get("SKRIBL_SOCIAL_HOME_HOSTS", "").split(",")
             if h.strip()]
    homes = set(order)

    def elsewhere():
        # The same page at the site's own address: a port only where the
        # site's address has none and this request one (a test's own server;
        # Render's addresses have none).
        host = order[0]
        if ":" not in host and request.host.count(":") == 1:
            host += ":" + request.host.rsplit(":", 1)[1]
        qs = request.query_string.decode("latin-1")
        return (("https" if is_https() else request.scheme) + "://" + host
                + quote(request.path, safe="/@:!$&'()*+,;=~-._") + ("?" + qs if qs else ""))

    def verdict():
        """None when this request passes; else what the lock answers it:
        "elsewhere" (to the site's own address), "refused" or "lock"."""
        if request.path == "/healthz":
            return None
        if homes and not _at_home(request.host, homes):
            return "elsewhere" if request.method in ("GET", "HEAD") else "refused"
        if lock.is_open(request.endpoint, request.view_args, request.method):
            return None
        if lock.may_pass():
            g.blooby_lock_passed = True
            return None
        return "lock"

    def held():
        said = verdict()
        if said is None:
            return None
        if said == "elsewhere":
            resp = redirect(elsewhere(), 302)
            resp.headers["Cache-Control"] = "no-store"
            resp.headers["X-Robots-Tag"] = lock.UNSEEN
            return resp
        return lock.refused() if said == "refused" else lock.answer()

    app.before_request_funcs.setdefault(None, []).insert(0, held)

    @app.after_request
    def _passed_kept_private(resp):
        if g.get("blooby_lock_passed"):
            resp.headers["Cache-Control"] = _kept_private(resp.headers.get("Cache-Control"))
            resp.vary.add("Cookie")
        return resp

    app.extensions["blooby_lock"] = verdict


# ---- THE SKRIBLS.NET STAND-IN, AT /host --------------------------------------
#
# examples/host_app is the worked host: pretend people and posts of its own, the
# Pad in its composer asking whether a drawing also goes in the Skribls gallery
# (compose=1&gallery=1), and a Skribls page. /feed never asks -- it posts
# everything publicly -- so the owner, looking for Add to post's gallery tick
# on the live demo, found none, and asked for this (Nov 10): "I want the
# stand-in." It rides beside the demo at /host, in this process, with its own
# database (a SQLite file: beside this app's own where that is one, in the temp
# directory where it is PostgreSQL; test posts, gone on a redeploy), a secret
# derived from this app's, and its own cookies, named and pathed to /host so its
# pretend sign-in never touches this app's session. Skribl was built for two
# apps in one process: every seam init_skribl takes is the app's own
# (skribl/__init__.py). A stand-in that fails to start is logged and left out:
# the demo never depends on it. SKRIBL_STAND_IN=0 leaves it out on purpose.
STAND_IN_PATH = "/host"


def _stand_in_database(app):
    explicit = os.environ.get("SKRIBL_STAND_IN_DATABASE_URL")
    if explicit:
        return explicit
    main = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if main.startswith("sqlite:///") and ":memory:" not in main:
        stem, dot, ext = main.rpartition(".")
        return (stem + "-standin." + ext) if dot and "/" not in ext else (main + "-standin")
    import tempfile
    return "sqlite:///" + os.path.join(tempfile.gettempdir(), "skribl-stand-in.db")


def _mount_stand_in(app):
    if os.environ.get("SKRIBL_STAND_IN", "1").strip() == "0":
        return
    try:
        import hashlib
        import hmac
        import importlib.util
        import pathlib
        import sys
        from werkzeug.middleware.dispatcher import DispatcherMiddleware
        here = pathlib.Path(__file__).resolve().with_name("examples") / "host_app" / "app.py"
        spec = importlib.util.spec_from_file_location("skribl_stand_in", here)
        mod = importlib.util.module_from_spec(spec)
        # In sys.modules BEFORE it runs: Flask finds an app's templates through
        # its module's file, and a module it cannot find puts them in the cwd.
        sys.modules["skribl_stand_in"] = mod
        spec.loader.exec_module(mod)
        secret = hmac.new(str(app.secret_key).encode(), b"skribl stand-in",
                          hashlib.sha256).hexdigest()
        host = mod.create_app(_stand_in_database(app), secret_key=secret,
                              mounted_at=STAND_IN_PATH)
        mod.prepare(host)
        app.wsgi_app = DispatcherMiddleware(app.wsgi_app, {STAND_IN_PATH: host})
        app.config["SKRIBL_STAND_IN"] = STAND_IN_PATH
    except Exception:
        app.logger.exception("the stand-in at %s did not start; the demo runs without it",
                             STAND_IN_PATH)


def _lock_stand_in(app):
    """THE STAND-IN, LOCKED TOO (_site_lock): it is an app of its own beside
    this one (_mount_stand_in), so this app's checks never see its requests.
    Each is asked of the lock first, in a request of this app's; one the lock
    holds is answered by this app (the splash, the 403 or the way to the
    site's own address, as at any address of this app's), and one it lets
    pass goes on to the stand-in."""
    verdict = app.extensions.get("blooby_lock")
    prefix = app.config.get("SKRIBL_STAND_IN")
    if verdict is None or not prefix:
        return
    from flask import Flask
    inner = app.wsgi_app

    def locked(environ, start_response):
        path = environ.get("PATH_INFO", "")
        if not (path == prefix or path.startswith(prefix + "/")):
            return inner(environ, start_response)
        with app.request_context(environ):
            held = verdict() is not None
        if held:
            return Flask.wsgi_app(app, environ, start_response)

        # Past the lock, the stand-in's answer is the admin's alone, as
        # this app's is (_kept_private): private, and varying by the cookie.
        def private(status, headers, exc_info=None):
            said = next((v for k, v in headers if k.lower() == "cache-control"), "")
            vary = [x.strip() for k, v in headers if k.lower() == "vary" for x in v.split(",") if x.strip()]
            if "cookie" not in {x.lower() for x in vary}:
                vary.append("Cookie")
            headers = [(k, v) for k, v in headers if k.lower() not in ("cache-control", "vary")]
            headers += [("Cache-Control", _kept_private(said)), ("Vary", ", ".join(vary))]
            return start_response(status, headers, exc_info) if exc_info else start_response(status, headers)

        return inner(environ, private)

    app.wsgi_app = locked


app = create_app()
_mount_stand_in(app)
_lock_stand_in(app)
