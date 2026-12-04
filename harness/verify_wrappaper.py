#!/usr/bin/env python3
"""Wrap, step 2: wrapping paper, chosen on the Post sheet.

THE OWNER, Dec 1: "We should allow the artist to wrap their art", then
wrapping paper (DECISIONS.md, "Wrap, mocked", answer 2): under the sheet's
picture, "A moment | Wrapping paper"; with paper, a shelf of papers (the
ready-made ones first: Confetti, Stars, Plaid, drawn through the real Pad)
and See-through, an exact slider with its number, 0% solid. The paper is
stretched to the drawing's shape and lies over it until Play; it is never
part of the replay or the drawing.

WHAT IS ASKED, AND HOW IT IS READ
  * THE PAD'S SHEET: "A moment" chosen at first; "Wrapping paper" shows the
    shelf with a paper chosen and its words, the moment's slider stepping
    aside; a tile and See-through change the picture above (pixels apart),
    the number and the words; "A moment" takes the paper off (the picture
    as it was).
  * IT IS POSTED: the drawing carries `wrap.paper` ({ see, ready }) and not
    the paper's picture; /s/<id>/paper answers it, a picture the drawing's
    shape; its card is not the card of the same drawing unwrapped. Left on
    "A moment", no paper and no /s/<id>/paper.
  * THE LINK PAGE: the paper over the drawing at rest, painted (the point at
    the canvas's middle is the paper), its own box, as see-through as said;
    gone at Play, and at a scrub.
  * FLIP: the same row; posted, `wrap.paper`, and /s/<id>/paper.
  * WRAP IT AGAIN: ?wrap= opens on the post's paper as it is (the tile and
    the number); another paper saved is what the drawing carries; "A moment"
    saved takes the paper and /s/<id>/paper away.
  * ONE LINE, ONE PAGE (the owner's "Where", Dec 4: a one-line drawing and a
    sheet with no Wrap row, so no wrapping paper): a drawing of one line,
    drawn with the pen as the owner drew it, has the row on the Pad, on the
    Pad as the site's Draw opens it (compose) and on a Flip of one page, its
    Wrapping paper painted; the slider or the strip steps aside and the
    words ask nothing; Hearts is chosen, and posted, it is carried.
  * DRAFTS: a draft (a backup, Undo's snapshot: one document) keeps its
    paper by name and see-through, never its picture; a new drawing starts
    unwrapped; reopened, the paper and its number are back on the sheet.
  * YOURS AND NEW (signed out, this device): + opens the Pad in a layer over
    the sheet, the drawing faint under the pen, its pill "Wrapping paper",
    whole; Use this paper brings back New, the paper alone (none of the
    drawing's dark lines in its picture), in ONE TAP (the owner's A, Dec 3):
    mid-take the take's button is Use this paper with the check, "plays"
    steps aside on a phone, the close button keeps its air at 402 and at
    320, and the Pad's own Post sheet never opens, no "Saved" toast, the
    take over once the layer has gone; a take ended another way, the
    header's Use this paper does the same. Save to your papers keeps it on
    the device and a draft names it; Draw
    on it on a ready-made paper puts that paper under the pen and makes a
    new one; after a reload it is on the shelf, and a post in it carries
    it. Flip: the same.
  * DELETE (the owner's A, Dec 3): only for one of Yours, after Draw on it,
    painted as the drafts sheet's Delete (read against one made here). It
    asks once, on itself; a tap elsewhere puts it back (dispatched as an
    iPhone makes it, focus staying: Chromium's click would move focus and
    put it back anyway), and so does focus leaving it; the second tap
    deletes it, the shelf back on Confetti, and a post made in it keeps
    its paper.
  * THE SHELF (the owner's yes, Dec 3): six ready-made papers, Blooby
    stars, Hearts and Kraft with string after Plaid, the same six in the
    server's READY_PAPERS (wrapping.py), the sheet's tiles and the module,
    each chosen; each group's name whole at seven scrolls wherever its
    group has room; the sheet's picture the drawing's shape past its cap,
    centred, no strip of the drawing's ground at a side, on a phone and a
    desk.
  * YOURS WITH THE ACCOUNT (a real host with sign-in, examples/host_app):
    a paper kept on the device while signed out is joined to the account at
    sign-in and taken off the device; /api/papers refuses a write without
    CSRF, a picture that is not one, a paper past the cap (409, kindly); its
    owner reads it whole, anybody else's is the same 404 to read and delete.
    Delete on the sheet, signed in, takes it off the account; left asking,
    it puts itself back after 20 seconds (the page's own clock, run
    forward: still asking at 19).
  * THE SERVER: a wrap in paper without its picture, a picture without a
    wrap in paper, a see-through past 100 and a paper that is not one of
    Skribl's (a list for a name too: a 400, never a 500) are refused, and
    nothing changes; Kraft, one of the new papers, is taken by its name.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)
PART = [p for p in (os.environ.get("WRAPPAPER_PART") or "").split(",") if p]


def part(name):
    return not PART or name in PART


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence wrapping paper works.")
    raise SystemExit(77)
import browsing  # noqa: E402

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
CAT = json.loads((DEMOS / "cat.json").read_text())
WAVE = DEMOS / "flip-wave.json"

DIFF = """([a, b]) => Promise.all([a, b].map(src => new Promise(res => { const im = new Image();
  im.onload = () => { const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
    const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height); res(x.getImageData(0, 0, c.width, c.height).data); };
  im.onerror = () => res(null); im.src = src; }))).then(([p, q]) => { if (!p || !q || p.length !== q.length) return -1; let n = 0;
  for (let i = 0; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 60) n++;
  return n; })"""
SIZE = """(src) => new Promise(res => { const im = new Image(); im.onload = () => res([im.naturalWidth, im.naturalHeight]);
  im.onerror = () => res(null); im.src = src; })"""
SHEET = """() => ({ mode: [...postWrapMode.querySelectorAll('button')].filter(b => b.classList.contains('on')).map(b => b.dataset.mode),
  paper: !postWrapPaper.hidden, scrub: !postWrapScrub.hidden, pages: !postWrapPages.hidden,
  pressed: [...document.querySelectorAll('.post-wrap-tile')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.paper),
  see: +postWrapSee.value, n: postWrapSeeN.textContent, hint: postWrapHint.textContent, src: postPreviewImg.src })"""


def http(method, url, body=None):
    h = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def payload_of(public_id):
    st, text = http("GET", f"{BASE}/api/skribls/{public_id}?for=wrap")
    return json.loads(text).get("skribl", {}) if st == 200 else {}


def goto(pg, path):
    browsing.goto(pg, BASE, path)
    pg.wait_for_timeout(900)
    pg.evaluate("() => { window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide(); }")


def open_sheet(pg):
    pg.click("#postBtn")
    pg.wait_for_selector("#postSheet", state="visible")
    pg.wait_for_timeout(700)


def post(pg, title):
    pg.fill("#postTitleInput", title)
    with pg.expect_response(lambda r: r.request.method == "POST" and "/api/skribls" in r.url, timeout=30000) as got:
        pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postDone:not([hidden])", timeout=30000)
    pg.wait_for_timeout(300)
    return got.value.json().get("id")


def see(pg, v):
    pg.evaluate("(v) => { const r = document.getElementById('postWrapSee'); r.value = String(v);"
                " r.dispatchEvent(new Event('input', { bubbles: true })); }", v)
    pg.wait_for_timeout(400)


def pad(b):
    ctx = b.new_context(**PHONE)
    pg = ctx.new_page()
    goto(pg, "/")
    pg.evaluate("(d) => loadSkribl(d)", CAT)
    pg.wait_for_timeout(1200)
    return ctx, pg


def link_page(pg, pid):
    pg.goto(f"{BASE}/s/{pid}")
    pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
    pg.wait_for_timeout(1200)
    return pg.evaluate("""() => { const i = document.querySelector('.canvas-wrap > .wrap-paper'), c = document.getElementById('canvas');
      if (!i) return { there: false };
      const a = i.getBoundingClientRect(), r = c.getBoundingClientRect();
      // Taps go through the paper (pointer-events: none), which hides it from
      // elementsFromPoint; let it be hit for the one reading.
      i.style.pointerEvents = 'auto';
      const hit = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      i.style.pointerEvents = '';
      return { there: true, loaded: i.complete && i.naturalWidth > 0, op: +getComputedStyle(i).opacity,
               box: [a.left - r.left, a.top - r.top, a.width - r.width, a.height - r.height].map(v => Math.round(v * 10) / 10),
               onTop: hit.indexOf(i) >= 0 && hit.indexOf(i) < hit.indexOf(c) }; }""")


with sync_playwright() as p:
    b = p.chromium.launch()
    pid = pid_plain = None

    if part("pad"):
        print("\nTHE PAD: the row, the shelf, See-through, the post, the link page")
        ctx, pg = pad(b)
        open_sheet(pg)
        s0 = pg.evaluate(SHEET)
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(900)
        s1 = pg.evaluate(SHEET)
        check("the Wrap row starts on A moment; Wrapping paper shows the shelf with a paper chosen, solid, saying so,"
              " the moment's slider stepping aside, and the picture is the paper on the drawing",
              s0["mode"] == ["moment"] and not s0["paper"] and s0["scrub"]
              and s1["mode"] == ["paper"] and s1["paper"] and not s1["scrub"] and s1["pressed"] == ["confetti"]
              and s1["see"] == 0 and s1["n"] == "0%" and s1["hint"] == "Confetti. Solid: nothing shows until Play."
              and pg.evaluate(DIFF, [s0["src"], s1["src"]]) > 2000,
              {k: v for k, v in s1.items() if k != "src"})
        pg.click(".post-wrap-tile[data-paper=stars]")
        pg.wait_for_timeout(900)
        s2 = pg.evaluate(SHEET)
        see(pg, 40)
        s3 = pg.evaluate(SHEET)
        check("a tile chooses its paper and See-through is exact: the number, the words and the picture follow",
              s2["pressed"] == ["stars"] and pg.evaluate(DIFF, [s1["src"], s2["src"]]) > 500
              and s3["see"] == 40 and s3["n"] == "40%" and s3["hint"] == "Stars. Your drawing shows through at 40%."
              and pg.evaluate(DIFF, [s2["src"], s3["src"]]) > 500,
              {"pressed": s2["pressed"], "n": s3["n"], "hint": s3["hint"]})
        pid = post(pg, "Wrapped in Stars")
        ctx.close()
        pay = payload_of(pid) if pid else {}
        st, _ = http("GET", f"{BASE}/s/{pid}/paper")
        ctx, pg = pad(b)
        open_sheet(pg)
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(800)
        pg.click("#postWrapMode button[data-mode=moment]")
        pg.wait_for_timeout(600)
        s4 = pg.evaluate(SHEET)
        pid_plain = post(pg, "Not wrapped")
        size = pg.evaluate(SIZE, f"{BASE}/s/{pid}/paper")
        cd = pg.evaluate(DIFF, [f"{BASE}/s/{pid}/card.png", f"{BASE}/s/{pid_plain}/card.png"])
        ctx.close()
        pay_plain = payload_of(pid_plain) if pid_plain else {}
        st_plain, _ = http("GET", f"{BASE}/s/{pid_plain}/paper")
        check("A moment takes the paper off: the row as it was, the picture the drawing's",
              s4["mode"] == ["moment"] and not s4["paper"] and s4["scrub"] and s4["src"] == s0["src"],
              {k: v for k, v in s4.items() if k != "src"})
        w, h = (size or [0, 0])
        check("posted, the drawing carries wrap.paper and not its picture; /s/<id>/paper answers the paper, the"
              " drawing's shape; its card is not the unwrapped one's. Left on A moment: no paper, no /paper",
              pay.get("wrap") == {"paper": {"see": 40, "ready": "stars"}} and "wrapPaper" not in pay and st == 200
              and h and abs(w / h - 816 / 612) < 0.01 and cd > 600
              and "wrap" not in pay_plain and st_plain == 404,
              {"wrap": pay.get("wrap"), "paper": st, "size": size, "cards apart": cd,
               "plain": [pay_plain.get("wrap"), st_plain]})
        if pid:
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            rest = link_page(pg, pid)
            pg.click("#playerPlayBtn")
            pg.wait_for_timeout(400)
            played = pg.evaluate("() => !!document.querySelector('.wrap-paper')")
            link_page(pg, pid)
            pg.evaluate("() => window.__skriblPlayerSeek(0.5)")
            pg.wait_for_timeout(400)
            scrubbed = pg.evaluate("() => !!document.querySelector('.wrap-paper')")
            plain = link_page(pg, pid_plain) if pid_plain else {}
            ctx.close()
            check("the link page lays the paper over the drawing at rest, painted on top, its own box, as see-through"
                  " as said (0.6); gone at Play and at a scrub; none on a drawing without",
                  rest.get("there") and rest.get("loaded") and rest.get("onTop") and abs(rest.get("op", 0) - 0.6) < 0.01
                  and all(abs(v) <= 0.5 for v in rest.get("box", [9])) and not played and not scrubbed
                  and plain.get("there") is False,
                  {"rest": rest, "after Play": played, "after a scrub": scrubbed, "plain": plain})

    if part("flip"):
        print("\nFLIP: the same row, posted")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/flip")
        pg.set_input_files("#draftInput", str(WAVE))
        pg.wait_for_timeout(1200)
        open_sheet(pg)
        f0 = pg.evaluate(SHEET)
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(800)
        pg.click(".post-wrap-tile[data-paper=plaid]")
        pg.wait_for_timeout(800)
        see(pg, 25)
        f1 = pg.evaluate(SHEET)
        fid = post(pg, "A Flip in Plaid")
        cw = pg.evaluate("() => CW / CH")
        size = pg.evaluate(SIZE, f"{BASE}/s/{fid}/paper")
        ctx.close()
        fpay = payload_of(fid) if fid else {}
        check("Flip's sheet has the same row: its pages step aside for the shelf, the picture is the paper on the"
              " page; posted, wrap.paper and /s/<id>/paper the Flip's shape",
              f0["mode"] == ["moment"] and f0["pages"] and f1["paper"] and not f1["pages"]
              and f1["pressed"] == ["plaid"] and f1["n"] == "25%" and pg is not None
              and fpay.get("wrap") == {"paper": {"see": 25, "ready": "plaid"}} and size
              and abs(size[0] / size[1] - cw) < 0.01,
              {"sheet": {k: v for k, v in f1.items() if k != "src"}, "wrap": fpay.get("wrap"), "size": size})

    if part("drafts"):
        print("\nDRAFTS KEEP THEIR PAPER: saved wrapped, a new drawing unwrapped, reopened wrapped")
        # A draft, a backup file and Undo's snapshot are one document (serializeSkribl / serializeFlip and their
        # loads), so the pair is read here: saved with Stars at 40%, a new drawing comes up with no paper, and the
        # document opened again is Stars at 40%, on its sheet too. One saved with no paper opens with none.
        STATE = "() => { const s = SkriblWrapPaper.state(); return [s.name, s.see, SkriblWrapPaper.on()]; }"
        got = {}
        for ed in ("pad", "flip"):
            if ed == "pad":
                ctx, pg = pad(b)
            else:
                ctx = b.new_context(**PHONE)
                pg = ctx.new_page()
                goto(pg, "/flip")
                pg.set_input_files("#draftInput", str(WAVE))
                pg.wait_for_timeout(1200)
            ser = "serializeSkribl()" if ed == "pad" else "serializeFlip({ recipes: true })"
            new = "resetAll()" if ed == "pad" else "clearAllPages()"
            load = "loadSkribl(d)" if ed == "pad" else "applyFlipDraftObject(d)"
            pg.evaluate(f"() => {{ window.__plain = {ser}; }}")
            open_sheet(pg)
            pg.click("#postWrapMode button[data-mode=paper]")
            pg.wait_for_timeout(800)
            pg.click(".post-wrap-tile[data-paper=stars]")
            pg.wait_for_timeout(800)
            see(pg, 40)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(500)
            doc = pg.evaluate(f"() => {{ const d = {ser}; window.__doc = d; return d.wrap || null; }}")
            pg.evaluate(f"() => {new}")
            pg.wait_for_timeout(600)
            fresh = pg.evaluate(STATE)
            pg.evaluate(f"() => {{ const d = window.__doc; {load}; }}")
            pg.wait_for_timeout(1200)
            back = pg.evaluate(STATE)
            open_sheet(pg)
            sheet = pg.evaluate(SHEET)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(500)
            pg.evaluate(f"() => {{ const d = window.__plain; {load}; }}")
            pg.wait_for_timeout(800)
            plain = pg.evaluate(STATE)
            got[ed] = {"doc": doc, "fresh": fresh, "back": back, "pressed": sheet["pressed"], "n": sheet["n"], "plain": plain}
            ctx.close()
        check("a draft keeps its wrapping paper, in the Pad and in Flip: saved with Stars at 40% (its name and"
              " see-through, never its picture), a new drawing comes up with no paper, the draft opened again is Stars"
              " at 40% on its sheet too; one saved with no paper opens with none",
              all(v["doc"] and v["doc"].get("paper") == {"see": 40, "ready": "stars"} and v["fresh"][0] is None
                  and v["back"] == ["stars", 40, True] and v["pressed"] == ["stars"] and v["n"] == "40%"
                  and v["plain"][0] is None for v in got.values()) and len(got) == 2,
              got)

    if part("again") and pid:
        print("\nWRAP IT AGAIN: opens on the paper, saves another, and A moment takes it off")
        # The anonymous author's key is in the browser that posted it; this one
        # posts its own.
        ctx, pg = pad(b)
        open_sheet(pg)
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(800)
        pg.click(".post-wrap-tile[data-paper=stars]")
        pg.wait_for_timeout(700)
        see(pg, 40)
        aid = post(pg, "To wrap again")
        goto(pg, f"/skribl-pad?wrap={aid}")
        pg.wait_for_selector("#postSheet.is-rewrap", state="visible", timeout=20000)
        pg.wait_for_timeout(900)
        a0 = pg.evaluate(SHEET)
        if a0["mode"] != ["paper"]:   # opened without its paper: said below, and carried on
            pg.click("#postWrapMode button[data-mode=paper]")
            pg.wait_for_timeout(700)
        pg.click(".post-wrap-tile[data-paper=confetti]")
        pg.wait_for_timeout(700)
        see(pg, 10)
        pg.click("#postSubmitBtn")
        pg.wait_for_timeout(3000)
        apay = payload_of(aid)
        goto(pg, f"/skribl-pad?wrap={aid}")
        pg.wait_for_selector("#postSheet.is-rewrap", state="visible", timeout=20000)
        pg.wait_for_timeout(900)
        pg.click("#postWrapMode button[data-mode=moment]")
        pg.wait_for_timeout(500)
        pg.click("#postSubmitBtn")
        pg.wait_for_timeout(3000)
        ctx.close()
        bpay = payload_of(aid)
        st, _ = http("GET", f"{BASE}/s/{aid}/paper")
        check("?wrap= opens on the post's paper as it is (Stars, 40%); another saved is what it carries; A moment"
              " saved takes the paper and its picture away",
              a0["mode"] == ["paper"] and a0["pressed"] == ["stars"] and a0["n"] == "40%"
              and apay.get("wrap") == {"paper": {"see": 10, "ready": "confetti"}}
              and "wrap" not in bpay and st == 404,
              {"opened": {k: v for k, v in a0.items() if k != "src"}, "saved": apay.get("wrap"),
               "then": bpay.get("wrap"), "paper": st})

    if part("server") and pid:
        print("\nTHE SERVER: what a paper is, and what it is not")
        pic = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/")
        api = """(b) => fetch(SKRIBL_API_BASE, { method: 'POST', credentials: 'same-origin',
          headers: Object.assign({ 'Content-Type': 'application/json' }, window.SKRIBL_CSRF_TOKEN ? { 'X-Skribl-CSRF': SKRIBL_CSRF_TOKEN } : {}),
          body: JSON.stringify(b) }).then(async r => [r.status, await r.json().catch(() => null)])"""
        made = {}
        for name, extra in (("see 101", {"wrap": {"paper": {"see": 101}}, "wrapPaper": pic}),
                            ("not Skribl's", {"wrap": {"paper": {"see": 0, "ready": "lace"}}, "wrapPaper": pic}),
                            ("a list for a name", {"wrap": {"paper": {"see": 0, "ready": ["kraft"]}}, "wrapPaper": pic}),
                            ("Kraft", {"wrap": {"paper": {"see": 0, "ready": "kraft"}}, "wrapPaper": pic}),
                            ("not a picture", {"wrap": {"paper": {"see": 0}}, "wrapPaper": "data:text/plain;base64,aGk="}),
                            ("no picture", {"wrap": {"paper": {"see": 0}}}),
                            ("no wrap in paper", {"wrapPaper": pic})):
            st, body = pg.evaluate(api, dict(CAT, title="Paper " + name, **extra))
            made[name] = [st, (payload_of(body["id"]).get("wrap") if st == 201 else (body or {}).get("error"))]
        ctx.close()
        check("posting, a see-through past 100, a paper not Skribl's (or a name that is not a name) and a picture"
              " that is not one are refused; a paper without its picture, or a picture without a paper, is no paper"
              " (the post goes, unwrapped); one of the new ready-made papers is taken by its name",
              made["see 101"][0] == 400 and made["not Skribl's"][0] == 400 and made["a list for a name"][0] == 400
              and made["not a picture"][0] == 400
              and made["no picture"] == [201, None] and made["no wrap in paper"] == [201, None]
              and made["Kraft"] == [201, {"paper": {"see": 0, "ready": "kraft"}}], made)

    if part("one"):
        print("\nONE LINE, ONE PAGE: the Wrap row is there for its paper (the owner's \"Where\", Dec 4)")
        import math
        # What the owner saw: a drawing of one line, drawn with the pen once,
        # and a sheet with no Wrap row at all. Asked of what is painted: the
        # Wrapping paper button found at its own middle.
        ROW = """() => { const m = document.querySelector('#postWrapMode button[data-mode=paper]');
          const r = m.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return { shown: !postWrap.hidden, painted: !!(e && m.contains(e)), scrub: !postWrapScrub.hidden,
                   pages: !postWrapPages.hidden, hint: postWrapHint.textContent }; }"""

        def one_line(pg, sel):
            bx = pg.locator(sel).bounding_box()
            cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
            pg.mouse.move(cx - 70, cy - 50)
            pg.mouse.down()
            for i in range(26):
                pg.mouse.move(cx - 70 + i * 5, cy - 50 + 40 * math.sin(i / 3))
                pg.wait_for_timeout(8)
            pg.mouse.up()
            pg.wait_for_timeout(500)

        def one(path, sel, count):
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            goto(pg, path)
            one_line(pg, sel)
            n = pg.evaluate(count)
            if pg.is_hidden("#postBtn"):      # a line drawn is a take: its Done first, as the owner taps it
                pg.click("#recordBtn")
                pg.wait_for_timeout(900)
            open_sheet(pg)
            row = pg.evaluate(ROW)
            pg.click("#postWrapMode button[data-mode=paper]")
            pg.wait_for_timeout(700)
            pg.click(".post-wrap-tile[data-paper=hearts]")
            pg.wait_for_timeout(900)
            row["paper"] = pg.evaluate(SHEET)
            row["n"] = n
            return ctx, pg, row

        got = {}
        for name, path, sel, count in (("pad", "/", "#canvas", "() => strokes.filter((s, i) => i === 0 || s.start).length"),
                                       ("compose", "/?compose=1", "#canvas", "() => strokes.filter((s, i) => i === 0 || s.start).length"),
                                       ("flip", "/flip", "#pad", "() => frames.length")):
            try:
                ctx, pg, got[name] = one(path, sel, count)
                if name == "pad":             # posted, it carries its paper
                    oid = post(pg, "One line, in Hearts")
                    got[name]["wrap"] = payload_of(oid).get("wrap") if oid else None
                ctx.close()
            except Exception as exc:          # a row that never showed: red, not a crash
                got[name] = {"error": str(exc)[:200]}
        fine = {k: bool(r.get("shown") and r.get("painted") and r.get("n") == 1 and not r.get("scrub") and not r.get("pages")
                        and (r.get("paper") or {}).get("paper") and (r.get("paper") or {}).get("pressed") == ["hearts"])
                for k, r in got.items()}
        check("a drawing of one line has the Wrap row too, for its wrapping paper (the owner's \"Where\", Dec 4): on the"
              " Pad, the Pad as the site's Draw opens it (compose) and a Flip of one page, painted, the slider or the"
              " strip stepping aside (nothing to move through) and the words asking nothing; Wrapping paper opens the"
              " shelf and Hearts is chosen; posted, the drawing carries its paper",
              all(fine.values()) and len(fine) == 3
              and got["pad"].get("hint") == "The finished drawing." and got["compose"].get("hint") == "The finished drawing."
              and got["flip"].get("hint") == "Page 1 of 1."
              and got["pad"].get("wrap") == {"paper": {"see": 0, "ready": "hearts"}},
              {k: {x: y for x, y in r.items() if x != "paper"} | {"pressed": (r.get("paper") or {}).get("pressed")}
               for k, r in got.items()})

    if part("shelf"):
        print("\nTHE SHELF: six ready-made papers, their names whole as it scrolls, the picture the drawing's shape")
        import ast                            # the server's list, read without starting the app
        READY_PAPERS = next(ast.literal_eval(n.value) for n in ast.parse((ROOT / "skribl" / "wrapping.py").read_text()).body
                            if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "READY_PAPERS" for t in n.targets))
        TILES = """() => Promise.all([...document.querySelectorAll('#postWrapReady .post-wrap-tile')].map(b => new Promise(res => {
            const im = new Image(); im.onload = () => res([b.dataset.paper, b.getAttribute('aria-label'), im.naturalWidth > 0]);
            im.onerror = () => res([b.dataset.paper, b.getAttribute('aria-label'), false]); im.src = b.querySelector('img').src; })))
          .then(t => ({ tiles: t, module: Object.entries(SkriblWrapPaper.READY) }))"""
        # Each group's name as painted at a scroll of the shelf: its words whole
        # (their own box inside the shelf and the name on top there), cut, or
        # out, beside how much of its group is in view.
        NAMES = """(x) => { const s = document.querySelector('.post-wrap-shelf');
          s.scrollTo({ left: x, behavior: 'instant' }); const sr = s.getBoundingClientRect();
          return [...s.querySelectorAll('.post-wrap-group')].filter(g => !g.hidden).map(g => {
            const c = g.querySelector('.post-wrap-cap'), rg = document.createRange(); rg.selectNodeContents(c);
            const r = rg.getBoundingClientRect(), gr = g.getBoundingClientRect();
            const vis = Math.min(r.right, sr.right) - Math.max(r.left, sr.left);
            const room = Math.min(gr.right, sr.right) - Math.max(gr.left, sr.left);
            let state = 'out';
            if (vis > 0) { const e = document.elementFromPoint((Math.max(r.left, sr.left) + Math.min(r.right, sr.right)) / 2, r.top + r.height / 2);
              state = vis >= r.width - 0.5 && e && (e === c || c.contains(e)) ? 'whole' : 'cut'; }
            return { name: c.textContent, state, words: Math.round(r.width), room: Math.round(room) }; }); }"""
        # The sheet's picture: the drawing's own width in it (its shape at the
        # height it has) against the picture's, the strip of the drawing's
        # ground left at each side, its height, and centred in its row.
        PIC = """() => { const f = document.getElementById('postPreview'), i = document.getElementById('postPreviewImg');
          const r = f.getBoundingClientRect(), ir = i.getBoundingClientRect(), p = f.parentElement, ps = getComputedStyle(p), pr = p.getBoundingClientRect();
          const drawn = Math.min(ir.width, ir.height * i.naturalWidth / i.naturalHeight);
          const l = r.left - (pr.left + parseFloat(ps.paddingLeft)), rt = (pr.right - parseFloat(ps.paddingRight)) - r.right;
          return { strip: Math.round((ir.width - drawn) / 2 * 10) / 10, w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10,
                   sides: [Math.round(l * 10) / 10, Math.round(rt * 10) / 10] }; }"""
        DESK = dict(viewport={"width": 1280, "height": 900})
        got = {}
        for where, dev in (("phone", PHONE), ("desk", DESK)):
            ctx = b.new_context(**dev)
            pg = ctx.new_page()
            goto(pg, "/")
            pg.evaluate("(d) => loadSkribl(d)", CAT)
            pg.wait_for_timeout(1200)
            open_sheet(pg)
            pg.click("#postWrapMode button[data-mode=paper]")
            pg.wait_for_timeout(900)
            if where == "phone":
                got["tiles"] = pg.evaluate(TILES)
                got["choose"] = pg.evaluate("async () => { const out = []; for (const n of ['blooby', 'hearts', 'kraft'])"
                                            " out.push(await SkriblWrapPaper.choose(n)); return out; }")
                pg.click(".post-wrap-tile[data-paper=confetti]")
                pg.wait_for_timeout(500)
                most = pg.evaluate("() => { const s = document.querySelector('.post-wrap-shelf'); return s.scrollWidth - s.clientWidth; }")
                got["names"] = {x: pg.evaluate(NAMES, x) for x in sorted({0, 20, 60, 90, most // 2, most - 40, most})}
                got["scrolls"] = most
            try:
                pg.click(".post-wrap-tile[data-paper=kraft]", timeout=5000)
            except Exception:
                pass                          # no Kraft on the shelf: the tiles row says so, red, not a crash
            pg.wait_for_timeout(900)
            got[where] = pg.evaluate(PIC)
            ctx.close()
        want = [[n, l] for n, l in READY_PAPERS.items()]
        t = got["tiles"]
        check("six ready-made papers on the shelf after Plaid (Blooby stars, Hearts, Kraft with string), in the"
              " server's order and words (wrapping.py), the module's the same; each one's picture drawn, and chosen",
              [x[:2] for x in t["tiles"]] == want and t["module"] == want and len(want) == 6
              and all(x[2] for x in t["tiles"]) and got["choose"] == [True, True, True],
              {"tiles": t["tiles"], "module": t["module"], "chosen": got["choose"]})
        cut = {x: [n for n in names if n["room"] >= n["words"] and n["state"] != "whole"] for x, names in got["names"].items()}
        check("the shelf scrolls (six papers), and as it does each group's name is whole wherever its group has room"
              " for it: it keeps to the shelf's edge while its papers are in view",
              got["scrolls"] > 100 and not any(cut.values()),
              {"scrolls": got["scrolls"], "cut": {x: c for x, c in cut.items() if c},
               "at the end": got["names"][max(got["names"])]})
        ph, dk = got["phone"], got["desk"]
        check("the sheet's picture is the drawing's shape, centred: no strip of the drawing's ground at its sides"
              " (Kraft showed 15px on a phone, 10 on a desk), and as tall as it was (240 on a phone, 300 on a"
              " desk), its edge taking nothing from it",
              ph["strip"] <= 0.1 and dk["strip"] <= 0.1 and abs(ph["h"] - 240) <= 0.5 and abs(dk["h"] - 300) <= 0.5
              and abs(ph["sides"][0] - ph["sides"][1]) <= 1 and abs(dk["sides"][0] - dk["sides"][1]) <= 1,
              {"phone": ph, "desk": dk})

    if part("yours"):
        print("\nYOURS AND NEW: Draw on it, Use this paper, Save to your papers (signed out: this device)")
        PAPER = """() => ({ st: SkriblWrapPaper.state(), list: SkriblWrapPaper.list(), keep: SkriblWrapPaper.keep(),
          acts: !postWrapActs.hidden, save: !postWrapSave.hidden, draw: !postWrapDraw.hidden, plus: !postWrapPlus.hidden,
          del: !postWrapDel.hidden,
          fresh: !postWrapFresh.hidden, mine: !postWrapMineGroup.hidden,
          pressed: [...document.querySelectorAll('.post-wrap-tile[data-paper]')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.paper) })"""
        # Dark ink in a picture: the cat's lines are near black; a paper's
        # lines drawn here are the accent's violet, never that dark.
        DARK = """(src) => new Promise(res => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas');
          c.width = 240; c.height = Math.round(240 * im.height / im.width); const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height);
          const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
          for (let i = 0; i < d.length; i += 4) if (d[i] + d[i + 1] + d[i + 2] < 180) n++; res(n); }; im.onerror = () => res(-1); im.src = src; })"""

        # THE LAYER'S PILL AND THE TAKE'S HEADER (the owner's A, Dec 3): the
        # pill says "Wrapping paper", whole; mid-take the take's button is "Use
        # this paper" with the check, "plays" steps aside on a phone, and the
        # close button keeps its air (the header's own 12px), nothing spilling.
        PILL = """() => { const w = document.querySelector('.db-pill .db-where');
          return w ? { words: w.textContent.trim(), whole: w.clientWidth > 0 && w.scrollWidth <= w.clientWidth + 0.5 } : null; }"""
        TAKE = """() => { const q = s => document.querySelector(s);
          const box = el => { if (!el || el.hidden || getComputedStyle(el).display === 'none') return null;
            const r = el.getBoundingClientRect(); return r.width ? r : null; };
          const x = box(q('#composeCloseBtn')), ind = box(q('#recIndicator')), h = q('.header');
          return { recording, words: q('#recordBtn').textContent.trim(),
            check: !!q('#recordBtn svg path[d="M5 12.5l4.5 4.5L19 7"]'), plays: !!box(q('#recPlays')),
            air: x && ind ? Math.round(ind.left - x.right) : null, spill: h.scrollWidth - h.clientWidth }; }"""
        # What the layer's own Pad does on the way back: its Post sheet opening
        # (it never should: the editor's sheet shows the paper) and its toasts.
        WATCH = """() => { const o = document.getElementById('postOverlay'), t = document.getElementById('toast');
          window.__seen = { sheet: false, toasts: [] };
          new MutationObserver(() => { if (!o.hidden) window.__seen.sheet = true; }).observe(o, { attributes: true });
          new MutationObserver(() => { if (!t.hidden && t.textContent) window.__seen.toasts.push(t.textContent); })
            .observe(t, { attributes: true, childList: true, characterData: true, subtree: true }); }"""

        # Before a line is drawn, at 320: the header keeps "Use this paper" (the
        # mark steps aside first), nothing overlapping, nothing spilling.
        OPEN = """() => { const q = s => document.querySelector(s);
          const box = el => { if (!el || el.hidden || getComputedStyle(el).display === 'none') return null;
            const r = el.getBoundingClientRect(); return r.width ? r : null; };
          const l = q('#postBtn .btn-label'), row = ['#composeCloseBtn', '#postBtn', '#tuneBtn', '#menuBtn'].map(s => box(q(s))).filter(Boolean);
          return { words: box(l) ? l.textContent.trim() : null, mark: !!box(q('.brand > span')),
            apart: row.every((r, i) => !i || row[i - 1].right <= r.left + 0.5), spill: q('.header').scrollWidth - q('.header').clientWidth }; }"""

        def layer_draw(pg, start, seed, finish="take", narrow=False):
            try:
                return drawn(pg, start, seed, finish, narrow)
            except Exception as exc:          # a button not there, a layer that never rose: red, not a crash
                return {"under": None, "photo": None, "label": None, "gone": None, "pill": None, "take": None,
                        "small": None, "open": None, "seen": None, "error": str(exc)[:200]}

        def drawn(pg, start, seed, finish, narrow):
            pg.click(start, timeout=8000)
            pg.wait_for_function("() => [...document.querySelectorAll('iframe.drawpaper-frame')].some(f => f.contentWindow"
                                 " && f.contentWindow.SkriblDrawBack && f.contentWindow.SkriblDrawBack.state())", timeout=20000)
            pg.wait_for_timeout(800)
            f = [x for x in pg.frames if "paper=1" in x.url][-1]
            under = f.evaluate("() => SkriblDrawBack.state()")
            photo = f.evaluate("() => document.getElementById('photoUploadBtn').classList.contains('loaded')")
            pill, at320 = f.evaluate(PILL), None
            if narrow:
                vp = pg.viewport_size
                pg.set_viewport_size({"width": 320, "height": vp["height"]})
                pg.wait_for_timeout(600)
                at320 = f.evaluate(OPEN)
                pg.set_viewport_size(vp)
                pg.wait_for_timeout(600)
            bx = f.locator("#canvas").bounding_box()
            cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
            pg.mouse.move(cx - 80, cy)
            pg.mouse.down()
            for i in range(30):
                pg.mouse.move(cx - 80 + i * 5, cy + 40 * __import__("math").sin(i / 4 + seed))
                pg.wait_for_timeout(8)
            pg.mouse.up()
            pg.wait_for_timeout(500)
            take, small = f.evaluate(TAKE), None
            if narrow:                        # the smallest phone, 320: the level bars step aside
                vp = pg.viewport_size
                pg.set_viewport_size({"width": 320, "height": vp["height"]})
                pg.wait_for_timeout(600)
                small = f.evaluate(TAKE)
                pg.set_viewport_size(vp)
                pg.wait_for_timeout(600)
            if finish == "take":              # one tap, mid-take
                label = take["words"]
                f.evaluate(WATCH)
                f.click("#recordBtn")
            else:                             # the take ended another way first (the text tool's stop, a draft)
                f.evaluate("() => endRecordingTake()")
                pg.wait_for_timeout(500)
                label = f.inner_text("#postBtn").strip()
                f.evaluate(WATCH)
                f.click("#postBtn")
            pg.wait_for_function("() => SkriblWrapPaper.state().name === 'new'", timeout=15000)  # noqa
            pg.wait_for_timeout(600)          # the layer's glide, then the take ends out of sight
            return {"under": under, "photo": photo, "label": label, "pill": pill, "take": take, "small": small,
                    "open": at320, "seen": f.evaluate("() => Object.assign({ recording }, window.__seen)"),
                    "gone": pg.evaluate("() => document.querySelector('.drawpaper-layer').hidden")}

        ctx, pg = pad(b)
        open_sheet(pg)
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(800)
        at0 = pg.evaluate(PAPER)
        made = layer_draw(pg, "#postWrapPlus", 0, narrow=True)
        at1 = pg.evaluate(PAPER)
        dark = pg.evaluate(DARK, (at1["keep"].get("fresh") or {}).get("picture") or "")
        check("+ opens the Pad over the sheet with the drawing faint under the pen (Your drawing), the pill saying"
              " \"Wrapping paper\", whole; Use this paper brings it back as New, chosen, with Save to your papers;"
              " the paper is the paper alone, none of the drawing's dark lines in it",
              at0["plus"] and at0["draw"] and not at0["fresh"] and not at0["save"]
              and made["under"] and made["under"]["theirs"] == "faint" and made["under"]["strokes"] > 10
              and made["pill"] == {"words": "Wrapping paper", "whole": True}
              and made["label"] == "Use this paper" and made["gone"]
              and at1["st"]["name"] == "new" and at1["fresh"] and at1["save"] and at1["pressed"] == ["new"]
              and (at1["keep"].get("fresh") or {}).get("drawing") and dark == 0,
              {"before": {k: at0[k] for k in ("plus", "draw", "fresh", "save")}, "layer": made,
               "after": {k: at1[k] for k in ("st", "fresh", "save", "pressed")}, "dark pixels": dark})
        # WHAT IT KEEPS OF ITS RECORDING (found Dec 4): the Pad hands back
        # what it would post, its two cards and a draw-back's two pictures
        # with it (this layer is one), and all four were kept with the paper:
        # 233,252 of its recording's 413,639 characters, in every draft and
        # posted with every paper that draws itself.
        _rec = (at1["keep"].get("fresh") or {}).get("drawing") or {}
        _rec_extra = sorted(k for k in _rec if k.startswith("thumbnail") or k == "music") + [
            f"frames[{i}].music" for i, fr in enumerate(_rec.get("frames") or []) if isinstance(fr, dict) and "music" in fr]
        check("...and what it keeps of its recording is the drawing: none of the pictures the Pad made to post it"
              " (its two cards, a draw-back's two) and no sound, in a draft as in a post",
              bool(_rec.get("frames")) and _rec_extra == [],
              {"kept": sorted(_rec), "not to keep": _rec_extra})
        take, small, seen = made["take"], made["small"], made["seen"]
        check("ONE TAP (the owner's A, Dec 3): mid-take the take's button is \"Use this paper\" with the check,"
              " \"plays\" steps aside on a phone, the close button keeps its 12px of air (at 320 too, the level bars"
              " stepping aside) and nothing spills; tapped, the paper goes back with the Pad's own sheet never"
              " opened and no \"Saved\" toast, and the take is over once the layer has gone",
              bool(take and take["recording"] and take["words"] == "Use this paper" and take["check"]
                   and not take["plays"] and take["air"] is not None and take["air"] >= 12 and take["spill"] <= 0
                   and small and small["recording"] and small["air"] is not None and small["air"] >= 12
                   and small["spill"] <= 0 and seen and not seen["sheet"] and not seen["recording"]
                   and not any("Saved" in t for t in seen["toasts"])),
              {"take": take, "at 320": small, "on the way back": seen})
        check("the words stay: at 320, before a line is drawn, the header keeps \"Use this paper\" (the mark steps"
              " aside first), nothing overlapping and nothing spilling",
              bool(made["open"] and made["open"]["words"] == "Use this paper" and not made["open"]["mark"]
                   and made["open"]["apart"] and made["open"]["spill"] <= 0),
              made["open"])
        try:
            pg.click("#postWrapSave", timeout=8000)
            pg.wait_for_function("() => SkriblWrapPaper.state().mine > 0", timeout=15000)
        except Exception:
            pass                              # read below: red, not a crash
        at2 = pg.evaluate(PAPER)
        kept = pg.evaluate("() => SkriblDraftStore.keys().then(k => k.filter(x => x.indexOf('paper:') === 0).length)")
        draft = pg.evaluate("() => serializeSkribl().wrap")
        check("Save to your papers keeps it with Yours on this device (signed out), chosen; Save steps aside; a"
              " draft names it",
              at2["st"]["where"] == "device" and at2["mine"] and not at2["save"] and kept == 1
              and at2["pressed"] == [at2["st"]["name"]] and at2["st"]["name"].startswith("mine:")
              and (draft or {}).get("paper", {}).get("mine") == at2["st"]["name"][5:],
              {"state": at2["st"], "pressed": at2["pressed"], "on the device": kept, "draft": draft})
        pg.click(".post-wrap-tile[data-paper=stars]")
        pg.wait_for_timeout(500)
        ready = layer_draw(pg, "#postWrapDraw", 2, finish="post")
        at3 = pg.evaluate(PAPER)
        check("Draw on it, on a ready-made paper: the paper under the pen (the Pad's photo), and what comes back"
              " is a new paper (New), Stars left as it was; the take ended another way first, the header's Use"
              " this paper hands it straight back, the Pad's own sheet never opened",
              bool(ready["photo"] and ready["label"] == "Use this paper" and ready["seen"]
                   and not ready["seen"]["sheet"] and at3["st"]["name"] == "new" and at3["list"]["mine"]
                   and len(at3["list"]["mine"]) == 1),
              {"layer": ready, "state": at3["st"]})
        pg.reload()
        pg.wait_for_timeout(1500)
        pg.evaluate("(d) => loadSkribl(d)", CAT)
        pg.wait_for_timeout(1000)
        open_sheet(pg)
        pg.click("#postWrapMode button[data-mode=paper]")
        pid, st = None, None
        try:
            pg.wait_for_function("() => SkriblWrapPaper.list().mine.length > 0", timeout=10000)
            pg.click("#postWrapMine .post-wrap-tile")
            pg.wait_for_function("() => SkriblWrapPaper.on()", timeout=10000)
            pid = post(pg, "Wrapped in my paper")
            st, _ = http("GET", BASE + "/s/" + str(pid) + "/paper")
        except Exception as exc:              # nothing on the shelf: red, not a crash
            st = str(exc)[:120]
        check("on the shelf again after a reload, and a drawing posted in it carries it (a paper of yours, by"
              " its see-through alone) with its picture kept beside it",
              pid and payload_of(pid).get("wrap") == {"paper": {"see": 0}} and st == 200,
              {"id": pid, "wrap": pid and payload_of(pid).get("wrap"), "/paper": st})
        # DELETE, FOR ONE OF YOURS (the owner's A, Dec 3): beside Draw on it,
        # asked once on itself with the line above asking; a tap elsewhere puts
        # it back; the second tap deletes it and the shelf goes back to
        # Confetti; the post made in it keeps its paper.
        DEL = """() => { const d = postWrapDel, r = d.getBoundingClientRect(), w = postWrapDraw.getBoundingClientRect(), a = document.activeElement;
          return { shown: !d.hidden, armed: d.classList.contains('armed'), label: d.getAttribute('aria-label'), words: d.textContent.trim(),
            hint: postWrapHint.textContent, box: [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10),
            after: Math.round((r.left - w.right) * 10) / 10, row: Math.abs(r.top - w.top) < 1,
            focus: a ? (a.id || (a.dataset && a.dataset.paper) || a.tagName) : null }; }"""
        # Ink on ground, as painted (the button's own ground is opaque), at rest
        # and asking, in both themes; and the paint itself beside the drafts
        # sheet's Delete (same role, same token), read off one made for it.
        INK = """() => { const lum = c => { const m = c.match(/[\\d.]+/g).map(Number);
            const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
            return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
          const d = postWrapDel, root = document.documentElement, was = root.getAttribute('data-theme');
          const row = document.createElement('div'), dd = document.createElement('button');
          row.className = 'sdrafts-row'; dd.className = 'draft-act draft-del'; row.appendChild(dd); document.body.appendChild(row);
          const ratio = {}, paint = {}, drafts = {};
          for (const t of ['light', 'dark']) { root.setAttribute('data-theme', t);
            for (const armed of [false, true]) { d.classList.toggle('armed', armed); dd.classList.toggle('armed', armed);
              const cs = getComputedStyle(d), ds = getComputedStyle(dd), k = t + (armed ? ' asking' : '');
              const a = lum(cs.color), b = lum(cs.backgroundColor);
              ratio[k] = Math.round((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05) * 10) / 10;
              paint[k] = armed ? [cs.color, cs.backgroundColor] : [cs.color]; drafts[k] = armed ? [ds.color, ds.backgroundColor] : [ds.color]; } }
          d.classList.remove('armed'); row.remove(); if (was) root.setAttribute('data-theme', was);
          return { ratio, same: JSON.stringify(paint) === JSON.stringify(drafts), paint }; }"""
        pg.reload()
        pg.wait_for_timeout(1500)
        pg.evaluate("(d) => loadSkribl(d)", CAT)
        pg.wait_for_timeout(1000)
        open_sheet(pg)
        pg.click("#postWrapMode button[data-mode=paper]")
        d0 = d1 = d2 = d3 = ink = gone = left = None
        posted = None
        try:
            pg.wait_for_function("() => SkriblWrapPaper.list().mine.length > 0", timeout=10000)
            pg.click("#postWrapMine .post-wrap-tile")
            pg.wait_for_function("() => SkriblWrapPaper.on()", timeout=10000)
            pg.wait_for_timeout(300)
            d0 = pg.evaluate(DEL)
            ink = pg.evaluate(INK)
            pg.click("#postWrapDel")
            pg.wait_for_timeout(200)
            d1 = pg.evaluate(DEL)
            # A tap anywhere else, as an iPhone makes it: the finger comes down,
            # and focus stays where it was (Safari does not focus a button tapped).
            pg.evaluate("() => postWrapHint.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'touch' }))")
            pg.wait_for_timeout(200)
            d2 = pg.evaluate(DEL)
            pg.click("#postWrapDel")              # asking again; focus leaving it puts it back too
            pg.keyboard.press("Tab")
            pg.wait_for_timeout(200)
            d2["tabbed"] = pg.evaluate("() => postWrapDel.classList.contains('armed')")
            pg.click("#postWrapDel")
            pg.click("#postWrapDel")
            pg.wait_for_function("() => SkriblWrapPaper.state().name === 'confetti' && postWrapDel.hidden", timeout=10000)
            pg.wait_for_timeout(400)
            d3 = pg.evaluate(DEL)
            gone = pg.evaluate(PAPER)
            left = pg.evaluate("() => SkriblDraftStore.keys().then(k => k.filter(x => x.indexOf('paper:') === 0).length)")
            posted = http("GET", BASE + "/s/" + str(pid) + "/paper")[0] if pid else None
        except Exception as exc:              # nothing to delete, or it never went: red, not a crash
            gone = {"error": str(exc)[:200]}
        check("Delete shows only for one of Yours (not for a ready-made paper, nor a new one, which has Save), 8px"
              " after Draw on it in its row, the sheet's 44px button, in the drafts sheet's Delete ink and red:"
              " at least 4.5:1 at rest and asking, light and dark",
              bool(not at0["del"] and not at1["del"] and at2["del"] and d0 and d0["shown"] and not d0["armed"]
                   and d0["words"] == "Delete" and d0["label"] == "Delete this paper" and d0["after"] == 8
                   and d0["row"] and d0["box"][3] == 44 and ink and min(ink["ratio"].values()) >= 4.5 and ink["same"]),
              {"ready": at0["del"], "new": at1["del"], "yours": at2["del"], "Delete": d0, "contrast": ink})
        check("asked once, on itself: the first tap turns it red and the line above asks, the button keeping its word,"
              " its box and its place; a tap anywhere else (focus staying, as on an iPhone) puts it back, and so"
              " does focus leaving it; the second tap deletes it: gone from Yours"
              " and this browser, the shelf back on Confetti (focus with it), the line saying a post made in it"
              " keeps its paper, which it does",
              bool(d1 and d1["armed"] and d1["words"] == "Delete" and d1["box"] == d0["box"]
                   and d1["hint"] == "Tap Delete again to delete this paper."
                   and d1["label"] == "Tap again to delete this paper"
                   and d2 and not d2["armed"] and d2["hint"] == d0["hint"] and d2["label"] == "Delete this paper"
                   and d2["focus"] == "postWrapDel" and d2["tabbed"] is False
                   and d3 and not d3["shown"] and d3["hint"] == "Deleted. Anything you posted in it keeps its paper."
                   and d3["focus"] == "confetti" and gone.get("st", {}).get("name") == "confetti"
                   and gone.get("pressed") == ["confetti"] and gone.get("list", {}).get("mine") == []
                   and not gone.get("mine") and left == 0 and posted == 200),
              {"asking": d1, "put back": d2, "deleted": d3,
               "after": {k: gone.get(k) for k in ("st", "pressed", "mine", "error")} if gone else None,
               "on the device": left, "the post's paper": posted})
        ctx.close()
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, "/flip")
        pg.set_input_files("#draftInput", str(WAVE))
        pg.wait_for_timeout(1200)
        open_sheet(pg)
        pg.click("#postWrapMode button[data-mode=paper]")
        pg.wait_for_timeout(800)
        flip = layer_draw(pg, "#postWrapPlus", 1)
        check("Flip: the same + opens the same Pad over its sheet, its page faint under the pen, and the paper"
              " comes back as New",
              flip["under"] and flip["under"]["strokes"] > 0 and pg.evaluate("() => SkriblWrapPaper.state().name") == "new",
              flip)
        ctx.close()

    if part("account"):
        print("\nYOURS WITH THE ACCOUNT: a real host with sign-in (examples/host_app), its own server")
        import socket, subprocess, tempfile, time
        with socket.socket() as so:
            so.bind(("127.0.0.1", 0))
            port = so.getsockname()[1]
        host = f"http://127.0.0.1:{port}"
        tmp = tempfile.mkdtemp()
        env = dict(os.environ, EXAMPLE_DATABASE_URL=f"sqlite:///{tmp}/example.db", EXAMPLE_SECRET="harness-wrappaper",
                   SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_MAX_PAPERS="2", PYTHONPATH=str(ROOT))
        ex = ROOT / "examples" / "host_app"
        subprocess.run([sys.executable, "-c", "import app as ex; a = ex.create_app(); ctx = a.app_context(); ctx.push();"
                        " ex.db.create_all(); ex.db.session.add_all([ex.User(handle='ada'), ex.User(handle='grace')]);"
                        " ex.db.session.commit()"], cwd=str(ex), env=env, check=True, capture_output=True)
        log = open(os.path.join(tmp, "server.log"), "w+b")
        proc = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(port), "--no-reload"],
                                cwd=str(ex), env=env, stdout=subprocess.DEVNULL, stderr=log)
        try:
            for _ in range(100):
                try:
                    socket.create_connection(("127.0.0.1", port), 0.3).close()
                    break
                except OSError:
                    time.sleep(0.2)
            API = """([m, path, body]) => fetch('/skribl/api/papers' + path, { method: m, credentials: 'same-origin',
              headers: Object.assign({ 'Content-Type': 'application/json' }, window.SKRIBL_CSRF_TOKEN ? { 'X-Skribl-CSRF': SKRIBL_CSRF_TOKEN } : {}),
              body: body ? JSON.stringify(body) : undefined }).then(async r => [r.status, await r.json().catch(() => null)])"""
            MAKE = """() => { const c = document.createElement('canvas'); c.width = 400; c.height = 300; const x = c.getContext('2d');
              x.fillStyle = '#fc8'; x.fillRect(0, 0, 400, 300); const t = document.createElement('canvas'); t.width = 80; t.height = 60;
              t.getContext('2d').drawImage(c, 0, 0, 80, 60); return { picture: c.toDataURL('image/jpeg', 0.9), thumbnail: t.toDataURL('image/jpeg', 0.8) }; }"""

            def sign_in(pg, i):
                pg.goto(host + "/")
                pg.select_option("select[name=uid]", index=i)
                pg.click("button:has-text('Sign in')")
                pg.wait_for_timeout(500)

            def sheet(pg):
                pg.goto(host + "/skribl/skribl-pad")
                pg.wait_for_timeout(1500)
                pg.evaluate("(d) => loadSkribl(d)", CAT)
                pg.wait_for_timeout(1000)
                pg.click("#postBtn")
                pg.wait_for_timeout(800)
                pg.click("#postWrapMode button[data-mode=paper]")
                pg.wait_for_timeout(1500)

            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            pg.goto(host + "/skribl/skribl-pad")
            pg.wait_for_timeout(1200)
            one = pg.evaluate(MAKE)
            out = pg.evaluate(API, ["GET", "", None])[0]
            # Signed out: one paper kept on this device, then signed in.
            sheet(pg)
            pg.evaluate("(p) => SkriblWrapPaper.fresh({ picture: p.picture, drawing: null }).then(() => SkriblWrapPaper.save())", one)
            dev0 = pg.evaluate("() => SkriblDraftStore.keys().then(k => k.filter(x => x.indexOf('paper:') === 0).length)")
            sign_in(pg, 0)
            sheet(pg)
            try:
                pg.wait_for_function("() => SkriblWrapPaper.state().where === 'account'"
                                     " && SkriblWrapPaper.list().mine.length > 0", timeout=15000)
            except Exception:
                pass                          # read below: red, not a crash
            listed = pg.evaluate(API, ["GET", "", None])
            dev1 = pg.evaluate("() => SkriblDraftStore.keys().then(k => k.filter(x => x.indexOf('paper:') === 0).length)")
            check("signed out a paper is kept on this device; signed in, it is joined to the account and taken off the device",
                  out == 401 and dev0 == 1 and listed[0] == 200 and len(listed[1]["items"]) == 1 and dev1 == 0,
                  {"signed out": out, "device before": dev0, "account": [listed[0], len((listed[1] or {}).get("items", []))], "device after": dev1})
            pid = (listed[1]["items"] or [{"id": "none"}])[0]["id"]
            nocsrf = pg.evaluate("(b) => fetch('/skribl/api/papers', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) }).then(r => r.status)", one)
            svg = pg.evaluate(API, ["POST", "", {"picture": "data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=", "thumbnail": one["thumbnail"]}])[0]
            second = pg.evaluate(API, ["POST", "", one])[0]
            third = pg.evaluate(API, ["POST", "", one])
            mine = pg.evaluate(API, ["GET", "/" + pid, None])
            ctx.close()
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            sign_in(pg, 1)
            pg.goto(host + "/skribl/skribl-pad")
            pg.wait_for_timeout(1200)
            theirs = [pg.evaluate(API, ["GET", "/" + pid, None])[0], pg.evaluate(API, ["DELETE", "/" + pid, None])[0],
                      len(pg.evaluate(API, ["GET", "", None])[1]["items"])]
            ctx.close()
            check("the server: CSRF on writes, only a picture is a picture, the cap is 409 in kind words; its owner reads it whole;"
                  " anybody else's is the same 404 for read and delete, and their own list is empty",
                  nocsrf == 403 and svg == 400 and second == 201 and third[0] == 409 and "Delete one" in (third[1] or {}).get("error", "")
                  and mine[0] == 200 and mine[1]["picture"].startswith("data:image/jpeg") and theirs == [404, 404, 0],
                  {"no CSRF": nocsrf, "svg": svg, "second": second, "third": third, "owner": mine[0], "another": theirs})
            # Delete on the sheet, signed in: the paper goes from the account.
            ctx = b.new_context(**PHONE)
            pg = ctx.new_page()
            sign_in(pg, 0)
            sheet(pg)
            try:
                pg.wait_for_function("() => SkriblWrapPaper.list().mine.length > 1", timeout=15000)
                pg.click(f"#postWrapMine .post-wrap-tile[data-paper='mine:{pid}']")
                pg.wait_for_function("() => !postWrapDel.hidden", timeout=10000)
                pg.click("#postWrapDel")
                pg.click("#postWrapDel")
                pg.wait_for_function("() => SkriblWrapPaper.state().name === 'confetti'", timeout=10000)
                left = [i["id"] for i in pg.evaluate(API, ["GET", "", None])[1]["items"]]
            except Exception as exc:          # red, not a crash
                left = str(exc)[:160]
            # Left asking, it puts itself back after 20 s (the drafts' safety
            # net): the page's clock is made Playwright's for this, last, as
            # nothing in this page runs after it.
            waits = None
            try:
                pg.click("#postWrapMine .post-wrap-tile")
                pg.wait_for_function("() => !postWrapDel.hidden", timeout=10000)
                pg.clock.install()
                pg.click("#postWrapDel")
                pg.wait_for_timeout(200)
                waits = [pg.evaluate("() => postWrapDel.classList.contains('armed')")]
                pg.clock.fast_forward(19000)
                pg.wait_for_timeout(100)
                waits.append(pg.evaluate("() => postWrapDel.classList.contains('armed')"))
                pg.clock.fast_forward(1500)
                pg.wait_for_timeout(100)
                waits.append(pg.evaluate("() => [postWrapDel.classList.contains('armed'), postWrapHint.textContent]"))
            except Exception as exc:          # red, not a crash
                waits = str(exc)[:160]
            ctx.close()
            check("signed in, Delete on the sheet takes the paper off the account; the other stays; and left asking,"
                  " Delete puts itself back after 20 s (still asking at 19)",
                  isinstance(left, list) and pid not in left and len(left) == 1
                  and isinstance(waits, list) and waits[:2] == [True, True] and waits[2][0] is False
                  and waits[2][1].startswith("Yours."),
                  {"deleted": pid, "left": left, "asking at 0, 19 and 20.5 s": waits})
        finally:
            proc.terminate()
            proc.wait(timeout=10)

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
