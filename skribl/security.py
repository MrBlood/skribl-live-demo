"""Embed-origin parsing and the Content-Security-Policy.

The policy body is unchanged from v131. What changed is its SCOPE: it was an
app-wide after_request, which in a host application would either clobber the
platform's policy or be clobbered by it. It is now attached to the blueprint, so
it covers Skribl's own routes and Skribl's own static files and nothing else.
"""
import gzip
import hashlib
import hmac
import io
import re as _re
import os
import secrets
import zlib
from urllib.parse import urlsplit

from flask import current_app, g, jsonify, request, url_for

from .core import _env_int
from .drafts import max_drafts   # the one reading of SKRIBL_MAX_DRAFTS
from .jsstrip import strip_bytes, strip_css_bytes
from .ratelimit import _client_ip, _rate_over

# Text-ish types only. Images, audio and video are already compressed;
# re-gzipping them spends CPU to make them marginally larger.
#
# THE CAPS SIT ABOVE EVERY FILE THE APP SHIPS (after #798). Both caches keep
# only a file's REAL current bust (_real_bust, below), so a running server can
# never hold more than one entry per file: 147 scripts and styles and 172
# compressible files today. They were 128, from when an editor pulled 25, and
# they empty wholesale when full; once the Pad alone asked for 123 files and
# Flip for 117, opening one and then the other emptied them, and the next open
# lexed and compressed every file again (the Pad again after Flip: 1.5 s of a
# worker on this box, where a kept cache answers in 0.1 s; all CPU, so more
# threads could not help). 512 keeps everything, under 3 MB, with room to grow;
# verify_assetcache pins every page's files staying cached together and each
# cap above the files it could hold.
_GZIP_CACHE_MAX = 512

# Comment-stripped JavaScript is cached on exactly the same key and for exactly
# the same reason: a busted URL names one immutable byte sequence, so its
# stripped form is immutable too. Lexing app.js costs ~90 ms, which is a
# non-starter per request and a rounding error once per file version — the same
# arithmetic that decided gzip level 6 for busted assets and level 1 otherwise.
# The same cap, for the same reason (above).
_STRIP_CACHE_MAX = 512

# The strip/gzip caches themselves live PER APPLICATION, in
# app.extensions["skribl"] — they used to be module globals, which was
# cross-application state (two Skribl apps thrashing one 128-entry budget, and
# one app's eviction emptying the other's cache). The digest memo below stays
# module-level on purpose: it is a pure content function of a file path, so
# every app computes the identical answer.
_BUST_MEMO = {}           # path -> ((mtime_ns, size), digest8)


def _app_caches():
    from flask import current_app
    ext = current_app.extensions.setdefault("skribl", {})
    return (ext.setdefault("strip_cache", {}),
            ext.setdefault("gzip_cache", {}))


def _real_bust(static_folder, filename):
    """The asset's CURRENT content bust — the same digest asset_url() emits.

    THE HOLE THIS CLOSES (outside review, P0-adjacent). The busted-asset path
    trusted ANY ?v= value as a cache key: strip (~90 ms of lexing app.js) and
    gzip level 6 both ran for every previously-unseen value, and the caches
    cleared wholesale at 128 entries. So a loop of fabricated busts
    (?v=00000001, ?v=00000002, ...) forced the full lex+compress on every
    request — a CPU DoS built from our own optimisation — while also poisoning
    ETag/Cache-Control for anyone sharing the cache. A request only gets the
    busted-asset treatment when its ?v= IS the file's real current bust;
    anything else (fabricated, or a stale bust for a since-changed file) is
    served as an ordinary un-busted asset: correct bytes, no immutable header,
    no cache entry, no lex.
    """
    if not filename:
        return None
    path = os.path.join(static_folder, filename)
    try:
        st = os.stat(path)
        key = (st.st_mtime_ns, st.st_size)
    except OSError:
        return None
    memo = _BUST_MEMO.get(path)
    if memo is None or memo[0] != key:
        try:
            with open(path, "rb") as fh:
                digest = hashlib.sha256(fh.read()).hexdigest()[:8]
        except OSError:
            return None
        _BUST_MEMO[path] = (key, digest)
        memo = _BUST_MEMO[path]
    return memo[1]
_GZIP_MIN = 1024          # below this the header costs more than the saving
_COMPRESSIBLE = _re.compile(
    r'^(?:text/|application/(?:javascript|json|xml|manifest\+json)$|image/svg)')

_CSP_KEYWORD_SOURCES = {"'self'", "'none'"}
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}



_FORCE_SECURE = os.environ.get("SKRIBL_FORCE_SECURE_COOKIES", "").strip().lower() \
    in ("1", "true", "yes", "on")

def _normalise_origin(token):
    parsed = urlsplit(token)
    host = parsed.hostname or ""
    if ":" in host:                      # IPv6 literals need their brackets back
        host = f"[{host}]"
    port = f":{parsed.port}" if parsed.port is not None else ""
    return f"{parsed.scheme}://{host}{port}"


