"""Wait for the page, not a guessed number of seconds.

Fixed `wait_for_timeout` calls were most of the battery's time (a census in
October 2026: 65 of its 102 suite-minutes), each written once and repeated
through the suites' loops, many after an upload, a reload or a save: a guess
at how long a decode, an IndexedDB write or a restore takes on this box. Too
short on a slower runner, so a check read too early; mostly idle time here.

Two ways out. `until` waits for the app's own signal, up to a ceiling well
above the old guess. `settle` stands in for a sleep after a load, a click or
a reload: it comes back as soon as nothing the page has in flight is due
inside the old sleep, and at the old sleep's end regardless.

A WAIT IS NOT AN ASSERTION. On timeout `until` prints a note and returns
False, and the check after it decides, under its own name, rather than the
run dying on a Playwright error with no summary. A sleep that guards an
ABSENCE ("no toast within two seconds") cannot become one of these; it stays
a sleep.

The predicates read the same state the app's own pills report: the media tab
dots and re-add cards, Flip's media spill, the Pad's draft durability.
"""
import json
import os
import time

from playwright.sync_api import TimeoutError as PWTimeout


def until(page, js, name, ms=15000, window=None):
    """Wait for the state JS describes, up to MS.

    WINDOW is the sleep this replaces, in ms. A state can arrive before the
    work behind it ends (the music's dot lights while its decode still runs,
    and a decode that fails late would turn it amber), so once the state is
    here the rest of the old window is settled too: anything the page still
    has in flight that the sleep would have waited for, it still waits for.
    On an instrumented page that is usually a tenth of a second; on one that
    is not, it is the rest of the old sleep."""
    t0 = time.monotonic()
    try:
        page.wait_for_function(js, timeout=ms)
        ok = True
    except PWTimeout:
        print(f"  [NOTE] waited {ms / 1000:.0f}s for {name}; it never came -- the check below decides")
        ok = False
    if ok and window:
        left = window - (time.monotonic() - t0) * 1000
        if left > 0:
            settle(page, left)
    return ok


def sized(page, width, height, ms=10000):
    """Wait until the page HAS the screen size `set_viewport_size` asked for.

    The call comes back when the browser has been asked, not when the page
    has the size, and a pause after it is a guess: on a busy runner the size
    came later than a 300ms one (main after #1515, verify_sheetswipe). And
    IN A PHONE'S PAGE THE BROWSER MOVES THE PAGE AS THE SIZE COMES (it keeps
    what was in view in view, as for a phone that is turned: the Pad with
    its music drawer open went from 843px to 121), so a scroll made before
    the size has come is undone by it. Asked of the page itself, by name:
    its window's own width and height. For a page that says its width is
    the device's (every page of ours), which is what a phone's page reports;
    a wider page reports its own."""
    return until(page, f"() => innerWidth === {int(width)} && innerHeight === {int(height)}",
                 f"the page to be {int(width)}x{int(height)}", ms)


def hovered(page, sel, ms=10000):
    """Put the pointer on SEL, and wait until what is under it wears what a pointer gives it: it says it is under one, and
    its own fade is over. A pause after a hover is a guess at when the page came round to it: a fifth of a second's fade,
    read 300ms after the pointer came, was half way on a busy runner (#1658's run, verify_menu, a row's faint lilac)."""
    page.hover(sel, timeout=ms)
    return until(page, "() => { const e = [...document.querySelectorAll(%s)].find((x) => x.matches(':hover'));"
                       " return !!e && e.getAnimations().every((a) => a.playState === 'finished'); }" % json.dumps(sel),
                 f"{sel} to be under the pointer, its fade over", ms)


def help_in(page, ms=20000):
    """How it works is in: its pages and its scripts, which come once an editor is up and idle, not with its page
    (_skribl_vendor.html skriblLoadHelp; the scripts since Dec 23, the pages since Dec 26). Asked for here, so a check
    that reads what How it works says reads all of it, and never an empty drawer on a busy runner."""
    page.evaluate("() => { if (window.skriblLoadHelp) window.skriblLoadHelp().catch(() => {}); }")
    return until(page, "() => window.SkriblHelpReady === true", "How it works to come", ms)


