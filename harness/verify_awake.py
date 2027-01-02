"""THE SCREEN STAYS ON WHILE A DRAWING PLAYS (lib/awake.js; FUTURE.md 6br; the owner, Jan 1: "Is there a way to make sure the phone doesn't dim while it's drawing?").

   1. A POST: nothing is asked for before a press, and what asks is there by then; in the tap it is asked, and held until it ends, is paused, is scrolled out of sight or its page is out of sight, and no longer;
      one after another never let go of in between, nor held twice; and a drawing slower to come than a tap lasts has it all the same, as has a phone busy as it is pressed.
   2. WHEREVER ONE PLAYS: a post's own page, a profile, a post's full screen, two hands, words that write themselves, and BloobToob, where nobody has touched the page yet.
   3. A LINK'S PAGE: Play, a pause, its end; Restart pressed first; and words in front of it.
   4. THE PAD: never while somebody draws; its Play, a tap to pause and another to go on, Stop, and its own end.
   5. FLIP: the same.
   6. NEVER FOR NOBODY: what goes round lets go ten minutes after the last touch, and has it again at the next; what is still on its first way through keeps it, however long it is.
   7. A PHONE THAT SAYS NO is asked once and not over and over, one that takes it back is left alone until a touch, and one that has no such thing, or where the file never came, plays as ever; and a drawing that never comes keeps nothing.
   8. NOT FOR AN EXAMPLE nobody asked to watch.
   9. no page error, and nothing the page's own policy refused.

THE PHONE HERE IS A STAND-IN (PHONEWAY), which gives the screen as an iPhone does (iOS 26.5, asked on Apple's own simulator): to a page in sight, within a second of a tap, and from then on
without one. It keeps the time of a tap itself: what a suite asks of a page is a tap too, to Chromium (userActivation). That it doesn't dim only a phone can show.

A site of its own (harness/namesite.py). AWAKE_ONLY=<n>[,<m>] runs those parts.
"""
import json

from namesite import (Asks, BASE, drawing, Held, INK, juno, line, owner, PAPER, Pen, PHONE, post, Rows, See, sync_playwright, VIOLET, WIDE)
import waits

R = Rows("AWAKE", __file__)
part, check = R.part, R.check

PHONEWAY = """(() => { const now = Date.now.bind(Date), w = window.__wl = { log: [], held: 0, most: 0, no: false, known: false, on: [], later: 0, tap: -1e9 }, say = (s) => w.log.push([Math.round(performance.now()), s]);
  Date.now = () => now() + w.later;
  ['pointerup', 'touchend', 'click', 'keydown'].forEach((e) => window.addEventListener(e, (v) => { if (v.isTrusted) w.tap = performance.now(); }, true));
  const lock = { request: (kind) => { say('ask'); if (kind !== 'screen' || document.hidden || w.no || !(performance.now() - w.tap < 1000 || w.known)) { say('no'); return Promise.reject(new DOMException('Permission was denied', 'NotAllowedError')); }
    w.known = true; const l = new EventTarget(); l.released = false; w.on.push(l);
    l.release = async (why) => { if (l.released) return; l.released = true; w.on = w.on.filter((x) => x !== l); w.held--; say(why || 'off'); const e = new Event('release'); l.dispatchEvent(e); if (l.onrelease) l.onrelease(e); };
    w.held++; w.most = Math.max(w.most, w.held); say('on'); return Promise.resolve(l); } };
  w.take = () => w.on.slice().forEach((l) => l.release('taken'));
  w.hide = (on) => { Object.defineProperty(document, 'hidden', { value: on, configurable: true }); if (on) w.take(); document.dispatchEvent(new Event('visibilitychange')); };
  Object.defineProperty(navigator, 'wakeLock', { value: lock, configurable: true }); })();"""
LONGER = [line(INK, *[(.1 + .8 * (i % 2), .1 + .02 * i) for i in range(40)])]      # (about nine seconds of it)
SHORT = [line(VIOLET, (.1, .5), (.9, .5))]


def see(b, who=owner, way=PHONEWAY, before=None, **kw):
    def all_(s):
        if way:
            s.ctx.add_init_script(way)
        if before:
            before(s)
    return See(b, who, before=all_, **{**PHONE, **kw})


def log(pg):
    return [s for _, s in pg.evaluate("__wl.log")]


def until(pg, js, ms=6000, arg=None):
    """Whether it came to be so, by then."""
    try:
        pg.wait_for_function(js, arg=arg, polling=40, timeout=ms)
        return True
    except Exception:  # noqa: BLE001 -- said by the row
        return False


