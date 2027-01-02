"""The profile's Skribls tab: real posts, one payload at a time, one player.

/library used to be a MOCK. It carried its own replay engine and a table of
hand-drawn motifs, and rendered those — nothing on it had ever been posted by
anyone, while it was registered as a real route that a host mounting Skribl got
in their own URL space. README.md carried a warning saying so.

That is the shape of thing this harness exists to refuse, and the reason is not
the pretending: a page that draws its own content cannot tell you whether the
thing it previews WORKS. This suite is what replaced the warning.

THREE PROPERTIES, in the order they matter:

  1. IT PLAYS REAL POSTS. Fixtures are recorded in Pad and posted through the
     API; the page reads GET /api/skribls and plays what comes back.
  2. IT IS NOT A THIRD PLAYER. The stage is inlineplayer.js — the same one the
     feed and a host's composer use — driven through the handle it exposes.
     Three replay implementations would drift, and verify_sharedrules.py's note
     says what that costs: nothing an author can see reveals it.
  3. IT FETCHES ONE PAYLOAD AT A TIME. The grid is share-card images. Fifty
     mounted players each holding a payload is tens of megabytes for a page of
     thumbnails, which is the exact cost GET /api/skribls returns metadata to
     avoid.
"""
import json
import math
import os
import pathlib
import re
import sys
import urllib.request
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))          # the server-side seam check imports skribl

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    print("No assertions were executed. This is NOT evidence the library works.")
    raise SystemExit(77)

results = []


check = make_check(results)

# THE LINE UNDER THE LIST, AT 12PX (the owner, after the polish run: the last
# words under 12px go up). The words of its two links that are shown, each
# with its size: "Have a key? Use it" on an empty list, "Use a delete key"
# and "Clear list" once there are posts.
FOOT_WORDS = """() => [...document.querySelectorAll('#postedRecover, #postedClear')].flatMap(b => {
  const shown = e => e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) && !!e.textContent.trim();
  const leaves = [...b.querySelectorAll('span')].filter(s => !s.querySelector('span'));
  return (leaves.length ? leaves : [b]).filter(shown).map(e => [e.textContent.trim(), parseFloat(getComputedStyle(e).fontSize)]); })"""


# THROUGH THE SHEET, IN ONE BROWSER CONTEXT (v304). The fixtures used to be
# posted with a fetch() evaluated in the Pad's page, marked public, and the
# library read the public listing. A profile is somebody's now: with no host
# identity, /library shows what THIS BROWSER posted, from the record
# lib/posted.js writes when the sheet's post succeeds. So the fixtures go
# through the real sheet, and every page in this suite shares one context —
# a fresh Playwright page is a fresh localStorage, which is exactly the
# "another browser" case, pinned separately below.
def post_one(ctx, title, turns=4, tick=False):
    pg = ctx.new_page()
    pg.set_viewport_size({"width": 1280, "height": 900})
    browsing.goto(pg, BASE, "/skribl-pad")
    pg.evaluate("() => { localStorage.removeItem('skribl_draft_v2'); if (window.SkriblHints) window.SkriblHints.hide(); }")
    box = pg.locator("#canvas").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    for i in range(70):
        t = i / 70
        pg.mouse.move(cx + math.cos(t * math.pi * turns) * (25 + t * 140),
                      cy + math.sin(t * math.pi * turns) * (25 + t * 110))
        if i % 5 == 0:
            pg.wait_for_timeout(90)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    if pg.is_visible("#recordBtn"):
        pg.click("#recordBtn")
        pg.wait_for_timeout(400)
    pg.click("#postBtn")
    pg.wait_for_timeout(400)
    pg.fill("#postTitleInput", title)
    if tick:
        pg.click(".post-check")
    got = {}
    pg.on("response", lambda r: got.update(r.json()) if (r.request.method == "POST"
          and r.url.split("?")[0].endswith("/api/skribls") and r.ok) else None)
    pg.click("#postSubmitBtn")
    for _ in range(100):
        pg.wait_for_timeout(100)
        if "id" in got and not pg.evaluate("() => document.getElementById('postResult').hidden"):
            break
    pg.close()
    return got.get("id")


