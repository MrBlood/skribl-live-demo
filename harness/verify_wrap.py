#!/usr/bin/env python3
"""Wrap, a moment: what shows before Play, chosen on the Post sheet.

THE OWNER, Dec 1: "We should allow the artist to wrap their art. Wrapping
means choose the art that shows on the page before play is pushed"; Dec 2,
the mock's A (DECISIONS.md, "Wrap, mocked", answer 1): a Wrap row under the
sheet's picture, a slider through the replay with a step of one line each way
on the Pad, the pages in a strip on Flip, and the big picture is the wrap.

WHAT IS ASKED, AND HOW IT IS READ
  * THE PAD'S ROW: shown, its slider one step a line, standing on the end and
    saying "The finished drawing"; moved, the post's picture is the drawing as
    it stood (its ink, read from the sheet's picture, under the end's), the
    words say where in its time, and the drawing behind the sheet is still
    whole (the canvas's ink, before and after); the step back and on move one
    line, the step back stops at the first line.
  * A NEW DRAWING, DRAWN THERE (the owner, Dec 12): the same on lines drawn
    on the Pad, not laid in: the moment from the sheet's first open, and the
    post's card the moment (a drawing's base decoded before it is asked for).
  * IT IS POSTED: the payload carries `wrap: { at }`, the points of the lines
    chosen, and its share card is the moment (pixels apart from the card of
    a post of the end; the card's own frame is the same ink, so ink alone
    could not tell them apart);
    left on the end, no `wrap` at all, so a post made without a choice is the
    post it always was.
  * THE LINK PAGE RESTS ON IT: the /s/ player's canvas at rest holds the
    moment's ink, not the end's; Play still draws from the first line, and
    the end is whole.
  * FLIP'S ROW: a tile a page; the poster page chosen until a tap; a tap on
    another page makes the picture that page, and the post carries
    `wrap: { page }`; the poster page tapped again carries none. The /s/
    player rests on the chosen page (which page it painted, read from it).
  * THE RULE: a wrap that is not a page of the Flip is no wrap; the link
    page rests on the poster page for it (posted as such, read from the page).

A FACE has no Wrap row (its picture is the face): not driven here; the
template renders the row only with wrap_row, which the face's include leaves
false (skribl_editor.html).
"""
import base64
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)
PART = [p for p in (os.environ.get("WRAP_PART") or "").split(",") if p]


def part(name):
    return not PART or name in PART


try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence Wrap works.")
    raise SystemExit(77)
import browsing  # noqa: E402

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
CAT = json.loads((DEMOS / "cat.json").read_text())
WAVE = DEMOS / "flip-wave.json"

# The ink on a picture: pixels darker than the paper by a clear margin.
INK = """(src) => new Promise(res => { const im = new Image(); im.onload = () => {
  const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
  const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height);
  const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
  for (let i = 0; i < d.length; i += 4) if (d[i] + d[i + 1] + d[i + 2] < 420) n++;
  res(n); }; im.onerror = () => res(-1); im.src = src; })"""
CANVAS_INK = """(sel) => { const cv = document.querySelector(sel); const c = document.createElement('canvas');
  c.width = 200; c.height = Math.round(200 * cv.height / cv.width); const x = c.getContext('2d');
  x.drawImage(cv, 0, 0, c.width, c.height); const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 128 && d[i] + d[i + 1] + d[i + 2] < 420) n++; return n; }"""


def goto(pg, path):
    browsing.goto(pg, BASE, path)
    pg.wait_for_timeout(900)
    pg.evaluate("() => { window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide(); }")


def payload_of(public_id):
    with urllib.request.urlopen(f"{BASE}/api/skribls/{public_id}", timeout=20) as r:
        body = json.loads(r.read())
    return body.get("skribl") or body


