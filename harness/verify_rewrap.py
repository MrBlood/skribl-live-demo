#!/usr/bin/env python3
"""Wrap it again: a posted drawing's wrap, changed by its author.

THE OWNER, Dec 2 (DECISIONS.md, "Wrap, mocked", answer 11): "Wrap it again",
the first line of your own post's menu, opens the drawing in the editor it was
made in with the Post sheet wrap-only, and "Save the wrap" changes what shows
before Play everywhere at once; the drawing and everything people gave it stay
as they are.

WHAT IS ASKED, AND HOW IT IS READ
  * THE PAD, ?wrap=<id> (on the shared server, an anonymous post whose key is
    in this browser's posted list): the sheet opens wrap-only, its own head and
    words ("Wrap it again", the title and "Only the wrap changes.", "Save the
    wrap", no paper plane), the Wrap row and nothing a post asks; the author's
    own Pad draft is untouched (the slot's bytes, before and after).
  * SAVED: the server keeps the wrap (the drawing's `wrap`), the card is the
    new moment (its pixels apart from before), and the page goes back: with
    no page of this site before it, the drawing's link page, which rests on
    the moment. Fetched to wrap, it is not counted as a play (its views,
    before and after).
  * WHO MAY, AND WHAT: without the key, "not found"; a moment cut through a
    line, a page on a Pad, a key the route does not take, a picture that is
    not a picture: refused, and nothing changed.
  * CHANGED SINCE (Jan 1): opened by the address it had before a change, from a page that was open since
    or a list that never heard of it, it is the drawing as it is now, and what is saved is that one's; the
    Library's Edit the same.
  * FLIP, ?wrap=<id>: the strip, a page tapped, saved as `wrap: { page }`; the
    link page rests on it; the author's own Flip draft untouched.
  * THE SITE (a server of its own, the Skribl site on): since Edit post (Dec 9,
    the owner's "all yes, build it"; DECISIONS.md, "Edit post, built") Wrap it
    again is inside the edit: your own post's menu says Edit post first and no
    longer Wrap it again (someone else's has neither); Make as Edit post has
    Wrap it again beside Edit drawing, which opens the editor that made it on
    its own Post sheet, the Wrap row there; a moment chosen, Add to post and
    Save keep it as the drawing's wrap, and the way back is the post's page.
"""
import base64
import io
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)
PART = [p for p in (os.environ.get("REWRAP_PART") or "").split(",") if p]


def part(name):
    return not PART or name in PART


try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence Wrap it again works.")
    raise SystemExit(77)
import browsing  # noqa: E402

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
CAT = json.loads((DEMOS / "cat.json").read_text())
WAVE = DEMOS / "flip-wave.json"
SENTINEL = '{"sentinel":"the author\'s own draft, never touched"}'

DIFF = """([a, b]) => Promise.all([a, b].map(src => new Promise(res => { const im = new Image();
  im.onload = () => { const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
    const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height); res(x.getImageData(0, 0, c.width, c.height).data); };
  im.onerror = () => res(null); im.src = src; }))).then(([p, q]) => { if (!p || !q || p.length !== q.length) return -1; let n = 0;
  for (let i = 0; i < p.length; i += 4) if (Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 60) n++;
  return n; })"""
IMG_INK = """(srcs) => Promise.all(srcs.map(src => new Promise(res => { const im = new Image();
  im.onload = () => { const c = document.createElement('canvas'); c.width = 200; c.height = Math.round(200 * im.height / im.width);
    const x = c.getContext('2d'); x.drawImage(im, 0, 0, c.width, c.height); const d = x.getImageData(0, 0, c.width, c.height).data;
    let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 128 && d[i] + d[i + 1] + d[i + 2] < 420) n++;
    res({ ink: n, w: im.naturalWidth, h: im.naturalHeight }); };
  im.onerror = () => res(null); im.src = src; })))"""
CANVAS_INK = """(sel) => { const cv = document.querySelector(sel); const c = document.createElement('canvas');
  c.width = 200; c.height = Math.round(200 * cv.height / cv.width); const x = c.getContext('2d');
  x.drawImage(cv, 0, 0, c.width, c.height); const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 128 && d[i] + d[i + 1] + d[i + 2] < 420) n++; return n; }"""