def _is_bare_origin(token):
    """True for scheme://host[:port] and nothing else.

    Round 2 checked a prefix and looked for '/' in the remainder, which let
    ?query, #fragment, user@host and :not-a-port through — several of which
    produce an invalid CSP source expression rather than a safe startup failure.
    Parsed structurally now. Wildcard hosts (https://*.example.com) are valid CSP
    source expressions but are NOT origins, and the variable is named
    EMBED_ORIGINS, so they are rejected as the less surprising policy.
    (Review round 3, #3)
    """
    parsed = urlsplit(token)
    if parsed.scheme not in ("https", "http"):
        return False
    try:
        host = parsed.hostname
        parsed.port                      # raises ValueError on a bad port
    except ValueError:
        return False
    if not host:
        return False
    if parsed.scheme == "http" and host not in _LOCAL_HOSTS:
        return False
    if parsed.username is not None or parsed.password is not None:
        return False
    if parsed.path not in ("", "/"):
        return False
    if parsed.query or parsed.fragment:
        return False
    if "*" in host:
        return False
    return True


def _validate_embed_origins(raw):
    """Whitespace-separated CSP source list for frame-ancestors, or ''.

    Administrator-controlled rather than user-controlled, so this is not a remote
    injection path — but a stray semicolon or comma silently produces an invalid
    or unexpectedly permissive header, which is worse than a startup failure.
    (Review round 2, #5)
    """
    raw = (raw or "").strip()
    if not raw:
        return ""
    if any(ch in raw for ch in (";", ",", "\n", "\r")):
        raise RuntimeError(
            "SKRIBL_EMBED_ORIGINS must be a space-separated list with no "
            f"semicolons, commas or newlines. Got: {raw!r}"
        )
    tokens = raw.split()
    # 'none' is a standalone source expression; combining it with origins yields a
    # policy that does not mean what the administrator intended. (Round 4, #4)
    if "'none'" in tokens and len(tokens) != 1:
        raise RuntimeError("SKRIBL_EMBED_ORIGINS value 'none' must be used alone.")
    if len(tokens) != len(set(tokens)):
        raise RuntimeError("SKRIBL_EMBED_ORIGINS contains duplicate entries.")
    normalised = []
    for token in tokens:
        if token in _CSP_KEYWORD_SOURCES:
            normalised.append(token)
            continue
        if not _is_bare_origin(token):
            raise RuntimeError(
                f"SKRIBL_EMBED_ORIGINS entry {token!r} must be 'self', 'none', or a "
                "bare origin scheme://host[:port] — https, or http only for "
                "localhost/127.0.0.1/[::1]. No path, query, fragment, userinfo or "
                "wildcard host."
            )
        normalised.append(_normalise_origin(token))
    # Canonical form is emitted, not the raw token: one representation for
    # capitalisation, IPv6 brackets, default ports and trailing slashes, so what
    # lands in the header is always a bare origin. (Round 4, #5)
    if len(normalised) != len(set(normalised)):
        raise RuntimeError("SKRIBL_EMBED_ORIGINS contains duplicate origins.")
    return " ".join(normalised)


# --- CSP + security headers, scoped to the blueprint ------------------------
def resolve_request_limit(host_cap):
    """The effective request-size cap: the LOWER of the two configured values.

    Split out of register_security's closure so the rule is reachable from a
    test without standing up a request (EXT-P1-5). Both callers -- the body
    bound and the gzip expansion bound -- go through here, which is what keeps
    a compressed body from being measured against a different number than the
    bytes it expands to.

    `host_cap` is the app's MAX_CONTENT_LENGTH, or a falsy value if unset.
    SKRIBL_MAX_REQUEST_BYTES participates ONLY when it is present in the
    environment: taking min() against this function's own default would make
    Skribl's 25 MB a silent ceiling on every host that deliberately set a
    larger one, which is breaking working deployments in order to honour a
    variable nobody set.
    """
    env_set = os.environ.get("SKRIBL_MAX_REQUEST_BYTES") is not None
    skribl_cap = _env_int("SKRIBL_MAX_REQUEST_BYTES", 25_000_000, minimum=1024)
    caps = [c for c in (host_cap or None, skribl_cap if env_set else None) if c]
    return min(caps) if caps else skribl_cap


def _signed_in(bp):
    """Whether the host says someone is signed in. Never raises: a resolver
    that fails outside a user's request answers "no", which keeps drafts in
    the browser rather than breaking the page."""
    try:
        return bp.skribl_current_user_id() is not None
    except Exception:
        return False


def _who(bp):
    """A few letters that are always the same for the person signed in and say
    nothing of them: a drawing this browser keeps for their Studio (no signal
    at Done, lib/tostudio.js) goes to theirs, whoever is signed in by then."""
    try:
        me = bp.skribl_current_user_id()
    except Exception:
        me = None
    return hashlib.sha256(f"skribl-who:{me}".encode()).hexdigest()[:12] if me is not None else ""