held = lambda pg, n=1, ms=6000: until(pg, "(n) => __wl.held === n", ms, n)  # noqa: E731


def rested(pg, ms):
    """What is asked and let go of in the next `ms`: nothing, where it is at peace. (A wait for what must not come.)"""
    n = len(log(pg))
    pg.wait_for_timeout(ms)
    return log(pg)[n:]


def touch(pg):
    """Somebody's touch on the page, on nothing in particular."""
    pg.evaluate("() => { if (!document.getElementById('nothing')) { const e = document.createElement('div'); e.id = 'nothing'; e.style.cssText = 'position:fixed;left:0;top:0;width:44px;height:44px;z-index:99999'; document.body.appendChild(e); } }")
    cdp = pg.context.new_cdp_session(pg)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 20, "y": 20}]})
    pg.wait_for_timeout(90)      # (a finger is down for a while: Playwright's own tap is not)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    cdp.detach()


def card(pid):
    return f'.post-card[data-post="{pid}"] .skribl-inline[data-skribl-id]'


def says(pg, q, what, ms=8000):
    return until(pg, "([q, s]) => { const p = document.querySelector(q)._skriblInline; return p && p.state().state " + what + "; }", ms, [q, 0])


def showing(pg, q):
    pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", q)
    pg.wait_for_timeout(200)