with sync_playwright() as sp:
    b = sp.chromium.launch()

    # UNIQUE PER RUN. run_harness.sh gives one server and one database to every
    # suite in an invocation, so the search assertion below was matching
    # verify_inline.py's "Harness fixture A" as well as this suite's own — two
    # tiles where it wanted one, intermittently, depending on which suites ran.
    # Exactly the cross-suite state START-HERE.md warns passes the seal and
    # fails CI. A token nothing else can produce makes the query this suite's.
    tag = "lib" + os.urandom(4).hex()
    ctx = b.new_context()
    # alpha stays unlisted (the box at its default); beta is ticked public.
    ids = [post_one(ctx, tag + " alpha", 4), post_one(ctx, tag + " beta", 2, tick=True)]
    if not all(ids):
        check("two skribls posted through the sheet (fixture)", False, str(ids))
        print("\n" + "=" * 62 + "\n0/1 passed")
        sys.exit(1)
    check("two skribls posted through the sheet (fixture)", True, ", ".join(ids))

    pg = ctx.new_page()
    pg.set_viewport_size({"width": 1280, "height": 1000})
    errs = []
    payload_reqs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("request", lambda r: payload_reqs.append(r.url)
          if re.search(r"/api/skribls/[A-Za-z0-9_-]+$", r.url) else None)
    browsing.goto(pg, BASE, "/library")

    tiles = pg.evaluate("() => document.querySelectorAll('#postedList .posted-row').length")
    check("the grid is built from real posts, not from demo motifs",
          tiles >= 2, f"{tiles} tiles")
    check("no page errors", not errs, "; ".join(errs[:2]))
    _full = pg.evaluate("""() => { const shown = el => !!el && !el.hidden && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
        return { card: shown(document.getElementById('stageEmpty')), transport: shown(document.querySelector('.player .transport')),
                 stage: shown(document.querySelector('.player .stageCanvasWrap')) }; }""")
    check("with posts, the player is the player: no empty card, the stage and its controls shown",
          not _full["card"] and _full["transport"] and _full["stage"], str(_full))

    # ONE PAYLOAD, for the one drawing on the stage. Not one per tile.
    check("only the selected Skribl's payload is fetched",
          len(payload_reqs) == 1,
          f"{len(payload_reqs)} payload fetch(es) for {tiles} tiles: "
          f"{payload_reqs}")
    # COUNTED, THEN MEASURED: an .every() over an empty list is TRUE, so a page
    # that rendered no pictures at all would answer this the same as one that
    # rendered them all correctly. Two of these went green on nothing for a
    # whole release elsewhere in the harness before anybody noticed.
    _posters = pg.evaluate("""() => {
        const imgs = [...document.querySelectorAll('#postedList .posted-poster')];
        return { n: imgs.length,
                 ok: imgs.every(i => /\\/s\\/[^/]+\\/poster$/.test(i.getAttribute('src'))) }; }""")
    check("every tile's picture is the poster, which is one cached image",
          _posters["n"] == tiles and _posters["ok"],
          f"{_posters} for {tiles} tiles")
    # FOLLOWED, not read. These fixtures are posted through serializeSkribl()
    # and carry no thumbnail, so whatever the tile's src is, the bytes that
    # arrive are the server's fallback — and the fallback used to be the
    # branded 1200x630 share card, which every tile then showed cropped to
    # "ibl Pad / that replay in time with music" (v287 audit SK-BUG-006). fetch()
    # exposes the URL a redirect landed on; an <img> does not.
    _landed = pg.evaluate("""async () => {
        const img = document.querySelector('#postedList .posted-poster');
        const r = await fetch(img.getAttribute('src'));
        return r.url; }""")
    check("a tile with no thumbnail does NOT land on the branded share card",
          "og-card" not in _landed, f"landed on {_landed}")

    # ---- the stage IS the in-post player -----------------------------------
    # WAITED FOR, not assumed. select() fetches the payload and attaches the
    # player when it arrives, so `players()` is legitimately empty for the
    # instant after the page boots. This read it immediately and passed on
    # timing alone -- until v307's reconcile moved the boot sequence by a few
    # milliseconds and it started reporting `null` for a stage that was about
    # to be perfectly fine. A race that only ever passed is not a check.
    pg.wait_for_function("""() => { const el = document.getElementById('stageBox');
        const p = window.SkriblInline && window.SkriblInline.players()
                   .filter(x => x.el === el)[0];
        return !!(p && p.state().loaded); }""", timeout=15000)
    st = pg.evaluate("""() => {
        const el = document.getElementById('stageBox');
        const p = window.SkriblInline && window.SkriblInline.players()
                   .filter(x => x.el === el)[0];
        return p ? p.state() : null; }""")
    check("the stage is an inlineplayer instance, not a second replay engine",
          st is not None and st["loaded"] is True, json.dumps(st))
    check("it loaded a real drawing with a real duration",
          st and st["totalMs"] > 300, f"totalMs={st and st['totalMs']}")

    title0 = pg.inner_text("#pTitle")
    check("the newest Skribl is on the stage", title0.strip() != "—", title0)

    # ---- the transport -----------------------------------------------------
    pg.click("#btnPlay")
    # MOVING IS A STATE, NOT A DELAY. The stage loops a ~1s fixture (Pad caps
    # each recorded gap at 50ms) and the clock rounds to whole seconds, so a
    # fixed 900ms sampled the "0:00" half of a cycle about as often as not,
    # and the first play also waits on a lazy payload fetch. Sample the first
    # frame that shows movement; on a timeout, sample anyway for the report.
    _MOVING = """() => ({
        frac: parseFloat(document.getElementById('scrubFill').style.width) || 0,
        label: document.getElementById('tElapsed').textContent })"""
    try:
        moving = pg.wait_for_function(
            f"() => {{ const m = ({_MOVING})(); "
            f"return (m.frac > 0 && m.frac < 100 && !m.label.startsWith('0:00 /')) ? m : null; }}",
            timeout=6000).json_value()
    except PWTimeout:
        moving = pg.evaluate(_MOVING)
    # ONE PROGRESS, NOT TWO (from an iPhone, v304): the in-post player
    # draws a hairline along its bottom edge, and this page has a scrub track
    # of its own under the title. Both moving together read as two players.
    # The macro's progress=false hides the hairline -- hides, because
    # inlineplayer.js requires the element -- and the scrub is the progress.
    _bars = pg.evaluate("""() => { const p = document.querySelector('#stageBox .skribl-inline-prog');
        return { present: !!p, shown: !!p && getComputedStyle(p).display !== 'none',
                 scrub: getComputedStyle(document.getElementById('scrub')).display !== 'none' }; }""")
    check("the stage shows one progress: the scrub track, and the player's hairline is hidden",
          _bars["present"] and not _bars["shown"] and _bars["scrub"], str(_bars))
    check("play advances the scrub and the clock",
          0 < moving["frac"] < 100 and not moving["label"].startswith("0:00 /"),
          json.dumps(moving))
    # The transport reads the PLAYER's clock. Two clocks is two answers to "how
    # far through is it", and the one on screen would be the wrong one.
    live = pg.evaluate("""() => {
        const el = document.getElementById('stageBox');
        const p = window.SkriblInline.players().filter(x => x.el === el)[0].state();
        const shown = parseFloat(document.getElementById('scrubFill').style.width) || 0;
        return { player: p.totalMs ? p.elapsedMs / p.totalMs * 100 : 0, shown: shown }; }""")
    check("the scrub shows the player's own clock rather than one of its own",
          abs(live["player"] - live["shown"]) < 12,
          f"player {live['player']:.1f}% vs shown {live['shown']:.1f}%")

    pg.click("#btnPlay")
    pg.wait_for_timeout(500)
    paused = pg.evaluate("""() => {
        const el = document.getElementById('stageBox');
        return window.SkriblInline.players().filter(x => x.el === el)[0]
                 .state().state; }""")
    check("play/pause is a toggle", paused == "paused", paused)

    pg.click("#btnRestart")
    pg.wait_for_timeout(300)
    pg.click("#btnPlay")            # restart plays; this pauses it again
    pg.wait_for_timeout(200)
    restarted = pg.evaluate("""() => {
        const el = document.getElementById('stageBox');
        return window.SkriblInline.players().filter(x => x.el === el)[0]
                 .state().elapsedMs; }""")
    check("restart goes back to the beginning",
          restarted < 900, f"elapsedMs={restarted:.0f}")

    # Scrub: click three-quarters along and the player must be there.
    pg.evaluate("""() => {
        const s = document.getElementById('scrub');
        const r = s.getBoundingClientRect();
        s.dispatchEvent(new MouseEvent('click', {
          clientX: r.left + r.width * 0.75, clientY: r.top + r.height / 2,
          bubbles: true })); }""")
    pg.wait_for_timeout(300)
    sought = pg.evaluate("""() => {
        const el = document.getElementById('stageBox');
        const p = window.SkriblInline.players().filter(x => x.el === el)[0].state();
        return p.totalMs ? p.elapsedMs / p.totalMs : -1; }""")
    check("the scrub track seeks the drawing",
          0.6 < sought < 0.9, f"landed at {sought:.2f} of the replay")

    # THE TRANSPORT RESTS WHEN THE DRAWING DOES. It read the player ten times a
    # second for as long as the page was open, playing or not, and a phone kept
    # waking up for a drawing standing still. Every read repaints the play
    # icon, so counting the icon's repaints counts the reads.
    _READS = """(ms) => new Promise(done => {
        let n = 0;
        const mo = new MutationObserver(r => { n += r.length; });
        mo.observe(document.getElementById('playIcon'), { childList: true });
        setTimeout(() => { mo.disconnect(); done(n); }, ms); })"""
    _STATE = """() => { const el = document.getElementById('stageBox');
        return window.SkriblInline.players().filter(x => x.el === el)[0].state().state; }"""
    _still = pg.evaluate(_STATE)
    _reads = pg.evaluate(_READS, 3000)
    check("with the drawing still, the transport reads the player about once a second, not ten times",
          _still != "playing" and _reads <= 5, f"{_reads} reads in 3 s, the player {_still}")
    # ...and a tap on the drawing, which the player handles itself, still shows
    # on the transport at once. The tap lands just after a read, so a read of
    # its own would be a second away: Pause showing at once means the press
    # woke the transport, not the clock.
    pg.evaluate("""() => new Promise(done => {
        const mo = new MutationObserver(() => { mo.disconnect(); done(); });
        mo.observe(document.getElementById('playIcon'), { childList: true }); })""")
    pg.evaluate("""() => { window.__tapAt = 0; window.__lit = 0;
        document.addEventListener('pointerup', () => { window.__tapAt = performance.now(); },
                                  { capture: true, once: true });
        // The glyph, not the title: lib/tooltip.js takes titles over. The two
        // bars of Pause are what the eye sees.
        const icon = document.getElementById('playIcon');
        const mo = new MutationObserver(() => {
          if (!window.__lit && icon.innerHTML.includes('M6 5h4')) { window.__lit = performance.now(); mo.disconnect(); } });
        mo.observe(icon, { childList: true }); }""")
    _box = pg.locator("#stageBox").bounding_box()
    pg.mouse.click(_box["x"] + _box["width"] / 2, _box["y"] + _box["height"] / 2)
    try:
        pg.wait_for_function("() => window.__lit > 0", timeout=3000)
    except PWTimeout:
        pass
    _tap = pg.evaluate("""() => ({ lag: window.__lit && window.__tapAt ? window.__lit - window.__tapAt : null })""")
    _tap["state"] = pg.evaluate(_STATE)
    check("...and a tap on the drawing shows on the transport at once (Play turns to Pause)",
          _tap["state"] == "playing" and _tap["lag"] is not None and _tap["lag"] < 400, json.dumps(_tap))

    # A page ABOUT one drawing has its own Loop; like every replay's it starts
    # off since Nov 15 (the owner: "Start with it off by default"), so a
    # Restart plays the drawing once.
    pg.click("#btnRestart")
    pg.wait_for_timeout(4000)
    ended = pg.evaluate("""() => {
        const el = document.getElementById('stageBox');
        return window.SkriblInline.players().filter(x => x.el === el)[0].state(); }""")
    check("with loop off the replay stops at the end instead of going round",
          ended["state"] != "playing"
          and ended["elapsedMs"] >= ended["totalMs"] - 60,
          json.dumps(ended))

    # ---- picking another one -----------------------------------------------
    before = len(payload_reqs)
    pg.evaluate("() => document.querySelectorAll('#postedList .posted-row .posted-main')[1].click()")
    pg.wait_for_timeout(2500)
    title1 = pg.inner_text("#pTitle")
    check("picking a tile puts that Skribl on the stage",
          title1.strip() != title0.strip(), f"{title0.strip()!r} -> {title1.strip()!r}")
    check("and fetches exactly one more payload",
          len(payload_reqs) == before + 1,
          f"{len(payload_reqs) - before} fetch(es)")

    # ---- search says what it is doing --------------------------------------
    pg.fill("#postedSearch", tag + " alpha")
    # WAIT FOR THE FILTER, do not sleep at it. The grid re-renders on `input`,
    # and a fixed pause raced it: this read 2 tiles on one run and 1 on the next
    # with the same code, which is a flaky assertion rather than a finding.
    try:
        pg.wait_for_function(
            "() => document.querySelectorAll('#postedList .posted-row').length === 1",
            timeout=4000)
    except Exception:
        pass
    filtered = pg.evaluate("() => document.querySelectorAll('#postedList .posted-row').length")
    typed = pg.evaluate("() => document.getElementById('postedSearch').value")
    foot = pg.inner_text("#libFoot")
    check("the search filters the grid", filtered == 1,
          f"{filtered} tiles for {typed!r}")
    # The footer names WHAT is being filtered: "your N" for a browser's list
    # (all of it is on the page), "the N loaded so far" for a host's paged
    # listing. A box that looked like it searched everything would lie.
    check("and says what it is filtering, with the count",
          re.search(r"Filtering (your|the) \d+", foot) is not None,
          f"{foot!r} — the API has no search, so the footer must say what "
          f"population the box filters")
    # The unfiltered footer read "Newest first, from GET /api/skribls." and the
    # bio spoke of "the transport a post does not get". A visitor is not the
    # reader of a route table: no method-plus-path token in the page's visible
    # text, in either footer state. Red on v287.
    pg.fill("#postedSearch", "")
    pg.wait_for_timeout(300)
    _visible = pg.evaluate("() => document.body.innerText")
    check("the library's visible text names no endpoint",
          not re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/", _visible),
          (re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/\S*", _visible) or [""])[0]
          if re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/", _visible) else "")

    # ---- WHOSE skribls these are (v304) -------------------------------------
    print("\nLIBRARY — a profile is somebody's")
    on_page = pg.evaluate("() => [...document.querySelectorAll('#postedList .posted-row')].map(c => c.getAttribute('data-id'))")
    listed = []
    _cur = None
    for _ in range(50):
        _u = urllib.request.urlopen(BASE + "/api/skribls?limit=100" + (f"&cursor={_cur}" if _cur else ""), timeout=20)
        _body = json.loads(_u.read().decode())
        listed += [i["id"] for i in _body.get("items", [])]
        _cur = _body.get("next_cursor")
        if not _cur:
            break
    check("newest first: the post made last is the first tile", on_page[:1] == [ids[1]], str(on_page))
    check("the unlisted post is on this browser's profile", ids[0] in on_page, str(on_page))
    check("...and NOT in the public listing the gallery reads", ids[0] not in listed)
    check("the ticked post is on the profile and in the listing", ids[1] in on_page and ids[1] in listed)
    check("nothing on the profile is a post this browser did not make",
          set(on_page) <= set(ids), f"extra: {sorted(set(on_page) - set(ids))}")
    pg.evaluate("() => document.querySelector('.posted-row[data-id=\"%s\"] .posted-main').click()" % ids[1])
    pg.wait_for_timeout(1200)
    check("the stage says the ticked one is in the gallery",
          "gallery" in pg.inner_text("#pVis").lower(), pg.inner_text("#pVis"))
    pg.evaluate("() => document.querySelector('.posted-row[data-id=\"%s\"] .posted-main').click()" % ids[0])
    pg.wait_for_timeout(1200)
    # ONE VOCABULARY. The row, the chip and the stage all say "link only" for
    # an unlisted post; the stage said "unlisted" until the v304 proofread.
    check("...and the other is link only, in the row's own words",
          pg.inner_text("#pVis").strip() == "link only", pg.inner_text("#pVis"))

    # ONE LINE, NOT TWO. The word lived in `.pstats` -- a block built for a
    # social-count row this page never renders -- so it sat alone under the
    # title with 10px of margin over it (owner's screenshot). Asserted as
    # "the same line box as the age", which is what the eye complained
    # about, rather than as "it is inside .prow", which a stray
    # `display: block` on the span would still satisfy.
    _line = pg.evaluate("""() => {
        const v = document.getElementById('pVis'), m = document.getElementById('pMeta');
        const vr = v.getBoundingClientRect(), mr = m.getBoundingClientRect();
        return { top: Math.round(vr.top - mr.top), left: Math.round(vr.left - mr.right),
                 w: Math.round(vr.width), inRow: !!v.closest('.prow'),
                 pstats: document.querySelectorAll('.pstats').length }; }""")
    check("the visibility word shares the meta line with the age",
          _line["w"] > 0 and _line["inRow"] and abs(_line["top"]) <= 1 and _line["left"] > 0,
          f"{_line} \u2014 wanted the same top as #pMeta and a start to its right")
    check("...and nothing is left of the block it used to sit in",
          _line["pstats"] == 0, f"{_line['pstats']} .pstats elements still in the page")

    # WHILE WE WERE IN THAT BLOCK: `.st` next door was unscoped, and the
    # only element on this page carrying that class is the one `<path
    # class="st">` inside the brand mark, which the header includes. So a
    # page stylesheet was setting `display: flex` on a shared component's
    # internal path -- the same shape of bug verify_inline caught on the
    # gallery, found by grepping for who actually uses the class rather
    # than by reading the rule. It is `.card .st` now.
    #
    # Measured on the real path, not on the source: a rule scoped to a
    # container that happens to contain the mark would read as fixed in
    # the stylesheet and still be wrong here.
    _mark_ink = pg.evaluate("""() => {
        const p = document.querySelector('.brand-mark path.st');
        if (!p) return { missing: true };
        const cs = getComputedStyle(p);
        return { display: cs.display, font: cs.fontFamily.indexOf('mono') >= 0 }; }""")
    check("no page rule reaches the brand mark's own path",
          not _mark_ink.get("missing") and _mark_ink["display"] != "flex",
          f"{_mark_ink} \u2014 an unscoped `.st` in this page's sheet matches it")

    # ---- the actions on a row, and the filter (v304) -----------------------
    print("\nLIBRARY — a row can do what the tray could, and more")
    acts = pg.evaluate("""(id) => { const r = document.querySelector('.posted-row[data-id="' + id + '"]');
        return { buttons: [...r.querySelectorAll('.posted-actions button')].map(b => b.className.split(' ')[0]),
                 share: !!r.querySelector('.posted-share'), canShare: !!navigator.share,
                 poster: !!r.querySelector('.posted-poster'),
                 badge: !!r.querySelector('.posted-sub svg'),
                 thumbKind: !!r.querySelector('.posted-thumb svg:not(.posted-sound)'),
                 gallery: (r.querySelector('.posted-gallery') || {}).textContent,
                 pressed: (r.querySelector('.posted-gallery') || {getAttribute: () => null}).getAttribute('aria-pressed') }; }""", ids[0])
    check("a keyed row offers Copy link, the gallery switch, Delete and Copy key",
          {"posted-copy", "posted-gallery", "posted-delete", "posted-key"} <= set(acts["buttons"]), str(acts["buttons"]))
    check("Share is offered exactly where the system has a share sheet", acts["share"] == acts["canShare"],
          f"share button={acts['share']} navigator.share={acts['canShare']}")
    check("the row's picture is the poster, with the kind's icon beside the words",
          acts["poster"] and acts["badge"] and not acts["thumbKind"],
          f"{acts} \u2014 the pen and the book were badges in the poster's corner, "
          f"competing with an 84x63 drawing for the same box; they stand in "
          f"front of the fact they qualify now, and the corner is the sound "
          f"badge's alone")

    # THE TWO BADGES, MEASURED (the speaker is "slightly too small"
    # and should hang off the thumb the way the drawer's 42px tile always
    # has). Three separate properties, because three separate things were
    # wrong and a single "it looks right" would pin none of them:
    #
    #   CLIP      the speaker cannot cross the thumb's corner while
    #             `.posted-thumb` carries `overflow: hidden`, so the pin
    #             here is .posted-shot -- the wrapper that took the clip
    #             off the thumb and left it on the picture, which is the
    #             only part that needs one. The overhang ITSELF is
    #             measured further down, on a row that has sound.
    #   PLACE     the kind is IN THE WORDS and no longer on the poster at
    #             all. It was a badge in the thumb's top-left corner, which
    #             is a reading of a 17px glyph against whatever the drawing
    #             happens to put behind it; in front of "replay" it is part
    #             of the sentence the row already says. Measured as being
    #             LEFT of the words rather than merely present, because a
    #             mark after them qualifies nothing.
    #
    _mark = pg.evaluate("""(id) => {
        const r = document.querySelector('.posted-row[data-id="' + id + '"]');
        const sub = r.querySelector('.posted-sub');
        const kind = sub && sub.querySelector('svg');
        const out = { shot: !!r.querySelector('.posted-shot'), shotClips: false,
                      inSub: !!kind,
                      onThumb: !!r.querySelector('.posted-thumb svg:not(.posted-sound)') };
        const sh = r.querySelector('.posted-shot');
        if (sh) out.shotClips = getComputedStyle(sh).overflow === 'hidden';
        if (kind && sub) {
          const kr = kind.getBoundingClientRect(), sr = sub.getBoundingClientRect();
          out.fromLeft = Math.round(kr.left - sr.left);
          out.width = Math.round(kr.width);
          /* the glyph has to be ON the line, not floating above or below it */
          out.centred = Math.abs((kr.top + kr.bottom) / 2
                               - (sr.top + sr.bottom) / 2) <= 3;
        }
        return out; }""", ids[1])
    check("the kind mark leads the words it qualifies, and is not on the poster",
          _mark.get("inSub") and not _mark.get("onThumb")
          and _mark.get("fromLeft") == 0 and _mark.get("centred"),
          f"{_mark} \u2014 a mark after the words qualifies nothing, and one off "
          f"the line reads as a second row")
    check("the picture carries the clip, not the thumb (.posted-shot)",
          bool(_mark.get("shot")) and bool(_mark.get("shotClips")),
          f"{_mark} \u2014 with the clip back on .posted-thumb the badge below is cut off")

    check("the unlisted post's switch reads link only, unpressed",
          acts["gallery"] == "Link only" and acts["pressed"] == "false", str(acts))

    # THE FILTER: chips narrow to the two states a post of yours can be in.
    pg.click('.chips .chip[data-filter="public"]')
    pg.wait_for_timeout(300)
    shown_pub = pg.evaluate("() => [...document.querySelectorAll('#postedList .posted-row')].map(r => r.getAttribute('data-id'))")
    pg.click('.chips .chip[data-filter="unlisted"]')
    pg.wait_for_timeout(300)
    shown_unl = pg.evaluate("() => [...document.querySelectorAll('#postedList .posted-row')].map(r => r.getAttribute('data-id'))")
    pg.click('.chips .chip[data-filter="all"]')
    pg.wait_for_timeout(300)
    check("'In the gallery' shows the ticked post and not the other", shown_pub == [ids[1]], str(shown_pub))
    check("'Link only' shows the other and not the ticked one", shown_unl == [ids[0]], str(shown_unl))

    # THE GALLERY SWITCH: PATCH visibility with the key, and the record follows.
    patched = []
    pg.on("request", lambda r: patched.append(r.url) if r.method == "PATCH" else None)
    pg.click(f'.posted-row[data-id="{ids[0]}"] .posted-gallery')
    pg.wait_for_timeout(1500)
    after = pg.evaluate("""(id) => { const r = document.querySelector('.posted-row[data-id="' + id + '"]');
        const e = JSON.parse(localStorage.getItem('skribl_posted_v1')).find(x => x.id === id);
        return { text: r.querySelector('.posted-gallery').textContent, pressed: r.querySelector('.posted-gallery').getAttribute('aria-pressed'),
                 stored: e && e.visibility, live: document.getElementById('postedStatus').textContent }; }""", ids[0])
    listed_ids_after = []
    _cur = None
    for _ in range(50):
        _u = urllib.request.urlopen(BASE + "/api/skribls?limit=100" + (f"&cursor={_cur}" if _cur else ""), timeout=20)
        _body = json.loads(_u.read().decode())
        listed_ids_after += [i["id"] for i in _body.get("items", [])]
        _cur = _body.get("next_cursor")
        if not _cur:
            break
    check("the switch PATCHes that post's visibility", any(f"/api/skribls/{ids[0]}" in u for u in patched), str(patched))
    check("...the post is in the public listing now", ids[0] in listed_ids_after)
    check("...the row and the record say in the gallery",
          after["text"] == "In gallery" and after["pressed"] == "true" and after["stored"] == "public" and "gallery" in after["live"].lower(),
          str(after))

    # DELETE, armed then done: the post is gone for everyone, the row with it.
    pg.click(f'.posted-row[data-id="{ids[1]}"] .posted-delete')
    pg.wait_for_timeout(300)
    armed = pg.evaluate("(id) => !!document.querySelector('.posted-row[data-id=\"' + id + '\"]') && "
                        "document.querySelector('.posted-row[data-id=\"' + id + '\"] .posted-delete').classList.contains('armed')", ids[1])
    check("the first tap on Delete arms it and removes nothing", armed)
    pg.click(f'.posted-row[data-id="{ids[1]}"] .posted-delete')
    pg.wait_for_timeout(1500)
    try:
        st_gone = urllib.request.urlopen(BASE + f"/api/skribls/{ids[1]}", timeout=20).status
    except urllib.error.HTTPError as e:
        st_gone = e.code
    check("the second tap deletes it for everyone (404 now) and the row is gone",
          st_gone == 404 and not pg.evaluate("(id) => !!document.querySelector('.posted-row[data-id=\"' + id + '\"]')", ids[1]),
          f"GET {st_gone}")
    ids_left = [ids[0]]

    # ---- a phone: Share on every row, and nothing runs past the edge -------
    # From an iPhone: the page ran over the right margin. The grid's
    # one column was a bare 1fr, whose minimum is its content's minimum, so a
    # row that would not shrink (a title beside its actions) widened the
    # column, the card and the page. minmax(0, 1fr) holds the column at the
    # viewport; and on a phone every row also carries Share, so a row with
    # more than one action wraps them under the title. Measured as the
    # document's scroll width, under mobile emulation with a share sheet.
    # TWO PHONES: one with a share sheet (every row wraps its actions, which
    # is the case a phone shows) and one without (a plain row keeps its one
    # action beside the title, which is the case that widened the column).
    # Both must hold; they are red under different mutations.
    for _vw, _sheet in ((320, True), (360, True), (390, True), (320, False)):
        _mctx = b.new_context(viewport={"width": _vw, "height": 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)
        _mp = _mctx.new_page()
        # Headless Chromium has no share sheet even under mobile emulation; a
        # phone does. The module reads navigator.share, so it is given one.
        if _sheet:
            _mp.add_init_script("navigator.share = () => Promise.resolve();")
        browsing.goto(_mp, BASE, "/library")
        _mp.evaluate("""() => { localStorage.setItem('skribl_posted_v1', '[]');
            window.SkriblPosted.add({ id: 'keyedrow', url: '/s/keyedrow', title: 'Y yuh t g cc h b b', kind: 'pad', pages: 1, tok: 'k', visibility: 'public' });
            window.SkriblPosted.add({ id: 'plainrow', url: '/s/plainrow', title: 'Tttt', kind: 'flip', pages: 4 });
            if (window._skriblPostedUI) window._skriblPostedUI.render(); }""")
        _mp.wait_for_timeout(500)
        _m = _mp.evaluate("""() => ({ share: !!navigator.share,
            shares: document.querySelectorAll('#postedList .posted-share').length,
            vw: document.documentElement.clientWidth, sw: document.documentElement.scrollWidth,
            wide: [...document.querySelectorAll('.wrap *')].filter(e => e.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
                    .slice(0, 3).map(e => e.className) })""")
        _lab = f"at {_vw} on a phone {'with' if _sheet else 'without'} a share sheet"
        check(f"{_lab}: Share is on every row exactly when the system has a sheet",
              _m["share"] == _sheet and _m["shares"] == (2 if _sheet else 0), str(_m))
        check(f"{_lab}: nothing runs past the right edge",
              _m["sw"] <= _m["vw"], f"scrollWidth {_m['sw']} > viewport {_m['vw']}: {_m['wide']}")
        if _sheet:
            # A held column stops the overflow; a row that still did not wrap
            # would pay for it by squeezing its title to nothing. So on a phone
            # with a sheet, a plain row's two actions go behind its one ⋯ (the
            # owner's pick A after v324; they sat under the title before), the
            # ⋯ on the title's line, and the title keeps its room.
            _pr = _mp.evaluate("""() => { const r = document.querySelector('.posted-row[data-id=plainrow]');
                const t = r.querySelector('.posted-main').getBoundingClientRect(), m = r.querySelector('.posted-more');
                const mr = m && m.getBoundingClientRect();
                return { titleW: Math.round(t.width), more: !!mr && mr.width >= 44 && mr.top < t.bottom && mr.bottom > t.top && mr.right <= innerWidth,
                         actions: r.querySelectorAll('.posted-actions button').length,
                         strip: !!r.querySelector('.posted-actions').getClientRects().length }; }""")
            check(f"{_lab}: a plain row's two actions are behind one ⋯ on its title's line, and the title keeps its room",
                  _pr["actions"] == 2 and _pr["more"] and not _pr["strip"] and _pr["titleW"] >= 120, str(_pr))
        _mctx.close()

    # ---- full screen -------------------------------------------------------
    fs_enabled = pg.evaluate("() => !!document.fullscreenEnabled")
    fs_btn = pg.evaluate("() => !document.getElementById('btnFull').hidden")
    check("the full-screen button is shown exactly where the API exists", fs_btn == fs_enabled,
          f"enabled={fs_enabled} shown={fs_btn}")
    if fs_enabled:
        browsing.full_ready(pg)
        pg.click("#btnFull")
        pg.wait_for_timeout(600)
        # THE CLASS LIST, NOT THE WHOLE STRING. This compared className to
        # "stageCanvasWrap" exactly, which asserts the absence of every class
        # anything might ever add -- and lib/fullbar.js adds `skfull-host` to
        # whatever it attaches to, so a change about the bar's reserved height
        # reddened a row about which element went full screen.
        fs = pg.evaluate("""() => ({ el: document.fullscreenElement ? document.fullscreenElement.className : null,
            isStage: !!(document.fullscreenElement
                        && document.fullscreenElement.classList.contains('stageCanvasWrap')),
            pressed: document.getElementById('btnFull').getAttribute('aria-pressed'),
            exitShown: getComputedStyle(document.querySelector('.stageCanvasWrap > .player-btn.full-exit')).display !== 'none' })""")
        check("the stage wrap goes full screen, the button says pressed, and the way out is inside",
              fs["isStage"] and fs["pressed"] == "true" and fs["exitShown"], str(fs))
        pg.click(".stageCanvasWrap > .player-btn.full-exit")
        pg.wait_for_timeout(600)
        fs2 = pg.evaluate("""() => ({ el: document.fullscreenElement,
            pressed: document.getElementById('btnFull').getAttribute('aria-pressed'),
            exitShown: getComputedStyle(document.querySelector('.stageCanvasWrap > .player-btn.full-exit')).display !== 'none' })""")
        check("the in-frame control leaves full screen and the button follows the document",
              fs2["el"] is None and fs2["pressed"] == "false" and not fs2["exitShown"], str(fs2))
    pg.close()

    # ANOTHER BROWSER: a fresh context is a fresh localStorage, and a profile
    # that showed this one's posts to it would be the public listing again.
    other = b.new_page(viewport={"width": 1280, "height": 1000})
    browsing.goto(other, BASE, "/library")
    o_tiles = other.evaluate("() => document.querySelectorAll('#postedList .posted-row').length")
    # NOTHING POSTED YET (owner's L1; SK-AUD-008, 009): ONE Make button on the
    # page (the card's; the header's steps aside), the paragraph under the list
    # no longer repeats the card, and the custody line is the short one with
    # its action right after it. Asked of what is painted.
    o_empty = other.evaluate("""() => { const vis = el => !!el && el.getClientRects().length > 0 && getComputedStyle(el).display !== 'none';
        const pad = [...document.querySelectorAll('a.make, a#libMake')].filter(vis).map(a => a.textContent.trim());
        const note = document.querySelector('.posted-foot-note'), rec = document.getElementById('postedRecover');
        return { makes: pad, words: note ? note.innerText : '', rec: vis(rec) ? rec.innerText.trim() : null,
                 para: vis(document.getElementById('libEmpty')) }; }""")
    check("another browser sees none of them", o_tiles == 0, f"{o_tiles} tiles")
    # NOTHING POSTED, NOTHING TO PLAY (v319 once-over; the owner chose the card
    # from three mocks). The player had a dead Play, a dash for a title and a
    # 0:00 clock. The card is asked what is PAINTED (elementFromPoint at its
    # title), not where its box is, and the player's parts must be gone.
    o_card = other.evaluate("""() => { const c = document.getElementById('stageEmpty'), t = c && c.querySelector('.se-title');
        const shown = el => !!el && !el.hidden && getComputedStyle(el).display !== 'none' && el.getClientRects().length > 0;
        let painted = false;
        if (shown(t)) { t.scrollIntoView({ block: 'center' }); const r = t.getBoundingClientRect();
          const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); painted = !!at && t.contains(at); }
        const make = c && c.querySelector('a.make');
        return { painted: painted, title: t ? t.textContent.trim() : null,
                 make: make ? new URL(make.href).pathname : null,
                 dead: ['.player .transport', '.player .pmeta', '.player .scrub', '.player .stageCanvasWrap', '.player .now']
                   .filter(sel => shown(document.querySelector(sel))) }; }""")
    check("an empty Library shows the empty card, painted, and none of the player's parts",
          o_card["painted"] and o_card["title"] == "Your posted Skribls will show up here" and not o_card["dead"], str(o_card))
    check("...and its Make one goes to the Pad", (o_card["make"] or "").endswith("/skribl-pad"), str(o_card["make"]))
    # Blooby is the Home Screen icon in small, with the whole star (owner:
    # "using the Home Screen icon with full star instead of sticker"). One
    # picture, PAINTED in both themes (elementFromPoint at its centre), and it
    # is a tile: opaque from edge to edge along its middle, so his drawn
    # outline sits on its lilac and never on the page, with its corners
    # rounded away. The sticker it replaced had a white edge that looked bad
    # on both grounds.
    o_bl = other.evaluate("""async () => { const r = document.documentElement, was = r.getAttribute('data-theme');
        const imgs = [...document.querySelectorAll('#stageEmpty img')];
        await Promise.all(imgs.map(i => i.decode().catch(() => null)));
        const painted = () => imgs.filter(i => { i.scrollIntoView({ block: 'center' }); const b = i.getBoundingClientRect();
          return b.width > 0 && document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2) === i; })
          .map(i => i.getAttribute('src').split('?')[0].split('/').pop());
        r.setAttribute('data-theme', 'light'); const L = painted();
        r.setAttribute('data-theme', 'dark'); const D = painted();
        if (was === null) r.removeAttribute('data-theme'); else r.setAttribute('data-theme', was);
        const i = imgs[0], c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight;
        const g = c.getContext('2d'); g.drawImage(i, 0, 0);
        const a = (x, y) => g.getImageData(x, y, 1, 1).data[3], w = c.width, h = c.height, m = Math.floor(w / 2);
        return { n: imgs.length, light: L, dark: D, size: [w, h],
                 edges: [a(m, 0), a(m, h - 1), a(0, Math.floor(h / 2)), a(w - 1, Math.floor(h / 2))],
                 corners: [a(0, 0), a(w - 1, 0), a(0, h - 1), a(w - 1, h - 1)] }; }""")
    check("...one Blooby picture, the star badge, painted in light and in dark alike",
          o_bl["n"] == 1 and o_bl["light"] == ["blooby-star.webp"] and o_bl["dark"] == ["blooby-star.webp"], str(o_bl))
    check("...and it is a tile: opaque to its edges, corners rounded away, square",
          o_bl["size"][0] == o_bl["size"][1] > 0 and min(o_bl["edges"]) == 255 and max(o_bl["corners"]) == 0, str(o_bl))
    check("...one Make button on the page, the card's, saying what it makes",
          o_empty["makes"] == ["Make your first Skribl"], str(o_empty))
    check("...and one honest line about where the list lives, its key action right after it, nothing repeated under the list",
          o_empty["words"].startswith("Kept in this browser.") and "keys that delete your posts" in o_empty["words"]
          and o_empty["rec"] == "Have a key? Use it" and not o_empty["para"], str(o_empty))
    o_foot = other.evaluate(FOOT_WORDS)
    check("...its link, 'Have a key? Use it', at 12px",
          [w[0] for w in o_foot] == ["Have a key? Use it"] and all(w[1] >= 12 for w in o_foot), str(o_foot))
    # ONE EMPTY STATE, NOT TWO. lib/postedui.js renders its own "Nothing
    # posted yet" into the list, and the page renders "Nothing here yet"
    # under it; on the profile both showed, stacked, until the v304
    # proofread. The page owns it here (opts.pageEmpty), so the list renders
    # nothing. Counted as VISIBLE blocks whose text opens with "Nothing", so
    # a second message anywhere on the page fails this rather than only the
    # one that was there.
    o_nothing = other.evaluate("""() => [...document.querySelectorAll('#postedList *, #libEmpty, #stageEmpty *')]
        .filter(el => /^\\s*(Nothing|Your posted Skribls)/.test(el.textContent) && el.getClientRects().length && getComputedStyle(el).display !== 'none'
                      && !el.querySelector('p, div'))
        .map(el => el.textContent.trim().slice(0, 30))""")
    check("an empty profile says so ONCE", len(o_nothing) == 1 and not other.query_selector("#postedList .posted-empty"),
          str(o_nothing))
    other.close()

    # ---- the header points somewhere (v304 proofread) ---------------------
    # v314: the Gallery pill became a row in the page menu (the ••• beside
    # Make one), and the page is named "Your Skribl Library" everywhere.
    print("\nLIBRARY — the header names the page and carries Make one and the page menu")
    hp = ctx.new_page()
    hp.set_viewport_size({"width": 390, "height": 844})
    browsing.goto(hp, BASE, "/library")
    hp.wait_for_timeout(400)
    head = hp.evaluate("""() => { const g = document.getElementById('pageMenuBtn'), m = document.getElementById('libMake');
        const h = el => el ? el.getBoundingClientRect().height : 0;
        return { tag: (document.querySelector('.brand .tag') || {}).textContent,
                 label: (document.querySelector('.brand') || {getAttribute: () => null}).getAttribute('aria-label'),
                 title: document.title, h1: (document.getElementById('whoName') || {}).textContent,
                 menu: g ? g.getAttribute('aria-controls') : null, make: m ? m.getAttribute('href') : null,
                 gh: h(g), mh: h(m), ghost: !!document.querySelector('.top .ghost') }; }""")
    # No word beside the mark since v324 (owner: the heading says it); the
    # lockup still names the page to a screen reader.
    check("the lockup names the page, and the page is named Your Skribl Library",
          head["tag"] is None and head["label"] == "Your Skribl Library"
          and head["title"] == "Your Skribl Library" and head["h1"] == "Your Skribl Library", str(head))
    check("Make one and the page menu are in the bar, Make one pointing at the Pad",
          head["menu"] == "pageMenu" and (head["make"] or "").endswith("/skribl-pad") and not head["ghost"],
          str(head))
    check("...and both answer a tap 44px tall at phone width", head["gh"] >= 44 and head["mh"] >= 44, f"{head['gh']} / {head['mh']}")
    hp.close()

    # ---- an entry from before v304 (v304 proofread; rewritten v307) --------
    # lib/posted.js recorded no visibility until v304, so a legacy entry has
    # none. It used to be ASSUMED unlisted -- the server's default, and a fair
    # guess -- and v307 stopped guessing: the reconcile asks /api/skribls/meta
    # and the row shows what the post actually is. This fixture's post is
    # PUBLIC, so the guess and the truth disagree, which is what makes it worth
    # asserting. What has not changed is the point of the section: a legacy
    # entry still gets the switch. The first cut treated it as unknown and
    # offered nothing.
    print("\nLIBRARY — a browser-kept entry from before v304 gets the switch, and its REAL state")
    legacy = b.new_page(viewport={"width": 1280, "height": 1000})
    browsing.goto(legacy, BASE, "/library")
    legacy.evaluate("""(id) => localStorage.setItem('skribl_posted_v1', JSON.stringify([
        { id: id, url: '/s/' + id, title: 'legacy entry', kind: 'pad', pages: 1, tok: 'legacy-key-abcdefghijklmnopqrstuvwxyz012345', at: Date.now() }]))""", ids[0])
    legacy.reload(wait_until="load")
    legacy.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.library")
    legacy.wait_for_timeout(1200)
    lg = legacy.evaluate("""(id) => { const r = document.querySelector('.posted-row[data-id="' + id + '"]');
        if (!r) return null;
        const g = r.querySelector('.posted-gallery');
        return { sub: r.querySelector('.posted-sub').textContent, gallery: g ? g.textContent : null,
                 pressed: g ? g.getAttribute('aria-pressed') : null, stage: document.getElementById('pVis').textContent.trim() }; }""", ids[0])
    check("the legacy entry gets the switch, reading the post's REAL state",
          bool(lg) and lg["gallery"] == "In gallery" and lg["pressed"] == "true",
          f"{lg} — this post is public; before the reconcile the row assumed "
          f"the server's default and said Link only about a Skribl anyone "
          f"could already find")
    check("...and the row does NOT also say it in words, two inches away",
          bool(lg) and "link only" not in lg["sub"] and "in the gallery" not in lg["sub"],
          f"{lg} — the switch states it and changes it; the meta line saying "
          f"the same thing is the duplication a screenshot showed")
    check("...while the stage, which has no switch, still says it in words",
          bool(lg) and lg["stage"] == "in the gallery",
          f"{lg} — drop it there and nothing on the stage says what the "
          f"Skribl's visibility is")
    legacy.close()

    # ---- THE STAGE DOES NOT STRETCH THE DRAWING (v305) ---------------------
    #
    # The owner, from the profile page: "the image in the player is stretched".
    # It was, by 216% on a 9:16 drawing: the in-post player gave its canvas a
    # definite CSS width AND height, and the box's max-width/max-height then
    # clamped each axis on its own instead of preserving the ratio. The fix is
    # in inlineplayer.css/.js and verify_inline pins it on the feed; this pins
    # it HERE, because the stage is where it was seen and because this page
    # used to carry a rule of its own (.stageCanvasWrap canvas { width: 100% })
    # that would bring the whole thing back on its own. Same surface, different
    # way to lose it -- so it gets its own assertion rather than trusting the
    # feed's.
    print("\nLIBRARY — the stage shows the drawing at its own aspect")
    _shapes = [("9:16", 450, 800), ("4:3", 816, 612)]
    for _label, _cw, _chh in _shapes:
        _sp = ctx.new_page()
        _sp.set_viewport_size({"width": 1280, "height": 1000})
        browsing.goto(_sp, BASE, "/library")
        _mk = _sp.evaluate("""async (cs) => {
            const pts = []; for (let i = 0; i < 40; i++) pts.push({ x: 30 + i * 8,
              y: 30 + i * 14, color: '#e9ecf5', size: 8, t: i * 30, start: i === 0, erase: false });
            const r = await fetch('/api/skribls', { method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ frames: [{ strokes: pts, strokeGroups: [40] }],
                canvasSize: cs, title: 'aspect ' + cs.cssWidth + 'x' + cs.cssHeight }) });
            return await r.json(); }""", {"cssWidth": _cw, "cssHeight": _chh})
        _sp.evaluate("""(e) => localStorage.setItem('skribl_posted_v1', JSON.stringify(
            [{ id: e.id, url: e.url, title: 'aspect', kind: 'pad', pages: 1,
               visibility: 'unlisted', tok: e.deleteToken || null, at: Date.now() }]))""", _mk)
        _sp.reload(wait_until="load")
        _sp.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.library")
        _sp.wait_for_timeout(2500)
        _m = _sp.evaluate("""() => {
            const c = document.querySelector('#stageBox .skribl-inline-canvas');
            if (!c || !c.width) return null;
            const r = c.getBoundingClientRect();
            const box = c.closest('.skribl-inline').getBoundingClientRect();
            return { drawn: c.width / c.height, shown: r.width / r.height,
                     w: Math.round(r.width), h: Math.round(r.height),
                     bw: Math.round(box.width), bh: Math.round(box.height) }; }""")
        _sp.close()
        check(f"the stage shows a {_label} drawing at {_label}, not at the box's shape",
              _m and abs(_m["shown"] - _m["drawn"]) < 0.02,
              f"drawn {_m['drawn']:.3f}, shown {_m['shown']:.3f} "
              f"({_m['w']}x{_m['h']} in a {_m['bw']}x{_m['bh']} box)" if _m else "no canvas on the stage")
        check(f"...and the {_label} drawing fits inside the stage",
              _m and _m["w"] <= _m["bw"] + 1 and _m["h"] <= _m["bh"] + 1,
              f"{_m['w']}x{_m['h']} in {_m['bw']}x{_m['bh']}" if _m else "no canvas on the stage")

    # ---- COPY LINK SAYS WHAT HAPPENED (PRESEAL-002) ------------------------
    #
    # The stage's button ran its "Link copied" handler as BOTH arms of
    # .then(), and again when there was no Clipboard API at all, so a refused
    # copy was reported as a completed one -- the person walks away believing
    # they hold a link they do not. Driven with the clipboard REFUSING and the
    # execCommand fallback returning false, which is the state a locked-down
    # browser or an insecure context actually presents.
    print("\nLIBRARY — Copy link does not claim a copy that did not happen")
    for _case, _stub, _want_ok in (
        # STATEMENTS, NOT AN ARROW FUNCTION. add_init_script evaluates the
        # source; an arrow function is an expression that is never called, so
        # the stub silently does not apply and the real clipboard answers.
        # Caught here by the assertion going red on a tree that was correct.
        ("the clipboard refuses and the fallback fails",
         """Object.defineProperty(navigator, 'clipboard', {
            value: { writeText: function () { return Promise.reject(new Error('denied')); } },
            configurable: true });
          document.execCommand = function () { return false; };""", False),
        ("the clipboard accepts",
         """window.__copied = null;
          Object.defineProperty(navigator, 'clipboard', {
            value: { writeText: function (t) { window.__copied = t; return Promise.resolve(); } },
            configurable: true });""", True)):
        _cp = ctx.new_page()
        _cp.set_viewport_size({"width": 1280, "height": 1000})
        _cp.add_init_script(_stub)
        browsing.goto(_cp, BASE, "/library")
        _cp.wait_for_timeout(2000)
        _cp.click("#btnShare")
        _cp.wait_for_timeout(900)
        # WHEREVER THE WORDS ARE, `title` FIRST. This page runs lib/tooltip.js on
        # a fine pointer, and since v310 the module adopts a title written AFTER
        # load as well as at it -- so this answer is in data-tip here and in
        # `title` on a phone, and for the tick after the write it is in `title`
        # either way. The assertion is about the words.
        _said = _cp.evaluate("""() => ({
            title: (b => b.title || b.getAttribute('data-tip'))(document.getElementById('btnShare')),
            label: document.getElementById('btnShare').getAttribute('aria-label'),
            native: document.getElementById('btnShare').hasAttribute('title'),
            live: (document.getElementById('postedStatus') || {}).textContent || '',
            copied: window.__copied || null })""")
        _cp.close()
        if _want_ok:
            check(f"when {_case}, it says the link is copied — and it really was",
                  "copied" in _said["title"].lower() and bool(_said["copied"]), str(_said))
            # ...IN ONE TOOLTIP. The answer is written to `title`, and this page
            # runs lib/tooltip.js: until v310 that write reinstated the browser's
            # own tooltip under the drawn one and nothing took it away again.
            check("...and it says it once, in the drawn tooltip and not a native one",
                  _said["native"] is False, f"{_said} — both tooltips would show")
        else:
            check(f"when {_case}, it does NOT say the link is copied",
                  "link copied" not in _said["title"].lower()
                  and "link copied" not in _said["label"].lower(), str(_said))
            # ...AND SAYS SO OUT LOUD. A button that silently does nothing is
            # the same dead end from a screen reader's side.
            check("...and the failure reaches the live region",
                  "couldn't copy" in _said["live"].lower(), str(_said))

    # ---- ONE SKRIBL ON SCREEN AT A TIME (outside audit V319-001) ----------
    #
    # select() made the clicked row `current` before its payload had arrived.
    # Held in flight, the title, the highlighted row and Copy link all said B
    # while A went on playing under the transport; a B that then FAILED left
    # A on the stage with its title replaced by an error and Copy link
    # pointing at B. Driven here with B's payload request held open by the
    # suite, then refused, then let through -- and with an abandoned request
    # answering late, which must not move the stage.
    print("\nLIBRARY — picking another keeps one Skribl on screen until it has loaded")
    _held, _hold = [], {"on": True}
    def _hold_b(route):
        # Held, and answered by hand below -- or let through once `on` is off.
        # (Unrouting is not "let through": Playwright answers held requests
        # itself on unroute, which would land the late answer early.)
        if _hold["on"]:
            _held.append(route)
        else:
            route.continue_()
    # Its own browser and two posts of its own (earlier sections delete from
    # `ctx`). WHICH DRAWING IS ON THE STAGE is read from the payload itself:
    # every Skribl fetch's body is tagged with the id it was fetched for, and
    # the stage's attach/adopt record the tag they were handed. Duration was
    # the first fingerprint tried, and two posts drawn by the same gesture
    # loop come out within a few ms of each other -- it could not tell them
    # apart, and said so by failing on a correct tree.
    _actx = b.new_context()
    _two = [post_one(_actx, tag + " one", 4), post_one(_actx, tag + " two", 1)]
    _ap = _actx.new_page()
    _ap.set_viewport_size({"width": 1280, "height": 1000})
    _ap.add_init_script("""window.__copied = null;
      Object.defineProperty(navigator, 'clipboard', {
        value: { writeText: function (t) { window.__copied = t; return Promise.resolve(); } },
        configurable: true });
      window.__onStage = null;
      var _f = window.fetch;
      window.fetch = function (u) {
        return _f.apply(this, arguments).then(function (r) {
          var m = String(u).match(/\\/api\\/skribls\\/([^\\/?]+)$/);
          if (!m) return r;
          var j = r.json.bind(r);
          r.json = function () { return j().then(function (b) {
            var t = b && (b.skribl || b.payload || b);
            if (t && typeof t === 'object') Object.defineProperty(t, '__from', { value: m[1] });
            return b; }); };
          return r; });
      };
      var _si;
      Object.defineProperty(window, 'SkriblInline', { configurable: true,
        get: function () { return _si; },
        set: function (v) {
          _si = v;
          var a = v && v.attach;
          if (!a || a.__wrapped) return;
          v.attach = function (el, p) {
            var h = a.apply(this, arguments);
            if (el && el.id === 'stageBox') {
              window.__onStage = p && p.__from;
              if (h && h.adopt) { var ad = h.adopt;
                h.adopt = function (q) { window.__onStage = q && q.__from; return ad.apply(this, arguments); }; }
            }
            return h; };
          v.attach.__wrapped = true; } });""")
    browsing.goto(_ap, BASE, "/library")
    _ap.wait_for_timeout(2500)
    _SEEN = """() => {
        const el = document.getElementById('stageBox');
        const p = window.SkriblInline && window.SkriblInline.players().filter(x => x.el === el)[0];
        const st = p ? p.state() : null;
        const act = document.querySelector('#postedList .posted-row.active');
        const busy = document.querySelector('#postedList .posted-row[aria-busy="true"]');
        const ring = (row) => { const t = row && row.querySelector('.posted-thumb');
            if (!t) return null; const a = getComputedStyle(t, '::after');
            return a.content !== 'none' && parseFloat(a.opacity) > 0.9 && parseFloat(a.width) > 0; };
        const rings = [...document.querySelectorAll('#postedList .posted-row')].filter(ring)
            .map(r => r.getAttribute('data-id'));
        return { rings: rings, busyActive: !!(busy && busy.classList.contains('active')), title: document.getElementById('pTitle').textContent.trim(),
                 stage: window.__onStage, playing: !!st && st.state === 'playing',
                 active: act && act.getAttribute('data-id'),
                 busy: busy && busy.getAttribute('data-id'),
                 share: !document.getElementById('btnShare').disabled,
                 foot: document.getElementById('libFoot').textContent,
                 live: (document.getElementById('postedStatus') || {}).textContent || '' }; }"""
    def _share_url(pg):
        pg.evaluate("() => { window.__copied = null; }")
        pg.click("#btnShare")
        pg.wait_for_timeout(500)
        return pg.evaluate("() => window.__copied") or ""
    def _pick(pg, rid):
        pg.evaluate("(id) => document.querySelector('.posted-row[data-id=\"' + id + '\"] .posted-main').click()", rid)
    # A is whatever the page put on the stage; B, the next row down. Earlier
    # sections post and delete in this context, so neither is named up front.
    _id_a = _ap.evaluate("() => (document.querySelector('#postedList .posted-row.active') || {}).getAttribute"
                         " ? document.querySelector('#postedList .posted-row.active').getAttribute('data-id') : null")
    _id_b = _ap.evaluate("""(a) => { const r = [...document.querySelectorAll('#postedList .posted-row')]
        .map(x => x.getAttribute('data-id')).filter(x => x !== a); return r[0] || null; }""", _id_a)
    _a0 = _ap.evaluate(_SEEN)
    if not _a0["playing"]:
        _ap.click("#btnPlay")
        _ap.wait_for_timeout(300)
    _a0 = _ap.evaluate(_SEEN)
    check("the fixture: A is on the stage and playing, its row the active one",
          all(_two) and bool(_id_a) and bool(_id_b) and _a0["playing"] and _a0["share"]
          and _a0["stage"] == _id_a,
          f"{_a0} A={_id_a} B={_id_b} posted={_two}")
    _ap.route(re.compile(r"/api/skribls/" + re.escape(_id_b) + r"$"), _hold_b)
    _pick(_ap, _id_b)
    _ap.wait_for_timeout(700)
    _a1 = _ap.evaluate(_SEEN)
    _u1 = _share_url(_ap)
    check("while B loads, the title, the active row and the drawing are all still A",
          len(_held) == 1 and _a1["title"] == _a0["title"] and _a1["active"] == _id_a
          and _a1["stage"] == _id_a, f"{_a1} (held {len(_held)})")
    check("...Copy link still copies A, the Skribl on screen",
          _u1.endswith("/" + _id_a), repr(_u1))
    check("...and B's row says it is busy", _a1["busy"] == _id_b, str(_a1))
    # SAID TO THE EYE AS WELL (outside audit V320-001): aria-busy alone left a
    # sighted person no sign the tap had registered. B's tile turns a ring;
    # the playing outline stays on A, so B never looks chosen before it is.
    check("...and shows it: a ring on B's tile only, and the playing outline still A's",
          _a1["rings"] == [_id_b] and not _a1["busyActive"], str(_a1))
    _held.pop().abort()
    _ap.wait_for_timeout(700)
    _a2 = _ap.evaluate(_SEEN)
    _u2 = _share_url(_ap)
    check("when B fails, A is untouched: its title, its row, its drawing",
          _a2["title"] == _a0["title"] and _a2["active"] == _id_a
          and _a2["stage"] == _id_a and _a2["busy"] is None and not _a2["rings"], str(_a2))
    check("...Copy link still copies A", _u2.endswith("/" + _id_a), repr(_u2))
    check("...and the failure is said, visibly and to a screen reader",
          "couldn" in _a2["foot"].lower() and "couldn" in _a2["live"].lower(), str(_a2))
    # A LATE ANSWER FOR AN ABANDONED PICK. B asked for and held; A picked
    # again (it lands at once); then B's answer arrives. B must not take over.
    _pick(_ap, _id_b)
    _ap.wait_for_timeout(400)
    _pick(_ap, _id_a)
    _ap.wait_for_timeout(1200)
    _late = _held.pop() if _held else None
    if _late:
        _late.continue_()
    _ap.wait_for_timeout(1200)
    _a3 = _ap.evaluate(_SEEN)
    check("a late answer for an abandoned pick does not take the stage",
          _late is not None and _a3["title"] == _a0["title"] and _a3["active"] == _id_a
          and _a3["stage"] == _id_a and _share_url(_ap).endswith("/" + _id_a),
          f"{_a3} (late request held: {_late is not None})")
    # ...AND B STILL LOADS WHEN IT CAN. Asserting only the refusals passes on
    # a Library that never changes Skribl at all.
    _hold["on"] = False
    _pick(_ap, _id_b)
    _ap.wait_for_timeout(1500)
    _a4 = _ap.evaluate(_SEEN)
    _u4 = _share_url(_ap)
    check("picked again with the network back, B takes the stage: title, row, drawing, link",
          _a4["title"] != _a0["title"] and _a4["active"] == _id_b and _a4["busy"] is None
          and _a4["stage"] == _id_b and _u4.endswith("/" + _id_b), f"{_a4} {_u4!r}")
    _ap.close()
    _actx.close()

    # ---- A CONTROL THAT CANNOT ACT IS NOT OFFERED (PRESEAL-005) ------------
    #
    # Play, Restart, Loop and Copy link were enabled from the first paint,
    # before any payload existed, and did nothing when pressed. Loop was the
    # clearest: it toggled its own pressed state, reporting a change it had
    # not made to a player that was not there.
    print("\nLIBRARY — the transport is dead until a Skribl is on the stage")
    _READ = """() => {
        const ids = ['btnPlay', 'btnRestart', 'btnLoop', 'btnShare'];
        const out = {};
        ids.forEach(function (i) { const b = document.getElementById(i); out[i] = b ? !!b.disabled : null; });
        out.scrub = (document.getElementById('scrub') || {}).getAttribute
                    ? document.getElementById('scrub').getAttribute('aria-disabled') : null;
        out.rows = document.querySelectorAll('#postedList .posted-row').length;
        return out; }"""
    # An EMPTY profile: a fresh context is a fresh browser list, which is the
    # state a first-time visitor lands on.
    _empty = b.new_page(viewport={"width": 1280, "height": 1000})
    browsing.goto(_empty, BASE, "/library")
    _empty.wait_for_timeout(1500)
    _st = _empty.evaluate(_READ)
    _empty.close()
    check("with nothing on the stage the transport is disabled",
          _st["rows"] == 0 and all(_st[k] for k in ("btnPlay", "btnRestart", "btnLoop", "btnShare"))
          and _st["scrub"] == "true", str(_st))
    # THE GROUND RUNS TO THE FOOT OF THE SCREEN (found mocking the Studio,
    # Dec 12). The empty Library is shorter than a phone, and the page's two
    # glows repeated under its content: where it ended, the second copy's
    # purple top met the first one's blue foot, 6.4 levels in light and 7.4
    # in dark, where the ground moves by 0.3 in the same distance anywhere
    # else. Read as painted: the ground in a band just above where the
    # content ends against a band just below, on a touch phone in both
    # themes; and the page itself at least a screen tall.
    from PIL import Image
    import io

    def _band(im, y0, y1):
        px = [im.getpixel((x, y)) for y in range(max(0, y0), min(im.height, y1)) for x in range(8, im.width - 8, 4)]
        return [sum(p[i] for p in px) / len(px) for i in range(3)]

    _ground = {}
    for _scheme in ("light", "dark"):
        _gc = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                            color_scheme=_scheme)
        _gp = _gc.new_page()
        browsing.goto(_gp, BASE, "/library")
        _gp.wait_for_timeout(1500)
        _end, _tall, _screen = _gp.evaluate("() => [Math.round(document.querySelector('.wrap').getBoundingClientRect().bottom),"
                                            " document.documentElement.getBoundingClientRect().height, innerHeight]")
        _im = Image.open(io.BytesIO(_gp.screenshot())).convert("RGB")
        _gc.close()
        _step = max(abs(u - v) for u, v in zip(_band(_im, _end - 12, _end), _band(_im, _end, _end + 12)))
        _ground[_scheme] = {"content ends": _end, "page": _tall, "screen": _screen, "step": round(_step, 2)}
    check("the ground runs to the foot of the screen: on the empty Library, a phone, light and dark, no step where the"
          " content ends (under 2 levels between the bands either side) and the page at least a screen tall",
          all(v["content ends"] < v["screen"] and v["step"] < 2 and v["page"] >= v["screen"] for v in _ground.values()),
          json.dumps(_ground))
    # ...AND COMES ALIVE. Asserting only the disabled half would pass on a
    # transport that is never usable at all.
    _live = ctx.new_page()
    _live.set_viewport_size({"width": 1280, "height": 1000})
    browsing.goto(_live, BASE, "/library")
    _live.wait_for_timeout(2500)
    _st2 = _live.evaluate(_READ)
    _live.close()
    check("...and once a Skribl is loaded it is live",
          _st2["rows"] > 0 and not any(_st2[k] for k in ("btnPlay", "btnRestart", "btnLoop", "btnShare"))
          and _st2["scrub"] == "false", str(_st2))

    # A HOST WITH ACCOUNTS: data-skribl-me set means the listing's author
    # filter, and the browser's list is ignored. The attribute is what the
    # server renders from create_blueprint(current_user_id=...) — pinned on
    # the server side below — and here it is stamped onto the body before the
    # page's script runs, so the branch is driven on the real page.
    host = ctx.new_page()
    host.set_viewport_size({"width": 1280, "height": 1000})
    # The page as the server would render it for that user: the attribute the
    # seam below proves the server emits, swapped into the real response so
    # the page's own script takes the host branch.
    def _as_host(route):
        r = route.fetch()
        route.fulfill(response=r, body=r.text().replace('data-skribl-me=""', 'data-skribl-me="host-user-42"', 1))
    host.route(re.compile(r"/library$"), _as_host)
    listing_reqs = []
    host.on("request", lambda r: listing_reqs.append(r.url) if re.search(r"/api/skribls\?", r.url) else None)
    browsing.goto(host, BASE, "/library")
    host.wait_for_timeout(800)
    h_tiles = host.evaluate("() => [...document.querySelectorAll('#postedList .posted-row')].map(c => c.getAttribute('data-id'))")
    check("with a host identity the page asks the listing for that author",
          any("user_id=host-user-42" in u for u in listing_reqs), str(listing_reqs))
    check("...and the browser's own list is not shown",
          not (set(h_tiles) & set(ids)), f"{h_tiles}")
    # A HOST'S PROFILE IS NOT A BROWSER'S LIST (v304 proofread). Two sentences
    # described lib/posted.js on a page that never reads it: the empty state's
    # "kept in this browser only" and the panel's footer about site data and
    # local saves. Both are gone under a host identity; the empty state itself
    # stays, because this author has nothing yet.
    # (Since L1 the empty card is the one empty state: the paragraph under the
    # list no longer repeats it, for a host's profile or a browser's.)
    hw = host.evaluate("""() => { const vis = el => !!el && !el.hidden && el.getClientRects().length > 0;
        return { card: vis(document.getElementById('stageEmpty')), para: vis(document.getElementById('libEmpty')),
                 foot: vis(document.querySelector('#postedPanel .posted-foot-top')),
                 words: document.body.innerText }; }""")
    check("an empty host profile shows the empty card without the browser-only sentence",
          hw["card"] and not hw["para"] and "in this browser only" not in hw["words"].lower()
          and "kept in this browser" not in hw["words"].lower(), str({k: v for k, v in hw.items() if k != "words"}))
    check("...and the panel's footer about site data and local saves is not shown", not hw["foot"], str(hw))
    host.close()

    # THE HOST'S ROWS SAY ONLY WHAT THE LISTING KNOWS. The listing defers the
    # payload, so a row has no kind (the first cut called every one a
    # "replay" with a pencil on it), and an author's private post is
    # "private", not "link only" -- a private post is not reachable by link.
    # The listing is answered here with the shape GET /api/skribls returns,
    # so the branch is driven without a second host database.
    host2 = ctx.new_page()
    host2.set_viewport_size({"width": 1280, "height": 1000})
    host2.route(re.compile(r"/library$"), _as_host)
    _fake = {"items": [
        {"id": ids[1], "title": "host public", "caption": None, "has_audio": False, "views": 0,
         "user_id": "host-user-42", "visibility": "public", "created_at": "2026-09-20T10:00:00+00:00"},
        {"id": ids[0], "title": "host private", "caption": None, "has_audio": False, "views": 0,
         "user_id": "host-user-42", "visibility": "private", "created_at": "2026-09-20T09:00:00+00:00"}],
        "next_cursor": None}
    host2.route(re.compile(r"/api/skribls\?.*user_id=host-user-42"),
                lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(_fake)))
    browsing.goto(host2, BASE, "/library")
    host2.wait_for_timeout(900)
    hr = host2.evaluate("""(ids) => ids.map(id => { const r = document.querySelector('.posted-row[data-id="' + id + '"]');
        if (!r) return null;
        const g = r.querySelector('.posted-gallery');
        return { sub: r.querySelector('.posted-sub').textContent, badge: !!r.querySelector('.posted-thumb svg'),
                 gallery: g ? g.textContent : null, pressed: g ? g.getAttribute('aria-pressed') : null,
                 del: !!r.querySelector('.posted-delete') }; })""", ids)
    check("a host row does not call itself a replay or wear a kind badge it cannot know",
          all(x and "replay" not in x["sub"] and "page" not in x["sub"] and not x["badge"] for x in hr), str(hr))
    # THE SWITCH SAYS IT, ONCE (v307). These asserted the word in the meta line
    # AND on the button -- which is what the rows carried, and what the owner
    # photographed: "you say LINK ONLY or GALLERY 2 times in each".
    check("the author's private post reads Private on its switch, unpressed",
          hr[0] and hr[0]["gallery"] == "Private" and hr[0]["pressed"] == "false",
          str(hr[0]))
    check("...and the public one reads In gallery, pressed, both with Delete (the host authorises by author)",
          hr[1] and hr[1]["gallery"] == "In gallery" and hr[1]["pressed"] == "true"
          and hr[0]["del"] and hr[1]["del"], str(hr[1]))
    check("...and neither says it twice",
          hr[0] and hr[1]
          and "private" not in hr[0]["sub"] and "link only" not in hr[0]["sub"]
          and "in the gallery" not in hr[1]["sub"],
          f"{hr[0]} / {hr[1]}")
    check("...and no empty state shows over rows", not host2.evaluate("() => { const e = document.getElementById('libEmpty'); return !e.hidden; }"))

    # ---- A LISTING THAT DID NOT ANSWER IS NOT AN EMPTY ONE (V319-003) -----
    #
    # The failure path marked the page loaded and rendered it: Blooby saying
    # "Nothing posted yet", the "Post a Skribl" line, a count of 0, and a
    # small "Couldn't load the listing." -- an outage telling a host's user
    # their Skribls were gone, with nothing to press. Driven with the listing
    # refused, then answered, then refused for the SECOND page only.
    print("\nLIBRARY — a listing that does not answer says so, and asks again")
    _LIST = re.compile(r"/api/skribls\?.*user_id=host-user-42")
    _lmode = {"m": "down"}
    _page2 = dict(_fake, next_cursor="c2")
    def _list_gate(route):
        if _lmode["m"] == "down" or ("cursor=c2" in route.request.url and _lmode["m"] == "page2-down"):
            route.abort()
        else:
            route.fulfill(status=200, content_type="application/json", body=json.dumps(_page2))
    _LF = """() => {
        const vis = id => { const e = document.getElementById(id); if (!e || e.hidden) return false;
            const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
            const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            return !!at && e.contains(at); };
        const st = document.getElementById('postedStatus');
        const more = document.querySelector('#moreWrap button');
        return { error: vis('stageError'), empty: vis('stageEmpty'), how: vis('libEmpty'),
                 count: document.getElementById('statCount').textContent.trim(),
                 rows: document.querySelectorAll('#postedList .posted-row').length,
                 live: st ? st.textContent : '', liveBox: st ? [st.offsetWidth, st.offsetHeight] : null,
                 more: more ? more.textContent : null,
                 says: (document.querySelector('#stageError') || {}).textContent || '',
                 retry: !!document.getElementById('libRetry') && document.getElementById('libRetry').textContent.trim() }; }"""
    hf = ctx.new_page()
    hf.set_viewport_size({"width": 1280, "height": 1000})
    hf.route(re.compile(r"/library$"), _as_host)
    hf.route(_LIST, _list_gate)
    browsing.goto(hf, BASE, "/library")
    hf.wait_for_timeout(900)
    _f0 = hf.evaluate(_LF)
    check("refused: the card says it could not load, painted, with Try again -- not the empty card",
          _f0["error"] and not _f0["empty"] and _f0["retry"] == "Try again", str(_f0))
    # IT SAYS WHAT IT KNOWS (outside audit V320-002). The same catch takes a
    # dropped connection, a 500 and a body that is not JSON; "the connection
    # dropped" was a diagnosis the page could not make.
    check("...and names no cause it cannot know: no connection, network, offline or server",
          not any(w in _f0["says"].lower() for w in ("connection", "network", "offline", "server"))
          and "still there" in _f0["says"], " ".join(_f0["says"].split()))
    check("...the count says nothing rather than 0, and no \"Post a Skribl\" line",
          _f0["count"] == "\u2014" and not _f0["how"], str(_f0))
    check("...and the live region says it -- to a screen reader, not as text on the page",
          "couldn" in _f0["live"].lower() and _f0["liveBox"] is not None
          and max(_f0["liveBox"]) <= 1, str(_f0))
    _lmode["m"] = "up"
    _has_retry = bool(hf.query_selector("#libRetry:not([hidden])")) and _f0["error"]
    if _has_retry:                      # absent is a failure to report, not a hang
        hf.click("#libRetry")
        hf.wait_for_timeout(1200)
    _f1 = hf.evaluate(_LF)
    _f1["pressed"] = _has_retry
    check("Try again with the listing back: the rows, the count, and no error card",
          _f1["pressed"] and _f1["rows"] == 2 and _f1["count"] == "2" and not _f1["error"] and not _f1["empty"], str(_f1))
    hf.close()
    hf = ctx.new_page()
    hf.set_viewport_size({"width": 1280, "height": 1000})
    hf.route(re.compile(r"/library$"), _as_host)
    _lmode["m"] = "page2-down"
    hf.route(_LIST, _list_gate)
    browsing.goto(hf, BASE, "/library")
    hf.wait_for_timeout(900)
    hf.click("#moreWrap button")
    hf.wait_for_timeout(900)
    _f2 = hf.evaluate(_LF)
    check("a LATER page refused: the rows already shown stay, and Load more becomes try again",
          _f2["rows"] == 2 and not _f2["error"] and _f2["more"] and "try again" in _f2["more"].lower(),
          str(_f2))
    hf.close()
    host2.close()
    ctx.close()

    # THE SERVER SIDE OF THE SEAM: the attribute comes from the blueprint's
    # current_user_id, and is empty when there is none.
    from flask import Flask
    import skribl
    for _uid, _want in ((lambda: "u-1", 'data-skribl-me="u-1"'), (None, 'data-skribl-me=""')):
        _a = Flask(__name__)
        _a.config["SECRET_KEY"] = "harness-library"
        _bp = skribl.create_blueprint(session=False, current_user_id=_uid, csrf=False)
        _a.register_blueprint(_bp)
        _html = _a.test_client().get("/library").get_data(as_text=True)
        check(f"/library renders {_want} for current_user_id={'set' if _uid else 'none'}",
              _want in _html)

    # ---- the source gates --------------------------------------------------
    src = (ROOT / "skribl" / "static" / "library.js").read_text(encoding="utf-8")
    check("library.js contains no replay loop of its own",
          "requestAnimationFrame" not in src,
          "the stage is inlineplayer.js; a second rAF loop here would be a "
          "third implementation of playback")
    check("it drives the shared player through the exposed handle",
          "SkriblInline.attach" in src and ".seek(" in src and ".setLoop(" in src)
    # KEYSET, not offset. list_skribls() is explicit about why: OFFSET makes the
    # database walk and discard every skipped row, and a post created mid-scroll
    # shifts every later page.
    # A PARAMETER, not the word. Both of these gates were substring searches
    # first and both passed on their own prose — this file's header names the
    # motifs it replaced, and the paging comment explains why OFFSET is wrong.
    # That is the failure a v273 gate already made once (it searched for
    # "Pillow" and matched a comment mentioning it), so: match the syntax.
    check("paging uses the cursor the server hands back, never an offset",
          "next_cursor" in src and "cursor=" in src and "offset=" not in src)
    # And the DOCS, which described this page as demo tiles for as long as it
    # was one. A page that stops lying while its documentation keeps saying the
    # old thing has moved the lie, not removed it.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    integration = (ROOT / "docs" / "INTEGRATION.md").read_text(encoding="utf-8")
    stale = [n for n, t in (("README.md", readme), ("docs/INTEGRATION.md", integration))
             if "demo tiles" in t or "demo drawings" in t
             or "self-contained demo" in t.lower()]
    check("no document still calls /library a page of demo tiles",
          not stale, ", ".join(stale))

    print("\nBRAND — the mark is drawn in the accent on every page that carries it")
    # From a phone: on /library the skribl mark top-left was
    # BLACK on the dark ground. The mark is one partial stroked with a
    # gradient whose two stops carry .brand-grad-a / .brand-grad-b, and those
    # classes are coloured only in styles.css. The library inlines its own
    # stylesheet (host-independent, CSP-safe) and never carried the two rules,
    # so the stops fell to the SVG default. Keyed by ROUTE: one partial is not
    # one paint. The reference is what `color: var(--accent)` computes to on
    # the same page, read from a probe element, so a page that lacks the token
    # fails the same way a page that lacks the rule does.
    GRAD = """() => { const a = document.querySelector('.brand-grad-a'), b2 = document.querySelector('.brand-grad-b');
      if (!a || !b2) return null;
      const probe = document.createElement('i'); probe.style.color = 'var(--accent)'; document.body.appendChild(probe);
      const probe2 = document.createElement('i'); probe2.style.color = 'var(--accent-2)'; document.body.appendChild(probe2);
      const out = { a: getComputedStyle(a).stopColor, b: getComputedStyle(b2).stopColor,
                    accent: getComputedStyle(probe).color, accent2: getComputedStyle(probe2).color };
      probe.remove(); probe2.remove(); return out; }"""
    # (In the editors it is where they draw for something else: on their own pages the pill has its place, Dec 28.)
    for _route in ("/skribl-pad?compose=1", "/flip?compose=1", f"/s/{ids[0]}", "/library"):
        _bp = b.new_page(viewport={"width": 390, "height": 844})
        browsing.goto(_bp, BASE, _route)
        _bp.wait_for_timeout(500)
        _g = _bp.evaluate(GRAD)
        check(f"{_route}: the brand mark is on the page", bool(_g),
              "both gradient stops found" if _g else "no .brand-grad-a/.brand-grad-b stops found")
        if _g:
            check(f"{_route}: its gradient runs accent to accent-2, not the SVG default black",
                  _g["a"] == _g["accent"] and _g["b"] == _g["accent2"] and _g["a"] != "rgb(0, 0, 0)",
                  f"stops {_g['a']} -> {_g['b']}; accent {_g['accent']} -> {_g['accent2']}")
        _bp.close()

    b.close()

# ---------------------------------------------------------------------------
# THE ASSET LIST THIS PAGE COPIED BY HAND, and the defect that rode on it.
#
# skribl_library.html does NOT use the skribl_inline_assets() macro -- it lists
# the in-post player's scripts itself. So when lib/photofit.js joined that
# macro, this page silently did not get it, inlineplayer.js took its fallback
# branch, and the profile stage painted a centred COVER over a photo the editor
# and /s/<id> both fitted. Measured before the fix: the stage's canvas showed
# the photo's own left and right edges at 2% and 98% of its width, meaning the
# sides had been cropped away; after, those columns are the background.
#
# READ FROM THE SCRIPT TAGS, NOT FROM PROSE. A substring search for
# "photofit.js" in the template would pass on the COMMENT explaining why it is
# there -- the absence-check trap this repository has hit three times. The
# regex matches the asset call itself, and both halves of the pair are counted
# per template so a page cannot satisfy this by mentioning one of them.
print("\nASSETS — a page that runs the in-post player has what it needs")
_TPL = ROOT / "skribl" / "templates" / "skribl"
_call = lambda name: re.compile(
    r"skribl_asset\(\s*['\"]" + re.escape(name) + r"['\"]\s*\)")
# A PARTIAL has what it needs through the pages that include it. How it
# works (_skribl_help.html) fetches the player when the panel opens; its
# script tags are the editors', so the pair is asked of EVERY page that
# includes it -- one includer losing a module still fails here, named. Its
# pages are a file of their own since Dec 26 (skribl/helppages.py), laid in the
# drawer a page holds: whoever holds that drawer (_skribl_help_frame.html) is
# whose tags it leans on.
_srcs = {t.name: t.read_text(encoding="utf-8") for t in sorted(_TPL.glob("*.html"))}
# Includes are read with {# comments #} stripped: the help partial's own header
# SHOWS the include line it is used with, and read as prose it would count as
# its own includer (the absence-check trap again).
_code = {n: re.sub(r"\{#.*?#\}", "", s, flags=re.S) for n, s in _srcs.items()}
_includers = lambda name: [n for n, s in _code.items() if n != name and
                           re.search(r"\{%-?\s*include\s+['\"]skribl/" + re.escape(name) + r"['\"]", s)]


def _has(name, asset):
    if _call(asset).search(_srcs[name]):
        return True
    inc = _includers("_skribl_help_frame.html" if name == "_skribl_help.html" else name)
    return bool(inc) and all(_call(asset).search(_srcs[i]) for i in inc)


_needs, _missing = [], []
for _n, _src in _srcs.items():
    if _call("inlineplayer.js").search(_src):
        _needs.append(_n)
        if not _has(_n, "lib/photofit.js"):
            _missing.append(_n)
check("every template that loads inlineplayer.js also loads lib/photofit.js",
      _needs and not _missing,
      f"loads the player: {_needs}; missing the geometry: {_missing or 'none'} "
      f"— without it the player falls back to a centred cover and crops a "
      f"photo its author fitted")

# AND THE SAME DRIFT, A SECOND TIME, FOR SOUND (v315, owner's iPhone). The
# macro loads lib/audiosession.js; this page's hand-kept list did not, so the
# player's unmute tap found no SkriblAudioSession to claim and a posted
# Skribl's music stayed muted by the ringer switch -- in the Library only,
# while Pad, Flip, the Gallery and /s/<id> were heard. Same mechanism as
# photofit: the player null-guards the module, so its absence is silent.
_no_session = [t for t in _needs if not _has(t, "lib/audiosession.js")]
check("every template that loads inlineplayer.js also loads lib/audiosession.js",
      _needs and not _no_session,
      f"loads the player: {_needs}; missing the iOS session: {_no_session or 'none'} "
      f"— without it the unmute tap claims nothing and a phone set to silent "
      f"plays the post without its music")

# ---------------------------------------------------------------------------
# THE STAGE'S FULL SCREEN IS THE COMPONENT'S OWN, NOT A COPY OF ITS RATIO.
#
# skribl_library.html used to size the fullscreened player with
# `width: min(100vw, calc(100vh * 16 / 9))` -- a copy of .skribl-inline's own
# `aspect-ratio` in inlineplayer.css -- and these rows held the two numbers
# together. The drawing then stood in a 16:9 frame at a fraction of the screen
# (302 wide on the owner's 402 phone) while the Gallery's filled it. The page
# now puts the player in the component's own full-screen state, as gallery.js
# does, and the copy is gone: what the box measures in full screen is
# verify_fullfade's, on a phone and a desk.
#
# READ FROM THE DECLARATIONS, never from the prose around them: the copy's
# calc(), and the call that hands the box to the component.
print("\nFULL SCREEN — the stage's box is the component's own, not a copy of its ratio")
_lib = (ROOT / "skribl" / "templates" / "skribl"
        / "skribl_library.html").read_text(encoding="utf-8")
_libjs = (ROOT / "skribl" / "static" / "library.js").read_text(encoding="utf-8")
_stage = re.search(r"calc\(\s*100vh\s*\*\s*(\d+)\s*/\s*(\d+)\s*\)", _lib)
check("the page keeps no copy of the player box's ratio for its full screen",
      not _stage, f"found calc(100vh * {_stage.group(1)} / {_stage.group(2)}) — a copy "
      f"nothing keeps in step, and a frame narrower than the screen" if _stage else "")
_handed = bool(re.search(r"stageBox\.classList\.toggle\(\s*'is-immersive'", _libjs))
check("...the component's own full-screen state sizes it instead (library.js hands the box over)",
      _handed, "" if _handed else "library.js no longer puts is-immersive on the stage's "
      "player — without it the box keeps its page size inside a full-screen stage")


# ---------------------------------------------------------------------------
print("\nLIBRARY — the stage says SILENT only when it KNOWS the Skribl is silent")
# THE BUG (from /library): a Skribl WITH music was labelled SILENT.
# `lib/posted.js` stored no audio flag at all, so every browser-kept row read
# `has_audio` as undefined, and `library.js` rendered `e.has_audio ? 'with
# sound' : 'silent'` — which turns "nobody said" into a claim of silence.
#
# THREE STATES, and this drives all three, because a two-state assertion is
# what shipped the defect. The value now comes from the SERVER's own reading of
# the payload (the create response's hasAudio, the same field feed_dict
# reports), so a row and a listing cannot disagree about one post.
# THE VALUE COMES FROM THE SERVER, AND A MUTATION SAID SO. The rows below seed
# the store directly, which pins the client's three states and pins NOTHING
# about where the truth comes from: deleting `body["hasAudio"]` from the create
# response left every one of them green. So the response is asserted on its own
# terms, through a real post, one with audio bytes and one without.
_WAV = ("data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAA"
        "ZGF0YQAAAAA=")


def _post_sound(title, music):
    _frame = {"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0, "start": True},
                          {"x": 200, "y": 150, "color": "#fff", "size": 6, "t": 120}],
              "strokeGroups": [2], "background": {"color": "#101418"}}
    if music:
        _frame["music"] = {"data": _WAV, "name": "a.wav"}
    _body = {"title": title, "version": 2, "schemaVersion": 2, "playbackMode": "replay",
             "canvasSize": {"cssWidth": 800, "cssHeight": 600}, "frames": [_frame]}
    _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_rq, timeout=20) as _r:
        return json.loads(_r.read().decode())