def pack(bp, resp):
    """Long-cache the busted assets and gzip our own responses.

    SCOPE FIRST: it is called from a blueprint's own after_request, so it
    touches ONLY that blueprint's responses. A `flask_compress` on the
    application, or an app-wide after_request, would compress and cache the
    HOST'S pages too — the same reach-past-the-seam mistake the FK listener
    made. (pack_static, below, gives it to another blueprint's files.)

    Measured before this: the editor pulled 25 files / 559,734 B and the
    player 5 files / 350,950 B, every one of them `Cache-Control: no-cache`
    and uncompressed. Flask's default max-age is no-cache, so every page
    load revalidated all 25 — on a phone that is seconds of round trips
    before anything renders, and it is what left a shared link sitting on an
    unsized 300x150 canvas while app.js (214 KB, uncompressed) arrived.

    The long cache is SAFE because asset_url() busts on content: a changed
    file gets a new ?v=, so nothing stale can be pinned. It is applied only
    when that bust is present — an un-busted request is not immutable and
    must not be treated as such. setdefault throughout, so a host or CDN
    that sets its own policy wins.
    """
    is_static = (request.endpoint == f"{bp.name}.static"
                 and resp.status_code == 200)
    bust = request.args.get("v") if is_static else None
    if bust:
        # VERIFY the bust before honouring it — see _real_bust. A ?v= that
        # is not this file's actual current content hash gets no immutable
        # header, no strip, and no cache entry.
        real = _real_bust(bp.static_folder,
                          (request.view_args or {}).get("filename"))
        if real is None or bust != real:
            bust = None
    if bust:
        # Assignment, not setdefault: send_file already put "no-cache" here
        # from SEND_FILE_MAX_AGE_DEFAULT. Safe to overwrite ONLY because
        # asset_url() busts on content, so a changed file gets a new ?v=.
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"

    # STRIP BEFORE COMPRESSING, and inline here rather than in a second
    # after_request, because Flask runs those in reverse registration order:
    # a separate handler would have to be registered AFTER this one to run
    # BEFORE it, which is a correctness-critical ordering that reads as a
    # mistake. The sequence is explicit instead.
    #
    # Only busted requests are stripped. Without a ?v= there is no key to
    # cache under, and paying ~90 ms of lexing per request to save 32% of a
    # transfer is the same bad trade as gzip level 6 on a dynamic response.
    # An unbusted asset therefore serves its comments, which is correct
    # JavaScript either way — the file on disk is what it always was.
    # CSS too since v315 (SK312-004): the shared-link player's stylesheet
    # was 63% comments. Same cache, same busted-only rule, same fallback.
    if bust and request.path.endswith((".js", ".css")):
        strip_cache, _ = _app_caches()
        key = (request.path, bust)
        lean = strip_cache.get(key)
        if lean is None:
            resp.direct_passthrough = False
            raw = resp.get_data()
            lean = (strip_css_bytes(raw) if request.path.endswith(".css")
                    else strip_bytes(raw, request.path))
            if len(strip_cache) >= _STRIP_CACHE_MAX:
                strip_cache.clear()           # bounded; refills on demand
            strip_cache[key] = lean
        if len(lean) != resp.headers.get("Content-Length", type=int):
            resp.direct_passthrough = False
            resp.set_data(lean)
            # send_file's ETag is derived from the FILE on disk, and this is
            # no longer that byte sequence. Two entities under one tag is
            # the defect the -gzip suffix below already exists to fix.
            etag = resp.headers.get("ETag")
            if etag:
                resp.headers["ETag"] = (etag[:-1] + '-strip"' if etag.endswith('"')
                                        else etag + "-strip")

    # Decide BEFORE touching the body. The first version of this turned off
    # direct_passthrough for every busted asset, which materialised fonts
    # and images into memory to then not compress them, and it recompressed
    # app.js on every single request: 10.4 ms against 0.6 ms unmodified, 37 ms
    # of CPU for one cold page load of 25 assets, serialised across two sync
    # workers. Compression that costs more than the transfer it saves is not
    # an optimisation.
    #
    # GZIP ONLY WHERE IT IS ACCEPTED, by its quality (the PRE-331 review's
    # 13): the word alone was read, so "gzip;q=0", which refuses it, got
    # gzip. Werkzeug's parse gives the quality, a wildcard included; a
    # quality that does not parse is no quality, and plain is always safe.
    if not (resp.status_code == 200
            and "Content-Encoding" not in resp.headers
            and request.accept_encodings["gzip"] > 0
            and _COMPRESSIBLE.match(resp.mimetype or "")):
        resp.vary.add("Accept-Encoding")
        return resp

    packed = None
    if bust:
        # A VERIFIED busted URL names one immutable byte sequence, so its
        # compressed form is equally immutable: compress once per file
        # version and hand out the bytes thereafter. `bust` survived the
        # _real_bust check above, so the ?v= genuinely IS the content key.
        _, gzip_cache = _app_caches()
        key = (request.path, bust)
        packed = gzip_cache.get(key)
        if packed is None:
            resp.direct_passthrough = False
            body = resp.get_data()
            if len(body) < _GZIP_MIN:
                resp.vary.add("Accept-Encoding")
                return resp
            packed = gzip.compress(body, 6)   # paid once, so buy the ratio
            if len(packed) >= len(body):
                packed = None
            if packed is not None:
                if len(gzip_cache) >= _GZIP_CACHE_MAX:
                    gzip_cache.clear()         # bounded; refills on demand
                gzip_cache[key] = packed
    else:
        # Dynamic, or an unbusted asset: the result cannot be reused, so buy
        # speed instead of ratio. On app.js level 1 is 2.9 ms for 77 KB where
        # level 6 is 9.0 ms for 64 KB — six milliseconds of a worker for
        # thirteen kilobytes, on a response nobody will ask for twice.
        #
        # A PAGE IS WAITED FOR WHOLE, EVERY TIME IT OPENS (Dec 26): its scripts
        # begin once all of it has come, and it goes to a phone as it leaves
        # here (the live site's edge hands on what we compressed; asked of it
        # that day). At level 4 the Pad's is 35.6 KB where it was 41.2, for
        # half a millisecond.
        resp.direct_passthrough = False
        body = resp.get_data()
        if len(body) >= _GZIP_MIN:
            cand = gzip.compress(body, 4 if resp.mimetype == "text/html" else 1)
            packed = cand if len(cand) < len(body) else None

    if packed is not None:
        resp.direct_passthrough = False
        resp.set_data(packed)
        resp.headers["Content-Encoding"] = "gzip"
        resp.headers["Content-Length"] = str(len(packed))
        # A gzipped body is not the same entity as the plain one. send_file's
        # ETag is derived from the FILE, so both variants were going out
        # under one tag — Vary saves a compliant cache, but a tag that
        # identifies two different byte sequences is simply wrong. nginx
        # suffixes it; so do we.
        etag = resp.headers.get("ETag")
        if etag:
            resp.headers["ETag"] = etag[:-1] + '-gzip"' if etag.endswith('"') \
                else etag + "-gzip"
    resp.headers.add("Vary", "Accept-Encoding")
    return resp


