"""The "How it works" help sheet, checked against the app it describes.

WHY THIS EXISTS. Three user-visible changes shipped in v142-v144 — Flip's
title/caption compose step, stylus pressure, and the export sheet's options —
and the help drawer described none of them. It still told Flip users that Post
gives them "a link", the sentence the Pad version had already outgrown.

Help text is the easiest thing in a project to leave behind, because nothing
breaks when it is wrong. This project has the matching precedent in code: the
editor's hardcoded version string drifted NINE releases before anyone noticed.

Two guards:

  1. Every accordion's "N tips" badge equals the number of items rendered
     inside it. Counted in a BROWSER, not in the source — the template carries
     both arms of every `{% if is_flip %}`, so a source count is wrong by
     construction and a guard that is wrong by construction is worse than none.
  2. Each shipped feature has a phrase in the help that could only be there if
     someone updated it.

And with a search typed, nothing it shows is under 12px, its count included
(the owner's "all yes" to every word at 12px, Nov 4).

ITS PAGES ARE A FILE OF THEIR OWN since Dec 26 (skribl/helppages.py), named by
what it says: kept for good by that name alone, never by another, setting no
cookie, and in no page an editor sends.
"""
import gzip
import os
import re
import sys
import time
import urllib.error
import urllib.request
from assertions import make_check
import waits

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

results = []


check = make_check(results, detail_on_pass=False)


def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
          + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    sys.exit(1 if bad else 0)


try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("  [SKIP] playwright unavailable — this suite needs a browser")
    summarise_and_exit()

# A COLOUR THAT GLIDES IS READ WHERE IT LANDS. A disc's background takes
# 0.18s to follow the theme, and a glide moves only as the page draws frames:
# on a busy runner a fixed wait read it a step short (main red after #958,
# sqlite 6/6: Flip's dark disc rgb(52, 43, 89) for its token's rgb(51, 42,
# 88), while postgres 6/6 passed the same tree). So each read waits for the
# element's own animations that end (a loop that never ends is not waited
# on), for three seconds at most, then reads what is painted.
SETTLE = ("await Promise.race([Promise.all(e.getAnimations().filter(a => a.effect && isFinite(a.effect.getComputedTiming().endTime))"
          ".map(a => a.finished.catch(() => null))), new Promise(r => setTimeout(r, 3000))]);")
WEARS = r"""async ([sel, tok]) => { const e = [...document.querySelectorAll(sel)].find(x => !x.closest('[hidden]'));
  if (!e) return null; """ + SETTLE + r""" const p = document.createElement('i'); p.style.cssText = 'position:absolute;width:0;height:0;background-color:' + tok;
  e.parentElement.appendChild(p); const want = getComputedStyle(p).backgroundColor; p.remove();
  return { got: getComputedStyle(e).backgroundColor, want }; }"""   # an element's own paint against its token, resolved where it sits
INK = r"""async ([sel, tok]) => { const e = [...document.querySelectorAll(sel)].find(x => !x.closest('[hidden]') && x.getClientRects().length);
  if (!e) return null; """ + SETTLE + r""" const p = document.createElement('i'); p.style.cssText = 'position:absolute;width:0;height:0;color:' + tok;
  e.parentElement.appendChild(p); const want = getComputedStyle(p).color; p.remove();
  return { got: getComputedStyle(e).color, want }; }"""   # an element's own ink against its token, resolved where it sits

COUNTS = """() => {
  const out = [];
  document.querySelectorAll('.accordion-header').forEach(h => {
    const badge = h.querySelector('.accordion-count');
    const title = h.querySelector('.accordion-title');
    if (!badge) return;
    let body = h.nextElementSibling;
    while (body && !body.classList.contains('accordion-body')) body = body.nextElementSibling;
    const inner = body ? body.querySelectorAll('.help-tip, .help-step').length : -1;
    out.push({ title: title ? title.textContent.trim() : '?',
               stated: badge.textContent.trim(), actual: inner });
  });
  return out;
}"""

print("\nHELP — its pages, a file of their own")


