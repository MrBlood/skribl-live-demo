#!/usr/bin/env python3
"""THE CREDIT AT THE END (I28: the owner's "Yes to all", Dec 18, to its mock's
B; DECISIONS.md, "A credit at the end"), through real exports from the Pad and
Flip at the site's own address, each file read back as a viewer would get it.

 1. THE SHEET. Signed in at the site's address, the Pad's Export holds
    Ending, Credit first, None beside it, in Background's own pill and size,
    and one line under it: "Video and GIF end with drawn on Blooby · @ana,
    after the drawing." in the sheet's secondary words (4.5:1 or more; 9.0:1
    and 9.7:1 as mocked), on a phone in light and dark and on a desk. None
    says "Video and GIF end with the drawing." and the line keeps its height.
    Flip's sheet the same. Signed out, "drawn on Blooby" alone. At any other
    address (Skribl's own, no credit given) no such row: its files end as
    they always have.
 2. THE PAD'S GIF. With Credit it is 2.5 s longer than with None, its frames
    the same until then; its last frame holds the finished drawing at 73% of
    itself, and under it the line in the violet and the ink; None's has none.
 3. THE PAD'S VIDEO. Its own MP4 route (WebCodecs, as this browser has it):
    2.5 s longer, the line in its last frame. The WebM route with music (the
    MP4 told to decline): 2.5 s longer, the line in its last frame, and the
    music fading out under it, from full to under a third, never cut off at
    its start; None's plays full to the end.
 4. THE MP4'S MUSIC, sample by sample: lib/mp4export.js lays the editor's
    level on every sample it encodes (a stand-in encoder keeps what it is
    given): full before the ending, cos(45°) half way, silent at the end.
 5. FLIP. Its GIF: the last page held 0.7 s, then the ending, 3.2 s longer
    than with None, the line in its last frame and the page at 73%. Its
    video: 3.2 s longer, the line in its last frame. Its WebM with music:
    the music fading out under it.
 6. A SEE-THROUGH GIF: no paper, so the line sits on a small rounded piece of
    the drawing's own paper, opaque, while the frame's corners stay clear.
 7. A PNG NEVER: with Credit or None, the same image, pixel for pixel.
 8. SIGNED OUT: the GIF's line is narrower (no "· @ana").
 9. THE INK: on the cream it was mocked on, the ink and the violet at 16.1:1
    and 7.4:1; on the dark, 16.9:1 and 10.1:1; on every other paper tried the
    words at 4.5:1 or more and the name at 3:1 or more. The music's level:
    1 at the ending's start, 0 at its end, never rising.
10. No page errors, no console errors and no CSP violations.

A server of its own on a fresh database, with the site at home
(SKRIBL_SOCIAL_HOME_HOSTS=localhost), a person signed in with Chromium's
virtual authenticator. Files are read in the page that made them (its own
decoders: the video's last frame drawn from a <video>, its sound from
decodeAudioData), so no ffmpeg is needed. CREDIT_PART=<n>[,<m>] runs those
sections only.
"""
import base64
import io
import json
import math
import os
import re
import secrets
import socket
import sqlite3
import owndb
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT / "harness" / "tools"))
PART = os.environ.get("CREDIT_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nCREDIT {n} — {label}")
    return True


def stopped(n, exc):
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageChops
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the credit works.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)

import artworks  # noqa: E402  -- harness/tools: drawings in a real hand


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- a server of its own, the site at home -----------------------------------------
TMP = tempfile.mkdtemp(prefix="credit-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
ELSEWHERE = f"http://127.0.0.1:{PORT}"          # the same server at another address: Skribl's own
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-credit-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           # The site at home, unlocked: the lock is verify_lock's (app.py, _site_lock).
           SKRIBL_SOCIAL_HOME_HOSTS="localhost", BLOOBY_LOCK="0")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SQLITE_FOREIGN_KEYS"):
    ENV.pop(k, None)
subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=ENV, check=True, capture_output=True, timeout=120)
_logf = open(LOG, "w")
SERVER = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(PORT), "--no-reload"],
                          cwd=ROOT, env=ENV, stdout=_logf, stderr=subprocess.STDOUT)


def _stop():
    SERVER.terminate()
    try:
        SERVER.wait(10)
    except subprocess.TimeoutExpired:
        SERVER.kill()


import atexit  # noqa: E402
atexit.register(_stop)
for _ in range(120):
    try:
        with urllib.request.urlopen(BASE + "/api/skribls?limit=1", timeout=2) as r:
            if r.status == 200:
                break
    except Exception:
        time.sleep(0.25)
else:
    print(f"server on {PORT} did not answer; {open(LOG).read()[-800:]}")
    raise SystemExit(1)

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
         # Every file an editor hands over, kept for reading back in the page.
         "(() => { const real = URL.createObjectURL; URL.createObjectURL = function (b) {"
         " if (b instanceof Blob) window.__blob = b; return real.apply(URL, arguments); }; })();")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{90 + _addr[0] // 250}.{_addr[0] % 250}.9"


def db(sql, args=()):
    con = OWN.connect()
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b):
        self.xff = address()
        self.ctx = b.new_context(extra_http_headers={"X-Forwarded-For": self.xff}, **DESK)
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None