# How many of two pictures' pixels differ by a clear margin, both drawn 200 wide.
DIFF = """([a, b]) => Promise.all([a, b].map(src => new Promise(res => { const im = new Image();
  im.onload = () => { const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
    const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height); res(x.getImageData(0, 0, c.width, c.height).data); };
  im.onerror = () => res(null); im.src = src; }))).then(([p, q]) => { if (!p || !q || p.length !== q.length) return -1; let n = 0;
  for (let i = 0; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 60) n++;
  return n; })"""


def card_diff(pg, a, b):
    return pg.evaluate(DIFF, [f"{BASE}/s/{a}/card.png", f"{BASE}/s/{b}/card.png"])


def post(pg, title):
    """Posts, and answers the new post's id, as the server said it."""
    pg.fill("#postTitleInput", title)
    with pg.expect_response(lambda r: r.request.method == "POST" and "/api/skribls" in r.url, timeout=30000) as got:
        pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postDone:not([hidden])", timeout=30000)
    pg.wait_for_timeout(300)
    try:
        body = got.value.json()
    except Exception:
        return None
    return body.get("id") or body.get("public_id")


def open_pad(b):
    ctx = b.new_context(**PHONE)
    pg = ctx.new_page()
    goto(pg, "/skribl-pad")
    pg.evaluate("(d) => loadSkribl(d)", CAT)
    pg.wait_for_timeout(1200)
    pg.click("#postBtn")
    pg.wait_for_selector("#postSheet", state="visible")
    pg.wait_for_timeout(700)
    return ctx, pg


def set_range(pg, v):
    pg.evaluate("(v) => { const r = document.getElementById('postWrapRange'); r.value = String(v);"
                " r.dispatchEvent(new Event('input', { bubbles: true })); }", v)
    pg.wait_for_timeout(250)


def row(pg):
    return pg.evaluate("""() => ({ shown: !document.getElementById('postWrap').hidden,
      scrub: !document.getElementById('postWrapScrub').hidden, pages: !document.getElementById('postWrapPages').hidden,
      min: +postWrapRange.min, max: +postWrapRange.max, val: +postWrapRange.value,
      back: postWrapBack.disabled, on: postWrapOn.disabled, hint: postWrapHint.textContent,
      src: document.getElementById('postPreviewImg').src, wrapAt: wrapAt, n: strokes.length,
      lines: strokes.filter((p, i) => i === 0 || p.start).length })""")