def _get(path):
    req = urllib.request.Request(BASE + path, headers={"Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            SENT[path] = len(raw)
            return r.status, r.headers, (gzip.decompress(raw) if r.headers.get("Content-Encoding") == "gzip" else raw).decode()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, ""


SENT = {}     # what came over the wire, by address


for surface, path in (("the Pad", "/skribl-pad"), ("the Pad in a post", "/skribl-pad?compose=1"), ("Your hand", "/skribl-pad?letters=1"),
                      ("Flip", "/flip"), ("Flip in a post", "/flip?compose=1")):
    _st, _h, page_ = _get(path)
    at = re.search(r'helppages: "([^"]+)"', page_)
    at = at.group(1) if at else ""
    st, h, said = _get(at) if at else (0, {}, "")
    check(f"{surface}: no word of How it works' pages is in the page it opens with, which names the file they come in",
          'id="helpDrawer"' in page_ and "help-tip" not in page_ and "learn-card" not in page_ and "bk-root" not in page_ and bool(at),
          f"named {at!r}; tips in the page {page_.count('help-tip')}")
    loose = len(gzip.compress(page_.encode(), 1))
    check(f"{surface}: ...and the page is packed closely, being waited for whole at every open (security.pack)",
          0 < SENT.get(path, 0) <= 0.92 * loose, f"{SENT.get(path):,} B sent; the quickest packing would be {loose:,} B")
    check(f"{surface}: ...that file holds them all, kept for good, and sets no cookie",
          st == 200 and said.count('class="help-tip"') >= 60 and "bookRoot" in said and "learnViewer" in said
          and h.get("Cache-Control") == "public, max-age=31536000, immutable" and h.get("Content-Encoding") == "gzip"
          and not h.get("Set-Cookie") and h.get("Content-Type", "").startswith("text/javascript"),
          f"{st}; {said.count('class=\"help-tip\"')} tips; {h.get('Cache-Control')}; cookie {h.get('Set-Cookie')}")
    if at:
        st2, h2, said2 = _get(at.split("?")[0] + "?v=0123abcd")
        check(f"{surface}: ...asked for by a name it does not have, it says what is true now, and is not kept",
              st2 == 200 and said2 == said and h2.get("Cache-Control") == "no-cache", f"{st2} {h2.get('Cache-Control')}")
_st, _h, _b = _get("/static/skribl/help/pages/nobody.js")
check("an editor there is not has none", _st == 404, str(_st))

with sync_playwright() as p:
    b = p.chromium.launch()

    for surface, path in (("Flip", "/flip"), ("Pad", "/skribl-pad")):
        print(f"\nHELP — {surface}: the badges match what is inside them")
        pg = b.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + path, wait_until="load")
        pg.wait_for_timeout(1400)
        check(f"{surface} loads with no JS errors", not errs, "; ".join(errs[:2]))

        waits.help_in(pg)
        rows = pg.evaluate(COUNTS)
        check(f"{surface}'s help sheet has accordions to check", len(rows) > 0,
              "found none — the selector is wrong, not the page")

        for row in rows:
            stated = "".join(c for c in row["stated"] if c.isdigit())
            stated = int(stated) if stated else -1
            check(f"{surface} · {row['title']}: badge says {stated}, "
                  f"contains {row['actual']}",
                  stated == row["actual"],
                  "the badge is derived from the DOM by lib/helpsearch.js — a "
                  "mismatch means the lib did not run, not that someone "
                  "mistyped a number")
        # A SECTION OPENS AND CLOSES, by the one shared handler (v320; outside
        # audit V319-009 -- it was written once per editor). Each click must
        # toggle exactly once: a second handler left behind in an editor
        # would toggle it back, and the section would not move.
        tog = pg.evaluate("""() => { openHelpDrawer && openHelpDrawer();
            const h = document.querySelector('#helpDrawer .accordion-header:not(.open)');
            if (!h) return null;
            const b = h.nextElementSibling, seen = [];
            for (let i = 0; i < 2; i++) { h.click();
              seen.push([h.classList.contains('open'), h.getAttribute('aria-expanded'), b.classList.contains('open')]); }
            return seen; }""")
        check(f"{surface}: a section header opens its section, and closes it again",
              tog == [[True, "true", True], [False, "false", False]], str(tog))
        # A HEADER UNDER A POINTER takes Ask's rows' faint lilac (No dinge's
        # leftovers, the owner's "All yes", Nov 17): it turned the control's grey.
        # The headers are How it works' browse view (Ask first, then "browse
        # everything"): they must be on screen for a pointer to rest on them.
        _hv = {}
        _th0 = pg.evaluate("() => document.documentElement.getAttribute('data-theme')")
        try:
            pg.evaluate("() => { const b = document.getElementById('askBrowse'); if (b) b.click(); }")
            pg.wait_for_timeout(700)
            for _th in ("light", "dark"):
                pg.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", _th); pg.wait_for_timeout(200)
                pg.hover("#helpDrawer .accordion-header:not(.open)", timeout=5000); pg.wait_for_timeout(350)
                _hv[_th] = pg.evaluate(WEARS, ["#helpDrawer .accordion-header:hover", "color-mix(in srgb, var(--accent) 6%, var(--menu-card))"])
                pg.mouse.move(2, 2); pg.wait_for_timeout(250)
        except Exception as _e:  # a header not there to rest on is a red row, never a stop
            _hv["stopped"] = repr(_e)[:160]
        pg.evaluate("(t) => t ? document.documentElement.setAttribute('data-theme', t) : document.documentElement.removeAttribute('data-theme')", _th0)
        check(f"{surface}: a section header under the pointer takes the faint lilac Ask's rows do, light and dark (not the control's grey)",
              sorted(_hv) == ["dark", "light"] and all(v and v["got"] == v["want"] for v in _hv.values()), str(_hv))
        # THE DISCS ARE THE SITE'S (No dinge, the last round, the owner's "All
        # yes", Nov 17): the one lilac, the mark in the small violet words' ink,
        # an open section's a step up as the Library's playing row. The
        # see-through tint took what it sat on, and the violet mark read 3.0:1
        # on the lilac in dark.
        _dc, _step = {}, {"light": "rgb(224, 215, 255)", "dark": "rgb(61, 50, 107)"}
        _th0 = pg.evaluate("() => document.documentElement.getAttribute('data-theme')")
        _shut = "#helpDrawer .accordion-header:not(.open) .accordion-icon"
        try:
            for _th in ("light", "dark"):
                pg.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", _th); pg.wait_for_timeout(300)
                _dc[_th] = {"disc": pg.evaluate(WEARS, [_shut, "var(--btn2-bg)"]), "mark": pg.evaluate(INK, [_shut, "var(--accent-ink)"])}
                pg.evaluate("() => document.querySelector('#helpDrawer .accordion-header:not(.open)').click()"); pg.wait_for_timeout(450)
                _dc[_th]["open"] = pg.evaluate("""async () => { const e = document.querySelector('#helpDrawer .accordion-header.open .accordion-icon');
                    if (!e) return null; """ + SETTLE + """ return getComputedStyle(e).backgroundColor; }""")
                pg.evaluate("() => document.querySelector('#helpDrawer .accordion-header.open').click()"); pg.wait_for_timeout(350)
        except Exception as _e:  # a disc not there to read is a red row, never a stop
            _dc["stopped"] = repr(_e)[:160]
        pg.evaluate("(t) => t ? document.documentElement.setAttribute('data-theme', t) : document.documentElement.removeAttribute('data-theme')", _th0)
        check(f"{surface}: a section's disc is the site's, the one lilac with its mark in the small violet words' ink, an open one a step up, light and dark",
              sorted(_dc) == ["dark", "light"]
              and all(_dc[t]["disc"] and _dc[t]["disc"]["got"] == _dc[t]["disc"]["want"]
                      and _dc[t]["mark"] and _dc[t]["mark"]["got"] == _dc[t]["mark"]["want"] and _dc[t]["open"] == _step[t] for t in _step)
              and _dc["light"]["disc"]["want"] != _dc["dark"]["disc"]["want"], str(_dc))
        pg.close()

    # ...AND THE EDITORS DO NOT BIND THEM. Read from the code, not the
    # comments: the mechanism is a query for the header class in app.js or
    # flip.js. lib/helpsearch.js is the one place it may live.
    import re as _re
    _here = os.path.dirname(os.path.abspath(__file__))
    for _f in ("app.js", "flip.js"):
        _src = open(os.path.join(_here, "..", "skribl", "static", _f), encoding="utf-8").read()
        _code = _re.sub(r"/\*.*?\*/|//[^\n]*", "", _src, flags=_re.S)
        check(f"{_f} binds no accordion header of its own (lib/helpsearch.js does, for both)",
              not _re.search(r"querySelectorAll\(\s*['\"][^'\"]*accordion-header", _code))

    print("\nHELP — the shipped features are actually described")
    pg = b.new_page()
    pg.goto(f"{BASE}/flip", wait_until="load")
    pg.wait_for_timeout(1400)
    waits.help_in(pg)
    # textContent, not innerText: the drawer ships closed with every accordion
    # collapsed, so innerText returns only what is on screen and every check
    # below would fail for a reason that has nothing to do with the help copy.
    text = pg.evaluate(
        "() => (document.getElementById('helpDrawer') || document.body)"
        ".textContent.toLowerCase()")

    check("Flip's help says Post asks for a title",
          "title" in text and "caption" in text,
          "Flip's Post step said only 'a link' while Pad's already said "
          "'title and caption' — the same asymmetry the feature fixed")
    check("the help describes stylus pressure",
          "pressure" in text and ("pencil" in text or "ipad" in text),
          "pressure ships on both editors and is documented nowhere")
    check("the help says a mouse is unaffected by pressure",
          "one width" in text or "mouse" in text,
          "without this a mouse user reads pressure as broken")
    check("the help describes the GIF background choice",
          "transparent" in text,
          "Solid/Transparent is a visible control with no explanation")
    check("the help states Size and Pages do not apply to PNG",
          "png" in text and ("current page" in text or "full size" in text),
          "the sheet says 'applies to video and GIF'; the help should agree")
    # v304, at the proofread: the library page and the player's Gallery link.
    # Matched on the words the feature put there, on BOTH editors (the drawer
    # is one partial, but each editor renders its own arm of it).
    check("Flip's help says Delete in Your Skribls takes the Skribl down for everyone, by the key this browser holds",
          "takes the skribl down for everyone" in text and "copy key" in text,
          "until the proofread it said removing a row 'removes the row, not the Skribl' and nothing about Delete")
    check("...and that the shared player links to the Gallery",
          "gallery</strong> to see what others chose to show" in
          pg.evaluate("() => (document.getElementById('helpDrawer') || document.body).innerHTML.toLowerCase()"),
          "the player grew a Gallery link in v304")
    pg.close()
    pg = b.new_page()
    pg.goto(f"{BASE}/skribl-pad", wait_until="load")
    pg.wait_for_timeout(1400)
    waits.help_in(pg)
    ptext = pg.evaluate("() => (document.getElementById('helpDrawer') || document.body).textContent.toLowerCase()")
    check("Pad's help says the same about Delete and the key",
          "takes the skribl down for everyone" in ptext and "copy key" in ptext)
    check("...and about the player's Gallery link", "to see what others chose to show" in ptext)
    pg.close()

    # -----------------------------------------------------------------------
    print("\nHELP — search, on both surfaces")
    #
    # Forty-odd entries across 7 sections is past the point where an accordion alone
    # is findable. These assert the behaviours that make search worth having,
    # not merely that a field exists: cross-section reach, a real empty state,
    # and highlighting that survives repeated keystrokes.
    for surface, path in (("Flip", "/flip"), ("Pad", "/skribl-pad")):
        sp = b.new_page()
        serrs = []
        sp.on("pageerror", lambda e: serrs.append(str(e)))
        sp.goto(BASE + path, wait_until="load")
        sp.wait_for_timeout(1400)
        waits.help_in(sp)
        sp.evaluate("() => { const d = document.getElementById('helpDrawer');"
                    " if (d) { d.hidden = false; d.classList.add('open'); } }")
        sp.wait_for_timeout(250)
        # The reference is Ask's "Everything, by section" (piece two, FUTURE.md 6p).
        sp.click("#askBrowse")
        sp.wait_for_timeout(250)

        check(f"{surface}: the shared search lib is published",
              sp.evaluate("() => !!window.SkriblHelpSearch"),
              "lib/helpsearch.js did not load — both editors fall back to a "
              "plain accordion")
        check(f"{surface}: the search field is present",
              sp.is_visible("#helpSearch"))
        # ROOM UNDER THE TITLE. The field had no top margin and sat on the title
        # band's bottom edge, a drawn line (owner's iPhone, both editors). Since
        # Ask the band is the sheet's own paper with no line, and after v324
        # (the sheets mock, "Tighter") the field sits as far below the title as
        # the first card below it (verify_ask). Held here: no edge drawn for the
        # field to sit on, and at least 16px between the title and the field.
        # Measured at a desk and a phone width.
        for _w, _h in ((1280, 720), (402, 874)):
            sp.set_viewport_size({"width": _w, "height": _h})
            sp.wait_for_timeout(150)
            _gap = sp.evaluate(r"""() => {
              const h = document.querySelector('#helpDrawer .help-drawer-head'), cs = getComputedStyle(h);
              const t = h.querySelector('span').getBoundingClientRect();
              const f = document.querySelector('#helpDrawer .ask-bar .help-search').getBoundingClientRect();
              const line = parseFloat(cs.borderBottomWidth) > 0 && !/rgba\(.*, 0\)$|transparent/.test(cs.borderBottomColor);
              return { title: Math.round(f.top - t.bottom), line, color: cs.borderBottomColor }; }""")
            check(f"{surface} at {_w}px: the search field has room under the title, and no band edge drawn to sit on",
                  _gap["title"] >= 16 and not _gap["line"], str(_gap))
        sp.set_viewport_size({"width": 1280, "height": 720})
        sp.wait_for_timeout(150)

        # A global `input:focus-visible` rule draws a 2px outline at 3px offset.
        # Inside a wrapper that already signals focus with :focus-within, that
        # renders a SECOND ring outside the first — two concentric rounded
        # rects, visible as a doubled right edge. Computed style is the only
        # honest way to check it; the markup looks identical either way.
        sp.focus("#helpSearch")
        sp.wait_for_timeout(150)
        outline = sp.evaluate(
            "() => { const s = getComputedStyle("
            "document.getElementById('helpSearch'));"
            " return s.outlineStyle + ' ' + s.outlineWidth; }")
        check(f"{surface}: the focused field draws no second outline",
              outline.startswith("none") or outline.endswith("0px"),
              f"computed outline is {outline!r} — the wrapper's :focus-within "
              "border makes this a doubled ring")
        # The field must stay visually distinct from the drawer behind it. On
        # --surface-raised it sat ~4% apart in lightness and read as a hairline
        # rather than a control, which is a thing only a rendered comparison
        # can catch — the markup was identical before and after.
        contrast = sp.evaluate(r"""() => {
          const f = document.querySelector('#helpDrawer .help-search');
          const drawer = document.querySelector('#helpDrawer .help-drawer-inner')
                       || document.getElementById('helpDrawer');
          const lum = el => {
            const m = getComputedStyle(el).backgroundColor.match(/[\d.]+/g);
            if (!m) return 0;
            return (0.2126*+m[0] + 0.7152*+m[1] + 0.0722*+m[2]) / 255;
          };
          return { field: lum(f), drawer: lum(drawer) };
        }""")
        delta = abs(contrast["field"] - contrast["drawer"])
        check(f"{surface}: the search field is distinguishable from the drawer",
              delta > 0.008 or contrast["field"] == 0,
              f"luminance delta {delta:.4f} — the field reads as a hairline, "
              "not a control")

        ring = sp.evaluate(
            "() => getComputedStyle(document.querySelector("
            "'#helpDrawer .help-search')).borderTopColor")
        check(f"{surface}: focus is still visible on the wrapper",
              ring not in ("rgba(0, 0, 0, 0)", "transparent"),
              f"border colour is {ring!r} — suppressing the inner outline must "
              "not leave the field with no focus indication at all")

        base_count = sp.inner_text("#helpSearchCount")
        check(f"{surface}: the count states a total before any query",
              "entries" in base_count and "sections" in base_count,
              repr(base_count))

        # "loop" appears in Music, Frames and Export — one query reaching three
        # sections is the thing an accordion structurally cannot do.
        sp.fill("#helpSearch", "loop")
        sp.wait_for_timeout(250)
        # RENDERED visibility, not the `hidden` PROPERTY. The first version of
        # this assertion counted `!h.hidden` and passed while all seven
        # sections were still on screen: `.accordion-header` is `display: flex`,
        # which overrides the UA's `[hidden]{display:none}`. A test that reads
        # the property confirms the JS did what it was told, not that anything
        # disappeared. offsetParent is null only when something genuinely is
        # not laid out.
        VISIBLE = ("() => [...document.querySelectorAll("
                   "'#helpDrawer .accordion-header')]"
                   ".filter(h => h.offsetParent !== null).length")
        open_sections = sp.evaluate(VISIBLE)
        check(f"{surface}: 'loop' reaches more than one section",
              open_sections > 1, f"{open_sections} section(s) matched")
        check(f"{surface}: matches are highlighted",
              sp.evaluate("() => document.querySelectorAll('#helpDrawer mark.help-hit').length") > 0)
        check(f"{surface}: the count switches to matches",
              " of " in sp.inner_text("#helpSearchCount"),
              repr(sp.inner_text("#helpSearchCount")))

        # Highlighting rewrites innerHTML. If the original is not cached, marks
        # nest and compound on every keystroke — the bug this guards.
        for q in ("l", "lo", "loo", "loop", "loo", "lo"):
            sp.fill("#helpSearch", q)
            sp.wait_for_timeout(80)
        nested = sp.evaluate(
            "() => document.querySelectorAll('#helpDrawer mark.help-hit mark').length")
        check(f"{surface}: repeated typing does not nest highlights",
              nested == 0, f"{nested} nested marks — the original HTML is not cached")

        sp.fill("#helpSearch", "zzzznothing")
        sp.wait_for_timeout(250)
        check(f"{surface}: a no-match query shows the empty state",
              sp.is_visible("#helpEmpty"))
        still_shown = sp.evaluate(VISIBLE)
        check(f"{surface}: no section is still RENDERED on no match",
              still_shown == 0,
              f"{still_shown} section(s) still on screen showing a 0 badge — "
              "an explicit `display` is overriding the hidden attribute")

        sp.fill("#helpSearch", "")
        sp.wait_for_timeout(250)
        # A suggestion of a term this surface does not have sends the user
        # straight back into the empty state. "onion" is Flip-only. Since Ask
        # the suggestions are the empty state's own "Try other words, like".
        suggested = sp.evaluate("() => [...document.querySelectorAll('#helpLook .help-empty-sub strong')].map(s => s.textContent.trim())")
        check(f"{surface}: nothing found suggests other words to try", len(suggested) >= 2, str(suggested))
        for term in [t for t in suggested if t]:
            sp.fill("#helpSearch", term)
            sp.wait_for_timeout(180)
            hits = sp.evaluate(VISIBLE)
            check(f"{surface}: the suggested term {term!r} finds something",
                  hits > 0,
                  "the empty state suggests a term this surface does not have")

        sp.fill("#helpSearch", "")
        sp.wait_for_timeout(200)
        check(f"{surface}: clearing restores every entry",
              sp.inner_text("#helpSearchCount") == base_count,
              f"{sp.inner_text('#helpSearchCount')!r} vs {base_count!r}")
        check(f"{surface}: clearing removes every highlight",
              sp.evaluate("() => document.querySelectorAll("
                          "'#helpDrawer mark.help-hit').length") == 0)
        check(f"{surface}: the empty state is hidden again",
              not sp.is_visible("#helpEmpty"))
        check(f"{surface}: no JS errors during the whole search flow",
              not serrs, "; ".join(serrs[:2]))
        sp.close()

    # ---- ON A PHONE, THE SHEET READS DOWN ONE EDGE AND SHOWS ITS END ------
    # The owner's iPhone, after v317: each tip set its label BESIDE its words,
    # so the text ran down a ragged column; and an open section was capped at
    # max-height 1600px, which "Save, export & sharing" outgrew on a phone --
    # its last tip ran into the border, cut off. Measured on the rendered
    # sheet with every section open, at iPhone width, on both editors.
    # After the opening has settled: every opening starts on Ask's home, set
    # by an observer that runs after this script, so the list is chosen later.
    #
    # TWO CALLS AND A WAIT HERE, NEVER A PROMISE THE PAGE RESOLVES (HIST-001,
    # found after v329). This was one evaluate awaiting a promise the page
    # resolved from a 60ms timer. Opening the sheet loads its demos (images,
    # sound, a 690 KB file), and in that burst Chrome sometimes collected the
    # awaited promise after it had resolved: the reply was "Promise was
    # collected", which Playwright words as "Execution context was destroyed,
    # most likely because of a navigation". Nothing had gone: the same
    # document, which answered the next call, and no event from the browser,
    # which is why five reds on CI named no cause. Reproduced here, the old
    # way red 15 times in 200 runs (each with the timer run and the promise
    # resolved); this way, none in 60.
    OPEN_SHEET = "() => { (window.openHelpDrawer || (() => { document.getElementById('helpDrawer').hidden = false; }))(); }"
    OPEN_ALL = """() => { document.getElementById('askBrowse').click();
        document.querySelectorAll('#helpDrawer .accordion-header').forEach(h => {
          if (h.getAttribute('aria-expanded') !== 'true') h.click(); }); }"""
    LAYOUT = """() => {
      const out = { clipped: [], beside: [], sections: 0, tips: 0 };
      document.querySelectorAll('#helpDrawer .accordion-body').forEach(b => {
        if (!b.classList.contains('open')) return;
        out.sections++;
        const inner = b.querySelector('.accordion-inner');
        const last = inner && inner.lastElementChild;
        const bb = b.getBoundingClientRect();
        if (inner && inner.scrollHeight - inner.clientHeight > 1) out.clipped.push(b.previousElementSibling.textContent.trim().slice(0, 30) + ' (inner overflows)');
        if (last && bb.bottom - last.getBoundingClientRect().bottom < 8) out.clipped.push(b.previousElementSibling.textContent.trim().slice(0, 30) + ' (' + Math.round(bb.bottom - last.getBoundingClientRect().bottom) + 'px below the last tip)');
      });
      document.querySelectorAll('#helpDrawer .help-tip').forEach(t => {
        const pill = t.querySelector('.help-pill'), desc = t.querySelector('.help-desc');
        if (!pill || !desc || !t.getClientRects().length) return;
        out.tips++;
        const pr = pill.getBoundingClientRect(), dr = desc.getBoundingClientRect();
        if (pr.bottom > dr.top + 1 || Math.abs(pr.left - dr.left) > 1) out.beside.push(pill.textContent.trim());
      });
      return out; }"""
    for surface, path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        print(f"\nHELP — {surface} on a phone: labels above their words, every section shown to its end")
        ph = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        # THE PAGE WENT AWAY UNDER THIS TWICE, both times Flip on a phone at the
        # first evaluate after its load, both on CI (main after #575, sqlite
        # 5/6, green on its re-run; main after #583, postgres 4/6, green in the
        # seal on the same tree). What took it is not known. Every load of the page from here on is written down,
        # and a page that goes is a red row naming where it went rather than a
        # crash; the second time no load was heard at all ("nothing seen"), and
        # Playwright says "Execution context was destroyed" for any lost context
        # that is not a crash. So the browser's own account is kept as well:
        # DevTools' events for the page after its load (a context destroyed or
        # cleared, a navigation in the document or out of it, a crash), each
        # with its time from the load, said in the row if it goes.
        #
        # THE THIRD TIME (main after #594, postgresql 2/6) the browser saw none
        # of those: no context gone, no navigation, no crash, while Playwright
        # said the context was destroyed. So the row keeps more: Playwright's
        # whole error (it was cut at 160 characters; any call log comes with
        # it), which of its two steps it was and when, a main-world context
        # CREATED (a new one with no old one destroyed is a renderer swapped
        # under the page), and the browser's own account of the tab as a
        # target (destroyed, crashed, detached, or its address changed).
        under, armed = [], [False]
        cdp = ph.context.new_cdp_session(ph)
        t_load = [0.0]
        def heard(name, keep=("executionContextId", "reason", "url", "type")):
            def on(e):
                if not armed[0]:
                    return
                if name == "Runtime.executionContextCreated":
                    ctx = e.get("context") or {}
                    aux = ctx.get("auxData") or {}
                    if not aux.get("isDefault"):
                        return   # Playwright's own utility worlds, every page has them
                    e = {"executionContextId": ctx.get("id"), "url": ctx.get("origin")}
                bits = [f"{k}={e[k]}" for k in keep if e.get(k) not in (None, "")]
                fr = e.get("frame") or {}
                if fr.get("url") and not fr.get("parentId"):
                    bits.append("url=" + fr["url"])
                under.append(f"+{time.time() - t_load[0]:.2f}s {name.split('.')[1]}" + (f" ({', '.join(bits)})" if bits else ""))
            return on
        for name in ("Runtime.executionContextDestroyed", "Runtime.executionContextsCleared", "Page.frameNavigated",
                     "Page.navigatedWithinDocument", "Page.frameRequestedNavigation", "Page.frameDetached",
                     "Inspector.targetCrashed", "Inspector.detached", "Runtime.executionContextCreated"):
            cdp.on(name, heard(name))
        cdp.send("Runtime.enable"); cdp.send("Page.enable")
        # The tab as the browser holds it, from a session on the browser itself.
        me = cdp.send("Target.getTargetInfo")["targetInfo"]
        bcdp = b.new_browser_cdp_session()
        def as_target(name):
            def on(e):
                info = e.get("targetInfo") or {}
                if armed[0] and (e.get("targetId") or info.get("targetId")) == me["targetId"]:
                    if name.endswith("targetInfoChanged"):
                        moved = [k for k in ("url",) if info.get(k) != me.get(k)]
                        if not moved:
                            return   # its title, say: nothing to do with the page going
                        me.update({k: info.get(k) for k in moved})
                    bits = [f"{k}={info[k]}" for k in ("url", "attached") if info.get(k) not in (None, "")]
                    under.append(f"+{time.time() - t_load[0]:.2f}s {name.split('.')[1]}"
                                 + (f" ({', '.join(bits)})" if bits else ""))
            return on
        for name in ("Target.targetDestroyed", "Target.targetCrashed", "Target.targetInfoChanged",
                     "Target.detachedFromTarget"):
            bcdp.on(name, as_target(name))
        bcdp.send("Target.setDiscoverTargets", {"discover": True})
        ph.on("crash", lambda *_: under.append(f"+{time.time() - t_load[0]:.2f}s the page crashed"))
        ph.goto(BASE + path, wait_until="load")
        t_load[0], armed[0] = time.time(), True
        went = []
        ph.on("framenavigated", lambda f: went.append(f.url) if f == ph.main_frame else None)
        ph.wait_for_timeout(1200)
        step = ["hiding the first-use hint"]
        try:
            ph.evaluate("() => { window.SkriblHints && SkriblHints.hide(); }")
            step[0] = "opening the sheet"
            ph.evaluate(OPEN_SHEET)
            ph.wait_for_timeout(60)
            step[0] = "opening every section of the sheet"
            ph.evaluate(OPEN_ALL)
        except Exception as ex:  # noqa: BLE001 -- the failure is the finding
            ph.wait_for_timeout(600)   # for the load that took it to be heard
            whole = " | ".join(line.strip() for line in str(ex).splitlines() if line.strip())
            check(f"{surface}: the page stays where it was opened, all through the sheet", False,
                  f"while {step[0]}, +{time.time() - t_load[0]:.2f}s: {type(ex).__name__}: {whole[:1500]}; "
                  f"it loaded again: {went or 'nothing seen'}; the browser saw: {under or 'nothing'}")
            bcdp.detach()
            ph.close()
            continue
        # Each section glides open in .34s; under a loaded box that ran past a
        # fixed 700ms. Wait for every open one to reach its full height, up to
        # 3s, so a section that never does still fails below.
        try:
            ph.wait_for_function("""() => { const bs = [...document.querySelectorAll('#helpDrawer .accordion-body.open')];
                return bs.length && bs.every(b => { const i = b.querySelector('.accordion-inner');
                  return i && i.scrollHeight - i.clientHeight <= 1 && b.getBoundingClientRect().height > 40; }); }""", timeout=3000)
        except Exception:
            pass
        ph.wait_for_timeout(200)
        lay = ph.evaluate(LAYOUT)
        check(f"{surface}: every help section opens to its full height, with room below its last tip",
              lay["sections"] >= 5 and not lay["clipped"], str(lay["clipped"]) + f" of {lay['sections']} sections")
        check(f"{surface}: every tip's label sits above its words, on the same left edge",
              lay["tips"] >= 30 and not lay["beside"], f"{len(lay['beside'])} of {lay['tips']} beside: {lay['beside'][:4]}")
        pills = ph.evaluate("() => [...document.querySelectorAll('#helpDrawer .help-pill')].map(p => p.textContent.trim())")
        words = ph.evaluate("() => document.getElementById('helpDrawer').textContent.toLowerCase()")
        want = ["Saved drafts", "Name", "Menus & panels", "Undo & New Skribl"]
        # CLEAR IS THE DRAW DRAWER'S, NOT THE ⋯ MENU'S. This row forbade the
        # words outright, from when Clear was a ⋯ row that New Skribl replaced.
        # The draw drawer's own Clear drawing (Pad) and Clear all pages (Flip)
        # are still there, and the sheet now describes them (after v328, the
        # owner's "is How it works up to date?"): so every sentence naming a
        # clear has to place it in the draw drawer, and the button has to be
        # there. A sheet that still sent people to the ⋯ menu for it is red.
        clears = [x.strip() for x in words.replace("\n", " ").split(".")
                  if "clear drawing" in x or "clear all pages" in x]
        there = ph.evaluate("() => !!document.querySelector('#drawPanel :is(#clearDrawerBtn, #clear)')")
        check(f"{surface}: the sheet covers what the app does now (drafts, naming, panels, New Skribl)",
              all(w in pills for w in want) and all("draw drawer" in x for x in clears) and there,
              f"missing {[w for w in want if w not in pills]}; clears said {clears}; the drawer's button there: {there}")
        # A CLOSED SECTION SHOWS NOTHING (owner's iPhone, after v317: "I closed
        # the first accordion and the first still displays under"). The body
        # collapses a grid row to 0fr, and a 0fr row cannot shrink below its
        # item's padding, so every closed section kept a 34px sliver of its
        # first tip. Asked of the PAINT where a sliver would be, not of a rect:
        # the tip's own box is there either way, clipped or not.
        ph.evaluate("""() => document.querySelectorAll('#helpDrawer .accordion-header.open')
            .forEach(h => h.click())"""); ph.wait_for_timeout(700)
        sliv = ph.evaluate("""() => [...document.querySelectorAll('#helpDrawer .accordion-body')]
            .filter(bd => !bd.classList.contains('open') && bd.getClientRects().length)
            .map(bd => { const r = bd.getBoundingClientRect();
              const x = r.left + r.width / 2, y = r.top + Math.max(1, r.height / 2);
              const inView = y > 0 && y < innerHeight;
              const hit = inView ? document.elementFromPoint(x, y) : null;
              return { h: Math.round(r.height), painted: !!(hit && hit.closest('.help-tip, .help-step')) }; })""")
        bad = [x for x in sliv if x["h"] > 2 or x["painted"]]
        check(f"{surface}: a closed help section shows nothing of its tips",
              len(sliv) >= 5 and not bad, f"{len(bad)} of {len(sliv)} closed sections still show {bad[:3]}")
        # THE TITLE BAR IS SOLID (same report: the search field's placeholder
        # read through "How it works" once scrolled under it). It sits inside
        # a backdrop-filter layer, and WebKit drops a backdrop-filter nested in
        # another, so a translucent bar there is a see-through one on an iPhone.
        alpha = ph.evaluate("""() => { const c = getComputedStyle(document.querySelector('#helpDrawer .help-drawer-head')).backgroundColor;
            const m = c.match(/rgba?\\(([^)]*)\\)/); if (!m) return null; const v = m[1].split(',');
            return v.length > 3 ? +v[3] : 1; }""")
        check(f"{surface}: the help sheet's title bar is opaque, so what scrolls under it cannot show through",
              alpha == 1, f"background alpha {alpha}")
        check(f"{surface}: the page stays where it was opened, all through the sheet", not went,
              f"{went}; the browser saw: {under or 'nothing'}")
        bcdp.detach()
        ph.close()

    print("\nHOW IT WORKS — every word it paints with a search typed, at 12px or more")
    #
    # The owner's "all yes" (Nov 4): every word to 12px, one sheet per PR,
    # each with its own check that nothing painted in it is under 12px (as the
    # Post sheet, Export and Report have). The type census read one here, with
    # a search typed: the count under the field ("25 of 82 entries"), 11.5px.
    # The Library's count wears the same class but not this rule: that page
    # does not load styles.css, and its own .posted-count was 12px already.
    SMALL12 = """() => { const out = [], S = document.getElementById('helpDrawer'); let n = 0;
      const w = document.createTreeWalker(S, NodeFilter.SHOW_TEXT);
      for (let t = w.nextNode(); t; t = w.nextNode()) {
        const el = t.parentElement;
        if (!t.nodeValue.trim() || !el.getClientRects().length || getComputedStyle(el).visibility !== 'visible') continue;
        const r = el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) continue;   // what a person sees, not every entry laid out below
        n++; const f = parseFloat(getComputedStyle(el).fontSize);
        if (f < 12) out.push((el.id ? '#' + el.id : '.' + el.classList[0]) + ' ' + f + 'px ' + JSON.stringify(t.nodeValue.trim().slice(0, 24))); }
      const c = document.getElementById('helpSearchCount');
      return { n, small: out, count: c.textContent.trim(), countPx: parseFloat(getComputedStyle(c).fontSize) }; }"""
    for surface, path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        for size, view in (("phone", dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)),
                           ("desk", dict(viewport={"width": 1280, "height": 900}))):
            c = b.new_context(**view)
            sp = c.new_page()
            sp.goto(BASE + path, wait_until="load")
            sp.wait_for_timeout(1200)
            waits.help_in(sp)
            sp.evaluate("() => { const d = document.getElementById('helpDrawer');"
                        " if (d) { d.hidden = false; d.classList.add('open'); } }")
            sp.wait_for_timeout(400)
            sp.fill("#helpSearch", "loop")
            sp.wait_for_timeout(350)
            r = sp.evaluate(SMALL12)
            check(f"{surface}, {size}: with a search typed, nothing How it works shows is under 12px, its count included",
                  " of " in r["count"] and r["countPx"] >= 12 and r["n"] >= 8 and not r["small"],
                  f"count {r['count']!r} at {r['countPx']}px; {r['n']} texts read; under 12px: {r['small']}")
            c.close()

    b.close()

summarise_and_exit()