def member(b, handle, name):
    """The first person, joined through the first invite, signed in."""
    p = Person(b)
    pg = p.pg
    pg.goto(BASE + "/join#" + FIRST)
    pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }",
                         timeout=15000)
    pg.fill("#joinName", name)
    pg.fill("#joinHandle", handle)
    pg.check("#joinAge")
    with pg.expect_navigation(timeout=20000):
        pg.click("form[data-passkey] button[type=submit]")
    p.handle = handle
    return p


def browser_as(b, who, screen="desk", scheme="light", base=BASE):
    ctx = b.new_context(color_scheme=scheme, accept_downloads=True,
                        extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **(PHONE if screen == "phone" else DESK))
    ctx.add_init_script(WATCH)
    if who:
        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly",
                                                             "sameSite", "secure", "expires")}
                         for c in who.ctx.cookies(BASE)])
    pg = ctx.new_page()
    tag = f"{screen}/{scheme} as {who.handle if who else 'nobody'}"
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {pg.url}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
          if m.type == "error" and "Failed to load resource" not in m.text else None)
    return ctx, pg


def close_ctx(ctx, pg):
    try:
        ERRS.extend(f"csp: {v}" for v in pg.evaluate("() => window.__csp || []"))
    except Exception:
        pass
    ctx.close()


# ---- drawings ------------------------------------------------------------------
CREAM, DARK = "#f6f2ea", "#0d0f14"


def art_payload(strokes, seed=1, every=2, ground=CREAM, size=(816, 612), speed=1.0):
    """A drawing from artworks.py as the Pad records one (artdraw.plan's hand)."""
    import artdraw
    import handmotion
    planned = artdraw.plan(strokes, seed=seed)
    pts, groups, t0, prev = [], [], 0.0, None
    for i, (st, sp) in enumerate(zip(strokes, planned)):
        sp = sp[::every] if len(sp) > 2 * every else sp
        if prev is not None:
            t0 += handmotion.pause(prev, sp[0][:2], seed=seed * 7 + i) * speed
        last = None
        for k, (x, y, ms, pr) in enumerate(sp):
            t = int(round(t0 + ms * speed))
            if last is not None and t <= last:
                t = last + 1
            last = t
            pts.append({"x": round(x, 1), "y": round(y, 1), "color": st.color,
                        "size": round(st.size * (0.35 + 0.65 * pr), 2), "t": t, "start": k == 0})
        groups.append(len(sp))
        t0 = last
        prev = sp[-1][:2]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "playSpeed": "auto",
            "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]},
            "frames": [{"strokes": pts, "strokeGroups": groups, "background": {"color": ground}}]}


CAT = art_payload(artworks.cat(), seed=3, every=3)
# A short one for the videos, recorded as they play: two bold strokes, a second and a half.
SHORT = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "playSpeed": "auto",
         "canvasSize": {"cssWidth": 816, "cssHeight": 612},
         "frames": [{"strokes": [{"x": 200 + 20 * i, "y": 160 + (i % 2) * 4, "color": "#1b1530", "size": 16,
                                  "t": i * 60, "start": i == 0} for i in range(21)]
                     + [{"x": 260 + 12 * i, "y": 220 + 14 * i, "color": "#1b1530", "size": 16,
                         "t": 1300 + i * 40, "start": i == 0} for i in range(20)],
                     "strokeGroups": [21, 20], "background": {"color": CREAM}}]}


def ring(cx, cy, r, color):
    return [{"x": round(cx + r * math.cos(a / 20 * 2 * math.pi), 1), "y": round(cy + r * math.sin(a / 20 * 2 * math.pi), 1),
             "color": color, "t": a * 20, "start": a == 0, "size": 14, "pressure": 0.5} for a in range(21)]


FLIP = {"title": "Credit flip", "version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 6,
        "canvasSize": {"cssWidth": 816, "cssHeight": 612},
        "frames": [{"strokes": ring(300 + 80 * i, 300 - 40 * (i % 2), 150, "#1b1530"), "strokeGroups": [21]}
                   for i in range(3)]}


def wav_bytes(seconds, rate=22050):
    n = int(seconds * rate)
    body = b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(n))
    return (b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVEfmt "
            + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(body)) + body)


AUD = wav_bytes(3.0)

# ---- the editors ----------------------------------------------------------------
NO_MP4 = """() => { const M = window.SkriblMp4; window.__realPrepare = window.__realPrepare || M.prepare;
  M.prepare = async () => null; }"""
REAL_MP4 = "() => { if (window.__realPrepare) window.SkriblMp4.prepare = window.__realPrepare; }"


def pad(b, who, payload, scheme="light", screen="desk", base=BASE):
    ctx, pg = browser_as(b, who, screen, scheme, base)
    pg.goto(base + "/skribl-pad")
    pg.wait_for_function("() => typeof loadSkribl === 'function' && document.readyState === 'complete'", timeout=20000)
    pg.wait_for_timeout(600)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
    if payload is not None:
        pg.evaluate("(d) => loadSkribl(d)", payload)
        pg.wait_for_timeout(900)
    return ctx, pg