def pack_static(app, bp):
    """ANOTHER BLUEPRINT'S OWN FILES, SENT AS SKRIBL'S ARE (Dec 21): busted by
    their content, kept for a year, their comments taken out and compressed
    once per version, and done before the first visitor (warm_assets).

    For a site built on Skribl, as the demo's own social site is: its scripts
    and styles are written the way these are, in comments, and went out with
    every word of them. The owner, on a phone with no Wi-Fi: "Load times are
    long". Its stylesheet, which every page waits for, was 90 KB on the wire and
    is 29.

    Call it before the blueprint is registered, on a blueprint whose files are
    asked for with asset_url(bp, name) (?v= its content). ITS FILES ALONE: a
    page of the blueprint's is never touched, for its body is the host's to
    compress or not."""
    static = f"{bp.name}.static"

    @bp.after_request
    def _packed(resp):
        return pack(bp, resp) if request.endpoint == static else resp

    app.extensions.setdefault("skribl", {}).setdefault("packs", []).append(bp)


def register_security(bp, skribl_version, player_target="_blank", home=None):
    # --- Content Security Policy ---------------------------------------------
    # Deferred until v105 for a good reason: while gifenc/mp4-muxer came from
    # jsdelivr, any workable policy needed a third-party script-src, and the app
    # also had inline <script type="module"> loaders. Vendoring both libraries
    # (v103/v104) removed the last off-origin script AND the last inline module,
    # so a genuinely strict script-src is now possible.
    #
    # What made this cheap: the templates have ZERO inline event handlers
    # (onclick=...), zero javascript: URLs, and only two inline <script> blocks
    # (the SKRIBL_MODE config in the editor and player). Those two get a
    # per-request nonce. Note that a nonce DISABLES 'unsafe-inline' for scripts
    # in CSP2+ browsers, which is exactly what we want — but it also means any
    # inline handler added later will silently stop firing. verify_csp.py fails
    # loudly if one appears.
    #
    # Deliberate looseness, each load-bearing:
    #   style-src 'unsafe-inline'  — 51 style="..." attributes across the
    #       templates. Style ATTRIBUTES cannot be nonced (a nonce only covers
    #       <style> blocks), so this is required until they're refactored. Much
    #       lower risk than inline script, and there is no user-controlled style
    #       injection surface here.
    #   connect-src data:          — NOT optional. app.js fetches data: URLs
    #       directly (`fetch(data.music.data)`, `fetch(built.dataUrl)`) to get
    #       audio into an ArrayBuffer. Omitting this breaks music loading on the
    #       player and the WAV/MP4 build path, silently.
    #   img-src/media-src data: blob: — canvas toDataURL, new Audio(dataUrl),
    #       and createObjectURL for downloads and playback.
    #
    # NO frame-ancestors, on purpose. The roadmap embeds the player in an iframe
    # on skribls.net, and the previous note here warned that a blanket deny would
    # break that. Omitting the directive leaves framing unrestricted, matching the
    # existing (deliberate) absence of X-Frame-Options. Do not "harden" this
    # without checking the embed first.
    #
    # SKRIBL_CSP=off disables it; SKRIBL_CSP=report-only sends the policy as
    # Content-Security-Policy-Report-Only, so a deploy can watch for violations
    # before enforcing. Default is enforcing.
    csp_mode = os.environ.get("SKRIBL_CSP", "on").strip().lower()
    embed_origins = _validate_embed_origins(os.environ.get("SKRIBL_EMBED_ORIGINS", ""))

    @bp.before_request
    def _make_csp_nonce():
        # Per-request, per-response nonce. Generated for every request (not just
        # rendered ones) so the header and the template can never disagree.
        g.csp_nonce = secrets.token_urlsafe(16)

    # context_processor, NOT app_context_processor. The app_ variant runs for
    # templates rendered by EVERY view, and this one calls relative endpoints
    # (url_for(".create_skribl")) — which, outside a Skribl request, resolve
    # against the wrong blueprint or none at all and raise BuildError. It would
    # have broken unrelated host pages that never mention Skribl.
    @bp.context_processor
    def _expose_template_globals():
        # Route bases are derived, never literals. Templates hardcoded
        # "/api/skribls" and flip.js hardcoded both it and "/s/", so a url_prefix
        # would have broken posting on Flip while every harness suite stayed
        # green (the suites drive the root prefix too). Deriving them here means
        # the prefix move is a registration change, not a search-and-replace.
        return {"csp_nonce": getattr(g, "csp_nonce", ""),
                "skribl_version": skribl_version,
                "skribl_csrf_token": getattr(g, "skribl_csrf_token", ""),
                # Saved drafts (v316): the account's list when a host says who
                # is signed in, this browser's otherwise (lib/savedrafts.js).
                "skribl_drafts_api": url_for(".list_saved_drafts"),
                "skribl_signed_in": _signed_in(bp),
                "skribl_who": _who(bp),
                "skribl_drafts_limit": max_drafts(),
                "skribl_api_base": url_for(".create_skribl"),
                "skribl_player_base": url_for(".skribl_player", public_id="").rstrip("/"),
                "skribl_player_target": player_target,
                # The site Skribl lives in, when the host named it
                # (create_blueprint(home_url=...)): {"url", "label"} or None.
                "skribl_home": home}

    # A FILE SETS NO COOKIE (Dec 20). Skribl's own files went through these
    # hooks like its pages, so a file asked for without the cookie answered
    # with a fresh one. A file is the same for everybody, and a CDN in front
    # (Render's edge keeps the common ones since Dec 20) may keep its answer
    # whole for the next person, cookie and all. Pages and the API keep theirs.
    def _a_file():
        return request.endpoint == f"{bp.name}.static"

    @bp.before_request
    def _prepare_csrf():
        if bp.skribl_csrf and not _a_file():
            bp.skribl_csrf[0]()

    # ONLY A PAGE OR THE API HANDS OUT THE TOKEN (Dec 21). A drawing's picture
    # (its poster, its share card, or the answer that sends a drawing with no
    # picture on to the blank one) is the same for everybody, as a file is, and
    # it went on handing out a fresh token after #1435 stopped the files doing
    # it. On a person's first page after signing in, every picture there was
    # asked for with the token from before (bound to nobody, so not sound for
    # them), and each answered with a new token of its own, landing after the
    # page had loaded; a post made with the token the page read a moment
    # earlier then went with a cookie that no longer matched it, and was
    # refused (main after #1442 and #1446: a person made with no face). The
    # files used to answer first and settle the cookie before any picture was
    # asked for. Now only an answer a page or a script reads its token from
    # sets it: a page (HTML) or the API (JSON), and never a redirect, whose
    # destination answers for itself. verify_csrf, "A PICTURE SETS NO COOKIE".
    def _hands_out_the_token(resp):
        return (resp.mimetype in ("text/html", "application/json")
                and not 300 <= resp.status_code < 400)

    @bp.after_request
    def _issue_csrf(resp):
        if bp.skribl_csrf and not _a_file() and _hands_out_the_token(resp):
            resp = bp.skribl_csrf[1](resp)
        return resp

    def _request_limit():
        """ONE resolved request-size limit, used by BOTH request hooks.

        v200's _bound_request honoured SKRIBL_MAX_REQUEST_BYTES while
        _inflate_request kept its own hard-coded 25 MB fallback (v200
        follow-up review, F3) — so a host that set the Skribl-specific cap to
        1 MB bounded the COMPRESSED bytes at 1 MB and the EXPANDED bytes at
        25 MB: the configured limit was bypassed by anything gzipped. The
        host's MAX_CONTENT_LENGTH, when set, won for both -- and that was
        precedence rather than a limit (EXT-P1-5). app.py always sets
        MAX_CONTENT_LENGTH, so in the standalone app SKRIBL_MAX_REQUEST_BYTES
        was inert: an operator who set it to 1 MB got 25 MB and no warning.
        A cap somebody configured is not advice.

        THE LOWER OF THE TWO WINS, BUT ONLY WHERE BOTH WERE CHOSEN, and the
        distinction is the whole fix. Taking min() of the host's value and this
        function's 25 MB DEFAULT would turn Skribl's default into a silent
        ceiling on every host that deliberately set a larger one -- breaking
        working deployments in the name of honouring a variable nobody set. So
        the environment value participates only when it is actually present in
        the environment; unset, the host's number governs alone, exactly as
        before.
        """
        return resolve_request_limit(
            current_app.config.get("MAX_CONTENT_LENGTH"))

    @bp.before_request
    def _bound_request():
        """Refuse unbounded request bodies BEFORE anything reads them.

        Werkzeug enforces MAX_CONTENT_LENGTH — when the application sets it.
        The standalone app does; an embedding host may not, and this blueprint
        used to inherit that omission: with no cap configured, create_skribl's
        get_json() read whatever arrived. So the blueprint now enforces a bound
        of its own wherever the host has not chosen one (outside review, P1:
        "enforce or require a bounded whole request"). The host's configured
        cap, when present, wins — one limit, theirs.

        Mutating requests without a Content-Length are refused outright (411):
        a declared length is what makes the cap checkable before the read, and
        both editors always send one. The gzip expansion cap in
        _inflate_request below completes the story for compressed bodies —
        this bounds what arrives, that bounds what it inflates to.
        """
        limit = _request_limit()
        if request.method not in ("POST", "PUT", "PATCH"):
            # A DELETE has a body too, its delete key, and it is read (after
            # v326, the server review: 50 KB of one answered 204 where the
            # same on a PATCH was 413). Bounded on the read, chunked included,
            # with no length asked of a request that sends no body.
            if request.content_length is not None and request.content_length > limit:
                return jsonify({"error": "Request body too large."}), 413
            request.max_content_length = limit
            return None
        if request.content_length is None:
            return jsonify({"error": "Content-Length is required."}), 411
        if request.content_length > limit:
            return jsonify({"error": "Request body too large."}), 413
        return None

    @bp.before_request
    def _inflate_request():
        """Accept a gzipped request body.

        Response compression cannot touch the direction that actually hurts
        here. Measured on a photo-plus-music post: 2,382,255 B of request body
        against 33 ms of server processing. The seven seconds a user waits on
        Post is upload transfer, essentially all of it base64 media inside the
        JSON, and no amount of work on the response side moves it. Gzipped, the
        same body is about 40 KB.

        Optional and backwards compatible: a client that does not set the header
        is untouched, so an older cached editor keeps posting exactly as before.

        The cap is the point of the decompressobj: MAX_CONTENT_LENGTH bounds the
        COMPRESSED bytes Werkzeug will read, which is no bound at all on what
        they expand to. Decompression stops at the same limit and the request is
        refused, so a few KB cannot become a few GB of resident memory.
        """
        if (request.method not in ("POST", "PUT", "PATCH")
                or (request.headers.get("Content-Encoding") or "").lower() != "gzip"):
            return None
        # NOTHING IS INFLATED FOR A REQUEST ITS ROUTE WILL REFUSE UNREAD (the
        # PRE-331 review's 4). Every route here that takes a body refuses a
        # forged request, then one over the attempts budget, before it reads
        # a byte; inflating first spent the CPU and memory a flood is meant to
        # be denied. A forged one is left compressed for its route's own 403.
        # One over budget is answered here, charging nothing (the route would
        # not have charged it either), in the words the composer shows: only
        # its post is ever sent gzipped (lib/posted.js).
        if bp.skribl_csrf and not bp.skribl_csrf[2](request):
            return None
        if _rate_over(_client_ip(), "attempts"):
            return jsonify({
                "error": ("Too many requests from this connection. Nothing was "
                          "lost — wait a little and try again.")
            }), 429
        # The SAME resolved limit as _bound_request — see _request_limit (F3).
        limit = _request_limit()
        try:
            dec = zlib.decompressobj(16 + zlib.MAX_WBITS)
            plain = dec.decompress(request.get_data(cache=False), limit)
            if dec.unconsumed_tail or not dec.eof:
                raise ValueError("body expands past MAX_CONTENT_LENGTH")
            # TRAILING BYTES ARE A REFUSAL, NOT LEFTOVERS (EXT-P1-6). eof says
            # the FIRST gzip member ended; anything after it lands in
            # unused_data and was silently dropped. A body of two concatenated
            # members therefore had its second half ignored while the request
            # was answered 2xx -- the sender and the server disagreeing about
            # what was posted, which is the shape request smuggling takes when
            # a proxy and an origin split a body differently. Skribl speaks
            # single-member gzip; anything else is refused rather than guessed.
            if dec.unused_data:
                raise ValueError("trailing data after the gzip member")
        except Exception:
            return jsonify({"error": "Malformed compressed request body."}), 400
        request._cached_data = plain
        request.environ["wsgi.input"] = io.BytesIO(plain)
        request.environ["CONTENT_LENGTH"] = str(len(plain))
        request.environ.pop("HTTP_CONTENT_ENCODING", None)
        return None

    @bp.after_request
    def _cache_and_compress(resp):
        return pack(bp, resp)

    @bp.after_request
    def _security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Permissions-Policy", NEVER_USED)
        if csp_mode != "off":
            nonce = getattr(g, "csp_nonce", "")
            policy = "; ".join([
                "default-src 'self'",
                _script_src(nonce),
                "style-src 'self' 'unsafe-inline'",
                "img-src 'self' data: blob:",
                "media-src 'self' data: blob:",
                "connect-src 'self' data: blob:",
                "font-src 'self'",
                "worker-src 'self' blob:",
                "base-uri 'self'",
                "form-action 'self'",
                "object-src 'none'",
            ])
            # Review #11 / round 2 #4: this used to test `path.startswith("/s/")`,
            # which also matched /s/<id>/card.png and every 404 under that prefix,
            # so error responses were left framable. Key off the matched endpoint
            # instead — only the HTML player gets the permissive treatment, and
            # only while SKRIBL_EMBED_ORIGINS is unset so an existing embed cannot
            # break on deploy. Card images and errors take the restrictive default.
            # A 404 raised INSIDE skribl_player still carries that endpoint, so the
            # endpoint alone is not enough: only a successful HTML render is the
            # embeddable thing. Errors under /s/ take the restrictive default.
            is_player = (request.endpoint or "").rsplit(".", 1)[-1] == "skribl_player" and resp.status_code == 200
            if is_player:
                if embed_origins:
                    policy += "; frame-ancestors " + embed_origins
            else:
                policy += "; frame-ancestors 'self'"
            header = ("Content-Security-Policy-Report-Only"
                      if csp_mode == "report-only" else "Content-Security-Policy")
            resp.headers.setdefault(header, policy)
            # Remembered so the last-word hook below can put it back.
            g.skribl_csp = (header, policy)
        return resp

    # SKRIBL'S PAGES CARRY SKRIBL'S POLICY, EVEN UNDER A HOST THAT SETS ITS OWN
    # (v316, a from-scratch host running Flask-Talisman with its defaults).
    # The blueprint's after_request runs BEFORE the app's, so setdefault above
    # lost to any host handler that writes the header unconditionally: the
    # host's generic `default-src 'self'` replaced it on the editor, which
    # blocked Skribl's nonced inline scripts, its inline styles and its data:
    # images, and nothing could be posted. A host policy that does not know
    # Skribl's per-request nonce cannot work on these pages, so on responses
    # from THIS blueprint Skribl has the last word: a hook placed FIRST in the
    # app's after_request list, which Flask runs in reverse, so it runs after
    # every host handler whenever the host registered it. Only an enforcing
    # policy is reasserted (report-only never overrides a host's enforcement),
    # only on Skribl's own endpoints, and SKRIBL_CSP=off hands the header back
    # to the host entirely. Other headers the host sets are left alone.
    def _reassert_csp(resp):
        mine = getattr(g, "skribl_csp", None)
        if mine and mine[0] == "Content-Security-Policy" and request.blueprint == bp.name:
            resp.headers["Content-Security-Policy"] = mine[1]
        return resp

    @bp.record_once
    def _install_last_word(state):
        state.app.after_request_funcs.setdefault(None, []).insert(0, _reassert_csp)


