"""Blooby's card's picture, made by the Pad itself (first.py: the site makes
Blooby's own account and his card on its own, on the server, where nothing
paints a drawing; a post's still is the card the Pad paints when it posts).

Opens the real Pad (Skribl's /skribl-pad) in Chromium, loads the card's
drawing (the site's own copy, social/static/brand/blooby-card.json) with the Pad's own
loadSkribl, and keeps what the Pad would post as its card: lib/postedcard.js
built from the finished drawing (window.skriblPreviewCanvas). Written to
social/static/brand/blooby-card.<png|jpg>, whichever the module chose.

usage: python3 harness/tools/make_blooby_card.py BASE_URL
       (a running demo server, e.g. http://localhost:5001)
"""
import base64
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "social", "static", "brand", "blooby-card.json")
OUT = os.path.join(ROOT, "social", "static", "brand", "blooby-card")


def main(base):
    body = json.load(open(SRC, encoding="utf-8"))
    payload = body.get("payload", body)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto(base.rstrip("/") + "/skribl-pad")
        pg.wait_for_function("() => typeof loadSkribl === 'function' && !!window.SkriblPostedCard"
                             " && typeof window.skriblPreviewCanvas === 'function'", timeout=30000)
        pg.evaluate("(d) => loadSkribl(d)", payload)
        pg.wait_for_timeout(3000)
        url = pg.evaluate("() => window.SkriblPostedCard.build(window.skriblPreviewCanvas())")
        b.close()
    if not url or not url.startswith("data:image/"):
        raise SystemExit(f"the Pad made no card: {str(url)[:80]!r}")
    kind = url[len("data:image/"):url.index(";")]
    ext = {"jpeg": "jpg"}.get(kind, kind)
    for old in ("png", "jpg", "webp"):
        if os.path.exists(OUT + "." + old) and old != ext:
            os.remove(OUT + "." + old)
    data = base64.b64decode(url.split(",", 1)[1])
    with open(OUT + "." + ext, "wb") as fh:
        fh.write(data)
    print(f"{OUT}.{ext}: {len(data)} bytes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5001")
