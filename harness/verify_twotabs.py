#!/usr/bin/env python3
"""One drawing open in two tabs: nothing one tab does loses what the other still shows.

Found by the second cold read of the two-tabs photo fix (Dec 25), older than
that fix, and a whole drawing each time. Tab A draws D. Tab B opens the editor
and has D too, as the newest copy. In B: New Skribl, then another drawing. A is
closed, untouched. The one copy both editors keep is B's new drawing, A had
nothing new to write and left the newest alone (the rule that stops a closing
tab making its older drawing the newest), and D was nowhere, though it had been
on A's screen until that moment.

Now a tab asks, as it closes with nothing new, whether anything of its drawing
is still in the newest copy; when nothing is, its drawing waits beside it, as
one another tab wrote over always has, and the next visit offers it
(lib/othertab.js aside). And it asks at once when another tab lets the drawing
go, since a tab the browser throws away says nothing as it goes.

Driven through the real Pad and the real Flip, two tabs of one browser, the
buttons a person presses:

  1. THE LOSS, as it was found: New in one and another drawn there, the other
     closed untouched. It waits, whole; the next visit opens the newest and
     offers it, and Open it brings every line back.
  2. A TAB THE BROWSER THROWS AWAY (its page crashed: no last word). It was kept
     the moment the other tab let it go. AND ONE ALREADY ASLEEP, which hears
     nothing and says nothing: the tab that lets the drawing go sets it aside
     for it, by each door; and that copy goes again when New is undone.
  3. NOTHING IS ASKED WHERE NOTHING IS LOST: the other tab drew on with it; New
     was undone; it was posted, or saved in Drafts, before the other tab began
     again; the first tab closed before New was pressed in the second; a tab
     that never held a drawing.
  4. THE OTHER DOORS a drawing goes out by in the second tab: a file opened over
     it; Clear, and another drawn; every line undone, and another drawn.
  5. WITH ITS PHOTO (the Pad): it waits naming its own photo's key, the next
     page's tidying leaves those bytes, and it comes back over its photo.
  6. THE RULE ITSELF, asked of the module with copies made for it.
  7. TOLD LATE (Dec 28). What one tab saves another is told a moment after, and a
     tab closed inside that moment closes as if the newest copy were still its
     own: it wrote its older drawing over the other's. A line, or a word, saved
     in the other just before is kept beside it, at once, and is offered.

TWO FILES, so each stays well inside the ten minutes a suite is given: this one
runs the Pad and the rule (5 and 6), verify_twotabs2.py the same sections on
Flip. TWOTABS_PART=<n>[,<m>] runs those sections only (3a, 3b and 3c a third of
the third each), TWOTABS_ED=Pad or Flip that editor from either (calibration).
"""
import json
import os
import struct
import sys
import zlib

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that two tabs keep each other's drawings.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
ONLY = {x.strip() for x in os.environ.get("TWOTABS_PART", "").split(",") if x.strip()}
WHICH = os.environ.get("TWOTABS_ED") or os.environ.get("TWOTABS_HALF", "Pad")
part = lambda *n: not ONLY or any(str(x) in ONLY for x in n)  # noqa: E731

ED = {
    "Pad": {"path": "/skribl-pad", "canvas": "#canvas", "key": "skribl_autosave_v1", "boot": "pad", "menu": "#menuBtn",
            "start": "#clearMenuItem", "kept": "() => draftIsDurable()", "undo": "#undoBtn", "clear": "#clearDrawerBtn", "say": "#toast",
            "lines": "() => strokes.filter(p => p.start).map(p => Math.round(+p.x.toFixed(2)) + ',' + Math.round(+p.y.toFixed(2)))"},
    "Flip": {"path": "/flip", "canvas": "#pad", "key": "skribl_flip_autosave_v1", "boot": "flip", "menu": "#moreBtn",
             "start": "#miClearAll", "kept": "() => !_flipDirty", "undo": "#undo", "clear": "#clear", "say": "#flipChip",
             "lines": "() => frames.flatMap(f => f.strokes).filter(p => p.start).map(p => Math.round(+p.x.toFixed(2)) + ',' + Math.round(+p.y.toFixed(2)))"},
}
# What the browser keeps of one editor: the newest copy and each one waiting, as the lines each holds (where each begins).
COPIES = """(k) => { const lines = (t) => { try { const d = JSON.parse(t);
      const pts = d.frames ? d.frames.flatMap(f => f.strokes || []) : (d.strokes || []);
      return pts.filter(p => p.start).map(p => Math.round(+p.x.toFixed(2)) + ',' + Math.round(+p.y.toFixed(2))); } catch (e) { return ['unreadable']; } };
  const slot = localStorage.getItem(k);
  return { slot: slot ? lines(slot) : null,
           waiting: Object.keys(localStorage).filter(x => x.startsWith(k + ':waiting:')).sort().map(x => lines(JSON.parse(localStorage.getItem(x)).data)) }; }"""
# A TAB ASLEEP hears nothing and says nothing, as a phone's in the background does: from `window.__asleep` on, no
# listener of its page is called (its storage, its pagehide, its channel's messages), so closing it is its being thrown
# away. (This browser would not put one to sleep when asked: the debugger's freeze left the page answering.)
SLEEPER = """(() => { const add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, fn, o) {
    if (typeof fn !== 'function' || !/^(storage|pagehide|pageshow|visibilitychange|message)$/.test(type)) return add.call(this, type, fn, o);
    return add.call(this, type, function (e) { if (!window.__asleep) return fn.call(this, e); }, o); };
  const d = Object.getOwnPropertyDescriptor(BroadcastChannel.prototype, 'onmessage');
  Object.defineProperty(BroadcastChannel.prototype, 'onmessage', { configurable: true, get: d.get, set(fn) { d.set.call(this, (e) => { if (!window.__asleep) fn.call(this, e); }); } }); })()"""
# A TAB THAT HAS NOT BEEN TOLD YET: it goes on reading the newest copy, and who wrote it, as they were when this was asked, until it writes them itself.
LATE = """(k) => { const was = { [k]: localStorage.getItem(k), [k + ':owner']: localStorage.getItem(k + ':owner') }, S = Storage.prototype, get = S.getItem, set = S.setItem;
  S.getItem = function (n) { return n in was ? was[n] : get.call(this, n); };
  S.setItem = function (n, v) { if (n in was) was[n] = String(v); return set.call(this, n, v); }; }"""
# ...and the words on the back of each copy, the newest first.
WORDS = """(k) => { const said = (t) => { const d = JSON.parse(t); return d && d.bloob ? d.bloob.text : null; };
  return [said(localStorage.getItem(k))].concat(Object.keys(localStorage).filter(x => x.startsWith(k + ':waiting:')).sort().map(x => said(JSON.parse(localStorage.getItem(x)).data))); }"""