#: WHAT NO PAGE HERE EVER USES, SAID AS A RULE (the security pass of Dec 24, its
#: S2): the camera, the microphone and where the person is. Nothing asks for
#: them (a photo and a song are files the person picks), so the browser is told
#: that nothing may: a script that got in could not ask in the page's name
#: either. Only these three, which every engine that reads the header knows;
#: passkeys, full screen, sharing and the clipboard stay as they were. A host
#: that sets its own keeps its own (setdefault).
NEVER_USED = "camera=(), microphone=(), geolocation=()"


def _script_src(nonce):
    """script-src, with the page's nonce when it has one. A page no blueprint
    answered (the standalone app's own 404) has none, and `'nonce-'` with
    nothing after it is not a source: Chrome reports it as invalid, a console
    error on every load (after v330; found on the demo's 404 at piece 1 of
    the site, fixed on the owner's yes). Without one, scripts are the site's
    own files, as they always were there."""
    return "script-src 'self'" + (f" 'nonce-{nonce}'" if nonce else "")


def install_standalone_security(app):
    """Apply Skribl's baseline headers to responses no blueprint handled.

    Only for the STANDALONE app, where Skribl is the whole site and a 404 on an
    unrouted path is still Skribl's 404 — it must not be left framable. A host
    application must NOT call this: its own 404s, its own error pages and its own
    pages are its own to police, and Skribl silently stamping a policy on them is
    exactly the app-wide clobbering that scoping to the blueprint fixed.

    Uses setdefault, and the blueprint's own after_request runs first for Skribl
    endpoints, so this never overrides the per-route policy above.
    """
    csp_mode = os.environ.get("SKRIBL_CSP", "on").strip().lower()

    @app.after_request
    def _baseline_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Permissions-Policy", NEVER_USED)
        if csp_mode != "off":
            nonce = getattr(g, "csp_nonce", "")
            policy = "; ".join([
                "default-src 'self'",
                _script_src(nonce),
                "style-src 'self' 'unsafe-inline'",
                "img-src 'self' data: blob:",
                "media-src 'self' data: blob:",
                "connect-src 'self' data: blob:",
                "font-src 'self'",
                "worker-src 'self' blob:",
                "base-uri 'self'",
                "form-action 'self'",
                "object-src 'none'",
                "frame-ancestors 'self'",
            ])
            header = ("Content-Security-Policy-Report-Only"
                      if csp_mode == "report-only" else "Content-Security-Policy")
            resp.headers.setdefault(header, policy)
        return resp