# Flip, music chosen: its tab dot is lit (not pending), its bytes are in IndexedDB, and the copy that names them is
# written (since Dec 26 the bytes set out at the pick, and may be there before it), so a reload now can bring it back.
FLIP_MUSIC_SAVED = """() => { const d = document.getElementById('musicTabDot');
    return !!d && !d.hidden && !d.classList.contains('pending')
        && typeof _mediaSpillState !== 'undefined' && _mediaSpillState === 'durable' && !_flipDirty; }"""

# What the store has of one of a flip's files ('photo', 'music', 'wrap'), under the key the slot's copy names for it
# (each has one of its own since Dec 26, lib/ownfile.js): its record, or null where the copy names none or it is not there.
FLIP_FILE = """((kind) => { let d = null; try { d = JSON.parse(localStorage.getItem('skribl_flip_autosave_v1') || 'null'); } catch (e) {}
    const m = d && (kind === 'photo' ? d.photo : kind === 'music' ? d.musicMeta : d.wrap);
    return m && m.id ? window.SkriblDraftStore.get('flip:' + kind + ':' + m.id) : Promise.resolve(null); })"""
# Every key of Flip's the store holds, by its kind: what no copy names and no page holds goes five seconds after it was let go.
FLIP_KEYS = "() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => /^flip:/.test(k)).sort())"


def flip_let_go(page, kind="", secs=12):
    """Flip's keys (of `kind`) once the store holds none of them, or those still there when `secs` are out. Asked again
    and again from here: a wait for a function that answers with a promise is over at once, whatever the promise says."""
    end = time.monotonic() + secs
    while True:
        left = [k for k in page.evaluate(FLIP_KEYS) if k.startswith("flip:" + kind)]
        if not left or time.monotonic() > end:
            return left
        page.wait_for_timeout(250)


# Flip, music chosen where IndexedDB is missing: the track is loaded (dot
# shown) and the spill has given up, so a reload will have to ask for it back.
FLIP_MUSIC_UNSAVED = """() => { const d = document.getElementById('musicTabDot');
    return !!d && !d.hidden && typeof _mediaSpillState !== 'undefined' && _mediaSpillState === 'failed'; }"""

# Either editor after a reload: the music came back (dot lit, re-add card hidden).
MUSIC_BACK = """() => { const d = document.getElementById('musicTabDot'), c = document.getElementById('musicPending');
    return !!d && !d.hidden && !d.classList.contains('pending') && !!c && c.hidden; }"""

# Either editor after a reload when the bytes could not be kept: amber, and
# the re-add card is showing.
MUSIC_NEEDS_READD = """() => { const d = document.getElementById('musicTabDot'), c = document.getElementById('musicPending');
    return !!d && d.classList.contains('pending') && !!c && !c.hidden; }"""

# Pad, music chosen: its bytes are in IndexedDB and the draft on disk matches
# the drawing (the predicate the Pad's own leave-page guard uses).
PAD_MUSIC_SAVED = ("() => typeof mediaDraft !== 'undefined' && mediaDraft.music === 'durable'"
                   " && typeof draftIsDurable === 'function' && draftIsDurable()")

# Pad after a reload: the track itself is back, not only its dot.
PAD_TRACK_BACK = """() => { const d = document.getElementById('musicTabDot');
    return typeof audioEl !== 'undefined' && !!audioEl && !!audioEl._fileName
        && !!d && !d.hidden && !d.classList.contains('pending'); }"""


