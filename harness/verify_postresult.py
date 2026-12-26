#!/usr/bin/env python3
"""Once a drawing is posted: one row of what to do next, and each button on it says what it did (the Pad and Flip).

THE ROW (the owner, v293, from a phone, "after post on pad"): Watch, Share and
Copy link on one line, each a tap target in the sheet, none wrapping; the form
folded away and the posted title on its card. THE DELETE KEY where somebody
posts without an account (K1), on the sheet's own card, both themes.

AND WHAT A PRESS DID IS SAID WHERE IT WAS PRESSED (the owner, Dec 25: "When you
click copy link or copy drawing link it should say copied somewhere. If you
click a button it should tell you its outcome unless it's a link"). Copy link
and Copy delete key were answered in the editor's own note, which comes up
under this sheet: nobody saw it, and this suite, which pressed Copy link in
both editors at two widths, asked the clipboard and never the person. The
button says "Copied" itself now, painted, its width kept, and is itself again
two seconds on; where the browser won't copy, a line in the sheet says the link
to copy by hand; and the next post's row says nothing of the last one's.

These were verify_ux.py's, as they are, until that suite came near the ten
minutes one is given on CI (514 s here beside two others, Dec 25). The host
that signs people in, and so renders no key row, is still asked there.
"""
import os
import sys

from playwright.sync_api import sync_playwright as _sp

import browsing
import waits
from assertions import make_check

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results)


def draw(page, sel, x0, y0, n=22):
    box = page.locator(sel).bounding_box()
    page.mouse.move(box["x"] + x0, box["y"] + y0)
    page.mouse.down()
    for i in range(n):
        page.mouse.move(box["x"] + x0 + i * 7, box["y"] + y0 + (i % 5) * 5)
    page.mouse.up()
    page.wait_for_timeout(150)


