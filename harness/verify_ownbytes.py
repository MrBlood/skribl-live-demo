"""Each drawing's own bytes: two tabs, two photos, and neither comes back over the other's.

The developer audit of Dec 24, its fifth: "a drawing can come back over another
tab's photo". The Pad kept one photo, one song and one wrap's paper in the
store for every tab ('pad:photo', 'pad:music', 'pad:wrap'), and a restore took
whichever was there when its name matched, as a phone's photos' names do. Tab
A draws on a photo; tab B adds another; A's drawing, opened again, came back
over B's photo when the two had one name, and with none when they had two.

Now a file's bytes go under a key of their own, which the drawing's copy names
(editor_draft.js, EACH FILE'S OWN KEY; lib/othertab.js bytes()). Driven through
the real Pad, two tabs of one browser, real files on the real inputs:

  1. THE AUDIT'S STEPS: two tabs, two photos of one name. The newest opens
     over its own photo, and "Open it" brings the other drawing back over ITS
     own. The same with two names, where it came back with none.
  2. A SONG EACH, of one name: the other drawing comes back with its own.
  3. A WRAP'S PAPER EACH: the other drawing comes back wrapped in its own.
  4. KEEP FOR LATER files a waiting drawing WITH its photo, now that the bytes
     are its own (the audit's sixth left it waiting until this), and a draft
     opened from there has it.
  5. A COPY FROM BEFORE THIS (a file named and no key) still comes back, from
     the old one key; it is given a key of its own behind everything, with one
     write, and named from the next save; then the old one key goes. A copy
     that names its key comes back with no write at all (v294: a restore
     never writes a photo again).
  6. THE SWEEP'S RULE, asked of the module itself with a store made for it:
     what a copy names and what the page holds stay, always. What nothing
     names goes at once when no other tab is open; with one open, only what
     this page made and never wrote a copy naming, and what is a day old. The
     old one keys go only when asked, when no copy names a file without a key,
     and (with another tab open) when they are a day old. And if the copies
     cannot all be read, nothing goes.
  7. A FILE LET GO: a photo removed leaves a copy that names none, written
     first, with its bytes still there at that moment; then, with no other
     tab open, the sweep takes them. A photo picked and changed before the
     first save: the first one's key goes with the next sweep. AND ONE DRAWING
     OPEN IN TWO TABS: one removes the photo, and the other, which still shows
     it, still has it after a reload (its bytes were deleted under it).
  8. A HOLDER PUTS BACK WHAT IS MISSING: the bytes deleted under an open tab
     are written again after its next save, and a reload has the photo.
  9. A PICK THE EDITOR REFUSES CHANGES NOTHING (found mending the fifth: the
     Pad took a picked file for the drawing's before it had looked at it, so a
     file that was no picture, picked by mistake over a photo, was written
     over the photo's bytes, and a reload lost a photo that had never left the
     page). A text file and a picture that will not open, each picked over a
     photo; a text file picked over a song: the page holds what it held, the
     copy names the same key, and a reload has the photo and the song.

Flip keeps its photo and song another way (the whole drawing under one key)
and has the same fault: its rows come with its own mend.

Sections 19 on (verify_ownbytes4.py) are what the fix's third cold read left:
what the store still owes a drawing is asked for again, said while it is owed,
and kept through New and its Undo.

OWNBYTES_PART=<n>[,<m>] runs those sections only (calibration).
"""
import json
import math
import os
import struct
import sys
import base64
import zlib

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    raise SystemExit(77)

results = []
check = make_check(results)
ONLY = {int(x) for x in os.environ.get("OWNBYTES_PART", "").split(",") if x.strip().isdigit()}
# FOUR FILES (the docstring): this one runs sections 1 to 9; verify_ownbytes2.py the first cold read's edges, 10 to
# 16; verify_ownbytes3.py the second and third reads', 17 and 18; verify_ownbytes4.py what the third left, 19 on. A
# section asked for by number runs from any.
HALF = os.environ.get("OWNBYTES_HALF", "1")
part = lambda n: (n in ONLY) if ONLY else (("1" if n < 10 else "2" if n < 17 else "3" if n < 19 else "4") == HALF)  # noqa: E731
KEY = "skribl_autosave_v1"
RED, BLUE = (220, 40, 40), (40, 60, 220)


def png(rgb, w=48, h=36):
    """A real PNG of one colour, so the photo path's validators see a real image and a row can say which it is."""
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def wav(seconds, hz=440, rate=8000):
    """A real WAV, its length saying which song it is."""
    n = int(seconds * rate)
    body = b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * hz * i / rate))) for i in range(n))
    return (b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(body)) + body)


PHOTO_ON = "() => !!(photoBgImg && photoBgImg.style.display !== 'none' && photoBgImg._fileName && photoBgImg.getAttribute('src'))"
# Which photo is under the drawing: its own pixels, read off the picture the page shows.
PHOTO_RGB = """() => new Promise((done) => { const src = photoBgImg && photoBgImg.getAttribute('src'); if (!src) return done(null);
  const im = new Image(); im.onerror = () => done(null);
  im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d');
    x.drawImage(im, 0, 0, 2, 2); done([...x.getImageData(0, 0, 1, 1).data].slice(0, 3)); };
  im.src = src; })"""
# What the browser keeps: the newest copy, each waiting copy, and the store's keys, with what each copy names.
STATE = """async (k) => { const named = (t) => { try { const d = JSON.parse(t); return { photo: d.photoMeta ? [d.photoMeta.name, d.photoMeta.id || null] : null,
      music: d.musicMeta ? [d.musicMeta.name, d.musicMeta.id || null] : null, wrap: d.wrap ? [!!(d.wrap.paper && d.wrap.paper.left), d.wrap.id || null] : null,
      points: (d.strokes || []).length || (d.packed ? -1 : 0) }; } catch (e) { return 'unreadable'; } };
  const slot = localStorage.getItem(k);
  const waiting = Object.keys(localStorage).filter(x => x.startsWith(k + ':waiting:')).sort().map(x => named(JSON.parse(localStorage.getItem(x)).data));
  const keys = (await window.SkriblDraftStore.keys()).filter(x => typeof x === 'string' && x.indexOf('pad:') === 0).sort();
  return { slot: slot ? named(slot) : null, waiting, keys }; }"""
# Every write the page asks of the store, from its first script on: the store is wrapped as it is defined.
SPY = """(() => { window.__puts = []; let s;
  Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
    set(v) { if (v && v.put && !v.__spied) { const put = v.put; v.put = function (key) { window.__puts.push(String(key)); return put.apply(this, arguments); }; v.__spied = true; }
             s = v; } }); })()"""
BAR = "() => { const b = document.querySelector('.othertab'); return !!b && !b.hidden; }"
# The photo's bin, pressed as a person presses it: once to ask, once more to take the photo away.
BIN = "() => { const bin = document.getElementById('photoRemove'); bin.click(); bin.click(); }"
near = lambda got, want: bool(got) and all(abs(a - b) <= 12 for a, b in zip(got, want))  # noqa: E731


def until(pg, question, arg=None, timeout=10000):
    """Wait until the page says yes. False if it never does: the rows then say what is there, each by its own name,
    where a wait that raised would stop the suite at the first thing a broken build did not do."""
    try:
        pg.wait_for_function(question, arg=arg, timeout=timeout)
        return True
    except Exception:  # noqa: BLE001
        return False


def open_pad(ctx, url="/skribl-pad"):
    pg = ctx.new_page()
    pg.set_viewport_size({"width": 1100, "height": 860})
    pg.goto(BASE + url, wait_until="load")
    until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad && !!window.SkriblDraftStore", timeout=20000)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    return pg


def ink(pg, dx=0):
    bx = pg.locator("#canvas").bounding_box()
    x, y = bx["x"] + bx["width"] / 2 + dx, bx["y"] + bx["height"] / 2
    pg.mouse.move(x, y)
    pg.mouse.down()
    for k in range(14):
        pg.mouse.move(x + k * 6, y + (k % 5) * 5)
    pg.mouse.up()


def kept(pg):
    """The drawing as it stands is written, and its files' bytes are in the store: asked of the Pad by name."""
    until(pg, "() => draftIsDurable() && mediaDraft.photo !== 'saving' && mediaDraft.music !== 'saving'", timeout=20000)


def add_photo(pg, name, rgb):
    pg.set_input_files("#photoInput", {"name": name, "mimeType": "image/png", "buffer": png(rgb)})
    until(pg, PHOTO_ON, timeout=10000)


def add_song(pg, name, seconds):
    pg.set_input_files("#musicInput", {"name": name, "mimeType": "audio/wav", "buffer": wav(seconds)})
    until(pg, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)


def two_tabs(b, a_does, b_does, spy=False):
    """Two tabs of one browser, both opened blank; A draws and takes its file, then B. Both are closed; the context is handed back."""
    ctx = b.new_context()
    if spy:
        ctx.add_init_script(SPY)
    errs = []
    a, bb = open_pad(ctx), open_pad(ctx)
    for pg in (a, bb):
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    ink(a, -160); a_does(a); kept(a)
    ink(bb, 40); b_does(bb); kept(bb)
    # A IS CLOSED ONCE IT HAS HEARD OF THAT (Jan 2): each tab has its own copy of the browser's storage, a moment behind. Closed in the very instant B saved, A kept its own drawing as the
    # newest: nothing lost, and not what is asked here (red once on GitHub's machines; `unwell.py --behind 400` brings it every time).
    until(a, "() => padSlot.wouldMove()", timeout=10000)
    state = bb.evaluate(STATE, KEY)
    a.close(); bb.close()
    return ctx, state, errs


def visit(ctx):
    """The next visit: the newest opens, and the other is offered once the roll call has had its answer."""
    t = open_pad(ctx)
    errs = []
    t.on("pageerror", lambda e: errs.append(str(e)[:160]))
    until(t, BAR, timeout=10000)
    return t, errs


def open_it(t):
    """Open it: this tab's drawing is kept in Drafts, the other becomes the newest, and the page loads again."""
    with t.expect_navigation(wait_until="load", timeout=30000):
        t.click(".othertab-open")
    until(t, "() => window.__skriblBoot && window.__skriblBoot.pad && !!window.SkriblDraftStore && !document.querySelector('.othertab:not([hidden])')",
                        timeout=20000)


# ---- THE EDGES (sections 10 on; verify_ownbytes2.py) ----------------------------------------------------------
SONG_ON = "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0"
# A new paper, made as the Post sheet's New makes one, and the paper the Pad holds: its picture's own length says which.
NEW_PAPER = """(rgb) => { const c = document.createElement('canvas'); c.width = 96; c.height = 72; const g = c.getContext('2d');
  g.fillStyle = 'rgb(' + rgb.join(',') + ')'; g.fillRect(0, 0, 96, 72); for (let i = 0; i < rgb[0] % 7 + 3; i++) g.clearRect(i * 9, i * 5, 4, 4);
  const pic = c.toDataURL('image/png');
  return Promise.resolve(SkriblWrapPaper.fresh({ picture: pic, drawing: { version: 2, frames: [{ strokes: [] }] } }))
    .then(() => { scheduleAutosave(); return pic.length; }); }"""
PAPER_IS = "() => { const k = SkriblWrapPaper.keep(); return k && k.fresh && k.fresh.picture ? k.fresh.picture.length : null; }"
WRAP_NAMED = "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return (d && d.wrap && d.wrap.id) || null; } catch (e) { return null; } }"
PILL = "() => { const el = document.getElementById('autosaveStatus'), t = document.getElementById('autosaveStatusText'); return el ? { amber: el.classList.contains('partial') && !el.hidden, says: t ? t.textContent.trim() : '' } : null; }"
PAD_KEYS = "() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => typeof k === 'string' && k.indexOf('pad:') === 0).sort())"
# The asking whether a held file's bytes are still there is spaced half a minute apart: this makes the next save's the next one.
ASK_NEXT = "() => { _bytesAskedAt = -1e12; }"
# THE STORE CAN BE MADE TO REFUSE, by verb and by the start of a key, as a full disk does or a store that will not
# answer: wrapped as it is defined, and told what to refuse in sessionStorage, so a refusal can be in place as a
# page opens.
GATES = """(() => { const read = () => { try { return JSON.parse(sessionStorage.getItem('__refuse') || '{}'); } catch (e) { return {}; } };
  // (Told for the next page to open, too: left in localStorage under __refuse_next, and taken once.)
  try { const nx = localStorage.getItem('__refuse_next'); if (nx) { sessionStorage.setItem('__refuse', nx); localStorage.removeItem('__refuse_next'); } } catch (e) {}
  window.__refuse = (o) => { sessionStorage.setItem('__refuse', JSON.stringify(o || {})); };
  // ...and `slow`: { verb, keys, ms }, a verb that takes its time for keys that start so.
  const slow = (verb, key) => { const s = read().slow; return (s && s.verb === verb && (s.keys || []).some((p) => String(key).indexOf(p) === 0)) ? s.ms : 0; };
  const no = (verb, key) => (read()[verb] || []).some((p) => String(key).indexOf(p) === 0);
  const full = () => { const e = new Error('refused by the row'); e.name = 'QuotaExceededError'; return e; };
  // ...and `broken`: the store does not answer at all. Its own keys() then gives an empty list (lib/draftstore.js),
  // and everything else is refused as a store that timed out is.
  const dead = () => { const e = new Error("This browser's storage did not answer."); e.skriblTimeout = true; return e; };
  let s; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
    set(v) { if (v && v.put && !v.__gated) { ['put', 'get', 'has', 'del', 'delIf'].forEach((verb) => { const f = v[verb]; if (!f) return;
        v[verb] = function (key) { if (verb === 'put') (window.__gputs = window.__gputs || []).push(String(key));
          if (read().broken) return Promise.reject(dead()); if (no(verb, key)) return Promise.reject(full());
          const ms = slow(verb, key), self = this, args = arguments;
          return ms ? new Promise((r) => setTimeout(r, ms)).then(() => f.apply(self, args)) : f.apply(this, arguments); }; });
        const keys = v.keys; v.keys = function () { return read().broken ? Promise.resolve([]) : keys.apply(this, arguments); };
        v.__gated = true; }
      s = v; } }); })()"""
# THE PICTURE CHECK CAN BE MADE TO FAIL OR TO TAKE ITS TIME (the editor asks the browser to open a picked file before
# it takes it): the next so many asks answered "could not be opened", or each one held so many milliseconds.
DECODES = """(() => { let f; Object.defineProperty(window, 'skriblDecodeCheckImage', { configurable: true, get() { return f; },
    set(v) { f = function (file) { const n = +(sessionStorage.getItem('__failDecode') || 0);
        if (n > 0) { sessionStorage.setItem('__failDecode', String(n - 1)); return Promise.resolve('That image could not be opened'); }
        const slow = +(sessionStorage.getItem('__slowDecode') || 0);
        return slow ? new Promise((r) => setTimeout(() => v(file).then(r), slow)) : v(file); }; } }); })()"""
# A PAGE OF THE CODE BEFORE THE KEYS, as the browser's storage sees one: a writer of the slot with an id of its own
# that moves another tab's copy aside as it writes (that code's own slot.write, kept here as it was), answers the
# roll call, and keeps its photo, its song and its paper under the old one keys. It names its files by name alone.
# The suite cannot load that code itself (CI's checkout has no history); the rehearsal runs the real one
# (harness/tools/rehearse.py).
OLD_PAGE = """(k) => { const me = 'old' + Math.random().toString(36).slice(2) + Date.now().toString(36); let adopted = null;
  const owner = () => { try { return JSON.parse(localStorage.getItem(k + ':owner') || 'null'); } catch (e) { return null; } };
  const mine = (o) => !o || !o.w || o.w === me || !!(adopted && o.w === adopted.w && o.at === adopted.at);
  const chan = new BroadcastChannel('skribl-tabs:' + k);
  chan.onmessage = (e) => { if ((e.data || {}).who) chan.postMessage({ here: me }); };
  window.O = { id: me,
    write(text) { const o = owner(), cur = localStorage.getItem(k);
      if (cur && !mine(o)) localStorage.setItem(k + ':waiting:' + o.w, JSON.stringify({ w: o.w, at: o.at, data: cur }));
      localStorage.setItem(k, text); localStorage.setItem(k + ':owner', JSON.stringify({ w: me, at: Date.now() })); adopted = null;
      localStorage.removeItem(k + ':waiting:' + me); } }; }"""
LAY_OLD = """async (o) => { const S = SkriblDraftStore, blob = (x) => new Blob([new Uint8Array(x.bytes)], { type: x.type });
  if (o.photo) await S.put('pad:photo', { blob: blob(o.photo), name: o.photo.name, type: o.photo.type, savedAt: o.at || Date.now() });
  if (o.music) await S.put('pad:music', { blob: blob(o.music), name: o.music.name, type: o.music.type, savedAt: o.at || Date.now() });
  if (o.wrap) await S.put('pad:wrap', { json: o.wrap });
  if (o.text && window.O) window.O.write(o.text); }"""
# A real drawing's copy and its bytes, as this code keeps them, with the keys taken off the copy: what the code
# before kept. `text2` is the same drawing drawn on (its name says so).
TAKE_OLD = """async (k) => { const d = JSON.parse(localStorage.getItem(k)), S = SkriblDraftStore;
  const arr = async (rec) => (rec && rec.blob) ? { bytes: Array.from(new Uint8Array(await rec.blob.arrayBuffer())), name: rec.name, type: rec.type } : null;
  const out = { photo: d.photoMeta && d.photoMeta.id ? await arr(await S.get('pad:photo:' + d.photoMeta.id)) : null,
                music: d.musicMeta && d.musicMeta.id ? await arr(await S.get('pad:music:' + d.musicMeta.id)) : null,
                wrap: d.wrap && d.wrap.id ? ((await S.get('pad:wrap:' + d.wrap.id)) || {}).json || null : null };
  if (d.photoMeta) delete d.photoMeta.id; if (d.musicMeta) delete d.musicMeta.id; if (d.wrap) delete d.wrap.id;
  out.text = JSON.stringify(d); d.title = 'Drawn on in the old page'; out.text2 = JSON.stringify(d); return out; }"""
LIBS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skribl", "static", "lib")


def old_page(ctx):
    pg = ctx.new_page()
    pg.goto(BASE + "/api/skribls", wait_until="load")
    with open(os.path.join(LIBS, "draftstore.js"), encoding="utf-8") as fh:
        pg.evaluate(fh.read())            # the store's own module, for its bytes
    pg.evaluate(OLD_PAGE, KEY)
    return pg


def unanswering(pg, ms=2500):
    """A tab that answers nothing for a while, as one asleep in the background does, or one that is busy: its page
    runs nothing (a tab cannot be put to sleep in this browser: asked, it stayed awake and answered). It begins a
    moment after this returns; `pg.evaluate("1")` waits for it to be back."""
    pg.evaluate("(ms) => { setTimeout(() => { const t = Date.now(); while (Date.now() - t < ms) {} }, 30); }", ms)
    pg.wait_for_timeout(1)


def quiet(pg, timeout=12000):
    """The page's saves are written and nothing more is on its way: the copy and the store's keys the same twice, 0.4 s apart."""
    was, waited = None, 0
    while waited < timeout:
        until(pg, "() => durableRev === draftRev", timeout=4000)
        now = pg.evaluate("(k) => window.SkriblDraftStore.keys().then(ks => [localStorage.getItem(k), ks.filter(x => String(x).indexOf('pad:') === 0).sort().join()])", KEY)
        if now == was:
            return True
        was = now
        pg.wait_for_timeout(400)
        waited += 400
    return False


def new_paper(pg, rgb):
    pg.evaluate(NEW_PAPER, list(rgb))
    until(pg, PAPER_IS, timeout=10000)


def shown(pg, title=False):
    """What the Pad shows of a drawing's files: each waited for, none raising."""
    until(pg, PHOTO_ON, timeout=8000)
    until(pg, SONG_ON, timeout=8000)
    until(pg, PAPER_IS, timeout=6000)
    out = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB),
           "song": pg.evaluate("() => (audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null"),
           "paper": pg.evaluate(PAPER_IS), "asked for again": pg.evaluate("() => [!!pendingPhotoMeta, !!pendingMusicMeta]")}
    if title:
        out["name"] = pg.evaluate("() => (document.getElementById('skriblName') || {}).value || ''")
    return out