OWNER = "(k) => { try { return JSON.parse(localStorage.getItem(k + ':owner')).w; } catch (e) { return null; } }"
BAR = "() => [...document.querySelectorAll('.othertab')].some(b => !b.hidden)"


def png(rgb, w=48, h=36):
    """A real PNG of one colour, so a row can say which photo it is."""
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def until(pg, question, arg=None, timeout=10000):
    """Wait until the page says yes; False if it never does, and the row then says what is there."""
    try:
        pg.wait_for_function(question, arg=arg, timeout=timeout)
        return True
    except Exception:  # noqa: BLE001 -- a wait that raised would stop the suite at the first thing a broken build did not do
        return False


class Tab:
    """One tab of one editor, and what a person does in it."""

    def __init__(self, ctx, ed, url=None):
        self.ed, self.e = ed, ED[ed]
        self.pg = ctx.new_page()
        self.errs = []
        self.pg.on("pageerror", lambda x: self.errs.append(str(x)[:160]))
        self.pg.set_viewport_size({"width": 1100, "height": 860})
        self.pg.goto(BASE + (url or self.e["path"]), wait_until="load")
        until(self.pg, f"() => window.__skriblBoot && window.__skriblBoot.{self.e['boot']} && !!window.SkriblOtherTab", timeout=20000)
        self.pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

    def line(self, dx, dy=0):
        bx = self.pg.locator(self.e["canvas"]).bounding_box()
        x, y = bx["x"] + bx["width"] / 2 + dx, bx["y"] + bx["height"] / 2 + dy
        n = len(self.lines())
        if self.ed == "Pad" and self.pg.evaluate("() => finishedRecording && !recording"):
            self.pg.click("#addTakePill")      # a finished take goes on from the canvas's own pill
            until(self.pg, "() => recording", timeout=4000)
        self.pg.mouse.move(x, y)
        self.pg.mouse.down()
        for k in range(12):
            self.pg.mouse.move(x + k * 5, y + (k % 5) * 4)
        self.pg.mouse.up()
        until(self.pg, f"(n) => ({self.e['lines']})().length === n", arg=n + 1, timeout=3000)
        return self

    def done(self):
        """The Pad's take is finished, as Done does (New Skribl's Start and Clear wait for it)."""
        if self.ed == "Pad" and self.pg.evaluate("() => recording"):
            self.pg.click("#recordBtn")
            until(self.pg, "() => !recording", timeout=4000)
        return self

    def lines(self):
        return self.pg.evaluate(self.e["lines"])

    def kept(self):
        until(self.pg, self.e["kept"], timeout=8000)
        return self

    def copies(self):
        return self.pg.evaluate(COPIES, self.e["key"])

    def new(self):
        """New Skribl, from its page in the menu: Start."""
        self.done()
        self.pg.click(self.e["menu"])
        until(self.pg, "() => { const t = document.getElementById('menuNewTile'); return t && t.offsetParent; }", timeout=4000)
        self.pg.click("#menuNewTile")
        self.pg.wait_for_timeout(350)
        self.pg.click(self.e["start"])
        until(self.pg, f"() => ({self.e['lines']})().length === 0", timeout=5000)
        return self

    def say(self):
        """The button beside what the editor just said (Undo), pressed where it is painted."""
        at = self.pg.evaluate("""(s) => { const a = document.querySelector(s + ' .toast-action'); if (!a) return null;
          const r = a.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, a.textContent.trim()]; }""", self.e["say"])
        if at:
            self.pg.mouse.click(at[0], at[1])
        return at and at[2]

    def close(self):
        self.pg.close()


def shared(b, ed, before=None, asleep=False, url=None):
    """One drawing in two tabs: A draws it (`before`: something more, first), B opens the editor and has it, and its own
    copy is written. `asleep`: A is asleep as B opens, so its roll call goes unanswered, and awake again after."""
    ctx = b.new_context()
    ctx.add_init_script(SLEEPER)
    a = Tab(ctx, ed)
    a.line(-160).line(-150, 70).done().kept()
    if before:
        before(a)
    d = a.lines()
    sleep(a, asleep)
    was = a.pg.evaluate(OWNER, a.e["key"])
    t = Tab(ctx, ed, url and url())
    if before is not post or ed == "Flip":      # (posted from the Pad, nothing is kept: the second opens blank)
        until(t.pg, f"(n) => ({t.e['lines']})().length === n", arg=len(d))
        until(t.pg, f"([k, was]) => ({OWNER})(k) !== was", arg=[t.e["key"], was])
    t.pg.wait_for_timeout(350)      # the roll call has had its answer, or none
    sleep(a, False)
    return ctx, a, t, d


def sleep(tab, on=True):
    tab.pg.evaluate("(on) => { window.__asleep = on; }", on)


def clear(t):
    """The drawer's Clear drawing (Flip: Clear all pages), both its taps."""
    t.done()
    t.pg.evaluate("(s) => { const c = document.querySelector(s); c.click(); c.click(); }", t.e["clear"])
    until(t.pg, f"() => ({t.e['lines']})().length === 0", timeout=4000)


def undo_all(t):
    """Undo, until nothing is left. What is left."""
    for _ in range(6):
        if t.lines():
            t.pg.evaluate("(s) => document.querySelector(s).click()", t.e["undo"])
            t.pg.wait_for_timeout(250)
    return t.lines()


def post(t):
    """Posted, by the sheet's own button, and the sheet put away. True once it says so."""
    t.done()
    t.pg.click("#postBtn")
    until(t.pg, "() => { const b = document.getElementById('postSubmitBtn'); return b && b.offsetParent && !b.disabled; }", timeout=6000)
    t.pg.click("#postSubmitBtn")
    ok = until(t.pg, "() => { const w = document.getElementById('postWatchBtn'); return w && w.offsetParent; }", timeout=20000)
    t.pg.keyboard.press("Escape")
    t.pg.wait_for_timeout(600)
    return ok


def file_it(t):
    """Saved in Drafts, as the menu's Save saves it. How many are there."""
    t.pg.evaluate("() => Promise.resolve(window.SkriblSavedDrafts.save()).then(() => true, (e) => String(e))")
    return t.pg.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.length)")


def another_file(b, ed, autosave=False):
    """A .skribl file with one line in it, made by the editor itself (`autosave`: its kept copy instead), and where that line begins."""
    ctx = b.new_context()
    f = Tab(ctx, ed)
    f.line(120, -60).done().kept()
    text = f.pg.evaluate("(k) => localStorage.getItem(k)", f.e["key"]) if autosave else f.pg.evaluate(
        "() => JSON.stringify(serializeSkribl({ draft: true }))" if ed == "Pad" else "() => JSON.stringify(serializeFlip())")
    want = f.lines()
    ctx.close()
    return text, want