# ---------------------------------------------------------------------------
# SETTLE: the general case of the sleeps after a load, a click or a reload.
#
# Each of those sleeps meant "let the page finish what it is doing", and a
# page can be asked that directly. An init script (QUIET_JS) keeps count of
# the work it has in flight: timers and intervals, requests and their bodies,
# IndexedDB, file reads, decodes, image and media loads, chains of animation
# frames, scrolls, and messages to a worker it has not answered yet. `settle(page, ms)` returns as soon as none of it is due
# inside the old window, fonts are loaded and no finite animation is running.
#
# NEVER WEAKER THAN THE SLEEP IT REPLACES. Anything that would have happened
# before the old sleep ended still has to happen before settle returns: a
# timer due inside the window holds it open, and so does a request in flight.
# A timer due after the window was never seen by the sleep either. At the old
# duration it returns regardless, exactly as the sleep did, so a page that
# animates until the deadline (a replay) gets the old sleep, never less. An
# infinite CSS animation (the recording pulse) never ends, so it is nothing
# the sleep would have seen finish, and it does not hold settle.
QUIET_JS = r"""
(() => {
  if (window.__skQuiet) return;
  const q = window.__skQuiet = { timers: new Map(), busy: 0 };
  const now = () => performance.now();
  const _st = window.setTimeout, _ct = window.clearTimeout;
  window.setTimeout = function (fn, ms, ...rest) {
    const due = now() + (Number(ms) || 0);
    let id;
    const wrapped = typeof fn === 'function'
      ? function () { q.timers.delete(id); return fn.apply(this, arguments); }
      : fn;
    id = _st.call(this, wrapped, ms, ...rest);
    if (typeof fn === 'function') q.timers.set(id, due);
    return id;
  };
  window.clearTimeout = function (id) { q.timers.delete(id); return _ct.call(this, id); };
  // An interval holds settle whenever its next tick falls inside the window.
  const _si = window.setInterval, _ci = window.clearInterval;
  window.setInterval = function (fn, ms, ...rest) {
    const period = Math.max(0, Number(ms) || 0);
    let id;
    const wrapped = typeof fn === 'function'
      ? function () { q.timers.set(id, now() + period); return fn.apply(this, arguments); }
      : fn;
    id = _si.call(this, wrapped, ms, ...rest);
    if (typeof fn === 'function') q.timers.set(id, now() + period);
    return id;
  };
  window.clearInterval = function (id) { q.timers.delete(id); return _ci.call(this, id); };
  if (window.requestIdleCallback) { const _ric = window.requestIdleCallback, _cic = window.cancelIdleCallback;
    window.requestIdleCallback = function (fn, opts) {
      let id;
      id = _ric.call(this, function () { q.timers.delete('idle' + id); return fn.apply(this, arguments); }, opts);
      q.timers.set('idle' + id, now()); return id; };
    window.cancelIdleCallback = function (id) { q.timers.delete('idle' + id); return _cic.call(this, id); };
  }
  // A chain of animation frames holds settle until it stops asking: a fit
  // measured over a few frames, a glide done by hand.
  q.lastFrame = -Infinity;
  const _raf = window.requestAnimationFrame;
  window.requestAnimationFrame = function (cb) { q.lastFrame = now(); return _raf.call(this, cb); };
  // A smooth scroll (scroll-behavior: smooth, a drawer's glide) runs no timer
  // and asks for no frame of the page's own, so it is seen by its scroll
  // events: caught on the way down, from the document or any element in it.
  q.lastScroll = -Infinity;
  addEventListener('scroll', () => { q.lastScroll = now(); }, { capture: true, passive: true });
  const hold = p => { q.busy++; const done = () => { q.busy--; };
                      p.then(done, done); return p; };
  const holdAll = (proto, names) => { if (proto) for (const m of names) { const f = proto[m];
    if (typeof f === 'function') proto[m] = function () { return hold(f.apply(this, arguments)); }; } };
  if (window.fetch) { const _f = window.fetch;
    window.fetch = function () { return hold(_f.apply(this, arguments)); }; }
  // A response's body arrives after the fetch itself resolves.
  holdAll(window.Response && Response.prototype, ['json', 'text', 'arrayBuffer', 'blob', 'formData']);
  holdAll(window.Blob && Blob.prototype, ['text', 'arrayBuffer']);
  holdAll(window.HTMLImageElement && HTMLImageElement.prototype, ['decode']);
  holdAll(window.OffscreenCanvas && OffscreenCanvas.prototype, ['convertToBlob']);
  holdAll(window.Clipboard && Clipboard.prototype, ['writeText', 'readText', 'write', 'read']);
  holdAll(window.CacheStorage && CacheStorage.prototype, ['open', 'match', 'keys', 'delete', 'has']);
  holdAll(window.Cache && Cache.prototype, ['add', 'addAll', 'put', 'match', 'delete', 'keys']);
  holdAll(window.OfflineAudioContext && OfflineAudioContext.prototype, ['startRendering']);
  if (window.HTMLCanvasElement && HTMLCanvasElement.prototype.toBlob) {
    const _tb = HTMLCanvasElement.prototype.toBlob;
    HTMLCanvasElement.prototype.toBlob = function (cb, ...rest) {
      q.busy++; let open = true;
      return _tb.call(this, function () { if (open) { open = false; q.busy--; }
                                          return cb && cb.apply(this, arguments); }, ...rest); }; }
  // Opening a database (and its upgrade) comes before any transaction.
  if (window.IDBFactory) for (const m of ['open', 'deleteDatabase']) {
    const _o = IDBFactory.prototype[m];
    IDBFactory.prototype[m] = function () {
      const r = _o.apply(this, arguments); q.busy++;
      let open = true; const end = () => { if (open) { open = false; q.busy--; } };
      r.addEventListener('success', end); r.addEventListener('error', end); r.addEventListener('blocked', end);
      return r; }; }
  const _xs = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.send = function () {
    q.busy++; this.addEventListener('loadend', () => { q.busy--; }, { once: true });
    return _xs.apply(this, arguments); };
  if (window.IDBDatabase) { const _tx = IDBDatabase.prototype.transaction;
    IDBDatabase.prototype.transaction = function () {
      const t = _tx.apply(this, arguments); q.busy++;
      let open = true; const end = () => { if (open) { open = false; q.busy--; } };
      t.addEventListener('complete', end); t.addEventListener('abort', end); t.addEventListener('error', end);
      return t; }; }
  for (const m of ['readAsArrayBuffer', 'readAsDataURL', 'readAsText', 'readAsBinaryString']) {
    const _r = FileReader.prototype[m];
    if (_r) FileReader.prototype[m] = function () {
      q.busy++; this.addEventListener('loadend', () => { q.busy--; }, { once: true });
      return _r.apply(this, arguments); }; }
  // WORK HANDED TO A WORKER holds settle until the worker answers (the speed
  // fixes, Nov 5): a song's text and a file's bytes written moved there from
  // the file reads and the IndexedDB writes above, and the beat heard before
  // them. Each message the app posts to one is answered once; a worker that
  // is stopped, or breaks, owes nothing more.
  if (window.Worker) { const _W = window.Worker;
    const W = function () {
      const w = new _W(...arguments); let owed = 0;
      const pay = (n) => { const k = Math.min(owed, n); owed -= k; q.busy -= k; };
      const _pm = w.postMessage, _te = w.terminate;
      w.postMessage = function () { const r = _pm.apply(this, arguments); owed++; q.busy++; return r; };
      w.terminate = function () { pay(owed); return _te.apply(this, arguments); };
      w.addEventListener('message', () => pay(1));
      w.addEventListener('messageerror', () => pay(1));
      w.addEventListener('error', () => pay(owed));
      return w; };
    W.prototype = _W.prototype;
    window.Worker = W; }
  // A media or image load holds until it loads or fails, on or off the page.
  const watchSrc = (proto, ok) => {
    const d = Object.getOwnPropertyDescriptor(proto, 'src');
    if (!d || !d.set) return;
    Object.defineProperty(proto, 'src', { configurable: true, enumerable: d.enumerable, get: d.get,
      set(v) {
        if (v) { q.busy++; let open = true;
          const end = () => { if (open) { open = false; q.busy--; } };
          for (const e of [ok, 'error', 'abort', 'emptied']) this.addEventListener(e, end, { once: true }); }
        return d.set.call(this, v); } });
  };
  watchSrc(HTMLImageElement.prototype, 'load');
  watchSrc(HTMLMediaElement.prototype, 'loadedmetadata');
  if (window.createImageBitmap) { const _cib = window.createImageBitmap;
    window.createImageBitmap = function () { return hold(_cib.apply(this, arguments)); }; }
  const AC = window.BaseAudioContext || window.AudioContext;
  if (AC && AC.prototype.decodeAudioData) { const _d = AC.prototype.decodeAudioData;
    AC.prototype.decodeAudioData = function () { return hold(_d.apply(this, arguments)); }; }
  // What holds settle, in words, or '' when nothing does. One function both
  // decides and explains, so WAITS_LOG cannot name a different reason from
  // the one that held it.
  q.holding = (until) => {
    if (q.busy > 0) return 'busy ' + q.busy;
    for (const due of q.timers.values()) if (due <= until) return 'a timer due in ' + Math.round(due - now()) + 'ms';
    if (now() - q.lastFrame < 50) return 'animation frames';   // asked for one in the last three
    if (now() - q.lastScroll < 60) return 'scrolling';
    if (document.fonts && document.fonts.status !== 'loaded') return 'fonts';
    if (document.getAnimations) for (const a of document.getAnimations()) {
      if (a.playState !== 'running') continue;
      const end = a.effect && a.effect.getComputedTiming ? a.effect.getComputedTiming().endTime : Infinity;
      if (end !== Infinity) return 'animation ' + (a.animationName || a.transitionProperty || 'script');
    }
    return document.readyState === 'complete' ? '' : 'loading';
  };
})();
"""