def flip(b, who, doc, scheme="light", screen="desk"):
    ctx, pg = browser_as(b, who, screen, scheme)
    pg.goto(BASE + "/flip")
    pg.wait_for_function("() => typeof applyFlipDraftObject === 'function' && document.readyState === 'complete'", timeout=20000)
    pg.wait_for_timeout(600)
    pg.evaluate("(d) => applyFlipDraftObject(d)", doc)
    pg.wait_for_timeout(600)
    return ctx, pg


def open_sheet(pg, editor):
    pg.evaluate("() => document.getElementById('exportItem').click()" if editor == "pad" else "() => openExportSheet()")
    pg.wait_for_function("() => { const o = document.getElementById('exportOverlay'); return !!o && !o.hidden; }", timeout=8000)
    pg.wait_for_timeout(500)


def ending(pg, how):
    pg.evaluate("(h) => { const b = document.querySelector('#exportEnd [data-end=\"' + h + '\"]'); if (b) b.click(); }", how)


def background(pg, how):
    pg.evaluate("(h) => { const b = document.querySelector('#exportGifToggle [data-gif-bg=\"' + h + '\"]'); if (b) b.click(); }", how)


def export(pg, editor, button, how="credit", bg="color", timeout=180000):
    """One file, through the sheet: its bytes and its name."""
    open_sheet(pg, editor)
    ending(pg, how)
    background(pg, bg)
    pg.evaluate("() => { window.__blob = null; }")
    with pg.expect_download(timeout=timeout) as d:
        pg.click(button)
        if button == "#exportVideo":     # seen first, then made (browsing.py MAKE_VIDEO)
            pg.wait_for_function("() => !document.getElementById('videoPage').hidden && !!document.getElementById('videoFoot').textContent", timeout=20000)
            pg.click("#videoMake")
    data = open(d.value.path(), "rb").read()
    pg.wait_for_timeout(900)
    return data, d.value.suggested_filename


# The file the editor just made, read in its own page: the video's length and
# last frame (a <video>, seeked), and its sound's level in windows measured
# back from the sound's own end (decodeAudioData).
READ = r"""async () => {
  const blob = window.__blob; if (!blob) return { error: 'no file kept' };
  const out = { type: blob.type, bytes: blob.size, audio: null };
  try {
    const ac = new OfflineAudioContext(1, 1, 48000);
    const buf = await ac.decodeAudioData(await blob.arrayBuffer());
    const d = buf.getChannelData(0), sr = buf.sampleRate, D = buf.duration;
    const rms = (a, b) => { const i0 = Math.max(0, Math.floor(a * sr)), i1 = Math.min(d.length, Math.floor(b * sr));
      let s = 0; for (let i = i0; i < i1; i++) s += d[i] * d[i]; return i1 > i0 ? Math.sqrt(s / (i1 - i0)) : 0; };
    // Measured back from the sound's own end: `before` the ending (a file
    // with Credit), its `early`, `mid` and `late` parts, and `prior`, the
    // stretch just before `late` (a file with None: as loud as `late`).
    out.audio = { dur: D, before: rms(D - 3.1, D - 2.6), early: rms(D - 2.45, D - 2.1), mid: rms(D - 1.4, D - 1.1),
                  prior: rms(D - 1.1, D - 0.6), late: rms(D - 0.4, D - 0.08) };
  } catch (e) { out.audio = null; }
  const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.src = URL.createObjectURL(blob);
  try {
    await new Promise((res, rej) => { v.onloadedmetadata = res; v.onerror = () => rej(new Error('no video')); });
    // A recorder's WebM says no length until it is sought to its end; each
    // seek is waited for on its own, so the second is never taken for done
    // on the first one's event.
    if (!isFinite(v.duration)) await new Promise((res) => { v.onseeked = res; v.currentTime = 1e7; setTimeout(res, 5000); });
    out.dur = v.duration;
    await new Promise((res) => { v.onseeked = res; v.currentTime = Math.max(0, v.duration - 0.1); setTimeout(res, 5000); });
    if (v.requestVideoFrameCallback) await new Promise((res) => { v.requestVideoFrameCallback(() => res()); setTimeout(res, 800); });
    const c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight;
    c.getContext('2d').drawImage(v, 0, 0);
    out.last = c.toDataURL('image/png');
  } catch (e) { out.error = String(e); }
  return out; }"""


# A WebM's frames, counted in its own blocks (verify_videoexport's walk): a
# recording made as it plays takes longer on a busy machine, its frames never
# change in number (one pushed a tick).
SEGMENT, CLUSTER, TRACKS, TRACKENTRY, BLOCKGROUP = 0x18538067, 0x1F43B675, 0x1654AE6B, 0xAE, 0xA0
TRACKNUMBER, TRACKTYPE, SIMPLEBLOCK, BLOCK = 0xD7, 0x83, 0xA3, 0xA1


def _vint(b, i, marker):
    first, mask, n = b[i], 0x80, 1
    while n <= 8 and not first & mask:
        mask >>= 1
        n += 1
    v = first if marker else first & (mask - 1)
    for k in range(1, n):
        v = (v << 8) | b[i + k]
    return v, n