def early(t):
    """The drawing on this canvas as it was after its first line, as a .skribl file somebody kept then."""
    return t.pg.evaluate("""() => { const d = %s, f = d.frames[0], n = f.strokes.findIndex((p, i) => i && p.start);
      f.strokes = f.strokes.slice(0, n); if (f.strokeGroups) f.strokeGroups = [n]; return JSON.stringify(d); }"""
                         % ("serializeSkribl({ draft: true })" if t.ed == "Pad" else "serializeFlip()"))


def open_file(t, text, want):
    t.pg.set_input_files("#draftInput", {"name": "another.skribl", "mimeType": "application/json", "buffer": text.encode()})
    until(t.pg, f"(w) => JSON.stringify(({t.e['lines']})()) === JSON.stringify(w)", arg=want, timeout=8000)


def visit(ctx, ed):
    """The next visit: the newest opens, and what waits is offered once the roll call has had its answer."""
    c = Tab(ctx, ed)
    c.asked = until(c.pg, BAR, timeout=1500)
    return c


def open_it(c):
    with c.pg.expect_navigation(wait_until="load", timeout=30000):
        c.pg.click(".othertab-open")
    until(c.pg, f"() => window.__skriblBoot && window.__skriblBoot.{c.e['boot']} && ({c.e['lines']})().length > 0", timeout=20000)


def crash(tab):
    """The tab's page dies where it stands, as one the browser throws away does: no pagehide, no flush. (Its own debug
    address: the page's process goes at once, and the call comes back saying so.)"""
    try:
        tab.pg.goto("chrome://crash", timeout=4000)
    except Exception:  # noqa: BLE001 -- the page it would answer from is gone
        pass