def instrument(target):
    """Install the work counter on a browser's or context's future pages."""
    if hasattr(target, "add_init_script"):          # BrowserContext or Page
        target.add_init_script(QUIET_JS)
        return target
    _np, _nc = target.new_page, target.new_context

    def new_context(*a, **k):
        c = _nc(*a, **k); c.add_init_script(QUIET_JS); return c

    def new_page(*a, **k):
        p = _np(*a, **k); p.add_init_script(QUIET_JS); return p

    target.new_context, target.new_page = new_context, new_page
    return target


def settle(page, ms):
    """Return when nothing the page has in flight is due within MS, or at MS.

    Quiet for 100ms (six frames) before it counts, so a handler that
    schedules the next step as the last one finishes is seen, and so is
    layout that settles over a few frames (a fit measured in a ResizeObserver
    or a requestAnimationFrame). A page without the counter (not
    instrumented) gets the plain sleep it had before.

    THE DEADLINE IS KEPT HERE, not in the page: a navigation restarts the
    page's clock, and a deadline read from the old page would hold the new
    one far past the old sleep. Each poll hands the page what is left."""
    end = time.monotonic() + ms / 1000
    try:
        armed = page.evaluate("() => !!window.__skQuiet")
    except Exception:
        armed = False
    if not armed:
        page.wait_for_timeout(ms)
        return
    quiet_since, held = None, ""
    while True:
        left = (end - time.monotonic()) * 1000
        if left <= 0:
            # WAITS_LOG=path: one line for each settle that ran to its
            # deadline, naming what held it last -- which suites and pages
            # stay busy, and so where settle cannot save anything.
            if os.environ.get("WAITS_LOG"):
                try:
                    with open(os.environ["WAITS_LOG"], "a") as fh:
                        fh.write(json.dumps({"ms": ms, "held": held or "quiet, for under 100ms",
                                             "url": page.url[-60:]}) + "\n")
                except Exception:
                    pass
            return
        try:
            held = page.evaluate("(r) => { const s = window.__skQuiet;"
                                 " return s ? s.holding(performance.now() + r) : 'no counter yet'; }", left)
        except Exception:       # mid-navigation: nothing to ask yet, so not quiet
            held = "navigating"
        now = time.monotonic()
        if held == "":
            if quiet_since is not None and (now - quiet_since) * 1000 >= 100:
                return
            if quiet_since is None:
                quiet_since = now
        else:
            quiet_since = None
        page.wait_for_timeout(min(25, max(1, left)))


# An editor's page is up: its own files have run, and it says which side of its paper is up, in the bar (the pill, where the paper has two), or on the
# paper's one tab where it has one. For `wait_for_function`, a page's or a frame's.
EDITOR_UP = "() => !!window.__skriblBoot && (!!document.getElementById('sidePill') || !(document.getElementById('modeTab') || { hidden: true }).hidden)"


def tune(page, open=None):
    """Tune, opened from the ⋯ it is in (since Dec 28, when the pill took its button's room in the bar) or shut by its own Done: whichever it is not, or what
    `open` says. Back once it has come to rest."""
    is_open = page.evaluate("() => document.getElementById('tuneShell').classList.contains('open')")
    if open is None:
        open = not is_open
    if open == is_open:
        return
    if open:
        page.click("#menuBtn, #moreBtn")
        page.wait_for_selector("#tuneBtn", state="visible", timeout=5000)
        page.click("#tuneBtn")
    else:
        page.click("#tuneDone")
    page.wait_for_function("(o) => document.getElementById('tuneShell').classList.contains('open') === o", arg=open, timeout=5000)
    page.wait_for_timeout(420)      # (the menu has gone and the drawer has opened: both are glides)