_withsnd = _post_sound("sound: yes", True)
_nosnd = _post_sound("sound: no", False)
check("the create response says a post WITH audio bytes has sound",
      _withsnd.get("hasAudio") is True,
      f"hasAudio={_withsnd.get('hasAudio')!r} — the client has no other way to "
      f"know, and guessing is what put SILENT on a Skribl with music")
check("...and says a post WITHOUT them does not",
      _nosnd.get("hasAudio") is False,
      f"hasAudio={_nosnd.get('hasAudio')!r} — a response that always says True "
      f"would pass the row above and be just as wrong")

with sync_playwright() as _sp3:
    _b3 = _sp3.chromium.launch()
    _c3 = _b3.new_context()
    _p3 = _c3.new_page()
    _p3.set_viewport_size({"width": 1280, "height": 1000})
    browsing.goto(_p3, BASE, "/library")
    _p3.evaluate("""() => { localStorage.setItem('skribl_posted_v1', '[]');
        window.SkriblPosted.add({ id: 'sndYes', url: '/s/sndYes', title: 'Has music',
          kind: 'pad', pages: 1, tok: 'k', visibility: 'public', has_audio: true });
        window.SkriblPosted.add({ id: 'sndNo', url: '/s/sndNo', title: 'No music',
          kind: 'pad', pages: 1, tok: 'k', visibility: 'unlisted', has_audio: false });
        window.SkriblPosted.add({ id: 'sndUnk', url: '/s/sndUnk', title: 'Never said',
          kind: 'pad', pages: 1, tok: 'k', visibility: 'unlisted' }); }""")
    _p3.reload(wait_until="load")
    _p3.wait_for_timeout(1500)
    # THE STORE KEEPS THE THIRD STATE. `!!entry.has_audio` at either end
    # collapses "no" and "nobody said" into one false, which is the defect.
    _kept = _p3.evaluate("() => { const m = {}; "
                         "window.SkriblPosted.list().forEach(e => { m[e.id] = e.has_audio; }); "
                         "return m; }")
    check("the store keeps sound as three states, not two",
          _kept.get("sndYes") is True and _kept.get("sndNo") is False
          and _kept.get("sndUnk") is None,
          f"stored {_kept} — null is 'nobody said' and must not become false")
    for _id, _title, _want in (("sndYes", "Has music", "with sound"),
                               ("sndNo", "No music", "silent"),
                               ("sndUnk", "Never said", "")):
        _p3.evaluate("""(t) => [...document.querySelectorAll('.posted-title')]
            .find(e => e.textContent === t).closest('.posted-main').click()""", _title)
        _p3.wait_for_timeout(700)
        _said = _p3.evaluate("() => (document.getElementById('pKind') || {}).textContent")
        check(f"the stage says {_want or '(nothing)'!r} for a Skribl whose sound is "
              + {"with sound": "known to be there", "silent": "known to be absent"}
                .get(_want, "UNKNOWN"),
              (_said or "").strip() == _want,
              f"said {(_said or '').strip()!r}, wanted {_want!r}")
    # AND THE BADGE FOLLOWS THE SAME RULE. A note on a row whose sound is
    # unknown would be the same lie in a different corner.
    _badges = _p3.evaluate("""() => { const m = {};
        document.querySelectorAll('.posted-row').forEach(r => {
          m[r.getAttribute('data-id')] = !!r.querySelector('.posted-sound'); });
        return m; }""")
    check("the sound badge is drawn on the known-yes row and on neither other",
          _badges.get("sndYes") is True and _badges.get("sndNo") is False
          and _badges.get("sndUnk") is False,
          f"badges {_badges}")
    # AND IT HANGS OFF THE CORNER, WHICH IS READ BY PAINTING AND NOT BY
    # ARITHMETIC. A rect says where the box WOULD be and says nothing
    # about the ancestor clipping it -- which is exactly the defect, since
    # the badge's rect was already outside the thumb while `overflow:
    # hidden` on `.posted-thumb` cut it off. So the assertion probes a
    # point OUTSIDE the thumb and inside the badge's circle and asks the
    # document what is painted there.
    _over = _p3.evaluate("""() => {
        const r = document.querySelector('.posted-row[data-id="sndYes"]');
        const th = r.querySelector('.posted-thumb');
        const snd = r.querySelector('.posted-thumb svg.posted-sound');
        if (!th || !snd) return { missing: true };
        const tr = th.getBoundingClientRect(), sr = snd.getBoundingClientRect();
        const el = document.elementFromPoint(tr.right + 3, tr.top - 3);
        return { w: Math.round(sr.width),
                 outRight: Math.round(sr.right - tr.right),
                 outTop: Math.round(tr.top - sr.top),
                 hit: !!(el && (el === snd || (el.closest && el.closest('svg.posted-sound')))),
                 hitWas: el ? (el.tagName + '.' + (el.getAttribute('class') || '')) : null }; }""")
    # AND IT IS THE PRODUCT'S OWN COLOUR. `#7ee2a8` was the only green
    # anywhere in this tree, so the one badge left on the poster read as a
    # status light -- something reporting health -- rather than as a property
    # of the Skribl ("leave speaker, but make it a different color
    # (purple maybe?)"). Compared against the RESOLVED accent rather than a
    # literal, so the row survives the palette moving and still fails a
    # hard-coded colour that merely happens to match it today.
    _sndc = _p3.evaluate("""() => {
        const s = document.querySelector(".posted-thumb svg.posted-sound");
        if (!s) return { missing: true };
        const probe = document.createElement("span");
        probe.style.color = "var(--accent)";
        document.body.appendChild(probe);
        const want = getComputedStyle(probe).color;
        probe.remove();
        return { got: getComputedStyle(s).color, want: want }; }""")
    check("...and is drawn in the accent, not in the one green",
          not _sndc.get("missing") and _sndc["got"] == _sndc["want"],
          f"{_sndc} \u2014 a green pip beside a drawing is a status light, and "
          f"having sound is not a state of health")

    check("the sound badge is bigger than the kind badge it used to match",
          not _over.get("missing") and _over["w"] >= 20,
          f"{_over} \u2014 wanted 20px or more; it was 18, the kind badge's size")
    check("...and it hangs off the thumb's corner, and is PAINTED there",
          not _over.get("missing") and _over["outRight"] > 0 and _over["outTop"] > 0
          and _over["hit"] is True,
          f"{_over} \u2014 a rect outside the thumb with nothing painted in it "
          f"is a badge an ancestor is still clipping")
    _p3.close()
    _b3.close()