SHEET = """() => ({ cls: postSheet.className, head: document.querySelector('#postSheet .export-head').textContent.trim(),
  sub: postSub.textContent, label: postSubmitLabel.textContent, plane: !!postSubmitIcon && !postSubmitIcon.hasAttribute('hidden'),
  wrap: !postWrap.hidden, title: postTitleInput.getClientRects().length > 0, caption: postCaptionInput.getClientRects().length > 0 || postCaptionAdd.getClientRects().length > 0,
  open: !postOverlay.hidden })"""


def http(method, url, body=None, headers=None):
    h = {"Content-Type": "application/json"} if body is not None else {}
    h.update(headers or {})
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def payload_of(base, public_id):
    st, text = http("GET", f"{base}/api/skribls/{public_id}?for=wrap")
    return json.loads(text).get("skribl", {}) if st == 200 else {}


def views_of(base, public_id):
    st, text = http("GET", f"{base}/api/skribls/meta?ids={public_id}")
    try:
        items = json.loads(text).get("items") or []
        return items[0].get("views") if items else None
    except ValueError:
        return None


def goto(pg, base, path):
    browsing.goto(pg, base, path)
    pg.wait_for_timeout(900)
    pg.evaluate("() => { window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide(); }")


def post_from(pg, title):
    pg.click("#postBtn")
    pg.wait_for_selector("#postSheet", state="visible")
    pg.wait_for_timeout(500)
    pg.fill("#postTitleInput", title)
    with pg.expect_response(lambda r: r.request.method == "POST" and "/api/skribls" in r.url, timeout=30000) as got:
        pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postDone:not([hidden])", timeout=30000)
    pg.wait_for_timeout(500)
    return got.value.json().get("id")


def save_wrap(pg):
    with pg.expect_response(lambda r: r.request.method == "PUT" and r.url.endswith("/wrap"), timeout=30000) as got:
        pg.click("#postSubmitBtn")
    return got.value.status


def rest_ink(pg, base, public_id):
    pg.goto(f"{base}/s/{public_id}")
    pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
    pg.wait_for_timeout(800)
    return pg.evaluate(CANVAS_INK, "#canvas")


