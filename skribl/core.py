"""Version, Open Graph defaults, public-id validation, and env parsing.

Pure and import-light on purpose: nothing here touches Flask or the database, so
it stays unit-testable headless — the property the original module comments
already claimed for these helpers.
"""
import os
import re

# Open Graph title/description for a shared Skribl, with generic fallbacks.
# Kept pure and import-free (no DB, no Flask context) so it can be unit-tested
# headless — the route feeds it the post's fields (or None on a miss/error).
# The version string shown in the Pad's overflow menu. Single-sourced HERE and
# injected into the template, because the literal that used to live in
# skribl_editor.html drifted nine versions (it still read v96 at v105) — nothing
# forced anyone to touch it. Bump this one line per release; verify_version.py
# fails if a hardcoded version reappears in a template.
SKRIBL_VERSION = "v331"

OG_DEFAULT_TITLE = "Skribl Pad"
OG_DEFAULT_DESCRIPTION = "A drawing that replays the way it was made."


def _og_meta(title, caption):
    og_title = (title or "").strip() or OG_DEFAULT_TITLE
    og_description = (caption or "").strip() or OG_DEFAULT_DESCRIPTION
    return og_title, og_description


# Decode a client-generated share-card thumbnail stored in the payload as an
# image data URL back into raw bytes for the card route. Accepts PNG or JPEG:
# the card was historically PNG and is JPEG now (opaque 1200x630, no alpha to
# lose — ~5x smaller), and old PNG posts must keep unfurling, so both are served.
# The subtype is captured so the route can send a matching Content-Type. Kept
# pure and import-light (base64 + re only, no DB/Flask) so it can be unit-tested
# headless. Returns None on anything malformed so the caller can fall back to the
# static branded card instead of erroring.
_DATA_URL_IMAGE_RE = re.compile(r"^data:image/(png|jpeg);base64,(.+)$", re.DOTALL)
# THE SHARP ONE (skribl/pictures.py) may also be WebP: only the player shows
# it, in a browser, and it is never what a link unfurls with; WebP keeps a
# drawing's edges in about a third less than JPEG.
_DATA_URL_SHARP_RE = re.compile(r"^data:image/(png|jpeg|webp);base64,(.+)$", re.DOTALL)

# public_id slugs come from secrets.token_urlsafe(8) → 11 chars of [A-Za-z0-9_-].
# Checking the format up front (range is generous for future length changes)
# keeps junk out of DB lookups and template injection surface entirely. Routes
# keep their existing render-always / fallback contracts on a mismatch — this
# only short-circuits the lookup, it never changes what a URL renders.
_PUBLIC_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,64}$")


# REPORTING A POST (v304). The reasons are a closed set the API enforces and
# the gallery's sheet renders from this same tuple (routes.py passes it to the
# template), so the sheet cannot offer a reason the server refuses. The note
# width is the column's, like the title and caption widths above it.
# "A child's safety" joined after v330 (the owner's "all yes" to Safety, Nov
# 12): the report a site must never miss, so the operator's queue
# (takedown --reports) lists it first, whatever else is waiting.
REPORT_REASONS = ("spam", "abuse", "copyright", "child_safety", "other")
MAX_REPORT_NOTE_CHARS = 300

# HOW LONG HOT LOOKS BACK, and how long a view row therefore has to live.
#
# HOT_DAYS is the window the ranking reads and lives here rather than in
# routes.py so the purge below cannot drift from it.
#
# THE RETENTION IS THE POINT OF THE SECOND CONSTANT (pre-v305 audit,
# PRESEAL-003). skribl_views holds one pseudonymous row per (post, client
# hash, UTC day) and nothing removed them: a viewing history accumulated for
# the life of the post, while the only thing the product reads is the last
# seven days. views_total already carries the lifetime figure, so the rows
# past the window serve nothing and are kept by nobody's decision. They are
# purged now, with a few days of margin so a clock skew or a late day
# boundary cannot cost a post its ranking.
#
# The floor is not negotiable: whatever a host configures, the purge never
# deletes inside HOT_DAYS, because a shorter retention would silently change
# what Hot means rather than fail.
HOT_DAYS = 7


def _valid_public_id(public_id):
    return isinstance(public_id, str) and bool(_PUBLIC_ID_RE.match(public_id))