with sync_playwright() as p:
    b = p.chromium.launch()
    for ed in ED:
        if WHICH != ed:
            continue

        if part(1):
            print(f"\nTWO TABS 1 -- {ed}: New in one tab, the other closed untouched")
            ctx, a, t, d = shared(b, ed)
            t.new().line(80).done().kept()
            e = t.lines()
            a.close()
            st = t.copies()
            check(f"{ed}: one drawing open in two tabs, New in one and another drawn there, the other closed untouched: it waits beside"
                  " the newest, whole", len(d) == 2 and e != d and st["slot"] == e and st["waiting"] == [d], f"it was {d}; kept {st}")
            t.close()
            c = visit(ctx, ed)
            first = c.lines()
            back = left = None
            if c.asked:
                open_it(c)
                back = c.lines()
                left = [c.pg.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.length)"), c.copies()["waiting"]]
            check(f"{ed}: ...the next visit opens the newest and offers it, and Open it brings every line of it back; the newest is in Drafts,"
                  " and waits nowhere", first == e and c.asked and back == d and left == [1, []], f"opened {first}, asked {c.asked}, then {back}; in Drafts and waiting {left}")
            check(f"{ed}: ...no page errors", not (a.errs or t.errs or c.errs), str((a.errs + t.errs + c.errs)[:3]))
            ctx.close()

        if part(2):
            print(f"\nTWO TABS 2 -- {ed}: a tab the browser throws away")
            ctx, a, t, d = shared(b, ed)
            t.new()
            until(t.pg, "(k) => Object.keys(localStorage).some(x => x.startsWith(k + ':waiting:'))", arg=t.e["key"], timeout=4000)
            st = t.copies()
            check(f"{ed}: the moment one tab lets the drawing go, the other, still open, keeps it beside", st["waiting"] == [d], f"it was {d}; kept {st}")
            crash(a)
            t.line(80).done().kept()
            e = t.lines()
            t.close()
            c = visit(ctx, ed)
            back = None
            if c.asked:
                open_it(c)
                back = c.lines()
            check(f"{ed}: ...so a tab thrown away with no last word loses nothing: the next visit offers it, whole",
                  c.asked and back == d, f"newest {e}, asked {c.asked}, then {back}")
            ctx.close()
            # Never heard from, and awake: it hears for itself.
            ctx, a, t, d = shared(b, ed, asleep=True)
            t.new()
            until(t.pg, "(k) => Object.keys(localStorage).some(x => x.startsWith(k + ':waiting:'))", arg=t.e["key"], timeout=4000)
            st = t.copies()
            check(f"{ed}: a tab that did not answer as the other opened hears the drawing go for itself, and keeps it", st["waiting"] == [d], str(st))
            ctx.close()
            # Asleep already: nothing of its page runs, by each door the drawing goes out by.
            text, want = another_file(b, ed)
            doors = {"New": lambda t: t.new(), "Clear, and another drawn at once": lambda t: (clear(t), t.line(80)),
                     "a file opened": lambda t: open_file(t, text, want),
                     "an early version of it opened from a file": lambda t: (open_file(t, early(t), t.lines()[:1]), t.pg.wait_for_timeout(1300), t.kept()),
                     "every line undone, and another drawn": lambda t: (undo_all(t), t.line(80).done().kept()),
                     "drawn on, then New": lambda t: (t.line(80).done().kept(), t.new())}
            got = {}
            for how, go in doors.items():
                ctx, a, t, d = shared(b, ed)
                sleep(a)
                go(t)
                got[how] = t.copies()["waiting"] == [d]
                a.close()
                ctx.close()
            check(f"{ed}: a tab asleep hears nothing: the tab that lets the drawing go sets it aside for it, as it shows it, by each door",
                  all(got.values()), json.dumps(got))
            # What the sleeping one drew on itself waits already, and is not written over with what the other opened.
            ctx, a, t, d = shared(b, ed)
            a.line(-40, -80).done().kept()
            mine = a.lines()
            t.line(80).done().kept()
            sleep(a)
            t.new()
            st = t.copies()
            check(f"{ed}: drawn on in both, the first then asleep, and New in the second: the first's own waits, its last line in it",
                  len(mine) == 3 and st["waiting"] == [mine], f"it was {mine}; {st}")
            ctx.close()
            # Three tabs, each opened from the one before: let go in the last, it waits for the second; let go there, for the first.
            ctx, a, t, d = shared(b, ed)
            sleep(a)
            u = Tab(ctx, ed)
            until(u.pg, f"(n) => ({u.e['lines']})().length === n", arg=len(d))
            u.pg.wait_for_timeout(700)
            u.new().line(80).done().kept()
            one_ = t.copies()["waiting"]
            t.new()
            t.pg.wait_for_timeout(1300)      # (Flip lets its own copy go as it next saves)
            st = t.kept().copies()
            check(f"{ed}: three tabs, the first asleep, and New in the last and then in the second: it waits for the first",
                  one_ == [d] and st["slot"] == u.lines() and st["waiting"] == [d], f"it was {d}; first {one_}, then {st}")
            ctx.close()
            # ...and New undone, that copy is one too many: the next visit drops it and asks nothing.
            ctx, a, t, d = shared(b, ed)
            sleep(a)
            t.new()
            aside = t.copies()["waiting"]
            t.say()
            until(t.pg, f"(n) => ({t.e['lines']})().length === n", arg=len(d), timeout=5000)
            t.pg.wait_for_timeout(1300)
            t.kept()
            a.close()
            t.close()
            c = visit(ctx, ed)
            st = c.copies()
            check(f"{ed}: ...and New undone, the copy set aside is dropped at the next visit, which asks nothing",
                  aside == [d] and st["slot"] == d and st["waiting"] == [] and not c.asked, f"set aside {aside}, then {st}, asked {c.asked}")
            ctx.close()

        if part(3, "3a"):
            print(f"\nTWO TABS 3a -- {ed}: nothing asked where nothing is lost: drawn on, New undone")
            # The other tab draws on with it.
            ctx, a, t, d = shared(b, ed)
            t.line(80).done().kept()
            e = t.lines()
            a.close()
            st = t.copies()
            t.close()
            c = visit(ctx, ed)
            check(f"{ed}: the other tab drew on with it: closing this one keeps nothing more, and nothing is asked",
                  len(e) == 3 and st["slot"] == e and st["waiting"] == [] and not c.asked and c.lines() == e, f"{st}, asked {c.asked}")
            ctx.close()
            # Drawn on in both: each has a line the other has not, and both are kept, as they always were.
            ctx, a, t, d = shared(b, ed)
            a.line(-40, -80).done().kept()
            mine = a.lines()
            t.line(80).done().kept()
            e = t.lines()
            a.close()
            st = t.copies()
            check(f"{ed}: drawn on in both tabs: the newest, and the other's waiting with the line only it has",
                  len(mine) == 3 and len(e) == 3 and st == {"slot": e, "waiting": [mine]}, f"{st}")
            ctx.close()
            # The first tab's the newest again, and New in the second: nothing of the first's is copied.
            ctx, a, t, d = shared(b, ed)
            a.line(-40, -80).done().kept()
            mine = a.lines()
            t.new()
            t.pg.wait_for_timeout(1300)
            st = t.copies()
            check(f"{ed}: the first tab drew on, and New in the second: the first's is the newest, kept once",
                  st == {"slot": mine, "waiting": []}, f"{st}")
            ctx.close()
            # New, and Undo.
            ctx, a, t, d = shared(b, ed)
            t.new()
            t.pg.wait_for_timeout(1300)      # the cleared state is written, and the other tab has answered it
            pressed = t.say()
            until(t.pg, f"(n) => ({t.e['lines']})().length === n", arg=len(d), timeout=5000)
            t.pg.wait_for_timeout(1300)
            t.kept()
            a.close()
            st = t.copies()
            t.close()
            c = visit(ctx, ed)
            check(f"{ed}: New undone in the other tab: one drawing again, kept once, and nothing is asked",
                  pressed == "Undo" and st["slot"] == d and st["waiting"] == [] and not c.asked, f"pressed {pressed!r}, {st}, asked {c.asked}")
            ctx.close()

        if part(3, "3b"):
            print(f"\nTWO TABS 3b -- {ed}: nothing asked where nothing is lost: posted, in Drafts, another opened over it")
            # Posted: from the other tab, as it was or drawn on there first; or from this one, before the other opened.
            got = {}
            for how in ("from the other tab", "drawn on there first", "from this one"):
                ctx, a, t, d = shared(b, ed, before=post if how == "from this one" else None)
                if how == "drawn on there first":
                    t.line(-40, -80)
                posted = how == "from this one" or post(t)
                t.new().line(80).done().kept()
                e = t.lines()
                a.close()
                st = t.copies()
                got[how] = [bool(posted), st["slot"] == e, st["waiting"]]
                ctx.close()
            check(f"{ed}: posted, and another begun in the other tab: the posted one is not kept again, whichever tab posted it",
                  all(v == [True, True, []] for v in got.values()), json.dumps(got))
            # Saved in Drafts, then another begun: from the other tab, the first awake, and asleep; or by this one, before the other opened.
            got = {}
            for how in ("awake", "asleep", "by itself"):
                ctx, a, t, d = shared(b, ed, before=file_it if how == "by itself" else None)
                kept_n = t.pg.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.length)") if how == "by itself" else file_it(t)
                sleep(a, how == "asleep")
                t.new().line(80).done().kept()
                e = t.lines()
                a.close()
                st = t.copies()
                got[how] = [kept_n, st["slot"] == e, st["waiting"]]
                ctx.close()
            check(f"{ed}: saved in Drafts, and another begun in the other tab: it is not kept a second time, whichever tab saved it, the first awake or asleep",
                  all(v == [1, True, []] for v in got.values()), json.dumps(got))
            if ed == "Pad":
                # A line drawn while a save to Drafts is on its way is not in Drafts, and nothing says it is.
                ctx, a, t, d = shared(b, ed)
                said = t.pg.evaluate("""async (k) => { const S = window.SkriblDraftStore, put = S.put; S.put = function () { return new Promise(r => setTimeout(r, 700)).then(() => put.apply(S, arguments)); };
                  window.__saving = Promise.resolve(window.SkriblSavedDrafts.save()); return localStorage.getItem(k + ':done'); }""", t.e["key"])
                t.line(-40, -80)
                n = t.pg.evaluate("() => window.__saving.then(() => window.SkriblSavedDrafts.list()).then(l => l.length)")
                after = t.pg.evaluate("(k) => localStorage.getItem(k + ':done')", t.e["key"])
                check("Pad: a line drawn while a save to Drafts is on its way is not said to be kept there", n == 1 and len(t.lines()) == 3 and not said and not after,
                      f"drafts {n}, lines {len(t.lines())}, said {said}, then {after}")
                ctx.close()
            # A drawing waits, and Open it in the second tab puts it in this one's place: this one is in Drafts, or waits itself, once.
            text = another_file(b, ed, autosave=True)[0]
            saved_text, saved_lines = another_file(b, ed)
            got = {}
            for how in ("in Drafts", "Drafts would not", "a draft opened"):
                file_first = how == "a draft opened"
                plant = "([k, d]) => localStorage.setItem(k + ':waiting:zz', JSON.stringify({ w: 'zz', at: Date.now() - 6e4, data: d }))"
                keep = """([kind, d]) => SkriblSavedDrafts.keep(kind, 'Another', JSON.parse(d)).then(() => SkriblSavedDrafts.list()).then(l => l[0].id)"""
                at = {}

                def first(x):
                    if file_first:
                        at["url"] = f"{x.e['path']}?draft={x.pg.evaluate(keep, [ed.lower(), saved_text])}"
                    else:
                        x.pg.evaluate(plant, [x.e["key"], text])
                ctx, a, t, d = shared(b, ed, before=first, url=lambda: at.get("url"))
                until(t.pg, BAR, timeout=3000)
                if how == "Drafts would not":
                    t.pg.evaluate("() => { window.SkriblSavedDrafts.keepShown = () => Promise.resolve(false); }")
                if file_first:
                    t.pg.click(".sdrafts-ask .othertab-open")
                    until(t.pg, f"(w) => JSON.stringify(({t.e['lines']})()) === JSON.stringify(w)", arg=saved_lines, timeout=8000)
                    t.pg.wait_for_timeout(500)
                    t.kept()
                else:
                    open_it(t)
                drafts = t.pg.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.length)")
                sleep(a, how == "Drafts would not")      # (awake, a second copy of its own beside the one the other tab left is a tab's own to make)
                a.close()
                got[how] = [drafts, t.copies()["waiting"] == ([d] if how == "Drafts would not" else []), t.lines() != d]
                ctx.close()
            check(f"{ed}: another opened over it in the other tab (Open it, a draft): it is in Drafts, or waits where Drafts would not have it, once",
                  got == {"in Drafts": [1, True, True], "Drafts would not": [0, True, True], "a draft opened": [2, True, True]}, json.dumps(got))

        if part(3, "3c"):
            print(f"\nTWO TABS 3c -- {ed}: nothing asked where nothing is lost: closed first, waiting already, never a drawing")
            # Closed first, then New: the everyday way round.
            ctx, a, t, d = shared(b, ed)
            a.close()
            t.pg.wait_for_timeout(300)
            t.new()
            left = t.copies()["waiting"]
            t.line(80).done().kept()
            t.close()
            c = visit(ctx, ed)
            check(f"{ed}: the first tab closed, then New in the second: thrown away as it was asked to be, and nothing is asked",
                  left == [] and not c.asked, f"waiting {left}, asked {c.asked}")
            ctx.close()
            # Three tabs, and two still show it as the third lets it go: one question, not two.
            ctx, a, t, d = shared(b, ed)
            u = Tab(ctx, ed)
            until(u.pg, f"(n) => ({u.e['lines']})().length === n", arg=len(d))
            u.pg.wait_for_timeout(700)
            u.new()
            u.pg.wait_for_timeout(300)
            u.line(80).done().kept()
            for x in (a, t, u):
                x.close()
            c = visit(ctx, ed)
            st = c.copies()
            check(f"{ed}: two tabs still showing it as a third begins another: it waits once, and is asked about once",
                  c.asked and st["waiting"] == [d], f"asked {c.asked}, {st}")
            ctx.close()
            # It waits already, under the name of a tab that had opened it and gone (the everyday way: a third tab's save moved it).
            got = {}
            for how in ("the first closed", "the first still open"):
                ctx = b.new_context()
                a, t = Tab(ctx, ed), Tab(ctx, ed)
                a.line(-160).line(-150, 70).done().kept()
                d = a.lines()
                u = Tab(ctx, ed)
                until(u.pg, f"(n) => ({u.e['lines']})().length === n", arg=len(d))
                u.pg.wait_for_timeout(700)
                u.close()
                t.line(80).done().kept()
                left = t.copies()["waiting"]
                if how == "the first closed":
                    a.close()
                t.close()
                c = visit(ctx, ed)
                st = c.copies()["waiting"]
                if c.asked:
                    c.pg.click(".othertab-later")
                    until(c.pg, f"() => !({BAR})()", timeout=4000)
                if how == "the first still open":
                    a.close()
                got[how] = [left == [d], st == [d], c.asked, c.copies()["waiting"], c.pg.evaluate("() => window.SkriblSavedDrafts.list().then(l => l.length)")]
                ctx.close()
            check(f"{ed}: it waits already, left by a tab that had opened it and gone: once, asked about once, and kept for later it is not kept again",
                  all(v == [True, True, True, [], 1] for v in got.values()), json.dumps(got))
            # A tab that never held a drawing.
            ctx = b.new_context()
            a, t = Tab(ctx, ed), Tab(ctx, ed)
            t.line(80).done().kept()
            e = t.lines()
            a.close()
            st = t.copies()
            check(f"{ed}: a tab that never held a drawing leaves nothing behind", st["slot"] == e and st["waiting"] == [], str(st))
            ctx.close()

        if part(4):
            print(f"\nTWO TABS 4 -- {ed}: the other doors a drawing goes out by")
            # A file opened over it.
            ctx, a, t, d = shared(b, ed)
            text, want = another_file(b, ed)
            open_file(t, text, want)
            t.pg.wait_for_timeout(500)
            t.kept()
            opened = t.lines()
            a.close()
            st = t.copies()
            check(f"{ed}: a file opened over it in the other tab: it waits, whole", opened == want and st["slot"] == want and st["waiting"] == [d], f"opened {opened}, {st}")
            ctx.close()
            # An early version of the same drawing, kept as a file: one line of it is on the canvas still, and that is not all of it.
            ctx, a, t, d = shared(b, ed)
            open_file(t, early(t), d[:1])
            t.pg.wait_for_timeout(1300)
            t.kept()
            opened = t.lines()
            a.close()
            st = t.copies()
            t.close()
            c = visit(ctx, ed)
            check(f"{ed}: an early version of it, kept as a file, opened over it in the other tab: it waits, whole, and is asked about",
                  opened == d[:1] and st == {"slot": d[:1], "waiting": [d]} and c.asked, f"opened {opened}, {st}, asked {c.asked}")
            ctx.close()
            # Clear, and another drawn.
            ctx, a, t, d = shared(b, ed)
            clear(t)
            t.line(80).done().kept()
            e = t.lines()
            a.close()
            st = t.copies()
            check(f"{ed}: cleared in the other tab and another drawn: it waits, whole", len(e) == 1 and st["slot"] == e and st["waiting"] == [d], f"{e}, {st}")
            ctx.close()
            # Every line undone, and another drawn: kept there, and posted from there.
            got = {}
            for how in ("kept", "posted", "kept, and the first never heard from"):
                ctx, a, t, d = shared(b, ed, asleep="never" in how)      # (then only its own asking, as it goes, keeps it)
                gone = undo_all(t)
                t.line(80).done().kept()
                e = t.lines()
                if how == "posted":
                    post(t)
                    t.new().line(120, 60).done().kept()      # (another after it, or the first tab finds the slot empty and is the newest again)
                a.close()
                got[how] = [gone, len(e), t.copies()["waiting"] == [d]]
                ctx.close()
            check(f"{ed}: every line undone in the other tab and another drawn, kept or posted, the first heard from or not: it is kept, whole",
                  all(v == [[], 1, True] for v in got.values()), json.dumps(got))

    for ed in ED:
        if WHICH != ed or not part(7):
            continue
        print(f"\nTWO TABS 7 -- {ed}: a tab closed before it has been told of the other's save")
        ctx, a, t, d = shared(b, ed)
        a.line(-40, -80).done().kept()
        mine = a.lines()
        a.pg.evaluate(LATE, a.e["key"])
        t.line(80).done().kept()
        e = t.lines()
        a.close()
        t.pg.wait_for_timeout(250)
        st = t.copies()
        check(f"{ed}: the first closes a moment after the second has saved a line, not told of it yet, and leaves its own as the newest: the"
              " second, still open, keeps its own beside it at once", len(e) == 3 and mine != e and st["slot"] == mine and e in st["waiting"], f"the first's {mine}, the second's {e}; kept {st}")
        t.close()
        c = visit(ctx, ed)
        asked = c.asked
        if asked:
            open_it(c)
        check(f"{ed}: ...the next visit offers it, and Open it brings that line back", asked and c.lines() == e and not (a.errs or t.errs or c.errs), f"asked {asked}; {c.lines()}; {c.copies()}")
        ctx.close()
        # The same for the words on its back, whose lines are the same in both: closed later, with nothing new, and heard from no storage event at all.
        ctx, a, t, d = shared(b, ed)
        for tab, text in ((a, "Mine"), (t, "Hers")):
            tab.pg.evaluate("() => skriblSide('bloob')")
            until(tab.pg, "() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
            tab.pg.evaluate("() => SkriblSides.words.start()")
            if tab is t:
                a.pg.evaluate(LATE, a.e["key"])
                sleep(t)      # (its own ears shut until it is closed itself: what it asks as it goes is enough)
            tab.pg.keyboard.type(text)
            until(tab.pg, "(w) => (bloob.kept() || {}).text === w", arg=text)
            tab.pg.evaluate("() => { (window.flushPadDraft || flushFlipDraft)(); }")
        a.close()
        t.pg.wait_for_timeout(150)
        ran = t.pg.evaluate(WORDS, t.e["key"])
        sleep(t, False)
        t.close()
        c = Tab(ctx, ed)
        said = c.pg.evaluate(WORDS, c.e["key"])
        check(f"{ed}: ...and words typed on its back a moment before the other tab closed are there at the next visit, the lines the same in both",
              ran[0] == "Mine" and {"Mine", "Hers"} <= set(said), f"as the first closed {ran}; at the next visit {said}")
        # NOTHING IS ASKED WHERE IT WAS TOLD: the other drew on with what this one had just saved, knowing it.
        ctx.close()
        ctx, a, t, d = shared(b, ed)
        a.line(-40, -80).done().kept()
        t.line(80).done().kept()
        a.line(-90, 60).done().kept()
        # (A third opens the first's and goes on with it: a line undone, two more drawn, each saved, so the first's is not whole in it.)
        n = Tab(ctx, ed)
        until(n.pg, f"(n) => ({n.e['lines']})().length === n", arg=4)
        n.pg.wait_for_timeout(350)
        first = a.lines()
        n.pg.evaluate("(s) => document.querySelector(s).click()", n.e["undo"])
        until(n.pg, f"() => ({n.e['lines']})().length === 3")
        n.kept().line(120, 90).done().kept().line(130, -90).done().kept()
        a.close()
        n.pg.wait_for_timeout(250)
        st = n.copies()
        check(f"{ed}: a tab whose last save was opened in another and changed there, saved more than once since, is not kept a second time",
              st["slot"] == n.lines() and len(n.lines()) == 5 and not set(first) <= set(n.lines()) and st["waiting"] == [t.lines()], f"the first's {first}; {st}; the second's {t.lines()}")
        ctx.close()

    if part(5) and WHICH == "Pad":
        print("\nTWO TABS 5 -- Pad: with its photo")
        PHOTO_ON = "() => !!(photoBgImg && photoBgImg._fileName && photoBgImg.getAttribute('src') && photoBgImg.style.display !== 'none')"
        PHOTO_RGB = """() => new Promise((done) => { const src = photoBgImg && photoBgImg.getAttribute('src'); if (!src) return done(null);
          const im = new Image(); im.onerror = () => done(null);
          im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d');
            x.drawImage(im, 0, 0, 2, 2); done([...x.getImageData(0, 0, 1, 1).data].slice(0, 3)); };
          im.src = src; })"""
        KEYS = "() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:photo') === 0).sort())"

        def with_photo(a):
            a.pg.set_input_files("#photoInput", {"name": "image.png", "mimeType": "image/png", "buffer": png((220, 40, 40))})
            until(a.pg, PHOTO_ON)
            until(a.pg, "() => draftIsDurable() && mediaDraft.photo === 'durable'", timeout=12000)
        ctx, a, t, d = shared(b, "Pad", before=with_photo)
        until(t.pg, PHOTO_ON)
        t.new().line(80).done().kept()
        e = t.lines()
        a.close()
        st = t.copies()
        names = t.pg.evaluate("""(k) => Object.keys(localStorage).filter(x => x.startsWith(k + ':waiting:')).map(x => {
          const m = JSON.parse(JSON.parse(localStorage.getItem(x)).data).photoMeta; return m && [m.name, m.id]; })""", t.e["key"])
        t.close()
        c = visit(ctx, "Pad")
        c.pg.wait_for_timeout(5600)           # past this page's own tidying (sweepSoon)
        kept_keys = c.pg.evaluate(KEYS)
        back = rgb = None
        if c.asked:
            open_it(c)
            until(c.pg, PHOTO_ON)
            back, rgb = c.lines(), c.pg.evaluate(PHOTO_RGB)
        check("Pad: a drawing over a photo waits naming its photo's own key, and the next page's tidying leaves those bytes",
              st["slot"] == e and st["waiting"] == [d] and len(names) == 1 and bool(names[0]) and bool(names[0][1])
              and kept_keys == ["pad:photo:" + names[0][1]], f"{st}, names {names}, the store has {kept_keys}")
        check("Pad: ...and Open it brings it back over that photo", back == d and bool(rgb) and rgb[0] > 200 and rgb[2] < 60, f"{back}, the photo reads {rgb}")
        ctx.close()

    if part(6) and WHICH == "Pad":
        print("\nTWO TABS 6 -- the rule itself, asked of the module")
        ctx = b.new_context()
        c = Tab(ctx, "Pad")
        # A slot of its own, another tab's copy in it, and what this page shows; asked, and what then waits.
        ASK = """async ([theirs, mine, o]) => { const K = 'two.tabs.rule', P = SkriblPointPack; o = o || {};
          Object.keys(localStorage).filter(k => k.startsWith(K)).forEach(k => localStorage.removeItem(k));
          const pack = (d) => { if (!d || !d.pack) return d; const q = Object.assign({}, d); delete q.pack;
            const g = d.strokes.map((p, i) => p.start ? i : -1).filter(i => i >= 0).map((at, i, l) => (l[i + 1] || d.strokes.length) - at);
            q.packed = P.pack(d.strokes, g); if (!q.packed) throw new Error('not packed'); delete q.strokes; return q; };
          const s = SkriblOtherTab.slot(K); let now = pack(mine);
          s.watch(() => now);
          localStorage.setItem(K, typeof theirs === 'string' ? theirs : JSON.stringify(pack(theirs)));
          localStorage.setItem(K + ':owner', JSON.stringify({ w: 'another', at: 1 }));
          if (o.beside) localStorage.setItem(K + ':waiting:third', JSON.stringify({ w: 'third', at: 2, data: JSON.stringify(o.beside) }));
          if (o.done || o.open) { const ch = new BroadcastChannel('skribl-tabs:' + K); ch.postMessage({ here: o.open ? 'third' : 'another' }); await new Promise(r => setTimeout(r, 120)); ch.close(); }
          if (o.done) { SkriblOtherTab.done(); if (o.then) now = pack(o.then); }
          let asked = 0;
          const set = Storage.prototype.setItem, was = window.SkriblPosted;
          if (o.full) { let room = false; window.SkriblPosted = Object.assign({}, was, { reclaim: () => { asked++; room = o.full === 'room'; return room ? 1 : 0; } });
            Storage.prototype.setItem = function (k, v) { if (!room && String(k).startsWith(K + ':waiting:')) { const e = new Error('full'); e.name = 'QuotaExceededError'; throw e; } return set.call(this, k, v); }; }
          try { s.aside(); } finally { Storage.prototype.setItem = set; window.SkriblPosted = was; }
          const w = JSON.parse(localStorage.getItem(K + ':waiting:' + s.id));
          return { kept: w ? 1 : 0, whole: !!w && w.data === JSON.stringify(now), slot: localStorage.getItem(K) !== null, asked }; }"""

        def pts(*lines):
            """Lines of three points each, by where they begin."""
            return [q for i, (x, y) in enumerate(lines) for q in (
                {"x": x, "y": y, "t": i * 100, "color": "#7c5cff", "size": 7, "start": True},
                {"x": x + 5, "y": y + 2, "t": i * 100 + 16, "color": "#7c5cff", "size": 7},
                {"x": x + 9, "y": y + 3, "t": i * 100 + 32, "color": "#7c5cff", "size": 7})]
        D, MORE, OTHER = pts((10.37, 10.03), (20.11, 40.7)), pts((10.37, 10.03), (20.11, 40.7), (70.29, 90.13)), pts((200.01, 10.99), (240.5, 40.01))
        T1, T2 = [{"at": 1000, "from": 0}], [{"at": 2000, "from": 0}]
        IMG = lambda key: {"name": "image.jpg", "id": key}  # noqa: E731
        ask = lambda theirs, mine, o=None: c.pg.evaluate(ASK, [theirs, mine, o])  # noqa: E731
        stays = {
            "drawn on with there": ({"strokes": MORE, "takes": T1}, {"strokes": D, "takes": T1}, None),
            "one of its lines undone there": ({"strokes": D[:3], "takes": T1}, {"strokes": D, "takes": T1}, None),
            "all undone there, still there to Redo": ({"strokes": [], "redoStrokes": D}, {"strokes": D, "takes": T1}, None),
            "a copy from before takes were kept": ({"strokes": MORE}, {"strokes": D}, None),
            "long, and kept packed": ({"strokes": MORE, "takes": T1, "pack": True}, {"strokes": D, "takes": T1}, None),
            "a flip, its first page taken out there": ({"frames": [{"strokes": D[3:]}, {"strokes": OTHER}], "takes": T1},
                                                      {"frames": [{"strokes": D[:3]}, {"strokes": D[3:]}], "takes": T1}, None),
            "a photo alone, the same one there": ({"strokes": D, "photoMeta": IMG("a"), "takes": T1}, {"strokes": [], "photoMeta": IMG("a")}, None),
            "words alone, the same there": ({"strokes": [], "text": "a line of a poem"}, {"strokes": [], "text": "a line of a poem"}, None),
            "kept elsewhere as it stands": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"done": True}),
            "nothing on this page": ({"strokes": OTHER, "takes": T2}, None, None),
            "all of it waits already, left by a tab that has gone": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"beside": {"strokes": MORE, "takes": T1}}),
        }
        waits_ = {
            "another drawing, begun at another moment": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, None),
            "the same first word, begun at another moment": ({"strokes": D, "takes": T2}, {"strokes": D, "takes": T1}, None),
            "nothing of it left there, though begun with it": ({"frames": [{"strokes": OTHER}], "takes": T1}, {"frames": [{"strokes": D}], "takes": T1}, None),
            "another, from before takes were kept": ({"strokes": OTHER}, {"strokes": D}, None),
            "long, and kept packed": ({"strokes": OTHER, "pack": True}, {"strokes": D, "pack": True}, None),
            "a photo alone, another of its name there": ({"strokes": D, "photoMeta": IMG("b"), "takes": T1}, {"strokes": [], "photoMeta": IMG("a")}, None),
            "words alone, others there": ({"strokes": [], "text": "another poem"}, {"strokes": [], "text": "a line of a poem"}, None),
            "a copy there that will not read": ("{not a drawing", {"strokes": D, "takes": T1}, None),
            "kept elsewhere, and drawn on since": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"done": True, "then": {"strokes": MORE, "takes": T1}}),
            "kept elsewhere, and words typed for its post since": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"done": True, "then": {"strokes": D, "takes": T1, "post": {"title": "Lanterns"}}}),
            "all of it waits, an open tab's to take away": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"beside": {"strokes": MORE, "takes": T1}, "open": True}),
            "one line of it waits": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"beside": {"strokes": D[:3], "takes": T1}}),
            "its lines wait, and not its photo": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "photoMeta": IMG("a"), "takes": T1}, {"beside": {"strokes": D, "takes": T1}}),
            "its lines wait, and not the words for its post": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "post": {"title": "Lanterns"}, "takes": T1}, {"beside": {"strokes": D, "takes": T1}}),
            "its lines wait, and not the words in Text": ({"strokes": OTHER, "takes": T2}, {"strokes": D, "text": "a line", "takes": T1}, {"beside": {"strokes": D, "takes": T1}}),
        }
        got = {k: ask(*v) for k, v in stays.items()}
        check("still in the newest copy, or kept elsewhere as it stands, or nothing here to keep: nothing more is kept",
              all(g["kept"] == 0 and g["slot"] for g in got.values()), json.dumps({k: g["kept"] for k, g in got.items()}))
        got = {k: ask(*v) for k, v in waits_.items()}
        check("nothing of it left in the newest copy: it waits, whole, and the newest stays the newest",
              all(g["kept"] == 1 and g["whole"] and g["slot"] for g in got.values()), json.dumps({k: [g["kept"], g["whole"]] for k, g in got.items()}))
        # A PAGE THAT OPENED ANOTHER'S DRAWING, and posts before its next save: the drawing drawn on, or, every line undone, another.
        POSTS = """async ([first, now]) => { const K = 'two.tabs.posts';
          Object.keys(localStorage).filter(k => k.startsWith(K)).forEach(k => localStorage.removeItem(k));
          localStorage.setItem(K, JSON.stringify(first)); localStorage.setItem(K + ':owner', JSON.stringify({ w: 'another', at: 1 }));
          const s = SkriblOtherTab.slot(K); let shows = first; s.watch(() => shows); s.adopt();
          const ch = new BroadcastChannel('skribl-tabs:' + K); ch.postMessage({ here: 'another' }); await new Promise(r => setTimeout(r, 120)); ch.close();
          shows = now; SkriblOtherTab.done(); s.remove();
          const w = JSON.parse(localStorage.getItem(K + ':waiting:another')); return w ? w.data === JSON.stringify(first) : 'nothing'; }"""
        got = [c.pg.evaluate(POSTS, [{"strokes": D, "takes": T1}, x]) for x in ({"strokes": MORE, "takes": T1}, {"strokes": OTHER, "takes": T1})]
        check("posted before its next save: the drawing it opened, drawn on, is in the post; every line undone and another drawn, it is not,"
              " and waits for the tab it came from", got == ["nothing", True], str(got))
        room = ask({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"full": "room"})
        none = ask({"strokes": OTHER, "takes": T2}, {"strokes": D, "takes": T1}, {"full": "none"})
        # What the next visit drops of the copies set aside (`let`), and what it never drops.
        DROP = """async ([slot, waits, open]) => { const K = 'two.tabs.drop';
          Object.keys(localStorage).filter(k => k.startsWith(K)).forEach(k => localStorage.removeItem(k));
          localStorage.setItem(K, JSON.stringify(slot));
          waits.forEach(([w, d, l], i) => localStorage.setItem(K + ':waiting:' + w, JSON.stringify(Object.assign({ w, at: 10 + i, data: JSON.stringify(d) }, l ? { let: 1 } : {}))));
          const s = SkriblOtherTab.slot(K);
          if (open) { const ch = new BroadcastChannel('skribl-tabs:' + K); ch.postMessage({ here: open }); await new Promise(r => setTimeout(r, 120)); ch.close(); }
          const left = s.waiting().map(x => x.key.split(':').pop()).sort();
          return [left, Object.keys(localStorage).filter(k => k.startsWith(K + ':waiting:')).map(k => k.split(':').pop()).sort()]; }"""
        whole = {"strokes": D, "takes": T1}
        flip = lambda **k: dict({"frames": [{"strokes": D}], "takes": T1}, **k)  # noqa: E731
        got = {
            "whole in the newest": c.pg.evaluate(DROP, [{"strokes": MORE, "takes": T1}, [["a", whole, True]]]),
            "whole in one a save moved": c.pg.evaluate(DROP, [{"strokes": OTHER, "takes": T2}, [["a", whole, True], ["b", {"strokes": MORE, "takes": T1}, False]]]),
            "whole in an open tab's": c.pg.evaluate(DROP, [{"strokes": OTHER, "takes": T2}, [["a", whole, True], ["b", whole, True]], "b"]),
            "its words for a post not there": c.pg.evaluate(DROP, [{"strokes": MORE, "takes": T1}, [["a", dict(whole, post={"title": "Lanterns"}), True]]]),
            "its photo not there": c.pg.evaluate(DROP, [{"strokes": MORE, "takes": T1}, [["a", dict(whole, photoMeta=IMG("a")), True]]]),
            "a flip's photo not there": c.pg.evaluate(DROP, [flip(), [["a", flip(mediaInIdb=True), True]]]),
            "only in part": c.pg.evaluate(DROP, [{"strokes": D[:3], "takes": T1}, [["a", whole, True]]]),
            "moved aside by a save": c.pg.evaluate(DROP, [{"strokes": MORE, "takes": T1}, [["a", whole, False]]]),
            "set aside twice": c.pg.evaluate(DROP, [{"strokes": OTHER, "takes": T2}, [["a", whole, True], ["b", whole, True]]]),
        }
        check("the next visit drops a copy set aside that is whole in the newest, or in another that waits, and does not ask about one an open tab"
              " has; never one only in part there, nor one a save moved aside",
              got == {"whole in the newest": [[], []], "whole in one a save moved": [["b"], ["b"]], "whole in an open tab's": [[], ["a", "b"]],
                      "its words for a post not there": [["a"], ["a"]],
                      "its photo not there": [["a"], ["a"]], "a flip's photo not there": [["a"], ["a"]],
                      "only in part": [["a"], ["a"]], "moved aside by a save": [["a"], ["a"]], "set aside twice": [["b"], ["b"]]},
              json.dumps(got))
        check("a full browser is asked for room as a save asks for it, and the drawing then waits; with none to be had, the newest is as it was",
              room == {"kept": 1, "whole": True, "slot": True, "asked": 1} and none["kept"] == 0 and none["slot"] and none["asked"] == 1, f"{room}, {none}")
        # THE NEWEST IS SIGNED with the copies its writer had seen (part 7 says what for): the last dozen; and signed all the same with no room for them.
        got = c.pg.evaluate("""() => { const K = 'two.tabs.sign', O = K + ':owner', own = () => JSON.parse(localStorage.getItem(O)), saw = {};
          Object.keys(localStorage).filter(k => k.startsWith(K)).forEach(k => localStorage.removeItem(k));
          for (let i = 0; i < 20; i++) saw['p' + i] = 100 + i;
          localStorage.setItem(K, '"theirs"'); localStorage.setItem(O, JSON.stringify({ w: 'before', at: 500, saw }));
          const s = SkriblOtherTab.slot(K); s.adopt(); s.write('"mine"');
          const one = own(), set = Storage.prototype.setItem;
          Storage.prototype.setItem = function (k, v) { if (k === O && v.length > 60) { const e = new Error('full'); e.name = 'QuotaExceededError'; throw e; } return set.call(this, k, v); };
          try { s.write('"mine again"'); } finally { Storage.prototype.setItem = set; }
          const two = own();
          return { by: one.w === s.id, many: Object.keys(one.saw).length, last: one.saw.before, kept: one.saw.p19, gone: !('p0' in one.saw), tight: [two.w === s.id, two.saw === undefined, two.at >= one.at] }; }""")
        check("the newest is signed with the copies its writer had seen, the last dozen of them, the one before it among them; and by whom, all the same, where there is no room for that",
              got == {"by": True, "many": 12, "last": 500, "kept": 119, "gone": True, "tight": [True, True, True]}, json.dumps(got))
        ctx.close()

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