# ---------------------------------------------------------------------------
print("\nLIBRARY — deleting a local save is reversible, and the page says what its controls cost")
# THE GAP : "is there a way to put the row back after you've taken it
# down? how would you ever see it again?" There was not.
#
# IT WAS ASKED ABOUT THE POSTED ROW'S x, which v311 removed outright — the
# owner's answer to four releases of making that control safe. The shelf it
# produced did not go with it, because the removal it now covers is the worse
# one: a LOCAL save exists nowhere but this browser, so its x destroys the only
# copy of a drawing and no server can be asked again. Same shelf, same twelve
# seconds, driven here through the control that still exists.
#
# THE INDEX IS THE ASSERTION, not just the presence. `add()` unshifts and
# stamps a fresh timestamp, so undoing with it would move the row to the top of
# the list and relabel a drawing from last week as saved just now. This removes
# the MIDDLE of three and requires the middle back, with its own date.
with sync_playwright() as _sp4:
    _b4 = _sp4.chromium.launch()
    _p4 = _b4.new_context().new_page()
    _p4.set_viewport_size({"width": 1280, "height": 1000})
    browsing.goto(_p4, BASE, "/library")
    _p4.evaluate("""() => { localStorage.setItem('skribl_posted_v1', '[]');
        for (const id of ['u1', 'u2', 'u3']) localStorage.setItem('skribl_post_' + id, '{"frames":[]}');
        window.SkriblPosted.add({ id: 'u3', url: '/p#skribl=u3', title: 'Third', kind: 'pad', pages: 1, local: true });
        window.SkriblPosted.add({ id: 'u2', url: '/p#skribl=u2', title: 'Second', kind: 'flip', pages: 4, local: true });
        window.SkriblPosted.add({ id: 'u1', url: '/p#skribl=u1', title: 'First', kind: 'pad', pages: 1, local: true }); }""")
    _p4.reload(wait_until="load")
    _p4.wait_for_timeout(1200)
    _ids = lambda: _p4.evaluate("() => window.SkriblPosted.list().map(e => e.id).join(',')")
    check("three rows, u2 in the middle (fixture)", _ids() == "u1,u2,u3", _ids())
    _was = _p4.evaluate("() => (window.SkriblPosted.list().find(e => e.id === 'u2') || {}).at")
    # Armed, so two taps -- the warning stays, because arming stops the tap you
    # did not mean and undo returns the one you meant and regretted.
    _p4.evaluate("""() => { const b = [...document.querySelectorAll('.posted-row')]
        .find(r => r.getAttribute('data-id') === 'u2').querySelector('.posted-del');
        b.click(); b.click(); }""")
    _p4.wait_for_timeout(400)
    check("the x removes the row", _ids() == "u1,u3", _ids())
    _shelf = _p4.evaluate("""() => { const u = document.getElementById('postedUndo');
        return { shown: !!u && !u.hidden,
                 msg: (document.getElementById('postedUndoMsg') || {}).textContent || '' }; }""")
    check("...and an undo shelf appears saying what happened",
          _shelf["shown"] and "Deleted" in _shelf["msg"],
          f"{_shelf} — an undo nobody can see is a shortcut for people who "
          f"already know it is there")
    _p4.click("#postedUndoBtn")
    _p4.wait_for_timeout(400)
    check("Undo puts it back WHERE IT WAS, not at the top",
          _ids() == "u1,u2,u3",
          f"{_ids()} — add() would have made this u2,u1,u3")
    check("...with the date it was carrying, not a fresh one",
          _p4.evaluate("() => (window.SkriblPosted.list().find(e => e.id === 'u2') || {}).at") == _was,
          "add() restamps; a row put back as 'just now' is a row that lies "
          "about when the drawing was made")
    check("...and the shelf goes away",
          _p4.evaluate("() => document.getElementById('postedUndo').hidden"),
          "a shelf offering to undo something already undone")
    # THE BLOB SURVIVES THE WINDOW. A local save's bytes live under
    # 'skribl_post_<id>'; dropping them at removal time would make undo restore
    # a row whose link opens nothing.
    _p4.evaluate("""() => { localStorage.setItem('skribl_posted_v1', '[]');
        localStorage.setItem('skribl_post_loc1', '{"frames":[]}');
        window.SkriblPosted.add({ id: 'loc1', url: '/x#skribl=loc1', title: 'On this device',
                                  kind: 'pad', pages: 1, local: true }); }""")
    _p4.reload(wait_until="load")
    _p4.wait_for_timeout(1000)
    _p4.evaluate("""() => { const b = document.querySelector('.posted-row .posted-del');
        b.click(); b.click(); }""")
    _p4.wait_for_timeout(400)
    check("a local save's BYTES are kept while its undo is offered",
          _p4.evaluate("() => localStorage.getItem('skribl_post_loc1') !== null"),
          "undo would restore a row whose link opens nothing")
    _p4.click("#postedUndoBtn")
    _p4.wait_for_timeout(400)
    check("...and undo brings back the row and the bytes together",
          _p4.evaluate("() => window.SkriblPosted.list().length") == 1
          and _p4.evaluate("() => localStorage.getItem('skribl_post_loc1') !== null"),
          "the entry is back but the payload is gone")

    # CALIBRATED PER COMPONENT, six of them across this suite, verify_posted
    # and verify_layout, each reverted on its own against a tree that was green
    # before and after. Every one went red on the rows named and on no others,
    # which is what says no row here is carried by another component's fix:
    #
    #   the row's x put back          posted  1 red: "offers no x to forget it"
    #                                 layout  3 red: the no-x row at 360/390/430
    #   the globe/link pair put back  posted  1 red: "no two actions draw the
    #                                         same glyph" (4 buttons, 3 unique
    #                                         on the link-only row) -- and its
    #                                         companion "a DIFFERENT glyph in
    #                                         each state" stayed GREEN, because
    #                                         globe and link ARE different
    #                                         pictures. Two rows about one
    #                                         subject, measuring two things.
    #   the long custody note back    posted  1 red: 50 words against the 24
    #                                         the row allows
    #   the eviction rule deleted     posted  1 red: only the How it works row;
    #     from How it works                   both footer rows stayed green, so
    #                                         each reads the surface it names
    #   fitShots made a no-op         library 2 red: the two crop rows, at
    #                                         slackX -48.5 -- the drawing 48.5px
    #                                         narrower than an 84px box, which
    #                                         is the 24px of plate a side the
    #                                         owner was looking at
    #   onRender back before paint()  library 3 red: those two AND "the mark
    #                                         survives a re-render", the row
    #                                         fitShots alone leaves green. That
    #                                         row is why the hook ordering is
    #                                         pinned on its own account rather
    #                                         than as a side effect of the crop.
    #
    # THE ROW'S PICTURE IS THE DRAWING, NOT THE CARD (v311). The poster is the
    # 1200x630 share card; the stylesheet framed it at 128% and pulled it up so
    # the wordmark band fell outside the box, which hides the branding and
    # shows whatever the card had in the middle. On an 84x63 tile that made a
    # 16:9 Skribl a stamp between two slabs of plate — the state the owner was
    # looking at when they asked whether the page looked right.
    #
    # ASSERTED AS A COVERING, which is what "cropped to the drawing" MEANS and
    # is a question geometry can answer honestly: map the drawing's rectangle
    # (lib/sharecard.js drawingRect, in card pixels) through wherever the image
    # actually landed, and require it to reach every edge of the thumb. A
    # letterboxed tile fails on the axis the bands are on. And require it not
    # to overshoot on BOTH axes: a cover is the smallest scale that reaches,
    # so one axis has to land flush, and a check that only asked "does it
    # reach" would pass on an image blown up to any size at all.
    #
    # THE FIXTURE IS 9:16 AND THAT IS THE WHOLE CALIBRATION. The band crop
    # scales the card so its 492px drawing BAND fills the thumb's height and
    # centres it, which for a drawing at least as wide as the thumb (4:3 and
    # 16:9, two of the four presets) lands on exactly the same pixels the new
    # crop does -- both rows below pass on the OLD code with either of those.
    # The two that do not are `square` and `tall`: a 9:16 Skribl came out 35px
    # wide in an 84px box with 24px of plate down each side. Written against a
    # 16:9 fixture first, all four rows here went green on the band crop, which
    # is the vacuous pass WORKING-AGREEMENTS.md says to go looking for before believing an
    # instrument.
    _p4.evaluate("""() => { localStorage.setItem('skribl_posted_v1', '[]');
        window.SkriblPosted.add({ id: 'wide1', url: '/s/wide1', title: 'Tall', kind: 'pad', pages: 1 });
        window.SkriblPosted.add({ id: 'noshape', url: '/s/noshape', title: 'Unknown shape', kind: 'pad', pages: 1 });
        window.SkriblPosted.update('wide1', { canvas_w: 531, canvas_h: 944 }); }""")
    _p4.reload(wait_until="load")
    _p4.wait_for_timeout(1400)
    _crop = _p4.evaluate("""() => {
        const CARD_W = 1200, CARD_H = 630, AREA_W = 1092, AREA_H = 492, FOOT = 84;
        const out = {};
        for (const id of ['wide1', 'noshape']) {
          const r = document.querySelector('.posted-row[data-id="' + id + '"]');
          const shot = r && r.querySelector('.posted-shot');
          const img = r && r.querySelector('.posted-poster');
          if (!shot || !img) { out[id] = null; continue; }
          const sb = shot.getBoundingClientRect(), ib = img.getBoundingClientRect();
          const w = +shot.getAttribute('data-skribl-w'), h = +shot.getAttribute('data-skribl-h');
          const e = { shaped: !!(w > 0 && h > 0), inline: img.style.width !== '',
                      boxW: Math.round(sb.width), boxH: Math.round(sb.height) };
          if (e.shaped) {
            const sc = Math.min(AREA_W / w, AREA_H / h);
            const dw = Math.round(w * sc), dh = Math.round(h * sc);
            const dx = Math.round((CARD_W - dw) / 2), dy = Math.round((CARD_H - FOOT - dh) / 2);
            const L = ib.left + ib.width * dx / CARD_W, R = ib.left + ib.width * (dx + dw) / CARD_W;
            const T = ib.top + ib.height * dy / CARD_H,  B = ib.top + ib.height * (dy + dh) / CARD_H;
            e.coversX = L <= sb.left + 0.5 && R >= sb.right - 0.5;
            e.coversY = T <= sb.top + 0.5 && B >= sb.bottom - 0.5;
            e.slackX = +(R - L - sb.width).toFixed(1);
            e.slackY = +(B - T - sb.height).toFixed(1);
          }
          out[id] = e; }
        return out; }""")
    _wide, _none = _crop.get("wide1"), _crop.get("noshape")
    check("a row that knows its drawing's shape says so on the picture's wrapper",
          bool(_wide) and _wide["shaped"] and _wide["inline"],
          f"{_crop} — without data-skribl-w/h on .posted-shot, library.js has "
          f"nothing to crop with and the band crop stands")
    check("...and the drawing covers the thumbnail on both axes",
          bool(_wide) and _wide.get("coversX") and _wide.get("coversY"),
          f"{_wide} — a False here is the letterbox: the drawing does not "
          f"reach one pair of edges, so what does is plate")
    check("...at the smallest scale that reaches, so one axis lands flush",
          bool(_wide) and min(abs(_wide.get("slackX", 99)),
                              abs(_wide.get("slackY", 99))) < 1.5,
          f"slack {_wide} — both axes overshooting means the picture was "
          f"simply enlarged, not fitted")
    check("...and a row whose shape nothing has said keeps the band crop",
          bool(_none) and not _none["shaped"] and not _none["inline"],
          f"{_none} — fitShots must leave an unshaped row's picture alone "
          f"rather than crop it to a guess")

    # THE PLAYING ROW STAYS MARKED WHILE THE LIST IS RE-DRAWN, which it did not
    # until v311. postedui's onRender hook ran BEFORE the list was painted, so
    # /library's `active` toggle walked the PREVIOUS render's rows and was
    # overwritten by the innerHTML a few lines later. Pick a Skribl, type in
    # the search box, and the highlight came off a Skribl that was still on the
    # stage — the page saying nothing is selected while something plainly is.
    #
    # DRIVEN THROUGH THE SEARCH BOX rather than by calling render(): the point
    # is a re-render somebody causes without touching the list, and a hook
    # ordering is exactly the kind of defect a direct call can step around.
    #
    # REAL POSTS since v320: a row is marked when its Skribl is ON THE STAGE
    # (V319-001), and ids the server has never heard of never get there.
    def _realpost(title):
        _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps({
            "title": title, "visibility": "unlisted",
            "frames": [{"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0},
                                    {"x": 200, "y": 150, "color": "#fff", "size": 6, "t": 99}],
                        "strokeGroups": [2]}]}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(_rq, timeout=20) as _r:
            return json.loads(_r.read().decode())["id"]
    _actB, _actA = _realpost("Beta"), _realpost("Alpha")
    _p4.evaluate("""([b, a]) => { localStorage.setItem('skribl_posted_v1', '[]');
        window.SkriblPosted.add({ id: b, url: '/s/' + b, title: 'Beta', kind: 'pad', pages: 1 });
        window.SkriblPosted.add({ id: a, url: '/s/' + a, title: 'Alpha', kind: 'pad', pages: 1 }); }""",
                 [_actB, _actA])
    _p4.reload(wait_until="load")
    _p4.wait_for_timeout(1400)
    _p4.click(f'.posted-row[data-id="{_actB}"] .posted-main')
    _p4.wait_for_timeout(1200)
    _act = lambda: _p4.evaluate(
        "(id) => { const r = document.querySelector('.posted-row[data-id=\"' + id + '\"]');"
        "  return r ? r.classList.contains('active') : null; }", _actB)
    check("picking a Skribl marks its row",
          _act() is True,
          "nothing to lose if it was never marked — this row is the fixture "
          "for the one below")
    _p4.fill("#postedSearch", "Bet")
    _p4.wait_for_timeout(600)
    check("...and the mark survives a re-render the search box caused",
          _act() is True,
          "the row is still on screen and still on the stage, and the page "
          "has stopped saying so: onRender ran before the list was painted")
    _p4.fill("#postedSearch", "")
    _p4.wait_for_timeout(400)

    # TOOLTIPS, which this page had none of . Asserted on data-tip
    # rather than on `title`, because the module REMOVES the title -- so a page
    # that loaded the sheet and not the module would still have titles and
    # would fail this, which is the point.
    _tips = _p4.evaluate("""() => ({
        started: !!window.SkriblTooltip,
        chips: [...document.querySelectorAll('.chip')].every(b => !!b.getAttribute('data-tip')),
        foot: ['postedRecover', 'postedClear']
                .every(id => !!(document.getElementById(id) || {}).getAttribute
                             && !!document.getElementById(id).getAttribute('data-tip')),
        leftovers: document.querySelectorAll('.chip[title], #postedRecover[title], #postedClear[title]').length })""")
    check("the profile draws tooltips: every filter chip and both foot buttons carry one",
          _tips["started"] and _tips["chips"] and _tips["foot"], str(_tips))
    check("...and the native title is gone, so the browser's own does not stack under it",
          _tips["leftovers"] == 0,
          f"{_tips['leftovers']} controls still carry a title attribute")
    _foot = _p4.evaluate(FOOT_WORDS)
    check("the line under the list, with posts: 'Use a delete key' and 'Clear list' at 12px",
          sorted(w[0] for w in _foot) == ["Clear list", "Use a delete key"] and all(w[1] >= 12 for w in _foot), str(_foot))
    # AND THE ROWS THEMSELVES (the owner's "all yes": every word to 12px, the
    # Library's rows last, read with posts): each row's line ("12 pages · 13
    # hours ago") was 11px, and its actions on a desk, Copy link, In gallery
    # and Copy key, 11.5. A row shows Copy key and the gallery switch only
    # where this browser holds its delete key, so one such row is recorded
    # the way a post through the sheet records it. Every text a row lays out
    # and shows is read. (Share shows only where the browser has a share
    # sheet; headless Chromium here has none, so its rule is not read.)
    _p4.evaluate("""() => { localStorage.setItem('skribl_post_k1', '{"frames":[]}');
        window.SkriblPosted.add({ id: 'k1', url: '/p#skribl=k1', title: 'Keyed', kind: 'flip', pages: 12, tok: 'key-k1' }); }""")
    _p4.reload(wait_until="load")
    _p4.wait_for_timeout(1200)
    _rows = _p4.evaluate("""() => { const out = [], L = document.getElementById('postedList'); let n = 0, subs = 0, acts = 0, keys = 0, gals = 0;
      const w = document.createTreeWalker(L, NodeFilter.SHOW_TEXT);
      for (let t = w.nextNode(); t; t = w.nextNode()) { const e = t.parentElement;
        if (!t.nodeValue.trim() || !e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) || !e.getClientRects().length) continue;
        n++; if (e.closest('.posted-sub')) subs++; if (e.closest('.posted-actions button')) acts++;
        if (e.closest('.posted-key')) keys++; if (e.closest('.posted-gallery')) gals++;
        const f = parseFloat(getComputedStyle(e).fontSize);
        if (f < 12) out.push((e.className || e.tagName) + ' ' + f + 'px ' + JSON.stringify(t.nodeValue.trim().slice(0, 20))); }
      return { n, subs, acts, keys, gals, small: out, rows: L.querySelectorAll('.posted-row').length }; }""")
    check("the rows, with posts: each row's line and its actions at 12px or more",
          _rows["rows"] >= 2 and _rows["subs"] >= _rows["rows"] and _rows["acts"] >= 3
          and _rows["keys"] >= 1 and _rows["gals"] >= 1 and not _rows["small"], str(_rows))
    _p4.close()
    _b4.close()