with sync_playwright() as pw:
    b = pw.chromium.launch()

    @part(1)
    def _():
        two, one = post("The second", lines=LONGER)[0], post("The first", lines=LONGER)[0]
        short = post("A short one", lines=SHORT)[0]
        s = see(b)
        pg = s.pg
        pg.goto(BASE + "/?feed=everyone")
        q, q2, q3 = card(one), card(two), card(short)
        showing(pg, q)
        here = until(pg, "() => !!window.SkriblAwake", 5000)
        check("a page of drawings nobody has pressed asks for nothing, and what will ask is there, once, before anybody presses", here and log(pg) == [] and s.files.count("awake.js") == 1, json.dumps([here, log(pg), s.files.count("awake.js")]))
        pg.locator(q).tap()
        on = held(pg) and says(pg, q, "=== 'playing'")
        check("pressed, the screen is asked for in the tap, and held while it plays", on and pg.evaluate("__wl.most") == 1, json.dumps(pg.evaluate("__wl.log")))
        quiet = rested(pg, 1200)
        check("...once, and then left alone", quiet == [] and pg.evaluate("__wl.held") == 1, json.dumps(quiet))
        pg.locator(q).tap()
        off = held(pg, 0, 700)
        pg.locator(q).tap()
        check("paused, it is let go of; going on, it is there again", off and held(pg), json.dumps(log(pg)))
        pg.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)")
        away = held(pg, 0, 1500)
        showing(pg, q)
        check("scrolled out of sight it is let go of, and back in sight, going on by itself, there again", away and held(pg) and says(pg, q, "=== 'playing'"), json.dumps(log(pg)))
        pg.evaluate("() => __wl.hide(true)")
        gone = rested(pg, 700)
        pg.evaluate("() => __wl.hide(false)")
        check("its page out of sight, the phone has taken it, and is asked for nothing; looked at again with the drawing still playing, it is there again", gone == [] and held(pg, 1, 1000), json.dumps([gone, log(pg)]))
        showing(pg, q2)
        pg.evaluate("(q) => { const p = document.querySelector(q)._skriblInline; if (p.state().state !== 'playing') p.play(); }", q)
        held(pg)
        n = len(log(pg))
        pg.locator(q2).tap()
        says(pg, q2, "=== 'playing'")
        pg.wait_for_timeout(600)
        between = log(pg)[n:]
        check("another pressed as one plays: the first stops, and the screen is never let go of in between, nor held twice", "off" not in between and pg.evaluate("[__wl.held, __wl.most]") == [1, 1] and says(pg, q, "!== 'playing'"), json.dumps(between))
        showing(pg, q3)
        held(pg, 0, 2000)
        pg.evaluate("(q) => { window.ENDED = 0; document.querySelector(q).addEventListener('skribl:ended', () => { ENDED = performance.now(); }); }", q3)
        pg.locator(q3).tap()
        held(pg)
        until(pg, "() => ENDED > 0", 8000)
        end = held(pg, 0, 1500)
        late = pg.evaluate("() => { const l = __wl.log.filter((x) => x[1] === 'off').pop(); return Math.round(l[0] - ENDED); }")
        check("...and watched to its end, it is let go of the moment it ends (a third of a second at most)", end and 0 <= late <= 340, json.dumps([late, log(pg)[-4:]]))
        s.close()
        s = see(b)
        pg = s.pg
        slow = Held(pg, "**/api/skribls/*")
        pg.goto(BASE + "/?feed=everyone")
        showing(pg, q)
        pg.locator(q).tap()
        pg.wait_for_timeout(2600)      # (longer than a tap is good for)
        gone = pg.evaluate("() => performance.now() - __wl.tap > 2000")
        early = log(pg)
        slow.go()
        on = says(pg, q, "=== 'playing'") and held(pg, 1, 1000)
        check("a drawing that takes its time to come: asked for in the tap, kept while it is on its way, and there as it plays", gone and early == ["ask", "on"] and on and log(pg)[:3] == ["ask", "on"], json.dumps([gone, early, log(pg)]))
        s.close()
        s = see(b)
        pg = s.pg
        pg.goto(BASE + "/?feed=everyone")
        showing(pg, q)
        until(pg, "() => !!window.SkriblAwake", 5000)
        pg.evaluate("(q) => document.querySelector(q).addEventListener('click', () => { const t = performance.now(); while (performance.now() - t < 1300); })", q)      # (after the player's own hearing of it)
        pg.locator(q).tap()
        on = held(pg, 1, 4000)
        check("...and on a phone too busy for more than a second, just as it is pressed: it had asked in the tap, and has it", on and log(pg) == ["ask", "on"], json.dumps(log(pg)))
        s.close()

    @part(2)
    def _():
        mine = [line(VIOLET, (.1, .86), (.9, .86))]
        pid = post("Anywhere")[0]      # (about three seconds of it, time enough to touch the page in)
        back = Asks(owner).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=mine)})["post"]
        pen = Pen(b)
        words = pen.write("Look up.\nIt is still there.", {"style": "skribl", "size": .09})
        pen.close()
        bloob = post("On its own", {**words, "front": "bloob"}, lines=[])[0]
        s = see(b)
        pg = s.pg
        said = {}
        for name, path, q in (("its own page", f"/p/{pid}", ".post-page .skribl-inline[data-skribl-id]"), ("a profile", "/@juno", card(pid)), ("two hands", f"/p/{back}", ".post-page .skribl-inline[data-skribl-id]")):
            pg.goto(BASE + path)
            showing(pg, q)
            until(pg, "(q) => document.querySelector(q)._skriblInline.state().state === 'playing'", 2500, q) if path.startswith("/p/") else None      # (a post's own page plays by itself)
            alone = pg.evaluate("(q) => document.querySelector(q)._skriblInline.state().state", q) == "playing"
            pg.wait_for_timeout(300)
            before = log(pg)
            touch(pg) if alone else pg.locator(q).first.tap()
            on = held(pg)
            pg.wait_for_function("(q) => { const s = document.querySelector(q)._skriblInline.state(); return s.loaded && s.state !== 'playing' && s.elapsedMs >= s.totalMs; }", arg=q, timeout=12000)
            said[name] = [alone, before, on, held(pg, 0, 700), pg.evaluate("__wl.most")]
        check("a profile, a post's own page, and a drawing with its draw-back, both of them: held from the press to the end, and not after; where it plays by itself, from the first touch (a phone says no until then)",
              said["a profile"] == [False, [], True, True, 1] and all(said[k] == [True, ["ask", "no"], True, True, 1] for k in ("its own page", "two hands")), json.dumps(said))
        pg.goto(BASE + "/?feed=everyone")
        q = f'.post-card[data-post="{bloob}"]'
        showing(pg, q)
        pg.locator(q + " .skribl-inline").first.tap()
        on = held(pg, 1, 8000)
        ended = held(pg, 0, 15000)
        check("words that write themselves: held while they do, and not once they are written", on and ended, json.dumps(log(pg)))
        s.close()
        s = see(b)
        pg = s.pg
        pid2 = post("In the feed", lines=LONGER)[0]
        pg.goto(BASE + f"/bloobtoob?show=everyone&start={pid2}")
        q = f'.wt-slide .post-card[data-post="{pid2}"] .skribl-inline[data-skribl-id]'
        playing = says(pg, q, "=== 'playing'", 12000)
        until(pg, "() => __wl.log.length > 0", 4000)
        pg.wait_for_timeout(700)
        cold = log(pg)
        touch(pg)
        check("BloobToob, where a drawing plays before anybody has touched the page: a phone says no to that, is asked no more, and gives it at the first touch, asked as the finger lifts and not before", playing and cold == ["ask", "no"] and held(pg, 1, 3000) and log(pg) == ["ask", "no", "ask", "on"], json.dumps([playing, cold, log(pg)]))
        s.close()

    @part(3)
    def _():
        sid = post("A link", lines=LONGER)[1]
        pen = Pen(b)
        words = pen.write("Look up.\nIt is still there.", {"style": "skribl", "size": .09})
        pen.close()
        front = post("Words in front", {**words, "front": "bloob"}, lines=SHORT)[1]
        s = see(b, None)
        pg = s.pg

        def opened(sid_):
            pg.goto(BASE + "/s/" + sid_)
            pg.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0")
            pg.wait_for_function("() => document.getElementById('playerPlayBtn').getClientRects().length > 0 && !document.body.classList.contains('player-pending')")
        opened(sid)
        before = log(pg), until(pg, "() => !!window.SkriblAwake", 5000)
        pg.locator("#playerPlayBtn").tap()
        on = held(pg)
        quiet = rested(pg, 900)
        pg.locator("#playerPlayBtn").tap()
        off = held(pg, 0, 700)
        pg.locator("#playerPlayBtn").tap()
        again = held(pg)
        check("a link's page: nothing before Play, held from it, let go of at a pause and there again after it", before == ([], True) and on and quiet == [] and off and again and pg.evaluate("__wl.most") == 1, json.dumps([before, on, quiet, off, again, log(pg)]))
        pg.evaluate("() => __skriblPlayerSeek(.97)")
        if pg.locator("#playerPlayBtn").get_attribute("aria-label") == "Play":
            pg.locator("#playerPlayBtn").tap()
        over = until(pg, "() => document.getElementById('playerPlayBtn').getAttribute('aria-label') === 'Play'", 8000)
        check("...and at its end", over and held(pg, 0, 700), json.dumps(log(pg)[-4:]))
        opened(sid)
        pg.locator("#playerRestartBtn").tap()
        check("...Restart pressed before Play ever was, the same", held(pg), json.dumps(log(pg)))
        s.close()
        s = see(b, None)
        pg = s.pg
        pg.goto(BASE + "/s/" + front)
        pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two], [data-skribl-name], [data-skribl-words]'); return t && t._two && t._two.words() && t._two.words().player && !document.getElementById('playerPlayBtn').disabled; }")
        before = log(pg)
        pg.locator("#playerPlayBtn").tap()
        on, over = held(pg), held(pg, 0, 15000)
        check("...and words in front of a drawing, writing themselves there", before == [] and on and over, json.dumps([before, log(pg)]))
        s.close()

    def draws(pg, sel):
        """A line, by a finger, on the paper."""
        r = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", sel)
        cdp = pg.context.new_cdp_session(pg)
        at = lambda k: {"x": r[0] + r[2] * (.2 + .6 * k), "y": r[1] + r[3] * .5}  # noqa: E731
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [at(0)]})
        for k in range(1, 13):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [at(k / 12)]})
            pg.wait_for_timeout(16)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

    def paper_tap(pg, sel):
        r = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
        pg.touchscreen.tap(*r)

    @part(4)
    def _():
        s = see(b, juno)
        pg = s.pg
        pg.goto(BASE + "/skribl-pad")
        pg.wait_for_function(waits.EDITOR_UP)
        here = until(pg, "() => !!window.SkriblAwake", 9000)
        draws(pg, "#canvas")
        pg.wait_for_timeout(500)
        check("the Pad: a line drawn asks for nothing (a finger keeps a phone awake, and a page left open goes dark)", here and log(pg) == [], json.dumps([here, log(pg)]))
        pg.evaluate("(p) => loadSkribl(p)", {k: v for k, v in drawing(lines=LONGER).items() if not k.startswith("thumb")})
        pg.wait_for_function("() => strokes.length > 500 && !document.getElementById('playWrap').hidden && document.getElementById('playBtn').getClientRects().length")
        pg.wait_for_timeout(300)
        pg.locator("#playBtn").tap()
        on = held(pg)
        paper_tap(pg, "#canvas")
        paused = until(pg, "() => document.body.classList.contains('playback-paused')", 2000)
        off = held(pg, 0, 700)
        paper_tap(pg, "#canvas")
        again = held(pg, 1, 1000)
        pg.locator("#playBtn").tap()
        stopped = held(pg, 0, 700)
        check("...its Play, a tap to pause, another to go on, and Stop: held, let go of, held, let go of", [on, paused, off, again, stopped] == [True] * 5, json.dumps([on, paused, off, again, stopped, log(pg)]))
        # (A post's player and a link's page pause as they are scrubbed, and are played again after it. The Pad plays on.)
        pg.locator("#playBtn").tap()
        held(pg)
        place = "() => +document.getElementById('playScrub').getAttribute('aria-valuenow')"
        until(pg, place + " > 22", 6000)
        r = pg.evaluate("() => { const r = document.getElementById('playScrub').getBoundingClientRect(); return [r.left + r.width * .04, r.top + r.height / 2]; }")
        pg.touchscreen.tap(*r)
        pg.wait_for_timeout(500)
        back = pg.evaluate(place)
        pg.evaluate("() => { __wl.later = 45 * 60000; }")
        kept = rested(pg, 900)
        check("...and taken back along its time line by hand, to see a part of it again, it is on its way and has not come round: three quarters of an hour with no touch, and it is held", back < 15 and kept == [] and pg.evaluate("__wl.held") == 1, json.dumps([back, kept, log(pg)[-4:]]))
        pg.locator("#playBtn").tap()
        held(pg, 0, 700)
        pg.evaluate("(p) => loadSkribl(p)", {k: v for k, v in drawing(lines=SHORT).items() if not k.startswith("thumb")})
        pg.wait_for_function("() => strokes.length > 5 && strokes.length < 100")
        pg.wait_for_timeout(300)
        pg.locator("#playBtn").tap()
        on, over = held(pg), until(pg, "() => document.getElementById('playBtn').getAttribute('aria-label') === 'Play'", 8000)
        check("...and its own end", on and over and held(pg, 0, 700), json.dumps(log(pg)[-4:]))
        s.close()

    PAGES = [{"strokes": [{"x": 200 + 40 * i + k * 6, "y": 200 + 30 * i, "t": k * 16, "color": INK, "size": 7, **({"start": True} if not k else {})} for k in range(20)], "strokeGroups": [20], "background": {"color": PAPER}} for i in range(4)]

    @part(5)
    def _():
        s = see(b, juno)
        pg = s.pg
        pg.goto(BASE + "/flip")
        pg.wait_for_function(waits.EDITOR_UP)
        here = until(pg, "() => !!window.SkriblAwake", 9000)
        pg.evaluate("(p) => { applyFlipDraftObject(p); }", {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 2, "frames": PAGES, "canvasSize": {"cssWidth": WIDE[0], "cssHeight": WIDE[1]}})
        pg.wait_for_function("() => frames.length === 4")
        pg.wait_for_timeout(300)
        before = log(pg)
        pg.locator("#play").tap()
        on = held(pg)
        paper_tap(pg, "#pad")
        paused = until(pg, "() => document.body.classList.contains('playback-paused')", 2000)
        off = held(pg, 0, 700)
        paper_tap(pg, "#pad")
        again = held(pg, 1, 1000)
        pg.locator("#play").tap()
        stopped = held(pg, 0, 700)
        check("Flip: nothing before its Play; then held, a pause, held, and Stop", here and before == [] and [on, paused, off, again, stopped] == [True] * 5, json.dumps([here, before, on, paused, off, again, stopped, log(pg)]))
        pg.locator("#play").tap()
        held(pg)
        pg.evaluate("() => { __wl.later = 11 * 60000; }")
        check("...which goes round until it is stopped: left alone for ten minutes it lets the screen go, and goes on", held(pg, 0, 4000) and pg.locator("#play").get_attribute("aria-label") == "Stop", json.dumps(log(pg)[-3:]))
        s.close()

    @part(6)
    def _():
        q_ = []
        round_, longer = post("Round and round", lines=SHORT)[0], post("A long one", lines=LONGER)[0]
        s = see(b)
        pg = s.pg
        pg.goto(BASE + "/?feed=everyone")
        q = card(round_)
        showing(pg, q)
        pg.evaluate("(q) => document.querySelector(q)._skriblInline.setLoop(true)", q)
        pg.locator(q).tap()
        held(pg)
        pg.wait_for_timeout(1500)      # (round more than once)
        pg.evaluate("() => { __wl.later = 9 * 60000; }")
        nine = rested(pg, 700)
        pg.evaluate("() => { __wl.later = 10.2 * 60000; }")
        ten = held(pg, 0, 3000)
        quiet = rested(pg, 1200)
        check("a drawing that goes round, with nobody there: held for ten minutes after the last touch and then let go of, for good, and it goes on going round", nine == [] and ten and quiet == [] and says(pg, q, "=== 'playing'"), json.dumps([nine, ten, quiet, log(pg)]))
        touch(pg)
        check("...and somebody's touch anywhere on the page has it again", held(pg, 1, 2000), json.dumps(log(pg)))
        s.close()
        s = see(b)
        pg = s.pg
        pg.goto(BASE + "/?feed=everyone")
        q = card(longer)
        showing(pg, q)
        pg.locator(q).tap()
        held(pg)
        pg.wait_for_timeout(700)
        pg.evaluate("() => { __wl.later = 45 * 60000; }")
        kept = rested(pg, 1500)
        check("one that is still on its first way through keeps it, however long that is: three quarters of an hour with no touch", kept == [] and pg.evaluate("__wl.held") == 1 and says(pg, q, "=== 'playing'"), json.dumps([kept, log(pg)]))
        s.close()

    @part(7)
    def _():
        pid = post("Whatever the phone says", lines=LONGER)[0]
        q = card(pid)

        def plays(way=PHONEWAY, before=None):
            s_ = see(b, way=way, before=before)
            s_.pg.goto(BASE + "/?feed=everyone")
            showing(s_.pg, q)
            return s_
        s = plays(PHONEWAY + "__wl.no = true;")
        pg = s.pg
        TELLS = "() => [...document.querySelectorAll('[role=status], [role=alert], [aria-live]')].filter((e) => e.getClientRects().length).map((e) => e.textContent.trim()).filter(Boolean)"
        told = pg.evaluate(TELLS)
        pg.locator(q).tap()
        on = says(pg, q, "=== 'playing'")
        until(pg, "() => __wl.log.length > 1", 4000)
        pg.wait_for_timeout(1500)
        asked = log(pg).count("ask")
        said = [x for x in pg.evaluate(TELLS) if x not in told]
        pg.evaluate("() => { __wl.no = false; }")
        touch(pg)
        check("a phone that says no: the drawing plays as ever, nothing is said, it is not asked over and over, and it is asked again at the next touch", on and 1 <= asked <= 2 and said == [] and held(pg, 1, 2000), json.dumps([on, asked, said, log(pg)]))
        pg.evaluate("() => { __wl.take(); __wl.no = true; }")
        left = rested(pg, 1200)
        check("one that takes it back with the page in sight, its battery low, is left alone until then", left == [], json.dumps(left))
        s.close()
        s = plays("Object.defineProperty(navigator, 'wakeLock', { value: undefined, configurable: true });")
        s.pg.locator(q).tap()
        none = says(s.pg, q, "=== 'playing'")
        s.close()
        s = plays(before=lambda s_: s_.pg.route("**/awake.js*", lambda r: r.abort()))
        s.pg.locator(q).tap()
        lost = says(s.pg, q, "=== 'playing'") and log(s.pg) == []
        s.pg.locator(q).tap()
        lost = lost and says(s.pg, q, "=== 'paused'")
        s.close()
        check("a browser with no such thing, or one where the file never came, plays and pauses as it did", none and lost, json.dumps([none, lost]))
        s = plays(before=lambda s_: s_.pg.route("**/api/skribls/*", lambda r: r.abort()))
        s.pg.locator(q).tap()
        off = until(s.pg, "() => __wl.log.some((x) => x[1] === 'off')", 6000)
        check("a drawing that never comes is not waited for with the screen on", off and log(s.pg) == ["ask", "on", "off"] and rested(s.pg, 700) == [], json.dumps(log(s.pg)))
        s.close()

    @part(8)
    def _():
        pid = post("An example", lines=LONGER)[0]
        s = see(b)
        pg = s.pg
        pg.goto(BASE + "/?feed=everyone")
        q = card(pid)
        showing(pg, q)
        touch(pg)
        pg.evaluate("(q) => { const p = document.querySelector(q)._skriblInline; p.ambient = true; p.play(); }", q)
        on = says(pg, q, "=== 'playing'")
        check("an example that plays by itself beside what somebody reads asks for nothing", on and rested(pg, 900) == [] and log(pg) == [], json.dumps([on, log(pg)]))
        s.close()

    b.close()

R.end(9)
