#!/usr/bin/env python3
"""A DEPLOY, REHEARSED: the version before this one running, somebody signed in
with pages open, this tree started in its place on the same address and
database, then the version before put back (first for Dec 21, Blooby at the top
of blooby.app: the owner, "Double check everything, then a more macro check").

A suite asks whether this tree is right. It cannot ask what happens to a person
who is IN THE MIDDLE of something as it goes live, whose browser holds the last
version's pages, its service workers and its cookies, nor whether the last
version can be put back over what this one did. This does, through gunicorn and
both migration chains as Render runs them, in a real browser:

  1. BEFORE (a git ref, origin/main unless told): the first person joins with a
     passkey, writes, turns nudges on (a stand-in push service), opens the Pad
     as the Home Screen app does; and leaves pages open: a post half made in
     Make with a drawing from the real Pad, a post's page, Home, Settings.
  2. THIS TREE in its place: what those pages do still works (post it, load
     more, like, a comment with a drawing over a megabyte, a link, sign out);
     the Home Screen's address, the nudges, both service workers, a nudge from
     before; the app's own no-signal page (Dec 24: asked for, shown with no
     signal, Try again); the passkey signs in again; with `locked`, a
     stranger meets the splash everywhere.
  3. PUT BACK: the version before opens again at every address, in the same
     browser, never round and round, with what was made meanwhile; the app's
     pages too, through the no-signal worker this tree left on the device.
  4. THIS TREE again, and nothing wrong in its log.

AND WHAT THE PAD KEEPS IN THE BROWSER (Dec 24, for the developer audit's fifth,
each drawing's own bytes; Dec 25, a paper, and the old page left open): on the
version before, a drawing begun on the Pad's own page over a photo, with a
song, wrapped in a new paper, its page LEFT OPEN. Under this tree another tab
opens the Pad (the same drawing, whole), draws on and tidies; then the page
of the version before, still open, draws on: its drawing comes back with its
photo, its song and its paper. Another photo is picked and another paper made.
Put back, the drawing is whole and the photo picked under this tree is there,
or, where the version before keeps no key for each file (any before #1534), is
asked for again by name, never dropped without a word; and under this tree
again it is there, with the song, wrapped in the paper made under this tree.
WHICH VERSION IS BEFORE DECIDES WHAT IS ASKED: main has the keys since Dec 25,
so the way from before them is rehearsed with `--before 7bd9dff`.

AND WHAT FLIP KEEPS, THE SAME (Dec 26, its files given keys of their own): a flip over a photo, with a song, wrapped, its
page left open; this tree's Flip beside it; the old page draws on; another photo and another paper; put back, a line drawn
there; and under this tree again, every line over the photo, the song and the paper last given it. Its keys are on main
from that change on: the way from before them is `--before 60d45d1`.

AND HOW IT WORKS WITH NO SIGNAL (Dec 26, its pages a file of their own): a phone
with the Pad and Flip on its Home Screen since the version before, one page of
the Pad left open on it. Under this tree How it works opens whole on that page;
the Pad is opened once, and then the signal goes (the server stopped: a worker's
own requests do not hear a browser told it is offline): the Pad and its How it
works open whole, and so does Flip's, which nobody has opened since. Put back,
and under this tree again, whole each time.

AND THE PAD'S FILES BROUGHT AHEAD OF IT (Dec 26): another phone with the Pad on
its Home Screen since the version before. The app is opened on this tree, and
its files come while the splash plays; the signal goes before the Pad is opened
again, and the Pad it kept from the version before still opens whole. ASKED
ONLY WHERE THE TWO VERSIONS' PADS DIFFER: --before a commit whose Pad does.

AND THE WORDS ON THE BACK OF A PAPER (Dec 27, a post that takes them): on the version before, a poem written behind a
drawing on the Pad's own page and on Flip's, each page LEFT OPEN on it. Under this tree those pages write on; another tab
opens each, its words there, and posts it: the Pad's for its maker alone, Flip's for everybody. Put back, the posts open
as posts do there, and what the browser keeps opens; and under this tree again both posts have their words, for whom they
were, as they were typed. (Asked of each editor of the version before that has the paper's two sides: the Pad since Dec 27.)

    python3 harness/tools/rehearse.py [locked] [--before origin/main]

About four minutes. Not a suite: run it for a change to where things live, or
to what a browser keeps (an address, a cookie's path, a service worker, the
manifest, a draft's keys in its store), and before a deploy worth being careful about. The addresses it asks
the version before for are the ones from before Dec 21 (/social/...), which this
one still answers. Not here: a real phone, a real push service, PostgreSQL.
"""
import argparse
import base64
import json
import os
import re
import secrets
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
ap.add_argument("mode", nargs="?", choices=["open", "locked"], default="open")
ap.add_argument("--before", default="origin/main", help="the version to start from (a git ref)")
ARGS = ap.parse_args()
LOCKED = ARGS.mode == "locked"
# Fixed, and below the range a browser takes its own ports from, so a port given back is there to take again.
PORT = 5611 if LOCKED else 5610
BASE, RENDER = f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"
TMP = Path(tempfile.mkdtemp(prefix="rehearse-"))
DB = TMP / "site.db"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY=secrets.token_hex(24), SKRIBL_CSRF_PROTECT="1",
           SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000",
           SKRIBL_RATE_MAX_ATTEMPTS="100000", SKRIBL_ALLOW_SQLITE="1", SKRIBL_SOCIAL_HOME_HOSTS="localhost",
           SKRIBL_SOCIAL_MOVED_HOSTS="127.0.0.1", SKRIBL_SOCIAL_HOSTS="localhost,127.0.0.1", WEB_CONCURRENCY="1",
           PATH=os.path.dirname(sys.executable) + os.pathsep + os.environ["PATH"])
ENV.pop("BLOOBY_LOCK", None)
if not LOCKED:
    ENV["BLOOBY_LOCK"] = "0"
results, server, page_errors = [], [None], []


def check(name, ok, detail=""):
    results.append((bool(ok), name))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  — {str(detail)[:400]}" if detail != "" else ""), flush=True)


