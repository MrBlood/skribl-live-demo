"""Tooltips and first-use hints.

TOOLTIPS. A native `title` cannot be styled — not the corners, not the colour,
not the delay. It is operating-system chrome. lib/tooltip.js moves every title
to data-tip and draws a rounded bubble instead. Coverage was also patchy: 125
buttons across the templates, 33 with a tooltip, and the export, music and
image drawers had none at all.

Suppressed on coarse pointers on purpose. There is no hover on a phone, so a
"tooltip" there fires on tap and covers the control you just pressed.

HINTS. A tooltip says what a control is. Some things need "and here is how you
drive it", which is too long to hover over and wanted only once. Magnify is the
case that prompted it: the button zooms the CENTRE, and aiming it needs scroll
or space-drag, documented only in the help drawer under a separate heading.

Shown once ever, with an off switch. Turning them back on also forgets what has
been seen — otherwise the switch silently does nothing for anyone who already
dismissed them, which is a setting that lies.
"""
import os
import sys
from assertions import make_check
import waits  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []


check = make_check(results, detail_on_pass=False)


def dismiss_intro(page):
    """Clear the v204 Flip intro toast (key 'flip-intro') and any visible hint.

    That toast fires once on Flip load; these per-hint tests target OTHER hints
    (magnify, page-move), so the intro must be out of the way — dismissed AND
    marked seen — or it sits in front of the hint under test. Marking it seen
    (not a blanket reset) preserves whatever else the test has set up.
    """
    page.evaluate("""() => {
        try {
            var raw = localStorage.getItem('skribl_hints_seen_v1');
            var o = raw ? JSON.parse(raw) : {};
            o['flip-intro'] = 1;
            localStorage.setItem('skribl_hints_seen_v1', JSON.stringify(o));
        } catch (e) {}
        var h = document.querySelector('.skribl-hint');
        if (h) { h.classList.remove('in'); h.hidden = true; }
    }""")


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