# --- CSRF -------------------------------------------------------------------
# Skribl has no CSRF protection in v131, and that is CORRECT there: the API is
# unauthenticated, so there is no session for a cross-origin form to ride and
# nothing an attacker gains by making a victim's browser post a drawing.
#
# The moment a host authenticates POST /api/skribls with a cookie, that changes
# completely: any page on the internet can then post as the logged-in user. The
# vulnerability is CREATED BY the integration, which is why the seam belongs
# here rather than in the host's backlog.
#
# Two ways to satisfy it, because hosts differ:
#   * The host owns CSRF already (Flask-WTF, Django-style middleware). It passes
#     its own validator and its own token source; Skribl just calls them.
#   * The host has nothing. `double_submit_csrf()` below is a complete,
#     dependency-free implementation it can use as-is.
CSRF_HEADER = "X-Skribl-CSRF"
CSRF_COOKIE = "skribl_csrf"


def double_submit_csrf(cookie_name=CSRF_COOKIE, header_name=CSRF_HEADER):
    """A double-submit CSRF triple: (prepare, issue, validate).

    Double-submit rather than server-side session state, so it works for a host
    that keeps no server-side session and adds no storage requirement. The token
    goes in a cookie AND in a header; an attacker's page can cause the cookie to
    be sent, but same-origin policy stops it READING the cookie to set the
    matching header.

    Requires SameSite=Lax at minimum, which `issue` sets. Compared with
    hmac.compare_digest so a wrong token cannot be discovered a character at a
    time by timing the response.

    SIGNED, AND BOUND TO WHO IS SIGNED IN (v317, security review). Plain double
    submit accepts ANY cookie value its header matches, so a sibling subdomain
    that can plant a cookie ("cookie tossing") plants a value it knows and
    sends the same header. The token is now `nonce.sig`, where sig is an HMAC
    under the app's SECRET_KEY over the nonce and the signed-in user's id.
    A planted value fails the signature; a value lifted from the attacker's own
    session fails the binding, because it was signed for a different user (or
    for nobody). init_skribl binds it to current_user_id automatically; with no
    SECRET_KEY it degrades to plain double submit, as before.
    """
    _bind = [None]   # set by init_skribl to the host's current_user_id

    def _key():
        try:
            k = current_app.config.get("SECRET_KEY")
        except RuntimeError:
            return None
        if isinstance(k, str):
            k = k.encode("utf-8")
        return k if isinstance(k, (bytes, bytearray)) and k else None

    def _who():
        fn = _bind[0]
        if fn is None:
            return ""
        try:
            who = fn()
        except Exception:
            return ""
        return "" if who is None else str(who)

    def _sig(nonce, key):
        msg = ("skribl-csrf|" + nonce + "|" + _who()).encode("utf-8")
        return hmac.new(key, msg, hashlib.sha256).hexdigest()[:40]

    def _mint():
        nonce = secrets.token_urlsafe(24)
        key = _key()
        return nonce + "." + _sig(nonce, key) if key else nonce

    def _sound(token):
        key = _key()
        if not key:
            return bool(token)
        nonce, dot, sig = (token or "").partition(".")
        # As BYTES: compare_digest raises TypeError on a str holding anything
        # but ASCII, and a cookie is whatever the browser sends -- a sibling
        # subdomain can set one -- so a single 'é' turned every request from
        # that browser into a 500 (v321 preflight, CSRF-6). Now it is unsound.
        return bool(nonce and dot and sig) and hmac.compare_digest(
            sig.encode("utf-8"), _sig(nonce, key).encode("utf-8"))

    def prepare():
        """Resolve the token BEFORE the view runs.

        This has to happen in before_request, not after: the template renders
        during the view, so a token established in after_request arrives too late
        and the page ships an empty `window.SKRIBL_CSRF_TOKEN` — the client then
        sends no header and every post is refused. (Caught by verify_csrf.py on
        its first run, which is exactly the "created by the integration" failure
        this seam exists to prevent.)
        """
        token = request.cookies.get(cookie_name)
        # A token that is not ours, or not for whoever is signed in NOW (they
        # signed in or out since it was issued), is replaced, not trusted.
        if not token or not _sound(token):
            token = None
        g.skribl_csrf_token = token or _mint()
        g.skribl_csrf_is_new = not token

    def issue(response):
        if getattr(g, "skribl_csrf_is_new", False):
            response.set_cookie(
                cookie_name, g.skribl_csrf_token,
                httponly=False,      # the client script must read it to echo it
                samesite="Lax",
                # request.is_secure is only true if Flask can SEE the original
                # scheme. Behind a TLS-terminating proxy that is a deployment
                # setting (ProxyFix / X-Forwarded-Proto), not something this
                # package can know, so an HTTPS site whose proxy headers are not
                # trusted would ship this cookie WITHOUT Secure. Set
                # SKRIBL_FORCE_SECURE_COOKIES=1 to state that the public origin
                # is HTTPS regardless of what the request object believes.
                secure=_FORCE_SECURE or request.is_secure,
                max_age=60 * 60 * 12,
            )
        return response

    def validate(req):
        sent = req.headers.get(header_name, "")
        known = req.cookies.get(cookie_name, "")
        if not sent or not known:
            return False
        return (hmac.compare_digest(sent.encode("utf-8"), known.encode("utf-8"))
                and _sound(known))

    # How init_skribl binds the token to the host's user, without the triple
    # growing a fourth element every host would have to unpack.
    prepare._skribl_bind = lambda fn: _bind.__setitem__(0, fn)
    return prepare, issue, validate