def stop():
    if server[0] is None:
        return
    server[0].terminate()
    try:
        server[0].wait(20)
    except subprocess.TimeoutExpired:
        pass
    try:                                       # its workers too: one still warming its files holds the port
        os.killpg(server[0].pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    server[0].wait(5)
    server[0] = None


def serve(tree, **extra):
    """TREE as Render starts it, over the one database; its log's path."""
    stop()
    env = dict(ENV, **extra)
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=tree, env=env, check=True, capture_output=True)
    log = TMP / f"{'before' if tree == BEFORE else 'this'}-{int(time.time())}.log"
    server[0] = subprocess.Popen([sys.executable, "-m", "gunicorn", "app:app", "-b", f"127.0.0.1:{PORT}"], cwd=tree, env=env,
                                 stdout=open(log, "w"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(240):
        try:
            with urllib.request.urlopen(BASE + "/healthz", timeout=2) as r:
                if r.status == 200:
                    return log
        except OSError:
            time.sleep(0.25)
    raise SystemExit("no server:\n" + log.read_text()[-1200:])


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


_plain = urllib.request.build_opener(_NoRedirect(), urllib.request.ProxyHandler({}))


def ask(url, cookie=None):
    req = urllib.request.Request(url, headers={"Accept": "text/html", **({"Cookie": cookie} if cookie else {})})
    try:
        with _plain.open(req, timeout=30) as r:
            return r.status, r.headers.get("Location"), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location"), e.read().decode("utf-8", "replace")


def follow(url, cookie=None):
    """(status, the addresses on the way, the page), or that it never ends."""
    way = [url]
    for _ in range(8):
        status, to, text = ask(way[-1], cookie)
        if status not in (301, 302, 303, 307, 308):
            return status, way, text
        way.append(urllib.parse.urljoin(way[-1], to))
    return "ROUND AND ROUND", way, ""


def db(sql):
    con = sqlite3.connect(DB, timeout=10)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


# A browser's push service, stood in for (Chromium here reaches none): kept in the page's storage as a browser keeps one.
KEYS = [b64(ec.generate_private_key(ec.SECP256R1()).public_key().public_bytes(
    serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)), b64(secrets.token_bytes(16))]
PUSH = """(() => { const KEPT = 'rehearse.push'; if (!window.PushManager) return;
  const it = () => ({ endpoint: 'https://web.push.apple.com/rehearsal', expirationTime: null, options: {},
    toJSON() { return { endpoint: this.endpoint, keys: { p256dh: %s, auth: %s } }; }, unsubscribe() { return Promise.resolve(true); } });
  PushManager.prototype.subscribe = function () { try { localStorage.setItem(KEPT, '1'); } catch (e) {} return Promise.resolve(it()); };
  PushManager.prototype.getSubscription = function () { let k = null; try { k = localStorage.getItem(KEPT); } catch (e) {}
    return Promise.resolve(k ? it() : null); }; })();""" % tuple(json.dumps(k) for k in KEYS)
APP = "Object.defineProperty(navigator, 'standalone', { get: () => true });"
WRITE = """async (words) => { const tok = document.querySelector('meta[name="social-csrf"]').content;
  const r = await fetch('/social/posts', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tok }, body: JSON.stringify({ words }) });
  return ((await r.json().catch(() => ({}))).post) || null; }"""
BIG = """async (id) => { const tok = document.querySelector('meta[name="social-csrf"]').content;
  const pts = Array.from({ length: 14000 }, (_, i) => ({ x: 300 + (i % 400) + 0.123456, y: 300 + Math.sin(i / 30) * 60,
    color: '#7c5cff', size: 8.123456, t: i * 8, start: i % 700 === 0 }));
  const body = JSON.stringify({ words: 'With a big drawing', payload: { version: 2, schemaVersion: 2, playbackMode: 'replay',
    canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: pts, strokeGroups: Array(20).fill(700) }] } });
  const r = await fetch('/social/p/' + id + '/comments', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tok }, body });
  return [r.status, body.length]; }"""
WORKERS = """async () => (await navigator.serviceWorker.getRegistrations()).map(r => new URL(r.scope).pathname).sort()"""

# The Pad's own draft, a drawing over a photo with a song: what the page shows of it, read off the page, in words both
# versions have (the photo's own colour, the song's own length).
PAD_HAS = """() => new Promise((done) => {
  const out = { lines: typeof strokes !== 'undefined' ? strokes.length : null,
                photo: !!(typeof photoBgImg !== 'undefined' && photoBgImg && photoBgImg._fileName && photoBgImg.getAttribute('src')),
                song: (typeof audioEl !== 'undefined' && audioEl && audioEl._fileName && Number.isFinite(audioDuration)) ? Math.round(audioDuration * 10) / 10 : null,
                asked: [typeof pendingPhotoMeta !== 'undefined' && !!pendingPhotoMeta, typeof pendingMusicMeta !== 'undefined' && !!pendingMusicMeta], rgb: null,
                // the paper it is wrapped in: its picture's own length says which (both versions keep one this way)
                paper: (() => { try { const k = window.SkriblWrapPaper && SkriblWrapPaper.keep(); return (k && k.fresh && k.fresh.picture) ? k.fresh.picture.length : null; } catch (e) { return null; } })() };
  if (!out.photo) return done(out);
  const im = new Image(); im.onerror = () => done(out);
  im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d'); x.drawImage(im, 0, 0, 2, 2);
    out.rgb = [...x.getImageData(0, 0, 1, 1).data].slice(0, 3); done(out); };
  im.src = photoBgImg.getAttribute('src'); })"""


def one_colour_png(rgb=(220, 40, 40), w=48, h=36):
    import struct, zlib
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)  # noqa: E731
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def short_wav(seconds=0.6, rate=8000):
    import math, struct
    body = b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(int(seconds * rate)))
    return (b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(body)) + body)


# A new paper, made as the Post sheet's New makes one; `n` squares cut from it, so that two papers' pictures differ in
# length. Both versions have these calls.
NEW_PAPER = """([rgb, n]) => { const c = document.createElement('canvas'); c.width = 96; c.height = 72; const g = c.getContext('2d');
  g.fillStyle = 'rgb(' + rgb.join(',') + ')'; g.fillRect(0, 0, 96, 72); for (let i = 0; i < n; i++) g.clearRect(i * 9, i * 5, 4 + i, 4);
  const pic = c.toDataURL('image/png');
  return Promise.resolve(SkriblWrapPaper.fresh({ picture: pic, drawing: { version: 2, frames: [{ strokes: [] }] } }))
    .then(() => { typeof scheduleAutosave === 'function' ? scheduleAutosave() : scheduleSave(); return pic.length; }); }"""
# What the browser keeps for the Pad: the copy's own words for each file, and the store's keys.
PAD_KEEPS = """() => { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null') || {};
  return window.SkriblDraftStore.keys().then((ks) => ({ photo: d.photoMeta ? [d.photoMeta.name, d.photoMeta.id || null] : null,
    music: d.musicMeta ? [d.musicMeta.name, d.musicMeta.id || null] : null, wrap: d.wrap ? [!!(d.wrap.paper && d.wrap.paper.left), d.wrap.id || null] : null,
    keys: ks.filter((k) => typeof k === 'string' && k.indexOf('pad:') === 0).sort() })); }"""


# Flip's own flip, the same questions: in words both versions have.
FLIP_HAS = """() => new Promise((done) => {
  const out = { lines: frames.reduce((n, f) => n + (f.strokeGroups || []).length, 0), photo: !!bgImage,
                song: musicData && currentAudioBuffer ? Math.round(currentAudioBuffer.duration * 10) / 10 : null,
                asked: [!!(pendingPhotoMeta && !bgImage), !!(pendingMusicMeta && !musicData)], rgb: null,
                paper: (() => { try { const k = window.SkriblWrapPaper && SkriblWrapPaper.keep(); return (k && k.fresh && k.fresh.picture) ? k.fresh.picture.length : null; } catch (e) { return null; } })() };
  if (!bgImage) return done(out);
  const im = new Image(); im.onerror = () => done(out);
  im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 2; const x = c.getContext('2d'); x.drawImage(im, 0, 0, 2, 2);
    out.rgb = [...x.getImageData(0, 0, 1, 1).data].slice(0, 3); done(out); };
  im.src = bgImage; })"""
FLIP_KEEPS = """() => { const d = JSON.parse(localStorage.getItem('skribl_flip_autosave_v1') || 'null') || {};
  return window.SkriblDraftStore.keys().then((ks) => ({ photo: d.photo ? [d.photo.name, d.photo.id || null] : null,
    music: d.musicMeta ? [d.musicMeta.name, d.musicMeta.id || null] : null, wrap: d.wrap ? [!!(d.wrap.paper && d.wrap.paper.left), d.wrap.id || null] : null,
    keys: ks.filter((k) => typeof k === 'string' && k.indexOf('flip:') === 0).sort() })); }"""
FLIP_KEPT = "() => !_flipDirty && _mediaSpillState === 'durable'"


# How it works, opened as the menu opens it, and what is there to read: every entry, Ask's home, the little book, an
# answer to "loop". In words both versions have.
HOW = """async () => { const nap = (ms) => new Promise((r) => setTimeout(r, ms)), d = document.getElementById('helpDrawer');
  if (window.SkriblHints) SkriblHints.hide(); openHelpDrawer();
  for (let i = 0; i < 80 && (d.hidden || !d.classList.contains('open')); i++) await nap(100);
  await nap(400); const f = document.getElementById('helpSearch'), l = document.getElementById('helpLook'), a = document.getElementById('askBest');
  if (f) { f.value = 'loop'; f.dispatchEvent(new Event('input', { bubbles: true })); await nap(300); }
  const out = { open: !d.hidden, entries: d.querySelectorAll('.help-tip').length, asks: document.querySelectorAll('#askOften > *').length,
    book: !!document.getElementById('bookRoot'), answers: !!l && !l.hidden && !!a && !a.hidden };
  closeHelpDrawer(); await nap(400); return out; }"""


