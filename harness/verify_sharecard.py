"""Both editors build a share card, through one builder — Flip never did.

/s/<id>/card.png is a 1200x630 Open Graph card carrying the drawing. It is what
a shared link unfurls with, and since the in-post player landed it is also what
an idle post shows in a feed and what a tile shows on the profile's Skribls tab.

FLIP NEVER BUILT ONE. `buildShareCardDataURL()` lived in editor_post.js, which
is Pad-only; flip.js's `buildSharePayload()` set no `thumbnail` at all. Every
Flip post therefore fell through to the static branded og-card in all three
places — an advert where the drawing should be. Nothing revealed it, because the
person who posts a Skribl does not look at their own unfurl, and because the
fallback is a real image rather than a broken one.

Same shape as the defect verify_flipmeta.py records — "a whole control surface
that was never built on one of the two editors" — and found the same way: by
building something downstream that depended on it.

The fix is not "add a card to Flip". It is ONE builder in lib/sharecard.js, next
to the geometry the in-post player already crops by, with each editor supplying
only its own flat canvas — the part that genuinely differs between a recording
and an animation. This suite asserts the outcome (both editors' posts carry a
real card) and the arrangement (there is only one composite in the tree), because
the outcome alone would go green again the moment somebody copied the builder
back into one of them.
"""
import io
import json
import os
import pathlib
import re
import sys
import urllib.request
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = pathlib.Path(__file__).resolve().parents[1]

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    print("No assertions were executed. This is NOT evidence the cards are built.")
    raise SystemExit(77)

results = []


check = make_check(results)


def get(url):
    with urllib.request.urlopen(url, timeout=25) as r:
        return r.read(), r.geturl()


GENERIC, _ = get(BASE + "/static/skribl/og-card.png")


def card_of(pid):
    """The bytes /s/<id>/card.png actually serves, and where it landed."""
    return get(BASE + "/s/" + pid + "/card.png")


# ---- source gates first: they cost no browser ------------------------------
lib = (ROOT / "skribl" / "static" / "lib" / "sharecard.js").read_text(encoding="utf-8")
post = (ROOT / "skribl" / "static" / "editor_post.js").read_text(encoding="utf-8")
flip = (ROOT / "skribl" / "static" / "flip.js").read_text(encoding="utf-8")

card = (ROOT / "skribl" / "static" / "lib" / "postedcard.js").read_text(encoding="utf-8")
check("lib/postedcard.js composites the card",
      "function build(" in card and "createRadialGradient" in card)
# GEOMETRY AND COMPOSITE ARE SEPARATE FILES ON PURPOSE, the same way
# lib/postedaudio.js is separate: a host embedding the in-post player needs
# band() to crop a poster and never composites anything, because it never
# posts. Merging them put 2 KB of canvas work on every feed page and blew
# verify_inline.py's embed ratchet, which is the job that ratchet has.
check("and lib/sharecard.js, which the feed DOES load, carries no compositor",
      "createRadialGradient" not in lib and "band" in lib)
# ONE COMPOSITE IN THE TREE. The accent wash is unique to the card and cheap to
# find, so it stands in for the whole composite: if it appears anywhere else,
# somebody has a second card builder and the two will drift the way the geometry
# did before this module existed. What is looked for is the wash itself: a
# radial gradient whose stops, within the next few lines, are the accent
# (124,92,255, or #7c5cff). Any radial gradient stood in for it until the glowing
# dot in the Pad's files (editor_export.js exportNib, after v328) drew two of a
# line's own ink, which is no card, and main went red on it.
_ACCENT = re.compile(r"rgba?\(\s*124\s*,\s*92\s*,\s*255|#7c5cff", re.I)
def _washes(text):
    return [m.start() for m in re.finditer(r"createRadialGradient\(", text)
            if _ACCENT.search(text[m.start():m.start() + 400])]
_copies = sorted(p.name for p in (ROOT / "skribl" / "static").rglob("*.js")
                 if _washes(p.read_text(encoding="utf-8"))
                 and "gifenc" not in p.name and "muxer" not in p.name)
check("and it is the only file that composites one",
      _copies == ["postedcard.js"], ", ".join(_copies))
check("the Pad builds its card through the module",
      "SkriblPostedCard" in post and "PC.build(" in post)