# ---- THE TOKEN FOR A PAGE THAT IS NOT SKRIBL'S (after v330, the owner's B) --
# Skribl's own pages get the token from the blueprint's before_request, which
# runs `prepare` and leaves it on `g` for the template, and from its
# after_request, which sets the cookie. A host's page that holds a piece of
# Skribl (the Gallery section, whose report sheet POSTs to Skribl's API) is
# rendered by the HOST's view, where neither hook runs: the page would carry no
# token, and every report from it would be refused with a 403.
#
# So init_skribl() adds `skribl_csrf()` as an app-wide Jinja global (beside
# skribl_asset) and one app-wide after_request. Called from a host's template,
# the global runs the same `prepare` Skribl's own requests run -- the host's
# cookie is reused while it is sound for whoever is signed in, minted
# otherwise -- and notes it on `g`; the hook then lets the same `issue` set the
# cookie on that page's response, so the token the page carries and the cookie
# the browser sends are the pair `validate` expects. Inside a Skribl request
# the global only reads what before_request already put on `g`, and the hook
# does nothing: Skribl's own after_request has issued it.
def page_csrf_token(bp):
    """The CSRF token a page's own markup should carry for `bp`, or ''."""
    token = getattr(g, "skribl_csrf_token", None)
    if token is None and bp.skribl_csrf:
        bp.skribl_csrf[0]()
        g.skribl_csrf_page = bp.name
        token = getattr(g, "skribl_csrf_token", None)
    return token or ""


def issue_page_csrf(bp, response):
    """after_request for the host's app: the cookie for a token a page rendered."""
    if (getattr(g, "skribl_csrf_page", None) == bp.name and bp.skribl_csrf
            and request.blueprint != bp.name):
        response = bp.skribl_csrf[1](response)
    return response