def whole(got):
    return bool(got) and got["open"] and got["entries"] >= 60 and got["asks"] >= 3 and got["book"] and got["answers"]


def how(pg, path=None):
    """The editor opened at `path` (or the page as it stands), and what its How it works holds; what stopped it, if anything did."""
    try:
        if path:
            pg.goto(BASE + path, wait_until="load", timeout=30000)
            boot = "flip" if path == "/flip" else "pad"
            pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{boot}", timeout=20000)
        return pg.evaluate(HOW)
    except Exception as exc:        # noqa: BLE001 -- the row says so
        return {"open": False, "why": str(exc).splitlines()[0][:120]}


def line(pg, x, y, n=12, canvas="#canvas"):
    box = pg.locator(canvas).bounding_box()
    pg.mouse.move(box["x"] + x, box["y"] + y)
    pg.mouse.down()
    for k in range(n):
        pg.mouse.move(box["x"] + x + k * 7, box["y"] + y + (k % 4) * 5)
    pg.mouse.up()


def waited(pg, question, timeout=20000):
    """Yes or no, never a stop: the row says what is there."""
    try:
        pg.wait_for_function(question, timeout=timeout)
        return True
    except Exception:        # noqa: BLE001
        return False


def pad_again(pg):
    """The Pad's page loaded again, and what it shows once what it keeps has come back (or been asked for)."""
    pg.goto(BASE + "/skribl-pad")
    pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad", timeout=30000)
    try:
        pg.wait_for_function("() => (typeof photoBgImg !== 'undefined' && photoBgImg && photoBgImg._fileName && photoBgImg.getAttribute('src')) || (typeof pendingPhotoMeta !== 'undefined' && !!pendingPhotoMeta && !_restoring.photo)",
                             timeout=15000)
        pg.wait_for_function("() => (typeof audioEl !== 'undefined' && audioEl && audioEl._fileName && Number.isFinite(audioDuration) && audioDuration > 0) || (typeof pendingMusicMeta !== 'undefined' && !!pendingMusicMeta && !_restoring.music)",
                             timeout=15000)
    except Exception:        # noqa: BLE001 -- the row says what is there
        pass
    # ...and its paper, if the copy says it is wrapped in one whose picture was left out of it: back, or not coming.
    waited(pg, """() => { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null'), k = window.SkriblWrapPaper && SkriblWrapPaper.keep();
      return !(d && d.wrap && d.wrap.paper && d.wrap.paper.left) || !!(k && k.fresh && k.fresh.picture); }""", 12000)
    pg.wait_for_timeout(600)
    return pg.evaluate(PAD_HAS)


def flip_again(pg):
    """Flip's page loaded again, and what it shows once what it keeps has come back (or been asked for)."""
    pg.goto(BASE + "/flip")
    pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip", timeout=30000)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    waited(pg, "() => !_mediaFetchPending && (!!bgImage || !!pendingPhotoMeta) && ((!!musicData && !!currentAudioBuffer) || !!pendingMusicMeta)", 15000)
    waited(pg, """() => { const d = JSON.parse(localStorage.getItem('skribl_flip_autosave_v1') || 'null'), k = window.SkriblWrapPaper && SkriblWrapPaper.keep();
      return !(d && d.wrap && d.wrap.paper && d.wrap.paper.left) || !!(k && k.fresh && k.fresh.picture); }""", 8000)
    pg.wait_for_timeout(600)
    return pg.evaluate(FLIP_HAS)


def join(pg):
    """The first person, with a passkey, on the version before."""
    cdp = pg.context.new_cdp_session(pg)
    cdp.send("WebAuthn.enable")
    cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
        "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
        "isUserVerified": True, "automaticPresenceSimulation": True}})
    pg.goto(BASE + "/social/join#" + FIRST)
    pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }",
                         timeout=15000)
    pg.fill("#joinName", "The Owner")
    pg.fill("#joinHandle", "owner")
    pg.check("#joinAge")
    with pg.expect_navigation(timeout=20000):
        pg.click("form[data-passkey] button[type=submit]")


def draw_in_make(pg):
    """A line drawn in the real Pad over Make, handed back to the post."""
    pg.locator("[data-make]:visible").first.click()
    pg.wait_for_timeout(700)
    pg.click("#composeSheet [data-compose-open=pad]")
    fr = None
    for _ in range(60):
        fr = next((f for f in pg.frames if "skribl-pad" in (f.url or "") and "compose=1" in f.url), None)
        if fr:
            try:
                fr.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=1000)
                break
            except Exception:        # noqa: BLE001 -- not yet
                pass
        pg.wait_for_timeout(200)
    fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen'); }")
    box = fr.locator("#canvas").bounding_box()
    pg.mouse.move(box["x"] + 120, box["y"] + 150)
    pg.mouse.down()
    for i in range(40):
        pg.mouse.move(box["x"] + 120 + i * 5, box["y"] + 150 + (i % 9) * 9)
    pg.mouse.up()
    pg.wait_for_timeout(500)
    if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        fr.click("#recordBtn")
        pg.wait_for_timeout(400)
    fr.click("#postBtn")
    pg.wait_for_timeout(700)
    fr.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]'); if (b && !b.classList.contains('on')) b.click(); }")
    fr.click("#postSubmitBtn")
    pg.wait_for_timeout(1500)
    pg.fill("#composeSheet [data-compose-words]", "Drawn before the change, posted after it")


# The words on the back of a paper: what the browser keeps of them, in words both versions have.
def back_kept(pg, slot):
    return pg.evaluate("(k) => { const d = JSON.parse(localStorage.getItem(k) || 'null'); return d && d.bloob ? d.bloob.text : null; }", slot)


def back_write(pg, text, slot, first=False):
    """Typed on the back of the paper, and kept."""
    pg.bring_to_front()
    if first:
        pg.click('#sidePill [data-side="bloob"], #modeTab [data-side="bloob"]')      # (the pill in the bar; two tabs on the paper before it)
    pg.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()", timeout=20000)
    pg.evaluate("() => { SkriblSides.words.start(); const f = SkriblSides.words.field; f.setSelectionRange(f.value.length, f.value.length); }")
    pg.keyboard.insert_text(text)
    for _ in range(60):
        if (back_kept(pg, slot) or "").endswith(text):
            return True
        pg.wait_for_timeout(200)
    return False


def back_open(ctx, path, boot):
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: page_errors.append(f"{path}: {e}"))
    pg.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}")
    pg.goto(BASE + path)
    pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{boot}", timeout=30000)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    return pg


def back_post(ctx, path, boot, slot, who):
    """The piece another tab finds there, with its words, posted as art from its sheet: what it found, what the sheet asked, what the site answered."""
    pg = back_open(ctx, path, boot)
    # (Its answer, written down before the page goes to its post: an answer is gone with its page.)
    pg.evaluate("""() => { const f = window.fetch; window.fetch = async function (u, o) { const r = await f.apply(this, arguments);
      if (/\\/posts$/.test(String((u && u.url) || u)) && o && o.method === 'POST') sessionStorage.setItem('answered', await r.clone().text()); return r; }; }""")
    found = back_kept(pg, slot)
    pg.evaluate("() => document.getElementById('postBtn').click()")
    pg.wait_for_selector("#postOverlay.open")
    pg.wait_for_timeout(900)
    asks = pg.evaluate("() => { const r = document.getElementById('postItsBloob'); return !!r && !r.hidden; }")
    if who == "me":
        pg.click('#postItsBloobSeg [data-who="me"]')
    pg.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=art]'); if (b && !b.classList.contains('on')) b.click(); }")
    pg.fill("#postTitleInput", "Rehearsed " + boot)
    pg.click("#postSubmitBtn")
    pg.wait_for_url("**/p/*", timeout=20000)
    said = pg.evaluate("() => JSON.parse(sessionStorage.getItem('answered') || '{}')")
    pg.close()
    return found, asks, said