with sync_playwright() as p:
    b = p.chromium.launch()

    for surface, path in (("Flip", "/flip"), ("Pad", "/skribl-pad")):
        print(f"\nTOOLTIPS — {surface}")
        pg = b.new_page(viewport={"width": 1200, "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + path, wait_until="load")
        pg.wait_for_timeout(1400)
        check(f"{surface} loads with no JS errors", not errs, "; ".join(errs[:2]))

        # Leaving title in place shows BOTH tooltips, ours immediately and the
        # browser's a second later, stacked on top of each other.
        check(f"{surface}: no native title attributes remain",
              pg.evaluate("() => document.querySelectorAll('[title]').length") == 0,
              "both tooltips would show: ours at once, the browser's a second later")
        n = pg.evaluate("() => document.querySelectorAll('[data-tip]').length")
        check(f"{surface}: tooltips were adopted", n > 20, f"only {n}")

        # AND IT STAYS THAT WAY, which is the half the census above cannot see.
        # Every LIVE label in this app is written to `title`: Flip's page bar
        # re-scopes Delete, Copy and Move on every selection; the Pad's replay
        # speed button rewrites its own; the gallery card's transport rewrites
        # Play/Pause, Repeating and the sound state on every sync. Until v310
        # the module's observer watched for added NODES only, so the first
        # state change put the browser's own tooltip back UNDER the drawn one
        # and nothing ever took it away again -- permanent, on four surfaces,
        # and invisible to a load-time census.
        #
        # Pinned as the CONTRACT rather than through one control: what the fix
        # governs is "nothing this module has adopted keeps a title", and the
        # controls that break it differ per surface. The driven cases live
        # where the controls do -- verify_gallery drives the card's ••• and its
        # transport, verify_library the share button, verify_pagespan Flip's
        # page bar, all of which read the words back out of data-tip now.
        _re = pg.evaluate("""() => {
            const b = document.querySelector('[data-tip]');
            b.title = 'a label written after load';
            return new Promise(r => setTimeout(() => r({
              who: b.id || b.className,
              title: b.hasAttribute('title'),
              tip: b.getAttribute('data-tip') }), 80)); }""")
        check(f"{surface}: a label written after load is adopted, not left as a second tooltip",
              _re["title"] is False and _re["tip"] == "a label written after load",
              f"{_re} — a title on an adopted control is the native tooltip back, for good")

        # A Flip bar control, NOT '#magnifyBtn'. This suite hovered a control
        # that does not exist on that surface and hung for 30s waiting for it.
        # v219 restored Magnify to PAD's toolbar at 641px+ ("a phone has pinch,
        # a mouse has nothing") and Flip's toolbar was reordered without one, so
        # `#magnifyBtn` is in skribl_editor.html only; flip.js still binds it
        # defensively behind `if(magnifyBtn)`, which is why nothing else noticed.
        #
        # Whether Flip SHOULD have a desktop magnify is a live product question
        # by v219's own argument, and it is flagged rather than answered here —
        # a tooltip suite is not the place to decide it. This assertion is about
        # tooltips, so it hovers any real tooltip-bearing control on the surface.
        # (#imageBtn went with the dock redesign, and Media, which took its
        # place here, is a tab down the side in this window since Dec 28.)
        pg.hover("#magnifyBtn" if surface == "Flip" else "#menuBtn")
        pg.wait_for_timeout(700)
        check(f"{surface}: hovering shows a tooltip", pg.is_visible(".skribl-tip"))
        radius = pg.evaluate("() => { const t = document.querySelector('.skribl-tip');"
                             " return t ? getComputedStyle(t).borderTopLeftRadius : '0px'; }")
        check(f"{surface}: the tooltip has rounded corners",
              radius not in ("0px", "", None), radius)
        box = pg.evaluate("() => { const t = document.querySelector('.skribl-tip');"
                          " const r = t.getBoundingClientRect();"
                          " return { l: r.left, r: r.right, t: r.top, b: r.bottom }; }")
        check(f"{surface}: the tooltip stays inside the window",
              box["l"] >= 0 and box["r"] <= 1200 and box["t"] >= 0 and box["b"] <= 900,
              str(box))
        pg.close()

    print("\nTOOLTIPS — the drawers that had none now have some")
    pg = b.new_page(viewport={"width": 1200, "height": 900})
    pg.goto(f"{BASE}/flip", wait_until="load")
    pg.wait_for_timeout(1400)
    for _id in ("exportPng", "exportGif", "zoomInBtn"):
        check(f"#{_id} has a tooltip",
              pg.evaluate(f"() => !!(document.getElementById('{_id}')"
                          f" && document.getElementById('{_id}').getAttribute('data-tip'))"),
              "the export and zoom controls had no tooltips at all")
    # Magnify lives on PAD only — see the note at the hover assertion above — so
    # this is checked on the surface that has it rather than on Flip, where the
    # locator hung for 30s waiting for a button that is not in the template.
    _pgp = b.new_page(viewport={"width": 1200, "height": 900})
    _pgp.goto(f"{BASE}/skribl-pad", wait_until="load")
    _pgp.wait_for_timeout(1400)
    _mag = _pgp.get_attribute("#magnifyBtn", "data-tip")
    check("the magnify tooltip explains how to aim it",
          "space" in (_mag or "").lower(), _mag)
    _pgp.close()

    print("\nTOOLTIPS — coverage, counted rather than assumed")
    # THE ACTUAL BUG. The first pass was keyed by element id, and the two
    # surfaces name the SAME controls differently — Flip has musicBtn/imageBtn,
    # Pad has musicOpenBtn/imageOpenBtn — so Flip got tooltips and Pad got
    # none. Two more (addcopy, addblank) are built in flip.js, not the
    # template, so no template-wide pass could reach them at all.
    #
    # A list of ids to check would have the same blind spot as the pass that
    # created the gap. This COUNTS what is on screen instead.
    # ICON-ONLY controls only. A tooltip on a button that already reads "Save
    # draft" or "Transparent" is noise, and noise is what makes people stop
    # reading tooltips at all — the opposite of the goal. The contract is: if a
    # control shows no words, it must say what it does on hover.
    MISSING = r"""() => {
      const out = [];
      document.querySelectorAll('button, a[href], input[type=range]').forEach(el => {
        if (el.getAttribute('data-tip')) return;
        const r = el.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) return;
        // Visible text of its own is a label; a tooltip would just repeat it.
        const text = (el.textContent || '').replace(/\s+/g, '');
        if (text.length > 0) return;
        out.push(el.id || el.getAttribute('aria-label') || '(unnamed icon button)');
      });
      return out;
    }"""
    for _surface, _path in (("Flip", "/flip"), ("Pad", "/skribl-pad")):
        cp = b.new_page(viewport={"width": 1200, "height": 900})
        cp.goto(BASE + _path, wait_until="load")
        cp.wait_for_timeout(1400)
        missing = cp.evaluate(MISSING)
        check(f"{_surface}: every icon-only control has a tooltip",
              not missing, "no tooltip on: " + ", ".join(missing[:8]))

        # Open the drawers too — most controls are behind one, and checking
        # only the resting screen is how the drawers ended up with zero.
        cp.evaluate("""() => {
          document.querySelectorAll('.drawer, .tool-drawer, .menu-overlay')
            .forEach(d => { d.hidden = false; d.classList.add('open'); });
        }""")
        cp.wait_for_timeout(500)
        missing2 = cp.evaluate(MISSING)
        check(f"{_surface}: icon-only controls in the drawers have tooltips too",
              not missing2, "no tooltip on: " + ", ".join(missing2[:8]))
        cp.close()

    print("\nTOOLTIPS — not on touch")
    touch = b.new_context(viewport={"width": 390, "height": 844},
                          has_touch=True, is_mobile=True)
    tp = touch.new_page()
    tp.goto(f"{BASE}/flip", wait_until="load")
    tp.wait_for_timeout(1400)
    check("a coarse pointer gets no tooltip layer",
          tp.evaluate("() => !document.querySelector('.skribl-tip')"),
          "on a phone a tooltip fires on tap and covers what you pressed")
    tp.close()
    touch.close()

    print("\nTOOLTIPS — a keyboard's focus shows one, not the focus a closing sheet gives back")
    # On a desk, a sheet closed with the mouse puts focus back on the button
    # that opened it (lib/modalfocus.js), and the tooltip came up there and
    # stayed: "More" under the ⋯ after a draft opened (the skribls.net
    # pictures). Focus shows it now only when the page was last used with
    # keys, the rule the focus ring follows (lib/tooltip.js keyed()). Read
    # twice, before a hover's 380ms could show anything and well after; and
    # "focus is back on the ⋯" is read too, so a close that sent focus
    # elsewhere cannot pass for a tooltip that stayed away. The cursor rests
    # where the sheet's x was, over the canvas on both editors at this size.
    _TIPNOW = """() => { const t = document.querySelector('.skribl-tip'), a = document.activeElement;
      return { tip: t && !t.hidden ? t.textContent : null,
               focus: a && a.id ? '#' + a.id : (a ? a.tagName.toLowerCase() : null) }; }"""
    for _surface, _path, _more in (("Pad", "/skribl-pad", "#menuBtn"), ("Flip", "/flip", "#moreBtn")):
        kp = b.new_page(viewport={"width": 1200, "height": 900})
        kp.goto(BASE + _path, wait_until="load")
        kp.wait_for_timeout(1400)
        dismiss_intro(kp)
        kp.click(_more)
        kp.wait_for_timeout(400)
        kp.click("#openCloudDraftItem")
        kp.wait_for_timeout(900)
        kp.click("#savedDraftsSheet .sdrafts-close")
        kp.wait_for_timeout(300)
        _early = kp.evaluate(_TIPNOW)
        kp.wait_for_timeout(600)
        _late = kp.evaluate(_TIPNOW)
        check(f"{_surface}: a sheet closed with the mouse gives focus back to the ⋯, and no tooltip comes up on it",
              all(m["focus"] == _more and m["tip"] is None for m in (_early, _late)),
              f"at 300ms {_early}; at 900ms {_late}")
        # Reached with keys, the same ⋯ says what it is: away and back again.
        kp.keyboard.press("Shift+Tab")
        kp.wait_for_timeout(150)
        kp.keyboard.press("Tab")
        kp.wait_for_timeout(250)
        _keys = kp.evaluate(_TIPNOW)
        _words = kp.get_attribute(_more, "data-tip")
        check(f"{_surface}: reached with keys, the same ⋯ shows its tooltip at once",
              _keys["focus"] == _more and bool(_words) and _keys["tip"] == _words,
              f"{_keys}; its words {_words!r}")
        kp.close()

    print("\nHINTS — once, and only once")
    # PAD, not Flip: this whole block drives #magnifyBtn, which is in Pad's
    # template only (see the note at the first hover assertion). It ran against
    # /flip and hung. The hint machinery it tests is shared, so moving the
    # surface changes nothing it is asserting.
    hp = b.new_page(viewport={"width": 1100, "height": 900})
    hp.goto(f"{BASE}/skribl-pad", wait_until="load")
    hp.wait_for_timeout(1400)
    dismiss_intro(hp)                 # v204 Flip intro toast is not what this tests
    hp.click("#magnifyBtn")
    hp.wait_for_timeout(500)
    check("enabling magnify shows the hint", hp.is_visible(".skribl-hint"))
    check("and it says how to move around",
          "space" in hp.inner_text(".skribl-hint").lower(),
          hp.inner_text(".skribl-hint"))

    def shown():
        return hp.evaluate("() => { const h = document.querySelector('.skribl-hint');"
                           " return !!h && h.classList.contains('in'); }")

    hp.reload(wait_until="load")
    hp.wait_for_timeout(1400)
    hp.click("#magnifyBtn")
    hp.wait_for_timeout(600)
    check("it does NOT show a second time", not shown(),
          "a hint that reappears is an interruption")

    hp.evaluate("() => window.SkriblHints.reset()")
    hp.reload(wait_until="load")
    hp.wait_for_timeout(1400)
    hp.click("#magnifyBtn")
    hp.wait_for_timeout(600)
    check("turning tips back on shows it again", shown(),
          "a toggle that silently does nothing is a setting that lies")

    hp.evaluate("() => { window.SkriblHints.reset(); window.SkriblHints.setEnabled(false); }")
    hp.reload(wait_until="load")
    hp.wait_for_timeout(1400)
    hp.click("#magnifyBtn")
    hp.wait_for_timeout(600)
    check("with tips off, nothing is shown", not shown())

    print("\nHINTS — the page-move hint, and where a hint sits")
    # Below 560px the pagebar labels are hidden, so Move is two bare arrows in a
    # row that also reads "Page 62 / 64" — they look like navigation while they
    # REORDER the animation. A page glyph was tried and reverted: at 11px a
    # rounded rect renders as a zero. A hint says it once, when it happens.
    mp = b.new_page(viewport={"width": 390, "height": 844})
    mp.goto(f"{BASE}/flip", wait_until="load")
    mp.wait_for_timeout(1300)
    mp.evaluate("() => window.SkriblHints.reset()")
    dismiss_intro(mp)                 # reset re-arms flip-intro; this tests page-move
    mp.evaluate("() => { addFrame(true); addFrame(true); }")
    mp.wait_for_timeout(400)
    # At 390px this is the COMPACT surface and there is no page bar — the
    # move happens through the ⋯ on the active tile. The viewport stays at phone
    # width because the assertion below it is about the hint not covering the
    # filmstrip, which is a phone-layout concern.
    mp.locator("#strip .frame.on .pageops").click()
    mp.wait_for_timeout(200)
    mp.locator(".pageops-item", has_text="Move left").click()
    mp.wait_for_timeout(450)
    check("moving a page explains what the control does", mp.is_visible(".skribl-hint"))
    _txt = mp.inner_text(".skribl-hint").lower()
    check("the hint says it REORDERS", "reorder" in _txt, _txt)
    # It must not name a control this surface does not have. The copy is
    # surface-aware for exactly this reason.
    check("...and does NOT talk about arrows on a surface with none",
          "arrow" not in _txt, _txt)
    check("and points at the pages below for changing page",
          "tap a page below" in _txt, _txt)

    # It must not cover the filmstrip it just told you to tap. At bottom:96px
    # it landed squarely on the strip — Flip's bottom chrome is ~230px tall and
    # Pad's is ~90, so no single bottom offset clears both.
    _overlap = mp.evaluate("""() => {
      const h = document.querySelector('.skribl-hint').getBoundingClientRect();
      const s = document.querySelector('.strip-wrap, #strip');
      if (!s) return null;
      const r = s.getBoundingClientRect();
      return !(h.bottom < r.top || h.top > r.bottom);
    }""")
    check("the hint does not cover the filmstrip", _overlap is False,
          "it covers the thumbnails it tells you to tap")
    mp.close()

    print("\nHINTS — the intro yields to the canvas and to every sheet, and hangs on the column")
    # v287 audit SK-BUG-008. The intro toast ("New here?") is the only
    # onboarding, and it competed with everything: on a phone it sat over the
    # top-right of page 1 and STAYED THERE THROUGH THE POST SHEET — its
    # z-index (380) was above every dialog tier — and on a desktop it hung off
    # the browser window's right edge, detached from the 720px column it is
    # supposed to be pointing at. Three properties, each measured the way a
    # person meets it: what elementFromPoint returns at the toast's centre once
    # a sheet is open (the real stacking, not a z-index read), whether a press on
    # the canvas puts it away, and where its box lands against the column.
    ip = b.new_page(viewport={"width": 390, "height": 844})
    ip.goto(f"{BASE}/flip", wait_until="load")
    ip.wait_for_timeout(1300)

    def intro_up():
        return ip.evaluate("() => { const h = document.querySelector('.skribl-hint');"
                           " return !!h && h.classList.contains('in'); }")

    check("the intro is up on a first load", intro_up())
    # A page to post, added without a pointer press (a press is what the next
    # assertion is about), then the sheet — and PROOF it opened, because the
    # opener refuses an empty flip and a refused sheet would leave nothing on
    # top of the toast, which read as a pass in this section's first draft.
    _open = ip.evaluate("() => { addFrame(true); openShareCompose();"
                        " return !document.getElementById('postOverlay').hidden; }")
    ip.wait_for_timeout(400)
    check("the post sheet is open over it", _open is True)
    _over = ip.evaluate("""() => {
      const h = document.querySelector('.skribl-hint');
      if (!h || !h.classList.contains('in')) return 'gone';
      const r = h.getBoundingClientRect();
      const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return e ? (e.closest('.skribl-hint') ? 'hint' : (e.id || e.className)) : null;
    }""")
    check("with the post sheet open, the toast is not what is on top at its own centre",
          _over != 'hint', f"elementFromPoint at the toast's centre: {_over!r} — "
          "a hint above a modal breaks the modal")
    ip.evaluate("() => closeShare()")
    ip.evaluate("() => window.SkriblHints.reset()")
    ip.reload(wait_until="load")
    ip.wait_for_timeout(1300)
    check("...re-armed, it is up again for the next test", intro_up())
    _pad = ip.locator("#pad").bounding_box()
    ip.mouse.move(_pad["x"] + 120, _pad["y"] + 160)
    ip.mouse.down()
    ip.mouse.move(_pad["x"] + 150, _pad["y"] + 190)
    ip.mouse.up()
    ip.wait_for_timeout(350)
    check("the first press on the canvas puts the intro away", not intro_up(),
          "the person has started; a toast asking if they are new is now in the way")
    ip.close()

    print("\nHINTS — a tip that was up steps aside when Tune or a menu opens")
    # Polish list item 3 (Phase 1, measured): on a first visit the intro hangs
    # about 12 s under the header, and Tune opens IN the page, not as a modal,
    # so the toast sat on top of Tune's Speed buttons: on a phone a tap on 6,
    # 12 or 24 opened the help instead, and on a desk on 24. Read where a press
    # lands (elementFromPoint at each button's centre), phone and desk.
    _TIP_UP = ("() => { const h = document.querySelector('.skribl-hint');"
               " return !!h && h.classList.contains('in'); }")
    _SPEEDS = """() => [...document.querySelectorAll('#fps [data-fps]')].map(bt => {
      const r = bt.getBoundingClientRect();
      const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return bt.dataset.fps + ':' + (e === bt || bt.contains(e) ? 'ok'
        : (e && e.closest('.skribl-hint') ? 'tip' : String((e && (e.id || e.className)) || 'none')));
    })"""
    for _w, _h in ((390, 844), (1280, 900)):
        tp2 = b.new_page(viewport={"width": _w, "height": _h})
        tp2.goto(f"{BASE}/flip", wait_until="load")
        tp2.wait_for_timeout(1300)
        _up = tp2.evaluate(_TIP_UP)
        waits.tune(tp2)
        tp2.wait_for_timeout(450)
        _hits = tp2.evaluate(_SPEEDS)
        check(f"Flip at {_w}px: the intro was up, Tune opens, and every Speed button takes the press",
              _up and len(_hits) == 3 and all(x.endswith(":ok") for x in _hits),
              f"intro up first: {_up}; where a press lands: {_hits}")
        tp2.close()
    # Pad has no intro of its own, and the rule is the shared module's: a tip
    # put up by hand under Pad's header steps aside the same way, for Tune and
    # for the menu. And the rule's other half: a tip shown while a drawer is
    # already open is ABOUT that drawer, and stays.
    for _btn in ("Tune", "#menuBtn"):
        pp2 = b.new_page(viewport={"width": 390, "height": 844})
        pp2.goto(f"{BASE}/skribl-pad", wait_until="load")
        pp2.wait_for_timeout(1300)
        pp2.evaluate("() => { window.SkriblHints.reset(); window.SkriblHints.show('cal-tip',"
                     " 'A tip under the header', { anchor: 'top-right',"
                     " action: { label: 'More', onClick: function () {} } }); }")
        pp2.wait_for_timeout(400)
        _before = pp2.evaluate(_TIP_UP)
        waits.tune(pp2) if _btn == "Tune" else pp2.click(_btn)
        pp2.wait_for_timeout(450)
        _after = pp2.evaluate(_TIP_UP)
        check(f"Pad: a tip that was up steps aside when {_btn} opens",
              _before and not _after, f"up before: {_before}; up after: {_after}")
        pp2.close()
    pp3 = b.new_page(viewport={"width": 390, "height": 844})
    pp3.goto(f"{BASE}/skribl-pad", wait_until="load")
    pp3.wait_for_timeout(1300)
    waits.tune(pp3)
    pp3.wait_for_timeout(450)
    pp3.evaluate("() => { window.SkriblHints.reset(); window.SkriblHints.show('cal-tip2',"
                 " 'A tip about the open drawer'); }")
    pp3.wait_for_timeout(600)
    check("Pad: a tip shown while Tune is already open stays up",
          pp3.evaluate(_TIP_UP), "a tip about the drawer the person is in went away")
    pp3.close()
    # ...and one shown in the same moment Tune opens, in either order, is about
    # Tune too: <html> hears of the drawer a moment after the tip is up, and
    # that must not read as the drawer opening over it. "Tune opened" is read
    # too, so a click that did nothing cannot pass for a tip that stayed.
    _same = []
    for _first in ("open", "show"):
        pp4 = b.new_page(viewport={"width": 390, "height": 844})
        pp4.goto(f"{BASE}/skribl-pad", wait_until="load")
        pp4.wait_for_timeout(1300)
        pp4.evaluate("""(first) => {
          const open = () => document.getElementById('tuneBtn').click();
          const show = () => { window.SkriblHints.reset();
            window.SkriblHints.show('cal-tip3', 'A tip about the drawer opening now'); };
          if (first === 'open') { open(); show(); } else { show(); open(); }
        }""", _first)
        pp4.wait_for_timeout(600)
        _same.append((_first + " first", pp4.evaluate(_TIP_UP),
                      pp4.evaluate("() => document.documentElement.classList.contains('skribl-covered')")))
        pp4.close()
    check("Pad: a tip shown in the same moment Tune opens is about Tune, and stays up (either order)",
          all(up and opened for _, up, opened in _same),
          "; ".join(f"{k}: tip up {up}, Tune open {opened}" for k, up, opened in _same))
    # A tip put away before its first frame (a drawer opening just after it)
    # used to fade in anyway, with its timer already cleared, and stay until
    # tapped.
    pp5 = b.new_page(viewport={"width": 390, "height": 844})
    pp5.goto(f"{BASE}/skribl-pad", wait_until="load")
    pp5.wait_for_timeout(1300)
    pp5.evaluate("() => { window.SkriblHints.reset(); window.SkriblHints.show('cal-tip4', 'Gone at once');"
                 " window.SkriblHints.hide(); }")
    pp5.wait_for_timeout(600)
    _left = pp5.evaluate("() => { const h = document.querySelector('.skribl-hint');"
                         " return h ? { in: h.classList.contains('in'), hidden: h.hidden } : null; }")
    check("Pad: a tip put away before its first frame is not left on screen with no timer",
          bool(_left) and not _left["in"] and _left["hidden"], str(_left))
    pp5.close()

    for width in (1280, 1900):
        dp = b.new_page(viewport={"width": width, "height": 900})
        dp.goto(f"{BASE}/flip", wait_until="load")
        dp.wait_for_timeout(1300)
        _geo = dp.evaluate("""() => {
          const h = document.querySelector('.skribl-hint');
          if (!h || !h.classList.contains('in')) return null;
          const r = h.getBoundingClientRect();
          const c = document.querySelector('.app').getBoundingClientRect();
          return { hl: r.left, hr: r.right, cl: c.left, cr: c.right };
        }""")
        check(f"at {width}px the intro hangs inside the app column",
              _geo is not None and _geo["hr"] <= _geo["cr"] + 1 and _geo["hl"] >= _geo["cl"] - 1,
              f"{_geo} — the column edge is the contract, not the window's")
        dp.close()

    print("\nHINTS — the toggle is reachable and reflects its state")
    # Open through openMenu(), not by unhiding the node: the toggle re-reads
    # the stored state on open, which is the behaviour being checked.
    hp.evaluate("() => window.SkriblHints.reset()")
    # '#menuBtn, #moreBtn' — the overflow menu is #menuBtn on Pad and #moreBtn on
    # Flip. That is the exact id divergence this file's own coverage comment
    # describes (musicBtn/musicOpenBtn), and it bit here the moment this block
    # moved to Pad. `fp` below stays on #moreBtn because it really is on Flip.
    hp.locator("#menuBtn, #moreBtn").first.click()
    hp.wait_for_timeout(400)
    hp.click("#menuSettingsItem")   # Tips is on the menu's Settings page (after v323)
    hp.wait_for_timeout(300)
    check("the Tips toggle is in the menu", hp.is_visible("#hintSeg"))
    check("it shows On while hints are enabled",
          hp.evaluate("() => document.querySelector"
                      "(\"#hintSeg button[data-hints='on']\").classList.contains('on')"),
          "the switch does not show its own state")
    hp.click("#hintSeg button[data-hints='off']")
    hp.wait_for_timeout(300)
    check("tapping Off disables hints",
          hp.evaluate("() => window.SkriblHints.isEnabled()") is False)
    check("and the switch moves to Off",
          hp.evaluate("() => document.querySelector"
                      "(\"#hintSeg button[data-hints='off']\").classList.contains('on')"))
    print("\nHINTS — one setting, surfaced on both editors")
    # It is the SAME setting, not two. lib/hints.js stores it under one key for
    # the whole app, so off on Pad is off on Flip. Both surfaces show the
    # control because a user on Pad should not have to open Flip to reach it —
    # and two switches over one setting is only confusing if they can disagree.
    ctx = b.new_context(viewport={"width": 1100, "height": 900})
    fp = ctx.new_page()
    fp.goto(f"{BASE}/flip", wait_until="load")
    fp.wait_for_timeout(1400)
    fp.click("#moreBtn")
    fp.wait_for_timeout(400)
    fp.click("#menuSettingsItem")
    fp.wait_for_timeout(300)

    heights = fp.evaluate("() => ({"
                          " tips: document.getElementById('hintSeg').getBoundingClientRect().height,"
                          " canvas: document.getElementById('canvasSeg').getBoundingClientRect().height })")
    widths = fp.evaluate("() => ({"
                         " tips: document.getElementById('hintSeg').getBoundingClientRect().width,"
                         " canvas: document.getElementById('canvasSeg').getBoundingClientRect().width,"
                         " gap: document.getElementById('hintSeg').getBoundingClientRect().left"
                         "      - document.getElementById('hintSeg').closest('.menu-row').querySelector('.menu-row-label')"
                         "        .getBoundingClientRect().right })")   # Tips' own label: Theme leads the Settings page now
    check("the Tips and Canvas switches are the same width",
          abs(widths["tips"] - widths["canvas"]) < 2,
          f"tips {round(widths['tips'])} vs canvas {round(widths['canvas'])}")
    # Two right-aligned switches of different widths left a 99px hole after the
    # word "Tips" while "Canvas" sat snug against its own.
    check("the Tips label is not stranded from its switch",
          widths["gap"] < 48, f"{round(widths['gap'])}px gap")

    check("the Tips and Canvas switches are the same height",
          abs(heights["tips"] - heights["canvas"]) < 1.5,
          f"tips {heights['tips']} vs canvas {heights['canvas']} — two segmented "
          "controls stacked at different heights read as a mistake")

    # From a phone: "theme and canvas sliders look cramped." One
    # shared width (140px) fitted the two-pill Tips row and squeezed the others:
    # measured, "System" had 2px beside it and "16:9" under 5px. The room is
    # the pill's box less its glyphs, halved — read from a Range around the
    # text, so a wider phone font shows up here as it does on the phone. Both
    # editors, both widths, every pill in the three rows.
    ROOM = """() => {
      const root = document.getElementById('menuSheet') || document.getElementById('moreMenu');
      const out = [];
      for (const b of root.querySelectorAll('#hintSeg button, #themeSeg button, #canvasSeg button')) {
        const rg = document.createRange(); rg.selectNodeContents(b);
        const room = (b.getBoundingClientRect().width - rg.getBoundingClientRect().width) / 2;
        out.push([b.closest('.seg').id, b.textContent.trim(), Math.round(room * 10) / 10]);
      }
      const segs = ['hintSeg', 'themeSeg', 'canvasSeg'].map(i => Math.round(document.getElementById(i).getBoundingClientRect().right));
      return { pills: out, rights: segs }; }"""
    for _w, _path, _btn in ((1100, "/flip", "#moreBtn"), (1100, "/skribl-pad", "#menuBtn"),
                            (390, "/flip", "#moreBtn"), (390, "/skribl-pad", "#menuBtn")):
        _rp = b.new_page(viewport={"width": _w, "height": 844})
        _rp.goto(f"{BASE}{_path}", wait_until="load"); _rp.wait_for_timeout(900)
        _rp.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _rp.click(_btn); _rp.wait_for_timeout(500)
        _rp.click("#menuSettingsItem"); _rp.wait_for_timeout(400)
        _room = _rp.evaluate(ROOM)
        _tight = [f"{seg} {lab!r} {room}px" for seg, lab, room in _room["pills"] if room < 8]
        check(f"at {_w} on {_path}: every menu pill keeps 8px beside its label",
              not _tight, "; ".join(_tight))
        check(f"at {_w} on {_path}: the three rows' switches share one right edge",
              max(_room["rights"]) - min(_room["rights"]) <= 1, str(_room["rights"]))
        _rp.close()

    fp.click("#hintSeg button[data-hints='off']")
    fp.wait_for_timeout(300)
    check("turning tips off on Flip stores it",
          fp.evaluate("() => window.SkriblHints.isEnabled()") is False)

    pd = ctx.new_page()
    pd.goto(f"{BASE}/skribl-pad", wait_until="load")
    pd.wait_for_timeout(1400)
    pd.click("#menuBtn")
    pd.wait_for_timeout(400)
    pd.click("#menuSettingsItem")
    pd.wait_for_timeout(300)
    check("the Tips control is in Pad's menu too", pd.is_visible("#hintSeg"),
          "a user on Pad would have to open Flip to turn tips off")
    check("Pad reads OFF because Flip set it",
          pd.evaluate("() => document.querySelector"
                      "(\"#hintSeg button[data-hints='off']\").classList.contains('on')"),
          "the two switches disagree — that IS the confusing version")
    check("and Pad agrees with the stored value",
          pd.evaluate("() => window.SkriblHints.isEnabled()") is False)

    # Pad's magnifier centres exactly as Flip's does, so it earns the same hint
    # — under the same key, so learning it once is learning it everywhere.
    pd.evaluate("() => { window.SkriblHints.reset(); }")
    pd.reload(wait_until="load")
    pd.wait_for_timeout(1400)
    pd.click("#magnifyBtn")
    pd.wait_for_timeout(500)
    check("Pad shows the magnify hint too", pd.is_visible(".skribl-hint"),
          "Pad's magnifier centres the same way and said nothing about it")

    fp2 = ctx.new_page()
    fp2.goto(f"{BASE}/flip", wait_until="load")
    fp2.wait_for_timeout(1400)
    # Flip shows a one-time intro toast on load (v204, key 'flip-intro'), a
    # DIFFERENT hint than magnify-pan. Dismiss it and assert on the magnify
    # TEXT — the intent is that magnify-pan is not taught twice across
    # surfaces, not that Flip is silent on load.
    dismiss_intro(fp2)
    # Flip has no #magnifyBtn to click — Magnify is on Pad's toolbar only (see
    # the note at the first hover assertion). Its magnify HINT code is still
    # there: flip.js calls SkriblHints.show('magnify-pan', ...) exactly as app.js
    # does. So this drives the mechanism the assertion is actually about — the
    # shared seen-key — instead of a button that is not on the page. If the key
    # were per-surface rather than shared, this show() would display the hint and
    # the check below would fail, which is the regression it exists to catch.
    fp2.evaluate("() => window.SkriblHints.show('magnify-pan',"
                 " 'Zoom centres — scroll or hold Space and drag to aim it.')")
    fp2.wait_for_timeout(500)
    check("and Flip does NOT teach it again after Pad did",
          fp2.evaluate("() => { const h = document.querySelector('.skribl-hint');"
                       " return !(h && h.classList.contains('in')"
                       " && /magnif|zoom|scroll|space/i.test(h.textContent)); }"),
          "the same lesson twice, once per surface")
    ctx.close()

    hp.close()
    b.close()

summarise_and_exit()