# Title and caption lengths, defined ONCE (outside review, low severity).
# Three places used to state a limit and no two agreed: the columns are
# String(80)/String(300), the create endpoint silently TRUNCATED to [:80]/[:300],
# and the editors' maxlength attributes were 60/280. A user pasting a 70-
# character title into a hand-built request got it cut in half a sentence with a
# 201 and no indication anything had happened, and the same title typed into the
# editor was impossible to enter at all.
#
# The column is the authority — it is the only one of the three that can
# actually refuse — so these ARE the column widths: models.py declares
# String(MAX_TITLE_CHARS), routes.py rejects rather than truncates, and the
# templates render maxlength from the same numbers through the blueprint's
# context processor. Nothing types a length beside them any more.
MAX_TITLE_CHARS = 80

# THE PAGE'S GROUND, for the browser's own chrome (SK-AUD-013). The web app
# manifest's theme_color/background_color and every principal page's
# <meta name="theme-color"> are rendered from here, so the address bar and the
# Home Screen splash wear the same dark the page does, and the light ground
# when the theme is light. The stylesheet is the source of truth for the
# colours themselves (--surface-base in each ramp); verify_identity.py pins
# these two against it, which is what keeps a second copy from drifting.
THEME_GROUND = {"dark": "#0b0d12", "light": "#fbfcfd"}
MAX_CAPTION_CHARS = 300


# Hard ceiling for the share-card image served by /s/<id>/card.png. A real
# 1200x630 thumbnail is a few hundred KB; anything much larger in the payload
# is malformed or hostile, and serving (and CDN-caching) it on every unfurl
# would be a cheap amplification. Oversize falls back to the static card.
MAX_CARD_BYTES = 2_000_000

# Naive in-memory per-IP rate limit for POST /api/skribls: N posts per rolling
# window, per process. Not distributed, resets on deploy — deliberately minimal.
# It exists to stop the trivial abuse case (one client looping max-size posts
# until free-tier Postgres fills), not to be real infrastructure; replace with
# proper limiting when auth lands (roadmap #5).
def _env_int(name, default, minimum=1, maximum=None):
    # Bare int(os.environ[...]) meant a typo in deployment config crashed the app
    # at import with a traceback naming neither the variable nor the value, and 0
    # or a negative produced a nonsensical limit that looked like a bug elsewhere.
    # Fail loudly, name the variable, clamp the range. (Review #12)
    raw = os.environ.get(name)
    if raw is None or str(raw).strip() == "":
        return default
    try:
        value = int(str(raw).strip())
    except (TypeError, ValueError):
        raise RuntimeError(f"{name} must be an integer, got {raw!r}. Fix the deployment config.")
    if value < minimum:
        raise RuntimeError(f"{name} must be >= {minimum}, got {value}.")
    if maximum is not None and value > maximum:
        raise RuntimeError(f"{name} must be <= {maximum}, got {value}.")
    return value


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


# Rate-limiter sizing. Lives here with the other env knobs rather than in
# validation, which is where the original single-file layout happened to put it.
RATE_CLEANUP_BATCH = _env_int("SKRIBL_RATE_CLEANUP_BATCH", 500, minimum=1)

# The view-retention knobs named beside HOT_DAYS above; here because they
# read the environment and _env_int is defined between the two.
VIEW_RETENTION_DAYS = _env_int("SKRIBL_VIEW_RETENTION_DAYS", 10, minimum=1)
VIEW_CLEANUP_BATCH = _env_int("SKRIBL_VIEW_CLEANUP_BATCH", 500, minimum=1)
# How long an unresolved reservation keeps occupying a slot. Long enough for a
# slow post to finish, short enough that a killed process costs seconds not hours.
RATE_PENDING_TTL = _env_int("SKRIBL_RATE_PENDING_TTL", 120, minimum=5)
# How long a pending-media claim protects a freshly-referenced object from the
# orphan sweep. A post finishes in milliseconds; this only bounds a poster that
# crashed between claiming an object and committing its association, after which
# the object is fair game again. Minutes, not the media grace period.
MEDIA_CLAIM_TTL = _env_int("SKRIBL_MEDIA_CLAIM_TTL", 300, minimum=10)