# ---------------------------------------------------------------------------
print("\nLIBRARY — the browser's own rows are backfilled, and the row says each thing once")
# WHAT THE PAGE SHOWED: a library with no pen, no book and no sound note on
# anything they had actually posted. Rendering was right and the DATA was old --
# `kind`, `pages` and `has_audio` were each added after posts were already being
# made, so every row this browser wrote before them reads undefined, and a
# client that renders an unknown honestly shows nothing. The migration
# backfilled the database; this is the browser's half.
_WAVB = ("data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAAC"
         "ABAAZGF0YQAAAAA=")


def _mkpost(title, mode, n, music, vis):
    _fr = []
    for _i in range(n):
        _f = {"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0},
                          {"x": 200, "y": 150, "color": "#fff", "size": 6, "t": 99}],
              "strokeGroups": [2]}
        if music and _i == 0:
            _f["music"] = {"data": _WAVB, "name": "a.wav"}
        _fr.append(_f)
    _b = {"title": title, "version": 2, "schemaVersion": 2, "visibility": vis,
          "canvasSize": {"cssWidth": 800, "cssHeight": 600}, "frames": _fr}
    if mode:
        _b["playbackMode"] = mode
    _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_b).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_rq, timeout=20) as _r:
        return json.loads(_r.read().decode())["id"]