check("FLIP BUILDS ONE AT ALL — it never used to",
      "thumbnail" in flip and "PC.build(" in flip,
      "flip.js set no payload.thumbnail before this, so every Flip post "
      "unfurled, postered and tiled as the generic branded card")

for tpl, label in (("skribl_editor.html", "Pad"), ("skribl_flip.html", "Flip")):
    body = (ROOT / "skribl" / "templates" / "skribl" / tpl).read_text(encoding="utf-8")
    for mod in ("lib/sharecard.js", "lib/postedcard.js"):
        check(f"{label} loads {mod}", mod in body,
              "reading a global nothing loads is a silent fallback")
# A FACE MADE FROM A DRAWING YOU ALREADY HAVE (after v330, lib/faceframe.js)
# is posted with a card as an editor's post is, and that card is this
# module's composition too: the face maker builds it through the module, and
# the macro that loads the maker loads the module and its geometry.
faceframe = (ROOT / "skribl" / "static" / "lib" / "faceframe.js").read_text(encoding="utf-8")
face_macro = (ROOT / "skribl" / "templates" / "skribl" / "_skribl_face.html").read_text(encoding="utf-8")
_maker = face_macro[face_macro.find("macro skribl_face_maker_assets"):]
_maker = _maker[:_maker.find("endmacro")]
check("a face made from a drawing builds its card through the module",
      "SkriblPostedCard" in faceframe and "PC.build(" in faceframe)
# ...AND ITS SMALL ONE (the speed check, Nov 29): a face is shown at a few
# dozen pixels, from /s/<id>/poster?w=s, so the face maker makes the card's
# small one through the same module and the profile sends it.
_profile_js = (ROOT / "social" / "static" / "profile.js").read_text(encoding="utf-8")
check("and its small one through the module (cards(): buildPair), which the profile sends as thumbnailSmall",
      "PC.buildPair(" in faceframe and "cards: cards" in faceframe and "F.cards(" in _profile_js
      and "made.thumbnailSmall = " in _profile_js)
check("and the face maker's macro loads the module and its geometry",
      "lib/postedcard.js" in _maker and "lib/sharecard.js" in _maker, _maker[:200])
inline_macro = (ROOT / "skribl" / "templates" / "skribl"
                / "_skribl_inline_player.html").read_text(encoding="utf-8")
check("the in-post embed loads the geometry but NOT the compositor",
      "lib/sharecard.js" in inline_macro and "lib/postedcard.js" not in inline_macro,
      "a feed page has no drawing to composite")

