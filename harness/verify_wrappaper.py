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
  * DRAFTS: a draft (a backup, Undo's snapshot: one document) keeps its
    paper by name and see-through, never its picture; a new drawing starts
    unwrapped; reopened, the paper and its number are back on the sheet.
  * THE SERVER: a wrap in paper without its picture, a picture without a
    wrap in paper, a see-through past 100 and a paper that is not one of
    Skribl's are refused, and nothing changes.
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
          body: JSON.stringify(b) }).then(async r => [r.status, await r.json()])"""
        made = {}
        for name, extra in (("see 101", {"wrap": {"paper": {"see": 101}}, "wrapPaper": pic}),
                            ("not Skribl's", {"wrap": {"paper": {"see": 0, "ready": "lace"}}, "wrapPaper": pic}),
                            ("not a picture", {"wrap": {"paper": {"see": 0}}, "wrapPaper": "data:text/plain;base64,aGk="}),
                            ("no picture", {"wrap": {"paper": {"see": 0}}}),
                            ("no wrap in paper", {"wrapPaper": pic})):
            st, body = pg.evaluate(api, dict(CAT, title="Paper " + name, **extra))
            made[name] = [st, (payload_of(body["id"]).get("wrap") if st == 201 else body.get("error"))]
        ctx.close()
        check("posting, a see-through past 100, a paper not Skribl's and a picture that is not one are refused; a"
              " paper without its picture, or a picture without a paper, is no paper (the post goes, unwrapped)",
              made["see 101"][0] == 400 and made["not Skribl's"][0] == 400 and made["not a picture"][0] == 400
              and made["no picture"] == [201, None] and made["no wrap in paper"] == [201, None], made)

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