_oldsnd = _mkpost("old, with music", "replay", 1, True, "unlisted")
_oldflip = _mkpost("old flip", "flip", 6, False, "unlisted")

# An entry shaped the way a pre-v307 one is: the three fields simply absent.
_STRIP = """(ids) => { localStorage.setItem('skribl_posted_v1', '[]');
    ids.forEach(function (id, i) {
      window.SkriblPosted.add({ id: id, url: '/s/' + id, title: 'Row ' + i, tok: 'k' + i });
    });
    var l = JSON.parse(localStorage.getItem('skribl_posted_v1'));
    l.forEach(function (x) { delete x.kind; delete x.pages; delete x.has_audio;
                             delete x.visibility; });
    localStorage.setItem('skribl_posted_v1', JSON.stringify(l)); }"""

with sync_playwright() as _sp5:
    _b5 = _sp5.chromium.launch()
    _p5 = _b5.new_context().new_page()
    _p5.set_viewport_size({"width": 1280, "height": 1000})
    browsing.goto(_p5, BASE, "/library")
    _p5.wait_for_timeout(400)
    _p5.evaluate(_STRIP, [_oldsnd, _oldflip])
    _pre = _p5.evaluate("() => window.SkriblPosted.list()"
                        ".map(e => [e.kind, e.pages, e.has_audio]) ")
    check("the fixture really is a pre-backfill list (all three fields absent)",
          all(v is None for row in _pre for v in row),
          f"{_pre} — if the fixture already carried them, every row below "
          f"would pass without the reconcile doing anything")
    _p5.reload(wait_until="load")
    _p5.wait_for_timeout(2500)
    _post = _p5.evaluate("() => { const m = {}; window.SkriblPosted.list()"
                         ".forEach(e => { m[e.id] = [e.kind, e.pages, e.has_audio]; }); return m; }")
    check("the reconcile fills in what the server knows",
          _post.get(_oldsnd) == ["pad", 1, True]
          and _post.get(_oldflip) == ["flip", 6, False],
          f"{_post} — these rows are what the owner's library was full of")
    _seen = _p5.evaluate("""() => { const m = {};
        document.querySelectorAll('.posted-row').forEach(r => {
          m[r.getAttribute('data-id')] = {
            sub: (r.querySelector('.posted-sub') || {}).textContent || '',
            snd: !!r.querySelector('.posted-sound') }; });
        return m; }""")
    check("...so the row finally says what it is",
          "replay" in _seen.get(_oldsnd, {}).get("sub", "")
          and "6 pages" in _seen.get(_oldflip, {}).get("sub", ""),
          str(_seen))
    check("...and the sound badge appears on the one with music, and only that one",
          _seen.get(_oldsnd, {}).get("snd") is True
          and _seen.get(_oldflip, {}).get("snd") is False,
          str(_seen))

    # THE EMPTY PILL. Blanking the text left the pill's border and padding on
    # screen -- a ghost under the title with nothing in it (owner's screenshot).
    _p5.evaluate("""(id) => [...document.querySelectorAll('.posted-row')]
        .find(r => r.getAttribute('data-id') === id)
        .querySelector('.posted-main').click()""", _oldsnd)
    _p5.wait_for_timeout(600)
    check("a known sound shows the pill", 
          not _p5.evaluate("() => document.getElementById('pKind').hidden")
          and _p5.evaluate("() => document.getElementById('pKind').textContent") == "with sound",
          _p5.evaluate("() => document.getElementById('pKind').textContent"))
    # STILL UNKNOWN AFTER THE RECONCILE, which is the case that keeps this
    # reachable: a row whose post the server does not have — deleted, or from
    # another deployment. The reconcile asks and gets nothing back, so the
    # field stays unknown and the stage must still not draw a bordered box
    # with nothing in it. (A local save is the other such row and cannot be
    # used here: its title NAVIGATES rather than selecting.)
    _p5.evaluate("""() => { localStorage.setItem('skribl_posted_v1', JSON.stringify(
        [{ id: 'gonefromsrv', url: '/s/gonefromsrv', title: 'No longer there',
           kind: 'pad', pages: 1, at: Date.now() }])); }""")
    _p5.reload(wait_until="load")
    _p5.wait_for_timeout(2000)
    _p5.evaluate("() => document.querySelector('.posted-row .posted-main').click()")
    _p5.wait_for_timeout(500)
    _ghost = _p5.evaluate("""() => { const k = document.getElementById('pKind');
        const r = k.getBoundingClientRect();
        return { hidden: k.hidden, text: k.textContent, w: Math.round(r.width),
                 h: Math.round(r.height) }; }""")
    check("an UNKNOWN sound shows no pill at all — not an empty one",
          _ghost["hidden"] and _ghost["w"] == 0 and _ghost["h"] == 0,
          f"{_ghost} — a local save has no server post to ask, so this is still "
          f"reachable after the reconcile, and a bordered box with nothing in "
          f"it is what a screenshot showed")
    _p5.close()
    _b5.close()

# ---------------------------------------------------------------------------
# FULL SIZE ON A PHONE (v308) -- the stage's half of the same fix.
#
# The gallery's tile and this page's stage are one product to the person using
# them, and they were both hidden on the same device for the same reason: iOS
# Safari has a Fullscreen API for `<video>` and nothing else, so
# `document.fullscreenEnabled` is false and both pages correctly hid a control
# that could not work. The init script takes the API away here too -- it is the
# only way to reach the phone's path from a browser that has one.
#
# THE TWO SURFACES ARE ASSERTED SEPARATELY AND DIFFERENTLY, per the standing
# rule: a shared fix does not mean a shared assertion. The gallery's stage is
# built per tile in JS and its exit control had to be CREATED; this one is in
# the template and already existed, so what is in doubt here is whether the
# control is OFFERED at all -- it used to be `hidden` outright on a phone.
print("\nLIBRARY — full size on a browser with no Fullscreen API")
with sync_playwright() as _spf:
    _bf = _spf.chromium.launch()
    _pf = _bf.new_context().new_page()
    _pf.set_viewport_size({"width": 390, "height": 844})
    _pf.add_init_script("""
      try { Object.defineProperty(document, 'fullscreenEnabled',
        { configurable: true, get: function () { return false; } }); } catch (e) {}
      try { Object.defineProperty(document, 'webkitFullscreenEnabled',
        { configurable: true, get: function () { return false; } }); } catch (e) {}
      try { delete Element.prototype.requestFullscreen; } catch (e) {}
      try { delete Element.prototype.webkitRequestFullscreen; } catch (e) {}
    """)
    browsing.goto(_pf, BASE, "/library")
    _pf.wait_for_timeout(1800)
    _off = _pf.evaluate("""() => ({
        api: !!(document.fullscreenEnabled || document.webkitFullscreenEnabled),
        offered: !document.getElementById('btnFull').hidden })""")
    check("the simulation is real: the profile believes it has no Fullscreen API",
          _off["api"] is False,
          f"{_off} \u2014 with the API present this row tests the path that worked")
    check("...and the stage still OFFERS full size",
          _off["offered"] is True,
          f"{_off} \u2014 this control was `hidden` on a phone, which is the "
          f"owner's 'i am not seeing full screen on gallery or library on iphone'")

    # AN EMPTY STAGE DOES NOT OFFER TO GO FULL SCREEN ON NOTHING (#10 of the
    # gallery/library audit): the control is there and disabled, like the rest
    # of a dead transport. So put a Skribl on the stage before pressing it --
    # this browser's list, as lib/posted.js keeps it, pointing at a real post.
    check("...but on an empty stage it is disabled, with the rest of the transport",
          _pf.evaluate("() => document.getElementById('btnFull').disabled"), "")
    _fx_body = {"title": "full size probe", "version": 2, "schemaVersion": 2, "visibility": "unlisted",
                "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                "frames": [{"strokes": [{"x": 100 + i * 30, "y": 200, "color": "#ff48b0", "size": 12,
                                         "t": i * 100} for i in range(10)], "strokeGroups": [10]}]}
    _fx_req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_fx_body).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_fx_req, timeout=20) as _r:
        _fx = json.loads(_r.read().decode())
    _pf.evaluate("""(e) => localStorage.setItem('skribl_posted_v1', JSON.stringify([{ id: e.id, url: e.url,
        title: 'full size probe', kind: 'pad', pages: 1, visibility: 'unlisted', tok: e.deleteToken,
        local: false, has_audio: false, at: Date.now() }]))""", _fx)
    browsing.goto(_pf, BASE, "/library")
    _pf.wait_for_function("() => !document.getElementById('btnFull').disabled", timeout=8000)
    browsing.full_ready(_pf)
    _pf.evaluate("() => document.getElementById('btnFull').click()")
    _pf.wait_for_timeout(700)
    _big = _pf.evaluate("""() => {
        const w = document.querySelector('.stageCanvasWrap');
        const r = w.getBoundingClientRect();
        return { w: Math.round(r.width), h: Math.round(r.height),
                 vw: window.innerWidth, vh: window.innerHeight,
                 left: Math.round(r.left), top: Math.round(r.top),
                 pinned: getComputedStyle(w).position,
                 locked: getComputedStyle(document.documentElement).overflow,
                 exit: getComputedStyle(document.querySelector('.stageCanvasWrap > .player-btn.full-exit')).display,
                 pressed: document.getElementById('btnFull').getAttribute('aria-pressed') }; }""")
    # AGAINST THE VIEWPORT, not against the class: `position: fixed` resolves
    # against the nearest transformed, filtered or contained ancestor rather
    # than the viewport, and this stage sits inside a `position: sticky` panel
    # with `overflow: hidden` -- neither of which should trap it, which is
    # exactly the kind of "should" worth measuring.
    check("pressing it puts the stage over the whole viewport",
          _big["pinned"] == "fixed" and _big["left"] == 0 and _big["top"] == 0
          and abs(_big["w"] - _big["vw"]) <= 1 and abs(_big["h"] - _big["vh"]) <= 2,
          f"{_big} \u2014 the sticky panel around this one has `overflow: hidden`, "
          f"and a fixed child escaping it is the thing under test")
    check("...with the way out on screen and the control saying where it is",
          _big["exit"] == "grid" and _big["pressed"] == "true", str(_big))
    check("...and the page behind it cannot scroll",
          _big["locked"] == "hidden", str(_big))

    # ---- THE SAME BAR THE GALLERY'S TILE GETS (v308), AND NOW THE LINK PAGE'S
    # Owner, holding a screenshot of each: this page's full screen had a way
    # out and no controls, the gallery's had controls and no way out, and
    # neither looked like the other. "In the end the two full screens should
    # look identical with controls present on the bottom." Then: "why can't
    # the gallery player look like the others? with the same scrubber and
    # all?" -- both are the link page's band now (lib/fullbar.js band()), and
    # verify_onefull measures them against it part by part.
    #
    # THE LIST IS SPELLED OUT AND IT IS THE SAME LITERAL verify_gallery USES.
    # That is the point: a change to lib/fullbar.js reddens both suites
    # together, and a change to one PAGE reddens only that one. A count, or
    # each suite asserting "whatever this page renders", could not tell those
    # two apart -- and "they drifted" is the defect, not "one is wrong".
    _lbar = _pf.evaluate("""() => {
        const w = document.querySelector('.stageCanvasWrap');
        const bar = w.querySelector(':scope > .player-bar');
        const box = w.querySelector('.skribl-inline');
        if (!bar) return { missing: true };
        const br = bar.getBoundingClientRect(), wr = w.getBoundingClientRect();
        const t = bar.querySelector('.player-progress');
        const p = bar.querySelector('.player-controls .primary');
        return {
          shown: getComputedStyle(bar).display,
          btns: [...bar.querySelectorAll('.player-controls > button')].filter(b => !b.hidden)
                  .map(b => (b.getAttribute('aria-label') || '').replace(/^Pause$/, 'Play')),
          bare: !!(box && box.classList.contains('is-bare')),
          /* ABSENT IS A REAL ANSWER HERE, not a probe failure. The stage
             attaches the player with its own transport already supplied, so
             this embed is built without a control cluster at all -- which is
             why the owner's screenshot of THIS full screen had no controls
             while the gallery's had two sets. Either way what matters is that
             the component is not showing a second transport. */
          ownControls: !box ? 'no-box'
            : (box.querySelector('.skribl-inline-controls')
               ? getComputedStyle(box.querySelector('.skribl-inline-controls')).display
               : 'absent'),
          atBottom: Math.round(wr.bottom - br.bottom),
          scrubOwnRow: !!(t && p && t.getBoundingClientRect().bottom
                          <= p.getBoundingClientRect().top + 1) }; }""")
    check("the profile's full screen carries the SAME band as the gallery's tile: the link page's",
          not _lbar.get("missing") and _lbar["shown"] == "block"
          and _lbar["btns"] == ['Restart', 'Play', 'Loop', 'Leave full screen'],
          f"{_lbar} \u2014 this literal is the one verify_gallery asserts; the "
          f"two surfaces drifting apart is the defect, not either being wrong")
    check("...at the bottom, scrubber on its own row, component's transport yielding",
          not _lbar.get("missing") and _lbar["atBottom"] <= 1
          and _lbar["scrubOwnRow"] and _lbar["bare"]
          and _lbar["ownControls"] in ("none", "absent"), str(_lbar))

    _pf.evaluate("() => document.querySelector('.stageCanvasWrap > .player-btn.full-exit').click()")
    _pf.wait_for_timeout(600)
    _back = _pf.evaluate("""() => ({
        pinned: getComputedStyle(document.querySelector('.stageCanvasWrap')).position,
        locked: getComputedStyle(document.documentElement).overflow,
        pressed: document.getElementById('btnFull').getAttribute('aria-pressed') })""")
    check("leaving puts the stage back and unlocks the page",
          _back["pinned"] != "fixed" and _back["locked"] != "hidden"
          and _back["pressed"] == "false",
          f"{_back} \u2014 a page left locked is a page nobody can use again")
    _pf.close()
    _bf.close()