def webm_frames(data):
    tracks, blocks, cur, i = {}, {}, {}, 0
    while i < len(data) - 2:
        try:
            eid, a = _vint(data, i, True)
            size, b2 = _vint(data, i + a, False)
        except IndexError:
            break
        body = i + a + b2
        if eid in (SEGMENT, CLUSTER, TRACKS, BLOCKGROUP):
            i = body
            continue
        if eid == TRACKENTRY:
            if cur.get("n"):
                tracks[cur["n"]] = cur.get("t")
            cur = {}
            i = body
            continue
        if eid in (TRACKNUMBER, TRACKTYPE):
            cur["n" if eid == TRACKNUMBER else "t"] = int.from_bytes(data[body:body + size], "big")
        elif eid in (SIMPLEBLOCK, BLOCK):
            tn, _ = _vint(data, body, False)
            blocks[tn] = blocks.get(tn, 0) + 1
        i = body + size
    if cur.get("n"):
        tracks[cur["n"]] = cur.get("t")
    return sum(c for n, c in blocks.items() if tracks.get(n) == 1)


def png_of(data_url):
    return Image.open(io.BytesIO(base64.b64decode(data_url.split(",", 1)[1]))).convert("RGBA")


def gif_read(data):
    im = Image.open(io.BytesIO(data))
    frames, durs = [], []
    i = 0
    while True:
        try:
            im.seek(i)
        except EOFError:
            break
        frames.append(im.convert("RGBA"))
        durs.append(im.info.get("duration", 0))
        i += 1
    return frames, durs


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    v = [x / 255 for x in c[:3]]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b):
    x, y = lum(a), lum(b)
    return round((max(x, y) + 0.05) / (min(x, y) + 0.05), 2)


def geometry(img):
    """Where the line is, in this frame's size: the mock's 816 x 612 in proportion."""
    w, h = img.size
    k = min(w / 816, h / 612)
    mid = h - 56 * k
    return w, h, k, int(mid - 32 * k), int(mid + 32 * k)