# ---- and now the round trip ------------------------------------------------
with sync_playwright() as sp:
    b = sp.chromium.launch()

    # PAD ---------------------------------------------------------------------
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/skribl-pad")
    pg.evaluate("() => localStorage.clear()")
    box = pg.locator("#canvas").bounding_box()
    pg.mouse.move(box["x"] + 120, box["y"] + 120)
    pg.mouse.down()
    for i in range(24):
        pg.mouse.move(box["x"] + 120 + i * 14, box["y"] + 120 + (i % 6) * 22)
        pg.wait_for_timeout(30)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    pg.click("#recordBtn")
    pg.wait_for_timeout(400)
    pg.click("#postBtn")
    pg.wait_for_timeout(1000)
    pg.fill("#postTitleInput", "Pad card fixture")
    posted = browsing.submit_post(pg)
    pad_url = posted["url"]
    pg.close()
    pad_id = re.search(r"/s/([A-Za-z0-9_-]+)", pad_url).group(1) if pad_url else None
    check("a Pad Skribl was posted (fixture)", bool(pad_id),
          str(pad_url) if pad_id else f"POST {posted['status']}; sheet says {posted['label']!r}; console {posted['console']}")

    # FLIP --------------------------------------------------------------------
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/flip")
    box = pg.locator("#pad").bounding_box()
    pg.mouse.move(box["x"] + 70, box["y"] + 70)
    pg.mouse.down()
    for i in range(20):
        pg.mouse.move(box["x"] + 70 + i * 13, box["y"] + 70 + (i % 5) * 26, steps=2)
    pg.mouse.up()
    pg.wait_for_timeout(300)
    pg.click("#postBtn")
    pg.wait_for_timeout(600)
    pg.fill("#postTitleInput", "Flip card fixture")
    pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postWatchBtn", state="visible", timeout=25000)
    flip_url = pg.evaluate("() => (SkriblPosted.list()[0] || {}).url || ''")
    pg.close()
    flip_id = re.search(r"/s/([A-Za-z0-9_-]+)", flip_url).group(1) if flip_url else None
    check("a Flip Skribl was posted (fixture)", bool(flip_id), str(flip_url))

    # FLIP ON A PHONE, at 3x (its own DPR is 2 at most): the sharp one is
    # drawn at the screen's sharpness, not the page's (flip.js sharpScale).
    ctx = b.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/flip")
    box = pg.locator("#pad").bounding_box()
    pg.mouse.move(box["x"] + 40, box["y"] + 60)
    pg.mouse.down()
    for i in range(20):
        pg.mouse.move(box["x"] + 40 + i * 12, box["y"] + 60 + (i % 5) * 30, steps=2)
    pg.mouse.up()
    pg.wait_for_timeout(300)
    phone_page = pg.evaluate("() => [CW, CH, DPR]")
    pg.click("#postBtn")
    pg.wait_for_timeout(600)
    pg.fill("#postTitleInput", "Flip on a phone fixture")
    pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postWatchBtn", state="visible", timeout=25000)
    phone_url = pg.evaluate("() => (SkriblPosted.list()[0] || {}).url || ''")
    ctx.close()
    phone_id = re.search(r"/s/([A-Za-z0-9_-]+)", phone_url).group(1) if phone_url else None
    check("a Flip Skribl was posted from a phone (fixture)", bool(phone_id), str(phone_url))
    check("no page errors in either editor", not errs, "; ".join(errs[:2]))
    b.close()

if not (pad_id and flip_id):
    print("\n" + "=" * 62 + f"\n{sum(1 for ok, _ in results if ok)}/{len(results)} passed")
    sys.exit(1)