print("\nLIBRARY — it follows the app's theme, in the faces it actually has")
# SK312-001 and SK312-007, outside audit of v312. Choose light in an editor,
# open the gallery, then the library: the first two followed and the library
# stayed dark, because its sheet said "Skribl is a dark-committed product"
# -- true when it was written, and not since the editors grew a light ramp. And
# its stacks began with Archivo and IBM Plex Mono, which the page never serves
# (font-src 'self', no @font-face), so which face drew the page depended on
# what the visitor happened to have installed.
#
# The legibility rule is verify_theme's, for the same reason it gives there:
# light is answerable for not REGRESSING, so each text element is measured in
# both themes, may not fall under 3:1, and may not lose more than 15% unless
# what it lands on still clears AA outright.
_THEME_SWEEP = """() => {
  const rel = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92
                       : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const num = s => { const m = (s || '').match(/[\\d.]+/g);
    return m && m.length >= 3 ? m.map(Number) : null; };
  const opaque = raw => { const m = num(raw); return m && (m.length < 4 || m[3] > 0.85) ? m : null; };
  // Artwork is not chrome: the stage, a poster and whatever is laid over one
  // paint the drawing's colours in either theme, and are meant to.
  const ART = '.stageCanvasWrap, .posted-thumb, .card .art';
  const ground = el => { for (let n = el; n; n = n.parentElement) {
      const m = opaque(getComputedStyle(n).backgroundColor); if (m) return m; }
    return opaque(getComputedStyle(document.body).backgroundColor) || [0, 0, 0]; };
  const text = {}, darkSurfaces = [];
  let i = 0;
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest(ART) || el.closest('[hidden]')) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    const bg = opaque(cs.backgroundColor);
    if (bg && rel(bg) < 0.05) darkSurfaces.push((el.id || el.className.toString().slice(0, 30) || el.tagName)
                                               + ' ' + cs.backgroundColor);
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) continue;
    const fg = num(cs.color), g = ground(el);
    const a = rel(fg), b = rel(g);
    const key = (el.id || el.className.toString().slice(0, 30) || el.tagName) + '#' + (i++);
    text[key] = { ratio: (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05),
                  what: cs.color + ' on rgb(' + g.slice(0, 3).join(',') + ')' };
  }
  // Only what DRAWS TEXT: an icon-only button computes to the browser's
  // default face and renders nothing in it, and the first draft of this
  // census failed on exactly that -- a bare "Arial" on six transport buttons
  // with no glyph among them.
  const fams = new Set();
  for (const el of [document.body, ...document.querySelectorAll('body *')]) {
    if (el.closest('[hidden]')) continue;
    const draws = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())
      || (el.matches('input, textarea, select') && (el.value || el.placeholder));
    if (draws) fams.add(getComputedStyle(el).fontFamily);
  }
  return { text, darkSurfaces, fams: [...fams],
           attr: document.documentElement.getAttribute('data-theme'),
           body: getComputedStyle(document.body).backgroundColor,
           meta: (document.querySelector('meta[name=theme-color]') || {}).content || '' };
}"""
_SYSTEM_FIRST = ("system-ui", "-apple-system", "ui-monospace", "ui-sans-serif",
                 "ui-serif", "ui-rounded", "sans-serif", "monospace", "serif")


def _hex(c):
    return "#" + "".join(f"{int(v):02x}" for v in re.findall(r"[\d.]+", c)[:3])


def lum_ok(c, light):
    r, g, b = (float(v) for v in re.findall(r"[\d.]+", c)[:3])
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return y > 150 if light else y < 60


with sync_playwright() as _spt:
    _bt = _spt.chromium.launch()
    _ct = _bt.new_context()
    _pt = _ct.new_page()
    _pt.set_viewport_size({"width": 1280, "height": 1000})
    _tA = _mkpost("theme row one", "replay", 1, True, "public")
    _tB = _mkpost("theme row two", "flip", 3, False, "unlisted")
    browsing.goto(_pt, BASE, "/library")
    _pt.evaluate("""(ids) => { localStorage.setItem('skribl_posted_v1', '[]');
        ids.forEach(function (id, i) { window.SkriblPosted.add({ id: id, url: '/s/' + id,
          title: 'Theme row ' + i, tok: 'k' + i }); }); }""", [_tA, _tB])
    _seen_t = {}
    for _mode in ("dark", "light"):
        # The owner's path, not a query string: the preference an editor
        # stored, read by a page that was opened afterwards.
        _pt.evaluate("(m) => localStorage.setItem('skribl_theme_v1', m)", _mode)
        _pt.reload(wait_until="load")
        _pt.wait_for_timeout(2000)
        _pt.evaluate("() => { const r = document.querySelector('.posted-row .posted-main');"
                     " if (r) r.click(); }")
        _pt.wait_for_timeout(600)
        _seen_t[_mode] = _pt.evaluate(_THEME_SWEEP)
    # The editors' ground as the Pad itself resolves it, in each theme (the
    # Library's ground is the Pad's since Nov 15).
    _pad_ground = {}
    for _mode in ("dark", "light"):
        _pt.evaluate("(m) => localStorage.setItem('skribl_theme_v1', m)", _mode)
        browsing.goto(_pt, BASE, "/skribl-pad")
        _pad_ground[_mode] = _pt.evaluate(
            "() => getComputedStyle(document.documentElement).getPropertyValue('--surface-raised').trim().toLowerCase()")
    _L, _D = _seen_t["light"], _seen_t["dark"]
    check("light: a light preference stored by an editor is light here too",
          _L["attr"] == "light" and lum_ok(_L["body"], light=True),
          f"data-theme={_L['attr']!r}, body {_L['body']}")
    check("dark: and a dark one is still the page it always was (said out loud: data-theme=\"dark\")",
          _D["attr"] == "dark" and lum_ok(_D["body"], light=False),
          f"data-theme={_D['attr']!r}, body {_D['body']}")
    # THE PAD'S GROUND (the owner, Nov 15, "Yes to ... the Library"): the page
    # stood on Skribl's identity ground, a breath lighter in light and darker in
    # dark than the Pad it opens from. The browser's bar keeps that identity
    # ground (core.THEME_GROUND, as every Skribl page's, verify_identity), as the
    # Pad's does: it still follows the page into light, which is what SK312-001
    # asked of it.
    check("the Library's ground is the Pad's, the editors' own (styles.css --surface-raised as the Pad resolves"
          " it), light and dark",
          bool(_pad_ground.get("light")) and _hex(_L["body"]) == _pad_ground["light"]
          and bool(_pad_ground.get("dark")) and _hex(_D["body"]) == _pad_ground["dark"],
          f"light {_hex(_L['body'])} vs the Pad's {_pad_ground.get('light')}; dark {_hex(_D['body'])} vs the Pad's"
          f" {_pad_ground.get('dark')}")
    from skribl.core import THEME_GROUND as _TG
    check("light: the browser chrome follows the page into light (theme-color is Skribl's light ground, as on the Pad)",
          _L["meta"].lower() == _TG["light"],
          f"meta {_L['meta']} vs {_TG['light']}")
    check("light: no chrome surface is still painting a dark ground",
          not _L["darkSurfaces"], "; ".join(_L["darkSurfaces"][:5]))
    check("the sweep measured the page, not an empty one",
          len(_L["text"]) >= 20 and len(_D["text"]) == len(_L["text"]),
          f"{len(_L['text'])} light / {len(_D['text'])} dark text elements")
    _floor, _drops = [], []
    for _k, _lm in _L["text"].items():
        _dm = _D["text"].get(_k)
        if _lm["ratio"] < 3.0:
            _floor.append(f"{_k} {_lm['what']} {_lm['ratio']:.2f}:1")
        if _dm and _lm["ratio"] < 4.5 and _lm["ratio"] < _dm["ratio"] * 0.85:
            _drops.append(f"{_k} {_dm['ratio']:.2f} -> {_lm['ratio']:.2f}")
    check("light: nothing readable falls below 3:1", not _floor, "; ".join(_floor[:5]))
    check("light: no text is MEANINGFULLY less legible than in dark", not _drops,
          "; ".join(_drops[:5]))
    _bad_fams = sorted({f for f in _L["fams"] + _D["fams"]
                        if f.split(",")[0].strip().strip('"\'') not in _SYSTEM_FIRST})
    check("every font stack that draws text begins with a face the platform "
          "guarantees -- none with one the page never serves",
          not _bad_fams and len(_L["fams"]) >= 2,
          "; ".join(_bad_fams[:4]) or f"{len(_L['fams'])} stack(s) seen")
    _bt.close()

print("\nPAGE MENU — Library and Gallery carry a ••• menu: the way around, and the theme")
# v314, owner's request after v313 made both pages follow the theme: a page
# that follows a setting and offers no way to change it sends you back to an
# editor to do it. The menu is ONE partial and ONE module on two pages, and a
# shared include is two instances until each has been driven on its own page
# (the modal-census lesson, v292) -- so every row below runs on both.
#
# The header had no room for a third control: measured before building, the
# ••• beside Make one and the secondary link overflowed 390px by 27-28px on
# both pages. So the ••• REPLACES that link, whose destination is a menu row.
_PM_PAGES = (("/library", "library"), ("/gallery", "gallery"))
with sync_playwright() as _spm:
    _bm = _spm.chromium.launch()
    for _path, _here in _PM_PAGES:
        for _w in (320, 360, 390):
            _pp = _bm.new_page(viewport={"width": _w, "height": 800})
            browsing.goto(_pp, BASE, _path)
            _pp.wait_for_timeout(500)
            _fit = _pp.evaluate("""() => { const b = document.getElementById('pageMenuBtn');
                if (!b) return null; const r = b.getBoundingClientRect();
                const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                return { over: document.documentElement.scrollWidth - innerWidth,
                         right: r.right, w: r.width, h: r.height, painted: !!at && b.contains(at) }; }""")
            check(f"{_here} at {_w}px: the ••• is in the header, painted, a 44px target, nothing overflows",
                  _fit is not None and _fit["over"] <= 0 and _fit["right"] <= _w and _fit["painted"]
                  and _fit["w"] >= 44 and _fit["h"] >= 44, str(_fit))
            _pp.close()

        _pp = _bm.new_page(viewport={"width": 390, "height": 844}, color_scheme="dark")
        browsing.goto(_pp, BASE, _path)
        _pp.wait_for_timeout(500)
        _pp.evaluate("() => localStorage.removeItem('skribl_theme_v1')")
        _pp.reload(wait_until="load")
        _pp.wait_for_timeout(600)
        _btn = _pp.evaluate("""() => { const b = document.getElementById('pageMenuBtn');
            return b && { popup: b.getAttribute('aria-haspopup'), expanded: b.getAttribute('aria-expanded'),
                          name: b.getAttribute('aria-label') }; }""")
        check(f"{_here}: the ••• says what it opens and that it is closed",
              bool(_btn) and _btn["popup"] == "dialog" and _btn["expanded"] == "false" and bool(_btn["name"]),
              str(_btn))
        if not _btn:
            _pp.close()
            continue
        _pp.click("#pageMenuBtn")
        _pp.wait_for_timeout(400)
        _open = _pp.evaluate("""() => { const s = document.getElementById('pageMenu');
            const r = s.getBoundingClientRect(); const at = document.elementFromPoint(r.left + r.width / 2, r.top + 30);
            const links = {}; s.querySelectorAll('a[data-dest]').forEach(a => {
              links[a.dataset.dest] = { href: a.getAttribute('href'), cur: a.getAttribute('aria-current') }; });
            return { modal: s.getAttribute('aria-modal'), painted: !!at && s.contains(at),
                     focusIn: s.contains(document.activeElement),
                     expanded: document.getElementById('pageMenuBtn').getAttribute('aria-expanded'),
                     links, rows: [...s.querySelectorAll('.pm-item')].map(e => e.textContent.trim().split('\\n')[0].trim()) }; }""")
        check(f"{_here}: tapping ••• paints the menu, a modal with focus inside, and the button says open",
              _open["modal"] == "true" and _open["painted"] and _open["focusIn"] and _open["expanded"] == "true",
              str({k: _open[k] for k in ("modal", "painted", "focusIn", "expanded")}))
        _L = _open["links"]
        check(f"{_here}: it reaches Pad, Flip, Your Skribl Library and the gallery",
              (_L.get("pad", {}).get("href") or "").endswith("/skribl-pad")
              and (_L.get("flip", {}).get("href") or "").endswith("/flip")
              and (_L.get("library", {}).get("href") or "").endswith("/library")
              and (_L.get("gallery", {}).get("href") or "").endswith("/gallery"), str(_L))
        check(f"{_here}: ...and marks THIS page as the current one, and only this one",
              _L.get(_here, {}).get("cur") == "page"
              and all(v.get("cur") is None for k, v in _L.items() if k != _here), str(_L))
        # THE THEME: what the switch shows on open is the stored CHOICE.
        _seg = lambda: _pp.evaluate("""() => [...document.querySelectorAll('#pageMenu [data-theme]')]
            .filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.theme)""")
        check(f"{_here}: with nothing stored the switch shows System", _seg() == ["system"], str(_seg()))
        _pp.click("#pageMenu [data-theme='light']")
        _pp.wait_for_timeout(300)
        _st = _pp.evaluate("""() => ({ attr: document.documentElement.getAttribute('data-theme'),
            stored: localStorage.getItem('skribl_theme_v1'), ground: getComputedStyle(document.body).backgroundColor })""")
        check(f"{_here}: choosing Light repaints the page and stores the choice",
              _st["attr"] == "light" and _st["stored"] == "light" and lum_ok(_st["ground"], light=True)
              and _seg() == ["light"], f"{_st} seg={_seg()}")
        _pp.keyboard.press("Escape")
        _pp.wait_for_timeout(300)
        _cl = _pp.evaluate("""() => ({ hidden: document.getElementById('pageMenuOverlay').hidden,
            back: document.activeElement && document.activeElement.id,
            expanded: document.getElementById('pageMenuBtn').getAttribute('aria-expanded') })""")
        check(f"{_here}: Escape closes it and puts focus back on the •••",
              _cl["hidden"] and _cl["back"] == "pageMenuBtn" and _cl["expanded"] == "false", str(_cl))
        _pp.reload(wait_until="load")
        _pp.wait_for_timeout(600)
        _pp.click("#pageMenuBtn")
        _pp.wait_for_timeout(300)
        check(f"{_here}: the choice survives a reload, on the page and in the switch",
              _pp.evaluate("() => document.documentElement.getAttribute('data-theme')") == "light"
              and _seg() == ["light"], str(_seg()))
        # The scrim closes it too; a tap on the sheet itself does not.
        _pp.mouse.click(195, 20)
        _pp.wait_for_timeout(300)
        check(f"{_here}: a tap outside the sheet closes it",
              _pp.evaluate("() => document.getElementById('pageMenuOverlay').hidden"))
        # System follows the OS when it changes, from THIS page's switch.
        _pp.click("#pageMenuBtn")
        _pp.wait_for_timeout(300)
        _pp.click("#pageMenu [data-theme='system']")
        _pp.wait_for_timeout(200)
        _pp.emulate_media(color_scheme="light")
        _pp.wait_for_timeout(300)
        _a1 = _pp.evaluate("() => document.documentElement.getAttribute('data-theme')")
        _pp.emulate_media(color_scheme="dark")
        _pp.wait_for_timeout(300)
        _a2 = _pp.evaluate("() => document.documentElement.getAttribute('data-theme')")
        check(f"{_here}: System follows the device, both ways", _a1 == "light" and _a2 == "dark", f"{_a1} / {_a2}")
        # REPORT A PROBLEM (v315): the row copies the editors' diagnostic
        # details from here too. The clipboard is stubbed so the check reads
        # WHAT was copied, not merely that a button was pressed.
        _pp.evaluate("""() => { window.__copied = null;
            navigator.clipboard.writeText = (t) => { window.__copied = t; return Promise.resolve(); }; }""")
        if not _pp.evaluate("() => document.getElementById('pageMenuOverlay').hidden"):
            _pp.keyboard.press("Escape")             # the System row above leaves it open
        _pp.click("#pageMenuBtn")
        _pp.wait_for_timeout(300)
        _row = _pp.evaluate("""() => { const r = document.querySelector('#pageMenu [data-pm-report]');
            return r ? { h: r.getBoundingClientRect().height, tag: r.tagName } : null; }""")
        check(f"{_here}: the menu offers Report a problem, as a real 44px row",
              _row is not None and _row["h"] >= 44 and _row["tag"] == "BUTTON", str(_row))
        _pp.click("#pageMenu [data-pm-report]")
        _pp.wait_for_function("() => window.__copied !== null", timeout=5000)
        _rep = _pp.evaluate("""() => ({ text: window.__copied,
            says: document.querySelector('#pageMenu [data-pm-report-status]').textContent }) """)
        check(f"{_here}: ...which copies this page's details, and says it did",
              (_rep["text"] or "").startswith("Skribl · v")
              and f"Page: {_path}" in _rep["text"] and "Browser: " in _rep["text"]
              and _rep["says"].startswith("Copied"),
              f"says {_rep['says']!r}; copied {(_rep['text'] or '')[:80]!r}")
        _pp.close()
    _bm.close()

print("\nLIBRARY — a replay picked after a Flip plays as itself, not as the Flip")
# The owner, with a screenshot of the stage: Skater Girl picked and her clock
# running, under the Blooby card, cut off at her canvas's edge. The stage is
# one player adopting one Skribl after another, and adopt() set a Flip's
# frames, plan and page underneath only on a Flip and never cleared them;
# render() picks its painter by those frames, so a replay adopted after a Flip
# played the Flip's pages in the replay's box, on the replay's clock.
# Read off the stage's own canvas at the end of the replay, in colours neither
# drawing shares: the Flip is RED (its card a bar on a page underneath, at
# 4:3), the replay GREEN (a diagonal, at 9:16), each on the dark canvas.
def _adopt_post(body):
    _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_rq, timeout=20) as _r:
        return json.loads(_r.read().decode())


def _pts(xy, color, size):
    return [{"x": x, "y": y, "color": color, "size": size, "t": i * 40, "start": i == 0}
            for i, (x, y) in enumerate(xy)]


_card = _pts([(x, 306) for x in range(80, 741, 20)], "#ff1030", 60)
_pg = lambda x: _pts([(x, 80), (x + 40, 120)], "#ff1030", 10)
_flip = _adopt_post({"title": "adopt: a Flip with a page underneath", "version": 2, "schemaVersion": 2,
                     "playbackMode": "flip", "fps": 4, "visibility": "unlisted",
                     "canvasSize": {"cssWidth": 816, "cssHeight": 612, "dpr": 1},
                     "under": {"page": 0, "from": 1, "to": 2},
                     "frames": [{"strokes": _card, "strokeGroups": [len(_card)], "background": {"color": "#0d0f14"}},
                                {"strokes": _pg(100), "strokeGroups": [2], "background": {"color": "#0d0f14"}},
                                {"strokes": _pg(300), "strokeGroups": [2], "background": {"color": "#0d0f14"}}]})
_diag = _pts([(60 + i * 11, 100 + i * 20) for i in range(31)], "#10e060", 30)
_rep = _adopt_post({"title": "adopt: a replay", "version": 2, "schemaVersion": 2,
                    "playbackMode": "replay", "visibility": "unlisted",
                    "canvasSize": {"cssWidth": 450, "cssHeight": 800, "dpr": 1},
                    "frames": [{"strokes": _diag, "strokeGroups": [len(_diag)],
                                "background": {"color": "#0d0f14"}}]})
_INKS = """() => { const el = document.getElementById('stageBox'), h = el && el._skriblInline;
    if (!h) return null;
    const st = h.state(); h.seek(st.totalMs);
    const c = el.querySelector('.skribl-inline-canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let red = 0, green = 0;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i] > 180 && d[i + 1] < 90) red++;
      if (d[i + 1] > 180 && d[i] < 90) green++;
    }
    return { id: st.id, kind: st.kind, totalMs: st.totalMs, red: red, green: green }; }"""
with sync_playwright() as _spa:
    _ba = _spa.chromium.launch()
    _pa = _ba.new_context(viewport={"width": 1280, "height": 1000}).new_page()
    browsing.goto(_pa, BASE, "/library")
    # Newest first, so the Flip is what the stage opens on, and the replay is
    # then picked from its row as a person picks it.
    _pa.evaluate("""(p) => localStorage.setItem('skribl_posted_v1', JSON.stringify([
        { id: p.f.id, url: '/s/' + p.f.id, title: 'A Flip', kind: 'flip', pages: 3,
          visibility: 'unlisted', tok: p.f.deleteToken || null, at: Date.now() },
        { id: p.r.id, url: '/s/' + p.r.id, title: 'A replay', kind: 'pad', pages: 1,
          visibility: 'unlisted', tok: p.r.deleteToken || null, at: Date.now() - 1000 }]))""",
                 {"f": _flip, "r": _rep})
    _pa.reload(wait_until="load")
    _pa.wait_for_function("(id) => { const el = document.getElementById('stageBox');"
                          " return !!(el && el._skriblInline && el._skriblInline.state().loaded"
                          " && document.querySelector('.posted-row.active[data-id=\"' + id + '\"]')); }",
                          arg=_flip["id"], timeout=15000)
    _on_flip = _pa.evaluate(_INKS)
    _pa.click(f'.posted-main[data-select="{_rep["id"]}"]')
    _pa.wait_for_function("(id) => !!document.querySelector('.posted-row.active[data-id=\"' + id + '\"]')",
                          arg=_rep["id"], timeout=15000)
    _pa.wait_for_timeout(300)
    _on_rep = _pa.evaluate(_INKS)
    _ba.close()