with sync_playwright() as p:
    b = p.chromium.launch()

    if part("pad") or part("refuse"):
        print("\nTHE PAD: Wrap it again, on the standalone Skribl")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, BASE, "/skribl-pad")
        pg.evaluate("(d) => loadSkribl(d)", CAT)
        pg.wait_for_timeout(1000)
        pid = post_from(pg, "Wrapped again")
        tok = pg.evaluate("(id) => (SkriblPosted.list().find(e => e.id === id) || {}).tok", pid)
        before_card = f"{BASE}/s/{pid}/card.png"
        card0 = pg.evaluate("(u) => fetch(u).then(r => r.blob()).then(b => new Promise(res => { const f = new FileReader();"
                            " f.onload = () => res(f.result); f.readAsDataURL(b); }))", before_card)
        sharp0 = pg.evaluate("(u) => fetch(u).then(r => r.blob()).then(b => new Promise(res => { const f = new FileReader();"
                             " f.onload = () => res(f.result); f.readAsDataURL(b); }))", f"{BASE}/s/{pid}/poster?w=l")
        # The author's own draft, set where nothing writes one (the Pad flushes
        # its own draft as it is left) and nothing counts a play (a play is
        # counted once a day a person, so an earlier one would hide this one):
        # the Gallery, where an unlisted drawing is not shown.
        pg.goto(f"{BASE}/gallery")
        pg.wait_for_timeout(500)
        pg.evaluate("(s) => localStorage.setItem('skribl_autosave_v1', s)", SENTINEL)
        views0 = views_of(BASE, pid)
        goto(pg, BASE, f"/skribl-pad?wrap={pid}")
        pg.wait_for_function("() => !postOverlay.hidden && postSheet.classList.contains('is-rewrap')", timeout=20000)
        pg.wait_for_timeout(600)
        views1 = views_of(BASE, pid)
        sh = pg.evaluate(SHEET)
        check("?wrap= opens the Pad on the posted drawing with its sheet wrap-only: its own head and words, the Wrap"
              " row, and nothing a post asks",
              "is-rewrap" in sh["cls"] and sh["head"] == "Wrap it again" and sh["sub"] == "Wrapped again · Only the wrap changes."
              and sh["label"] == "Save the wrap" and not sh["plane"] and sh["wrap"] and not sh["title"] and not sh["caption"],
              sh)
        if part("pad"):
            k = pg.evaluate("() => Math.round(+postWrapRange.max * 0.5)")
            pg.evaluate("(v) => { postWrapRange.value = String(v); postWrapRange.dispatchEvent(new Event('input')); }", k)
            pg.wait_for_timeout(400)
            st = save_wrap(pg)
            pg.wait_for_url(f"**/s/{pid}", timeout=10000)
            slot = pg.evaluate("() => localStorage.getItem('skribl_autosave_v1')")
            pay = payload_of(BASE, pid)
            starts = [i for i, s in enumerate(CAT["frames"][0]["strokes"]) if i == 0 or s.get("start")]
            diff = pg.evaluate(DIFF, [card0, f"{BASE}/s/{pid}/card.png?again=1"])
            check("saved: the drawing keeps the wrap, its card is the new moment, the page went back to its link page,"
                  " and the author's own Pad draft is the bytes it was",
                  st == 200 and pay.get("wrap") == {"at": starts[k]} and diff > 40 and slot == SENTINEL,
                  {"PUT": st, "wrap": pay.get("wrap"), "want": starts[k], "card pixels apart": diff,
                   "draft untouched": slot == SENTINEL, "now at": pg.url})
            # THE SHARP ONE GOES WITH THE CARD (lib/rewrap.js; the owner, Dec 13:
            # "The resolution on the feed images is poor"): the feed rests on
            # it whole, so it is the new moment too, of the drawing's shape,
            # with less ink than the drawing whole it was.
            s_diff = pg.evaluate(DIFF, [sharp0, f"{BASE}/s/{pid}/poster?w=l&again=1"])
            s_ink = pg.evaluate(IMG_INK, [sharp0, f"{BASE}/s/{pid}/poster?w=l&again=1"])
            cs = (payload_of(BASE, pid).get("canvasSize") or {})
            ar = (cs.get("cssWidth") or 0) / (cs.get("cssHeight") or 1)
            check("...and its sharp one is the new moment too (the feed rests on it): of the drawing's shape, less ink"
                  " than the drawing whole it was, and not the picture it was",
                  s_diff > 40 and s_ink and s_ink[0] and s_ink[1] and 0 < s_ink[1]["ink"] < s_ink[0]["ink"] * 0.97
                  and abs(s_ink[1]["w"] / s_ink[1]["h"] - ar) < 0.01,
                  {"pixels apart": s_diff, "before": s_ink and s_ink[0], "after": s_ink and s_ink[1], "shape": round(ar, 4)})
            moment = rest_ink(pg, BASE, pid)
            pg.click("#playerPlayBtn")
            pg.wait_for_timeout(150)
            pg.evaluate("() => window.__skriblPlayerSeek(1)")
            pg.wait_for_timeout(900)
            whole = pg.evaluate(CANVAS_INK, "#canvas")
            check("the link page rests on the new moment (less ink than the drawing's end)",
                  0 < moment < whole * 0.97, {"ink at rest": moment, "at the end": whole})
            check("fetched to wrap, it is not counted as a play (its views before and after the editor opened on it)",
                  views0 is not None and views1 == views0, {"before": views0, "after": views1})
        if part("refuse"):
            pic = card0
            was = payload_of(BASE, pid).get("wrap")
            u = f"{BASE}/api/skribls/{pid}/wrap"
            got = {
                "no key": http("PUT", u, {"wrap": None, "thumbnail": pic})[0],
                "mid-line": http("PUT", u, {"wrap": {"at": 3}, "thumbnail": pic, "deleteToken": tok})[0],
                "page on a Pad": http("PUT", u, {"wrap": {"page": 0}, "thumbnail": pic, "deleteToken": tok})[0],
                "extra key": http("PUT", u, {"wrap": None, "thumbnail": pic, "deleteToken": tok, "title": "x"})[0],
                "not a picture": http("PUT", u, {"wrap": None, "thumbnail": "data:image/png;base64,bm90IGEgcG5n",
                                                 "deleteToken": tok})[0],
                "no picture": http("PUT", u, {"wrap": None, "deleteToken": tok})[0],
            }
            now = payload_of(BASE, pid).get("wrap")
            check("without the author's key: not found; a moment cut through a line, a page on a Pad, a key the route"
                  " does not take, a picture that is not one, or none: refused, and the wrap is as it was",
                  got == {"no key": 404, "mid-line": 400, "page on a Pad": 400, "extra key": 400,
                          "not a picture": 400, "no picture": 400} and now == was and tok,
                  {"answers": got, "wrap before": was, "after": now, "key": bool(tok)})
        ctx.close()

    if part("changed"):
        print("\nCHANGED SINCE: opened by the address it had before")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, BASE, "/skribl-pad")
        pg.evaluate("(d) => loadSkribl(d)", CAT)
        pg.wait_for_timeout(1000)
        was = post_from(pg, "Changed since")
        tok = pg.evaluate("(id) => (SkriblPosted.list().find(e => e.id === id) || {}).tok", was)
        st, text = http("PUT", f"{BASE}/api/skribls/{was}", {"payload": payload_of(BASE, was), "deleteToken": tok})
        now = json.loads(text).get("id")
        goto(pg, BASE, f"/skribl-pad?wrap={was}")
        pg.wait_for_function("() => !postOverlay.hidden && postSheet.classList.contains('is-rewrap')", timeout=20000)
        pg.wait_for_timeout(600)
        k = pg.evaluate("() => Math.round(+postWrapRange.max * 0.5)")
        pg.evaluate("(v) => { postWrapRange.value = String(v); postWrapRange.dispatchEvent(new Event('input')); }", k)
        pg.wait_for_timeout(400)
        saved = save_wrap(pg)
        pg.wait_for_url(f"**/s/{now}", timeout=10000)
        starts = [i for i, x in enumerate(CAT["frames"][0]["strokes"]) if i == 0 or x.get("start")]
        kept = payload_of(BASE, now).get("wrap")
        check("Wrap it again opened by an earlier address: the wrap is saved to the drawing as it is now, and the page goes to that one's",
              st == 200 and now and now != was and saved == 200 and kept == {"at": starts[k]}, {"changed": st, "PUT": saved, "wrap": kept, "want": starts[k]})
        # (The list still has it by its earlier address, as where the answer to a change never came.)
        goto(pg, BASE, f"/skribl-pad?edit={was}")
        pg.wait_for_function("() => window.SkriblReedit && typeof pointsFlat === 'function' ? pointsFlat().length > 50 : document.getElementById('postBtn')", timeout=20000)
        pg.wait_for_timeout(1200)
        said = pg.evaluate("(d) => SkriblReedit.save(d)", payload_of(BASE, now))
        mine = pg.evaluate("() => SkriblPosted.list().map(e => e.id)")
        newest = json.loads(http("GET", f"{BASE}/api/skribls/{was}?for=wrap")[1]).get("id")
        check("...and Edit from a list that never heard of the change: it is saved, and the list has the drawing by its address as it is now",
              said is None and newest not in (was, now) and mine.count(newest) == 1 and was not in mine, {"said": said, "the list": mine, "was": was, "then": now, "now": newest})
        ctx.close()

    if part("flip"):
        print("\nFLIP: Wrap it again")
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        goto(pg, BASE, "/flip")
        pg.set_input_files("#draftInput", str(WAVE))
        pg.wait_for_timeout(1200)
        pid = post_from(pg, "A Flip wrapped again")
        pg.goto(f"{BASE}/s/{pid}")
        pg.wait_for_timeout(500)
        pg.evaluate("(s) => localStorage.setItem('skribl_flip_autosave_v1', s)", SENTINEL)
        goto(pg, BASE, f"/flip?wrap={pid}")
        pg.wait_for_function("() => !postOverlay.hidden && postSheet.classList.contains('is-rewrap')", timeout=20000)
        pg.wait_for_timeout(800)
        n = pg.evaluate("() => postWrapPages.children.length")
        pick = 4
        pg.locator(f"#postWrapPages .post-wrap-page[data-page='{pick}']").click()
        pg.wait_for_timeout(300)
        st = save_wrap(pg)
        pg.wait_for_url(f"**/s/{pid}", timeout=10000)
        slot = pg.evaluate("() => localStorage.getItem('skribl_flip_autosave_v1')")
        pay = payload_of(BASE, pid)
        pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
        pg.wait_for_timeout(800)
        at = pg.evaluate("() => window.__skriblPlayerPage()")
        check("Flip opens wrap-only on its pages; a page tapped and saved is the drawing's wrap, the link page rests"
              " on it, and the author's own Flip draft is the bytes it was",
              n == 10 and st == 200 and pay.get("wrap") == {"page": pick} and at == pick and slot == SENTINEL,
              {"tiles": n, "PUT": st, "wrap": pay.get("wrap"), "rests on": at, "draft untouched": slot == SENTINEL})
        ctx.close()

    if part("site"):
        print("\nTHE SITE: the menu's first line, and the way back")
        tmp = tempfile.mkdtemp(prefix="rewrap-")
        db = os.path.join(tmp, "site.db")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        site = f"http://localhost:{port}"
        first = "first-" + secrets.token_urlsafe(18)
        env = dict(os.environ, DATABASE_URL=f"sqlite:///{db}", SECRET_KEY="verify-rewrap-" + secrets.token_hex(8),
                   SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=first, SKRIBL_STAND_IN="0",
                   SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
        for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
                  "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS"):
            env.pop(k, None)
        subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
                       cwd=ROOT, env=env, check=True, capture_output=True, timeout=120)
        log = open(os.path.join(tmp, "server.log"), "w")
        server = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(port), "--no-reload"],
                                  cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for _ in range(120):
                try:
                    with urllib.request.urlopen(site + "/api/skribls?limit=1", timeout=2) as r:
                        if r.status == 200:
                            break
                except Exception:
                    time.sleep(0.25)

            def member(handle, name, link, xff):
                c = b.new_context(**PHONE, extra_http_headers={"X-Forwarded-For": xff})
                page = c.new_page()
                cdp = c.new_cdp_session(page)
                cdp.send("WebAuthn.enable")
                cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
                    "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
                    "isUserVerified": True, "automaticPresenceSimulation": True}})
                page.goto(link)
                page.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }",
                                       timeout=15000)
                page.fill("#joinName", name)
                page.fill("#joinHandle", handle)
                page.evaluate("() => { const a = document.getElementById('joinAge'); a.checked = true;"
                              " a.dispatchEvent(new Event('change', { bubbles: true })); }")
                with page.expect_navigation(timeout=20000):
                    page.click("form[data-passkey] button[type=submit]")
                return c, page

            def invite():
                out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", "invite", "--base", site],
                                     cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
                return out.stdout.strip().splitlines()[-1]

            def site_post(page, words, payload):
                page.goto(site + "/")
                page.wait_for_timeout(600)
                tok = page.evaluate("() => document.querySelector('meta[name=social-csrf]').content")
                return page.evaluate("""([w, d, t]) => fetch('/posts', { method: 'POST', credentials: 'same-origin',
                  headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t },
                  body: JSON.stringify({ words: w, payload: d }) }).then(r => r.json())""", [words, payload, tok])

            ana_ctx, ana = member("ana", "Ana Reyes", site + "/join#" + first, "10.70.0.7")
            mo_ctx, mo = member("modiaz", "Mo Diaz", invite(), "10.70.0.8")
            site_post(ana, "Window cat", CAT)
            site_post(mo, "Mo's cat", CAT)
            ana.goto(site + "/")
            ana.wait_for_timeout(1200)
            cards = ana.evaluate("""() => [...document.querySelectorAll('article.post-card[data-post]')].map(a => ({
              first: a.getAttribute('data-first'), edit: a.getAttribute('data-edit'), skribl: a.getAttribute('data-skribl'),
              post: a.getAttribute('data-post') }))""")
            mine = next((c for c in cards if c["first"] == "Ana"), None)
            theirs = next((c for c in cards if c["first"] == "Mo"), None)

            def menu_for(first):
                ana.locator(f"article.post-card[data-first='{first}'] [data-post-menu]").first.click()
                ana.wait_for_timeout(500)
                got = ana.evaluate("""() => { const rows = [...document.querySelectorAll('.post-act')].filter(x => x.offsetParent);
                  return rows.map(x => x.innerText.split('\\n')[0]); }""")
                return got

            mine_rows = menu_for("Ana")
            ana.keyboard.press("Escape")
            ana.wait_for_timeout(400)
            ana.goto(site + "/")
            ana.wait_for_timeout(1000)
            their_rows = menu_for("Mo")
            ana.goto(site + "/")
            ana.wait_for_timeout(1000)
            back, newest, pay, stopped_at = "", None, {}, ""
            try:
                menu_for("Ana")
                ana.locator(".post-act[data-act='edit']").click()
                ana.wait_for_function("() => { const w = document.getElementById('composeSheet'); return !!w && !w.hidden"
                                      " && w.classList.contains('is-editing') && !w.querySelector('[data-compose-wrap]').hidden; }",
                                      timeout=20000)
                ana.wait_for_timeout(500)
                ana.locator("#composeSheet [data-compose-wrap]").click()
                fe = ana.wait_for_selector("#composePad .facepad-frame", state="attached", timeout=15000)
                ana.wait_for_function("() => { const o = document.getElementById('composePad'); return !o.hidden && o.classList.contains('is-ready'); }",
                                      timeout=30000)
                fr = fe.content_frame()
                fr.wait_for_function("() => !postOverlay.hidden && !document.getElementById('postWrap').hidden", timeout=20000)
                ana.wait_for_timeout(600)
                fr.evaluate("() => { postWrapRange.value = String(Math.round(+postWrapRange.max * 0.4)); postWrapRange.dispatchEvent(new Event('input')); }")
                ana.wait_for_timeout(400)
                fr.click("#postSubmitBtn")
                ana.wait_for_function("() => document.getElementById('composePad').hidden || !document.getElementById('composePad').classList.contains('is-open')",
                                      timeout=15000)
                ana.wait_for_timeout(800)
                with ana.expect_navigation(timeout=30000):
                    ana.locator("#composeSheet [data-compose-post]").click()
                ana.wait_for_timeout(800)
                back = ana.url
                newest = ana.evaluate("() => (document.querySelector('.post-page[data-skribl]') || {}).getAttribute ? document.querySelector('.post-page[data-skribl]').getAttribute('data-skribl') : null")
                pay = payload_of(site, newest) if newest else {}
            except Exception as exc:  # noqa: BLE001 -- a step that could not go on is read as the row below
                stopped_at = str(exc).splitlines()[0][:160] if str(exc) else repr(exc)
            check("Wrap it again is inside Edit post now: your own post's menu says Edit post first and no longer Wrap it"
                  " again (someone else's has neither); in Make's edit it opens the Pad on its own Post sheet, the Wrap"
                  " row there; a moment chosen, Add to post and Save keep it, and the way back is the post's page",
                  mine and mine["edit"] and mine_rows and mine_rows[0] == "Edit post" and "Wrap it again" not in mine_rows
                  and "Edit post" not in their_rows and "Wrap it again" not in their_rows and theirs and not theirs["edit"]
                  and isinstance(pay.get("wrap"), dict) and isinstance(pay["wrap"].get("at"), int)
                  and back.rstrip("/").endswith("/p/" + mine["post"]),
                  {"mine": mine, "theirs": theirs, "my rows": mine_rows[:3], "their rows": their_rows[:3],
                   "wrap": pay.get("wrap"), "newest": newest, "back": back, "stopped": stopped_at})
            ana_ctx.close()
            mo_ctx.close()
        finally:
            server.terminate()
            try:
                server.wait(10)
            except subprocess.TimeoutExpired:
                server.kill()

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