def back_read(pid, who_is):
    """What a post's words are for whoever is asking: (whether its page says there are some, by its maker's name or by the two tabs there were before
    it, and the words' own answer)."""
    sid = db(f"select skribl_id from social_posts where public_id = '{pid}'")[0][0]
    page = ask(BASE + "/p/" + pid, who_is)
    w = ask(f"{BASE}/s/{sid}/bloob.json", who_is)
    return page[0], len(re.findall("data-skribl-(?:two|name)=", page[2])), (json.loads(w[2]).get("text") if w[0] == 200 else w[0])


def cookies(ctx):
    return "; ".join(f"{c['name']}={c['value']}" for c in ctx.cookies(BASE))


def rehearse(p):
    print(f"\nBEFORE — {ARGS.before}")
    serve(BEFORE, BLOOBY_LOCK="0")
    b = p.chromium.launch(channel="chromium")       # its own headless: the shell grants no notifications
    ctx = b.new_context(viewport={"width": 1280, "height": 860})
    ctx.grant_permissions(["notifications"], origin=BASE)
    ctx.add_init_script(PUSH)
    pg = ctx.new_page()
    join(pg)
    pg.goto(BASE + "/social/")
    ids = [pg.evaluate(WRITE, f"Word number {i}") for i in range(34)]
    if LOCKED:
        serve(BEFORE)
    pg.goto(BASE + "/social/activity")
    pg.wait_for_timeout(900)
    pg.click("[data-push-on]")
    pg.wait_for_function("() => document.querySelector('[data-push-ask]').hidden", timeout=10000)
    app = ctx.new_page()
    app.add_init_script(APP)
    for _ in range(2):
        app.goto(BASE + "/skribl-pad")
        app.wait_for_timeout(1200)
    print("  posts:", len([i for i in ids if i]), " service workers behind:", app.evaluate(WORKERS))
    making = ctx.new_page()
    making.goto(BASE + "/social/?show=everyone")
    making.wait_for_timeout(700)
    draw_in_make(making)              # before the others open: a page behind another draws no frames, and stands still
    post, home, settings = (ctx.new_page() for _ in range(3))
    post.goto(BASE + f"/social/p/{ids[3]}")
    home.goto(BASE + "/social/?show=everyone")
    settings.goto(BASE + "/social/you")
    settings.wait_for_timeout(700)
    # ...and a drawing begun on the Pad's own page, over a photo, with a song: kept in this browser alone.
    drawn = ctx.new_page()
    drawn.goto(BASE + "/skribl-pad")
    drawn.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad", timeout=30000)
    drawn.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    box = drawn.locator("#canvas").bounding_box()
    drawn.mouse.move(box["x"] + 120, box["y"] + 140)
    drawn.mouse.down()
    for k in range(14):
        drawn.mouse.move(box["x"] + 120 + k * 7, box["y"] + 140 + (k % 5) * 6)
    drawn.mouse.up()
    drawn.set_input_files("#photoInput", {"name": "image.png", "mimeType": "image/png", "buffer": one_colour_png()})
    drawn.set_input_files("#musicInput", {"name": "song.wav", "mimeType": "audio/wav", "buffer": short_wav()})
    drawn.wait_for_function("() => photoBgImg && photoBgImg._fileName && audioEl && audioEl._fileName && Number.isFinite(audioDuration) && audioDuration > 0", timeout=20000)
    drawn.wait_for_function("() => draftIsDurable() && mediaDraft.photo === 'durable' && mediaDraft.music === 'durable'", timeout=30000)
    # ...wrapped in a new paper, whose picture the version before keeps beside the photo
    drawn.evaluate(NEW_PAPER, [[200, 60, 60], 3])
    papered = waited(drawn, """() => { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null');
      return !!(d && d.wrap && d.wrap.paper && d.wrap.paper.left) && draftIsDurable(); }""")
    for _ in range(40):
        if drawn.evaluate("() => SkriblDraftStore.keys().then((ks) => ks.some((k) => String(k).indexOf('pad:wrap') === 0))"):
            break
        drawn.wait_for_timeout(250)
    pad_before = drawn.evaluate(PAD_HAS)
    drawn.evaluate("() => { window.__fromBefore = true; }")      # (gone with the page, if anything loads it again)
    print("  the Pad's own draft:", pad_before, "its paper kept:", papered)
    # ...and a flip the same, on Flip's own page, left open too.
    flipped = ctx.new_page()
    flipped.goto(BASE + "/flip")
    flipped.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.flip", timeout=30000)
    flipped.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    line(flipped, 120, 140, canvas="#pad")
    flipped.set_input_files("#imageInput", {"name": "image.png", "mimeType": "image/png", "buffer": one_colour_png((40, 140, 90))})
    flipped.set_input_files("#musicInput", {"name": "song.wav", "mimeType": "audio/wav", "buffer": short_wav(0.8)})
    flipped.wait_for_function("() => !!bgImage && !!musicData && !!currentAudioBuffer", timeout=20000)
    flipped.evaluate(NEW_PAPER, [[200, 60, 60], 4])
    waited(flipped, """() => { const d = JSON.parse(localStorage.getItem('skribl_flip_autosave_v1') || 'null');
      return !!(d && d.photo && d.musicMeta && d.wrap && d.wrap.paper && d.wrap.paper.left) && !_flipDirty && _mediaSpillState === 'durable'; }""", 30000)
    flip_before = flipped.evaluate(FLIP_HAS)
    flipped.evaluate("() => { window.__fromBefore = true; }")
    print("  Flip's own:", flip_before, "kept as:", flipped.evaluate(FLIP_KEEPS))
    # ...and a phone with both editors on its Home Screen, one page of the Pad left open on it.
    phone = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True)
    phone.add_cookies(ctx.cookies(BASE))
    phone.add_init_script(APP)
    left_open, hand = phone.new_page(), phone.new_page()
    for path in ("/skribl-pad", "/flip", "/skribl-pad", "/flip"):       # the second time through its worker, which keeps them
        hand.goto(BASE + path, wait_until="load")
        hand.wait_for_timeout(1300)
        waited(hand, "() => window.SkriblHelpReady === true", 15000)
        hand.wait_for_timeout(400)
    left_open.goto(BASE + "/skribl-pad", wait_until="load")
    waited(left_open, "() => window.SkriblHelpReady === true", 15000)
    how_before = how(hand, "/skribl-pad")
    print("  How it works on the phone:", how_before)
    # ...and another phone with the Pad on its Home Screen, which will not open it again before the signal goes.
    phone2 = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True)
    phone2.add_cookies(ctx.cookies(BASE))
    phone2.add_init_script(APP)
    ahead = phone2.new_page()
    for _ in range(2):
        ahead.goto(BASE + "/skribl-pad", wait_until="load")
        ahead.wait_for_timeout(1300)
        waited(ahead, "() => window.SkriblHelpReady === true", 15000)
        ahead.wait_for_timeout(400)
    before2 = ahead.evaluate("async () => (await (await caches.open('skribl-files-v1')).keys()).map(k => { const u = new URL(k.url); return u.pathname + u.search; })")
    for q in (making, post, home, settings, drawn, flipped, left_open, hand, ahead):
        q.on("pageerror", lambda e: page_errors.append(str(e)))

    # ...and a poem behind a drawing, on each editor's own page, in a browser of its own, both pages left open on it.
    backs = {}
    if any(BACKS.values()):
        bctx = b.new_context(viewport={"width": 1280, "height": 860})
        bctx.add_cookies(ctx.cookies(BASE))
        for name, path, boot, slot, canvas in (("the Pad", "/skribl-pad", "pad", "skribl_autosave_v1", "#canvas"), ("Flip", "/flip", "flip", "skribl_flip_autosave_v1", "#pad")):
            if not BACKS[boot]:
                continue
            q = back_open(bctx, path, boot)
            line(q, 160, 180, canvas=canvas)
            if boot == "pad":
                q.click("#recordBtn")
                q.wait_for_timeout(300)
            wrote = back_write(q, "Moss asleep on the stone,", slot, first=True)
            backs[name] = dict(page=q, path=path, boot=boot, slot=slot, wrote=wrote)
        print("  words behind a drawing:", {n: (v["wrote"], back_kept(v["page"], v["slot"])) for n, v in backs.items()})

    print("\nTHIS TREE, in its place")
    serve(ROOT)
    for name, v in backs.items():
        v["on"] = back_write(v["page"], "\nand nobody told him", v["slot"])
        v["whose"] = "me" if v["boot"] == "pad" else "all"
        v["found"], v["asks"], v["said"] = back_post(bctx, v["path"], v["boot"], v["slot"], v["whose"])
        v["text"] = "Moss asleep on the stone,\nand nobody told him"
        pid = re.split("[?#]", (v["said"].get("go") or "").split("/p/")[-1])[0]      # ("#sign": a first one with words asks for a signature, since Dec 29)
        v["pid"] = pid
        v["mine"], v["theirs"] = back_read(pid, cookies(bctx)), back_read(pid, None)
        want = (200, 1, v["text"])
        check(f"words written behind a drawing on {name} of the version before: that page writes on, another tab opens on them, and they go"
              f" in its post {'for its maker alone' if v['whose'] == 'me' else 'for everybody'}",
              v["wrote"] and v["on"] and v["found"] == v["text"] and v["asks"] and v["said"].get("bloob") == v["whose"] and v["mine"] == want
              # (a stranger, where Blooby is locked, has none of it from either: the splash, and nothing said of whether there is such a drawing)
              and (v["theirs"][1:] == (0, 403) if LOCKED else v["theirs"] == (want if v["whose"] == "all" else (200, 0, 404))), f"{ {k: v[k] for k in ('wrote', 'on', 'found', 'asks', 'said', 'mine', 'theirs')} }")
    left_open.bring_to_front()
    how_left = how(left_open)
    hand.bring_to_front()
    how_now = how(hand, "/skribl-pad")
    waited(hand, "() => window.SkriblHelpReady === true", 15000)
    hand.wait_for_timeout(900)            # a copy is stored after the page and each file are handed over
    check("How it works opens whole on the phone's page left open since before, and on the Pad opened since",
          whole(how_before) and whole(how_left) and whole(how_now), f"before {how_before}; left open {how_left}; now {how_now}")
    # THE PAD'S FILES, BROUGHT AHEAD OF IT (Dec 26, social/static/compose.js bringPad): the other phone opens the app on this
    # tree, its splash plays, and this tree's files come to where the Pad's worker looks, the Pad not opened.
    app2 = phone2.new_page()
    app2.on("pageerror", lambda e: page_errors.append(str(e)))
    app2.goto(BASE + "/", wait_until="load")
    waited(app2, "() => !!localStorage.getItem('blooby.pad')", 30000)
    want = (app2.evaluate("() => localStorage.getItem('blooby.pad')") or "").split("\n")
    has = app2.evaluate("async () => (await (await caches.open('skribl-files-v1')).keys()).map(k => { const u = new URL(k.url); return u.pathname + u.search; })")
    kept_names = app2.evaluate("async () => { const c = await caches.open('skribl-pages-v1'), r = await c.match('/skribl-pad'); return r ? ((await r.text()).match(/\\/static\\/skribl\\/[^\"']+\\?v=[0-9a-f]+/g) || []) : []; }")
    fresh, names2 = [u for u in want if u not in kept_names], [u for u in kept_names if u in before2]
    check("the app opened on this tree by a phone whose Pad is the version before's: every file of this tree's Pad is where the"
          " Pad's worker looks, and nothing the kept page names has gone",
          len(want) > 40 and set(want) <= set(has) and len(names2) > 40 and set(names2) <= set(has),
          f"{len(want)} asked for, {len(fresh)} of them new since the version before; the kept page names {len(names2)}; missing {sorted(set(want) - set(has))[:3]}")
    stop()                                # NO SIGNAL
    how_none, how_flip = how(hand, "/skribl-pad"), how(hand, "/flip")
    how_ahead = how(ahead, "/skribl-pad")
    check("...and the signal gone before that phone opened the Pad again: the Pad it kept from the version before opens whole",
          whole(how_ahead), how_ahead)
    check("...and with no signal: the Pad opens and its How it works is whole, every page of it; and so is Flip's, not opened"
          " since before this tree", whole(how_none) and whole(how_flip), f"the Pad {how_none}; Flip {how_flip}")
    serve(ROOT)
    making.bring_to_front()
    making.click("[data-compose-post]")
    try:
        making.wait_for_url(re.compile(r"/p/[\w-]+"), timeout=15000)
    except Exception:        # noqa: BLE001 -- the row says where it is
        pass
    making.wait_for_timeout(600)
    words, drawing = db("select words, skribl_id from social_posts order by id desc limit 1")[0]
    check("a post drawn and written on a page open since before goes, its drawing with it, and opens",
          "/p/" in making.url and words.startswith("Drawn before") and drawing, making.url)
    cards = "() => document.querySelectorAll('[data-feed] .post-card').length"
    home.bring_to_front()
    n0 = home.evaluate(cards)
    home.evaluate("() => { const b = [...document.querySelectorAll('button, a')].find(e => /^Load more/.test(e.textContent.trim()) && e.getClientRects().length);"
                  " if (b) b.click(); else scrollTo(0, 1e6); }")
    home.wait_for_timeout(2500)
    check("Home left open brings its next page", home.evaluate(cards) > n0, f"{n0} -> {home.evaluate(cards)}")
    home.evaluate("() => document.querySelector('[data-like]').click()")
    home.wait_for_timeout(1200)
    check("...and a like tapped there is kept", db("select count(*) from social_likes")[0][0] >= 1)
    sent = post.evaluate(BIG, ids[3])
    check("a comment with a drawing over a megabyte, from a post's page left open, arrives whole",
          sent[0] == 200 and sent[1] > 1e6 and db("select count(*) from social_comments where words = 'With a big drawing'")[0][0] == 1, sent)
    post.evaluate("() => document.querySelector('nav.nav a[href$=\"/explore\"]').click()")
    post.wait_for_timeout(1200)
    check("a link on a page left open opens", post.url == BASE + "/explore", post.url)
    status, way, text = follow(BASE + "/", cookies(ctx))
    check("the front door: Home, still signed in", status == 200 and "data-make" in text, way)
    seen = ctx.new_page()
    seen.goto(BASE + "/social/")
    seen.wait_for_timeout(1000)
    check("the app already on a Home Screen (it opens /social/) opens on Home", seen.url == BASE + "/" and seen.locator("[data-make]").count(), seen.url)
    seen.goto(BASE + "/activity")
    seen.wait_for_timeout(1500)
    on = seen.evaluate("""async () => { const r = await navigator.serviceWorker.getRegistration('/social/');
      return [!!r, document.querySelector('[data-push-ask]').hidden]; }""")
    check("nudges turned on before are still on, and Activity does not ask again",
          on == [True, True] and db("select count(*) from social_push_subscriptions")[0][0] == 1, on)
    here = [w for w in ctx.service_workers if w.url.endswith("/social/sw.js")]
    new = next((w for w in here if w.evaluate("() => typeof can === 'function'")), None)
    check("the site's worker on the device is this tree's by itself, from a page opened since", bool(new), len(here))
    if new:
        new.evaluate("() => { self.__o = []; self.clients.openWindow = u => { self.__o.push(u); return Promise.resolve(null); };"
                     " WindowClient.prototype.focus = function () { return Promise.resolve(this); }; }")
        seen.goto(BASE + "/explore")
        seen.wait_for_timeout(800)
        opened = new.evaluate("""async (u) => { const e = new Event('notificationclick'); let held; e.notification = { close() {}, data: { url: u } };
          e.waitUntil = p => { held = p; }; self.dispatchEvent(e); await held; return self.__o; }""", BASE + f"/social/p/{ids[1]}#c-x")
        seen.wait_for_timeout(2500)
        at = [q.url for q in ctx.pages if f"/p/{ids[1]}" in q.url]
        check("a nudge from before, tapped now, opens what it was about in a window already there",
              at == [BASE + f"/p/{ids[1]}#c-x"] and not opened, f"{at} opened {opened}")
    for path in ("/skribl-pad", "/", "/skribl-pad"):
        app.goto(BASE + path)
        app.wait_for_timeout(1500)
    app.goto(BASE + "/studio")
    app.wait_for_timeout(600)
    kept = app.evaluate("""async () => { const out = []; for (const k of await caches.keys()) for (const r of await (await caches.open(k)).keys())
      if (!/\\/static\\//.test(r.url)) out.push(new URL(r.url).pathname); return out; }""")
    # BLOOBY'S OWN NO-SIGNAL PAGE (Dec 24, social/nosignal.py): the app's page of the site asked for its worker
    # as it opened ("/" above), which stands behind the top and keeps nothing.
    behind = [app.evaluate(WORKERS), app.evaluate("() => navigator.serviceWorker.controller ? new URL(navigator.serviceWorker.controller.scriptURL).pathname : null")]
    check("Skribl's worker keeps no copy of Home and stands behind Skribl's pages alone; the site's pages have the no-signal"
          " worker behind them in the app, which keeps nothing",
          "/" not in kept and "/social/" not in kept
          and behind == [["/", "/flip", "/library", "/skribl-pad", "/social/"], "/no-signal.js"], f"{kept} {behind}")
    ctx.set_offline(True)
    try:
        gone = app.goto(BASE + "/explore")
        nosig = [gone.status if gone else None, app.title(), app.locator("main a").inner_text()]
    except Exception as exc:  # noqa: BLE001 -- the browser's own error page is this row's red
        nosig = [None, "the browser's own error", str(exc).splitlines()[0][:80]]
    ctx.set_offline(False)
    check("in the app with no signal, a page of the site's is Blooby's own (\"No signal\", Try again)",
          nosig == [503, "No signal — Blooby", "Try again"], nosig)
    with app.expect_navigation(timeout=20000):
        app.click("main a")
    app.wait_for_load_state("load")
    check("...and with the signal back, Try again is the page asked for", app.url == BASE + "/explore" and app.locator("[data-gal-swap], .gal-grid").count() > 0, app.url)
    settings.evaluate("() => { const f = document.querySelector('form[action$=\"/signout\"]'); f.requestSubmit(); }")
    settings.wait_for_timeout(1800)
    status, way, text = follow(BASE + "/you", cookies(ctx))
    check("signing out from Settings left open signs out", "signin" in way[-1] or "Coming soon." in text, way)
    pg.goto(BASE + "/social/signin")
    pg.wait_for_function("() => document.readyState === 'complete'")
    with pg.expect_navigation(timeout=20000):
        pg.click('button[data-passkey="signin"]')
    pg.wait_for_load_state("load")
    check("the passkey from before signs in, from a bookmark of the old sign-in page",
          pg.url == BASE + "/" and pg.locator("[data-make]").count(), pg.url)
    asked = ("/", "/social/", "/studio", "/social/studio", "/@owner", "/social/@owner", f"/p/{ids[2]}", "/bloobtoob", "/skribl-pad", "/no-such")
    if LOCKED:
        rows = {u: follow(BASE + u) for u in asked}
        check("LOCKED: a stranger meets the splash at every address, old and new, and nothing of anybody's",
              all(r[0] == 200 and "Coming soon." in r[2] and "Word number" not in r[2] and len(r[1]) == 1 for r in rows.values()),
              {u: r[0] for u, r in rows.items()})
        check("LOCKED: the Render address sends everyone to the site's, the same page",
              all(ask(RENDER + u)[:2] == (302, BASE + u) for u in asked))
    else:
        check("the Render address's top and Pad go to the site's", all(ask(RENDER + u)[:2] == (302, BASE + u) for u in ("/", "/skribl-pad")))

    # THE PAGE OF THE VERSION BEFORE IS STILL OPEN, its scripts the old ones, and ANOTHER TAB OPENS THE PAD UNDER THIS
    # TREE (the fix's own cold read, its first: this tree's tab took the old page's photo, song and paper from under
    # it). The new tab opens the same drawing, whole; each file is given a key of its own, the copy names them, it
    # draws on, and it tidies. Then the old page draws on, in the old code: it names its files by name alone, and
    # never asks whether their bytes are still there.
    beside = ctx.new_page()
    beside.on("pageerror", lambda e: page_errors.append(str(e)))
    pad_beside = pad_again(beside)
    check("a second tab opens the Pad under this tree while the page of the version before is still open: the same drawing,"
          " its line, its photo, its song and its paper, nothing asked for again",
          bool(pad_before["paper"]) and pad_beside["lines"] == pad_before["lines"] and pad_beside["photo"] and pad_beside["rgb"] == pad_before["rgb"]
          and pad_beside["song"] == pad_before["song"] and pad_beside["paper"] == pad_before["paper"] and pad_beside["asked"] == [False, False],
          f"before {pad_before}; the second tab {pad_beside}")
    named = None
    for _ in range(80):
        named = beside.evaluate(PAD_KEEPS)
        if all((named.get(x) or [None, None])[1] for x in ("photo", "music", "wrap")):
            break
        beside.wait_for_timeout(250)
    beside.evaluate("() => { const k = document.getElementById('addTakePill'); if (k && !k.hidden && k.getClientRects().length) k.click(); }")
    line(beside, 200, 320)
    waited(beside, "() => draftIsDurable() && mediaDraft.photo === 'durable' && mediaDraft.music === 'durable'", 30000)
    took = beside.evaluate("() => padBytes.sweep()")
    beside.wait_for_timeout(5600)          # ...and its own tidying, five seconds after it opened or let something go
    after_tidy = beside.evaluate(PAD_KEEPS)
    check("...this tree gives each of its files a key of its own and its copy names them; it draws on and tidies",
          all((named.get(x) or [None, None])[1] for x in ("photo", "music", "wrap")), f"{named}; the tidying took {took}; kept after {after_tidy['keys']}")
    # THE OLD PAGE DRAWS ON (its own scripts: it was never loaded again).
    still, keyed = drawn.evaluate("() => [window.__fromBefore === true, typeof padBytes !== 'undefined']")
    old_scripts = still and keyed == KEYED
    drawn.evaluate("() => { const k = document.getElementById('addTakePill'); if (k && !k.hidden && k.getClientRects().length) k.click(); }")
    line(drawn, 150, 200)
    waited(drawn, "() => draftIsDurable()", 30000)
    drawn.wait_for_timeout(400)
    old_wrote = drawn.evaluate(PAD_KEEPS)
    pad_old_drew = drawn.evaluate(PAD_HAS)
    beside.close()
    # THE NEXT VISIT, under this tree: the newest drawing is the old page's.
    pad_this = pad_again(drawn)
    check(f"the page of the version before, left open, draws on after that (its copy names its files {'by their keys' if KEYED else 'by name alone'}): its"
          " drawing, the newest, comes back under this tree with every line, over ITS PHOTO (its own colour), with ITS SONG"
          " (its own length), wrapped in ITS PAPER, nothing asked for again",
          old_scripts and pad_old_drew["lines"] > pad_before["lines"] and pad_this["lines"] == pad_old_drew["lines"]
          and pad_this["photo"] and pad_this["rgb"] == pad_before["rgb"] and pad_this["song"] == pad_before["song"]
          and bool(pad_before["paper"]) and pad_this["paper"] == pad_before["paper"] and pad_this["asked"] == [False, False],
          f"the old page was the old code: {old_scripts}; it wrote {old_wrote}; before {pad_before}; as the old page left it {pad_old_drew}; now {pad_this}")
    pad_before = dict(pad_before, lines=pad_old_drew["lines"])
    drawn.wait_for_timeout(3600)      # this tree gives a file kept by the version before a key of its own, a little after
    drawn.evaluate("() => { const k = document.getElementById('addTakePill'); if (k && !k.hidden && k.getClientRects().length) k.click(); }")
    box = drawn.locator("#canvas").bounding_box()
    drawn.mouse.move(box["x"] + 160, box["y"] + 260)
    drawn.mouse.down()
    for k in range(10):
        drawn.mouse.move(box["x"] + 160 + k * 7, box["y"] + 260 + (k % 4) * 5)
    drawn.mouse.up()
    drawn.wait_for_function("() => draftIsDurable() && mediaDraft.photo === 'durable' && mediaDraft.music === 'durable'", timeout=30000)
    # ...and ANOTHER PHOTO, PICKED UNDER THIS TREE: its bytes are kept this tree's way alone, where the version before
    # has never looked.
    drawn.set_input_files("#photoInput", {"name": "picked-under-this-tree.png", "mimeType": "image/png", "buffer": one_colour_png((40, 60, 220))})
    drawn.wait_for_function("() => photoBgImg && photoBgImg._fileName === 'picked-under-this-tree.png' && photoBgImg.getAttribute('src')", timeout=20000)
    drawn.wait_for_function("() => draftIsDurable() && mediaDraft.photo === 'durable' && mediaDraft.music === 'durable'", timeout=30000)
    # ...and ANOTHER PAPER, MADE UNDER THIS TREE (the cold read's eighth: the version before, put back, writes the copy
    # again without the key the paper's bytes are under).
    drawn.evaluate(NEW_PAPER, [[40, 60, 220], 6])
    waited(drawn, """() => { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null'), k = SkriblWrapPaper.keep();
      return !!(d && d.wrap && d.wrap.id && padWrap.kept() === d.wrap.id && k && k.fresh) && draftIsDurable(); }""", 30000)
    pad_drawn_on = drawn.evaluate(PAD_HAS)
    kept_under_this = drawn.evaluate(PAD_KEEPS)

    # FLIP THE SAME: its page of the version before still open, and another tab opens Flip under this tree.
    beside = ctx.new_page()
    beside.on("pageerror", lambda e: page_errors.append(str(e)))
    flip_beside = flip_again(beside)
    check("Flip: a second tab opens it under this tree while its page of the version before is still open: the same flip, its line,"
          " its photo, its song and its paper, nothing asked for again",
          bool(flip_before["paper"]) and flip_beside == flip_before, f"before {flip_before}; the second tab {flip_beside}")
    for _ in range(80):
        named = beside.evaluate(FLIP_KEEPS)
        if all((named.get(x) or [None, None])[1] for x in ("photo", "music", "wrap")):
            break
        beside.wait_for_timeout(250)
    line(beside, 160, 260, canvas="#pad")
    waited(beside, FLIP_KEPT, 30000)
    beside.wait_for_timeout(5600)          # ...and its own tidying
    after_tidy = beside.evaluate(FLIP_KEEPS)
    check("...this tree gives each of its files a key of its own and its copy names them; it draws on and tidies",
          all((named.get(x) or [None, None])[1] for x in ("photo", "music", "wrap")), f"{named}; kept after {after_tidy['keys']}")
    still, keyed = flipped.evaluate("() => [window.__fromBefore === true, typeof flipBytes !== 'undefined']")
    line(flipped, 200, 200, canvas="#pad")
    waited(flipped, FLIP_KEPT, 30000)
    flipped.wait_for_timeout(400)
    old_wrote, flip_old_drew = flipped.evaluate(FLIP_KEEPS), flipped.evaluate(FLIP_HAS)
    beside.close()
    flip_this = flip_again(flipped)
    check("Flip's page of the version before, left open, draws on after that: its flip, the newest, comes back under this tree with"
          " every line, over its photo, with its song, wrapped in its paper, nothing asked for again",
          still and keyed == FLIP_KEYED and flip_old_drew["lines"] > flip_before["lines"] and flip_this == flip_old_drew == dict(flip_before, lines=flip_old_drew["lines"]),
          f"the old page was the old code: {still and keyed == FLIP_KEYED}; it wrote {old_wrote}; as it left it {flip_old_drew}; now {flip_this}")
    flipped.wait_for_timeout(3600)
    # ...then another photo and another paper, given under this tree.
    flipped.set_input_files("#imageInput", {"name": "picked-under-this-tree.png", "mimeType": "image/png", "buffer": one_colour_png((40, 60, 220))})
    flipped.wait_for_function("() => imageName === 'picked-under-this-tree.png' && !!bgImage", timeout=20000)
    flipped.evaluate(NEW_PAPER, [[40, 60, 220], 7])
    line(flipped, 140, 320, canvas="#pad")
    waited(flipped, """() => { const d = JSON.parse(localStorage.getItem('skribl_flip_autosave_v1') || 'null');
      return !!(d && d.photo && d.photo.id && d.photo.name === 'picked-under-this-tree.png' && d.musicMeta && d.musicMeta.id && d.wrap && d.wrap.id && flipWrap.kept() === d.wrap.id)
        && !_flipDirty && _mediaSpillState === 'durable'; }""", 30000)
    flip_drawn_on, flip_kept = flipped.evaluate(FLIP_HAS), flipped.evaluate(FLIP_KEEPS)

    print(f"\nPUT BACK — {ARGS.before} again")
    pg.goto(BASE + "/studio")
    serve(BEFORE)
    pad_back = pad_again(drawn)
    check("put back, the Pad's draft opens with every line (the one drawn under this tree too); the photo picked under this tree "
          + ("is there, its own colour, and its song, nothing asked for again" if KEYED else
             "(the version before has no way to it) is ASKED FOR AGAIN by name, never dropped without a word and never another"
             " photo in its place; its song is there or asked for"),
          pad_back["lines"] == pad_drawn_on["lines"] and pad_drawn_on["lines"] > pad_before["lines"]
          and ((pad_back["photo"] and pad_back["rgb"] == pad_drawn_on["rgb"] and pad_back["song"] == pad_drawn_on["song"] and pad_back["asked"] == [False, False])
               if KEYED else
               (pad_back["asked"][0] is True and not pad_back["photo"] and (pad_back["song"] is not None or pad_back["asked"][1]))),
          f"under this tree {pad_drawn_on}, kept as {kept_under_this}; put back {pad_back}")
    if backs:
        bctx.add_cookies(ctx.cookies(BASE))      # (its sign-in was the computer's too, which has signed out and in again since: where Blooby is locked, it had the splash)
    for name, v in backs.items():
        p_ = ask(BASE + "/p/" + v["pid"], cookies(bctx))
        q = back_open(bctx, v["path"], v["boot"])
        q.wait_for_timeout(900)
        v["page"].bring_to_front()
        v["still"] = back_write(v["page"], ".", v["slot"])
        check(f"put back, a post with words from {name} opens as a post does there, the editor opens, and the page left open since before writes on",
              p_[0] == 200 and v["text"].split(chr(10))[0] not in p_[2] and v["still"] and q.evaluate("() => !!document.querySelector('#sidePill, #modeTab')"), f"{p_[0]} {v['still']}")
        q.close()
    flip_back = flip_again(flipped)
    line(flipped, 240, 380, canvas="#pad")          # ...and drawn on there
    waited(flipped, "() => !_flipDirty && _mediaSpillState !== 'saving'", 30000)
    flipped.wait_for_timeout(600)
    flip_back_wrote = flipped.evaluate(FLIP_KEEPS)
    check("put back, Flip opens its flip with every line; the photo picked under this tree "
          + ("is there, with its song and its paper, nothing asked for again" if FLIP_KEYED else
             "(the version before has no way to it) is asked for again by name, never another photo in its place; its song is there or asked for"),
          flip_back["lines"] == flip_drawn_on["lines"] and flip_drawn_on["lines"] > flip_this["lines"]
          and (flip_back == flip_drawn_on if FLIP_KEYED else flip_back["asked"][0] and not flip_back["photo"] and (flip_back["song"] is not None or flip_back["asked"][1])),
          f"under this tree {flip_drawn_on}, kept as {flip_kept}; put back {flip_back}, which wrote {flip_back_wrote}")
    phone.add_cookies(ctx.cookies(BASE))   # (its sign-in was the computer's, which signed out above and in again)
    hand.bring_to_front()
    how_back = [how(hand, "/skribl-pad"), how(hand, "/flip")]
    check("put back, How it works opens whole on the phone, the Pad's and Flip's", all(whole(h) for h in how_back), f"{how_back}")
    drawn.bring_to_front()
    drawn.wait_for_timeout(1500)      # the version before writes the copy again as it opens, without the paper's key
    back_wrote = drawn.evaluate(PAD_KEEPS)
    for u in ("/", "/social/", "/social/studio", "/social/explore"):
        status, way, _ = follow(BASE + u, cookies(ctx))
        check(f"put back, {u} opens, never round and round", status == 200 and len(way) <= 2, f"{status} {way[1:]}")
    back = ctx.new_page()
    back.goto(BASE + "/")
    back.wait_for_timeout(700)
    check("...in the same browser too, still signed in", back.locator("[data-make]").count() > 0, back.url)
    check("...with what was posted meanwhile", db("select count(*) from social_posts where words like 'Drawn before%'")[0][0] == 1)
    # ...and the app, whose browser still holds this tree's no-signal worker: the version before knows nothing of
    # it (its script's address is nobody's there), and every page still opens through it.
    script = ask(BASE + "/no-signal.js", cookies(ctx))[0]
    app.goto(BASE + "/")
    app.wait_for_timeout(900)
    left = [app.locator("[data-make]").count() > 0, app.evaluate(WORKERS),
            app.evaluate("() => navigator.serviceWorker.controller ? new URL(navigator.serviceWorker.controller.scriptURL).pathname : null")]
    app.goto(BASE + "/explore")
    app.wait_for_timeout(600)
    # (Written when the no-signal worker was new, this row asked that the version before NOT know its script, and
    # went red by itself once that worker had merged: the version before is main, which has it. What it is for is
    # the same either way: the app's pages open, the worker this tree left still behind them.)
    check("put back, the app's pages open through the no-signal worker left on the device (the version before's own too, since"
          " Dec 24; on one from before that its script is nobody's, and it stays as it is)",
          left[0] and "/" in left[1] and left[2] == "/no-signal.js" and app.url == BASE + "/explore",
          f"its script on the version before: {script}; {left}; {app.url}")

    print("\nTHIS TREE again")
    serve(ROOT)
    for name, v in backs.items():
        now = [back_read(v["pid"], cookies(ctx)), back_read(v["pid"], None)]      # (as the person is signed in now: they signed out since, and in again)
        kept_ = back_kept(v["page"], v["slot"])
        check(f"...and under this tree again the post from {name} has its words, for whom they were, and the browser has the page's own",
              now == [v["mine"], v["theirs"]] and kept_ == v["text"] + ".", f"{now}; kept {kept_!r}")
    pad_again_ = pad_again(drawn)
    check("...and under this tree again the Pad's draft has its lines, the photo picked under this tree (its own colour) and its"
          " song, nothing asked for again",
          pad_again_["lines"] == pad_drawn_on["lines"] and pad_again_["photo"] and pad_again_["rgb"] == pad_drawn_on["rgb"] != pad_before["rgb"]
          and pad_again_["song"] == pad_before["song"] and pad_again_["asked"] == [False, False], f"{pad_again_}")
    hand.bring_to_front()
    how_again = [how(hand, "/skribl-pad"), how(hand, "/flip")]
    check("...and How it works on the phone, whole again", all(whole(h) for h in how_again), f"{how_again}")
    drawn.bring_to_front()
    drawn.wait_for_timeout(6500)      # past this tree's own tidying, five seconds after it opens
    line(drawn, 180, 380)
    waited(drawn, "() => draftIsDurable() && mediaDraft.photo === 'durable'", 30000)
    drawn.evaluate("() => padBytes.sweep()")
    pad_kept_on = pad_again(drawn)
    check("...WRAPPED IN THE PAPER MADE UNDER THIS TREE, which the version before, put back, wrote into its copy with no key:"
          " found among the papers kept, by its own bytes; and still there after this tree tidies, a line more and a reload",
          bool(pad_drawn_on["paper"]) and pad_drawn_on["paper"] != pad_before["paper"] and pad_again_["paper"] == pad_drawn_on["paper"]
          and pad_kept_on["paper"] == pad_drawn_on["paper"] and pad_kept_on["photo"] and pad_kept_on["rgb"] == pad_drawn_on["rgb"],
          f"made under this tree {pad_drawn_on['paper']} (the first {pad_before['paper']}); the version before wrote {back_wrote};"
          f" this tree again {pad_again_['paper']}; after tidying and a reload {pad_kept_on}")
    flip_now = flip_again(flipped)
    flipped.wait_for_timeout(6500)
    line(flipped, 100, 440, canvas="#pad")
    waited(flipped, FLIP_KEPT, 30000)
    flipped.wait_for_timeout(5600)
    flip_kept_on = flip_again(flipped)
    want = dict(flip_drawn_on, lines=flip_drawn_on["lines"] + 1)      # (the one drawn on the version before, put back)
    check("...and Flip's flip under this tree again: every line, the one drawn on the version before put back too, over the photo picked"
          " under this tree, with its song, wrapped in the paper made under this tree; and all of it still there after it tidies,"
          " a line more and a reload",
          flip_now == want and flip_kept_on == dict(want, lines=want["lines"] + 1) and flip_now["rgb"] != flip_before["rgb"] and flip_now["paper"] != flip_before["paper"],
          f"wanted {want}; {flip_now}; after tidying and a reload {flip_kept_on}")
    back.goto(BASE + "/social/@owner")
    check("an old address lands", back.url == BASE + "/@owner", back.url)
    app.goto(BASE + "/")
    app.wait_for_timeout(900)
    check("...and the app opens on Home again, this tree's worker behind it", app.locator("[data-make]").count() > 0
          and app.evaluate("() => navigator.serviceWorker.controller ? new URL(navigator.serviceWorker.controller.scriptURL).pathname : null") == "/no-signal.js", app.url)
    check("no page broke on the way", not page_errors, page_errors[:3])
    wrong = [ln.strip() for f in TMP.glob("this-*.log") for ln in open(f) if "Traceback" in ln or '" 500 ' in ln]
    check("nothing went wrong in this tree's log", not wrong, wrong[:3])
    b.close()


BEFORE = TMP / "before"
subprocess.run(["git", "worktree", "add", "-q", "--detach", str(BEFORE), ARGS.before], cwd=ROOT, check=True)
KEYED = "function bytes(" in (BEFORE / "skribl/static/lib/othertab.js").read_text()      # each file under a key of its own there (#1534)?
FLIP_KEYED = (BEFORE / "skribl/static/lib/ownfile.js").exists()                         # ...and Flip's?
BACKS = {"pad": (BEFORE / "skribl/static/editor_bloob.js").exists(), "flip": (BEFORE / "skribl/static/flip_bloob.js").exists()}      # which of its editors have the paper's back?
try:
    with sync_playwright() as play:
        rehearse(play)
finally:
    stop()
    subprocess.run(["git", "worktree", "remove", "--force", str(BEFORE)], cwd=ROOT)
bad = [n for ok, n in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("  FAILURES: " + "; ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