check("the fixture: the stage opens on the Flip, and it paints red",
      bool(_on_flip) and _on_flip["kind"] == "flip" and _on_flip["red"] > 2000 and _on_flip["green"] == 0,
      str(_on_flip))
check("a replay picked after a Flip plays as a replay, painted in its own ink with none of the Flip's",
      bool(_on_rep) and _on_rep["kind"] == "replay" and _on_rep["green"] > 2000 and _on_rep["red"] == 0,
      str(_on_rep))

print("\nLIBRARY — picking the row already on the stage restarts it, with no second download")
# The owner's network panel showed a second fetch of one Skribl's payload:
# select() fetched whatever row was picked, the one already playing included,
# to hand the player the drawing it already had (v321 preflight, PF-002).
_again = _adopt_post({"title": "again: a replay", "version": 2, "schemaVersion": 2,
                      "playbackMode": "replay", "visibility": "unlisted",
                      "canvasSize": {"cssWidth": 450, "cssHeight": 800, "dpr": 1},
                      "frames": [{"strokes": _diag, "strokeGroups": [len(_diag)],
                                  "background": {"color": "#0d0f14"}}]})
with sync_playwright() as _spg:
    _bg = _spg.chromium.launch()
    _pg2 = _bg.new_context(viewport={"width": 1280, "height": 1000}).new_page()
    browsing.goto(_pg2, BASE, "/library")
    _pg2.evaluate("""(p) => localStorage.setItem('skribl_posted_v1', JSON.stringify([
        { id: p.id, url: '/s/' + p.id, title: 'Again', kind: 'pad', pages: 1,
          visibility: 'unlisted', tok: p.deleteToken || null, at: Date.now() }]))""", _again)
    _fetches = []
    _pg2.on("request", lambda r: r.url.split("?")[0].endswith("/api/skribls/" + _again["id"])
            and _fetches.append(r.url))
    _pg2.reload(wait_until="load")
    _pg2.wait_for_function("(id) => { const el = document.getElementById('stageBox');"
                           " return !!(el && el._skriblInline && el._skriblInline.state().loaded"
                           " && document.querySelector('.posted-row.active[data-id=\"' + id + '\"]')); }",
                           arg=_again["id"], timeout=15000)
    _pg2.evaluate("() => { const h = document.getElementById('stageBox')._skriblInline; h.seek(0); h.play(); }")
    _pg2.wait_for_timeout(900)
    _before = _pg2.evaluate("() => document.getElementById('stageBox')._skriblInline.state()")
    _n_before = len(_fetches)
    _pg2.click(f'.posted-main[data-select="{_again["id"]}"]')
    _pg2.wait_for_timeout(250)
    _after = _pg2.evaluate("() => document.getElementById('stageBox')._skriblInline.state()")
    _pg2.wait_for_timeout(700)
    _n_after = len(_fetches)
    _bg.close()
check("the fixture: the stage loaded the row with one fetch and was playing",
      _n_before == 1 and _before.get("state") == "playing" and _before.get("elapsedMs", 0) > 500,
      f"{_n_before} fetch(es), {_before.get('state')} at {_before.get('elapsedMs')} ms")
check("picking it again downloads nothing", _n_after == _n_before,
      f"{_n_after - _n_before} more payload request(s)")
check("...and restarts it from the beginning, playing",
      _after.get("state") == "playing" and _after.get("elapsedMs", 1e9) < _before.get("elapsedMs", 0),
      f"{_after.get('state')} at {_after.get('elapsedMs')} ms (was {_before.get('elapsedMs')} ms)")

# ---------------------------------------------------------------------------
print("\nLIBRARY — the stage takes the drawing's shape; the controls line up; Drafts can be searched")
# The owner, with a phone screenshot: a tall drawing in the middle of a wide
# black box ("why all the black space on either side?"), and the tabs, the
# filter and the search "offset and wrap weird". Chosen from mocks: the stage
# takes the drawing's own ratio, capped in height; on a phone the tabs and the
# search share a row and the filter takes the next, edge to edge; the search
# is both tabs' (so nothing beside the tabs moves when you switch), it narrows
# the drafts by title, and the drafts line says "N of LIMIT drafts".
_tall = _adopt_post({"title": "shape: tall", "version": 2, "schemaVersion": 2,
                     "playbackMode": "replay", "visibility": "unlisted",
                     "canvasSize": {"cssWidth": 450, "cssHeight": 800, "dpr": 1},
                     "frames": [{"strokes": _diag, "strokeGroups": [len(_diag)],
                                 "background": {"color": "#0d0f14"}}]})
_wide = _adopt_post({"title": "shape: wide", "version": 2, "schemaVersion": 2,
                     "playbackMode": "replay", "visibility": "unlisted",
                     "canvasSize": {"cssWidth": 960, "cssHeight": 540, "dpr": 1},
                     "frames": [{"strokes": _diag, "strokeGroups": [len(_diag)],
                                 "background": {"color": "#0d0f14"}}]})
_BOX = """() => { const b = document.querySelector('.stageCanvasWrap .skribl-inline').getBoundingClientRect();
    return { w: b.width, h: b.height, cap: Math.min(innerHeight * 0.6, 520) }; }"""
# On the page, not the viewport: tapping a tab may scroll it into view.
_RECTS = """() => { const r = s => { const e = document.querySelector(s);
      if (!e || !e.offsetParent) return null; const b = e.getBoundingClientRect();
      return { l: Math.round(b.left), r: Math.round(b.right), t: Math.round(b.top + scrollY), b: Math.round(b.bottom + scrollY) }; };
    return { tabs: r('.libtabs-list'), chips: r('.libhead .chips'), search: r('.libhead .search input') }; }"""
with sync_playwright() as _spl:
    _bl = _spl.chromium.launch()
    _ctx = _bl.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    _pl = _ctx.new_page()
    browsing.goto(_pl, BASE, "/skribl-pad")
    _pl.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad")
    _pl.evaluate("""(ps) => { localStorage.setItem('skribl_posted_v1', JSON.stringify(ps.map((p, i) => (
        { id: p.id, url: '/s/' + p.id, title: i ? 'Wide' : 'Tall', kind: 'pad', pages: 1,
          visibility: 'unlisted', tok: p.deleteToken || null, at: Date.now() - i * 1000 })))); }""",
                 [_tall, _wide])
    # Three drafts, saved the way the editors save them.
    _pl.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    for _i, _nm in enumerate(("Birthday card", "Lighthouse at dusk", "Untitled sketch")):
        _cb = _pl.locator("#canvas").bounding_box()
        _cx, _cy = _cb["x"] + _cb["width"] / 2 + _i * 20, _cb["y"] + _cb["height"] / 2
        _pl.mouse.move(_cx, _cy); _pl.mouse.down()
        for _k in range(12):
            _pl.mouse.move(_cx + _k * 6, _cy + math.sin(_k) * 20)
        _pl.mouse.up(); _pl.wait_for_timeout(250)
        _pl.evaluate("(n) => { SkriblName.set(n); SkriblSavedDrafts.forget(); return SkriblSavedDrafts.save(); }", _nm)
        _pl.wait_for_timeout(400)
    browsing.goto(_pl, BASE, "/library")
    _pl.wait_for_function("() => { const el = document.getElementById('stageBox');"
                          " return !!(el && el._skriblInline && el._skriblInline.state().loaded); }", timeout=15000)
    _pl.wait_for_timeout(300)
    _b1 = _pl.evaluate(_BOX)
    check("a tall drawing's stage is the drawing's shape, not a wide box around it",
          abs(_b1["w"] / _b1["h"] - 450 / 800) < 0.02,
          f"box {_b1['w']:.0f}x{_b1['h']:.0f} = {_b1['w'] / _b1['h']:.3f}, drawing 0.5625 — "
          "a 16:9 box (1.778) is the black either side the owner asked about")
    check("...and no taller than the cap, so it cannot push the list off a phone",
          _b1["h"] <= _b1["cap"] + 1, f"{_b1['h']:.0f}px against {_b1['cap']:.0f}px")
    _pl.click(f'.posted-main[data-select="{_wide["id"]}"]')
    _pl.wait_for_function("(id) => !!document.querySelector('.posted-row.active[data-id=\"' + id + '\"]')",
                          arg=_wide["id"], timeout=15000)
    _pl.wait_for_timeout(400)
    _b2 = _pl.evaluate(_BOX)
    check("picking a wide drawing gives the stage that drawing's shape in turn",
          abs(_b2["w"] / _b2["h"] - 960 / 540) < 0.03,
          f"box {_b2['w']:.0f}x{_b2['h']:.0f} = {_b2['w'] / _b2['h']:.3f}, drawing 1.778")
    # THE CONTROLS, on a phone.
    _s = _pl.evaluate(_RECTS)
    check("on a phone the search shares the tabs' row",
          bool(_s["tabs"] and _s["search"]) and abs(_s["tabs"]["t"] - _s["search"]["t"]) <= 2
          and _s["search"]["l"] > _s["tabs"]["r"], str(_s))
    check("...and the filter takes the next row, edge to edge under both",
          bool(_s["chips"] and _s["tabs"] and _s["search"]) and abs(_s["chips"]["l"] - _s["tabs"]["l"]) <= 1
          and abs(_s["chips"]["r"] - _s["search"]["r"]) <= 1 and _s["chips"]["t"] >= _s["tabs"]["b"],
          str(_s) + " — the filter pushed right on a line of its own, the search half a row under it")
    # DRAFTS: nothing beside the tabs moves.
    _pl.click("#tabDrafts")
    _pl.wait_for_function("() => document.querySelectorAll('#draftsList .draft-row').length === 3", timeout=10000)
    _d = _pl.evaluate(_RECTS)
    check("on Drafts the tabs and the search stay exactly where they were",
          _d["tabs"] == _s["tabs"] and _d["search"] == _s["search"],
          f"Skribls {_s['tabs']} / {_s['search']}; Drafts {_d['tabs']} / {_d['search']}")
    check("...and only the filter goes, a draft being in no gallery", _d["chips"] is None, str(_d["chips"]))
    _lim = _pl.evaluate("() => (window.SKRIBL_DRAFTS || {}).limit")
    _line = _pl.inner_text("#draftsWhere")
    check("the drafts line counts against the limit the server sets",
          bool(_lim) and _line.startswith(f"3 of {_lim} drafts"), f"{_line!r}, limit {_lim}")
    check("the field offers no clear button while it is empty",
          _pl.is_hidden("#searchClear"))
    _pl.fill("#postedSearch", "light")
    _pl.wait_for_timeout(200)
    _names = _pl.eval_on_selector_all("#draftsList .draft-name", "els => els.map(e => e.textContent)")
    check("typing narrows the drafts by title", _names == ["Lighthouse at dusk"], str(_names))
    check("...and the field offers its own clear button", _pl.is_visible("#searchClear"))
    _pl.fill("#postedSearch", "zzz")
    _pl.wait_for_timeout(200)
    check("a search that matches no draft says so rather than showing an empty page",
          _pl.eval_on_selector_all("#draftsList .draft-row", "els => els.length") == 0
          and "No draft is called that" in _pl.inner_text("#draftsList"), _pl.inner_text("#draftsList")[:80])
    _pl.click("#searchClear")
    _pl.wait_for_timeout(200)
    check("the clear button empties the field and every draft comes back",
          _pl.input_value("#postedSearch") == ""
          and _pl.eval_on_selector_all("#draftsList .draft-row", "els => els.length") == 3
          and _pl.is_hidden("#searchClear"),
          f"value {_pl.input_value('#postedSearch')!r}")
    # ONE WAY TO SAY WHEN (v321 preflight PF-005, the owner's call): the
    # Library's rows and its drafts say "5 min ago", not "5m ago" beside them.
    _when = _pl.evaluate("""() => { const H = 3600e3, D = 24 * H, now = Date.now();
        const iso = ms => new Date(now - ms).toISOString();
        return { posted5m: SkriblPosted.ago(now - 5 * 60e3), draft3h: SkriblSavedDrafts.ago(iso(3 * H)),
                 draft5m: SkriblSavedDrafts.ago(iso(5 * 60e3)), months: SkriblPosted.ago(now - 100 * D),
                 year: SkriblPosted.ago(now - 400 * D) }; }""")
    check("the drafts say when in the rows' words, not a second vocabulary",
          _when["draft3h"] == "3 hours ago" and _when["draft5m"] == _when["posted5m"] == "5 min ago", str(_when))
    check("...and an old one in months or years, never \"52 weeks ago\"",
          _when["months"] == "3 months ago" and _when["year"] == "a year ago", str(_when))
    _ctx.close()
    # A DESK KEEPS ITS ONE ROW.
    _pdc = _bl.new_context(viewport={"width": 1280, "height": 900})
    # One Skribl posted: an empty Library shows no filter at all (below).
    _pdc.add_init_script("try { localStorage.setItem('skribl_posted_v1', JSON.stringify([{ id: %s, url: '/s/' + %s,"
                         " title: 'Tall', kind: 'pad', pages: 1, visibility: 'unlisted', tok: null, at: Date.now() }])); } catch (e) {}"
                         % (json.dumps(_tall["id"]), json.dumps(_tall["id"])))
    _pd = _pdc.new_page()
    browsing.goto(_pd, BASE, "/library")
    _pd.wait_for_timeout(800)
    _w = _pd.evaluate(_RECTS)
    check("on a desk the tabs, the filter and the search stay one row",
          bool(_w["tabs"] and _w["chips"] and _w["search"])
          and max(_w["tabs"]["t"], _w["chips"]["t"], _w["search"]["t"])
          - min(_w["tabs"]["t"], _w["chips"]["t"], _w["search"]["t"]) <= 6, str(_w))

    # NOTHING TO FILTER (owner: "If there's nothing there we don't need the
    # filter sliders do we?"). A browser with nothing posted and no drafts:
    # the search and the gallery/link row are not shown, the tabs and the
    # recovery link are. A draft brings the search back on Drafts (where it
    # narrows drafts by title); a post brings both back on Skribls. Asked on
    # a phone and a desk.
    for _vw, _vh, _mob in ((402, 874, True), (1280, 900, False)):
        _ec = _bl.new_context(viewport={"width": _vw, "height": _vh}, is_mobile=_mob, has_touch=_mob)
        _e = _ec.new_page()
        browsing.goto(_e, BASE, "/library"); _e.wait_for_timeout(900)
        _r0 = _e.evaluate(_RECTS)
        _rk = _e.evaluate("() => { const a = document.getElementById('postedRecover'); return !!(a && a.offsetParent); }")
        check(f"[{_vw}] nothing posted: no search and no gallery/link row; the tabs and 'Use a delete key' stay",
              _r0["tabs"] and not _r0["chips"] and not _r0["search"] and _rk, str(_r0))
        _e.click("#tabDrafts"); _e.wait_for_timeout(600)
        _r1 = _e.evaluate(_RECTS)
        check(f"[{_vw}] ...and on Drafts, with no drafts, no search either", _r1["tabs"] and not _r1["search"], str(_r1))
        # A draft, saved the way the editors save one.
        browsing.goto(_e, BASE, "/skribl-pad")
        _e.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad")
        _e.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
        _cb = _e.locator("#canvas").bounding_box()
        _e.mouse.move(_cb["x"] + 80, _cb["y"] + 120); _e.mouse.down()
        for _k in range(12):
            _e.mouse.move(_cb["x"] + 80 + _k * 6, _cb["y"] + 120 + math.sin(_k) * 20)
        _e.mouse.up(); _e.wait_for_timeout(250)
        _e.evaluate("() => { SkriblName.set('Cat'); SkriblSavedDrafts.forget(); return SkriblSavedDrafts.save(); }")
        _e.wait_for_timeout(400)
        browsing.goto(_e, BASE, "/library#drafts")
        _e.wait_for_function("() => document.querySelectorAll('#draftsList .draft-row').length === 1", timeout=10000)
        _r2 = _e.evaluate(_RECTS)
        check(f"[{_vw}] a draft brings the search back on Drafts, still without the gallery/link row",
              _r2["search"] and not _r2["chips"], str(_r2))
        _e.click("#tabSkribls"); _e.wait_for_timeout(400)
        _r3 = _e.evaluate(_RECTS)
        check(f"[{_vw}] ...and Skribls, still with nothing posted, still shows neither",
              not _r3["search"] and not _r3["chips"], str(_r3))
        _e.evaluate("(id) => localStorage.setItem('skribl_posted_v1', JSON.stringify([{ id: id, url: '/s/' + id,"
                    " title: 'Tall', kind: 'pad', pages: 1, visibility: 'unlisted', tok: null, at: Date.now() }]))", _tall["id"])
        browsing.goto(_e, BASE, "/library"); _e.wait_for_timeout(900)
        _r4 = _e.evaluate(_RECTS)
        check(f"[{_vw}] ...and the first post brings both back", _r4["search"] and _r4["chips"], str(_r4))
        _ec.close()
    _bl.close()

# THE MAKE BUTTONS' WORDS SIT IN THE MIDDLE BY THEIR CAPITALS (owner, from the
# phone: "Make your first Skribl doesn't look centered vertically in the
# button"). Centred by the line box, the label sat 1.3-1.7px high in every face
# installed here. Measured on PIXELS at 3x: the first capital's ink rows,
# their middle against the button's, in each face, both themes. A third of a
# pixel is one device pixel; half allows Liberation Sans, whose cap metric
# rounds the other way.
#
# EACH BUTTON IS MEASURED WITH ITS TOP ON A WHOLE PIXEL. Where a button lands
# on the device-pixel grid moves this reading by a pixel on its own: nudged
# down in sixths of a pixel, the same empty-stage button with the same CSS
# read from -0.33 to +0.67, and the header's Make button the same. The header
# buttons sit at y=14, a whole pixel; the empty stage's lands wherever the
# text above it puts it -- 458.641 here, and somewhere else on CI's fonts,
# where it read [0.67, -0.17, 0.67, 0.67] and turned main red
# while it passed here (the reading this box gives at a 1/6px nudge). So the
# page is padded down by the fraction that puts the button's top on a whole
# pixel, which measures the CSS rather than the grid. The 1.3-1.7px of a label
# centred by its line box still shows at that phase, and the check was shown
# red on it with the trim taken out.
import io as _io
from PIL import Image as _Img
with sync_playwright() as _spk:
    _bk = _spk.chromium.launch()
    for _th in ("dark", "light"):
        _pk = _bk.new_page(viewport={"width": 402, "height": 874}, device_scale_factor=3, color_scheme=_th)
        _pk.add_init_script(f"try{{localStorage.setItem('skribl_theme_v1','{_th}')}}catch(e){{}}")
        for _path, _sel in (("/library", "#libMake"), ("/library", "#stageEmpty .make"), ("/gallery", "#galleryMake")):
            _pk.goto(BASE + _path, wait_until="load"); _pk.wait_for_timeout(900)
            # Both Make buttons on one page: an empty Library hides the header's
            # (.lib-empty, L1) and shows the card's, and each is measured.
            _pk.evaluate("() => { const s = document.getElementById('stageEmpty'); if (s) s.hidden = false;"
                         " document.querySelectorAll('.lib-empty').forEach(e => e.classList.remove('lib-empty')); }")
            _offs = []
            for _f in ("", "Liberation Sans", "DejaVu Sans", "FreeSans"):
                _r = _pk.evaluate("""([sel, f]) => { const b = document.querySelector(sel); if (!b) return null;
                    const html = document.documentElement; html.style.paddingTop = '';
                    b.style.fontFamily = f ? '"' + f + '"' : ''; b.scrollIntoView({ block: 'center' });
                    const t = b.getBoundingClientRect().top, d = Math.ceil(t) - t;
                    if (d > 0.001) html.style.paddingTop = d + 'px';
                    const q = b.getBoundingClientRect(), rg = document.createRange();
                    rg.selectNodeContents(b.querySelector('span') || b);
                    return [q.left, q.top, q.width, q.height, rg.getBoundingClientRect().left]; }""", [_sel, _f])
                if not _r:
                    _offs.append(None); continue
                _pk.wait_for_timeout(60)
                _im = _Img.open(_io.BytesIO(_pk.screenshot(clip={"x": _r[0], "y": _r[1], "width": _r[2], "height": _r[3]}))).convert("RGB")
                _W, _H = _im.size; _x0 = int((_r[4] - _r[0]) * 3) + 1
                _fill = sum(_im.getpixel((_W // 2, 2)))
                _rows = [y for y in range(3, _H - 3) if any(min(_im.getpixel((x, y))) > 215 and sum(_im.getpixel((x, y))) > _fill + 150
                                                        for x in range(_x0, _x0 + 18))]
                _offs.append(round(((_rows[0] + _rows[-1]) / 2 - (_H - 1) / 2) / 3, 2) if _rows else None)
            check(f"{_path} {_sel} [{_th}]: the label's capitals sit in the button's middle in every face (within half a pixel)",
                  all(o is not None and abs(o) <= 0.5 for o in _offs), f"offsets (css px, minus is high): {_offs}")
        _pk.close()
    _bk.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