print("\nPOST RESULT — one row of what to do next, and the title stays on screen")
# Owner, v293, from a phone ("after post on pad"): the sheet kept the compose
# form on screen at half opacity with its title and caption wiped, and under
# it two full-width chips stacked. The Pad's became Watch / Share / Copy link
# on one row, Share only where navigator.share is; the form returns to full
# opacity, and the posted title stays in its field as the record of what was
# just posted. Copy link is the mechanism, read from a clipboard stub.
# FLIP POSTS THROUGH THE SAME SHEET NOW (owner: "shouldn't flip and pad look
# the same? flip is not as clean as pad"). Its own card had wrapped Open player
# onto two lines beside one-line buttons, which this would have said, had it
# ever been asked of Flip. So it is asked of both editors.
with _sp() as _pr:
    _prb = waits.instrument(_pr.chromium.launch())
    for _name, _path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
      for _w in (390, 1100):
        _ctx = _prb.new_context(viewport={"width": _w, "height": 844 if _w == 390 else 900})
        _ctx.add_init_script("""Object.defineProperty(navigator, 'share', { configurable: true, value: async (d) => { window.__shared = d; } });
            Object.defineProperty(navigator, 'clipboard', { configurable: true,
                value: { writeText: async (t) => { window.__copied = t; } } });""")
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, _path)
        waits.settle(_pg, 600)
        if _path == "/skribl-pad":
            draw(_pg, "#canvas", 200, 200, n=16)
            _pg.wait_for_timeout(300)
            _pg.click("#recordBtn"); _pg.wait_for_timeout(500)
        else:
            _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            draw(_pg, "#pad", 200, 200, n=16)
            _pg.wait_for_timeout(300)
        _pg.click("#postBtn"); _pg.wait_for_timeout(800)
        if not _pg.locator("#postSheet").count():
            check(f"POST RESULT ({_name}) at {_w}: Watch, Share and Copy link are all offered",
                  False, f"{_name} has no post sheet of the Pad's")
            _ctx.close()
            continue
        _pg.fill("#postTitleInput", "Result probe")
        # K1: the gallery tick's line says what ticking means, and for an
        # anonymous author that a public post comes with a key. Ticked and
        # unticked again, so this probe posts unlisted as before.
        _subs = []
        if _pg.locator("#postPublicInput").count():
            _pg.locator("#postSheet .post-check").click(); _pg.wait_for_timeout(100)
            _subs.append(_pg.text_content("#postPublicSub"))
            _pg.locator("#postSheet .post-check").click(); _pg.wait_for_timeout(100)
            _subs.append(_pg.text_content("#postPublicSub"))
        check(f"DELETE KEY ({_name}) at {_w}: ticking the gallery box says a key comes with a public post, unticking says link only",
              len(_subs) == 2 and "key to delete it from anywhere" in (_subs[0] or "")
              and "link only" in (_subs[1] or ""), str(_subs))
        _pg.click("#postSubmitBtn")
        try:
            _pg.wait_for_selector("#postWatchBtn", state="visible", timeout=20000)
        except Exception:                                        # noqa: BLE001
            check(f"POST RESULT ({_name}) at {_w}: Watch, Share and Copy link are all offered",
                  False, "no Watch after posting")
            _ctx.close()
            continue
        _pg.wait_for_timeout(600)
        _st = _pg.evaluate("""() => {
            const sheet = document.getElementById('postSheet').getBoundingClientRect();
            const btns = ['postWatchBtn', 'postShareBtn', 'postCopyBtn'].map(id => {
              const b = document.getElementById(id); if (!b || b.hidden) return null;
              const r = b.getBoundingClientRect(); const lab = b.querySelector('span:last-child');
            return { id, top: Math.round(r.top), h: Math.round(r.height), right: Math.round(r.right), w: Math.round(r.width),
                     lines: Math.round(10 * lab.getBoundingClientRect().height / parseFloat(getComputedStyle(lab).fontSize)) / 10 }; });
            return { title: document.getElementById('postCardTitle').textContent,
                     form: document.getElementById('postBody').getClientRects().length,
                     sheetRight: Math.round(sheet.right), btns }; }""")
        # The owner, from the iPhone: "Posted!" sat under the buttons with the
        # progress bar, cut off at the screen's edge. It was the title, and is
        # now the Posted! band's (the posted moment, verify_postmoment); the
        # status line, its job done, goes.
        _hd = _pg.evaluate("""() => ({ head: document.getElementById('postDoneHead').textContent.trim(),
            status: document.getElementById('postStatus').hidden })""")
        check(f"POST RESULT ({_name}) at {_w}: the sheet's band says Posted!, and no progress bar is left under the buttons",
              _hd["head"] == "Posted!" and _hd["status"], str(_hd))
        # It stayed in its field, the form at full strength, as the record of
        # what was posted (v293: dimmed and wiped read as lost). The form folds
        # away now, and the card under the band is that record.
        check(f"POST RESULT ({_name}) at {_w}: the posted title is on the posted card",
              _st["title"] == "Result probe", f"card reads {_st['title']!r}")
        check(f"POST RESULT ({_name}) at {_w}: the form folds away, rather than staying dimmed under the result",
              _st["form"] == 0, f"the form's boxes {_st['form']}")
        _b = [x for x in _st["btns"] if x]
        check(f"POST RESULT ({_name}) at {_w}: Watch, Share and Copy link are all offered",
              [x["id"] for x in _b] == ["postWatchBtn", "postShareBtn", "postCopyBtn"], str(_st["btns"]))
        if len(_b) == 3:
            check(f"POST RESULT ({_name}) at {_w}: ...on one row, each a tap target, inside the sheet",
                  max(x["top"] for x in _b) - min(x["top"] for x in _b) <= 1 and min(x["h"] for x in _b) >= 44
                  and max(x["right"] for x in _b) <= _st["sheetRight"], str(_b))
            # "Copy link" wrapped to two lines in a 103px cell on the first cut:
            # the label's box was 2.3x its font size; one line is under 1.3x.
            check(f"POST RESULT ({_name}) at {_w}: no label in the row wraps",
                  all(x["lines"] < 1.6 for x in _b), str([(x["id"], x["lines"]) for x in _b]))
            _pg.click("#postCopyBtn"); _pg.wait_for_timeout(300)
            _c = _pg.evaluate("() => window.__copied || null")
            check(f"POST RESULT ({_name}) at {_w}: Copy link puts the player's absolute link on the clipboard",
                  isinstance(_c, str) and _c.startswith(BASE) and "/s/" in _c, str(_c))
            # IT SAYS SO ITSELF (the owner, Dec 25: "it should say copied somewhere. If you click a button it should tell
            # you its outcome"). The editor's own note said it, under this sheet, where nobody saw it. What did not go is
            # a line under the row, with the link in it.
            _SAYS = """(id) => { const b = document.getElementById(id), w = b.querySelector('span') || b, r = document.createRange(); r.selectNodeContents(w); const q = r.getBoundingClientRect(),
                at = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); return [w.textContent.trim(), !!at && (b === at || b.contains(at)), Math.round(b.getBoundingClientRect().width)]; }"""
            _now = _pg.evaluate(_SAYS, "postCopyBtn"); _pg.wait_for_timeout(1900)
            _then = _pg.evaluate(_SAYS, "postCopyBtn")
            _pg.evaluate("() => { const real = navigator.clipboard.writeText; window.__real = real; navigator.clipboard.writeText = () => Promise.reject(new Error('no')); }")
            _pg.click("#postCopyBtn"); _pg.wait_for_timeout(700)
            _no = _pg.evaluate("""() => { const p = document.getElementById('postSaid') || document.createElement('p'), r = p.getBoundingClientRect(), s = document.getElementById('postSheet').getBoundingClientRect(),
                on = (y) => { const at = document.elementFromPoint(r.left + r.width / 2, y); return !!at && p.contains(at); };
                return { words: p.textContent, painted: r.height > 8 && on(r.top + 3) && on(r.bottom - 3), inside: r.left >= s.left && r.right <= s.right }; }""")
            _pg.evaluate("() => { navigator.clipboard.writeText = window.__real; }")
            _pg.click("#postCopyBtn"); _pg.wait_for_timeout(700)
            _gone = _pg.evaluate("() => (document.getElementById('postSaid') || {}).hidden === true")
            check(f"POST RESULT ({_name}) at {_w}: ...and the button itself says Copied, painted, its width kept, and is Copy link again two seconds on",
                  _now[:2] == ["Copied", True] and _then[:2] == ["Copy link", True] and _now[2] == _then[2], f"{_now}, then {_then}")
            check(f"POST RESULT ({_name}) at {_w}: ...where the browser won't copy, a line under the row says the link, painted, in the sheet; it goes once a copy takes",
                  _c in _no["words"] and _no["painted"] and _no["inside"] and _gone, f"{_no}, gone {_gone}")
        # K1 (SK-AUD-009): the delete key, where you post. Painted (asked of
        # elementFromPoint, not a rect), inside the sheet, a 44px tap, one line,
        # and it copies the very key the posted list holds for this post.
        _k = _pg.evaluate("""() => {
            const row = document.getElementById('postKeyRow'), b = document.getElementById('postKeyBtn');
            if (!row || row.hidden || !b) return null;
            const r = b.getBoundingClientRect(), s = document.getElementById('postSheet').getBoundingClientRect();
            const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            return { painted: !!hit && b.contains(hit), h: Math.round(r.height), inside: r.right <= s.right + 0.5 && r.left >= s.left - 0.5,
                     words: row.textContent.replace(/\\s+/g, ' ').trim() }; }""")
        check(f"DELETE KEY ({_name}) at {_w}: the posted card offers Copy delete key, painted, a 44px tap, inside the sheet",
              bool(_k) and _k["painted"] and _k["h"] >= 44 and _k["inside"]
              and "Only this browser can delete it" in _k["words"], str(_k))
        # THE ROW IS THE SHEET'S CARD (No dinge, the last round, the owner's "All
        # yes", Nov 17): it was 5% of the ink on the lilac paper, a grey-lilac,
        # and Copy delete key on it had to step up a shade. The card with its
        # lilac edge now, and the button on it the plain lilac.
        if _k:
            _kw, _th0 = {}, _pg.evaluate("() => document.documentElement.getAttribute('data-theme')")
            for _th in ("light", "dark"):
                _pg.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", _th); _pg.wait_for_timeout(250)
                _kw[_th] = _pg.evaluate("""() => { const row = document.getElementById('postKeyRow'), b = document.getElementById('postKeyBtn');
                    const want = (css, key) => { const p = document.createElement('i'); p.style.cssText = 'position:absolute;width:0;height:0;' + css;
                      row.appendChild(p); const v = getComputedStyle(p)[key]; p.remove(); return v; };
                    return { row: getComputedStyle(row).backgroundColor, card: want('background-color:var(--menu-card)', 'backgroundColor'),
                             ring: getComputedStyle(row).boxShadow, cardRing: want('box-shadow:var(--card-ring)', 'boxShadow'),
                             btn: getComputedStyle(b).backgroundColor, lilac: want('background-color:var(--btn2-bg)', 'backgroundColor') }; }""")
            _pg.evaluate("(t) => t ? document.documentElement.setAttribute('data-theme', t) : document.documentElement.removeAttribute('data-theme')", _th0)
            check(f"DELETE KEY ({_name}) at {_w}: ...on the sheet's card with its lilac edge, the button the plain lilac, light and dark (it was a grey-lilac wash)",
                  all(v["row"] == v["card"] and v["ring"] == v["cardRing"] and v["ring"] != "none" and v["btn"] == v["lilac"] for v in _kw.values())
                  and _kw["light"]["card"] != _kw["dark"]["card"], str(_kw)[:400])
        if _k:
            _pg.evaluate("() => { window.__copied = null; }")
            _kwas = _pg.evaluate("() => document.getElementById('postKeyRow').getBoundingClientRect().height + ',' + document.getElementById('postKeyBtn').getBoundingClientRect().width")
            _pg.click("#postKeyBtn"); _pg.wait_for_timeout(300)
            _ksays = _pg.evaluate("() => { const b = document.getElementById('postKeyBtn'), r = b.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [b.textContent.trim(), !!at && b.contains(at), document.getElementById('postKeyRow').getBoundingClientRect().height + ',' + r.width]; }")
            check(f"DELETE KEY ({_name}) at {_w}: ...and says Copied itself, the row as it was", _ksays == ["Copied", True, _kwas], f"{_ksays}, was {_kwas}")
            _kc = _pg.evaluate("""() => { const l = (window.SkriblPosted && window.SkriblPosted.list()) || [];
                const e = l.find(x => x.title === 'Result probe' && x.tok); return { copied: window.__copied || null, tok: e ? e.tok : null }; }""")
            check(f"DELETE KEY ({_name}) at {_w}: ...and copies the key the posted list holds for this post",
                  bool(_kc["tok"]) and _kc["copied"] == _kc["tok"], str(_kc)[:160])
        if (_name, _w) == ("Pad", 390):
            # The next post's row says nothing of the last one's: its link, to copy by hand, is not this one's.
            _pg.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject(new Error('no')); }")
            _pg.click("#postCopyBtn"); _pg.wait_for_timeout(500)
            _had = _pg.evaluate("() => (document.getElementById('postSaid') || {}).textContent || ''")
            _pg.click("#postAnotherBtn"); _pg.wait_for_timeout(1200)
            draw(_pg, "#canvas", 150, 300, n=16); _pg.wait_for_timeout(300)
            _pg.click("#recordBtn"); _pg.wait_for_timeout(500)
            _pg.click("#postBtn"); _pg.wait_for_timeout(800)
            _pg.fill("#postTitleInput", "The next one"); _pg.click("#postSubmitBtn")
            try:
                _pg.wait_for_selector("#postWatchBtn", state="visible", timeout=20000)
            except Exception:                                        # noqa: BLE001 -- the row says what was there
                pass
            _pg.wait_for_timeout(500)
            _next = _pg.evaluate("() => { const p = document.getElementById('postSaid'); return [document.getElementById('postCardTitle').textContent, !!p && p.hidden, p ? p.textContent : null]; }")
            check("POST RESULT (Pad) at 390: ...and the next post's row says nothing of the last one's link", "/s/" in _had and _next == ["The next one", True, ""], f"had {_had!r}, then {_next}")
        _ctx.close()
    _prb.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(str(r[1]) for r in bad)))
sys.exit(1 if bad else 0)