for pid, label in ((pad_id, "Pad"), (flip_id, "Flip")):
    body, landed = card_of(pid)
    # THE REGRESSION, stated as bluntly as it can be: a post whose card route
    # redirects to og-card.png has no card of its own, and its drawing appears
    # nowhere a reader looks first.
    check(f"a {label} post's card is its own drawing, not the branded fallback",
          body != GENERIC and "og-card" not in landed,
          f"served {len(body):,} B from {landed}")
    # 1200x630 is load-bearing, not decoration: inlineplayer.css crops the
    # poster by fractions of exactly that, so a card of another size would put
    # the wordmark back in frame on every feed post. Read through Pillow because
    # the format is no longer fixed — the builder encodes both ways and keeps
    # the smaller, so a card may be PNG or JPEG.
    try:
        from PIL import Image
        size = Image.open(io.BytesIO(body)).size
        fmt = Image.open(io.BytesIO(body)).format
    except Exception as exc:
        size, fmt = None, f"unreadable ({exc})"
    check(f"the {label} card is the 1200x630 the crop assumes",
          size == (1200, 630), f"{size} ({fmt})")

    # THE RATCHET THAT WOULD HAVE CAUGHT THIS. The card is the IDLE COST OF
    # EVERY POST IN A FEED — the in-post player's poster — so its weight is a
    # product constraint, not a detail. A line-art card was 451,824 B until the
    # builder stopped choosing PNG on a rule that had gone wrong (see the note
    # at the encoder); a screenful of twelve was over five megabytes to show
    # twelve thumbnails. Pinned well above what a real drawing costs and far
    # below what the old rule produced, so a return to it fails here.
    check(f"the {label} card is not enormous",
          len(body) <= 200_000,
          f"{len(body):,} B — the poster of every post in a feed")

    # THE SMALL ONE (the speed check, Nov 29): each editor posts the card at
    # half its size beside it (lib/postedcard.js buildPair), for a face, a
    # drawn comment's still and an Activity row, which show it at a few dozen
    # pixels (/s/<id>/poster?w=s). Read as the route serves it: 600x315, the
    # card itself drawn down (the mean difference from Pillow's own downscale
    # of the served card, per channel, a few levels at most: two resamplers
    # and a JPEG apart), and lighter than the card.
    sbody, slanded = get(BASE + "/s/" + pid + "/poster?w=s")
    try:
        from PIL import Image, ImageChops, ImageStat
        simg = Image.open(io.BytesIO(sbody)).convert("RGB")
        ssize = simg.size
        down = Image.open(io.BytesIO(body)).convert("RGB").resize((600, 315), Image.LANCZOS)
        sdiff = max(ImageStat.Stat(ImageChops.difference(simg, down)).mean) if ssize == (600, 315) else None
    except Exception as exc:
        ssize, sdiff = f"unreadable ({exc})", None
    check(f"the {label} post carries its small one: 600x315, the card drawn down, and lighter than the card",
          ssize == (600, 315) and sdiff is not None and sdiff <= 6 and len(sbody) < len(body),
          f"{ssize}, mean difference {sdiff if sdiff is None else round(sdiff, 2)} levels, {len(sbody):,} B"
          f" against the card's {len(body):,} B, from {slanded}")

    # THE SHARP ONE (the owner, Dec 13: "The resolution on the feed images is
    # poor compared to what they actually look like"): each editor posts the
    # drawing alone beside its card (lib/postedcard.js sharp), from the same
    # flat, which the feed rests on whole (/s/<id>/poster?w=l). Read as the
    # route serves it: of the drawing's own shape, at most 1600 pixels on its
    # long side and more than the card gives the drawing each way, a WebP or
    # a JPEG; drawn down to the card's plate it is the card's drawing (inside
    # the plate's round corners, a few levels apart: two encoders and two
    # resamplers); and kept beside the drawing, never in it.
    lbody, llanded = get(BASE + "/s/" + pid + "/poster?w=l")
    env = json.loads(get(BASE + "/api/skribls/" + pid)[0])
    cs = (env.get("skribl") or {}).get("canvasSize") or {}
    cw, ch = cs.get("cssWidth") or 0, cs.get("cssHeight") or 0
    try:
        from PIL import Image, ImageChops, ImageStat
        limg = Image.open(io.BytesIO(lbody))
        lfmt, lsize = limg.format, limg.size
        k = min(1092 / cw, 492 / ch)
        dw, dh = int(cw * k + 0.5), int(ch * k + 0.5)
        dx, dy = int((1200 - dw) / 2 + 0.5), int((546 - dh) / 2 + 0.5)
        cimg = Image.open(io.BytesIO(body)).convert("RGB")
        inset = 24          # inside the plate's round corners (18) and its hairline
        mine = limg.convert("RGB").resize((dw, dh), Image.LANCZOS).crop((inset, inset, dw - inset, dh - inset))
        theirs = cimg.crop((dx + inset, dy + inset, dx + dw - inset, dy + dh - inset))
        ldiff = max(ImageStat.Stat(ImageChops.difference(mine, theirs)).mean)
    except Exception as exc:
        lfmt, lsize, ldiff, dw, dh = f"unreadable ({exc})", None, None, 0, 0
    lw, lh = lsize or (0, 0)
    _own = max(cw, ch) * (cs.get("dpr") or 1)       # the drawing's own pixels on its long side
    check(f"the {label} post carries its sharp one at ?w=l: of the drawing's shape, at most 1600 on its long side and"
          " never drawn up past the drawing's own pixels, more than the card gives the drawing each way, a WebP or a JPEG",
          lfmt in ("WEBP", "JPEG") and cw and ch and abs(lw - lh * cw / ch) <= 1.5 and max(lw, lh) <= min(1600, _own)
          and lw > dw and lh > dh,
          f"{lfmt} {lsize} for a {cw}x{ch} drawing at {cs.get('dpr')}x (the card's {dw}x{dh}), {len(lbody):,} B"
          f" from {llanded}")
    check(f"...the {label} card's own drawing: drawn down to the card's plate, it matches it (inside the round corners)",
          ldiff is not None and ldiff <= 8, f"mean difference {ldiff if ldiff is None else round(ldiff, 2)} levels")
    check(f"...and kept beside the {label} drawing, never in it: the drawing as served holds no thumbnailLarge",
          "skribl" in env and "thumbnailLarge" not in env["skribl"], sorted(k for k in env.get("skribl", {}) if "humb" in k))