def read_frame(img, accent, ink_dark=True):
    """What a last frame shows: violet pixels in the line's band; the line's
    width (its columns with violet or ink); the drawing's dark ink above the
    band, as a box; opaque pixels in the band; the corner's alpha."""
    w, h, k, y0, y1 = geometry(img)
    px = img.load()
    acc = rgb(accent)
    violet, cols, opaque = 0, set(), 0
    for y in range(max(0, y0), min(h, y1)):
        for x in range(w):
            r, g, b_, a = px[x, y]
            if a >= 200:
                opaque += 1
            if a < 200:
                continue
            if (r - acc[0]) ** 2 + (g - acc[1]) ** 2 + (b_ - acc[2]) ** 2 <= 70 ** 2:
                violet += 1
                cols.add(x)
            elif (lum((r, g, b_)) < 0.08) if ink_dark else (lum((r, g, b_)) > 0.6):
                cols.add(x)
    box = None
    for y in range(0, max(0, y0 - int(8 * k))):
        for x in range(w):
            r, g, b_, a = px[x, y]
            if a >= 200 and lum((r, g, b_)) < 0.08:
                box = [x, y, x, y] if box is None else [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
    return {"violet": violet, "line": (max(cols) - min(cols) + 1) if cols else 0, "box": box,
            "band_opaque": round(opaque / max(1, (y1 - y0) * w), 3), "corner": px[0, 0][3]}


def ink_box(img):
    """The dark ink's box over the whole frame (the finished drawing)."""
    w, h = img.size
    px = img.load()
    box = None
    for y in range(h):
        for x in range(w):
            r, g, b_, a = px[x, y]
            if a >= 200 and lum((r, g, b_)) < 0.08:
                box = [x, y, x, y] if box is None else [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
    return box


def width(box):
    return (box[2] - box[0] + 1) if box else 0


SHEET = r"""() => { const row = document.getElementById('exportEnd'), note = document.getElementById('exportEndNote');
  if (!row || !row.getClientRects().length) return null;
  const lum = (c) => { const v = c.slice(0, 3).map(x => x / 255).map(x => x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const rgb = (s) => (s.match(/[\d.]+/g) || []).map(Number).slice(0, 4);
  const ground = (e) => { for (let x = e; x; x = x.parentElement) { const b = rgb(getComputedStyle(x).backgroundColor); if (b.length >= 3 && (b.length < 4 || b[3] > 0.9)) return b; } return [255, 255, 255]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round(((Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) * 100) / 100; };
  const said = [...note.querySelectorAll('[data-end-says]')].filter(s => !s.hasAttribute('data-end-off') && getComputedStyle(s).visibility !== 'hidden');
  const btns = [...row.querySelectorAll('[data-end]')];
  const bg = [...document.querySelectorAll('#exportGifToggle .gif-seg-btn')].filter(x => x.getClientRects().length);
  return { label: row.querySelector('.export-optlbl').textContent.trim(),
           choices: btns.map(x => [x.textContent.trim(), x.getAttribute('aria-pressed')]),
           says: said.map(s => s.textContent.replace(/\s+/g, ' ').trim()),
           contrast: ratio(rgb(getComputedStyle(note).color), ground(note)),
           note_h: Math.round(note.getBoundingClientRect().height * 10) / 10,
           btn_h: btns.map(x => Math.round(x.getBoundingClientRect().height)),
           bg_h: bg.map(x => Math.round(x.getBoundingClientRect().height)),
           inside: note.getBoundingClientRect().right <= innerWidth + 0.5 && note.getBoundingClientRect().left >= -0.5 }; }"""

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ana = member(b, "ana", "Ana Ruiz")
    WORDS = "Video and GIF end with drawn on Blooby · @ana, after the drawing."
    NONE = "Video and GIF end with the drawing."
    pad_gifs = {}

    if part(1, "the sheet: Ending, Credit first, and its line; None says so and keeps its height; Flip's the same;"
               " signed out without the @name; at any other address no such row"):
        try:
            got = {}
            for screen, scheme in (("phone", "light"), ("phone", "dark"), ("desk", "light")):
                ctx, pg = pad(b, ana, SHORT, scheme, screen)
                open_sheet(pg, "pad")
                on = pg.evaluate(SHEET)
                ending(pg, "none")
                pg.wait_for_timeout(300)
                off = pg.evaluate(SHEET)
                got[f"{screen}/{scheme}"] = {"on": on, "off": off}
                close_ctx(ctx, pg)
            first = got["phone/light"]["on"] or {}
            check("the Pad's Export, signed in at the site's address: \"Ending\", Credit pressed and None not, in"
                  " Background's own size; under it \"Video and GIF end with drawn on Blooby · @ana, after the"
                  " drawing.\", 4.5:1 or more in light and dark, on a phone and a desk, inside the screen",
                  all(v["on"] and v["on"]["label"] == "Ending"
                      and v["on"]["choices"] == [["Credit", "true"], ["None", "false"]]
                      and v["on"]["says"] == [WORDS] and v["on"]["contrast"] >= 4.5 and v["on"]["inside"]
                      and v["on"]["bg_h"] and set(v["on"]["btn_h"]) == set(v["on"]["bg_h"]) for v in got.values()),
                  json.dumps({k: v["on"] for k, v in got.items()}))
            check("None: pressed, and the line says \"Video and GIF end with the drawing.\", the line's height as"
                  " it was (nothing under it moves)",
                  all(v["off"] and v["off"]["choices"] == [["Credit", "false"], ["None", "true"]]
                      and v["off"]["says"] == [NONE] and abs(v["off"]["note_h"] - v["on"]["note_h"]) < 0.5
                      for v in got.values()),
                  json.dumps({k: [v["on"] and v["on"]["note_h"], v["off"]] for k, v in got.items()}))
            ctx, pg = flip(b, ana, FLIP, "dark", "phone")
            open_sheet(pg, "flip")
            fl = pg.evaluate(SHEET)
            close_ctx(ctx, pg)
            ctx, pg = pad(b, None, SHORT)
            open_sheet(pg, "pad")
            out = pg.evaluate(SHEET)
            close_ctx(ctx, pg)
            ctx, pg = pad(b, None, SHORT, base=ELSEWHERE)
            open_sheet(pg, "pad")
            own = pg.evaluate("() => ({ row: !!document.getElementById('exportEnd'), note: !!document.getElementById('exportEndNote'),"
                              " from: window.SkriblCredit ? window.SkriblCredit.from(document) : 'no module' })")
            close_ctx(ctx, pg)
            check("Flip's Export the same (one sheet for both); signed out, \"drawn on Blooby\" alone; at another"
                  " address, where no credit is given, no row, no line, and nothing for a file to end with",
                  fl is not None and fl["choices"] == [["Credit", "true"], ["None", "false"]] and fl["says"] == [WORDS]
                  and fl["contrast"] >= 4.5
                  and out is not None and out["says"] == ["Video and GIF end with drawn on Blooby, after the drawing."]
                  and own == {"row": False, "note": False, "from": None},
                  json.dumps({"flip": fl, "signed out": out, "elsewhere": own}))
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    if part(2, "the Pad's GIF: 2.5 s longer, the same frames until then, the finished drawing at 73% with the"
               " line under it"):
        try:
            ctx, pg = pad(b, ana, CAT)
            g_on, _ = export(pg, "pad", "#exportGif", "credit")
            g_off, _ = export(pg, "pad", "#exportGif", "none")
            g_clear, _ = export(pg, "pad", "#exportGif", "credit", "transparent")
            pad_gifs.update({"on": g_on, "off": g_off, "clear": g_clear})
            close_ctx(ctx, pg)
            on_f, on_d = gif_read(g_on)
            off_f, off_d = gif_read(g_off)
            same = all(ImageChops.difference(a.convert("RGB"), c.convert("RGB")).getbbox() is None
                       for a, c in zip(on_f[:len(off_f)], off_f))
            extra = sum(on_d) - sum(off_d)
            check("with Credit the GIF is 2.5 s longer than with None (2.5 s within a frame), and every frame of"
                  " None's is the same in Credit's",
                  abs(extra - 2500) <= 70 and same and len(on_f) > len(off_f),
                  json.dumps({"credit": [len(on_f), sum(on_d)], "none": [len(off_f), sum(off_d)], "same": same}))
            end, fin = read_frame(on_f[-1], "#4c31c4"), read_frame(off_f[-1], "#4c31c4")
            whole = ink_box(off_f[-1])
            shrink = round(width(end["box"]) / width(whole), 3) if whole and end["box"] else None
            check("its last frame: the finished drawing at 73% of itself (its ink as wide, within 4%), and under it"
                  " the line, the name in the violet; None's last frame has no violet there",
                  shrink is not None and abs(shrink - 0.73) <= 0.04 and end["violet"] >= 20 and fin["violet"] == 0,
                  json.dumps({"shrink": shrink, "credit": end, "none": fin, "whole": whole}))
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    if part(3, "the Pad's video: its MP4, and its WebM with music fading out under the credit"):
        try:
            ctx, pg = pad(b, ana, SHORT)
            route = pg.evaluate("async () => !!(await window.SkriblMp4.prepare(816, 612))")
            files = {}
            for how in ("credit", "none"):
                data, name = export(pg, "pad", "#exportVideo", how)
                files[how] = dict(pg.evaluate(READ), name=name)
            pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD})
            pg.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded')", timeout=15000)
            pg.evaluate(NO_MP4)
            for how in ("credit", "none"):
                data, name = export(pg, "pad", "#exportVideo", how)
                files["webm " + how] = dict(pg.evaluate(READ), name=name,
                                            frames=webm_frames(data) if name.endswith(".webm") else None)
            pg.evaluate(REAL_MP4)
            close_ctx(ctx, pg)
            ends = {k: read_frame(png_of(v["last"]), "#4c31c4") if v.get("last") else None for k, v in files.items()}
            brief = {k: {"name": v.get("name"), "dur": v.get("dur"), "frames": v.get("frames"), "audio": v.get("audio"),
                         "error": v.get("error"), "end": ends[k]} for k, v in files.items()}
            if route:
                check("its own MP4 route: 2.5 s longer with Credit, the line in its last frame, none in None's",
                      files["credit"]["name"].endswith(".mp4") and abs(files["credit"]["dur"] - files["none"]["dur"] - 2.5) <= 0.1
                      and ends["credit"]["violet"] >= 20 and ends["none"]["violet"] == 0,
                      json.dumps({k: brief[k] for k in ("credit", "none")}))
            else:
                print("  (the MP4 route is not here: this browser has no H.264 encoder; the WebM's below)")
            a_on, a_off = files["webm credit"].get("audio") or {}, files["webm none"].get("audio") or {}
            # MADE AS IT PLAYS: on a busy machine the frames come late and the file runs long, never short (4 s
            # more with seven suites at once here), and Chromium's recorder merges frames that come together, so
            # its frames are not an exact count either. The floor is the ending's; its exact length is the MP4's
            # and the GIF's rows, painted by the same module.
            longer = (files["webm credit"].get("dur") or 0) - (files["webm none"].get("dur") or 0)
            check("the WebM route with music: longer with Credit by the ending's 2.5 s (made as it plays: no less than"
                  " 2.35 s more, and more on a busy machine), more frames, the line in its last frame, none in None's",
                  longer >= 2.35 and (files["webm credit"]["frames"] or 0) > (files["webm none"]["frames"] or 0) + 30   # 75 alone; 40 beside two other suites, at 1080
                  and ends["webm credit"]["violet"] >= 20 and ends["webm none"]["violet"] == 0,
                  json.dumps({k: brief[k] for k in ("webm credit", "webm none")}))
            check("and the music fades out under the credit: full as it starts (70% or more of the level before),"
                  " about 0.7 half way, under 30% at the end; with None it plays full to the end",
                  bool(a_on) and bool(a_off) and a_on["before"] > 0.01
                  and a_on["early"] >= 0.7 * a_on["before"] and 0.4 * a_on["before"] <= a_on["mid"] <= 0.9 * a_on["before"]
                  and a_on["late"] <= 0.3 * a_on["before"] and a_off["prior"] > 0.01 and a_off["late"] >= 0.7 * a_off["prior"],
                  json.dumps({"credit": a_on, "none": a_off}))
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    if part(4, "the MP4's music, sample by sample: lib/mp4export.js lays the editor's level on what it encodes"):
        try:
            ctx, pg = pad(b, ana, None)
            got = pg.evaluate("""async () => {
              const kept = [];
              const keep = { VideoEncoder: window.VideoEncoder, VideoFrame: window.VideoFrame, AudioEncoder: window.AudioEncoder, AudioData: window.AudioData };
              window.VideoEncoder = class { constructor() { this.encodeQueueSize = 0; } configure() {} encode() {} async flush() {} close() {} };
              window.VideoFrame = class { constructor() {} close() {} };
              window.AudioEncoder = class { constructor() {} configure() {} encode(ad) { kept.push(ad); } async flush() {} close() {} };
              window.AudioData = class { constructor(o) { this.data = o.data; this.n = o.numberOfFrames; this.at = o.timestamp; } close() {} };
              const MM = { Muxer: class { constructor(o) { this.target = o.target; } addVideoChunk() {} addAudioChunk() {} finalize() {} },
                           ArrayBufferTarget: class { constructor() { this.buffer = new ArrayBuffer(4); } } };
              const sr = 8000, oc = new OfflineAudioContext(1, sr, sr), buf = oc.createBuffer(1, sr, sr);
              buf.getChannelData(0).fill(0.5);
              const canvas = document.createElement('canvas'); canvas.width = 16; canvas.height = 16;
              const endAt = 1500;
              try {
                await window.SkriblMp4.encode({ ready: { MM, w: 16, h: 16, avcCodec: 'x' }, canvas, durationSec: (endAt + window.SkriblCredit.MS) / 1000,
                  audio: buf, level: (sec) => window.SkriblCredit.gain(sec * 1000 - endAt),
                  drawFrame: () => {}, aborted: () => false, progress: () => {} });
              } finally { Object.assign(window, keep); }
              const all = []; kept.forEach((ad) => { for (let i = 0; i < ad.n; i++) all.push(ad.data[i]); });
              const at = (sec) => Math.round(all[Math.min(all.length - 1, Math.floor(sec * sr))] * 1000) / 1000;
              return { n: all.length, before: at(1.4), start: at(1.5), half: at(1.5 + 1.25), end: at(3.99) }; }""")
            close_ctx(ctx, pg)
            check("the samples it encodes: 0.5 (the loop as it is) before the ending, still 0.5 as it starts, cos(45°)"
                  " of it half way (0.354), and none left at the end",
                  got["before"] == 0.5 and abs(got["start"] - 0.5) <= 0.005 and abs(got["half"] - 0.354) <= 0.01
                  and got["end"] <= 0.01 and got["n"] == 32000, json.dumps(got))
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    if part(5, "Flip: its GIF, its video and its WebM with music, each with the ending after its last page"):
        try:
            ctx, pg = flip(b, ana, FLIP)
            f_on, _ = export(pg, "flip", "#exportGif", "credit")
            f_off, _ = export(pg, "flip", "#exportGif", "none")
            vids = {}
            for how in ("credit", "none"):
                data, name = export(pg, "flip", "#exportVideo", how)
                vids[how] = dict(pg.evaluate(READ), name=name)
            pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD})
            pg.wait_for_function("() => !!musicData && !!currentAudioBuffer", timeout=15000)
            pg.evaluate(NO_MP4)
            for how in ("credit", "none"):
                data, name = export(pg, "flip", "#exportVideo", how)
                vids["webm " + how] = dict(pg.evaluate(READ), name=name,
                                           frames=webm_frames(data) if name.endswith(".webm") else None)
            pg.evaluate(REAL_MP4)
            close_ctx(ctx, pg)
            on_f, on_d = gif_read(f_on)
            off_f, off_d = gif_read(f_off)
            end = read_frame(on_f[-1], "#4c31c4")
            last_page = ink_box(off_f[-1])
            shrink = round(width(end["box"]) / width(last_page), 3) if last_page and end["box"] else None
            check("Flip's GIF: its last page held 0.7 s, then the ending: 3.2 s longer than with None; its last"
                  " frame the page at 73% with the line under it",
                  abs(sum(on_d) - sum(off_d) - 3200) <= 70 and shrink is not None and abs(shrink - 0.73) <= 0.04
                  and end["violet"] >= 20 and read_frame(off_f[-1], "#4c31c4")["violet"] == 0,
                  json.dumps({"credit": [len(on_f), sum(on_d)], "none": [len(off_f), sum(off_d)], "shrink": shrink, "end": end}))
            ends = {k: read_frame(png_of(v["last"]), "#4c31c4") if v.get("last") else None for k, v in vids.items()}
            brief = {k: {"name": v.get("name"), "dur": v.get("dur"), "frames": v.get("frames"), "audio": v.get("audio"),
                         "error": v.get("error"), "end": ends[k]} for k, v in vids.items()}
            flonger = (vids["webm credit"].get("dur") or 0) - (vids["webm none"].get("dur") or 0)
            check("Flip's video (each route): 3.2 s longer with Credit (its MP4 to a tenth; its WebM, made as it plays,"
                  " no less than 3.05 s more), the line in its last frame, none in None's",
                  abs(vids["credit"]["dur"] - vids["none"]["dur"] - 3.2) <= 0.1 and flonger >= 3.05
                  and (vids["webm credit"]["frames"] or 0) > (vids["webm none"]["frames"] or 0) + 10
                  and all(ends[k]["violet"] >= 20 for k in ("credit", "webm credit"))
                  and all(ends[k]["violet"] == 0 for k in ("none", "webm none")), json.dumps(brief))
            a_on, a_off = vids["webm credit"].get("audio") or {}, vids["webm none"].get("audio") or {}
            check("Flip's WebM with music: the music fades out under the credit (full as it starts, under 30% at the"
                  " end); with None it plays full to the end",
                  bool(a_on) and bool(a_off) and a_on["before"] > 0.01 and a_on["early"] >= 0.7 * a_on["before"]
                  and a_on["late"] <= 0.3 * a_on["before"] and a_off["prior"] > 0.01 and a_off["late"] >= 0.7 * a_off["prior"],
                  json.dumps({"credit": a_on, "none": a_off}))
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    if part(6, "a see-through GIF: the line on a small rounded piece of the drawing's paper, the corners clear"):
        try:
            if "clear" not in pad_gifs:
                ctx, pg = pad(b, ana, CAT)
                pad_gifs["clear"], _ = export(pg, "pad", "#exportGif", "credit", "transparent")
                close_ctx(ctx, pg)
            fr, _d = gif_read(pad_gifs["clear"])
            end = read_frame(fr[-1], "#4c31c4")
            w, h, k, y0, y1 = geometry(fr[-1])
            mid_px = fr[-1].getpixel((w // 2, int(h - 56 * k)))
            check("its last frame: the line, the violet in it, on an opaque piece of the cream paper (opaque under"
                  " the line's middle; a third of the band or more), while the frame's corner stays see-through",
                  end["violet"] >= 20 and end["corner"] == 0 and end["band_opaque"] >= 0.33 and mid_px[3] == 255,
                  json.dumps({"end": end, "middle": mid_px}))
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    if part(7, "a PNG never: the same image with Credit or None"):
        try:
            ctx, pg = pad(b, ana, CAT)
            p_on, _ = export(pg, "pad", "#exportPng", "credit")
            p_off, _ = export(pg, "pad", "#exportPng", "none")
            close_ctx(ctx, pg)
            a, c = Image.open(io.BytesIO(p_on)).convert("RGBA"), Image.open(io.BytesIO(p_off)).convert("RGBA")
            check("the PNG with Credit is None's, pixel for pixel, at the drawing's own size",
                  a.size == c.size and ImageChops.difference(a, c).getbbox() is None
                  and read_frame(a, "#4c31c4")["violet"] == 0, json.dumps({"size": [a.size, c.size]}))
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    if part(8, "signed out: the line without the @name"):
        try:
            if "on" not in pad_gifs:
                ctx, pg = pad(b, ana, CAT)
                pad_gifs["on"], _ = export(pg, "pad", "#exportGif", "credit")
                close_ctx(ctx, pg)
            ctx, pg = pad(b, None, CAT)
            g_out, _ = export(pg, "pad", "#exportGif", "credit")
            close_ctx(ctx, pg)
            mine = read_frame(gif_read(pad_gifs["on"])[0][-1], "#4c31c4")
            theirs = read_frame(gif_read(g_out)[0][-1], "#4c31c4")
            check("signed out the GIF still ends with the line, narrower by \"· @ana\" (by a sixth of its width or"
                  " more)",
                  theirs["violet"] >= 20 and 0 < theirs["line"] <= mine["line"] * 0.84,
                  json.dumps({"signed in": mine["line"], "signed out": theirs["line"]}))
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    if part(9, "the ink on every paper, and the music's level"):
        try:
            ctx, pg = pad(b, None, None)
            papers = [CREAM, DARK, "#ffffff", "#000000", "#808080", "#7c5cff", "#ff0000", "#00ff00", "#0000ff",
                      "#ffd400", "#1e3a8a", "#f5a3c7", "#3a3a3a", "#c0c0c0"]
            inks = pg.evaluate("(ps) => ps.map(p => window.SkriblCredit.inks(p))", papers)
            curve = pg.evaluate("() => { const M = window.SkriblCredit.MS; return [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1].map(u => window.SkriblCredit.gain(u * M)); }")
            close_ctx(ctx, pg)
            rows = {p: [ratio(rgb(i["ink"]), rgb(p)), ratio(rgb(i["accent"]), rgb(p))] for p, i in zip(papers, inks)}
            said = {p: [round(r[0], 1), round(r[1], 1)] for p, r in rows.items()}
            check("on the cream it was mocked on, Blooby's ink and violet at 16.1:1 and 7.4:1; on the dark, the light"
                  " ink and violet at 16.9:1 and 10.1:1; on every other paper, a middling one too (Skribl's purple, a"
                  " pure red, a grey), the words 4.5:1 or more and the name 3:1 or more",
                  inks[0] == {"ink": "#14171d", "accent": "#4c31c4"} and said[CREAM] == [16.1, 7.4]
                  and inks[1] == {"ink": "#eef1f6", "accent": "#c1b2ff"} and said[DARK] == [16.9, 10.1]
                  and all(r[0] >= 4.5 and r[1] >= 3 for r in rows.values()), json.dumps(rows))
            check("the music's level: 1 at the ending's start, 0 at its end, never rising",
                  curve[0] == 1 and abs(curve[-1]) < 1e-9 and all(b2 <= a2 for a2, b2 in zip(curve, curve[1:])),
                  json.dumps(curve))
        except Exception as exc:  # noqa: BLE001
            stopped(9, exc)

    if part(10, "no page errors, no console errors and no CSP violations"):
        check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
              not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