with sync_playwright() as p:
    b = p.chromium.launch()

    if part("pad"):
        print("\nTHE PAD: the row, the picture, the post, the link page")
        ctx, pg = open_pad(b)
        r0 = row(pg)
        end_ink = pg.evaluate(INK, r0["src"])
        canvas0 = pg.evaluate(CANVAS_INK, "#canvas")
        r0s = {k: v for k, v in r0.items() if k != "src"}
        check("the Pad's Post sheet shows the Wrap row: a slider with a step a line, standing on the end, saying so",
              r0["shown"] and r0["scrub"] and not r0["pages"] and r0["min"] == 1 and r0["max"] == r0["lines"]
              and r0["val"] == r0["max"] and r0["on"] and not r0["back"] and r0["hint"].startswith("The finished drawing")
              and r0["wrapAt"] == 0, r0s)
        k = round(r0["max"] * 0.55)
        set_range(pg, k)
        pg.wait_for_timeout(400)
        r1 = row(pg)
        mid_ink = pg.evaluate(INK, r1["src"])
        canvas1 = pg.evaluate(CANVAS_INK, "#canvas")
        check("moved, the sheet's picture is the drawing as it stood (less ink than the end's), the words say where in"
              " its time, and the drawing behind the sheet is still whole",
              0 < mid_ink < end_ink * 0.97 and r1["src"] != r0["src"] and " of " in r1["hint"] and r1["wrapAt"] > 0
              and abs(canvas1 - canvas0) <= max(3, canvas0 * 0.01),
              {"end_ink": end_ink, "mid_ink": mid_ink, "hint": r1["hint"], "wrapAt": r1["wrapAt"],
               "canvas": [canvas0, canvas1]})
        pg.click("#postWrapBack")
        pg.wait_for_timeout(250)
        r2 = row(pg)
        set_range(pg, 1)
        r3 = row(pg)
        check("the step back moves one line; at the first line it stops",
              r2["val"] == k - 1 and r3["val"] == 1 and r3["back"] and not r3["on"], {"k": k, "after back": r2["val"],
                                                                                    "at one": [r3["val"], r3["back"]]})
        set_range(pg, k)
        pid = post(pg, "Wrapped at a moment")
        ctx.close()
        pay = payload_of(pid) if pid else {}
        ctx, pg = open_pad(b)   # the end, left as it is
        pid_end = post(pg, "Left on the end")
        pay_end = payload_of(pid_end) if pid_end else {}
        cd = card_diff(pg, pid, pid_end) if pid and pid_end else -1
        ctx.close()
        starts = [i for i, s in enumerate(CAT["frames"][0]["strokes"]) if i == 0 or s.get("start")]
        check("posted, the payload carries wrap.at, the points of the lines chosen, and its card is the moment (not the"
              " card of a post left on the end, which carries no wrap at all)",
              pay.get("wrap") == {"at": starts[k]} and "wrap" not in pay_end and cd > 40,
              {"wrap": pay.get("wrap"), "want": starts[k], "end's": pay_end.get("wrap"), "card pixels apart": cd})
        if pid and pid_end:
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            rest = {}
            for name, i in (("moment", pid), ("end", pid_end)):
                pg.goto(f"{BASE}/s/{i}")
                pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
                pg.wait_for_timeout(800)
                rest[name] = pg.evaluate(CANVAS_INK, "#canvas")
            pg.goto(f"{BASE}/s/{pid}")
            pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
            pg.wait_for_timeout(600)
            pg.click("#playerPlayBtn")
            pg.wait_for_timeout(150)
            start = pg.evaluate(CANVAS_INK, "#canvas")
            pg.evaluate("() => window.__skriblPlayerSeek(1)")
            pg.wait_for_timeout(900)
            done = pg.evaluate(CANVAS_INK, "#canvas")
            ctx.close()
            check("the link page rests on the moment (its ink under the end's), Play draws it from the first line,"
                  " and its end is whole",
                  0 < rest["moment"] < rest["end"] * 0.97 and start < rest["moment"] * 0.5
                  and abs(done - rest["end"]) <= max(5, rest["end"] * 0.03),
                  {"rest": rest, "after Play": start, "at the end": done})

    if part("fresh"):
        # A NEW DRAWING, DRAWN THERE (the owner, Dec 12, of Add to your post: "Trying to show a diff spot and image
        # doesn't change", until Add, Edit and Add again). The section above lays its drawing in with loadSkribl,
        # which decodes the base a moment is painted on; a drawing made on the Pad has a base too (its first stroke
        # keeps the empty canvas as one) and nothing decoded it, so the moment fell back to the finished drawing,
        # on the sheet and on the post's card (editor_post.js baseDecoded). Drawn here as a person draws, the same
        # three lines twice: one posted at its first line, one left on the end.
        print("\nA NEW DRAWING, DRAWN THERE: the moment from the sheet's first open, and on the post's card")

        def fresh_pad():
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            goto(pg, "/skribl-pad")
            cv = pg.locator("#canvas").bounding_box()
            for x0, y0, x1, y1 in ((0.2, 0.2, 0.8, 0.25), (0.2, 0.5, 0.8, 0.55), (0.2, 0.8, 0.8, 0.85)):
                pg.mouse.move(cv["x"] + cv["width"] * x0, cv["y"] + cv["height"] * y0)
                pg.mouse.down()
                for i in range(1, 13):
                    pg.mouse.move(cv["x"] + cv["width"] * (x0 + (x1 - x0) * i / 12),
                                  cv["y"] + cv["height"] * (y0 + (y1 - y0) * i / 12))
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_timeout(250)
            pg.wait_for_timeout(400)
            pg.click("#recordBtn")   # Done, as a person ends the take; then the post's button
            pg.wait_for_timeout(500)
            pg.click("#postBtn")
            pg.wait_for_selector("#postSheet", state="visible")
            pg.wait_for_timeout(700)
            return ctx, pg

        # Its lines are the Pad's own purple, which INK (dark ink) does not count: here a line is any pixel
        # apart from the picture's commonest colour, its paper.
        LINES = """(src) => new Promise(res => { const im = new Image(); im.onload = () => {
          const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
          const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height);
          const d = x.getImageData(0, 0, c.width, c.height).data, seen = new Map(); let best = null, most = 0;
          for (let i = 0; i < d.length; i += 4) { const k = d[i] + ',' + d[i + 1] + ',' + d[i + 2], n = (seen.get(k) || 0) + 1;
            seen.set(k, n); if (n > most) { most = n; best = [d[i], d[i + 1], d[i + 2]]; } }
          let n = 0;
          for (let i = 0; i < d.length; i += 4) if (Math.abs(d[i] - best[0]) + Math.abs(d[i + 1] - best[1]) + Math.abs(d[i + 2] - best[2]) > 90) n++;
          res(n); }; im.onerror = () => res(-1); im.src = src; })"""
        ctx, pg = fresh_pad()
        f0 = row(pg)
        f_end = pg.evaluate(LINES, f0["src"])
        set_range(pg, 1)
        pg.wait_for_timeout(400)
        f1 = row(pg)
        f_one = pg.evaluate(LINES, f1["src"])
        check("a drawing made on the Pad, its sheet just opened: the slider moved to the first line, the picture is"
              " the drawing as it stood then (one line's ink of three), not the finished drawing",
              f0["lines"] == 3 and f1["src"] != f0["src"] and 0 < f_one < f_end * 0.6 and f1["wrapAt"] > 0,
              {"lines": f0["lines"], "end_ink": f_end, "first_line_ink": f_one, "hint": f1["hint"],
               "wrapAt": f1["wrapAt"]})
        fid = post(pg, "Drawn there, wrapped at its first line")
        ctx.close()
        ctx, pg = fresh_pad()
        fid_end = post(pg, "Drawn there, left on the end")
        fcd = card_diff(pg, fid, fid_end) if fid and fid_end else -1
        ctx.close()
        fpay = payload_of(fid) if fid else {}
        check("...posted, it carries the moment and its card is the moment (pixels apart from the same lines' card"
              " left on the end)", bool(fpay.get("wrap", {}).get("at")) and fcd > 40,
              {"wrap": fpay.get("wrap"), "card pixels apart": fcd})

    if part("flip"):
        print("\nFLIP: the strip, the picture, the post, the link page")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/flip")
        pg.set_input_files("#draftInput", str(WAVE))
        pg.wait_for_timeout(1200)
        n = pg.evaluate("() => frames.length")
        pg.click("#postBtn")
        pg.wait_for_selector("#postSheet", state="visible")
        pg.wait_for_timeout(700)
        s0 = pg.evaluate("""() => ({ shown: !postWrap.hidden, scrub: !postWrapScrub.hidden, pages: !postWrapPages.hidden,
          tiles: postWrapPages.children.length, pressed: [...postWrapPages.children].map(b => b.getAttribute('aria-pressed')),
          poster: SkriblHold.posterOf(frames, null), src: postPreviewImg.src, hint: postWrapHint.textContent })""")
        pick = (s0["poster"] + 6) % n
        pg.locator(f"#postWrapPages .post-wrap-page[data-page='{pick}']").click()
        pg.wait_for_timeout(500)
        s1 = pg.evaluate("""(k) => ({ pressed: [...postWrapPages.children].map(b => b.getAttribute('aria-pressed')),
          src: postPreviewImg.src, hint: postWrapHint.textContent, wrap: wrapRaw(),
          want: (() => { const c = document.createElement('canvas'); c.width = CW; c.height = CH;
            drawFrameTo(c.getContext('2d'), frames[k]); return c.toDataURL('image/png'); })() })""", pick)
        check("Flip's Post sheet shows a tile a page, the poster page chosen; a tap makes the picture that page and"
              " says which",
              s0["shown"] and s0["pages"] and not s0["scrub"] and s0["tiles"] == n
              and s0["pressed"][s0["poster"]] == "true" and s1["pressed"][pick] == "true"
              and s1["pressed"].count("true") == 1 and s1["src"] == s1["want"] and s1["src"] != s0["src"]
              and s1["hint"].startswith(f"Page {pick + 1} of {n}") and s1["wrap"] == {"page": pick},
              {"tiles": s0["tiles"], "n": n, "poster": s0["poster"], "pick": pick, "hint": s1["hint"],
               "wrap": s1["wrap"], "picture is the page": s1["src"] == s1["want"]})
        pid = post(pg, "Wrapped on a page")
        ctx.close()
        pay = payload_of(pid) if pid else {}
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/flip")
        pg.set_input_files("#draftInput", str(WAVE))
        pg.wait_for_timeout(1200)
        pg.click("#postBtn")
        pg.wait_for_selector("#postSheet", state="visible")
        pg.wait_for_timeout(600)
        poster = pg.evaluate("() => SkriblHold.posterOf(frames, null)")
        pg.locator(f"#postWrapPages .post-wrap-page[data-page='{pick}']").click()
        pg.locator(f"#postWrapPages .post-wrap-page[data-page='{poster}']").click()
        pg.wait_for_timeout(300)
        back = pg.evaluate("() => wrapRaw()")
        pid_plain = post(pg, "Back on the poster page")
        ctx.close()
        pay_plain = payload_of(pid_plain) if pid_plain else {}
        check("posted, the payload carries wrap.page; the poster page tapped again is no wrap, and the post carries"
              " none", pay.get("wrap") == {"page": pick} and back is None and "wrap" not in pay_plain,
              {"wrap": pay.get("wrap"), "back on the poster": back, "plain's": pay_plain.get("wrap")})
        if pid:
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            pg.goto(f"{BASE}/s/{pid}")
            pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
            pg.wait_for_timeout(800)
            at = pg.evaluate("() => window.__skriblPlayerPage()")
            pg.goto(f"{BASE}/s/{pid_plain}")
            pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
            pg.wait_for_timeout(800)
            at_plain = pg.evaluate("() => window.__skriblPlayerPage()")
            ctx.close()
            check("the link page rests on the page the artist chose; without a wrap, on the poster page as before",
                  at == pick and at_plain == poster, {"rests on": at, "chosen": pick, "plain rests on": at_plain,
                                                     "poster": poster})

    if part("rule"):
        print("\nTHE RULE: a wrap that is not a page of the Flip is no wrap")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/flip")
        wave = json.loads(WAVE.read_text())
        got = {}
        for name, wrap in (("page 3", {"page": 3}), ("page 99", {"page": 99}), ("page -1", {"page": -1}),
                           ("page 1.5", {"page": 1.5}), ("page '3'", {"page": "3"})):
            body = dict(wave, wrap=wrap, title="A wrap " + name)
            pid = pg.evaluate("""(b) => fetch(SKRIBL_API_BASE, { method: 'POST', credentials: 'same-origin',
              headers: Object.assign({ 'Content-Type': 'application/json' },
                                     window.SKRIBL_CSRF_TOKEN ? { 'X-Skribl-CSRF': SKRIBL_CSRF_TOKEN } : {}),
              body: JSON.stringify(b) }).then(r => r.json()).then(d => d.id)""", body)
            pg.goto(f"{BASE}/s/{pid}")
            pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
            pg.wait_for_timeout(700)
            got[name] = pg.evaluate("() => window.__skriblPlayerPage()")
            goto(pg, "/flip")
        ctx.close()
        check("the link page rests on a wrap that is a page of the Flip, and on the poster page for one that is not",
              got == {"page 3": 3, "page 99": 0, "page -1": 0, "page 1.5": 0, "page '3'": 0}, got)

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