# FLIP ON A PHONE draws it at the screen's sharpness (flip.js sharpScale: up to
# 1600 on the long side, its DPR at most), not as its page's own 531x944.
if phone_id:
    pbody, _ = get(BASE + "/s/" + phone_id + "/poster?w=l")
    try:
        from PIL import Image
        psize = Image.open(io.BytesIO(pbody)).size
    except Exception as exc:
        psize = f"unreadable ({exc})"
    _pw, _ph, _pdpr = phone_page
    _want = min(1600 / max(_pw, _ph), _pdpr)
    check("Flip on a phone draws its sharp one at the screen's sharpness, not its page's: its page times its DPR, up"
          " to 1600 on the long side",
          isinstance(psize, tuple) and _want > 1 and abs(max(psize) - int(max(_pw, _ph) * _want)) <= 1,
          f"{psize} for a {_pw}x{_ph} page at DPR {_pdpr} (want {int(_pw * _want)}x{int(_ph * _want)})")

# The two cards must not be the same image — the same drawing composited twice
# would mean one of the fixtures did not reach the builder.
pad_bytes, _ = card_of(pad_id)
flip_bytes, _ = card_of(flip_id)
check("the two cards carry different drawings",
      pad_bytes != flip_bytes,
      "identical bytes would mean one fixture's flat canvas never arrived")

# THE POSTER IS NOT THE CARD. The card is what a link unfurls with, and for a
# post that carries no thumbnail the right unfurl is the branded card. The
# POSTER is what the in-post player and the library tile show idle, cropped to
# the drawing's band — and cropped, the branded card is a fragment of a
# wordmark and a tagline over a post that is not about either (v287 audit
# SK-BUG-006). So the two are separate routes with separate fallbacks, and the
# poster's is a blank canvas. Read through the URL the feed's markup actually
# renders, so the assertion follows the mechanism and not a path typed here.
feed_html = urllib.request.urlopen(BASE + "/feed", timeout=20).read().decode()
_m = re.search(r'class="skribl-inline-poster"\s+src="([^"]+)"', feed_html)
check("the feed's in-post markup renders a poster src", bool(_m), feed_html[:80])
POSTER_TPL = _m.group(1) if _m else "/s/__ID__/card.png"


def poster_of(pid):
    """The bytes the in-post poster actually serves, and where it landed."""
    return get(BASE + POSTER_TPL.replace("__ID__", pid))


for pid, label in ((pad_id, "Pad"), (flip_id, "Flip")):
    pb, landed = poster_of(pid)
    check(f"a {label} post's poster is its drawing — the same bytes its card serves",
          pb == card_of(pid)[0] and "og-card" not in landed,
          f"{len(pb):,} B from {landed}")

# A post with NO thumbnail: created through the API, which is how a host that
# posts server-side creates one, and how every harness fixture that skips the
# composer's post-time work creates one.
_pts = [{"x": 90 + i * 24, "y": 300, "color": "#ffffff", "size": 16, "t": i * 46,
         "erase": False, "start": i == 0} for i in range(26)]
_body = {"title": "No-thumbnail fixture", "visibility": "public", "version": 2,
         "schemaVersion": 2, "playbackMode": "flip", "fps": 6,
         "frames": [{"strokes": _pts, "strokeGroups": [26], "draw": True}],
         "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
_req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_body).encode(),
                              headers={"Content-Type": "application/json"})
bare_id = json.loads(urllib.request.urlopen(_req, timeout=20).read().decode()).get("id")
check("a post with no thumbnail was created through the API (fixture)", bool(bare_id))
if bare_id:
    _cb, _cl = card_of(bare_id)
    check("its CARD still falls back to the branded image — that is the right unfurl",
          _cb == GENERIC and "og-card" in _cl, _cl)
    _pb, _pl = poster_of(bare_id)
    check("its POSTER does NOT land on the branded card",
          "og-card" not in _pl and _pb != GENERIC, f"landed on {_pl}")
    check("...and is not anyone's drawing either: a blank canvas, and a small one",
          _pb != pad_bytes and _pb != flip_bytes and 0 < len(_pb) < 2_000,
          f"{len(_pb):,} B")
    _sb, _sl = get(BASE + "/s/" + bare_id + "/poster?w=s")
    check("...and its small one (?w=s) lands where its poster does: the same blank",
          _sl == _pl and _sb == _pb, f"landed on {_sl}")