def reopen(pg):
    pg.reload(wait_until="load")
    until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad && !!window.SkriblDraftStore", timeout=20000)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ---------------------------------------------------------------------------------------------------------
    if part(1):
        print("\nOWNBYTES 1 — two tabs, two photos: each drawing comes back over its own")
        for label, name_a, name_b in (("of one name", "image.png", "image.png"), ("of two names", "hill.png", "moon.png")):
            ctx, st, errs = two_tabs(b, lambda pg: add_photo(pg, name_a, RED), lambda pg: add_photo(pg, name_b, BLUE))
            slot, waiting = st["slot"] or {}, st["waiting"]
            w0 = waiting[0] if waiting and isinstance(waiting[0], dict) else {}
            ids = [(slot.get("photo") or [None, None])[1], (w0.get("photo") or [None, None])[1]]
            check(f"two photos {label}: each tab's copy names its photo's own key, two keys, both in the store, and nothing under the old one key",
                  len(waiting) == 1 and all(ids) and ids[0] != ids[1]
                  and sorted(st["keys"]) == sorted("pad:photo:" + i for i in ids),
                  json.dumps(st))
            t, terrs = visit(ctx)
            until(t, PHOTO_ON, timeout=10000)
            newest = t.evaluate(PHOTO_RGB)
            open_it(t)
            try:
                until(t, PHOTO_ON, timeout=10000)
            except Exception:  # noqa: BLE001 -- the row says what is there
                pass
            other = {"photo": t.evaluate(PHOTO_ON), "rgb": t.evaluate(PHOTO_RGB), "name": t.evaluate("() => photoBgImg && photoBgImg._fileName"),
                     "asked for again": t.evaluate("() => !!pendingPhotoMeta"), "points": t.evaluate("() => strokes.length")}
            check(f"two photos {label}: the newest drawing opens over its own photo (blue), and \"Open it\" brings the other back"
                  f" over ITS own (red), by its own name, nothing asked for again",
                  near(newest, BLUE) and other["photo"] is True and near(other["rgb"], RED) and other["name"] == name_a
                  and other["asked for again"] is False and other["points"] > 0,
                  json.dumps({"the newest": newest, "the other": other}))
            check(f"two photos {label}: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
            ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(2):
        print("\nOWNBYTES 2 — a song each, of one name")
        ctx, st, errs = two_tabs(b, lambda pg: add_song(pg, "song.wav", 0.4), lambda pg: add_song(pg, "song.wav", 0.9))
        t, terrs = visit(ctx)
        until(t, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)
        newest = t.evaluate("() => Math.round(audioDuration * 10) / 10")
        open_it(t)
        try:
            until(t, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        other = t.evaluate("() => ({ seconds: Number.isFinite(audioDuration) ? Math.round(audioDuration * 10) / 10 : null, name: audioEl && audioEl._fileName, 'asked for again': !!pendingMusicMeta })")
        check("two songs of one name: the newest drawing has its own (0.9 s), and \"Open it\" brings the other back with ITS own (0.4 s)",
              newest == 0.9 and other == {"seconds": 0.4, "name": "song.wav", "asked for again": False}
              and len([k for k in st["keys"] if k.startswith("pad:music:")]) == 2 and "pad:music" not in st["keys"],
              json.dumps({"the newest": newest, "the other": other, "kept": st}))
        check("two songs: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(3):
        print("\nOWNBYTES 3 — a wrap's paper each")
        PAPER = """(rgb) => { const c = document.createElement('canvas'); c.width = 96; c.height = 72; const g = c.getContext('2d');
          g.fillStyle = 'rgb(' + rgb.join(',') + ')'; g.fillRect(0, 0, 96, 72); for (let i = 0; i < rgb[0] % 7 + 3; i++) g.clearRect(i * 9, i * 5, 4, 4);
          const pic = c.toDataURL('image/png');
          // The paper is made in its own time (its picture is laid in first): waited for, then the drawing is saved with it.
          return Promise.resolve(SkriblWrapPaper.fresh({ picture: pic, drawing: { version: 2, frames: [{ strokes: [] }] } }))
            .then(() => { scheduleAutosave(); return pic.length; }); }"""
        MINE = "() => { const k = SkriblWrapPaper.keep(); return k && k.fresh && k.fresh.picture ? k.fresh.picture.length : null; }"
        made = {}
        def paper(pg, who, rgb):
            pg.evaluate(PAPER, list(rgb))
            until(pg, MINE, timeout=10000)
            made[who] = pg.evaluate(MINE)       # the paper as the Pad keeps it: its picture's own length says which it is
            until(pg, "() => { const t = localStorage.getItem('skribl_autosave_v1'); try { const d = JSON.parse(t); return !!(d && d.wrap && d.wrap.id); } catch (e) { return false; } }",
                                 timeout=15000)
        ctx, st, errs = two_tabs(b, lambda pg: paper(pg, "a", RED), lambda pg: paper(pg, "b", BLUE))
        t, terrs = visit(ctx)
        try:
            until(t, MINE, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        newest = t.evaluate(MINE)
        open_it(t)
        try:
            until(t, MINE, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        other = t.evaluate(MINE)
        slot, w0 = st["slot"] or {}, (st["waiting"] or [{}])[0]
        wraps = [(slot.get("wrap") or [None, None])[1], ((w0 or {}).get("wrap") or [None, None])[1] if isinstance(w0, dict) else None]
        check("two wraps, a new paper each: each copy names its paper's own key, and each drawing comes back wrapped in its own"
              " (the picture's own length says which)",
              made.get("a") != made.get("b") and all(wraps) and wraps[0] != wraps[1] and "pad:wrap" not in st["keys"]
              and newest == made.get("b") and other == made.get("a"),
              json.dumps({"made": made, "the newest": newest, "the other": other, "keys": st["keys"], "named": wraps}))
        check("two wraps: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(4):
        print("\nOWNBYTES 4 — Keep for later files a waiting drawing with its photo")
        ctx, st, errs = two_tabs(b, lambda pg: add_photo(pg, "image.png", RED), lambda pg: add_photo(pg, "image.png", BLUE))
        t, terrs = visit(ctx)
        said = []
        t.evaluate("""() => { window.__said = []; const el = document.getElementById('toast'); if (!el) return;
          new MutationObserver(() => { const w = el.textContent.trim(); if (w) window.__said.push(w); }).observe(el, { childList: true, characterData: true, subtree: true }); }""")
        t.click(".othertab-later")
        try:
            until(t, "() => !document.querySelector('.othertab:not([hidden])')", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        said = t.evaluate("() => window.__said")
        drafts = [d for d in (t.evaluate("() => window.SkriblSavedDrafts.list()") or []) if (d.get("title") or "").startswith("From another tab")]
        still = t.evaluate(STATE, KEY)["waiting"]
        # The draft is opened on a Pad with no drawing of its own, so nothing is asked first: the newest drawing (its
        # photo blue) is taken out of the slot from a page with no editor.
        t.goto(BASE + "/api/skribls")
        t.evaluate("(k) => { localStorage.removeItem(k); localStorage.removeItem(k + ':owner'); }", KEY)
        t.close()
        opened = None
        if drafts:
            d = open_pad(ctx, f"/skribl-pad?draft={drafts[0]['id']}")
            try:
                until(d, PHOTO_ON, timeout=10000)
            except Exception:  # noqa: BLE001
                pass
            opened = {"photo": d.evaluate(PHOTO_ON), "rgb": d.evaluate(PHOTO_RGB), "points": d.evaluate("() => strokes.length")}
            d.close()
        check("Keep for later on a waiting drawing that has a photo: it is filed in Drafts WITH its own photo (red), the waiting"
              " copy goes, the note says where it went; and the draft, opened, has the photo and its line",
              len(drafts) == 1 and not still and any("Drafts" in w or "drafts" in w for w in said)
              and bool(opened) and opened["photo"] is True and near(opened["rgb"], RED) and opened["points"] > 0,
              json.dumps({"kept": len(drafts), "still waiting": len(still), "said": said, "opened": opened}))
        check("Keep for later: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(5):
        print("\nOWNBYTES 5 — a copy from before this, and a restore that writes nothing")
        ctx = b.new_context()
        ctx.add_init_script(SPY)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        before = pg.evaluate(STATE, KEY)
        # A reload of a copy that names its key: the photo is back, and the store was asked to write nothing.
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        until(pg, PHOTO_ON, timeout=10000)
        until(pg, "() => typeof _bytesAskedAt !== 'undefined' && draftIsDurable()", timeout=15000)
        pg.wait_for_timeout(4200)   # past where a copy from before this would be given its key (3 s): none is written
        calm = {"puts": [k for k in pg.evaluate("() => window.__puts") if k.startswith("pad:")], "rgb": pg.evaluate(PHOTO_RGB)}
        check("a copy that names its photo's key: a reload brings the photo back and writes no bytes (the store asked for no put)",
              calm["puts"] == [] and near(calm["rgb"], RED), json.dumps(calm))
        check("a copy that names its key: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A COPY FROM BEFORE THIS: a file named and no key, its bytes under the old one key. Made from a real drawing's
        # own copy (its key taken off) and laid in a clean browser as the old code left one, from a page with no editor.
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        old = pg.evaluate("""async (k) => { const d = JSON.parse(localStorage.getItem(k)), id = d.photoMeta.id;
          const rec = await SkriblDraftStore.get('pad:photo:' + id);
          delete d.photoMeta.id;
          return { id, text: JSON.stringify(d), bytes: Array.from(new Uint8Array(await rec.blob.arrayBuffer())), name: rec.name, type: rec.type }; }""", KEY)
        pg.close()
        ctx.close()
        ctx = b.new_context()
        ctx.add_init_script(SPY)
        seed = open_pad(ctx)            # the store is the editors' own page's: its bytes are laid from there...
        seed.evaluate("""(o) => SkriblDraftStore.put('pad:photo', { blob: new Blob([new Uint8Array(o.bytes)], { type: o.type }), name: o.name, type: o.type, savedAt: Date.now() })""", old)
        seed.goto(BASE + "/api/skribls")   # ...and its copy from a page with no editor, so nothing writes the slot after it
        seed.evaluate("([k, t]) => { localStorage.setItem(k, t); localStorage.removeItem(k + ':owner'); }", [KEY, old["text"]])
        seed.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PHOTO_ON, timeout=10000)
        back = {"rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        try:
            until(pg, "() => !!_mediaId.photo", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        own = pg.evaluate("() => _mediaId.photo")
        puts = [k for k in pg.evaluate("() => window.__puts") if k.startswith("pad:")]
        mid = pg.evaluate(STATE, KEY)       # the copy still names no key: the old one key is still this drawing's
        ink(pg, 60); kept(pg)
        after = pg.evaluate(STATE, KEY)
        named = ((after["slot"] or {}).get("photo") or [None, None])[1]
        check("a copy from before this (a file named, no key; its bytes under the old one key): the photo comes back (red), nothing"
              " asked for again; it is given a key of its own with ONE write, behind everything; and the next save names the"
              " key of its own",
              near(back["rgb"], RED) and back["asked for again"] is False and bool(own) and puts.count("pad:photo:" + str(own)) == 1
              and "pad:photo:" + str(own) in mid["keys"] and named == own,
              json.dumps({"back": back, "its own key": own, "puts": puts, "before the next save": mid, "the next save names": named}))
        pg.evaluate("() => padBytes.sweep()")   # (the page's own comes five seconds after it opened: asked for here too; whichever comes first moves it)
        until(pg, "() => SkriblDraftStore.keys().then((ks) => ks.indexOf('pad:photo') < 0)", timeout=9000)
        gone = pg.evaluate("() => SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:') === 0).sort())")
        place = pg.evaluate("(k) => { try { return [].concat((JSON.parse(localStorage.getItem(k + ':old')) || {})['pad:photo'] || [])[0] || null; } catch (e) { return 'unreadable'; } }", KEY)
        moved = "pad:photo:" + str((place or {}).get("id")) if isinstance(place, dict) else None
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        check("...and the sweep MOVES what the old one key held to a key of its own and writes its place and its name down (a"
              " page of the code before this may still hold it, and will name it by name alone); the old one key itself is"
              " gone, the drawing's own key is untouched, and a reload still has the photo",
              isinstance(place, dict) and place.get("name") == "image.png" and bool(place.get("id"))
              and gone == sorted(["pad:photo:" + str(own), moved]) and moved != "pad:photo:" + str(own)
              and pg.evaluate(PHOTO_ON) is True and near(pg.evaluate(PHOTO_RGB), RED),
              json.dumps({"its place": place, "left in the store": gone}))
        check("a copy from before this: no page errors", not errs, "; ".join(errs[:2]))

        # ...AND ITS KEY OF ITS OWN IS HELD WHILE IT IS WRITTEN. The store's writes are done off the page, so a key can
        # be in the store before the page hears that it is: nothing names it yet, this page made it, and no copy was
        # ever written with it. A sweep in that moment must leave it. Made to happen: the write lands, its answer is
        # kept back, the sweep runs, the answer is let through.
        held = pg.evaluate("""async () => { const S = SkriblDraftStore, put = S.put; let release; const gate = new Promise((r) => { release = r; });
          S.put = (k, v) => String(k).indexOf('pad:photo:') === 0 ? put.call(S, k, v).then((r) => gate.then(() => r)) : put.call(S, k, v);
          const was = _mediaId.photo; _mediaId.photo = null;      // as a file back from the old one key stands, before its own key
          const before = await S.keys();
          ownKeyFor('photo');
          let key = null;
          for (let i = 0; i < 80 && !key; i++) { key = (await S.keys()).find((k) => String(k).indexOf('pad:photo:') === 0 && before.indexOf(k) < 0) || null;
            if (!key) await new Promise((r) => setTimeout(r, 50)); }
          const taken = await padBytes.sweep();
          const stillThere = (await S.keys()).indexOf(key) >= 0;
          flushPadDraft();   // a copy written in this moment: the key is not this drawing's until its bytes are known to be there
          const namedEarly = (JSON.parse(localStorage.getItem('skribl_autosave_v1')).photoMeta || {}).id || null;
          release(); S.put = put;
          for (let i = 0; i < 80 && !_mediaId.photo; i++) await new Promise((r) => setTimeout(r, 50));
          return { key, taken, stillThere, namedEarly, named: _mediaId.photo ? 'pad:photo:' + _mediaId.photo : null }; }""")
        ink(pg, 90); kept(pg)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        check("...a key of its own still being written (in the store, its answer not yet back) is this page's to keep: a sweep in"
              " that moment leaves it, and a copy written in that moment names no key yet (its bytes are not known to be there);"
              " the page then holds it by that key, and a reload has the photo",
              bool(held["key"]) and held["stillThere"] is True and held["key"] not in held["taken"] and held["namedEarly"] is None
              and held["named"] == held["key"]
              and pg.evaluate(PHOTO_ON) is True and near(pg.evaluate(PHOTO_RGB), RED),
              json.dumps(held))

        # A PHOTO ASKED FOR AGAIN, PICKED BY HAND. Its bytes went missing (deleted here); the Pad asks for it; the person
        # picks it again. WHILE THE EDITOR IS STILL LOOKING AT THE FILE the copy says what it said (the record, by the
        # key whose bytes never came: one file's name and key, never one's name with another's key), and nothing is
        # written; ONCE IT HAS TAKEN IT the copy names the new file's own key, by itself, and its bytes are there.
        pg.evaluate("() => SkriblDraftStore.del('pad:photo:' + _mediaId.photo)")
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=10000)
        asked = pg.evaluate("() => ({ asked: !!pendingPhotoMeta, id: pendingPhotoMeta && pendingPhotoMeta.id })")
        pg.evaluate("""() => { const real = skriblDecodeCheckImage; window.__slow = true;
          skriblDecodeCheckImage = (f) => new Promise((r) => setTimeout(() => real(f).then(r), 1500)); }""")
        keys0 = pg.evaluate("() => SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:photo:') === 0).sort())")
        pg.set_input_files("#photoInput", {"name": "image.png", "mimeType": "image/png", "buffer": png(RED)})
        pg.wait_for_timeout(350)
        during = pg.evaluate("""(k) => { flushPadDraft(); const d = JSON.parse(localStorage.getItem(k));
          return SkriblDraftStore.keys().then((ks) => ({ reading: !photoAttached(), names: d.photoMeta ? [d.photoMeta.name, d.photoMeta.id || null] : null, holds: _mediaId.photo,
            keys: ks.filter(x => String(x).indexOf('pad:photo:') === 0).sort() })); }""", KEY)
        until(pg, PHOTO_ON, timeout=10000)
        took = pg.evaluate("() => _mediaId.photo")
        named = None
        for _ in range(40):                 # no line is drawn: the take itself has the copy written
            named = ((pg.evaluate(STATE, KEY)["slot"] or {}).get("photo") or [None, None])[1]
            if named and named == took:
                break
            pg.wait_for_timeout(250)
        kept(pg)
        there = "pad:photo:" + str(took) in pg.evaluate("() => SkriblDraftStore.keys()")
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        check("a photo asked for again and picked by hand: while the editor is still looking at the file the copy says what it"
              " said, the record's own name and key, and nothing is written to the store; once the editor has taken the file,"
              " the copy names the new file's own key by itself (nothing drawn), its bytes are there, and a reload has the"
              " photo, nothing asked for again",
              asked["asked"] is True and bool(asked["id"]) and during["reading"] is True and during["names"] == ["image.png", asked["id"]]
              and during["holds"] is None and during["keys"] == keys0
              and bool(took) and took != asked["id"] and named == took and there
              and pg.evaluate(PHOTO_ON) is True and pg.evaluate("() => !!pendingPhotoMeta") is False,
              json.dumps({"asked for": asked, "written while the editor looked": during, "taken under": took, "the copy then names": named}))
        check("a copy from before this, and after: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(6):
        print("\nOWNBYTES 6 — the sweep's rule")
        ctx = b.new_context()
        pg = open_pad(ctx)
        rule = pg.evaluate("""async () => {
          const NAME = 'ownbytes_rule', DAY = 864e5, now = Date.now();
          const clear = () => Object.keys(localStorage).filter((x) => x.indexOf(NAME) === 0).forEach((x) => localStorage.removeItem(x));
          // A store made for the row: the store's own verbs over a Map, and what each was asked.
          const made = (recs) => { const m = new Map(Object.entries(recs)), asked = [];
            return { m, asked, keys: async () => [...m.keys()], get: async (k) => m.get(k), put: async (k, v) => { asked.push('put ' + k); m.set(k, v); return true; },
                     del: async (k) => { asked.push('del ' + k); m.delete(k); return true; }, has: async (k) => m.has(k),
                     delIf: async (k, same) => { asked.push('delIf ' + k + (([].concat((JSON.parse(localStorage.getItem(NAME + ':old') || '{}'))[k] || [])[0] || {}).id ? '' : ' WITH ITS PLACE NOT WRITTEN'));
                       if (m.has(k) && same(m.get(k))) { m.delete(k); return true; } return false; } }; };
          const copy = (named) => JSON.stringify({ photoMeta: { name: 'x.png', id: named } });
          const run = async (o) => {
            clear();
            if (o.place) localStorage.setItem(NAME + ':old', typeof o.place === 'string' ? o.place : JSON.stringify(o.place));
            const store = made(Object.assign({ 'pad:photo:NAMED': { name: 'n' }, 'pad:photo:HELD': { name: 'h' }, 'pad:photo:THEIRS': { name: 't' },
              'pad:photo:NOBODYS': { name: 'x' }, 'pad:music:NOBODYS': { name: 'y' }, 'saved:index': {}, 'saved:abc': {}, 'flip:draft': {}, 'pad:photographs': {} }, o.recs || {}));
            if (o.store) o.store(store);
            const noted = [];
            const B = SkriblOtherTab.bytes({ name: NAME, store, bases: ['pad:photo', 'pad:music', 'pad:wrap'], live: () => ['HELD'],
              texts: () => ('texts' in o ? o.texts : [copy('NAMED')]), legacy: (base) => { if (o.legacy === 'throws') throw new Error('a copy will not read'); return (o.legacy || []).indexOf(base) >= 0; },
              hold: (ids) => { noted.push(ids.slice().sort().join()); return true; }, held: () => ('held' in o ? o.held : ['THEIRS']),
              loose: ['pad:wrap'] });
            const taken = (await B.sweep()).sort();
            let place = null; try { place = JSON.parse(localStorage.getItem(NAME + ':old')); } catch (e) { place = 'unreadable'; }
            const out = { taken, left: [...store.m.keys()].sort(), place, asked: store.asked.slice(), noted };
            if (o.then) out.then = await o.then(B, store);
            clear();
            return out;
          };
          const photo = { name: 'old.png', savedAt: now - 5000, blob: 'BYTES' };
          const tidy = (r) => { // a moved key's id is made as it is moved: said as MOVED, wherever it is
            const ids = Object.values((r.place && typeof r.place === 'object') ? r.place : {}).flatMap((v) => [].concat(v || [])).map((e) => e && e.id).filter(Boolean);
            return JSON.parse(ids.reduce((s, id) => s.split(id).join('MOVED'), JSON.stringify(r))); };
          const out = {};
          out.plain = await run({});
          out.unread = await run({ texts: null });
          out.notesUnread = await run({ held: null });
          out.placesUnread = await run({ place: '{"pad:photo":' });
          out.nothing = await run({ texts: [], held: [] });
          // THE OLD ONE KEYS
          out.oldNamed = tidy(await run({ recs: { 'pad:photo': photo, 'pad:wrap': { json: '{"a":1}' }, 'pad:wrap:NOBODYS': { json: '{}' } }, legacy: ['pad:photo', 'pad:wrap'],
            then: async (B, s) => { const f = await B.find('pad:photo', null, 'old.png'); return { found: f ? [f.id ? 'where it went' : 'the old one key', f.rec.name, f.rec.blob] : null }; } }));
          // ...and with no copy naming a paper so, the papers nobody names go
          out.notLoose = await run({ recs: { 'pad:wrap:NOBODYS': { json: '{}' } } });
          // ...and only the eight newest are kept so (all that are ever tried for such a copy): the older go
          const ten = Object.fromEntries(Array.from({ length: 10 }, (_, i) => ['pad:wrap:' + (now - (10 - i) * 1000).toString(36) + '.paper' + i, { json: '{}' }]));
          out.bound = await run({ recs: ten, legacy: ['pad:wrap'] });
          out.bound = { taken: out.bound.taken.filter((x) => x.indexOf('pad:wrap:') === 0).map((x) => x.slice(-6)).sort(),
                        left: out.bound.left.filter((x) => x.indexOf('pad:wrap:') === 0).map((x) => x.slice(-6)).sort() };
          out.oldMoved = tidy(await run({ recs: { 'pad:photo': photo, 'pad:wrap': { json: '{"a":1}' } },
            then: async (B, s) => ({ photo: s.m.get('pad:photo:' + (([].concat((JSON.parse(localStorage.getItem(NAME + ':old') || 'null') || {})['pad:photo'] || [])[0] || {}).id || 'NO PLACE WRITTEN')) || null,
                                     again: (await B.sweep()).sort(), left: [...s.m.keys()].filter((k) => /^pad:(photo|wrap)/.test(k)).length }) }));
          out.oldUnreadable = tidy(await run({ recs: { 'pad:photo': photo }, legacy: 'throws' }));
          // a page of the code before writes ANOTHER photo there after the first was moved, and that is moved too
          out.oldTwice = await run({ recs: { 'pad:photo': photo },
            then: async (B, s) => { s.m.set('pad:photo', { name: 'later.png', savedAt: now, blob: 'LATER' }); await B.sweep();
              const went = [].concat((JSON.parse(localStorage.getItem(NAME + ':old') || '{}') || {})['pad:photo'] || []);
              const f1 = await B.find('pad:photo', null, 'old.png'), f2 = await B.find('pad:photo', null, 'later.png');
              return { places: went.map((e) => e.name), first: f1 ? f1.rec.blob : null, second: f2 ? f2.rec.blob : null, under: s.m.has('pad:photo') }; } });
          // two pages tidy in the same instant, a photo by one and a song by the other: the second had read the list of places before the first wrote it
          clear();
          { const T = made({ 'pad:photo': photo, 'pad:music': { name: 'song.wav', savedAt: now, blob: 'SONG' } });
            const page = (base) => SkriblOtherTab.bytes({ name: NAME, store: T, bases: [base], texts: () => [], held: () => [], live: () => [] });
            const one = page('pad:photo'), two = page('pad:music'), get = Storage.prototype.getItem;
            await one.sweep();
            const before = null; let stale = true;
            Storage.prototype.getItem = function (k) { return stale && k === NAME + ':old' ? before : get.call(this, k); };
            const keyAt = Storage.prototype.key; Storage.prototype.key = function (i) { const k = keyAt.call(this, i); return stale && String(k).indexOf(NAME + ':old:') === 0 ? 'x' : k; };
            await two.sweep(); stale = false; Storage.prototype.getItem = get; Storage.prototype.key = keyAt;
            const third = SkriblOtherTab.bytes({ name: NAME, store: T, bases: ['pad:photo', 'pad:music'], texts: () => [], held: () => [], live: () => [] });
            const taken = await third.sweep(), f1 = await third.find('pad:photo', null, 'old.png'), f2 = await third.find('pad:music', null, 'song.wav');
            // ...and a month on nobody is asking: the places go, their own keys with them, and the bytes at the sweep after
            const real = Date.now; Date.now = () => real() + 31 * DAY; await third.sweep(); const keys = Object.keys(localStorage).filter((x) => x.indexOf(NAME + ':old') === 0).length;
            await third.sweep(); Date.now = real;
            out.twoTabs = { taken, photo: f1 && f1.rec.blob, song: f2 && f2.rec.blob, placesAMonthOn: keys, bytesThen: T.m.size }; }
          // another page wrote there between the copy and the delete: the delete finds another record, and leaves it
          out.oldChanged = tidy(await run({ recs: { 'pad:photo': photo }, store: (s) => { const put = s.put; s.put = async (k, v) => { const r = await put(k, v);
            if (k.indexOf('pad:photo:') === 0) s.m.set('pad:photo', { name: 'newer.png', savedAt: now, blob: 'NEWER' }); return r; }; } }));
          out.oldNoRoom = tidy(await run({ recs: { 'pad:photo': photo }, store: (s) => { s.put = async () => { throw new Error('full'); }; } }));
          // WHERE AN OLD ONE KEY'S BYTES WENT IS REMEMBERED: a month, and for as long after as a copy names that kind with no key
          const at = (days) => ({ 'pad:photo': { id: 'WENT', name: 'old.png', at: now - days * DAY } });
          out.placeNew = await run({ recs: { 'pad:photo:WENT': { name: 'old.png' } }, place: at(29) });
          out.placeOld = await run({ recs: { 'pad:photo:WENT': { name: 'old.png' } }, place: at(31) });
          out.placeOldWanted = await run({ recs: { 'pad:photo:WENT': { name: 'old.png' } }, place: at(31), legacy: ['pad:photo'] });
          // find(): the record a copy means
          clear();
          const S = made({ 'pad:photo:ONE': { name: 'one.png' }, 'pad:photo': { name: 'old.png' }, 'pad:music:WENT': { name: 'song.wav' } });
          localStorage.setItem(NAME + ':old', JSON.stringify({ 'pad:music': { id: 'WENT', name: 'song.wav', at: now }, 'pad:photo': { id: 'GONE', name: 'other.png', at: now } }));
          const F = SkriblOtherTab.bytes({ name: NAME, store: S, bases: ['pad:photo', 'pad:music', 'pad:wrap'], texts: () => [] });
          const f = async (base, id, name) => { const r = await F.find(base, id, name); return r ? [r.key, r.id, r.rec.name] : null; };
          out.find = { byKey: await f('pad:photo', 'ONE', 'one.png'), noSuchKey: await f('pad:photo', 'NONE', 'one.png'), oldKey: await f('pad:photo', null, 'old.png'),
                       moved: await f('pad:music', null, 'song.wav'), movedOtherName: await f('pad:music', null, 'other.wav'),
                       oldKeyOtherName: await f('pad:photo', null, 'mine.png') };
          // ...an old page has written ANOTHER photo under the old one key since this copy's was moved from there
          clear();
          const S2 = made({ 'pad:photo': { name: 'newer.png' }, 'pad:photo:WENT': { name: 'old.png' } });
          localStorage.setItem(NAME + ':old', JSON.stringify({ 'pad:photo': { id: 'WENT', name: 'old.png', at: now } }));
          const F2 = SkriblOtherTab.bytes({ name: NAME, store: S2, bases: ['pad:photo'], texts: () => [] });
          out.find.movedPastAnother = await F2.find('pad:photo', null, 'old.png').then((r) => r ? [r.key, r.id, r.rec.name] : null);
          // ...several moved by one name: the newest that is still there (the places are kept the newest first)
          clear();
          const S3 = made({ 'pad:photo:SECOND': { name: 'a.png', blob: 'second' }, 'pad:photo:FIRST': { name: 'a.png', blob: 'first' } });
          localStorage.setItem(NAME + ':old', JSON.stringify({ 'pad:photo': [{ id: 'GONE', name: 'a.png', at: now }, { id: 'SECOND', name: 'a.png', at: now - 5 },
                                                                            { id: 'FIRST', name: 'a.png', at: now - 9 }] }));
          const F3 = SkriblOtherTab.bytes({ name: NAME, store: S3, bases: ['pad:photo'], texts: () => [] });
          out.find.newestStillThere = await F3.find('pad:photo', null, 'a.png').then((r) => r ? [r.key, r.rec.blob] : null);
          // places(): a paper named with no key
          const P = made({ 'pad:wrap': { json: '{}' }, ['pad:wrap:' + (now - 3000).toString(36) + '.aaaaaaaa']: { json: 'older' }, ['pad:wrap:' + (now - 1000).toString(36) + '.bbbbbbbb']: { json: 'newer' },
                           'pad:wrap:WENT': { json: 'went' }, 'pad:photo:ONE': {} });
          localStorage.setItem(NAME + ':old', JSON.stringify({ 'pad:wrap': { id: 'WENT', name: null, at: now } }));
          const PB = SkriblOtherTab.bytes({ name: NAME, store: P, bases: ['pad:wrap'], texts: () => [] });
          out.places = (await PB.places('pad:wrap')).map((x) => P.m.get(x.key).json);
          // has(): there, not there, and could not ask
          const H = made({ 'pad:photo:ONE': {} });
          const HB = SkriblOtherTab.bytes({ name: NAME, store: H, bases: ['pad:photo'], texts: () => [] });
          const dead = Object.assign({}, H, { has: async () => { throw new Error('no answer'); } });
          const DB = SkriblOtherTab.bytes({ name: NAME, store: dead, bases: ['pad:photo'], texts: () => [] });
          out.has = [await HB.has('pad:photo', 'ONE'), await HB.has('pad:photo', 'TWO'), await DB.has('pad:photo', 'ONE').then(() => 'answered', () => 'could not ask')];
          // mint(): held from the moment it is made, and forgotten at the next asking if the page never took it up
          const notes = [];
          const MB = SkriblOtherTab.bytes({ name: NAME, store: H, bases: ['pad:photo'], texts: () => [], live: () => ['HELD'], hold: (ids) => { notes.push(ids.slice()); return true; } });
          const id = MB.mint(), atOnce = notes.length === 1 && notes[0].indexOf(id) >= 0 && notes[0].indexOf('HELD') >= 0;
          await new Promise((r) => setTimeout(r, 0));
          MB.note();
          out.mint = { atOnce, key: [MB.key('pad:photo', id) === 'pad:photo:' + id, MB.key('pad:photo', null)], later: notes[notes.length - 1] };
          clear();
          return out; }""")
        ELSE = ["flip:draft", "pad:photographs", "saved:abc", "saved:index"]
        check("the sweep: a key goes when no copy names it, this page does not hold it and no other page's note names it, and it"
              " goes at once, whenever it was made (a photo's, a song's); what a copy names, what this page holds and what"
              " another page holds stay; so does every key that is not one of these kinds; and this page's own note is said"
              " again as it sweeps",
              rule["plain"]["taken"] == ["pad:music:NOBODYS", "pad:photo:NOBODYS"]
              and rule["plain"]["left"] == sorted(ELSE + ["pad:photo:NAMED", "pad:photo:HELD", "pad:photo:THEIRS"])
              and rule["plain"]["noted"] == ["HELD"],
              json.dumps(rule["plain"]))
        check("...and NOTHING goes if the copies cannot all be read, or the other pages' notes, or where the old keys' bytes went;"
              " with no copy, no note and nothing held but this page's own, everything else does",
              rule["unread"]["taken"] == [] and rule["notesUnread"]["taken"] == [] and rule["placesUnread"]["taken"] == []
              and rule["nothing"]["taken"] == ["pad:music:NOBODYS", "pad:photo:NAMED", "pad:photo:NOBODYS", "pad:photo:THEIRS"]
              and "pad:photo:HELD" in rule["nothing"]["left"],
              json.dumps({"copies unread": rule["unread"]["taken"], "notes unread": rule["notesUnread"]["taken"],
                          "places unread": rule["placesUnread"]["taken"], "nobody but this page": rule["nothing"]["taken"]}))
        om = rule["oldMoved"]
        first = lambda v: (v[0] if isinstance(v, list) and v else v) or {}  # noqa: E731
        om_place = first(((om.get("place") if isinstance(om.get("place"), dict) else None) or {}).get("pad:photo"))
        on = rule["oldNamed"]
        on_place = first(((on.get("place") if isinstance(on.get("place"), dict) else None) or {}).get("pad:photo"))
        om_photo = om["then"].get("photo") or {}
        check("an old one key is MOVED by the first sweep that sees it, even one a copy still names by name alone (it stayed"
              " where it was for as long as one did, where the version before, put back, draws it under any drawing whose"
              " photo has that name): the copy finds it where it went, by its name",
              "pad:photo" in on["taken"] and "pad:wrap" in on["taken"] and "pad:photo" not in on["left"] and "pad:wrap" not in on["left"]
              and on_place.get("name") == "old.png" and on_place.get("id") == "MOVED"
              and (on.get("then") or {}).get("found") == ["where it went", "old.png", "BYTES"],
              json.dumps(on))
        check("...and while a copy names a PAPER with no key (a paper has no name: its bytes are found among the papers kept), no"
              " paper is taken, whoever sweeps; a photo's and a song's that nothing names still go; with no copy naming a"
              " paper so, the papers nobody names go too",
              "pad:wrap:NOBODYS" in on["left"] and "pad:photo:NOBODYS" in on["taken"] and "pad:music:NOBODYS" in on["taken"]
              and "pad:wrap:NOBODYS" in rule["notLoose"]["taken"],
              json.dumps({"a copy names a paper with no key": [on["taken"], on["left"]], "none does": rule["notLoose"]["taken"]}))
        check("...and of the papers kept for such a copy, only the eight newest that nothing names (all that are ever tried for"
              " it): the older go, so they do not pile up without end",
              rule["bound"] == {"taken": ["paper0", "paper1"], "left": ["paper" + str(i) for i in range(2, 10)]}, json.dumps(rule["bound"]))
        check("...one that no copy names is MOVED, never just deleted: copied whole to a key of its own FIRST, its place and its name"
              " written down SECOND, and deleted LAST, by the store's own compare-and-delete; the next sweep leaves the moved"
              " bytes where they are",
              "pad:photo" in om["taken"] and "pad:wrap" in om["taken"] and "pad:photo" not in om["left"] and "pad:wrap" not in om["left"]
              and om_place.get("name") == "old.png" and om_place.get("id") == "MOVED"
              and [x.replace("pad:photo:MOVED", "its own key") for x in om["asked"] if "pad:photo" in x and "NOBODYS" not in x] == ["put its own key", "delIf pad:photo"]
              and om_photo == {"name": "old.png", "savedAt": om_photo.get("savedAt"), "blob": "BYTES"}
              and om["then"]["again"] == [] and om["then"]["left"] >= 5,
              json.dumps(om))
        check("...if another page has written there meanwhile, the delete finds another record and LEAVES it (the copy made is"
              " then nobody's, and the newer record is moved by the next sweep); if the copy cannot be written the old one key"
              " is not touched at all; and a copy that will not read changes none of this (it is moved, copied first)",
              "pad:photo" in rule["oldChanged"]["left"] and "pad:photo" not in rule["oldChanged"]["taken"]
              and "pad:photo" in rule["oldNoRoom"]["left"] and rule["oldNoRoom"]["place"] in (None, {})
              and "pad:photo" in rule["oldUnreadable"]["taken"]
              and [x.replace("pad:photo:MOVED", "its own key") for x in rule["oldUnreadable"]["asked"] if "pad:photo" in x and "NOBODYS" not in x] == ["put its own key", "delIf pad:photo"],
              json.dumps({"written there meanwhile": rule["oldChanged"], "no room for the copy": rule["oldNoRoom"]["left"], "a copy will not read": rule["oldUnreadable"]}))
        check("...an old one key moved TWICE (a page of the code before wrote another photo there after the first had been moved):"
              " both places are remembered, the newest first, each copy finds its own by its name, and nothing is left under"
              " the old one key",
              (rule["oldTwice"].get("then") or {}) == {"places": ["later.png", "old.png"], "first": "BYTES", "second": "LATER", "under": False},
              json.dumps(rule["oldTwice"].get("then")))
        check("two pages tidying in the same instant, a photo moved by one and a song by the other, the second not having seen the first's list: both places are remembered,"
              " each file is found by its name and none is taken; a month on, the places go, and at the sweep after the bytes",
              rule["twoTabs"] == {"taken": [], "photo": "BYTES", "song": "SONG", "placesAMonthOn": 0, "bytesThen": 0}, json.dumps(rule["twoTabs"]))
        check("where an old one key's bytes went is remembered a month, and they are kept that long whoever names them; after a month"
              " the place is forgotten and they go, unless a copy still names a file of that kind with no key",
              "pad:photo:WENT" in rule["placeNew"]["left"] and "pad:photo:WENT" in rule["placeOld"]["taken"] and rule["placeOld"]["place"] in (None, {})
              and "pad:photo:WENT" in rule["placeOldWanted"]["left"] and bool(rule["placeOldWanted"]["place"]),
              json.dumps({"29 days": rule["placeNew"]["taken"], "31 days": [rule["placeOld"]["taken"], rule["placeOld"]["place"]],
                          "31 days, still wanted": [rule["placeOldWanted"]["taken"], rule["placeOldWanted"]["place"]]}))
        check("the record a copy means: under its own key when it names one (and nothing else if that is not there); named with no key,"
              " under the old one key when the name is the copy's, else where that key's bytes were moved to, by the same name"
              " (so too when an old page has since written another photo under the old one key; of several moved by one name,"
              " the newest that is still there); what is under the old one key by another name, with nothing moved by the"
              " copy's, is handed back as it is, for the caller to say whose",
              rule["find"] == {"byKey": ["pad:photo:ONE", "ONE", "one.png"], "noSuchKey": None, "oldKey": ["pad:photo", None, "old.png"],
                               "moved": ["pad:music:WENT", "WENT", "song.wav"], "movedOtherName": None,
                               "oldKeyOtherName": ["pad:photo", None, "old.png"],
                               "movedPastAnother": ["pad:photo:WENT", "WENT", "old.png"],
                               "newestStillThere": ["pad:photo:SECOND", "second"]},
              json.dumps(rule["find"]))
        check("a paper named with no key has no name to go by: the places to try are the old one key, then where its bytes were moved"
              " to, then the papers kept, the newest first",
              rule["places"] == ["{}", "went", "newer", "older"], json.dumps(rule["places"]))
        check("...a key is the kind and the id ('pad:photo:q'), the old one key with none; a new one is held by this page from the"
              " moment it is made (said in its note before it is handed over), and dropped from the note at the next asking if"
              " the page never took it up; and the store says there, not there, or that it could not be asked",
              rule["mint"]["atOnce"] is True and rule["mint"]["key"] == [True, "pad:photo"] and rule["mint"]["later"] == ["HELD"]
              and rule["has"] == [True, False, "could not ask"],
              json.dumps({"mint": rule["mint"], "has": rule["has"]}))
        lists = pg.evaluate("""() => { const k = 'ownbytes_test_slot', s = SkriblOtherTab.slot(k), out = {};
          const clear = () => Object.keys(localStorage).filter((x) => x.indexOf(k) === 0).forEach((x) => localStorage.removeItem(x));
          clear(); out.empty = s.texts();
          localStorage.setItem(k, 'NEWEST'); localStorage.setItem(k + ':owner', JSON.stringify({ w: 'x', at: 1 }));
          localStorage.setItem(k + ':waiting:one', JSON.stringify({ w: 'one', at: 2, data: 'ONE' }));
          localStorage.setItem(k + ':waiting:' + s.id, JSON.stringify({ w: s.id, at: 3, data: 'MINE' }));
          out.all = (s.texts() || ['NOT GIVEN']).slice().sort();
          localStorage.setItem(k + ':waiting:two', '{"w":"two","at":4,"da');           // a copy that will not read
          out.unreadable = s.texts();
          localStorage.setItem(k + ':waiting:two', JSON.stringify({ w: 'two', at: 4 }));   // a copy with no drawing in it
          out.hollow = s.texts();
          clear();
          // THE NOTES: what each page holds
          const DAY = 864e5, now = Date.now(), note = (who, at, ids) => localStorage.setItem(k + ':holds:' + who, JSON.stringify({ at, ids }));
          out.none = s.held();
          s.hold(['B', 'A']);
          out.mine = (JSON.parse(localStorage.getItem(k + ':holds:' + s.id) || 'null') || {}).ids || 'NO NOTE WRITTEN';
          out.notMine = s.held();                                   // this page's own note is not another's
          note('awake', now - 60000, ['X']); note('asleep', now - 6 * DAY, ['Y']); note('dead', now - 8 * DAY, ['Z']); note('ahead', now + DAY, ['W']);
          out.others = (s.held() || ['NOT GIVEN']).slice().sort();
          out.deadGone = localStorage.getItem(k + ':holds:dead') === null && localStorage.getItem(k + ':holds:asleep') !== null;
          localStorage.setItem(k + ':holds:torn', '{"at":1,"ids":[');
          out.torn = s.held();
          localStorage.removeItem(k + ':holds:torn');
          // a note taken away from outside (the browser's storage cleared) is written again at the next saying
          s.hold(['B', 'A']); localStorage.removeItem(k + ':holds:' + s.id); s.hold(['B', 'A']);
          out.heldAgain = localStorage.getItem(k + ':holds:' + s.id) !== null;
          s.hold([]); out.nothingHeld = localStorage.getItem(k + ':holds:' + s.id);
          s.hold(['A']); s.unhold(); out.unheld = localStorage.getItem(k + ':holds:' + s.id);
          // amend(): this tab's own copy, where it waits, said again; and only if one waits
          clear();
          localStorage.setItem(k, 'NEWEST'); localStorage.setItem(k + ':owner', JSON.stringify({ w: 'x', at: 1 }));
          out.amendNone = [s.amend('MINE AGAIN'), localStorage.getItem(k + ':waiting:' + s.id), localStorage.getItem(k)];
          localStorage.setItem(k + ':waiting:' + s.id, JSON.stringify({ w: s.id, at: 77, data: 'MINE' }));
          const said = s.amend('MINE AGAIN'), rec = JSON.parse(localStorage.getItem(k + ':waiting:' + s.id) || 'null') || {};
          out.amendMine = [said, rec.w === s.id, rec.at, rec.data, localStorage.getItem(k), JSON.parse(localStorage.getItem(k + ':owner')).w];
          clear(); return out; }""")
        verbs = pg.evaluate("""async () => { const S = SkriblDraftStore, k = 'ownbytes:probe', out = {};
          await S.put(k, { n: 1, savedAt: 5 });
          out.has = [await S.has(k), await S.has('ownbytes:never')];
          out.notSame = [await S.delIf(k, (r) => r.n === 2), await S.has(k)];
          out.asked = null; await S.delIf(k, (r) => { out.asked = { n: r.n, savedAt: r.savedAt }; return false; });
          out.same = [await S.delIf(k, (r) => r.n === 1), await S.has(k)];
          out.gone = await S.delIf(k, () => true);
          out.throws = [await S.put(k, { n: 3 }), await S.delIf(k, () => { throw new Error('no'); }), await S.has(k)];
          await S.del(k);
          return out; }""")
        dead = old_page(ctx)     # the store's own module again, in a page whose IndexedDB will not open
        silent = dead.evaluate("""async (src) => { indexedDB.open = function () { throw new DOMException('the connection is gone', 'InvalidStateError'); };
          delete window.SkriblDraftStore; (0, eval)(src);
          const S = window.SkriblDraftStore;
          return { keys: await S.keys().then((ks) => ks.length, () => 'rejected'), has: await S.has('pad:photo:x').then((v) => 'answered ' + v, () => 'rejected'),
                   delIf: await S.delIf('pad:photo', () => true).then((v) => 'answered ' + v, () => 'rejected') }; }""",
                               open(os.path.join(LIBS, "draftstore.js"), encoding="utf-8").read())
        dead.close()
        check("the store's own two new verbs, asked of the store itself: has() says there and not there without reading a record;"
              " delIf() hands its question the record as stored, deletes only on a yes (a no, a question that throws, a key that is"
              " not there: nothing goes), in one transaction",
              verbs == {"has": [True, False], "notSame": [False, True], "asked": {"n": 1, "savedAt": 5}, "same": [True, False], "gone": False,
                        "throws": [True, False, True]},
              json.dumps(verbs))
        check("...and a store that does not answer: its list of keys comes back empty, as it always has, but has() and delIf() are"
              " REFUSED, so that \"could not ask\" is never read as \"not there\"",
              silent == {"keys": 0, "has": "rejected", "delIf": "rejected"}, json.dumps(silent))
        check("...the slot's own list is every copy it keeps (the newest, each waiting one, this tab's own too), or NOTHING: one"
              " copy that will not read, or has no drawing in it, and the list is not given at all",
              {x: lists[x] for x in ("empty", "all", "unreadable", "hollow")} == {"empty": [], "all": ["MINE", "NEWEST", "ONE"], "unreadable": None, "hollow": None},
              json.dumps(lists))
        check("...and each page's note of what it holds: written as it is said (nothing held is no note), taken away when the page"
              " says so; every OTHER page's note is read, one six days old and one from a clock that was ahead too; one eight days"
              " old is a page that died without saying so, left out and removed; and one that will not read, and nothing is given",
              lists["none"] == [] and lists["mine"] == ["A", "B"] and lists["notMine"] == [] and lists["others"] == ["W", "X", "Y"]
              and lists["deadGone"] is True and lists["torn"] is None and lists["nothingHeld"] is None and lists["unheld"] is None,
              json.dumps({x: lists[x] for x in ("none", "mine", "notMine", "others", "deadGone", "torn", "nothingHeld", "unheld")}))
        check("...and a page's note that is no longer there (the browser's storage cleared under it) is written again the next"
              " time the page says what it holds, not ten minutes on", lists.get("heldAgain") is True, json.dumps(lists.get("heldAgain")))
        check("...and a tab's own copy, where it WAITS, said again (amend): written where it waits, as left when it was; the slot"
              " and whose it is are not touched; and where none of its own waits nothing is written (a copy another tab has"
              " opened or filed since is not made again)",
              lists.get("amendNone") == [False, None, "NEWEST"] and lists.get("amendMine") == [True, True, 77, "MINE AGAIN", "NEWEST", "x"],
              json.dumps({"none waits": lists.get("amendNone"), "its own waits": lists.get("amendMine")}))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(7):
        print("\nOWNBYTES 7 — a file let go")
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        had = pg.evaluate(STATE, KEY)
        pg.evaluate(BIN)
        until(pg, "() => !photoAttached()", timeout=8000)
        now = pg.evaluate(STATE, KEY)
        taken = pg.evaluate("() => padBytes.sweep(false)")
        check("a photo removed: the copy written as it goes names no photo; and, nobody else holding it, the sweep takes its bytes at once",
              bool((had["slot"] or {}).get("photo")) and len(had["keys"]) == 1 and (now["slot"] or {}).get("photo") is None
              and taken == had["keys"] and pg.evaluate(STATE, KEY)["keys"] == [],
              json.dumps({"before": had, "after": now, "the sweep took": taken}))
        # A PHOTO CHANGED FOR ANOTHER, once the first is kept and named: the first one's bytes are nobody's after the
        # next save, and the pick itself asks for the sweep that takes them (five seconds on). Nothing else is waiting
        # to sweep: the one the page asked for as it opened, and the removal's, are called off first.
        pg.evaluate("() => { clearTimeout(_sweepTimer); }")
        pg.set_input_files("#photoInput", {"name": "first.png", "mimeType": "image/png", "buffer": png(RED)})
        until(pg, PHOTO_ON, timeout=8000)
        kept(pg)
        first = pg.evaluate("() => _mediaId.photo")
        pg.evaluate("() => { clearTimeout(_sweepTimer); }")
        pg.set_input_files("#photoInput", {"name": "second.png", "mimeType": "image/png", "buffer": png(BLUE)})
        until(pg, "(f) => !!_mediaId.photo && _mediaId.photo !== f", arg=first, timeout=8000)
        kept(pg)
        second = pg.evaluate("() => _mediaId.photo")
        both = pg.evaluate("() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:photo:') === 0).sort())")
        # (Asked in a loop, each answer awaited: a wait_for_function whose question answers with a promise takes the
        # promise for its yes.)
        left = None
        for _ in range(60):
            left = pg.evaluate("() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:photo:') === 0).sort())")
            if left == ["pad:photo:" + str(second)]:
                break
            pg.wait_for_timeout(250)
        check("a photo changed for another: both are in the store as the second is kept; then the first one's bytes, which no copy"
              " names any more, are taken by the sweep the pick itself asked for, and the second's are kept",
              bool(first) and bool(second) and first != second and "pad:photo:" + str(second) in both and "pad:photo:" + str(first) in both
              and left == ["pad:photo:" + str(second)]
              and ((pg.evaluate(STATE, KEY)["slot"] or {}).get("photo") or [None, None])[1] == second,
              json.dumps({"first": first, "second": second, "in the store as the second was kept": both, "left": left}))
        check("letting go: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # WHAT NO DRAWING NAMES AND NOBODY HOLDS IS TIDIED BY THE PAGE ITSELF, a little after it opens: bytes left by a
        # tab that was closed before it wrote (a key of its own nobody names) go; and an old one key no copy needs is
        # MOVED to a key of its own, its place written down (a page of the code before this may still hold it). Laid in
        # the store from the Pad's own page, which is left before its own sweep; then the Pad is opened and waited on.
        ctx = b.new_context()
        seed = open_pad(ctx)
        left0 = seed.evaluate("""async () => { const bytes = new Blob(['left behind'], { type: 'image/png' });
          await SkriblDraftStore.put('pad:photo:' + (Date.now() - 5000).toString(36) + '.leftover', { blob: bytes, name: 'x.png', type: 'image/png', savedAt: Date.now() });
          await SkriblDraftStore.put('pad:music', { blob: bytes, name: 'old.wav', type: 'audio/wav', savedAt: Date.now() });
          return (await SkriblDraftStore.keys()).filter(k => String(k).indexOf('pad:') === 0).sort(); }""")
        seed.goto(BASE + "/api/skribls")
        seed.close()
        pg = open_pad(ctx)
        gone0, place0 = None, None
        for _ in range(60):
            gone0 = pg.evaluate("() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('pad:') === 0).sort())")
            place0 = pg.evaluate("(k) => { try { return [].concat((JSON.parse(localStorage.getItem(k + ':old')) || {})['pad:music'] || [])[0] || null; } catch (e) { return null; } }", KEY)
            if place0 and gone0 == ["pad:music:" + str(place0.get("id"))]:
                break
            pg.wait_for_timeout(250)
        check("what no drawing names and nobody holds is tidied by the page itself, a little after it opens: bytes a closed tab left"
              " under a key nobody names are taken; and an old one key no copy needs is moved to a key of its own, its place and"
              " name written down, the old one key gone",
              len(left0) == 2 and "pad:music" in left0 and bool(place0) and place0.get("name") == "old.wav"
              and gone0 == ["pad:music:" + str(place0.get("id"))],
              json.dumps({"laid": left0, "left": gone0, "the old key's place": place0}))
        ctx.close()

        # ONE DRAWING OPEN IN TWO TABS. A draws it on a photo; B opens the Pad and has the same drawing, the same photo.
        # A removes the photo. B still shows it: its bytes are B's to keep, and B's reload has them.
        ctx = b.new_context()
        a = open_pad(ctx)
        errs = []
        a.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a, -160); add_photo(a, "image.png", RED); kept(a)
        bb = open_pad(ctx)
        bb.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(bb, PHOTO_ON, timeout=10000)
        kept(bb)
        key = bb.evaluate("() => 'pad:photo:' + _mediaId.photo")
        a.evaluate(BIN)
        until(a, "() => !photoAttached()", timeout=8000)
        swept = a.evaluate("""(k) => padBytes.sweep().then((taken) => ({ taken, 'the other page says it holds it': (padSlot.held() || []).indexOf(k.slice('pad:photo:'.length)) >= 0 }))""", key)
        there = bb.evaluate("(k) => SkriblDraftStore.get(k).then(r => !!(r && r.blob), () => false)", key)
        ink(bb, 60); kept(bb)
        bb.reload(wait_until="load")
        until(bb, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(bb, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        after = {"photo": bb.evaluate(PHOTO_ON), "rgb": bb.evaluate(PHOTO_RGB), "asked for again": bb.evaluate("() => !!pendingPhotoMeta")}
        check("one drawing open in two tabs, and one removes the photo: the other page's own note says it holds it, so the sweep"
              " takes nothing; the photo it still shows is still in the store, and after it draws on and loads again it has the"
              " photo (red), nothing asked for again",
              swept == {"taken": [], "the other page says it holds it": True} and there is True and after["photo"] is True and near(after["rgb"], RED)
              and after["asked for again"] is False,
              json.dumps({"the sweep in the tab that removed it": swept, "still in the store": there, "the other tab after a reload": after}))
        check("two tabs, one drawing: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(8):
        print("\nOWNBYTES 8 — a holder puts back what is missing")
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); kept(pg)
        key = pg.evaluate("() => 'pad:photo:' + _mediaId.photo")
        gone = pg.evaluate("(k) => SkriblDraftStore.del(k).then(() => SkriblDraftStore.keys()).then(ks => ks.indexOf(k) < 0)", key)
        pg.evaluate(ASK_NEXT)   # the asking is spaced half a minute apart; this is the next one
        ink(pg, 80)
        back = False
        for _ in range(80):
            if pg.evaluate("(k) => SkriblDraftStore.get(k).then(r => !!(r && r.blob && r.blob.size > 0), () => false)", key):
                back = True
                break
            pg.wait_for_timeout(250)
        kept(pg)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
        except Exception:  # noqa: BLE001
            pass
        after = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        check("the bytes deleted under an open tab: after its next save they are written again from the file in hand, under the same"
              " key, and a reload has the photo, nothing asked for again",
              gone is True and back and after == {"photo": True, "rgb": after["rgb"], "asked for again": False} and near(after["rgb"], RED),
              json.dumps({"deleted": gone, "written again": back, "after a reload": after}))
        check("a holder: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(9):
        print("\nOWNBYTES 9 — a pick the editor refuses changes nothing")
        ctx = b.new_context()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "image.png", RED); add_song(pg, "song.wav", 0.4); kept(pg)
        HELD = """() => ({ photo: [_mediaId.photo, _mediaFile.photo && _mediaFile.photo.name, mediaDraft.photo],
                          music: [_mediaId.music, _mediaFile.music && _mediaFile.music.name, mediaDraft.music], on: photoAttached() })"""
        held = pg.evaluate(HELD)
        SAME = "(h) => _mediaId.photo === h.photo[0] && !!_mediaFile.photo && _mediaFile.photo.name === h.photo[1] && _mediaId.music === h.music[0] && !!_mediaFile.music && _mediaFile.music.name === h.music[1]"
        seen = {}
        for what, sel, f in (("a text file as a photo", "#photoInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a picture"}),
                             ("a picture that will not open", "#photoInput", {"name": "broken.png", "mimeType": "image/png", "buffer": b"\x89PNG\r\n\x1a\n" + b"no picture here" * 8}),
                             ("a text file as a song", "#musicInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a song"})):
            pg.set_input_files(sel, f)
            try:
                # Taken for the drawing's as it is picked, and handed back as the editor refuses it: waited for by name.
                until(pg, SAME, arg=held, timeout=10000)
            except Exception:  # noqa: BLE001 -- the row says what is held
                pass
            pg.wait_for_timeout(300)   # (a refusal already said: nothing more is on its way)
            seen[what] = pg.evaluate(HELD)
        ink(pg, 70); kept(pg)
        st = pg.evaluate(STATE, KEY)
        pg.reload(wait_until="load")
        until(pg, "() => window.__skriblBoot && window.__skriblBoot.pad", timeout=20000)
        try:
            until(pg, PHOTO_ON, timeout=10000)
            until(pg, "() => !!(audioEl && audioEl._fileName) && Number.isFinite(audioDuration) && audioDuration > 0", timeout=15000)
        except Exception:  # noqa: BLE001
            pass
        after = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB),
                 "song": pg.evaluate("() => (audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null"),
                 "asked for again": pg.evaluate("() => [!!pendingPhotoMeta, !!pendingMusicMeta]")}
        slot = st["slot"] or {}
        check("a file the editor refuses, picked over a photo and over a song (a text file, a picture that will not open): the page"
              " holds the file, the key and the state it held, the photo still on the page; the copy written after names the same"
              " keys; and a reload has the photo (red) and the song (0.4 s), nothing asked for again",
              all(v == held for v in seen.values()) and len(seen) == 3 and held["photo"][2] == "durable" and held["music"][2] == "durable"
              and (slot.get("photo") or [None, None])[1] == held["photo"][0] and (slot.get("music") or [None, None])[1] == held["music"][0]
              and after["photo"] is True and near(after["rgb"], RED) and after["song"] == 0.4 and after["asked for again"] == [False, False],
              json.dumps({"held": held, "after each refusal": seen, "the copy names": [slot.get("photo"), slot.get("music")], "after a reload": after}))
        check("a refused pick: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # =========================================================================================================
    # THE EDGES: what the fix's own cold read found (Dec 25), each made to happen here before it was mended.
    # ---------------------------------------------------------------------------------------------------------
    if part(10):
        print("\nOWNBYTES 10 — a page of the code before, still open beside a page of this")
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); add_song(pg, "song.wav", 0.4); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        old = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        have = bool(old.get("photo")) and bool(old.get("music")) and bool(old.get("wrap")) and bool(made)

        def beside(sleeps):
            """The old page has a drawing on a photo, with a song, wrapped in a new paper, and stays open. A page of this
            code opens the Pad (the same drawing: it is the newest), draws on, and takes away what no drawing names.
            Then the old page draws on. Both close. The next visit opens the old page's drawing: with what?"""
            ctx = b.new_context()
            o = old_page(ctx)
            o.evaluate(LAY_OLD, old)
            n = open_pad(ctx)
            errs = []
            n.on("pageerror", lambda e: errs.append(str(e)[:160]))
            first = shown(n)
            # Each file is given a key of its own a little after it is back (three seconds, behind everything), and the
            # copy names it from the save after that.
            until(n, "() => !!_mediaId.photo && !!_mediaId.music", timeout=15000)
            ink(n, 60); kept(n); quiet(n)
            named = n.evaluate(STATE, KEY)["slot"]
            if sleeps:
                unanswering(o)
                n.wait_for_timeout(150)
            taken = n.evaluate("() => padBytes.sweep(true)")
            n.wait_for_timeout(500)
            o.evaluate("(t) => window.O.write(t)", old["text2"])   # (waits for the old page to be back)
            n.close(); o.close()
            t = open_pad(ctx)
            t.on("pageerror", lambda e: errs.append(str(e)[:160]))
            got = shown(t, title=True)
            ctx.close()
            return first, named, taken, got, errs

        for sleeps, label in ((False, "awake"), (True, "answering nothing while this page takes away what nobody names")):
            first, named, taken, got, errs = beside(sleeps)
            check(f"an old page ({label}): the page of this code opens its drawing whole (the photo, the song, the paper) and names"
                  f" keys of its own for them",
                  have and first["photo"] is True and near(first["rgb"], RED) and first["song"] == 0.4 and first["paper"] == made
                  and bool(named) and all((named.get(x) or [None, None])[1] for x in ("photo", "music", "wrap")),
                  json.dumps({"opened": first, "its copy names": named}))
            check(f"an old page ({label}): it draws on after that, and its drawing, the newest, comes back over ITS PHOTO (red), nothing"
                  f" asked for again",
                  got.get("name") == "Drawn on in the old page" and got["photo"] is True and near(got["rgb"], RED) and got["asked for again"][0] is False,
                  json.dumps({"the sweep took": taken, "the next visit": got}))
            check(f"an old page ({label}): ...and with ITS SONG (0.4 s), nothing asked for again",
                  got["song"] == 0.4 and got["asked for again"][1] is False, json.dumps(got))
            check(f"an old page ({label}): ...and wrapped in ITS PAPER (the picture's own length says which)",
                  bool(made) and got["paper"] == made, json.dumps({"made": made, "the next visit": got["paper"]}))
            check(f"an old page ({label}): no page errors", not errs, "; ".join(errs[:2]))

        # THE OLD PAGE HAS POSTED: its code takes the copy away and keeps the photo on the page, for the next drawing
        # to name. So there is a photo under the old one key that no copy names, put there the day before yesterday,
        # while a page of this code opens and tidies. Then the old page draws its next drawing on that photo.
        ctx = b.new_context()
        o = old_page(ctx)
        o.evaluate(LAY_OLD, {"photo": old.get("photo"), "at": 0})
        o.evaluate("""async () => { const r = await SkriblDraftStore.get('pad:photo'); r.savedAt = Date.now() - 2 * 864e5; await SkriblDraftStore.put('pad:photo', r); }""")
        n = open_pad(ctx)
        taken = n.evaluate("() => padBytes.sweep(true)")
        n.wait_for_timeout(500)
        d = json.loads(old["text2"]); d.pop("musicMeta", None); d.pop("wrap", None)
        o.evaluate("(t) => window.O.write(t)", json.dumps(d))
        n.close(); o.close()
        t = open_pad(ctx)
        until(t, PHOTO_ON, timeout=8000)
        got = {"photo": t.evaluate(PHOTO_ON), "rgb": t.evaluate(PHOTO_RGB), "asked for again": t.evaluate("() => !!pendingPhotoMeta")}
        check("an old page that has posted keeps its photo on the page with no copy naming it (its code's way): a page of this code"
              " opening meanwhile does not take it from under it, and the old page's next drawing comes back over it (red)",
              have and got["photo"] is True and near(got["rgb"], RED) and got["asked for again"] is False,
              json.dumps({"the sweep took": taken, "the next visit": got}))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(11):
        print("\nOWNBYTES 11 — a paper's bytes: written once, and named once they have landed")
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); kept(pg)
        # A NEW PAPER, AND NOTHING WRONG: its bytes set out as it is chosen, so the save that follows finds them landed.
        # The pill never says "Saved without media" on the way (a warning on every healthy change is one nobody reads).
        pg.evaluate("""() => { window.__amber = []; const el = document.getElementById('autosaveStatus');
          new MutationObserver(() => { if (el.classList.contains('partial') && !el.hidden) window.__amber.push(document.getElementById('autosaveStatusText').textContent); })
            .observe(el, { attributes: true, childList: true, subtree: true, characterData: true }); }""")
        new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        k1 = pg.evaluate(WRAP_NAMED, KEY)
        healthy = {"amber on the way": pg.evaluate("() => window.__amber"), "named": k1, "in the store": [k for k in pg.evaluate(PAD_KEYS) if k.startswith("pad:wrap")],
                   "pill": pg.evaluate(PILL)}
        check("a new paper chosen, the store well: its bytes are in the store under a key of their own, the drawing's copy names"
              " that key by itself, and the pill never said \"Saved without media\" on the way",
              bool(k1) and healthy["in the store"] == ["pad:wrap:" + str(k1)] and healthy["amber on the way"] == [] and not (healthy["pill"] or {}).get("amber"),
              json.dumps(healthy))
        # TEN SMALL CHANGES (See-through, as the Post sheet's slider makes them), a save after each.
        for i in range(1, 11):
            pg.evaluate("(n) => { SkriblWrapPaper.see(n); scheduleAutosave(); }", i * 5)
            until(pg, "() => durableRev === draftRev", timeout=8000)
            pg.wait_for_timeout(120)
        quiet(pg)
        wraps = [k for k in pg.evaluate(PAD_KEYS) if k.startswith("pad:wrap")]
        named = pg.evaluate(WRAP_NAMED, KEY)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        back = {"paper": pg.evaluate(PAPER_IS), "see": pg.evaluate("() => SkriblWrapPaper.state().see")}
        check("a paper's see-through changed ten times, saved each time: the store holds ONE copy of the paper, under the key the"
              " drawing's copy names (it held eleven, each the whole paper); and a reload has the paper, as see-through as it was left",
              bool(made) and wraps == ["pad:wrap:" + str(named)] and back == {"paper": made, "see": 50},
              json.dumps({"in the store": wraps, "the copy names": named, "after a reload": back}))
        # A SMALL CHANGE, AND THE STORE REFUSES THE NEXT WRITE (a full disk): the paper that was kept is still the drawing's.
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        pg.evaluate("() => { SkriblWrapPaper.see(77); scheduleAutosave(); }")
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(600)
        pg.evaluate("() => window.__refuse({})")
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        back = {"paper": pg.evaluate(PAPER_IS), "see": pg.evaluate("() => SkriblWrapPaper.state().see")}
        check("...a small change made while the store refuses every write of a paper: a reload still has the paper (it had none: the"
              " copy named a key nothing was ever written under), with the change",
              back == {"paper": made, "see": 77}, json.dumps({"made": made, "after a reload": back}))
        # ANOTHER PAPER, AND ITS WRITE DOES NOT LAND: the copy goes on naming the one that is kept, the pill does not
        # say Saved, and a page that goes then comes back in the paper that was kept. Then the store takes writes
        # again: the new one lands, is named, and the old one's bytes go.
        quiet(pg)
        kept_key = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        new_paper(pg, BLUE)
        until(pg, "(m) => { const k = SkriblWrapPaper.keep(); return !!(k && k.fresh && k.fresh.picture && k.fresh.picture.length !== m); }", arg=made, timeout=8000)
        made2 = pg.evaluate(PAPER_IS)
        # A copy made at any moment (Open it makes one, a page going makes one) names only a paper whose bytes are there.
        early = pg.evaluate("""() => { const w = serializeAutosave().wrap || {}; return SkriblDraftStore.keys().then((ks) => ({ id: w.id || null, there: !w.id || ks.indexOf('pad:wrap:' + w.id) >= 0 })); }""")
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(900)
        during = {"the copy names": pg.evaluate(WRAP_NAMED, KEY), "pill": pg.evaluate(PILL), "safe to leave": pg.evaluate("() => draftIsDurable()")}
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        after = pg.evaluate(PAPER_IS)
        check("...another paper chosen while the store refuses its write: a copy made at any moment names only a paper whose bytes"
              " are in the store; the drawing's copy goes on naming the paper that is kept; the pill says so (amber, not Saved) and"
              " the drawing is not called safe to leave; and a reload comes back in the paper that was kept (it came back in none)",
              bool(made2) and made2 != made and early["there"] is True and during["the copy names"] == kept_key
              and bool(during["pill"]) and during["pill"]["amber"] is True and during["safe to leave"] is False and after == made,
              json.dumps({"made": [made, made2], "a copy made at once": early, "while it would not land": during, "after a reload": after}))
        pg.evaluate("() => window.__refuse({})")
        new_paper(pg, BLUE)
        until(pg, "(old) => { try { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1')); return !!(d.wrap && d.wrap.id && d.wrap.id !== old); } catch (e) { return false; } }",
              arg=kept_key, timeout=15000)
        quiet(pg)
        k2 = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => padBytes.sweep(false)")
        wraps = [k for k in pg.evaluate(PAD_KEYS) if k.startswith("pad:wrap")]
        pill = pg.evaluate(PILL)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        check("...and once the store takes writes again: the new paper lands under a key of its own, the copy names it, the pill is"
              " no longer amber, the paper before it is taken by the sweep, and a reload comes back in the new one",
              bool(k2) and k2 != kept_key and wraps == ["pad:wrap:" + str(k2)] and not (pill or {}).get("amber") and pg.evaluate(PAPER_IS) == made2,
              json.dumps({"named": k2, "in the store": wraps, "pill": pill, "after a reload": pg.evaluate(PAPER_IS)}))
        # A HOLDER PUTS THE PAPER BACK AT ONCE: its bytes deleted under an open tab are written again after the next
        # save that finds them gone, without waiting for another.
        quiet(pg)
        key = "pad:wrap:" + str(pg.evaluate(WRAP_NAMED, KEY))
        pg.evaluate("(k) => SkriblDraftStore.del(k)", key)
        pg.evaluate(ASK_NEXT)
        ink(pg, 90); kept(pg)
        back = False
        for _ in range(24):
            if key in pg.evaluate(PAD_KEYS):
                back = True
                break
            pg.wait_for_timeout(250)
        check("a paper's bytes deleted under an open tab: after ONE save they are written again, under the same key (it waited for a"
              " second save, which a page that goes never makes)", back, json.dumps({"key": key, "in the store": pg.evaluate(PAD_KEYS)}))
        # A PAPER STILL OWED WHEN THE DRAWING IS POSTED. The page opened while the store would not give the paper (its
        # bytes are there; the read failed). A post takes the drawing's copy away and leaves the wrap on the sheet for
        # the next drawing. The paper's bytes are still this page's to keep: the next drawing's copy names them.
        ink(pg, 20); kept(pg); quiet(pg)   # (a second save, so the paper's bytes are there whichever way the row above went)
        had = "pad:wrap:" + str(pg.evaluate(WRAP_NAMED, KEY)) in pg.evaluate(PAD_KEYS)
        pg.evaluate("() => window.__refuse({ get: ['pad:wrap'] })")
        reopen(pg)
        pg.wait_for_timeout(700)
        owed = pg.evaluate(PAPER_IS)
        pg.evaluate("() => { clearAutosave(); }")          # what a post does to the kept copy
        pg.evaluate("() => padBytes.sweep(true)")
        pg.evaluate("() => window.__refuse({})")
        ink(pg, 40); kept(pg); quiet(pg)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        check("a paper the store would not give as the page opened (still owed), and then a post: its bytes are not taken away, the"
              " next drawing's copy names them, and a reload comes back in the paper",
              had and owed is None and pg.evaluate(PAPER_IS) == made2,
              json.dumps({"its bytes were in the store": had, "owed as it opened": owed, "after the next drawing and a reload": pg.evaluate(PAPER_IS)}))
        # A FILE OPENED OVER A WRAPPED DRAWING brings a paper of its own. While that paper's bytes are on their way
        # (held back here) the copy must not name the paper of the drawing that made way: a page that went then would
        # come back wrapped in the other drawing's paper.
        quiet(pg)
        was = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        opened = pg.evaluate("""() => { const doc = serializeSkribl({ draft: true });
          const c = document.createElement('canvas'); c.width = 96; c.height = 72; const g = c.getContext('2d'); g.fillStyle = 'rgb(20,160,60)'; g.fillRect(0, 0, 96, 72); g.clearRect(40, 30, 9, 9);
          doc.wrap = Object.assign({}, doc.wrap, { paper: { see: 0, fresh: { picture: c.toDataURL('image/jpeg', 0.9), drawing: { version: 2, frames: [{ strokes: [] }] } } } });
          loadSkribl(doc, false); return doc.wrap.paper.fresh.picture.length; }""")
        until(pg, "(n) => { const k = SkriblWrapPaper.keep(); return !!(k && k.fresh && k.fresh.picture && k.fresh.picture.length === n); }", arg=opened, timeout=8000)
        pg.evaluate("() => { scheduleAutosave(); }")
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(500)
        mid = pg.evaluate("(k) => { const w = (JSON.parse(localStorage.getItem(k)) || {}).wrap || {}; return { id: w.id || null, left: (w.paper || {}).left || null }; }", KEY)
        now_left = pg.evaluate("() => (SkriblWrapPaper.keep({ media: false }) || {}).left || null")
        pg.evaluate("() => window.__refuse({})")
        pg.evaluate("() => { scheduleAutosave(); }")
        until(pg, "(old) => { try { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1')); return !!(d.wrap && d.wrap.id && d.wrap.id !== old); } catch (e) { return false; } }",
              arg=was, timeout=15000)
        quiet(pg)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        check("a file opened over a wrapped drawing, its own paper's bytes still on their way: the copy says the opened drawing's"
              " paper and names NO key yet, never the key of the paper that made way (it named that one, and a page that went"
              " then came back in the other drawing's paper); once they land it names their own, and a reload has the opened"
              " drawing's paper",
              bool(was) and mid["id"] is None and mid["left"] == now_left and pg.evaluate(PAPER_IS) == opened and pg.evaluate(WRAP_NAMED, KEY) not in (None, was),
              json.dumps({"the paper that made way": was, "written while the new one's bytes were held": mid, "the new paper's own": now_left,
                          "after a reload": pg.evaluate(PAPER_IS), "opened": opened, "named": pg.evaluate(WRAP_NAMED, KEY)}))
        check("a paper's bytes: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # KEEP FOR LATER FILES A WAITING DRAWING IN ITS PAPER AS IT WAS LAST SET. Tab A wraps in a new paper and then
        # makes it 40% see-through (no bytes are written for that: it rides in the copy); tab B draws; both close.
        # The next visit keeps A's drawing for later, and the draft, opened, is in A's paper at 40%.
        def wrapped(pg):
            new_paper(pg, RED)
            until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
            pg.evaluate("() => { SkriblWrapPaper.see(40); scheduleAutosave(); }")
            until(pg, "() => durableRev === draftRev", timeout=8000)
            quiet(pg)
            made_a.append(pg.evaluate(PAPER_IS))
        made_a = []
        ctx, st, errs = two_tabs(b, wrapped, lambda pg: None)
        t, terrs = visit(ctx)
        t.click(".othertab-later")
        until(t, "() => !document.querySelector('.othertab:not([hidden])')", timeout=15000)
        drafts = [d for d in (t.evaluate("() => window.SkriblSavedDrafts.list()") or []) if (d.get("title") or "").startswith("From another tab")]
        t.goto(BASE + "/api/skribls")
        t.evaluate("(k) => { localStorage.removeItem(k); localStorage.removeItem(k + ':owner'); }", KEY)
        t.close()
        got = None
        if drafts:
            d = open_pad(ctx, f"/skribl-pad?draft={drafts[0]['id']}")
            until(d, PAPER_IS, timeout=10000)
            got = {"paper": d.evaluate(PAPER_IS), "see": d.evaluate("() => SkriblWrapPaper.state().see"), "points": d.evaluate("() => strokes.length")}
            d.close()
        check("Keep for later on a waiting drawing wrapped in a new paper that was made see-through after its bytes were written:"
              " the draft has the paper AND how it was last set (40%), the quick record's settings on the store's bytes (it was"
              " filed as the paper stood when its bytes were written)",
              len(drafts) == 1 and bool(made_a) and got == {"paper": made_a[0], "see": 40, "points": got["points"] if got else 0} and got["points"] > 0,
              json.dumps({"kept": len(drafts), "made": made_a, "the draft, opened": got}))
        check("Keep for later, a paper: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # A PAPER WHOSE BYTES LAND AFTER THE SAVE (a slow store: four seconds, and the save comes at 1.2). That save
        # names no key for it; when the bytes land the copy names them by itself, with nothing more drawn.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); kept(pg)
        pg.evaluate("() => window.__refuse({ slow: { verb: 'put', keys: ['pad:wrap'], ms: 4000 } })")
        new_paper(pg, RED)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        first = pg.evaluate("(k) => { const w = (JSON.parse(localStorage.getItem(k)) || {}).wrap || {}; return { wrapped: !!(w.paper && w.paper.left), id: w.id || null }; }", KEY)
        landed = until(pg, WRAP_NAMED, arg=KEY, timeout=14000)
        slow = {"the save that came first": first, "named once landed": pg.evaluate(WRAP_NAMED, KEY),
                "in the store": [k for k in pg.evaluate(PAD_KEYS) if k.startswith("pad:wrap")]}
        check("a new paper whose bytes take longer to land than the save takes to come: that save says the paper and names no key"
              " (nothing is under one yet); once they land the copy names their key by itself, with nothing more drawn",
              first == {"wrapped": True, "id": None} and landed and slow["in the store"] == ["pad:wrap:" + str(slow["named once landed"])],
              json.dumps(slow))
        check("a paper slow to land: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(12):
        print("\nOWNBYTES 12 — what another tab still holds is not taken from under it")
        # A PHOTO ATTACHED YESTERDAY (its key made 25 hours ago), the drawing open in two tabs. One removes the photo.
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        mat = pg.evaluate("""async ([k, ago]) => { const d = JSON.parse(localStorage.getItem(k)), rec = await SkriblDraftStore.get('pad:photo:' + d.photoMeta.id);
          const id = (Date.now() - ago).toString(36) + '.aaaaaaaa'; d.photoMeta.id = id;
          return { id, text: JSON.stringify(d), bytes: Array.from(new Uint8Array(await rec.blob.arrayBuffer())), name: rec.name, type: rec.type }; }""",
                          [KEY, 25 * 3600 * 1000])
        ctx.close()
        ctx = b.new_context()
        seed = old_page(ctx)            # (only for its store: the bytes are laid from a page with no editor)
        seed.evaluate("""([k, m]) => SkriblDraftStore.put('pad:photo:' + m.id, { blob: new Blob([new Uint8Array(m.bytes)], { type: m.type }), name: m.name, type: m.type,
            savedAt: Date.now() - 25 * 3600 * 1000 }).then(() => { localStorage.setItem(k, m.text); localStorage.removeItem(k + ':owner'); })""", [KEY, mat])
        seed.close()
        a = open_pad(ctx)
        errs = []
        a.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(a, PHOTO_ON, timeout=10000)
        ink(a, -120); kept(a); quiet(a)
        bb = open_pad(ctx)
        bb.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(bb, PHOTO_ON, timeout=10000)
        kept(bb); quiet(bb)
        bb.evaluate(BIN)
        until(bb, "() => !photoAttached()", timeout=8000)
        quiet(bb)
        taken = bb.evaluate("() => padBytes.sweep(false)")
        bb.wait_for_timeout(400)
        there = "pad:photo:" + mat["id"] in a.evaluate(PAD_KEYS)
        ink(a, 60); kept(a)
        reopen(a)
        until(a, PHOTO_ON, timeout=8000)
        after = {"photo": a.evaluate(PHOTO_ON), "rgb": a.evaluate(PHOTO_RGB), "asked for again": a.evaluate("() => !!pendingPhotoMeta")}
        check("a photo attached yesterday, its drawing open in two tabs, and one of them removes it: the other tab still shows it,"
              " so its bytes are not taken (\"what is let go stays a day\" counted the day from when it was attached, and they"
              " went at once); that tab draws on, loads again, and has its photo (red), nothing asked for again",
              there and after == {"photo": True, "rgb": after["rgb"], "asked for again": False} and near(after["rgb"], RED),
              json.dumps({"the sweep in the tab that removed it took": taken, "still in the store": there, "the other tab after a reload": after}))
        ctx.close()
        # THE SAME, AND THE TAB THAT STILL HOLDS IT ANSWERS NOTHING (asleep in the background, or busy): it is still there.
        ctx = b.new_context()
        a = open_pad(ctx)
        a.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a, -120); add_photo(a, "a.png", RED); kept(a); quiet(a)
        key = a.evaluate("() => 'pad:photo:' + _mediaId.photo")
        bb = open_pad(ctx)
        bb.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(bb, PHOTO_ON, timeout=10000)
        kept(bb); quiet(bb)
        bb.evaluate(BIN)
        until(bb, "() => !photoAttached()", timeout=8000)
        quiet(bb)
        unanswering(a)
        bb.wait_for_timeout(150)
        taken = bb.evaluate("() => padBytes.sweep(false)")
        bb.wait_for_timeout(400)
        a.evaluate("1")                 # (waits for it to be back)
        there = key in bb.evaluate(PAD_KEYS)
        check("...and when the tab that still shows it answers nothing just then (asleep, or busy): its bytes are still not taken"
              " (nobody answering the roll call was read as nobody being there)",
              there, json.dumps({"the sweep took": taken, "still in the store": there}))
        # ...AND ONCE THAT TAB HAS GONE, with nothing new of its own to write, nobody names the photo and nobody holds it.
        a.goto(BASE + "/api/skribls")
        taken = bb.evaluate("() => padBytes.sweep(false)")
        check("...and once that tab has gone, nothing names the photo and nobody holds it: the sweep takes its bytes at once",
              key in taken and key not in bb.evaluate(PAD_KEYS), json.dumps({"the sweep took": taken, "in the store": bb.evaluate(PAD_KEYS)}))
        check("what another tab holds: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()
        # A PAGE THAT GOES SAYS IT HOLDS NOTHING; ONE THE BROWSER KEEPS FOR BACK STILL HOLDS WHAT IT HELD; AND ONE SHOWN
        # AGAIN SAYS SO AGAIN. Told to the page as the browser tells it (pagehide, pageshow).
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        NOTE = "(k) => { try { const r = JSON.parse(localStorage.getItem(k + ':holds:' + padSlot.id)); return r ? r.ids : null; } catch (e) { return 'unreadable'; } }"
        pid = pg.evaluate("() => _mediaId.photo")
        said = {"while open": pg.evaluate(NOTE, KEY)}
        pg.evaluate("() => { window.dispatchEvent(new PageTransitionEvent('pagehide', { persisted: true })); }")
        said["kept for Back"] = pg.evaluate(NOTE, KEY)
        pg.evaluate("() => { window.dispatchEvent(new PageTransitionEvent('pagehide', { persisted: false })); }")
        said["gone"] = pg.evaluate(NOTE, KEY)
        pg.evaluate("() => { scheduleAutosave(); flushPadDraft(); }")     # a save as it goes does not put the note back
        said["gone, after its last save"] = pg.evaluate(NOTE, KEY)
        pg.evaluate("() => { window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true })); }")
        said["shown again"] = pg.evaluate(NOTE, KEY)
        check("a page's own note of what it holds: there while it is open and while the browser keeps it for Back; taken away as"
              " the page goes, and not put back by the save it makes as it goes; and said again by a page that is shown again",
              bool(pid) and said == {"while open": [pid], "kept for Back": [pid], "gone": None, "gone, after its last save": None, "shown again": [pid]},
              json.dumps(said))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(13):
        print("\nOWNBYTES 13 — a refused pick, at its edges")
        ctx = b.new_context()
        ctx.add_init_script(DECODES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        x = pg.evaluate("() => _mediaId.photo")
        NAMES = """(k) => { const m = (JSON.parse(localStorage.getItem(k)) || {}).photoMeta || null; if (!m) return { names: null, bytes: null };
          return SkriblDraftStore.get('pad:photo:' + m.id).then((r) => ({ names: [m.name, m.id || null], bytes: r ? r.name : null }), () => ({ names: [m.name, m.id || null], bytes: 'unread' })); }"""
        # THE EDITOR STILL LOOKING AT A PICK (it asks the browser to open the file first: a second and a half here). A
        # copy written in that moment names one file: the name and the key are the same file's.
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '1500')")
        pg.set_input_files("#photoInput", {"name": "second.png", "mimeType": "image/png", "buffer": png(BLUE)})
        pg.wait_for_timeout(350)
        looking = pg.evaluate("() => photoBgImg._fileName")
        pg.evaluate("() => flushPadDraft()")
        during = pg.evaluate(NAMES, KEY)
        until(pg, "() => photoBgImg._fileName === 'second.png'", timeout=8000)
        pg.evaluate("() => sessionStorage.removeItem('__slowDecode')")
        kept(pg); quiet(pg)
        after = pg.evaluate(NAMES, KEY)
        check("a photo picked over another, the editor still looking at it: a copy written in that moment names the photo the page"
              " still shows, by its name AND its key (it named the old photo's name with the new file's key, which leads to no"
              " photo at all); and once the editor has taken the new one, the copy names that, name and key",
              looking == "a.png" and during["names"] == ["a.png", x] and during["bytes"] == "a.png"
              and bool(after["names"]) and after["names"][0] == "second.png" and after["bytes"] == "second.png" and after["names"][1] != x,
              json.dumps({"while it looked": during, "after": after}))
        ctx.close()

        def with_photo():
            """A page of its own for each row: a drawing over a photo (blue, second.png) made 60% see-through, kept, and its key."""
            ctx = b.new_context()
            ctx.add_init_script(DECODES)
            pg = open_pad(ctx)
            pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            add_photo(pg, "second.png", BLUE)
            pg.evaluate("() => { const el = document.getElementById('photoOpacity'); el.value = 60; el.dispatchEvent(new Event('input', { bubbles: true })); }")
            ink(pg); kept(pg); quiet(pg)
            return ctx, pg, pg.evaluate("() => _mediaId.photo")

        SEE = "() => (photoBgImg && photoBgImg.style.opacity !== '') ? Math.round(parseFloat(photoBgImg.style.opacity) * 100) : null"

        # A PICK MADE WHILE THE PHOTO IS STILL COMING BACK, AND REFUSED. A reload, the photo's own file a second and a
        # half in the opening; a file that is no picture is picked meanwhile and refused. The drawing still has its photo.
        ctx, pg, y = with_photo()
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '1500')")
        reopen(pg)
        coming = until(pg, "() => !_restoring.photo && !photoAttached() && (!!_inFlight.photo || !!pendingPhotoMeta)", timeout=8000)
        pg.set_input_files("#photoInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a picture"})
        pg.evaluate("() => sessionStorage.removeItem('__slowDecode')")
        until(pg, PHOTO_ON, timeout=6000)
        until(pg, "() => photoBgImg.complete && photoBgImg.naturalWidth > 0 && Math.abs(parseFloat(photoBgImg.style.opacity) - 0.6) < 0.01", timeout=4000)
        by_itself = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta"),
                     "see-through": pg.evaluate(SEE)}
        ink(pg, 30)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        named = pg.evaluate(NAMES, KEY)
        named["see-through"] = pg.evaluate("(k) => ((JSON.parse(localStorage.getItem(k)) || {}).photoMeta || {}).opacity", KEY)
        reopen(pg)
        until(pg, PHOTO_ON, timeout=8000)
        until(pg, "() => photoBgImg.complete && photoBgImg.naturalWidth > 0 && Math.abs(parseFloat(photoBgImg.style.opacity) - 0.6) < 0.01", timeout=4000)
        back = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "see-through": pg.evaluate(SEE)}
        check("a file that is no picture, picked while the drawing's own photo is still coming back, and refused: the drawing's"
              " photo comes back onto the page by itself, AS IT WAS SET (60% see-through: the store is asked for it once more;"
              " nothing is asked of the person); the copy written after still names it, its key and how it was set (it named"
              " no photo: the pick had taken the photo's place and the refusal put nothing back), and a reload has it (blue, 60%)",
              coming and bool(y) and by_itself["photo"] is True and near(by_itself["rgb"], BLUE) and by_itself["asked for again"] is False
              and by_itself["see-through"] == 60 and named["names"] == ["second.png", y] and named["see-through"] == 0.6
              and back["photo"] is True and near(back["rgb"], BLUE) and back["see-through"] == 60,
              json.dumps({"it was still coming back": coming, "after the refusal, by itself": by_itself, "the copy names": named, "after a reload": back}))
        ctx.close()
        # THE SAME, AND THE FILE PICKED IS A PICTURE: while the editor is still looking at it the drawing's own photo is
        # neither on the page nor yet replaced. A copy written in that moment still names the drawing's own.
        ctx, pg, y = with_photo()
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '1500')")
        reopen(pg)
        coming = until(pg, "() => !_restoring.photo && !photoAttached() && (!!_inFlight.photo || !!pendingPhotoMeta)", timeout=8000)
        pg.set_input_files("#photoInput", {"name": "third.png", "mimeType": "image/png", "buffer": png(RED)})
        pg.wait_for_timeout(350)
        pg.evaluate("() => flushPadDraft()")
        during = pg.evaluate(NAMES, KEY)
        on_page = pg.evaluate("() => photoAttached()")
        until(pg, "() => photoBgImg._fileName === 'third.png' && photoAttached()", timeout=8000)
        pg.evaluate("() => sessionStorage.removeItem('__slowDecode')")
        kept(pg); quiet(pg)
        after = pg.evaluate(NAMES, KEY)
        check("a picture picked while the drawing's own photo is still coming back: a copy written while the editor is still"
              " looking at the new one names the drawing's own photo and its key (it named no photo at all); once the editor"
              " has taken the new one, the copy names that",
              coming and on_page is False and during["names"] == ["second.png", y] and during["bytes"] == "second.png"
              and bool(after["names"]) and after["names"][0] == "third.png" and after["bytes"] == "third.png",
              json.dumps({"while it looked": during, "after": after}))
        ctx.close()
        # THE COLD READ'S OWN STEPS. The photo's bytes are in the store; this once the browser cannot open them, and the
        # Pad asks for the photo again. The person picks, by mistake, a file with a picture's name that is no picture.
        # It is refused. The drawing's photo is still the one in the store, and the sweep has nothing of it to take.
        ctx, pg, y = with_photo()
        pg.evaluate("() => sessionStorage.setItem('__failDecode', '1')")
        reopen(pg)
        until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=19000)
        asked = pg.evaluate("() => ({ asked: !!pendingPhotoMeta, id: pendingPhotoMeta && pendingPhotoMeta.id })")
        pg.set_input_files("#photoInput", {"name": "b.png", "mimeType": "image/png", "buffer": b"\x89PNG\r\n\x1a\n" + b"no picture here" * 8})
        pg.wait_for_timeout(2500)
        ink(pg, 60)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(300)
        named = pg.evaluate(NAMES, KEY)
        pg.evaluate("() => padBytes.sweep(false)")
        keys = pg.evaluate(PAD_KEYS)
        reopen(pg)
        until(pg, PHOTO_ON, timeout=19000)
        back = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        check("a photo the browser could not open this once (its bytes are in the store), asked for again, and a file that is no"
              " picture picked for it by mistake: refused, and the copy written after still names the drawing's own photo and"
              " its key (it named the refused file's); the sweep leaves that photo's bytes and takes the refused file's; and a"
              " reload has the photo (blue), nothing asked for again",
              asked == {"asked": True, "id": y} and named["names"] == ["second.png", y] and named["bytes"] == "second.png"
              and keys == ["pad:photo:" + str(y)] and back == {"photo": True, "rgb": back["rgb"], "asked for again": False} and near(back["rgb"], BLUE),
              json.dumps({"asked for": asked, "the copy names": named, "in the store after the sweep": keys, "after a reload": back}))
        check("a refused pick, at its edges: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(14):
        print("\nOWNBYTES 14 — a post's own Pad takes nothing of the Pad's drawing")
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); add_song(pg, "song.wav", 0.4); kept(pg); quiet(pg)
        old = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        ctx = b.new_context()
        o = old_page(ctx)               # a Pad drawing from before the keys: its photo and its song under the old one keys
        o.evaluate(LAY_OLD, old)
        o.close()
        c = open_pad(ctx, "/skribl-pad?compose=1")
        errs = []
        c.on("pageerror", lambda e: errs.append(str(e)[:160]))
        add_photo(c, "other.png", BLUE)
        c.evaluate(BIN)
        until(c, "() => !photoAttached()", timeout=8000)
        add_song(c, "other.wav", 0.9)
        c.evaluate("() => { const bin = document.getElementById('musicRemove'); bin.click(); bin.click(); }")
        until(c, "() => !(audioEl && audioEl._fileName)", timeout=8000)
        c.wait_for_timeout(500)
        keys = c.evaluate(PAD_KEYS)
        c.close()
        t = open_pad(ctx)
        t.on("pageerror", lambda e: errs.append(str(e)[:160]))
        got = shown(t)
        check("a photo and a song added and taken off again in a post's own Pad (compose): the Pad's own drawing, kept from before"
              " the keys, still has its photo and its song in the store (the post's bin deleted them), and the Pad opens it over"
              " its photo (red) with its song (0.4 s), nothing asked for again",
              "pad:photo" in keys and "pad:music" in keys and got["photo"] is True and near(got["rgb"], RED) and got["song"] == 0.4
              and got["asked for again"] == [False, False],
              json.dumps({"in the store after the post's Pad": keys, "the Pad": got}))
        check("a post's own Pad: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(15):
        print("\nOWNBYTES 15 — a holder asks, and what it is told")
        # THE CLOCK SET BACK (begun here, ended at the foot of this section, more than half a minute on): the asking
        # is spaced by time that only goes forward.
        cctx = b.new_context()
        cpg = open_pad(cctx)
        cerrs = []
        cpg.on("pageerror", lambda e: cerrs.append(str(e)[:160]))
        ink(cpg); add_photo(cpg, "a.png", RED); kept(cpg); quiet(cpg)
        ckey = cpg.evaluate("() => 'pad:photo:' + _mediaId.photo")
        cpg.evaluate(ASK_NEXT)
        ink(cpg, 40); kept(cpg)          # a save, and with it an asking: the next is half a minute off
        cpg.wait_for_timeout(600)
        cpg.evaluate("() => { const real = Date.now.bind(Date); Date.now = () => real() - 3600 * 1000; }")   # the clock goes back an hour
        import time as _time
        clock_from = _time.monotonic()

        # A STORE THAT DOES NOT ANSWER IS "COULD NOT ASK", NEVER "NOT THERE".
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        key = pg.evaluate("() => 'pad:photo:' + _mediaId.photo")
        pg.evaluate("() => window.__refuse({ broken: true })")
        pg.evaluate(ASK_NEXT)
        ink(pg, 50)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(900)
        told = {"photo": pg.evaluate("() => mediaDraft.photo"), "pill": pg.evaluate(PILL), "safe to leave": pg.evaluate("() => draftIsDurable()")}
        pg.evaluate("() => window.__refuse({})")
        there = key in pg.evaluate(PAD_KEYS)
        check("a photo safely kept, and a store that does not answer when the holder asks whether its bytes are there: \"could not"
              " ask\" is not \"not there\". The photo is still called kept, the pill is not amber, the drawing is safe to leave"
              " (it read the store's silence as the bytes being gone, tried to write them again, failed, and said \"Saved"
              " without media\" over a photo that was there all along)",
              there and told["photo"] == "durable" and not (told["pill"] or {}).get("amber") and told["safe to leave"] is True,
              json.dumps({"in the store all along": there, "told": told}))
        check("a store that does not answer: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # ...THE CLOCK ROW'S END. More than half a minute of real time has gone by; the page's own clock says an hour
        # less than it did. The photo's bytes are deleted under the page, it saves, and it finds them gone.
        wait = 31.5 - (_time.monotonic() - clock_from)
        if wait > 0:
            cpg.wait_for_timeout(int(wait * 1000))
        cpg.evaluate("(k) => SkriblDraftStore.del(k)", ckey)
        ink(cpg, 80); kept(cpg)
        back = False
        for _ in range(24):
            if ckey in cpg.evaluate(PAD_KEYS):
                back = True
                break
            cpg.wait_for_timeout(250)
        check("the clock set back an hour (a phone that corrects its time, a traveller): half a minute on, a save still asks whether"
              " the photo's bytes are there, finds them gone and writes them again (the half minute was counted on the clock"
              " that went back, and the page never asked again)",
              back, json.dumps({"key": ckey, "in the store": cpg.evaluate(PAD_KEYS)}))
        check("the clock set back: no page errors", not cerrs, "; ".join(cerrs[:2]))
        cctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(16):
        print("\nOWNBYTES 16 — a copy from before, by itself; and the version before put back")
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "image.png", RED); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        old = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        RGB_UNDER = """(key) => SkriblDraftStore.get(key).then((r) => { if (!(r && r.blob)) return null; return createImageBitmap(r.blob).then((bm) => {
          const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d'); x.drawImage(bm, 0, 0, 2, 2);
          return { name: r.name, rgb: [...x.getImageData(0, 0, 1, 1).data].slice(0, 3) }; }); })"""
        ctx = b.new_context()
        o = old_page(ctx)
        o.evaluate(LAY_OLD, old)
        o.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PHOTO_ON, timeout=10000)
        # NOTHING IS DRAWN. The photo and the paper are each given a key of their own behind everything, and the copy
        # names them by itself.
        named, wrapped = None, None
        for _ in range(60):
            slot = pg.evaluate(STATE, KEY)["slot"] or {}
            named, wrapped = (slot.get("photo") or [None, None])[1], (slot.get("wrap") or [None, None])[1]
            if named and wrapped:
                break
            pg.wait_for_timeout(250)
        check("a copy from before the keys, opened and left alone (nothing drawn): its photo and its paper are each given a key of"
              " their own and the copy names them by itself, a few seconds on (they were named \"from the next save\", and"
              " nothing made one: a page closed then left a copy that led only to the old one keys)",
              bool(named) and bool(wrapped) and "pad:photo:" + str(named) in pg.evaluate(PAD_KEYS) and "pad:wrap:" + str(wrapped) in pg.evaluate(PAD_KEYS),
              json.dumps({"the copy names": [named, wrapped], "in the store": pg.evaluate(PAD_KEYS)}))
        # THE PHOTO IS CHANGED FOR ANOTHER OF THE SAME NAME (a phone's photos are named alike), and then THE VERSION
        # BEFORE IS PUT BACK. That code takes whatever is under the old one key when its name is the copy's. So what is
        # there must be this drawing's photo, or nothing (it then asks for the photo by name): never the one before.
        pg.evaluate(BIN)
        until(pg, "() => !photoAttached()", timeout=8000)
        add_photo(pg, "image.png", BLUE)
        kept(pg); quiet(pg)
        under = "unasked"
        for _ in range(40):                     # the page tidies by itself, five seconds after a photo is let go
            under = pg.evaluate(RGB_UNDER, "pad:photo")
            if under is None or near(under.get("rgb"), BLUE):
                break
            pg.wait_for_timeout(250)
        copy = (pg.evaluate(STATE, KEY)["slot"] or {}).get("photo")
        check("...the photo changed for another of the same name, and then the version before put back: under the old one key,"
              " which that code takes by name alone, there is this drawing's photo or nothing, never the photo before (it lay"
              " there until the Pad was next opened, and the version before would have drawn it under this drawing)",
              bool(copy) and copy[0] == "image.png" and (under is None or near(under.get("rgb"), BLUE)),
              json.dumps({"the copy names": copy, "under the old one key": under}))
        check("a copy from before, by itself: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A PHOTO AND A SONG ALONE (no paper: a paper's own landing asks for the save that then names all three). Each
        # is given a key of its own and named by itself.
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "image.png", RED); add_song(pg, "song.wav", 0.4)
        kept(pg); quiet(pg)
        old2 = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        ctx = b.new_context()
        o = old_page(ctx)
        o.evaluate(LAY_OLD, old2)
        o.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PHOTO_ON, timeout=10000)
        until(pg, SONG_ON, timeout=10000)
        named = [None, None]
        for _ in range(60):
            slot = pg.evaluate(STATE, KEY)["slot"] or {}
            named = [(slot.get("photo") or [None, None])[1], (slot.get("music") or [None, None])[1]]
            if all(named):
                break
            pg.wait_for_timeout(250)
        keys = pg.evaluate(PAD_KEYS)
        check("...a photo and a song from before the keys, with no paper, opened and left alone: each is given a key of its own"
              " and the copy names both by itself",
              all(named) and "pad:photo:" + str(named[0]) in keys and "pad:music:" + str(named[1]) in keys,
              json.dumps({"the copy names": named, "in the store": keys}))
        ctx.close()
        # ITS PHOTO WAS MOVED FROM THE OLD ONE KEY SINCE (another page's tidying, when no copy named it; and this copy,
        # written by the version before put back, names it by name alone). Found where it went, and named by that key.
        ctx = b.new_context()
        o = old_page(ctx)
        d = json.loads(old2["text"]); d.pop("musicMeta", None)
        o.evaluate(LAY_OLD, {"photo": old2.get("photo"), "text": json.dumps(d)})
        went = o.evaluate("""async (k) => { const S = SkriblDraftStore, rec = await S.get('pad:photo'), id = Date.now().toString(36) + '.moved000';
          await S.put('pad:photo:' + id, rec); localStorage.setItem(k + ':old', JSON.stringify({ 'pad:photo': { id: id, name: rec.name, at: Date.now() } }));
          await S.del('pad:photo'); return id; }""", KEY)
        o.close()
        # (The editor takes two seconds to open the file: every pick asks for a save of its own, 1.2 s on, and with a
        # photo that opens at once that save names the key in passing. A big photo does not open at once.)
        ctx.add_init_script(DECODES)
        ctx.add_init_script("try { sessionStorage.setItem('__slowDecode', '2000'); } catch (e) {}")
        pg = open_pad(ctx)
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PHOTO_ON, timeout=10000)
        named = None
        for _ in range(40):
            named = ((pg.evaluate(STATE, KEY)["slot"] or {}).get("photo") or [None, None])[1]
            if named:
                break
            pg.wait_for_timeout(250)
        got = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        check("...a copy that names its photo by name alone, the photo's bytes moved from the old one key since (their place"
              " written down), and a photo that takes the editor two seconds to open: it is found where it went (red, nothing"
              " asked for again), and the copy names that key by itself once the editor has taken it, with nothing drawn",
              got["photo"] is True and near(got["rgb"], RED) and got["asked for again"] is False and named == went,
              json.dumps({"moved to": went, "the page": got, "the copy names": named}))
        # ...AND A PAPER ALONE (no photo, whose own key landing asks for a save, and the save sends the paper's on its way).
        ctx = b.new_context()
        o = old_page(ctx)
        d = json.loads(old["text"]); d.pop("photoMeta", None); d.pop("musicMeta", None)
        o.evaluate(LAY_OLD, {"wrap": old.get("wrap"), "text": json.dumps(d)})
        o.close()
        pg = open_pad(ctx)
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, PAPER_IS, timeout=10000)
        alone = until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        keys = pg.evaluate(PAD_KEYS)
        check("...a paper from before the keys, with no photo, opened and left alone: it is given a key of its own and the copy"
              " names it by itself",
              bool(old.get("wrap")) and alone and "pad:wrap:" + str(pg.evaluate(WRAP_NAMED, KEY)) in keys,
              json.dumps({"the copy names": pg.evaluate(WRAP_NAMED, KEY), "in the store": keys}))
        check("a copy from before, alone or moved: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # THE VERSION BEFORE PUT BACK, AND A PAPER MADE SINCE. That code opens this code's copy, and its first save
        # writes the copy again with the paper and WITHOUT the key the paper's bytes are under (it knows of none).
        # Then this code again: the paper is found among the papers kept, by its own bytes, and is the drawing's still.
        # (And the store is slow to give the paper as that page opens, six seconds: longer than the five the page
        # waits before it tidies. What the page is still looking for is not tidied away from in front of it.)
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        wid = pg.evaluate(WRAP_NAMED, KEY)
        text = pg.evaluate("(k) => { const d = JSON.parse(localStorage.getItem(k)); delete d.wrap.id; return JSON.stringify(d); }", KEY)
        pg.goto(BASE + "/api/skribls")
        pg.evaluate("""([k, t]) => { localStorage.setItem(k, t); localStorage.removeItem(k + ':owner');
          localStorage.setItem('__refuse_next', JSON.stringify({ slow: { verb: 'get', keys: ['pad:wrap'], ms: 6000 } })); }""", [KEY, text])
        pg.close()
        t = open_pad(ctx)
        t.on("pageerror", lambda e: errs.append(str(e)[:160]))
        # (What the page's note says in the very turn the paper is laid back: read in a microtask of that turn, before
        # the page's own tidying, which was waiting for the paper, can say it too.)
        t.evaluate("""(k) => { const W = SkriblWrapPaper, merge = W.merge; W.merge = function () { const ok = merge.apply(this, arguments);
          if (ok) Promise.resolve().then(() => { try { window.__heldAsLaid = (JSON.parse(localStorage.getItem(k + ':holds:' + padSlot.id) || 'null') || {}).ids || []; }
                                                 catch (e) { window.__heldAsLaid = ['unreadable']; } });
          return ok; }; }""", KEY)
        until(t, PAPER_IS, timeout=14000)
        first = t.evaluate(PAPER_IS)
        holds = t.evaluate("() => window.__heldAsLaid || []")
        # ...and the copy names its key again BY ITSELF, with nothing drawn.
        by_itself = until(t, "([k, id]) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d && d.wrap && d.wrap.id === id); } catch (e) { return false; } }",
                          arg=[KEY, wid], timeout=8000)
        t.evaluate("() => window.__refuse({})")
        ink(t, 50); kept(t); quiet(t)
        t.evaluate("() => padBytes.sweep()")
        again = t.evaluate(WRAP_NAMED, KEY)
        reopen(t)
        until(t, PAPER_IS, timeout=8000)
        check("the version before put back over a drawing wrapped in a paper made since, and then this one again: the copy that"
              " code wrote names the paper and no key, and the paper is found among the papers kept and laid back (it was"
              " asked for under the old one key, not found, and its bytes swept), though the store took six seconds to give"
              " it and the page tidies at five; the page says that it holds it in the turn it lays it back; the copy names its"
              " key again by itself, nothing drawn; and it is still there after a save, a sweep and a reload",
              bool(made) and first == made and wid in holds and by_itself and again == wid and t.evaluate(PAPER_IS) == made,
              json.dumps({"made": made, "as this code opened it again": first, "its key": wid, "the page's note as it was laid": holds,
                          "named by itself": by_itself, "the copy names again": again,
                          "after a save, a sweep and a reload": t.evaluate(PAPER_IS)}))
        check("the version before put back: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(17):
        print("\nOWNBYTES 17 — the second cold read: a silent store, a slow one, the old one key, and Open it too soon")
        COPY = """(k) => { const d = JSON.parse(localStorage.getItem(k) || 'null') || {};
          return { photo: d.photoMeta ? [d.photoMeta.name, d.photoMeta.id || null] : null, music: d.musicMeta ? [d.musicMeta.name, d.musicMeta.id || null] : null }; }"""

        def both(pg):
            until(pg, PHOTO_ON, timeout=10000)
            until(pg, SONG_ON, timeout=10000)
            return {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB),
                    "song": pg.evaluate("() => (audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null"),
                    "asked for again": pg.evaluate("() => [!!pendingPhotoMeta, !!pendingMusicMeta]")}

        # A STORE THAT ANSWERS NOTHING FOR A WHOLE VISIT. The photo and the song are safely kept. The next visit the
        # store answers nothing; the Pad asks for both again and the person re-adds the same files, which cannot be
        # written. The copy must go on naming the keys that ARE kept: the visit after, the store well, has them.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); add_photo(pg, "a.png", RED); add_song(pg, "song.wav", 0.4); kept(pg); quiet(pg)
        was = pg.evaluate(COPY, KEY)
        x, xs = (was.get("photo") or [None, None])[1], (was.get("music") or [None, None])[1]
        pg.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ broken: true }))")
        reopen(pg)
        asked = until(pg, "() => !!pendingPhotoMeta && !!pendingMusicMeta && !_restoring.photo && !_restoring.music", timeout=25000)
        pg.set_input_files("#photoInput", {"name": "a.png", "mimeType": "image/png", "buffer": png(RED)})
        until(pg, PHOTO_ON, timeout=10000)
        pg.set_input_files("#musicInput", {"name": "song.wav", "mimeType": "audio/wav", "buffer": wav(0.4)})
        until(pg, SONG_ON, timeout=15000)
        until(pg, "() => durableRev === draftRev && mediaDraft.photo !== 'saving' && mediaDraft.music !== 'saving'", timeout=20000)
        pg.wait_for_timeout(1500)                      # (a save of its own would have come by now)
        named = pg.evaluate(COPY, KEY)
        pill = pg.evaluate(PILL)
        pg.evaluate("() => window.__refuse({})")
        reopen(pg)
        got = both(pg)
        pg.wait_for_timeout(5600)                      # the page's own tidying, five seconds after it opens
        keys = pg.evaluate(PAD_KEYS)
        check("a store that answers nothing for a whole visit: the photo and the song, safely kept, are asked for again, and the"
              " person re-adds the same files, which cannot be written. The copy goes on naming the keys that ARE kept (it named"
              " new ones, which nothing was ever under, and the kept bytes were then nobody's); the pill says so (amber); and"
              " the visit after, the store well, has the photo (red) and the song (0.4 s), nothing asked for again, their bytes"
              " still there after the page tidies",
              bool(x) and bool(xs) and asked and named == {"photo": ["a.png", x], "music": ["song.wav", xs]} and bool(pill) and pill["amber"] is True
              and got["photo"] is True and near(got["rgb"], RED) and got["song"] == 0.4 and got["asked for again"] == [False, False]
              and "pad:photo:" + str(x) in keys and "pad:music:" + str(xs) in keys,
              json.dumps({"kept as": was, "asked for again": asked, "the copy after the re-add": named, "pill": pill, "the visit after": got, "in the store": keys}))
        # ...AND ONCE THE STORE TAKES WRITES AGAIN in that same kind of visit, the re-added file's own key is named and
        # the one before is nobody's: nothing stays named that is not needed.
        pg.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ broken: true }))")
        reopen(pg)
        until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=25000)
        pg.set_input_files("#photoInput", {"name": "a.png", "mimeType": "image/png", "buffer": png(RED)})
        until(pg, PHOTO_ON, timeout=10000)
        until(pg, "() => durableRev === draftRev && mediaDraft.photo !== 'saving'", timeout=20000)
        pg.evaluate("() => window.__refuse({})")
        ink(pg, 70)                                    # the next save tries the bytes again, and they land
        landed = until(pg, "() => mediaDraft.photo === 'durable' && draftIsDurable()", timeout=20000)
        until(pg, "([k, x]) => { try { const m = JSON.parse(localStorage.getItem(k)).photoMeta; return !!(m && m.id && m.id !== x); } catch (e) { return false; } }",
              arg=[KEY, x], timeout=8000)
        after = pg.evaluate(COPY, KEY)
        pg.evaluate("() => padBytes.sweep()")
        keys = pg.evaluate(PAD_KEYS)
        check("...and when the store takes writes again in such a visit, the re-added photo lands under a key of its own, the copy"
              " names that one, and the key it went on naming meanwhile is taken by the sweep",
              landed and bool(after.get("photo")) and after["photo"][0] == "a.png" and after["photo"][1] not in (None, x)
              and "pad:photo:" + str(after["photo"][1]) in keys and "pad:photo:" + str(x) not in keys,
              json.dumps({"the copy names": after, "in the store": keys, "it had named": x}))
        # ...AND FROM THEN ON IT IS THAT KEY'S ALONE. Its bytes deleted under the open tab are written again under it
        # (three seconds in the writing), and a copy written meanwhile still names it, never the key before.
        x2 = (after.get("photo") or [None, None])[1]
        pg.evaluate("(k) => SkriblDraftStore.del(k)", "pad:photo:" + str(x2))
        pg.evaluate("() => window.__refuse({ slow: { verb: 'put', keys: ['pad:photo'], ms: 3000 } })")
        pg.evaluate(ASK_NEXT)
        ink(pg, 90)
        again = until(pg, "() => durableRev === draftRev && mediaDraft.photo === 'saving'", timeout=8000)
        ink(pg, 110)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        meanwhile = pg.evaluate(COPY, KEY)
        until(pg, "() => mediaDraft.photo === 'durable'", timeout=10000)
        pg.evaluate("() => window.__refuse({})")
        check("...and from then on the copy names that key alone: its bytes, deleted under the open tab, are written again under"
              " it, and a copy written while they are on their way still names it (never the key it went on naming before)",
              bool(x2) and again and meanwhile.get("photo") == ["a.png", x2] and "pad:photo:" + str(x2) in pg.evaluate(PAD_KEYS),
              json.dumps({"its key": x2, "found gone and being written again": again, "a copy written meanwhile": meanwhile, "in the store": pg.evaluate(PAD_KEYS)}))
        # ...AND A FILE OF ANOTHER NAME, picked for the record in such a visit, is another file: the copy says its name
        # with a key of its own (nothing is under it yet: the pill says so), never its name with the record's key.
        pg.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ broken: true }))")
        reopen(pg)
        until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=25000)
        was2 = pg.evaluate("() => pendingPhotoMeta && pendingPhotoMeta.id")
        pg.set_input_files("#photoInput", {"name": "other.png", "mimeType": "image/png", "buffer": png(BLUE)})
        until(pg, PHOTO_ON, timeout=10000)
        until(pg, "() => durableRev === draftRev && mediaDraft.photo !== 'saving'", timeout=20000)
        pg.wait_for_timeout(1500)
        other = pg.evaluate(COPY, KEY)
        pg.evaluate("() => window.__refuse({})")
        check("...and a file of ANOTHER name picked for the record is another file: the copy says its name with a key of its own,"
              " never its name with the key of the file it was picked in place of",
              bool(was2) and bool(other.get("photo")) and other["photo"][0] == "other.png" and other["photo"][1] not in (None, was2),
              json.dumps({"the record's key": was2, "the copy after": other}))
        check("a silent store: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()
        # THE SAME, AND THE COPY IS FROM BEFORE THE KEYS (a file named, no key; its bytes under the old one key). The
        # re-added file's own key is not named until its bytes have landed: the copy goes on naming it by name alone.
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "a.png", RED); kept(pg); quiet(pg)
        old17 = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        o = old_page(ctx)
        o.evaluate(LAY_OLD, old17)
        o.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ broken: true }))")
        o.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        asked = until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=25000)
        pg.set_input_files("#photoInput", {"name": "a.png", "mimeType": "image/png", "buffer": png(RED)})
        until(pg, PHOTO_ON, timeout=10000)
        until(pg, "() => durableRev === draftRev && mediaDraft.photo !== 'saving'", timeout=20000)
        pg.wait_for_timeout(1500)
        named = pg.evaluate(COPY, KEY)
        pg.evaluate("() => window.__refuse({})")
        reopen(pg)
        until(pg, PHOTO_ON, timeout=10000)
        got = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta")}
        check("...the same over a copy from before the keys: the re-added photo cannot be written, and the copy goes on naming it"
              " by name alone (it named a new key, with nothing under it, and the photo under the old one key was lost to this"
              " drawing); the visit after has it (red), nothing asked for again",
              asked and named.get("photo") == ["a.png", None] and got["photo"] is True and near(got["rgb"], RED) and got["asked for again"] is False,
              json.dumps({"asked for again": asked, "the copy after the re-add": named, "the visit after": got}))
        check("a silent store, a copy from before: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A PAPER WHOSE BYTES LAND AFTER ANOTHER TAB HAS DRAWN ON. T1 chooses a new paper and the store takes four
        # seconds over it. T1's save comes first: its copy says the paper and names no key. T2 draws inside the four
        # seconds, so T1's drawing waits as it was written. Then the bytes land. T1 has nothing new and the slot is
        # T2's: it must not write the slot (its older drawing would become the newest). Its own waiting copy is its
        # own to say again.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        t1, t2 = open_pad(ctx), open_pad(ctx)
        errs = []
        for q in (t1, t2):
            q.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(t1, -160); kept(t1)
        ink(t2, 40); kept(t2)
        t1.evaluate("() => window.__refuse({ slow: { verb: 'put', keys: ['pad:wrap'], ms: 4000 } })")
        new_paper(t1, RED)
        until(t1, "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d && d.wrap && d.wrap.paper && d.wrap.paper.left); } catch (e) { return false; } }",
              arg=KEY, timeout=8000)
        made = t1.evaluate(PAPER_IS)
        ink(t2, 80); kept(t2)                          # inside the four seconds: T1's drawing waits, as it was written
        newest = (t2.evaluate(STATE, KEY)["slot"] or {}).get("points")
        landed = until(t1, "() => padWrap.state() === 'durable' && !!padWrap.kept()", timeout=12000)
        k17 = t1.evaluate("() => padWrap.kept()")
        t1.wait_for_timeout(1800)                      # (past where a save of its own would have come)
        said = t2.evaluate(STATE, KEY)
        t1.close()
        t3 = open_pad(ctx)                             # another page opens, and tidies by itself five seconds on
        t3.wait_for_timeout(5800)
        t3.evaluate("() => padBytes.sweep()")
        keys = t3.evaluate(PAD_KEYS)
        t3.close(); t2.close()
        t, terrs = visit(ctx)
        open_it(t)
        until(t, PAPER_IS, timeout=8000)
        back = t.evaluate(PAPER_IS)
        check("a paper whose bytes land after another tab has drawn on (its drawing waits by then, its copy naming no key): the tab"
              " says its own waiting copy again, naming the landed key, and leaves the slot as it is (the other tab's drawing"
              " stays the newest); the paper's bytes are still there after its tab has gone and another page has tidied (they"
              " went: nothing named them); and Open it brings the drawing back in its paper",
              bool(made) and landed and bool(k17) and [True, k17] in [w.get("wrap") for w in said["waiting"] if isinstance(w, dict)]
              and (said["slot"] or {}).get("points") == newest and (said["slot"] or {}).get("wrap") is None
              and "pad:wrap:" + str(k17) in keys and back == made,
              json.dumps({"made": made, "landed under": k17, "the waiting copies": said["waiting"], "the slot": said["slot"], "in the store after": keys, "after Open it": back}))
        check("a paper that lands late: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # THE OLD ONE KEY IS NOT LEFT WHERE THE VERSION BEFORE WOULD READ IT. Two tabs of the code before left a photo
        # under the old one key (red, image.png) and a WAITING drawing that names it by name alone. This code opens,
        # and a new drawing takes another photo of the same name (blue). The version before, put back, draws whatever
        # is under the old one key under a drawing whose photo has that name: so nothing may be left there. And the
        # waiting drawing still has its own.
        ctx = b.new_context()
        pg = open_pad(ctx)
        ink(pg); add_photo(pg, "image.png", RED); kept(pg); quiet(pg)
        old17 = pg.evaluate(TAKE_OLD, KEY)
        ctx.close()
        ctx = b.new_context()
        o = old_page(ctx)
        o.evaluate(LAY_OLD, {"photo": old17.get("photo")})
        o.evaluate("([k, t]) => localStorage.setItem(k + ':waiting:oldtab', JSON.stringify({ w: 'oldtab', at: Date.now() - 60000, data: t }))", [KEY, old17["text"]])
        o.close()
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        until(pg, BAR, timeout=10000)
        pg.click(".othertab-x")
        ink(pg); add_photo(pg, "image.png", BLUE); kept(pg); quiet(pg)
        pg.wait_for_timeout(5800)                      # the page's own tidying
        pg.evaluate("() => padBytes.sweep()")
        under = pg.evaluate("() => SkriblDraftStore.get('pad:photo').then((r) => (r ? r.name : null), () => 'unread')")
        mine = pg.evaluate(STATE, KEY)
        pg.close()
        t, terrs = visit(ctx)
        open_it(t)
        until(t, PHOTO_ON, timeout=10000)
        theirs = {"photo": t.evaluate(PHOTO_ON), "rgb": t.evaluate(PHOTO_RGB), "asked for again": t.evaluate("() => !!pendingPhotoMeta")}
        check("an old one key that a WAITING drawing names by name alone, and a new drawing with another photo of the same name:"
              " nothing is left under the old one key (it stayed there for as long as the waiting drawing named it, and the"
              " version before, put back, drew it under the new drawing); the new drawing's copy names its own key; and Open"
              " it brings the waiting drawing back over ITS photo (red), found where the old one key's bytes went",
              under is None and bool(((mine["slot"] or {}).get("photo") or [None, None])[1])
              and theirs["photo"] is True and near(theirs["rgb"], RED) and theirs["asked for again"] is False,
              json.dumps({"under the old one key": under, "the new drawing's copy": mine["slot"], "in the store": mine["keys"], "the waiting drawing, opened": theirs}))
        check("the old one key, never left: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # A PICK REFUSED LATE, AND THE STORE'S OWN FILE SLOW TO OPEN AFTER IT. The drawing's photo could not be opened
        # this once and is asked for again. The person picks a file that is no picture; the editor takes ten seconds to
        # say so. The store is then asked for the photo once more, and its file takes six seconds to open: it lands
        # sixteen seconds after the pick. Whatever the pick set ticking (fifteen seconds) is the pick's, not the photo's.
        ctx = b.new_context()
        ctx.add_init_script(DECODES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        add_photo(pg, "second.png", BLUE)
        pg.evaluate("() => { const el = document.getElementById('photoOpacity'); el.value = 60; el.dispatchEvent(new Event('input', { bubbles: true })); }")
        ink(pg); kept(pg); quiet(pg)
        y = pg.evaluate("() => _mediaId.photo")
        pg.evaluate("() => sessionStorage.setItem('__failDecode', '1')")
        reopen(pg)
        asked = until(pg, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=19000)
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '10000')")
        pg.set_input_files("#photoInput", {"name": "b.png", "mimeType": "image/png", "buffer": b"\x89PNG\r\n\x1a\n" + b"no picture here" * 8})
        pg.wait_for_timeout(300)
        pg.evaluate("() => sessionStorage.setItem('__slowDecode', '6000')")     # what the store hands back, once the pick is refused
        landed = until(pg, "() => photoBgImg._fileName === 'second.png' && photoAttached() && photoBgImg.complete && photoBgImg.naturalWidth > 0", timeout=24000)
        pg.wait_for_timeout(700)
        late = {"photo": pg.evaluate(PHOTO_ON), "asked for again": pg.evaluate("() => !!pendingPhotoMeta"),
                "see-through": pg.evaluate("() => (photoBgImg && photoBgImg.style.opacity !== '') ? Math.round(parseFloat(photoBgImg.style.opacity) * 100) : null")}
        pg.evaluate("() => sessionStorage.removeItem('__slowDecode')")
        ink(pg, 50)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        m = pg.evaluate("(k) => (JSON.parse(localStorage.getItem(k)) || {}).photoMeta || null", KEY)
        check("a pick refused ten seconds late, and the store's own file six seconds in the opening after it: the photo lands as it"
              " was set (60% see-through) and nothing is asked for again (the pick's own fifteen seconds ran out on the photo"
              " that was still opening: \"Media missing\", and it landed as a new photo, its settings gone); the copy written"
              " after names it, its key and how it was set",
              asked and landed and late == {"photo": True, "asked for again": False, "see-through": 60}
              and bool(m) and m.get("name") == "second.png" and m.get("id") == y and m.get("opacity") == 0.6,
              json.dumps({"asked for": asked, "landed": landed, "as it landed": late, "the copy names": m, "its key": y}))
        check("a pick refused late: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # OPEN IT, PRESSED WHILE THIS TAB'S OWN PAPER IS STILL BEING READ BACK. The newest drawing is wrapped in a new
        # paper; another drawing waits. The next visit the store takes four seconds to give the paper, and Open it is
        # pressed inside them. The drawing that makes way must be kept WITH its paper, somewhere.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        a17, b17 = open_pad(ctx), open_pad(ctx)
        errs = []
        for q in (a17, b17):
            q.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a17, -160); kept(a17)
        ink(b17, 40); new_paper(b17, RED)
        until(b17, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(b17); quiet(b17)
        made = b17.evaluate(PAPER_IS)
        k7 = b17.evaluate(WRAP_NAMED, KEY)
        b17.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ slow: { verb: 'get', keys: ['pad:wrap'], ms: 4000 } }))")
        a17.close(); b17.close()
        t, terrs = visit(ctx)
        early = t.evaluate(PAPER_IS)                   # not back yet
        open_it(t)
        t.evaluate("() => window.__refuse({})")
        t.wait_for_timeout(600)
        drafts = t.evaluate("() => Promise.resolve(window.SkriblSavedDrafts.list()).then((l) => (l || []).length, () => -1)")
        waits = t.evaluate(STATE, KEY)["waiting"]
        t.wait_for_timeout(5600)
        t.evaluate("() => padBytes.sweep()")
        keys = t.evaluate(PAD_KEYS)
        back = None
        if until(t, BAR, timeout=6000):
            open_it(t)
            until(t, PAPER_IS, timeout=8000)
            back = t.evaluate(PAPER_IS)
        check("Open it, pressed while this tab's own paper is still being read back from the store: the drawing that makes way is"
              " kept with its paper: it waits whole, its copy naming the paper's key, whose bytes are still there after the"
              " page tidies, and Open it brings it back wrapped (it was put in Drafts as the page held it, without its paper,"
              " its copy written over and the paper's bytes then nobody's)",
              bool(made) and early is None and bool(k7) and [True, k7] in [w.get("wrap") for w in waits if isinstance(w, dict)]
              and "pad:wrap:" + str(k7) in keys and back == made,
              json.dumps({"made": made, "as Open it was pressed": early, "its key": k7, "in Drafts": drafts, "the waiting copies": waits, "in the store after": keys,
                          "opened again": back}))
        check("Open it too soon: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # ...AND WHILE ITS OWN SONG IS STILL BEING CHECKED (the editor asks the browser whether it will play: four seconds
        # here). The page does not hold the song yet, so the drawing is not filed as the page holds it.
        ctx = b.new_context()
        ctx.add_init_script("""(() => { let f; Object.defineProperty(window, 'skriblDecodeCheckAudio', { configurable: true, get() { return f; },
            set(v) { f = function (file) { const slow = +(localStorage.getItem('__slowAudio') || 0);
                return slow ? new Promise((r) => setTimeout(() => v(file).then(r), slow)) : v(file); }; } }); })()""")
        a17, b17 = open_pad(ctx), open_pad(ctx)
        errs = []
        for q in (a17, b17):
            q.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a17, -160); kept(a17)
        ink(b17, 40); add_song(b17, "song.wav", 0.4); kept(b17); quiet(b17)
        ks = ((b17.evaluate(STATE, KEY)["slot"] or {}).get("music") or [None, None])[1]
        b17.evaluate("() => localStorage.setItem('__slowAudio', '4000')")
        a17.close(); b17.close()
        t, terrs = visit(ctx)
        early = t.evaluate(SONG_ON)                    # not back yet: the editor is still looking at it
        open_it(t)
        t.evaluate("() => localStorage.removeItem('__slowAudio')")
        t.wait_for_timeout(600)
        waits = t.evaluate(STATE, KEY)["waiting"]
        t.evaluate("() => padBytes.sweep()")
        keys = t.evaluate(PAD_KEYS)
        back = None
        if until(t, BAR, timeout=6000):
            open_it(t)
            until(t, SONG_ON, timeout=10000)
            back = t.evaluate("() => (audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null")
        check("...and pressed while the drawing's own song is still being checked: it waits whole, its copy naming the song's"
              " key, whose bytes are still there after the page tidies, and Open it brings it back with its song (0.4 s) (it"
              " was filed without the song, and the song's bytes were then nobody's)",
              early is False and bool(ks) and ["song.wav", ks] in [w.get("music") for w in waits if isinstance(w, dict)]
              and "pad:music:" + str(ks) in keys and back == 0.4,
              json.dumps({"the song there as Open it was pressed": early, "its key": ks, "the waiting copies": waits, "in the store after": keys, "opened again": back}))
        check("Open it with a song still being checked: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # ...AND A PAPER STILL OWED (the store would not give it at all) as Open it is pressed: the same.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        a17, b17 = open_pad(ctx), open_pad(ctx)
        errs = []
        for q in (a17, b17):
            q.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a17, -160); kept(a17)
        ink(b17, 40); new_paper(b17, RED)
        until(b17, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(b17); quiet(b17)
        made = b17.evaluate(PAPER_IS)
        k7 = b17.evaluate(WRAP_NAMED, KEY)
        b17.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ get: ['pad:wrap'] }))")
        a17.close(); b17.close()
        t, terrs = visit(ctx)
        t.wait_for_timeout(900)                        # the read has been refused by now: the paper is owed
        owed = t.evaluate("() => { const k = SkriblWrapPaper.keep(); return [!!(k && k.fresh && k.fresh.picture), wrapOwed()]; }")
        open_it(t)
        t.evaluate("() => window.__refuse({})")
        t.wait_for_timeout(600)
        waits = t.evaluate(STATE, KEY)["waiting"]
        t.evaluate("() => padBytes.sweep()")
        keys = t.evaluate(PAD_KEYS)
        back = None
        if until(t, BAR, timeout=6000):
            open_it(t)
            until(t, PAPER_IS, timeout=8000)
            back = t.evaluate(PAPER_IS)
        check("...and a paper still OWED as Open it is pressed (the store would not give it): the drawing that makes way waits"
              " whole, its copy naming the paper's key; and once the store answers, Open it brings it back wrapped",
              bool(made) and owed == [False, True] and bool(k7) and [True, k7] in [w.get("wrap") for w in waits if isinstance(w, dict)]
              and "pad:wrap:" + str(k7) in keys and back == made,
              json.dumps({"made": made, "the paper there, and owed, as Open it was pressed": owed, "its key": k7, "the waiting copies": waits,
                          "in the store after": keys, "opened again": back}))
        check("Open it with a paper owed: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # SAVE DRAFT, PRESSED WHILE THE PAPER IS STILL BEING READ BACK: not yet (the draft would be filed without the
        # paper's picture); once it is back, the draft has it.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        made = pg.evaluate(PAPER_IS)
        pg.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ slow: { verb: 'get', keys: ['pad:wrap'], ms: 4000 } }))")
        reopen(pg)
        pg.wait_for_timeout(600)
        COUNT = "() => Promise.resolve(window.SkriblSavedDrafts.list()).then((l) => (l || []).map((d) => d.id), () => ['unread'])"
        early = pg.evaluate("() => Promise.resolve(window.SkriblSavedDrafts.save()).then((r) => (r ? 'saved' : 'not yet'), () => 'refused')")
        early_n = pg.evaluate(COUNT)
        until(pg, PAPER_IS, timeout=10000)
        pg.evaluate("() => window.__refuse({})")
        late = pg.evaluate("() => Promise.resolve(window.SkriblSavedDrafts.save()).then((r) => (r ? 'saved' : 'not yet'), () => 'refused')")
        ids = pg.evaluate(COUNT)
        got = None
        if len(ids) == 1 and ids[0] != "unread":
            d = open_pad(ctx, f"/skribl-pad?draft={ids[0]}")
            until(d, PAPER_IS, timeout=10000)
            got = d.evaluate(PAPER_IS)
            d.close()
        check("Save draft, pressed while the paper is still being read back from the store: not yet (it filed the drawing as the"
              " page then held it, the paper without its picture); pressed once the paper is back, the draft has the paper",
              bool(made) and early == "not yet" and early_n == [] and late == "saved" and got == made,
              json.dumps({"made": made, "while it was being read": [early, early_n], "once it was back": [late, ids], "the draft, opened": got}))
        check("Save draft too soon: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A WAITING DRAWING WHOSE COPY SAYS A PAPER AND NO KEY (the version before, put back, writes its copies so), and
        # ANOTHER page tidies. The paper's bytes are among the papers kept and nothing names them: none may go.
        ctx = b.new_context()
        a17, b17 = open_pad(ctx), open_pad(ctx)
        errs = []
        for q in (a17, b17):
            q.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a17, -160); new_paper(a17, RED)
        until(a17, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(a17); quiet(a17)
        made = a17.evaluate(PAPER_IS)
        k7 = a17.evaluate(WRAP_NAMED, KEY)
        ink(b17, 40); kept(b17)                        # the wrapped drawing waits
        a17.close()
        b17.evaluate("""(k) => { for (const x of Object.keys(localStorage)) { if (x.indexOf(k + ':waiting:') !== 0) continue;
          const rec = JSON.parse(localStorage.getItem(x)), d = JSON.parse(rec.data); if (d.wrap) delete d.wrap.id;
          rec.data = JSON.stringify(d); localStorage.setItem(x, JSON.stringify(rec)); } }""", KEY)
        taken = b17.evaluate("() => padBytes.sweep()")
        keys = b17.evaluate(PAD_KEYS)
        b17.close()
        t, terrs = visit(ctx)
        open_it(t)
        until(t, PAPER_IS, timeout=8000)
        back = t.evaluate(PAPER_IS)
        check("a WAITING drawing whose copy says a paper and no key, and another page tidies: no paper is taken (its bytes went:"
              " nothing named them); Open it brings the drawing back in its paper, found among the papers kept by its own bytes",
              bool(made) and bool(k7) and "pad:wrap:" + str(k7) in keys and taken == [] and back == made,
              json.dumps({"made": made, "its bytes' key": k7, "the tidying took": taken, "in the store": keys, "after Open it": back}))
        check("a waiting paper with no key: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(18):
        print("\nOWNBYTES 18 — the third cold read: a paper's write still out, a pick as the page opens, Open it with a photo asked for")
        WRAP_SAYS = """(k) => { try { const w = (JSON.parse(localStorage.getItem(k)) || {}).wrap || {};
          return { id: w.id || null, to: w.to || null, ready: (w.paper && w.paper.ready) || null, left: !!(w.paper && w.paper.left) }; } catch (e) { return null; } }"""
        WRAPS = "() => window.SkriblDraftStore.keys().then(ks => ks.filter(k => typeof k === 'string' && k.indexOf('pad:wrap') === 0).sort())"

        # A PAPER'S WRITE STILL OUT WHEN THE PAPER GOES BACK TO THE ONE ALREADY KEPT. A new paper with a tune is kept
        # (K1). The store is slow (a phone writing a song-sized record: three seconds). The person taps a ready-made
        # paper (its tune's bytes set out), then their own paper again before those have landed. The stray write must
        # not become "the kept paper" when it lands.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); kept(pg)
        new_paper(pg, RED)
        tuned = pg.evaluate("(b64) => { const ok = SkriblWrapPaper.setTune({ data: 'data:audio/wav;base64,' + b64, seconds: 0.4, name: 'tune.wav' }); scheduleAutosave(); return ok; }",
                            base64.b64encode(wav(0.4)).decode())
        until(pg, "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d.wrap && d.wrap.id && padWrap.kept() === d.wrap.id && !padWrap.writing() && d.wrap.paper.tune !== undefined) && durableRev === draftRev; } catch (e) { return false; } }",
              arg=KEY, timeout=15000)
        quiet(pg)
        k1, made = pg.evaluate(WRAP_NAMED, KEY), pg.evaluate(PAPER_IS)
        pg.evaluate("() => window.__refuse({ slow: { verb: 'put', keys: ['pad:wrap'], ms: 3000 } })")
        pg.evaluate("() => SkriblWrapPaper.pick('confetti').then(() => { scheduleAutosave(); })")
        out1 = until(pg, "() => padWrap.writing()", timeout=4000)
        pg.evaluate("() => SkriblWrapPaper.pick('new').then(() => { scheduleAutosave(); })")
        pg.wait_for_timeout(4600)                      # the stray write has landed by now
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(1500)
        says = pg.evaluate(WRAP_SAYS, KEY)
        sheet = pg.evaluate("() => SkriblWrapPaper.state().name")
        pg.evaluate("() => window.__refuse({})")
        pg.evaluate("() => padBytes.sweep()")
        wraps = pg.evaluate(WRAPS)
        reopen(pg); until(pg, PAPER_IS, timeout=8000)
        check("a paper's write still out when the paper goes back to the one already kept (a ready-made paper tapped, then the"
              " person's own again, on a store three seconds slow): the copy goes on naming the kept paper's key and says that"
              " paper; its bytes are still there after the page tidies; and a reload comes back in it (the stray write, landing,"
              " became \"the kept paper\": the copy named a paper that was not on the sheet, and the one on the sheet went)",
              bool(k1) and bool(made) and tuned is True and out1 and sheet == "new" and bool(says) and says["id"] == k1 and says["ready"] is None
              and "pad:wrap:" + str(k1) in wraps and pg.evaluate(PAPER_IS) == made,
              json.dumps({"kept under": k1, "another paper's write was out": out1, "the sheet's paper": sheet, "the copy says": says, "in the store": wraps,
                          "after a reload": pg.evaluate(PAPER_IS), "made": made}))
        check("a paper's write still out: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()
        # ...AND A PAPER WITH NO BYTES OF ITS OWN TAPPED, THEN THE KEPT ONE AGAIN: nothing is written again, and the copy
        # names the key that was kept all along.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        k1, made = pg.evaluate(WRAP_NAMED, KEY), pg.evaluate(PAPER_IS)
        pg.evaluate("() => SkriblWrapPaper.pick('confetti').then(() => { scheduleAutosave(); })")
        until(pg, "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d.wrap && d.wrap.paper && d.wrap.paper.ready) && durableRev === draftRev; } catch (e) { return false; } }",
              arg=KEY, timeout=8000)
        pg.evaluate("() => SkriblWrapPaper.pick('new').then(() => { scheduleAutosave(); })")
        again = until(pg, "([k, id]) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d.wrap && d.wrap.id === id) && durableRev === draftRev; } catch (e) { return false; } }",
                      arg=[KEY, k1], timeout=8000)
        pg.wait_for_timeout(5800)                      # past the page's own tidying
        puts = [k for k in pg.evaluate("() => window.__gputs || []") if k.startswith("pad:wrap")]
        wraps = pg.evaluate(WRAPS)
        check("...and a paper with no bytes of its own tapped, then the kept one again: the copy names the key that was kept all"
              " along, its bytes are still there after the page tidies, and nothing was written again (the kept paper was"
              " forgotten at the first tap, let go, and megabytes written afresh under another key at the second)",
              bool(k1) and again and wraps == ["pad:wrap:" + str(k1)] and puts == ["pad:wrap:" + str(k1)],
              json.dumps({"kept under": k1, "named again": again, "in the store": wraps, "writes of a paper": puts, "the copy says": pg.evaluate(WRAP_SAYS, KEY)}))
        # ...BACK AT THE KEPT PAPER, IT IS THE KEPT PAPER AGAIN: another paper chosen now, whose bytes the store refuses,
        # leaves the copy naming the kept one, as it was kept.
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        new_paper(pg, BLUE)
        until(pg, "() => durableRev === draftRev && padWrap.state() === 'failed'", timeout=10000)
        pg.wait_for_timeout(500)
        back_at = pg.evaluate(WRAP_SAYS, KEY)
        pg.evaluate("() => window.__refuse({})")
        check("...back at the kept paper, it is the kept paper again: another one chosen then, which the store will not take,"
              " leaves the copy naming the kept paper's key",
              bool(back_at) and back_at["id"] == k1 and back_at["to"] is None, json.dumps({"kept under": k1, "the copy says": back_at}))
        check("a paper tapped away and back: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()
        # ...AND PUT AWAY, IT IS NOT SAID: the kept paper, a paper with no bytes tapped, then ANOTHER paper whose bytes are
        # four seconds in the landing. The copy written meanwhile says the new paper and the key it is going to, never
        # the paper of two taps ago.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        k1 = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => SkriblWrapPaper.pick('confetti').then(() => { scheduleAutosave(); })")
        until(pg, "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d.wrap && d.wrap.paper && d.wrap.paper.ready) && durableRev === draftRev; } catch (e) { return false; } }",
              arg=KEY, timeout=8000)
        pg.evaluate("() => window.__refuse({ slow: { verb: 'put', keys: ['pad:wrap'], ms: 4000 } })")
        new_paper(pg, BLUE)
        until(pg, "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d.wrap && d.wrap.paper && d.wrap.paper.left) && durableRev === draftRev; } catch (e) { return false; } }",
              arg=KEY, timeout=8000)
        away = pg.evaluate(WRAP_SAYS, KEY)
        pg.evaluate("() => window.__refuse({})")
        check("...and put away, the kept paper is not said: after a paper with no bytes, ANOTHER paper chosen, its bytes four"
              " seconds in the landing: the copy written meanwhile says the new paper and the key it is going to, never the"
              " kept paper of two taps ago",
              bool(away) and away["id"] is None and bool(away["to"]) and away["to"] != k1 and away["left"] is True,
              json.dumps({"kept under": k1, "the copy says": away}))
        legacy = pg.evaluate("""() => [_legacyTexts('pad:wrap', [JSON.stringify({ wrap: { paper: { left: '1:1' }, to: 'X' } })]),
                                       _legacyTexts('pad:wrap', [JSON.stringify({ wrap: { paper: { left: '1:1' }, id: 'X' } })]),
                                       _legacyTexts('pad:wrap', [JSON.stringify({ wrap: { paper: { left: '1:1' } } })])]""")
        check("...a copy that says the key a paper is going to is not one that names a paper with no key (the papers nobody names"
              " are not kept back for it); one that says a paper and neither is",
              legacy == [False, False, True], json.dumps(legacy))
        check("a paper put away: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A WRONG FILE PICKED AS THE PAGE OPENS, while the store's own answer for the drawing's photo is still on its
        # way (two and a half seconds). The pick is refused. The photo then lands ONCE, as it was set. (The photo
        # takes the editor a second and a half to open: longer than the gap between two answers, were the store
        # asked twice, so that neither would have been taken before the other came.)
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        ctx.add_init_script(DECODES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        add_photo(pg, "second.png", BLUE)
        pg.evaluate("() => { const el = document.getElementById('photoOpacity'); el.value = 60; el.dispatchEvent(new Event('input', { bubbles: true })); }")
        ink(pg); kept(pg); quiet(pg)
        y = pg.evaluate("() => _mediaId.photo")
        pg.evaluate("""() => { localStorage.setItem('__refuse_next', JSON.stringify({ slow: { verb: 'get', keys: ['pad:photo'], ms: 2500 } }));
          sessionStorage.setItem('__slowDecode', '1500'); }""")
        reopen(pg)
        still_out = pg.evaluate("() => !!_restoring.photo")
        pg.set_input_files("#photoInput", {"name": "notes.txt", "mimeType": "text/plain", "buffer": b"not a picture"})
        until(pg, PHOTO_ON, timeout=12000)
        pg.wait_for_timeout(4500)                      # (a second hand-back would have come, and landed, by now)
        pg.evaluate("() => { window.__refuse({}); sessionStorage.removeItem('__slowDecode'); }")
        seen = {"photo": pg.evaluate(PHOTO_ON), "rgb": pg.evaluate(PHOTO_RGB), "asked for again": pg.evaluate("() => !!pendingPhotoMeta"),
                "see-through": pg.evaluate("() => (photoBgImg && photoBgImg.style.opacity !== '') ? Math.round(parseFloat(photoBgImg.style.opacity) * 100) : null")}
        ink(pg, 30)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        m = pg.evaluate("(k) => (JSON.parse(localStorage.getItem(k)) || {}).photoMeta || null", KEY)
        check("a file that is no picture, picked as the page opens while the store's own answer for the drawing's photo is still"
              " on its way: refused, and the photo lands once, as it was set (60% see-through), nothing asked for again; the"
              " copy written after names it, its key and how it was set (the store was asked a second time, handed the photo"
              " back twice, and the second landed as a new photo: its settings gone)",
              still_out is True and seen["photo"] is True and near(seen["rgb"], BLUE) and seen["asked for again"] is False and seen["see-through"] == 60
              and bool(m) and m.get("id") == y and m.get("opacity") == 0.6,
              json.dumps({"the store's answer was still out": still_out, "as it landed": seen, "the copy names": m, "its key": y}))
        check("a wrong file as the page opens: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # OPEN IT, PRESSED WHILE THE PAD IS ASKING FOR THIS DRAWING'S PHOTO AGAIN (the store would not give it this
        # once; its bytes are there). The page does not hold the photo, so the drawing is not filed as the page holds it.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        a18, b18 = open_pad(ctx), open_pad(ctx)
        errs = []
        for q in (a18, b18):
            q.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(a18, -160); kept(a18)
        ink(b18, 40); add_photo(b18, "a.png", RED); kept(b18); quiet(b18)
        x18 = ((b18.evaluate(STATE, KEY)["slot"] or {}).get("photo") or [None, None])[1]
        b18.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ get: ['pad:photo'] }))")
        a18.close(); b18.close()
        t, terrs = visit(ctx)
        asked = until(t, "() => !!pendingPhotoMeta && !_restoring.photo", timeout=12000)
        open_it(t)
        t.evaluate("() => window.__refuse({})")
        t.wait_for_timeout(600)
        waits = t.evaluate(STATE, KEY)["waiting"]
        t.evaluate("() => padBytes.sweep()")
        keys = t.evaluate(PAD_KEYS)
        back = None
        if until(t, BAR, timeout=6000):
            open_it(t)
            until(t, PHOTO_ON, timeout=10000)
            back = {"photo": t.evaluate(PHOTO_ON), "rgb": t.evaluate(PHOTO_RGB), "asked for again": t.evaluate("() => !!pendingPhotoMeta")}
        check("Open it, pressed while the Pad is asking for this drawing's photo again (its bytes are in the store; the store"
              " would not give them this once): the drawing waits whole, its copy naming the photo's key, whose bytes are still"
              " there after the page tidies; and Open it brings it back over its photo (it was put in Drafts without the photo,"
              " the other drawing written over the only copy that named it, and the bytes were then nobody's)",
              asked and bool(x18) and ["a.png", x18] in [w.get("photo") for w in waits if isinstance(w, dict)] and "pad:photo:" + str(x18) in keys
              and bool(back) and back["photo"] is True and near(back["rgb"], RED) and back["asked for again"] is False,
              json.dumps({"asked for again": asked, "its key": x18, "the waiting copies": waits, "in the store after": keys, "opened again": back}))
        check("Open it with a photo asked for: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

        # A PAPER FOUND GONE, AND THE STORE REFUSES TO TAKE IT AGAIN: the pill does not say Saved at the save after.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); new_paper(pg, RED)
        until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
        kept(pg); quiet(pg)
        key18 = "pad:wrap:" + str(pg.evaluate(WRAP_NAMED, KEY))
        pg.evaluate("(k) => SkriblDraftStore.del(k)", key18)
        pg.evaluate("() => window.__refuse({ put: ['pad:wrap'] })")
        pg.evaluate(ASK_NEXT)
        ink(pg, 90)
        found = until(pg, "() => durableRev === draftRev && padWrap.state() === 'failed'", timeout=10000)
        ink(pg, 110)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(700)
        after = {"paper": pg.evaluate("() => padWrap.state()"), "pill": pg.evaluate(PILL), "safe to leave": pg.evaluate("() => draftIsDurable()")}
        pg.evaluate("() => window.__refuse({})")
        ink(pg, 130)
        healed = until(pg, "(k) => SkriblDraftStore.has(k)", arg=key18, timeout=10000)
        check("a paper's bytes found gone, and the store refusing to take them again: the save after does not call it Saved (the"
              " paper was the one \"already kept\", so the pill went green over bytes that were not there); once the store"
              " takes writes, they are written again under the same key",
              found and after["paper"] != "durable" and bool(after["pill"]) and after["pill"]["amber"] is True and after["safe to leave"] is False and healed,
              json.dumps({"found gone, and refused": found, "at the save after": after, "written again": healed}))
        check("a paper found gone and refused: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A FIRST PAPER'S COPY, WRITTEN BEFORE ITS BYTES HAVE LANDED, SAYS THE KEY THEY ARE GOING TO. Another paper of the
        # very same lengths is made after it; a drawing left waiting with the first comes back in ITS paper, by that
        # key, not in whichever paper of that length is newest.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        ink(pg); kept(pg)
        pg.evaluate("() => window.__refuse({ slow: { verb: 'put', keys: ['pad:wrap'], ms: 4000 } })")
        new_paper(pg, RED)
        until(pg, "(k) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d && d.wrap && d.wrap.paper && d.wrap.paper.left) && durableRev === draftRev; } catch (e) { return false; } }",
              arg=KEY, timeout=8000)
        text_a = pg.evaluate("(k) => localStorage.getItem(k)", KEY)
        says = pg.evaluate(WRAP_SAYS, KEY)
        pg.evaluate("([k, t]) => localStorage.setItem(k + ':waiting:other', JSON.stringify({ w: 'other', at: Date.now() - 1000, data: t }))", [KEY, text_a])
        until(pg, WRAP_NAMED, arg=KEY, timeout=12000)
        ka = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => window.__refuse({})")
        new_paper(pg, RED)
        until(pg, "([k, a]) => { try { const d = JSON.parse(localStorage.getItem(k)); return !!(d.wrap && d.wrap.id && d.wrap.id !== a); } catch (e) { return false; } }",
              arg=[KEY, ka], timeout=15000)
        kept(pg); quiet(pg)
        kb = pg.evaluate(WRAP_NAMED, KEY)
        pg.evaluate("() => padBytes.sweep()")
        wraps = pg.evaluate(WRAPS)
        pg.close()
        t, terrs = visit(ctx)
        open_it(t)
        until(t, PAPER_IS, timeout=8000)
        until(t, WRAP_NAMED, arg=KEY, timeout=8000)
        got = t.evaluate(WRAP_NAMED, KEY)
        check("a first paper's copy, written before its bytes have landed, says the key they are going to: a drawing left waiting"
              " with it comes back in ITS paper by that key, though another paper of the very same lengths was made since (it"
              " said no key, and was handed whichever paper of that length was newest: another drawing's, for two gift tunes of"
              " one length)",
              bool(says) and says["id"] is None and bool(ka) and says["to"] == ka and bool(kb) and kb != ka
              and "pad:wrap:" + str(ka) in wraps and got == ka,
              json.dumps({"the copy written first says": says, "its bytes landed under": ka, "the paper made since": kb, "in the store": wraps, "opened, the copy names": got}))
        check("a first paper's copy: no page errors", not errs and not terrs, "; ".join((errs + terrs)[:2]))
        ctx.close()

    # ---------------------------------------------------------------------------------------------------------
    if part(19):
        print("\nOWNBYTES 19 — what the store still owes a drawing: asked for again, said while it is owed, and kept through New and Undo")
        # A drawing over a photo set 60% see-through, with a song, wrapped in a paper of its own, all of it kept; and the
        # page opened again on a store that will not answer for `what`. What the page then says, and what it asks.
        KINDS = ["pad:photo", "pad:music", "pad:wrap"]
        ASKS = """() => { const S = window.SkriblDraftStore; if (S.__asks) return; S.__asks = []; const get = S.get; S.get = function (k) { S.__asks.push([String(k).split(':')[1], Math.round(performance.now())]); return get.apply(S, arguments); }; }"""
        HAS = "() => ({ photo: !!(photoBgImg && photoBgImg._fileName && photoBgImg.getAttribute('src')), song: !!(audioEl && audioEl._fileName), paper: (" + PAPER_IS + ")(), asked: [!!pendingPhotoMeta, !!pendingMusicMeta] })"

        def owed(what, wrap=True):
            """The drawing kept, and its page opened again with the store refusing to hand back `what` (kinds of key)."""
            ctx = b.new_context()
            ctx.add_init_script(GATES)
            pg = open_pad(ctx)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            add_photo(pg, "hill.png", RED)
            pg.evaluate("() => { const el = document.getElementById('photoOpacity'); el.value = 60; el.dispatchEvent(new Event('input', { bubbles: true })); }")
            add_song(pg, "song.wav", 0.6)
            ink(pg)
            if wrap:
                new_paper(pg, RED)
                until(pg, WRAP_NAMED, arg=KEY, timeout=15000)
            kept(pg); quiet(pg)
            made, keys = pg.evaluate(PAPER_IS), pg.evaluate(PAD_KEYS)
            pg.evaluate("(w) => localStorage.setItem('__refuse_next', JSON.stringify({ get: w }))", what)
            reopen(pg)
            pg.evaluate(ASKS)
            return ctx, pg, errs, made, keys
        SEEN = "() => Math.round(parseFloat(photoBgImg.style.opacity || '1') * 100)"

        # THE STORE REFUSES AS THE PAGE OPENS, and answers a little later. Nobody does anything.
        ctx, pg, errs, made, keys = owed(KINDS)
        until(pg, "() => _missed.photo && _missed.music && _missed.wrap && !!window.askLater", timeout=8000)
        first, said = pg.evaluate(HAS), pg.evaluate(PILL)
        pg.wait_for_timeout(3600)      # past the page's first save, which asks too: what brings them back is its own asking
        pg.evaluate("() => window.__refuse({})")
        came = until(pg, "() => !!(photoBgImg && photoBgImg._fileName) && !!(audioEl && audioEl._fileName) && !pendingPhotoMeta && !pendingMusicMeta && !!(" + PAPER_IS + ")()", timeout=14000)
        until(pg, "() => !document.getElementById('autosaveStatus').classList.contains('partial') || document.getElementById('autosaveStatus').hidden", timeout=6000)
        pg.wait_for_timeout(700)
        then, now = pg.evaluate(HAS), pg.evaluate(PILL)
        check("the store refuses a drawing's photo, its song and its paper as the page opens: the pill says so; and once it answers they come"
              " back by themselves, the photo as see-through as it was, nothing asked for any more and the pill amber no longer",
              first == {"photo": False, "song": False, "paper": None, "asked": [True, True]} and bool(said) and said["amber"] and said["says"] == "Media missing"
              and came and then == {"photo": True, "song": True, "paper": made, "asked": [False, False]} and pg.evaluate(SEEN) == 60 and not now["amber"],
              json.dumps({"as it opened": first, "the pill": said, "then": then, "see-through": pg.evaluate(SEEN), "the pill then": now}))
        ink(pg, 60); kept(pg); quiet(pg)
        same_keys = pg.evaluate(PAD_KEYS)
        check("...and nothing was written again for it: the same keys, the copy naming them", same_keys == keys, f"{keys} -> {same_keys}")
        check("asked for again: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # A PAPER ALONE, owed: it was invisible.
        ctx, pg, errs, made, keys = owed(["pad:wrap"])
        until(pg, "() => _missed.wrap", timeout=8000)
        until(pg, PHOTO_ON, timeout=8000); until(pg, SONG_ON, timeout=8000)
        ink(pg, 60)
        until(pg, "() => durableRev === draftRev", timeout=8000)
        pg.wait_for_timeout(300)
        said, named = pg.evaluate(PILL), pg.evaluate(WRAP_NAMED, KEY)
        check("a paper alone that does not come back is said: after a save the pill is amber, not Saved, and the copy goes on naming its key",
              pg.evaluate(PAPER_IS) is None and bool(said) and said["amber"] and said["says"] == "Saved without media" and "pad:wrap:" + str(named) in keys,
              json.dumps({"paper": pg.evaluate(PAPER_IS), "the pill": said, "named": named}))
        # ...a draft opened over it is refused, and nothing is replaced.
        lines = pg.evaluate("() => strokes.length")
        pg.evaluate("""() => { const d = serializeSkribl({ draft: true }); d.title = 'Another'; delete d.takes; for (const q of d.frames[0].strokes) q.y += 90; return SkriblSavedDrafts.keep('pad', 'Another', d); }""")
        did = pg.evaluate("() => SkriblSavedDrafts.list().then(l => l[0].id)")
        n0 = pg.evaluate("() => SkriblSavedDrafts.list().then(l => l.length)")
        pg.evaluate("(id) => { history.replaceState(null, '', location.pathname + '?draft=' + id); localStorage.setItem('__refuse_next', JSON.stringify({ get: ['pad:wrap'] })); }", did)
        reopen(pg)
        until(pg, "() => { const q = document.querySelector('.sdrafts-ask'); return !!q && !q.hidden; }", timeout=8000)
        until(pg, "() => _missed.wrap", timeout=8000)
        pg.click(".sdrafts-ask .othertab-open")
        until(pg, "() => /Nothing was replaced/.test(document.querySelector('.sdrafts-ask .othertab-words').textContent)", timeout=12000)
        words = pg.evaluate("() => document.querySelector('.sdrafts-ask .othertab-words').textContent")
        check("...and a draft opened over it is not opened while its paper is owed: nothing is filed without it, nothing replaced, and the line says so",
              words == "Your wrapping paper is still loading. Nothing was replaced." and pg.evaluate("() => strokes.length") == lines and pg.evaluate("() => SkriblSavedDrafts.list().then(l => l.length)") == n0
              and pg.evaluate(WRAP_NAMED, KEY) == named, json.dumps({"says": words, "lines": [lines, pg.evaluate("() => strokes.length")], "named": pg.evaluate(WRAP_NAMED, KEY)}))
        # ...Save draft saves what is there, as it always has.
        ok = pg.evaluate("() => SkriblSavedDrafts.save().then(r => !!r)")
        check("...Save draft still saves the drawing as it stands", ok is True, str(ok))
        check("a paper owed: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # THE STORE HAS NO SUCH PAPER, and has said so: a draft opens over the drawing; nobody is stuck behind what is gone.
        ctx, pg, errs, made, keys = owed([])
        until(pg, PAPER_IS, timeout=8000)
        pg.evaluate("""() => { const d = serializeSkribl({ draft: true }); d.title = 'Another'; delete d.takes; for (const q of d.frames[0].strokes) q.y += 90; return SkriblSavedDrafts.keep('pad', 'Another', d); }""")
        did = pg.evaluate("() => SkriblSavedDrafts.list().then(l => l[0].id)")
        kept(pg); quiet(pg)
        # (The page writes again what it finds gone, which is its job: not here.)
        pg.evaluate("() => { window.__refuse({ put: ['pad:wrap'] }); return SkriblDraftStore.keys().then(ks => Promise.all(ks.filter(k => String(k).indexOf('pad:wrap') === 0).map(k => SkriblDraftStore.del(k)))); }")
        pg.evaluate("(id) => history.replaceState(null, '', location.pathname + '?draft=' + id)", did)
        reopen(pg)
        until(pg, "() => { const q = document.querySelector('.sdrafts-ask'); return !!q && !q.hidden; }", timeout=8000)
        said = until(pg, "() => _missed.wrap && _none.wrap", timeout=14000)      # (on a busy box its first answer can be late, and is asked for again)
        pg.click(".sdrafts-ask .othertab-open")
        came = until(pg, "() => (document.getElementById('skriblName') || {}).value === 'Another'", timeout=9000)
        check("a paper the store has answered that it has none of holds nobody up: a draft opens over the drawing, which goes to Drafts as it stands",
              said is True and came and pg.evaluate("() => SkriblSavedDrafts.list().then(l => l.length)") == 2,
              json.dumps({"none": said, "opened": came, "in Drafts": pg.evaluate("() => SkriblSavedDrafts.list().then(l => l.map(d => d.title))")}))
        ctx.close()

        # A PAPER ITS COPY NAMES WITH NO KEY (a copy from before the keys), refused: that is late too, never "there is none".
        ctx, pg, errs, made, keys = owed([])
        until(pg, PAPER_IS, timeout=8000); kept(pg); quiet(pg)
        # (Taken off as the page OPENS, before its own code reads the copy: the page before says it again as it goes, key and all.)
        ctx.add_init_script("""(() => { const k = sessionStorage.getItem('__nokey'); if (!k) return; sessionStorage.removeItem('__nokey');
          const d = JSON.parse(localStorage.getItem(k)); delete d.wrap.id; delete d.wrap.to; localStorage.setItem(k, JSON.stringify(d)); })()""")
        pg.evaluate("(k) => { sessionStorage.setItem('__nokey', k); localStorage.setItem('__refuse_next', JSON.stringify({ get: ['pad:wrap'] })); }", KEY)
        reopen(pg)
        until(pg, "() => _missed.wrap && !!window.askLater", timeout=8000)
        said = pg.evaluate("() => [_none.wrap, (padWrap.say() || {}).id || (padWrap.say() || {}).to]")
        pg.wait_for_timeout(3600)
        pg.evaluate("() => window.__refuse({})")
        came = until(pg, "(n) => (" + PAPER_IS + ")() === n", arg=made, timeout=14000)
        check("a paper its copy names with no key, refused as the page opens: late, not gone; asked again by itself, it is back", said == [False, None] and came,
              json.dumps({"none, and the key it names": said, "back": came}))
        ctx.close()

        # A PHOTO THE STORE GIVES BACK AND THE BROWSER CANNOT OPEN is the person's to add again: said once, and never tried at every look.
        ctx = b.new_context()
        ctx.add_init_script(GATES); ctx.add_init_script(DECODES)
        pg = open_pad(ctx)
        add_photo(pg, "hill.png", RED); ink(pg); kept(pg); quiet(pg)
        pg.evaluate("() => sessionStorage.setItem('__failDecode', '9')")
        reopen(pg)
        pg.evaluate(ASKS)
        until(pg, "() => !!pendingPhotoMeta && !_picked.photo && _none.photo === 'bad'", timeout=8000)
        n1 = pg.evaluate("() => +sessionStorage.getItem('__failDecode')")
        for _ in range(3):
            pg.evaluate("() => { document.dispatchEvent(new Event('visibilitychange')); document.dispatchEvent(new CustomEvent('skribl:opened')); _again.at = -1e12; scheduleAutosave(); }")
            pg.wait_for_timeout(1700)
        n2, asks = pg.evaluate("() => [+sessionStorage.getItem('__failDecode'), SkriblDraftStore.__asks.filter(a => a[0] === 'photo').length]")
        said = pg.evaluate(PILL)
        check("a photo the store gives back and the browser cannot open is asked of the person, once: looked at, a drawer opened and saved three times over, it is not tried again",
              n1 == 8 and n2 == 8 and asks == 0 and said["says"] == "Media missing", json.dumps({"tries left": [n1, n2], "asked of the store": asks, "the pill": said}))
        ctx.close()

        # AN OLDER TAB LOOKED AT DOES NOT MAKE ITS DRAWING THE NEWEST. Its photo has not come back; another tab has it, and draws on.
        ctx, pg, errs, made, keys = owed(["pad:photo"], wrap=False)
        until(pg, "() => _missed.photo && !!window.askLater", timeout=8000)
        pg.evaluate("() => { _again.afresh(); _again.n = 3; _again.at = performance.now(); }")
        pg.wait_for_timeout(1600); kept(pg)
        two = open_pad(ctx)
        until(two, PHOTO_ON, timeout=8000)
        two.click("#addTakePill"); two.wait_for_timeout(300)      # (a drawing brought back is a finished one: Keep drawing)
        ink(two, 60); kept(two); quiet(two)
        SLOT = "(k) => [JSON.parse(localStorage.getItem(k)).strokeGroups.length, Object.keys(localStorage).filter(x => x.indexOf(k + ':waiting:') === 0).length]"
        before = pg.evaluate(SLOT, KEY)
        pg.evaluate("() => { window.__refuse({}); document.dispatchEvent(new Event('visibilitychange')); }")
        pg.wait_for_timeout(2600)
        after = pg.evaluate(SLOT, KEY)
        check("an older tab whose photo has not come back, looked at after another tab has drawn on: the newest drawing stays the newest, and nothing is set aside",
              before == [2, 0] and after == before, json.dumps({"before": before, "after": after}))
        ctx.close()

        # BY ITSELF, NOT WITH THE PEN DOWN.
        ctx, pg, errs, made, keys = owed(["pad:photo"], wrap=False)
        until(pg, "() => _missed.photo && !!window.askLater", timeout=8000)
        pg.click("#addTakePill"); pg.wait_for_timeout(200)
        bx = pg.locator("#canvas").bounding_box()
        pg.mouse.move(bx["x"] + 60, bx["y"] + 90); pg.mouse.down(); pg.mouse.move(bx["x"] + 66, bx["y"] + 92)
        pg.evaluate("() => { window.__refuse({}); _again.at = performance.now(); _again.afresh(); askLater(); }")
        for i in range(30):
            pg.mouse.move(bx["x"] + 60 + i * 4, bx["y"] + 90 + i % 3 * 2); pg.wait_for_timeout(90)
        down = [pg.evaluate("() => drawing"), pg.evaluate(HAS)["photo"], pg.evaluate("() => performance.now() > 0 && _again.n")]
        pg.mouse.up()
        came = until(pg, "() => !!(photoBgImg && photoBgImg._fileName) && !pendingPhotoMeta", timeout=6000)
        check("the store is not asked again by itself while the pen is down: the line first, and the photo as it lifts", down == [True, False, 1] and came,
              json.dumps({"pen down, photo there, askings": down, "after it lifts": came}))
        ctx.close()

        # THE STORE THAT HAS NONE is not asked again by itself; looked at again, it is asked once more.
        ctx, pg, errs, made, keys = owed([], wrap=False)
        until(pg, PHOTO_ON, timeout=8000)
        kept(pg); quiet(pg)      # (a page asks whether its bytes are there after a save, and writes again what is not)
        pg.evaluate("() => Promise.all([SkriblDraftStore.del('pad:photo:' + _mediaId.photo), SkriblDraftStore.del('pad:music:' + _mediaId.music)])")
        pg.evaluate("() => { window.addEventListener('pagehide', (e) => e.stopImmediatePropagation(), true); }")
        reopen(pg)
        pg.evaluate(ASKS)
        until(pg, "() => _missed.photo && _missed.music", timeout=8000)
        pg.wait_for_timeout(3200)
        asks = pg.evaluate("() => SkriblDraftStore.__asks.length")
        pg.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        pg.wait_for_timeout(600)
        looked = pg.evaluate("() => SkriblDraftStore.__asks.map(a => a[0]).sort()")
        check("a store that has answered it has none is not asked again by itself, and is asked once more when the page is looked at again",
              asks == 0 and looked == ["music", "photo"], json.dumps({"asked by itself": asks, "as it is looked at": looked}))
        check("a store that has none: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # IT STAYS SILENT PAST THE THREE ASKINGS, and answers when the page is looked at again, or a drawer is opened.
        for how, act in (("looked at again", "() => document.dispatchEvent(new Event('visibilitychange'))"), ("a drawer opened", "() => document.dispatchEvent(new CustomEvent('skribl:opened'))")):
            ctx, pg, errs, made, keys = owed(KINDS)
            until(pg, "() => _missed.photo && _missed.music && _missed.wrap && !!window.askLater", timeout=8000)
            pg.evaluate("() => { _again.afresh(); _again.n = 3; _again.at = performance.now(); window.__refuse({}); }")     # (its own three askings, spent, and a save's too)
            pg.wait_for_timeout(2600)
            still = pg.evaluate(HAS)
            pg.evaluate(act)
            until(pg, "() => !!(photoBgImg && photoBgImg._fileName) && !!(audioEl && audioEl._fileName) && !pendingPhotoMeta && !pendingMusicMeta && !!(" + PAPER_IS + ")()", timeout=6000)
            then = pg.evaluate(HAS)
            check(f"its own askings spent, the store is asked again as the page is seen to ({how}): everything is back",
                  still["photo"] is False and still["paper"] is None and then == {"photo": True, "song": True, "paper": made, "asked": [False, False]}, json.dumps({"before": still, "then": then}))
            ctx.close()

        # ...or at a save.
        ctx, pg, errs, made, keys = owed(KINDS)
        until(pg, "() => _missed.photo && _missed.music && _missed.wrap && !!window.askLater", timeout=8000)
        pg.wait_for_timeout(2600)                                                  # (the page's first save, gone by)
        pg.evaluate("() => { _again.afresh(); _again.n = 3; _again.at = -1e12; window.__refuse({}); }")
        ink(pg, 60)
        until(pg, "() => !!(photoBgImg && photoBgImg._fileName) && !!(audioEl && audioEl._fileName) && !pendingPhotoMeta && !pendingMusicMeta && !!(" + PAPER_IS + ")()", timeout=6000)
        then = pg.evaluate(HAS)
        check("its own askings spent, the store is asked again as the drawing is saved: everything is back", then == {"photo": True, "song": True, "paper": made, "asked": [False, False]}, json.dumps(then))
        ctx.close()

        # ANOTHER DRAWING OPENED: what was missed was the last one's, and it has three askings of its own.
        ctx, pg, errs, made, keys = owed(KINDS, wrap=False)
        until(pg, "() => _missed.photo && _missed.music && !!window.askLater", timeout=8000)
        got = pg.evaluate("""() => { _again.n = 3; const d = serializeSkribl({ draft: true }); d.title = 'Another'; d.frames[0].photo = d.frames[0].music = null;
          loadSkribl(d); return [_missed.photo, _missed.music, _none.photo, _none.music, _again.n]; }""")
        check("another drawing opened over one that is owed its files: nothing of that is this one's, and it has askings of its own", got == [False, False, False, False, 0], str(got))
        ctx.close()

        # NEW AND ITS UNDO BEFORE THE STORE HAS ANSWERED AT ALL.
        ctx, pg, errs, made, keys = owed([], wrap=False)
        until(pg, PHOTO_ON, timeout=8000); until(pg, SONG_ON, timeout=8000); quiet(pg)
        pg.evaluate("() => localStorage.setItem('__refuse_next', JSON.stringify({ slow: { verb: 'get', keys: ['pad:photo', 'pad:music'], ms: 5000 } }))")
        reopen(pg)
        until(pg, "() => typeof padOwed === 'function'", timeout=4000)
        owes = pg.evaluate("() => { clearAllWithUndo(); return _lent.length; }")
        pg.wait_for_timeout(700)
        at = pg.evaluate("() => { const a = document.querySelector('#toast .toast-action'); if (!a) return null; a.click(); return a.textContent.trim(); }")
        until(pg, "() => !!(photoBgImg && photoBgImg._fileName) && !!(audioEl && audioEl._fileName) && !pendingPhotoMeta && !pendingMusicMeta", timeout=14000)
        then = pg.evaluate(HAS)
        check("New, and its Undo, before the store has answered at all: the photo and the song come back with the drawing",
              then == {"photo": True, "song": True, "paper": None, "asked": [False, False]} and pg.evaluate("() => strokes.length") > 0, json.dumps({"then": then, "pressed": at, "points": pg.evaluate("() => strokes.length"), "owed": owes}))
        ctx.close()

        # NEW, THEN ITS UNDO, WHILE THE STORE STILL OWES THE DRAWING ITS FILES.
        ctx, pg, errs, made, keys = owed(KINDS)
        until(pg, "() => _missed.photo && _missed.music && _missed.wrap && !!window.askLater", timeout=8000)
        pg.evaluate("() => { _again.afresh(); _again.n = 3; clearAllWithUndo(); }")
        pg.wait_for_timeout(1500)
        blank = pg.evaluate("() => strokes.length")
        pg.evaluate("() => padBytes.sweep()")                                    # its own tidying, while Undo is offered
        pg.wait_for_timeout(400)
        pg.evaluate("() => window.__refuse({})")
        at = pg.evaluate("() => { const a = document.querySelector('#toast .toast-action'); if (!a) return null; a.click(); return a.textContent.trim(); }")
        until(pg, "() => !!(photoBgImg && photoBgImg._fileName) && !!(audioEl && audioEl._fileName) && !pendingPhotoMeta && !pendingMusicMeta && !!(" + PAPER_IS + ")()", timeout=9000)
        then = pg.evaluate(HAS)
        kept(pg); quiet(pg)
        reopen(pg)
        after = shown(pg)
        check("New, and its Undo, while the store still owes the drawing its files: they come back with it, the photo as see-through as it was, and"
              " are there after a reload (their records went at New, and the page's own tidying took their bytes)",
              blank == 0 and at == "Undo" and then == {"photo": True, "song": True, "paper": made, "asked": [False, False]}
              and after["photo"] and near(after["rgb"], RED) and after["paper"] == made and after["asked for again"] == [False, False] and pg.evaluate(SEEN) == 60,
              json.dumps({"after Undo": then, "after a reload": after}))
        check("New and Undo with files owed: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

        # SAVED IS NOT SAID EARLY: a drawing opened from a file with a big song, its bytes slow to read and slow to land.
        ctx = b.new_context()
        ctx.add_init_script(GATES)
        pg = open_pad(ctx)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        add_song(pg, "song.wav", 0.6); ink(pg); kept(pg)
        doc = pg.evaluate("() => { const d = serializeSkribl({ draft: true }); d.title = 'Opened'; return d; }")
        pg.evaluate("""() => { const f = window.fetch; window.fetch = function (u) { const r = f.apply(window, arguments);
          return String(u).startsWith('data:') ? new Promise(ok => setTimeout(ok, 900)).then(() => r) : r; };
          window.__pill = []; const t = document.getElementById('autosaveStatusText'), el = document.getElementById('autosaveStatus');
          new MutationObserver(() => { const w = t.textContent.trim(); if (!el.hidden) window.__pill.push([w, mediaDraft.music]); }).observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
          window.__refuse({ slow: { verb: 'put', keys: ['pad:music'], ms: 900 } }); }""")
        pg.evaluate("(d) => loadSkribl(d)", doc)
        until(pg, "() => mediaDraft.music === 'durable' && durableRev === draftRev", timeout=12000)
        pg.wait_for_timeout(500)
        pill = pg.evaluate("() => window.__pill")
        early = [x for x in pill if x[0] == "Saved" and x[1] != "durable"]
        check("a drawing opened with a big song: the pill does not say Saved before its bytes have landed, and says it once they have",
              not early and any(x == ["Saved", "durable"] for x in pill), json.dumps({"said early": early[:3], "all": pill[:12]}))
        check("a drawing opened with a big song: no page errors", not errs, "; ".join(errs[:2]))
        ctx.close()

    b.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