# A POST MADE PART-WAY THROUGH ITS REPLAY CARRIES THE WHOLE DRAWING (the
# owner, after v326: Bloom rested in the Gallery as an empty square, and drew
# itself when tapped). The Pad's card is its canvas flattened at post time,
# and a replay running or paused part-way has that canvas cleared and half
# redrawn, so the card was a picture of the replay so far. Driven the way it
# happens: draw, press Play, stop part-way (paused, the same canvas as
# running, held still for the measure), post. The served card is compared
# with the card the same drawing makes at rest and with the empty card its
# ground alone makes, both built by the same builder in the same page before
# Play was pressed: the posted card has to be the drawing, not the ground.
print("\nA POST MADE PART-WAY THROUGH ITS REPLAY")
_CMP = """async ([a, b, c]) => {
  const px = src => new Promise(ok => { const im = new Image(); im.onload = () => {
    const cv = document.createElement('canvas'); cv.width = 300; cv.height = 158;
    const g = cv.getContext('2d'); g.drawImage(im, 0, 0, 300, 158); ok(g.getImageData(0, 0, 300, 158).data); };
    im.onerror = () => ok(null); im.src = src; });
  const [A, B, C] = await Promise.all([px(a), px(b), px(c)]);
  if (!A || !B || !C) return null;
  const d = (x, y) => { let s = 0; for (let i = 0; i < x.length; i += 4) s += Math.abs(x[i] - y[i]) + Math.abs(x[i + 1] - y[i + 1]) + Math.abs(x[i + 2] - y[i + 2]); return s / (x.length / 4); };
  return { posted: Math.round(d(A, B) * 10) / 10, empty: Math.round(d(C, B) * 10) / 10 }; }"""
with sync_playwright() as sp:
    b = sp.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/skribl-pad")
    pg.evaluate("() => localStorage.clear()")
    box = pg.locator("#canvas").bounding_box()
    for row in range(4):
        pg.mouse.move(box["x"] + 80, box["y"] + 90 + row * 110)
        pg.mouse.down()
        for i in range(30):
            pg.mouse.move(box["x"] + 80 + i * 22, box["y"] + 90 + row * 110 + (i % 5) * 14)
            pg.wait_for_timeout(30)
        pg.mouse.up()
    pg.wait_for_timeout(400)
    pg.click("#recordBtn")
    pg.wait_for_timeout(400)
    _rest = pg.evaluate("""() => { const f = window.skriblPreviewCanvas(), e = document.createElement('canvas');
        e.width = f.width; e.height = f.height; const g = e.getContext('2d');
        g.fillStyle = (typeof bgColor !== 'undefined' && bgColor) || '#0d0f14'; g.fillRect(0, 0, e.width, e.height);
        return [SkriblPostedCard.build(f), SkriblPostedCard.build(e)]; }""")
    pg.click("#playBtn")
    pg.wait_for_timeout(250)
    _part = pg.evaluate("() => { pausePlayback(); return { playing: playing, paused: playPaused }; }")
    pg.click("#postBtn")
    pg.wait_for_timeout(800)
    pg.fill("#postTitleInput", "Posted part-way through its replay")
    _posted = browsing.submit_post(pg)
    _mid_id = re.search(r"/s/([A-Za-z0-9_-]+)", _posted["url"] or "")
    check("a Pad Skribl was posted with its replay paused part-way (fixture)",
          bool(_mid_id) and _part == {"playing": True, "paused": True},
          f"{_posted.get('url')}; replay {_part}")
    _cmp = pg.evaluate(_CMP, [BASE + "/s/" + _mid_id.group(1) + "/card.png", _rest[0], _rest[1]]) if _mid_id else None
    check("...and its card is the whole drawing, as it is at rest, not the replay so far",
          bool(_cmp) and _cmp["empty"] > 1 and _cmp["posted"] < _cmp["empty"] / 4,
          f"{_cmp} -- the mean step from the card at rest to the posted one, and to the "
          f"card of the ground alone; a posted card near the empty one is Bloom's empty square")
    check("no page errors posting part-way", not errs, "; ".join(errs[:2]))
    b.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
