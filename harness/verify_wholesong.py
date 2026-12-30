#!/usr/bin/env python3
"""A WHOLE SONG (the owner, Dec 21: "20 sec loop is arbitrary to save room, but full song
seems cool"; "All yes", Dec 22, to https://claude.ai/artifact/QccVcCCekbMSWifWdBURTi;
FUTURE.md 6bf). What it holds, on a song of 1:04 made here, two different channels:

  choose  LENGTH'S THIRD CARD is the whole song, up to ten minutes. One tap: the song from
          its top to its end, cut clean, the strip across its whole box, Follow the music
          on, and the row, the line, the tiles and Hear say a song and not a loop. One Undo
          puts all of it back. Follow turned off by hand stays off, and says what happens
          then. What Skribl picks and Beats set are a loop's length still, a gift's tune too.
  small   KEPT SMALL, AND EXACT. A song goes squeezed, both channels, about a megabyte a
          minute; found again to the sample whatever a decoder puts before it, at any rate;
          never found in a song that merely starts with a click. A loop is a WAV as it was.
          Where nothing makes AAC an MP3 goes as the file it is.
  post    POSTED by its own sheet: what is sent, what the server says of it; its link and the
          feed play the song and not its lead, end with it, and never begin it again; a
          drawing it does not follow is drawn once and rests, its dot gone; a feed lets go of
          a song that is scrolled past.
  flip    A FLIP'S PAGES GO ROUND until the song is over, on its link and in the feed.
  again   OPENED AGAIN to change it is the whole song, and posted as it was it is the very
          same file; out of a draft too.
  file    A SAVED VIDEO is as long as the song, which plays once; a GIF keeps the hand's pace.
          A Flip's says Song under Loops.
  turns   A SHORT DRAWING DRAWS ITSELF AGAIN (the third pick): as many times as leave it no
          quicker than the hand drew it, each beginning on a bar and its lines on the beat,
          done a bar before the next; the row says how many and changes it, once is slowly
          all through. Each time starts on bare paper, a moment after the finished one has
          faded, its dot gone while it rests; the same on the Pad, its link, the feed and in
          a saved video, with paint and with a line recoloured. A line put somewhere is there
          in that one time alone. Only a short drawing, under a whole song.
  kind    ONE NOTHING CAN MAKE SMALL says so, and nothing is sent.
  server  WHAT THE SERVER TAKES of it, and the line it keeps for a listing.

WHOLESONG_PART=<part>[,<part>] runs those alone."""
import array
import gzip
import io
import json
import math
import re
import os
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT))
from assertions import make_check  # noqa: E402
import browsing  # noqa: E402
from soundtap import TAP  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
def threw(e):   # what it says and where it was, so one seen once can be found
    return f"{e.message} | " + " < ".join(re.sub(r"\?v=\w+", "", ln.strip()) for ln in (e.stack or "").splitlines()[1:5])


ONLY = {x.strip() for x in os.environ.get("WHOLESONG_PART", "").split(",") if x.strip()}
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
results = []
check = make_check(results)


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"WHOLESONG_PART={','.join(sorted(ONLY))}: part of the suite, not its run")

RATE, SECS = 16000, 64


def _wav(secs, rate=RATE, two=True):
    """A pulse on every beat at 120, over four notes out of tune with each other that climb a
    little all the way (so a moment is like no other near it), higher on the right."""
    n, out, ph = int(secs * rate), array.array("h"), [0.0, 0.0]
    sin, tau, parts = math.sin, 2 * math.pi, ((1, 0.1), (1.47, 0.08), (2.13, 0.07), (3.31, 0.06))
    for i in range(n):
        t = i / rate
        k, b = int(t / 0.5), t % 0.5
        hit = math.exp(-b * 24) * sin(tau * 90 * b) * (0.55 if k % 4 == 0 else 0.35) if b < 0.3 else 0.0
        for c in range(2 if two else 1):
            ph[c] += tau * ((180 if c == 0 else 260) + 3 * t) / rate
            x = ph[c]
            out.append(int((hit + sum(a * sin(x * m) for m, a in parts)) * 30000))
    buf = io.BytesIO()
    w = wave.open(buf, "wb")
    w.setnchannels(2 if two else 1); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(out.tobytes()); w.close()
    return buf.getvalue()


SONG = {"name": "Climbing.wav", "mimeType": "audio/wav", "buffer": _wav(SECS)}
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 900})
errs = []


def demo(name):
    return json.loads((DEMOS / f"{name}.json").read_text())


def pad(b, opts=PHONE, *, drawing="cat", song=SONG, ctx=None, path="/skribl-pad", heard=True):
    """The Pad with a drawing and the song, Skribl's pick on it, its beat heard."""
    ctx = ctx or b.new_context(**opts)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(threw(e)))
    pg.goto(BASE + path)
    pg.wait_for_function("() => typeof loadSkribl === 'function' && !!window.SkriblMusicFit")
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide(); }")
    if drawing:
        pg.evaluate("(d) => { loadSkribl(d, false); }", demo(drawing))
        pg.wait_for_function("() => strokes.length > 1")
    if song:
        pg.set_input_files("#musicInput", song)
        pg.wait_for_function("() => !!currentAudioBuffer && audioDuration > 60", timeout=30000)
        if heard:
            pg.wait_for_function("() => !!musicTempo", timeout=30000)
    return ctx, pg


def whole(pg, once=True):
    """Whole song, by its card. `once`: the cat drawn once, slowly, all the way
    through; left to itself it is short enough to draw itself again (turns)."""
    browsing.pad_drawer(pg, "music")
    if pg.evaluate("() => document.getElementById('musicDoorLength').hidden"):
        pg.click('#musicDoors .dp-tile[data-dp="length"]')
        pg.wait_for_timeout(350)
    pg.click("#musicWholeBtn")
    pg.wait_for_timeout(700)
    if once and pg.evaluate("() => typeof musicFollow !== 'undefined' && !!musicFollow"):
        pg.evaluate("() => { musicFollow.turns = 1; updateTrimUI(); syncMusicDrawer(); }")
        pg.wait_for_timeout(500)


SAYS = r"""() => { const t = (i) => { const e = document.getElementById(i); return e ? e.textContent.replace(/\s+/g, ' ').trim() : null; };
  return { row: t('musicBtnMeta'), line: t('musicPickText'), card: [t('musicWholeName'), t('musicWholeSub')], lit: [...document.querySelectorAll('#musicDoorLength .dp-choice[aria-pressed=true]')].map(e => e.id),
    pick: t('musicPickSub'), fit: t('musicFitSub'), tiles: [...document.querySelectorAll('#musicDoors .dp-tile')].map(e => e.lastElementChild.textContent), hear: t('previewLoopBtn'),
    follow: document.getElementById('musicInTimeOn') && document.getElementById('musicInTimeOn').getAttribute('aria-checked'), says: t('musicInTimeSub'),
    trim: [trimStart, trimEnd].map(v => +v.toFixed(3)), ms: loopCrossfadeMs, set: typeof musicFollow === 'undefined' ? undefined : musicFollow, long: typeof getPlaybackDuration === 'function' ? getPlaybackDuration() : null }; }"""

# Where a moment of the song is in what a page has, and how surely: the best match within
# 3 ms either way, as [share alike, thousandths of a second off], for each channel.
FIND = """async ([b64, moments, from, rate]) => { const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), X = new Int16Array(raw.buffer), B = window.__got || currentAudioBuffer, r = B.sampleRate, N = 2048, out = [];
  for (let c = 0; c < 2; c++) { const y = B.getChannelData(Math.min(c, B.numberOfChannels - 1)), at = (t) => { const p = t * r, i = Math.floor(p), f = p - i; return (y[i] || 0) * (1 - f) + (y[i + 1] || 0) * f; };
    moments.forEach((t0, k) => { let best = [-9, 0]; for (let d = -.003; d <= .003; d += 1 / 96000) { let u = 0, v = 0, w = 0; for (let i = 0; i < N; i += 2) { const p = X[(k * N + i) * 2 + c], q = at(from + t0 + i / rate + d); u += p * q; v += p * p; w += q * q; } const s = u / Math.sqrt(v * w || 1); if (s > best[0]) best = [+s.toFixed(3), +(d * 1000).toFixed(3)]; } out.push(best); }); }
  return out; }"""
MOMENTS = [0.6, 15.2, 40.3, 62.7]


def pieces():
    import base64
    w = wave.open(io.BytesIO(SONG["buffer"])); raw = w.readframes(w.getnframes())
    return base64.b64encode(b"".join(raw[int(t * RATE) * 4:(int(t * RATE) + 2048) * 4] for t in MOMENTS)).decode()


def exact(pg, start):
    return pg.evaluate(FIND, [pieces(), [int(t * RATE) / RATE for t in MOMENTS], start, RATE])


def alike(found):
    return bool(found) and all(s > 0.97 and abs(d) < 0.06 for s, d in found)


STATE = "{ currentAudioBuffer, trimStart, trimEnd, loopCrossfadeMs, cut: loopCutOnSilence, file: audioEl && audioEl._draftData }"
# Every long sound a page starts: where in its buffer, and what goes round.
STARTS = """(() => { const S = AudioBufferSourceNode.prototype.start; window.__starts = []; window.__decoded = 0; const D = BaseAudioContext.prototype.decodeAudioData; BaseAudioContext.prototype.decodeAudioData = function () { window.__decoded++; return D.apply(this, arguments); };
  AudioBufferSourceNode.prototype.start = function (w, o) { if (this.buffer && this.buffer.duration > 3) { window.__starts.push({ o: o || 0, from: this.loopStart, to: this.loopEnd, dur: this.buffer.duration, ch: this.buffer.numberOfChannels }); window.__got = this.buffer; } return S.apply(this, arguments); }; })();"""


def sent_by(pg):
    got = []
    pg.on("request", lambda q: got.append(q.post_data_buffer) if q.method == "POST" and q.url.rstrip("/").endswith("/api/skribls") else None)
    return got


def read(body):
    return json.loads(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body)


def post_it(pg, got, public=True):
    """Post by the sheet: (what was sent, the id it got)."""
    pg.click("#postBtn")
    pg.wait_for_timeout(500)
    if public and pg.evaluate("() => !!document.getElementById('postPublicInput') && !document.getElementById('postPublicInput').checked"):
        pg.evaluate("() => { const c = document.getElementById('postPublicInput'); c.checked = true; c.dispatchEvent(new Event('change', { bubbles: true })); }")
    with pg.expect_response(lambda r: r.request.method == "POST" and r.url.rstrip("/").endswith("/api/skribls"), timeout=30000) as rr:
        pg.click("#postSubmitBtn")
    r = rr.value
    return read(got[-1]), (r.json() or {}).get("id"), r.status


# The drawing as it stands, small: how much ink is in each of 80 by 60 squares, 0 to 1.
# On the Pad and its link the canvas is ink alone; in the feed its ground is under it.
PICTURE = """() => { window.__pic = (c) => { const k = document.createElement('canvas'); k.width = 80; k.height = 60; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage(c, 0, 0, 80, 60); const d = x.getImageData(0, 0, 80, 60).data, out = []; for (let i = 0; i < d.length; i += 4) out.push(+(d[i + 3] / 255).toFixed(2)); return out; };
window.__over = (c) => { const k = document.createElement('canvas'); k.width = 80; k.height = 60; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage(c, 0, 0, 80, 60); const d = x.getImageData(0, 0, 80, 60).data, out = []; for (let i = 0; i < d.length; i += 4) out.push(+((Math.abs(d[i] - d[0]) + Math.abs(d[i + 1] - d[1]) + Math.abs(d[i + 2] - d[2])) / 765).toFixed(3)); return [out, [d[0], d[1], d[2]]]; }; }"""


def ink(p):
    return round(sum(p), 1)


def differs(p, q):
    """How much of two pictures' ink is not the same."""
    return round(sum(abs(x - y) for x, y in zip(p, q)) / max(1, sum(p)), 3)


def apart(p, q):
    """The most any square of two pictures differs."""
    return round(max(abs(x - y) for x, y in zip(p, q)), 3)


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

    # ---------------------------------------------------------------- choose
    if part("choose"):
        print("\nCHOSEN")
        for name, opts in (("a phone", PHONE), ("a desk", DESK)):
            ctx, pg = pad(b, opts)
            browsing.pad_drawer(pg, "music")
            pg.click('#musicDoors .dp-tile[data-dp="length"]')
            pg.wait_for_timeout(400)
            was = pg.evaluate(SAYS)
            check(f"[{name}] Length offers the whole song, 1:04, beside a pick that is a loop's length",
                  was["card"] == ["Whole song", "1:04"] and was["trim"][1] - was["trim"][0] <= 20.01 and was["row"] == "Loops under the drawing · 1:04" and "beats" in was["pick"], json.dumps(was, ensure_ascii=False))
            whole(pg)
            now = pg.evaluate(SAYS)
            check(f"[{name}] one tap: the song from its top to its end, cut clean, and the drawing follows it for as long as it lasts",
                  now["trim"] == [0, SECS] and now["ms"] == 0 and now["follow"] == "true" and now["long"] == SECS * 1000 and now["lit"] == ["musicWholeBtn"], json.dumps(now, ensure_ascii=False))
            check(f"[{name}] ...and it says a song, not a loop: the row, the line, Length, Exact times and Hear",
                  now["row"] == "The whole song · 1:04" and now["line"] == "1:04 · the whole song · your drawing lasts as long" and now["tiles"][0] == "1:04"
                  and now["tiles"][3] == "0:00–1:04" and now["hear"].replace(" ", "") == "Hearthesong", json.dumps([now[k] for k in ("row", "line", "tiles", "hear")], ensure_ascii=False))
            box = pg.evaluate("() => { const v = document.getElementById('musicTimeline').dataset.view.split(' ').map(Number), w = document.getElementById('musicTlStage').clientWidth, X = (t) => (t - v[0]) / v[1] * w; return [X(0), w - X(audioDuration)].map(x => +x.toFixed(1)); }")
            check(f"[{name}] ...and the strip is the song from one edge to the other, but for each end's tab", box == [12, 12], json.dumps(box))
            pg.click("#musicUndo")
            pg.wait_for_timeout(700)
            back = pg.evaluate(SAYS)
            check(f"[{name}] one Undo puts back the loop, its smooth restart and the drawing's own pace",
                  back["trim"] == was["trim"] and back["ms"] == was["ms"] and not (back["set"] and not back["set"].get("off")) and back["row"] == was["row"] and back["hear"] == was["hear"],
                  json.dumps([back[k] for k in ("trim", "ms", "set", "row", "hear")], ensure_ascii=False))
            ctx.close()
        # Follow turned off by hand is left off, and it says what happens then.
        ctx, pg = pad(b)
        browsing.pad_drawer(pg, "music")
        pg.click("#musicInTimeOn"); pg.wait_for_timeout(250); pg.click("#musicInTimeOn"); pg.wait_for_timeout(250)
        whole(pg)
        off = pg.evaluate(SAYS)
        own = pg.evaluate("() => getPlaybackDuration(true)")
        check("Follow the music turned off by hand stays off: the line and its card say the song plays on and the drawing rests",
              off["follow"] == "false" and off["line"].endswith("plays on after your drawing") and off["says"] == "Your drawing keeps its own pace, then rests while the song plays on." and off["long"] == SECS * 1000, json.dumps(off, ensure_ascii=False))
        rest = pg.evaluate("() => { const tl = buildPlaybackTimeline(), z = tl[tl.length - 1]; return [!!z.rest, z.playT, tl[tl.length - 2].playT, !!tl.follows, !!tl.thru, nibOf(tl, tl.length - 1), !!nibOf(tl, tl.length - 2)]; }")
        check("...and its replay is drawn at the hand's own pace, then rests to the song's end with no dot on it", rest[0] and rest[1] == SECS * 1000 and abs(rest[2] - own) < 1 and not rest[3] and rest[4] and rest[5] is None and rest[6], json.dumps([rest, own]))
        # A piece of the song longer than a loop.
        pg.evaluate("() => { const g = document.getElementById('musicTimeline'); trimStart = 4; trimEnd = 44; updateTrimUI(); syncMusicDrawer(); }")
        pg.wait_for_timeout(300)
        bit = pg.evaluate(SAYS)
        check("a long piece of it plays under the drawing, and is not called the whole song", bit["row"] == "Plays under the drawing · 1:04" and "whole" not in bit["line"] and bit["line"].startswith("40s · 80 beats") and bit["tiles"][0] == "40s" and bit["lit"] != ["musicWholeBtn"], json.dumps(bit, ensure_ascii=False))
        # Back to a loop: Skribl's pick, and each count of Beats, within twenty seconds.
        pg.click('#musicDoors .dp-tile[data-dp="length"]') if pg.evaluate("() => document.getElementById('musicDoorLength').hidden") else None
        pg.wait_for_timeout(300)
        pg.click("#musicPickCard"); pg.wait_for_timeout(900)
        lens = [pg.evaluate("() => trimEnd - trimStart")]
        for n in pg.evaluate("() => [...document.querySelectorAll('#musicBeatsSeg button')].filter(b => !b.hidden).map(b => b.dataset.beats)"):
            pg.click(f'#musicBeatsSeg button[data-beats="{n}"]'); pg.wait_for_timeout(700)
            lens.append(pg.evaluate("() => trimEnd - trimStart"))
        check("Skribl's pick and every count of Beats are a loop's length still", len(lens) >= 4 and max(lens) <= 20.01, json.dumps([round(x, 2) for x in lens]))
        # Ten minutes at the most, whatever a file holds.
        far = pg.evaluate("() => { const d = audioDuration, was = [trimStart, trimEnd]; audioDuration = 754; trimStart = 0; trimEnd = 754; clampTrim(); const got = [trimEnd]; syncMusicDrawer(); got.push(document.getElementById('musicWholeName').textContent, document.getElementById('musicWholeSub').textContent); audioDuration = d; [trimStart, trimEnd] = was; updateTrimUI(); return got; }")
        check("past ten minutes it is the first ten", far == [600, "Longest piece", "the first 10:00"], json.dumps(far))
        ctx.close()
        ctx = b.new_context(**PHONE)
        pg = ctx.new_page()
        for path in ("/skribl-pad", "/flip"):
            pg.goto(BASE + path); pg.wait_for_function("() => !!document.getElementById('musicAddBtn')")
            add = pg.evaluate(r"() => [...document.querySelectorAll('#musicAddBtn .dz-title, #musicAddBtn .dz-hint')].map(e => e.textContent)")
            check(f"where a song is added it says whose song it is, once ({path})", add == ["Add music", "A song you made, or one you’re allowed to use", "MP3, WAV, M4A or OGG"], json.dumps(add, ensure_ascii=False))
        pg.goto(BASE + "/skribl-pad?compose=1&tune=1"); pg.wait_for_function("() => !!window.SkriblLoopTrim")
        check("a gift's tune is a loop's length at the most, as it was", pg.evaluate("() => [SkriblLoopTrim.MAX_LOOP_SECONDS, SkriblLoopTrim.LOOP_SECONDS]") == [20, 20])
        ctx.close()

    # ----------------------------------------------------------------- small
    if part("small"):
        print("\nKEPT SMALL, AND EXACT")
        ctx, pg = pad(b, DESK, heard=False)
        loop = pg.evaluate("async () => { trimStart = 3; trimEnd = 11; loopCrossfadeMs = 0; const s = " + STATE + ", PA = SkriblPostedAudio, r = await PA.ready(s), p = PA.posted(s); return [PA.isLong(s), r, p.dataUrl.slice(0, 15), +p.duration.toFixed(3)]; }")
        check("a loop is what it was: a WAV, at once, with nothing to wait for", loop == [False, None, "data:audio/wav;", 8], json.dumps(loop))
        got = pg.evaluate("async () => { trimStart = 0; trimEnd = audioDuration; const s = " + STATE + """, PA = SkriblPostedAudio, before = PA.posted(s), a = PA.ready(s), b2 = PA.ready(s), out = await a; const ab = await (await fetch(out.dataUrl)).arrayBuffer(), kb = Math.round(ab.byteLength / 1000);
          const d = await new OfflineAudioContext(2, 1, 44100).decodeAudioData(ab); window.__got = d; const at = SkriblHold.songAt(d); return { long: PA.isLong(s), before, once: a === b2, kept: PA.posted(s) === out, type: out.dataUrl.slice(0, 15), kb, dur: out.duration, ch: d.numberOfChannels, at, file: d.duration }; }""")
        found = exact(pg, got["at"])
        check("a whole song is squeezed: about a megabyte a minute, both its channels, asked for once", got["long"] and got["before"] is None and got["once"] and got["kept"] and got["type"] == "data:audio/mp4;" and 500 < got["kb"] < 1200 and got["ch"] == 2 and abs(got["dur"] - SECS) < 0.001, json.dumps(got))
        check("...and every moment of it is where it was, to a twentieth of a thousandth of a second, on both sides", alike(found), json.dumps(found))
        # Whatever a decoder puts before it (nothing, 1024 or 2112 samples, more), and at the rates a phone has.
        moved = pg.evaluate("""async () => { const d = window.__got, out = [];
          for (const [shift, rate] of [[0, 44100], [1024, 44100], [2112, 44100], [3000, 44100], [0, 48000], [1024, 48000], [0, 24000]]) {
            const o = new OfflineAudioContext(1, Math.ceil((30 + shift / 44100) * rate), rate), s = o.createBufferSource(); s.buffer = d; s.connect(o.destination); s.start(shift / 44100); const q = await o.startRendering();
            out.push([shift, rate, +((SkriblHold.songAt(q) - shift / 44100 - SkriblHold.songAt(d)) * 1000).toFixed(3)]); }
          return out; }""")
        check("the song is found wherever a decoder has moved it, to under a twentieth of a thousandth of a second", all(abs(m[2]) < 0.05 for m in moved), json.dumps(moved))
        plain = pg.evaluate("""() => { const mk = (f, rate = 44100) => { const q = new AudioBuffer({ length: rate * 24, numberOfChannels: 1, sampleRate: rate }), x = q.getChannelData(0); for (let i = 0; i < x.length; i++) x[i] = f(i / rate); return SkriblHold.songAt(q); };
          const tick = (at, hz, ms) => (t) => (t > at && t < at + ms / 1000 ? .9 * Math.sin(2 * Math.PI * hz * (t - at)) * Math.exp(-(t - at) * 400) : 0) + (t > .6 ? .3 * Math.sin(2 * Math.PI * 220 * t) : 0);
          return [SkriblHold.songAt(currentAudioBuffer), mk(() => 0), mk(t => .5 * Math.sin(2 * Math.PI * 3000 * t)), mk(tick(.1, 3000, 12)), mk(tick(.05, 1800, 30)), mk(tick(.02, 4000, 60))]; }""")
        check("it is never found in a song that is not one of these: a plain one, silence, a tone, a count-in's click", plain == [0] * 6, json.dumps(plain))
        way = pg.evaluate("async () => { const PA = SkriblPostedAudio, s = " + STATE + """, out = {}, was = AudioEncoder.isConfigSupported; trimEnd = audioDuration - 1; const t = Object.assign({}, s, { trimEnd });
          AudioEncoder.isConfigSupported = async (c) => ({ supported: /^mp4a/.test(c.codec) ? false : was.call(AudioEncoder, c) && true });
          out.mp3 = await PA.ready(Object.assign({}, t, { file: 'data:audio/mpeg;base64,AAAA' })); out.wav = ((await PA.ready(Object.assign({}, t, { file: 'data:audio/wav;base64,AAAA' }))) || {}).duration;
          AudioEncoder.isConfigSupported = async () => ({ supported: false }); out.none = await PA.ready(Object.assign({}, t, { trimEnd: trimEnd - 1, file: 'data:audio/wav;base64,AAAA' })); AudioEncoder.isConfigSupported = was;
          out.small = [PA.small('data:audio/mpeg;base64,' + 'A'.repeat(4e6)), PA.small('data:audio/wav;base64,' + 'A'.repeat(17e6)), PA.small(null)]; return out; }""")
        check("where nothing makes AAC an MP3 goes as the file it is, a WAV is squeezed as Opus, and with nothing at all nothing is made", way["mp3"] is None and abs((way["wav"] or 0) - (SECS - 1)) < 0.01 and way["none"] is None and way["small"] == [True, False, False], json.dumps(way))
        ctx.close()

    # ------------------------------------------------------------------ post
    if part("post"):
        print("\nPOSTED")
        EDGES = "() => { const e = __cap.edges(); return e.sound ? [+((e.last - e.first) / e.sr * 1000).toFixed(0), Math.round((e.n - e.last) / e.sr * 1000), e.gaps] : [0, 0, e.gaps]; }"
        ctx = b.new_context(bypass_csp=True, **DESK)
        ctx.add_init_script(TAP)
        ctx.add_init_script(STARTS)
        ctx, pg = pad(b, ctx=ctx)
        whole(pg)
        lines = pg.evaluate("() => buildPlaybackTimeline().map(p => p.playT)")
        got = sent_by(pg)
        body, sid, code = post_it(pg, got)
        m = body["frames"][0]["music"]
        check("posted by its own sheet: the song squeezed, where it starts and ends in itself, and where each line goes",
              code in (200, 201) and m["data"].startswith("data:audio/mp4;base64,") and len(m["data"]) < 1.7e6 and m["trimStart"] == 0 and abs(m["trimEnd"] - SECS) < 0.001 and m["crossfadeMs"] == 0
              and m["follow"]["ms"] == SECS * 1000 and len(m["follow"]["at"]) == 66 and m["tempo"]["bpm"] > 119, json.dumps({k: (v if k not in ("data", "follow") else len(str(v))) for k, v in m.items()}))
        # And one it does not follow: drawn once, then at rest under the song.
        pg.goto("about:blank"); pg.close()
        ctx, p2 = pad(b, ctx=ctx)
        whole(p2); p2.click("#musicInTimeOn"); p2.wait_for_timeout(200)
        got = sent_by(p2)
        body, rid, code = post_it(p2, got)
        f = body["frames"][0]["music"].get("follow")
        check("one the drawing does not follow says only how long the song is", code in (200, 201) and f == {"off": True, "ms": SECS * 1000}, json.dumps(f))
        p2.close()
        row = ctx.request.get(BASE + f"/s/{rid}").text()
        lp = ctx.new_page()
        lp.on("pageerror", lambda e: errs.append(threw(e)))
        for name, one, at in (("a drawing that follows it", sid, None), ("one that rests under it", rid, None)):
            lp.goto(BASE + "/s/" + one)
            lp.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !!currentAudioBuffer", timeout=20000)
            lp.wait_for_timeout(300)
            lp.click("#playerPlayBtn"); lp.wait_for_timeout(500)
            s = lp.evaluate("() => window.__starts[window.__starts.length - 1]")
            found = exact(lp, s["from"])
            check(f"[its link, {name}] what goes round is the song, not its lead, and every moment is where it was",
                  abs(s["to"] - s["from"] - SECS) < 0.001 and s["from"] > 0.4 and s["ch"] == 2 and s["o"] - s["from"] < 0.05 and alike(found), json.dumps([s, found]))
            lp.click("#playerPlayBtn")
            # The last two seconds, and what comes after them.
            lp.evaluate("(f) => __skriblPlayerSeek(f)", (SECS - 2) / SECS)
            lp.wait_for_timeout(200)
            nib = lp.evaluate("() => { const n = document.querySelector('.player-nib'); return n ? n.hidden : null; }")
            for _ in range(3):
                lp.evaluate("() => __cap.reset()")
                lp.click("#playerPlayBtn"); lp.wait_for_timeout(900)
                dot = lp.evaluate("() => { const n = document.querySelector('.player-nib'); return n ? n.hidden : null; }")
                lp.wait_for_timeout(2000)
                e = lp.evaluate(EDGES)
                if not e[2]:
                    break
                lp.evaluate("(f) => __skriblPlayerSeek(f)", (SECS - 2) / SECS); lp.wait_for_timeout(200)
            words = lp.evaluate("() => document.querySelector('.replay-line').innerText.replace(/\\s+/g, ' ')")
            check(f"[its link, {name}] the song ends with it and does not begin again", abs(e[0] - 1970) < 40 and e[1] > 600 and "Play" in lp.get_attribute("#playerPlayBtn", "aria-label"), json.dumps([e, lp.get_attribute("#playerPlayBtn", "aria-label")]))
            if one == rid:
                check("[its link, one that rests under it] it starts at the pace it was drawn, its dot gone while it rests", "watching at 1×" in words and "in time" not in words and dot is True, json.dumps([words, nib, dot], ensure_ascii=False))
        lp.close()
        fp = ctx.new_page()
        fp.on("pageerror", lambda e: errs.append(threw(e)))
        fp.goto(BASE + "/feed")
        for name, one in (("a drawing that follows it", sid), ("one that rests under it", rid)):
            fp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=one, timeout=20000)
            fp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); const m = p.el.parentElement.querySelector('[aria-label=Unmute]'); if (m) m.click(); window.__starts = []; p.play(); }", one)
            fp.wait_for_function("() => window.__starts.length > 0", timeout=20000)
            fp.wait_for_timeout(300)
            s, st = fp.evaluate("(id) => [window.__starts[window.__starts.length - 1], SkriblInline.find(id).state()]", one)
            found = exact(fp, s["from"])
            check(f"[the feed, {name}] it is as long as the song, and plays the song and not its lead, to the same moment",
                  st["totalMs"] == SECS * 1000 and abs(s["to"] - s["from"] - SECS) < 0.001 and s["from"] > 0.4 and alike(found) and abs(s["o"] - s["from"] - 0.03 - 0) < 1.5, json.dumps([st["totalMs"], s, found]))
            for _ in range(3):
                # (Its last play fades as it is paused: heard as the start of this one, it read 2,011 of 1,970 on a quiet machine and 2,057 on a busy one.)
                fp.evaluate("([id, ms]) => { const p = SkriblInline.find(id); p.pause(); p.seek(ms); }", [one, (SECS - 2) * 1000]); fp.wait_for_timeout(300)
                fp.evaluate("(id) => { __cap.reset(); SkriblInline.find(id).play(); }", one)
                fp.wait_for_timeout(2900)
                e = fp.evaluate(EDGES)
                if not e[2]:
                    break
            check(f"[the feed, {name}] the song ends with it and does not begin again", abs(e[0] - 1970) < 60 and e[1] > 600 and fp.evaluate("(id) => SkriblInline.find(id).state().state", one) == "paused", json.dumps(e))
        # The first of the two went back to rest when the second played: its song is let go, and read again when it plays.
        n = fp.evaluate("(id) => { const n = window.__decoded; window.__starts = []; SkriblInline.find(id).play(); return n; }", sid)
        fp.wait_for_function("() => window.__starts.length > 0", timeout=20000)
        check("a feed lets go of a whole song when its post goes back to rest, and reads it again when it plays", fp.evaluate("() => window.__decoded") == n + 1, json.dumps([n, fp.evaluate("() => window.__decoded")]))
        fp.close()
        ctx.close()

    # ------------------------------------------------------------------ flip
    if part("flip"):
        print("\nA FLIP'S PAGES GO ROUND")
        ctx = b.new_context(**DESK)
        ctx.add_init_script(STARTS)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(threw(e)))
        pg.goto(BASE + "/flip")
        pg.wait_for_function("() => typeof applyFlipDraftObject === 'function' && !!window.SkriblMusicDrawer")
        pg.evaluate("() => { window.SkriblHints && SkriblHints.hide(); }")
        page = lambda x: {"strokes": [{"x": x, "y": 40, "t": 0, "size": 9, "color": "#7c5cff", "start": True}, {"x": x, "y": 160, "t": 90, "size": 9, "color": "#7c5cff"}], "strokeGroups": [2]}  # noqa: E731
        pg.evaluate("(d) => applyFlipDraftObject(d)", {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 4, "canvasSize": {"cssWidth": 320, "cssHeight": 240, "dpr": 1}, "frames": [page(40 + 30 * i) for i in range(8)]})
        pg.set_input_files("#musicInput", SONG)
        pg.wait_for_function("() => !!currentAudioBuffer && audioDuration > 60 && !!musicTempo", timeout=30000)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(500)
        if pg.evaluate("() => document.getElementById('musicPanel').hidden"):
            pg.evaluate("() => document.getElementById('musicTab') && document.getElementById('musicTab').click()"); pg.wait_for_timeout(300)
        pg.evaluate("() => document.querySelector('#musicDoors .dp-tile[data-dp=\"length\"]').click()"); pg.wait_for_timeout(300)
        pg.evaluate("() => document.getElementById('musicWholeBtn').click()"); pg.wait_for_timeout(500)
        says = pg.evaluate("() => [document.getElementById('musicBtnMeta').textContent, document.getElementById('musicPickText').textContent, trimStart, trimEnd, loopCrossfadeMs]")
        check("Flip has the same card: the whole song, its pages going round under it", says == ["The whole song · 1:04", "1:04 · the whole song · your flip goes round under it", 0, SECS, 0], json.dumps(says, ensure_ascii=False))
        body = pg.evaluate("async () => { await songReady(); const p = buildSharePayload(), m = p.frames[0].music; return { kind: m.data.slice(0, 15), len: m.data.length, t: [m.trimStart, m.trimEnd], follow: m.follow }; }")
        check("a Flip's post carries it small too, and how long it is", body["kind"] == "data:audio/mp4;" and body["len"] < 1.7e6 and body["t"] == [0, SECS] and body["follow"] == {"ms": SECS * 1000}, json.dumps(body))
        turns = pg.evaluate("""() => { exFrom = 1; exTo = 0; syncExportOptions(); const row = () => [[...document.querySelectorAll('#exportLoopsSeg button')].filter(b => !b.hidden).map(b => b.textContent + (b.classList.contains('on') ? '*' : '')).join(' '), document.getElementById('exportLoopsNote').textContent, exTurns()];
          const a = row(); document.querySelector('#exportLoopsSeg [data-loops="1"]').click(); const c = row(); document.querySelector('#exportLoopsSeg [data-loops="song"]').click(); const d = row(); trimEnd = 8; syncExportOptions(); const e = row(); trimEnd = audioDuration; return [a, c, d, e]; }""")
        check("a Flip's video says Song under Loops while it has one, lit until a number is picked", turns[0] == ["1 2 3 Song*", "As long as its song · 1:04", 32] and turns[1][0] == "1* 2 3 Song" and turns[1][2] == 1 and turns[2] == turns[0] and turns[3][0].count("Song") == 0, json.dumps(turns, ensure_ascii=False))
        # Heard round: two seconds of pages under five of song, by hand, so nobody waits a minute.
        w5 = "data:audio/wav;base64," + __import__("base64").b64encode(_wav(5, 8000, False)).decode()
        doc = {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 4, "title": "Goes round, verify_wholesong", "caption": "", "visibility": "public", "canvasSize": {"cssWidth": 320, "cssHeight": 240, "dpr": 1},
               "frames": [dict(page(40 + 30 * i), background={"color": "#ffffff"}, photo=None, music=None) for i in range(8)]}
        doc["frames"][0]["music"] = {"data": w5, "name": "five.wav", "trimStart": 0, "trimEnd": 5, "crossfadeMs": 0, "follow": {"ms": 5000}}
        r = pg.evaluate("async (d) => { const q = await fetch(window.SKRIBL_API_BASE || '/api/skribls', { method: 'POST', headers: skriblPostHeaders(), body: JSON.stringify(d) }); return [q.status, await q.json()]; }", doc)
        fid = r[1].get("id")
        check("...and the server takes it", r[0] in (200, 201) and bool(fid), json.dumps(r)[:200])
        lp = ctx.new_page()
        lp.on("pageerror", lambda e: errs.append(threw(e)))
        lp.goto(BASE + "/s/" + fid)
        lp.wait_for_function("() => !!currentAudioBuffer && !!window.__skriblPlayerPage", timeout=20000)
        lp.wait_for_timeout(300)
        WATCH = "async (over) => { const t0 = performance.now(), seen = []; let last = null; while (!over()) { const p = window.__page(); if (p !== last) seen.push(last = p); if (performance.now() - t0 > 12000) break; await new Promise(r => requestAnimationFrame(r)); } return [Math.round(performance.now() - t0), seen]; }"
        lp.evaluate("() => { window.__page = () => __skriblPlayerPage(); document.getElementById('playerPlayBtn').click(); }")
        lp.wait_for_timeout(100)
        t = lp.evaluate("(" + WATCH + ")(() => document.getElementById('playerPlayBtn').getAttribute('aria-label') === 'Play')")
        check("[its link] its pages go round three times, until the song is over and the round it ends in is done, and it rests on its last", abs(t[0] - 5900) < 350 and t[1][-1] == 7 and "".join(map(str, t[1])).count("01234567") >= 2 and len(t[1]) >= 22, json.dumps(t))
        lp.goto(BASE + "/feed")
        lp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=fid, timeout=20000)
        t = lp.evaluate("""async (id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); let done = 0, t0; p.el.addEventListener('skribl:ended', () => { done = performance.now(); }); p.play(); while (p.state().state !== 'playing') await new Promise(r => setTimeout(r, 20)); t0 = performance.now();
          const laps = []; let was = -1; while (!done && performance.now() - t0 < 12000) { const e = p.state().elapsedMs; if (e < was - 500) laps.push(Math.round(performance.now() - t0)); was = e; await new Promise(r => requestAnimationFrame(r)); } return [Math.round(done - t0), laps, p.state().state]; }""", fid)
        check("[the feed] ...and there", abs(t[0] - 6000) < 350 and len(t[1]) == 2 and t[2] == "paused", json.dumps(t))
        ctx.close()

    # ----------------------------------------------------------------- again
    if part("again"):
        print("\nOPENED AGAIN")
        ctx, pg = pad(b, DESK)
        whole(pg)
        got = sent_by(pg)
        first, sid, code = post_it(pg, got, public=False)
        was = first["frames"][0]["music"]
        kept = pg.evaluate("(id) => fetch((window.SKRIBL_API_BASE || '/api/skribls') + '/' + id).then(r => r.json())", sid)
        pg.close()
        d = kept["skribl"]
        d["frames"][0]["music"]["data"] = was["data"]
        ctx.close()
        ctx = b.new_context(**DESK)
        for name in ("a post", "a draft of one"):
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(threw(e)))
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => typeof loadSkribl === 'function' && !!window.SkriblMusicFit")
            pg.evaluate("(d) => { window.SkriblHints && SkriblHints.hide(); loadSkribl(d, false); }", d)
            pg.wait_for_function("() => !!currentAudioBuffer && strokes.length > 1", timeout=20000)
            pg.wait_for_timeout(500)
            browsing.pad_drawer(pg, "music"); pg.wait_for_timeout(300)
            now = pg.evaluate(SAYS)
            found = exact(pg, 0)
            check(f"[{name}] opened again it is the whole song and nothing before it, followed as it was", now["trim"] == [0, SECS] and now["row"] == "The whole song · 1:04" and "whole song" in now["line"] and now["follow"] == "true" and now["long"] == SECS * 1000 and alike(found), json.dumps([now, found], ensure_ascii=False))
            pg.wait_for_function("() => !!musicTempo", timeout=20000)
            same = pg.evaluate("async () => { const s = " + STATE + ", PA = SkriblPostedAudio, n = AudioEncoder.prototype.encode; let made = 0; AudioEncoder.prototype.encode = function () { made++; return n.apply(this, arguments); }; const o = await PA.ready(s); AudioEncoder.prototype.encode = n; return [made, o && o.dataUrl.length, o && o.dataUrl === audioEl._draftData]; }")
            check(f"[{name}] ...and posted as it is, it is the very same file, made once", same == [0, len(was["data"]), True], json.dumps(same))
            if name == "a post":
                d = pg.evaluate("() => serializeSkribl()")
                # A shorter piece: made afresh where the browser makes AAC, and here the same
                # file with its stretch said beside it, counted from the song and not its lead.
                bit = pg.evaluate("""async (d) => { trimStart = 2; trimEnd = 40; const s = """ + STATE + """, o = await SkriblPostedAudio.ready(s); if (o) return { afresh: +o.duration.toFixed(2) }; const p = JSON.parse(JSON.stringify(d)), m = p.frames[0].music;
                  Object.assign(m, { trimStart: 2, trimEnd: 40, follow: { off: true, ms: 38000 } }); p.title = 'A piece of it'; p.visibility = 'public'; const q = await fetch(window.SKRIBL_API_BASE || '/api/skribls', { method: 'POST', headers: skriblPostHeaders(), body: JSON.stringify(p) }); return { id: (await q.json()).id, small: SkriblPostedAudio.small(audioEl._draftData) }; }""", d)
                if bit.get("afresh"):
                    check("...a shorter piece of it is made afresh", bit["afresh"] == 38, json.dumps(bit))
                else:
                    lp = ctx.new_page()
                    lp.add_init_script(STARTS)
                    lp.goto(BASE + "/s/" + bit["id"])
                    lp.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !!currentAudioBuffer", timeout=20000)
                    lp.click("#playerPlayBtn"); lp.wait_for_timeout(600)
                    s = lp.evaluate("() => window.__starts[window.__starts.length - 1]")
                    on = exact(lp, s["from"] - 2)
                    lp.goto(BASE + "/feed")
                    lp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=bit["id"], timeout=20000)
                    lp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); window.__starts = []; p.play(); }", bit["id"])
                    lp.wait_for_function("() => window.__starts.length > 0", timeout=20000)
                    f = lp.evaluate("() => window.__starts[window.__starts.length - 1]")
                    check("...a shorter piece of it goes as that file with its stretch beside it, and a link and the feed play that stretch and no more",
                          bit["small"] and abs(s["to"] - s["from"] - 38) < 0.001 and alike(on) and abs(f["from"] - s["from"]) < 0.002 and abs(f["to"] - s["to"]) < 0.002, json.dumps([bit, s, f, on]))
                    lp.close()
            pg.close()
        ctx.close()

    # ------------------------------------------------------------------ file
    if part("file"):
        print("\nA SAVED FILE")
        ctx, pg = pad(b, DESK)
        whole(pg)
        # The encoder stood in for (this browser has no H.264): what it was asked for.
        FILM = """async () => { window.SkriblCredit = null; const M = window.SkriblMp4, was = [M.prepare, M.aacSupported, M.encode]; M.prepare = async (w, h) => ({ w: w - w % 2, h: h - h % 2 }); M.aacSupported = async () => true;
          const done = new Promise(ok => { M.encode = async (o) => { const c = o.audio && o.audio.getChannelData(0); ok({ secs: o.durationSec, once: !!o.once, len: o.audio && o.audio.length / o.audio.sampleRate, ch: o.audio && o.audio.numberOfChannels, made: !!(o.audio && o.audio instanceof AudioBuffer), first: c ? c.buffer === currentAudioBuffer.getChannelData(0).buffer : null }); return new ArrayBuffer(8); }; });
          """ + browsing.MAKE_VIDEO + """; const r = await Promise.race([done, new Promise(r => setTimeout(() => r('late'), 12000))]); [M.prepare, M.aacSupported, M.encode] = was; return r; }"""
        on = pg.evaluate(FILM)
        check("a saved video is as long as the song, which plays once, both its channels, read where it is", on != "late" and abs(on["secs"] - SECS) < 0.034 and on["once"] and abs(on["len"] - SECS) < 0.001 and on["ch"] == 2 and not on["made"], json.dumps(on))
        pg.wait_for_timeout(300)
        pg.evaluate("() => { trimStart = 0; trimEnd = 8; updateTrimUI(); musicFollow = { near: 100 }; }")
        loop = pg.evaluate(FILM)
        check("...and one on a loop is what it was: the loop, round and round", loop != "late" and not loop["once"] and abs(loop["len"] - 8) < 0.01 and loop["made"], json.dumps(loop))
        pg.wait_for_timeout(300)
        # The song really goes once, and what is after it is silence: through the real tiling, its encoder stood in for.
        tail = pg.evaluate("""async () => { const got = [], E = window.AudioEncoder, V = window.VideoEncoder, F = window.VideoFrame; class A { constructor() { this.encodeQueueSize = 0; } configure() {} encode(d) { const x = new Float32Array(d.numberOfFrames); d.copyTo(x, { planeIndex: 0, format: 'f32-planar' }); let m = 0; for (const v of x) m = Math.max(m, Math.abs(v)); got.push([d.timestamp / 1e6, m]); } async flush() {} close() {} }
          class N { constructor() { this.encodeQueueSize = 0; } configure(c) { window.__rate = c.bitrate; } encode() {} async flush() {} close() {} } window.AudioEncoder = A; window.VideoEncoder = N; window.VideoFrame = class { close() {} };
          const buf = new AudioBuffer({ length: 48000, numberOfChannels: 1, sampleRate: 48000 }); buf.getChannelData(0).fill(.5); const MM = { Muxer: class { constructor() { this.target = { buffer: 1 }; } addAudioChunk() {} addVideoChunk() {} finalize() {} }, ArrayBufferTarget: class {} };
          const ask = async (once, secs) => { got.length = 0; await SkriblMp4.encode({ ready: { MM, w: 2, h: 2, avcCodec: 'x' }, canvas: document.createElement('canvas'), durationSec: secs, audio: buf, once, drawFrame() {}, aborted: () => false, progress() {} }); return [Math.max(...got.filter(g => g[0] < .9).map(g => g[1])), Math.max(...got.filter(g => g[0] > 1.05).map(g => g[1])), window.__rate]; };
          const out = [await ask(true, 2), await ask(false, 2)]; await ask(true, .05); const r = [2, 210, 600].map(s => Math.round(6e6 * Math.max(1 / 3, Math.min(1, 90 / s)))); window.AudioEncoder = E; window.VideoEncoder = V; window.VideoFrame = F; return [out, r]; }""")
        check("...the song once and then silence, where a loop goes round; and past a minute and a half a video is made lighter", tail[0][0][:2] == [0.5, 0] and tail[0][1][:2] == [0.5, 0.5] and tail[1] == [6000000, 2571429, 2000000], json.dumps(tail))
        whole(pg)
        gif = pg.evaluate("async () => { const was = window.skriblLoadVendor; let n = 0; window.skriblLoadVendor = async () => {}; window.gifenc = { GIFEncoder: () => ({ writeFrame() { n++; }, finish() {}, bytes: () => new Uint8Array(4), bytesView: () => new Uint8Array(4) }), quantize: () => [[0, 0, 0]], applyPalette: () => new Uint8Array(4) }; document.getElementById('exportGif').click(); const t = performance.now(); let k = -1; while (performance.now() - t < 20000) { await new Promise(r => setTimeout(r, 300)); if (n && n === k) break; k = n; } window.skriblLoadVendor = was; return n / 15; }")
        check("a GIF has no sound, so it keeps the hand's own pace", 12 < gif < 16, f"{gif:.1f}s of it")
        ctx.close()

    # ----------------------------------------------------------------- turns
    if part("turns"):
        print("\nA SHORT DRAWING DRAWS ITSELF AGAIN")
        ROW = """() => { const t = i => document.getElementById(i), tl = buildPlaybackTimeline(); return { shown: !t('musicInTimeTimesRow').hidden, lbl: t('musicInTimeTimesLbl').textContent, n: t('musicInTimeTimes').textContent, less: t('musicInTimeFewer').disabled, more: t('musicInTimeAgain').disabled,
          turns: (tl.turns || []).map(q => q.t), end: tl[tl.length - 1].playT, entries: tl.length, set: musicFollow && musicFollow.turns || null, blocks: document.getElementById('musicTimeline')._painted.marks.length, line: t('musicPickText').textContent.replace(/\\s+/g, ' ').trim() }; }"""
        ctx, pg = pad(b)
        whole(pg, once=False)
        row = pg.evaluate(ROW)
        at = pg.evaluate("() => { const f = padFollowKept().follow; return f.at; }")
        L = pg.evaluate("() => strokes.filter((p, i) => !i || p.start).length")
        starts = [at[2 * k * L] for k in range(len(at) // 2 // L)]
        lasts = [at[2 * (k + 1) * L - 1] for k in range(len(starts))]
        tempo = pg.evaluate("() => [60000 / musicTempo.bpm, musicTempo.phase * 1000]")          # as heard, in ms
        q = tempo[0] / 4
        grid = max(abs((t - tempo[1]) / q - round((t - tempo[1]) / q)) * q for t in at[2::2])
        X = pg.evaluate("() => { const r = document.getElementById('musicTlCanvas').getBoundingClientRect(), v = document.getElementById('musicTimeline').dataset.view.split(' ').map(Number); return document.getElementById('musicTimeline')._painted.marks.map(m => m[0] / r.width * v[1] + v[0]); }")
        each = [sum(1 for x in X if 16 * k - 0.3 <= x < 16 * (k + 1) - 0.3) for k in range(4)]
        check("a short drawing under a whole song draws itself again: the row says four times, each from a bar, and it is as long as the song",
              row["shown"] and (row["lbl"], row["n"]) == ("Draws itself", "4 times") and all(abs(p - q) < 60 for p, q in zip(row["turns"], [16000, 32000, 48000])) and len(row["turns"]) == 3 and row["end"] == SECS * 1000 and len(at) == 8 * L,
              json.dumps([row, starts]))
        check("...its lines on the beat in every one of them, and done a bar before the next begins, to be looked at", grid < 4 and all(abs(s / 2000 - round(s / 2000)) * 2000 < 60 for s in starts)
              and all(1900 <= n - z <= 2600 for z, n in zip(lasts, starts[1:] + [SECS * 1000])) and all(p <= q for p, q in zip(at, at[1:])), json.dumps([round(grid, 2), starts, lasts]))
        check("...and all of them are in the strip, the words as they were", all(n > 0.7 * L for n in each) and "your drawing lasts as long" in row["line"], json.dumps([each, L, row["line"]]))
        pg.click("#musicInTimeAgain"); pg.wait_for_timeout(700)
        five = pg.evaluate(ROW)
        for _ in range(12):
            if pg.is_disabled("#musicInTimeAgain"):
                break
            pg.click("#musicInTimeAgain"); pg.wait_for_timeout(60)
        most = pg.evaluate(ROW)
        pg.evaluate("() => { musicFollow.turns = 2; updateTrimUI(); syncMusicDrawer(); }"); pg.wait_for_timeout(300)
        pg.click("#musicInTimeFewer"); pg.wait_for_timeout(500)
        one = pg.evaluate(ROW)
        check("plus and minus change how many: five, then as many as leave it half as long as it was drawn; once is slowly, all the way through",
              five["n"] == "5 times" and len(five["turns"]) == 4 and most["more"] and 6 <= int(most["n"].split()[0]) <= 8 and one["n"] == "1 time" and one["less"] and one["turns"] == [] and one["end"] == SECS * 1000 and one["entries"] <= row["entries"] // 4 + 2 and one["shown"],
              json.dumps([five["n"], five["turns"], most["n"], one["n"], one["turns"], one["entries"], row["entries"]]))
        pg.click("#musicUndo"); pg.wait_for_timeout(500)
        back = pg.evaluate(ROW)
        check("Undo puts it back", back["n"] == "2 times" and len(back["turns"]) == 1, json.dumps([back["n"], back["turns"]]))
        # Only a short drawing, and only under a song.
        pg.evaluate("() => { trimStart = 0; trimEnd = 16; musicFollow = { near: 100 }; updateTrimUI(); syncMusicDrawer(); }"); pg.wait_for_timeout(500)
        loop = pg.evaluate(ROW)
        pg.evaluate("(d) => loadSkribl(d, false)", demo("scene")); pg.wait_for_timeout(600)
        pg.set_input_files("#musicInput", SONG); pg.wait_for_function("() => !!currentAudioBuffer && audioDuration > 60 && !!musicTempo", timeout=30000)
        whole(pg, once=False)
        own = pg.evaluate("() => getPlaybackDuration(true) / 1000")
        long_ = pg.evaluate(ROW)
        check("a loop's drawing is drawn once, as it was; and so is one with no room for two at its own pace", not loop["shown"] and loop["turns"] == [] and (long_["turns"] == [] and not long_["shown"]) == (own > 28), json.dumps([loop["shown"], round(own, 1), long_["shown"], long_["turns"]]))
        ctx.close()

        # WHAT SHOWS, on the Pad: seeks to each moment of the replay, the same moment of the first time and the third beside each other.
        def surface(kind, sid=None, got=None):
            """(show(ms) -> what is on the screen there, close)."""
            if kind == "pad":
                pg.evaluate(PICTURE)
                pg.evaluate("() => { if (!playing) playBtn.click(); }"); pg.wait_for_function("() => playing", timeout=6000); pg.wait_for_timeout(200)
                return lambda ms: pg.evaluate("async (ms) => { editorSeek(ms / playTotal); playPaused = true; for (let i = 0; i < 400 && seekRacing(); i++) await new Promise(r => setTimeout(r, 10)); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return { pic: __pic(canvas), a: canvas.style.opacity === '' ? 1 : +canvas.style.opacity, dot: !!editorNib && !editorNib.hidden }; }", ms)
            if kind == "link":
                lp.evaluate(PICTURE)
                return lambda ms: lp.evaluate("async (f) => { await __skriblPlayerSeek(f); await new Promise(r => requestAnimationFrame(r)); const n = document.querySelector('.player-nib'); return { pic: __pic(canvas), a: canvas.style.opacity === '' ? 1 : +canvas.style.opacity, dot: !!n && !n.hidden }; }", ms / (SECS * 1000))
            fp.evaluate(PICTURE)
            return lambda ms: fp.evaluate("async ([id, ms]) => { const p = SkriblInline.find(id); p.seek(ms); await new Promise(r => setTimeout(r, 90)); const [pic, ground] = __over(p.el.querySelector('canvas')); return { pic, a: null, ground }; }", [sid, ms])

        ctx, pg = pad(b, DESK)
        whole(pg, once=False)
        turns = pg.evaluate("() => buildPlaybackTimeline().turns.map(q => q.t)")
        show = surface("pad")
        U = 6000
        shot = {ms: show(ms) for ms in (U, turns[1] + U, turns[1] - 600, turns[1] - 200, turns[1] + 30, turns[2] - 200, SECS * 1000 - 200, U)}
        full = ink(shot[turns[1] - 600]["pic"])
        check("on the Pad the third time is the first over again, a moment into it", apart(shot[U]["pic"], shot[turns[1] + U]["pic"]) < 0.02 and shot[U]["dot"] and shot[turns[1] + U]["dot"] and 0.2 * full < ink(shot[U]["pic"]) < 0.9 * full, json.dumps([apart(shot[U]["pic"], shot[turns[1] + U]["pic"]), ink(shot[U]["pic"]), full]))
        check("...the finished drawing whole and at rest before it, its dot gone; then fading; then bare paper and the first of the new one",
              shot[turns[1] - 600]["a"] == 1 and not shot[turns[1] - 600]["dot"] and abs(ink(shot[turns[1] - 200]["pic"]) - full) < 0.2 and 0.35 < shot[turns[1] - 200]["a"] < 0.65 and shot[turns[1] + 30]["a"] == 1 and ink(shot[turns[1] + 30]["pic"]) < 0.03 * full,
              json.dumps([shot[turns[1] - 600]["dot"], shot[turns[1] - 200]["a"], shot[turns[1] + 30]["a"], ink(shot[turns[1] + 30]["pic"]), full]))
        check("...and at the song's end it is the finished drawing", abs(ink(shot[SECS * 1000 - 200]["pic"]) - full) < 0.2 and shot[SECS * 1000 - 200]["a"] == 1)
        show(turns[0] - 100)
        pg.evaluate("() => { playPaused = false; stopPlayback(); }"); pg.wait_for_timeout(300)
        check("stopped while it is fading, the drawing is itself again", pg.evaluate("() => canvas.style.opacity") == "" and abs(ink(pg.evaluate("() => __pic(canvas)")) - full) < 0.2)
        # As it plays by itself, over one of those moments: read on every frame.
        pg.evaluate("() => { audioEl && (window.__was = musicEnabled, musicEnabled = true); }")
        run = pg.evaluate("""async ([from, to]) => { playBtn.click(); await new Promise(r => setTimeout(r, 300)); editorSeek(from / playTotal); const out = []; await new Promise(res => { const f = () => { const t = Math.min(playTotal, (performance.now() - playStart) * replayRate); out.push([Math.round(t), canvas.style.opacity === '' ? 1 : +canvas.style.opacity, playIndex]); if (t < to && playing) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); }); stopPlayback(); return out; }""", [turns[0] - 700, turns[0] + 500])
        # (HOW MUCH OF IT THERE IS, AT EACH FRAME, IS FOR ITS OWN MOMENT: one between the frame before and now, however long that one was. Judged by its step from
        #  the one before, a page held up a seventh of a second was "a hop", and main was red for it once, Dec 29. The fade is even, over the last 400 ms.)
        due = lambda t: max(0, min(1, (turns[0] - t) / 400)) if t < turns[0] else 1  # noqa: E731
        off = [max(0, due(t) - a, a - due(was)) if t < turns[0] else 0 for (was, _a, _i), (t, a, _j) in zip(run, run[1:]) if t > turns[0] - 400]
        after = [(t, a, i) for t, a, i in run if t > turns[0] + 30]
        check("played through, it fades a little on every frame and is whole again with the new first line: nothing hops", len(off) >= 6 and max(off) < 0.05 and after and all(a == 1 for t, a, i in after) and after[-1][2] > pg.evaluate("() => strokes.length"),
              json.dumps([len(run), round(max(off or [9]), 3), [r for r in run if turns[0] - 400 < r[0] < turns[0] + 30], after[:2], after[-1:]]))

        # POSTED: its link, the feed, and the line a listing keeps.
        got = sent_by(pg)
        body, sid, code = post_it(pg, got)
        f = body["frames"][0]["music"]["follow"]
        line = pg.evaluate("(id) => fetch('/api/skribls?limit=50').then(r => r.json()).then(d => (d.items || []).find(x => x.id === id))", sid) or {}
        ln = line.get("line") or {}
        shape = ln.get("shape") or ""
        q = [shape[i * len(shape) // 4:(i + 1) * len(shape) // 4] for i in range(4)] if shape else []
        check("posted, it says every line four times over, and the server's line for it is as long as the song, in time, and has the drawing in it four times",
              code in (200, 201) and len(f["at"]) == 8 * L and f["ms"] == SECS * 1000 and ln.get("play") == SECS * 1000 and ln.get("intime") is True and len(q) == 4 and all(sum(int(c, 36) for c in x) > 40 for x in q), json.dumps([code, len(f["at"]), {k: v for k, v in ln.items()}]))
        lp = ctx.new_page(); lp.on("pageerror", lambda e: errs.append(threw(e)))
        lp.goto(BASE + "/s/" + sid); lp.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !!window.__skriblPlayerSeek", timeout=20000); lp.wait_for_timeout(500)
        times = [lp.evaluate("() => buildPlaybackTimeline().map(p => p.playT)"), pg.evaluate("() => buildPlaybackTimeline().map(p => p.playT)")]
        show = surface("link")
        ls = {ms: show(ms) for ms in (U, turns[1] + U, turns[1] - 600, turns[1] - 200, turns[1] + 30, turns[0] + U)}
        check("[its link] every point where the Pad had it, and the same pictures: again, whole, fading, bare", times[0] == times[1] and all(apart(ls[ms]["pic"], shot[ms]["pic"]) < 0.06 for ms in (U, turns[1] + U, turns[1] - 600)) and 0.35 < ls[turns[1] - 200]["a"] < 0.65 and not ls[turns[1] - 600]["dot"] and ink(ls[turns[1] + 30]["pic"]) < 0.03 * full and ls[turns[1] + 30]["a"] == 1,
              json.dumps([times[0] == times[1], [apart(ls[ms]["pic"], shot[ms]["pic"]) for ms in (U, turns[1] + U, turns[1] - 600)], ls[turns[1] - 200]["a"], ls[turns[1] - 600]["dot"], ink(ls[turns[1] + 30]["pic"])]))
        fp = ctx.new_page(); fp.on("pageerror", lambda e: errs.append(threw(e)))
        fp.goto(BASE + "/feed"); fp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=sid, timeout=20000)
        fp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); p.play(); }", sid)
        fp.wait_for_function("(id) => SkriblInline.find(id).state().state === 'playing'", arg=sid, timeout=20000)
        fp.evaluate("(id) => SkriblInline.find(id).pause()", sid)
        show = surface("feed", sid)
        fs = {ms: show(ms) for ms in (U, turns[1] + U, turns[1] - 600, turns[1] - 200, turns[1] + 30)}
        whole_, faded, bare = (ink(fs[turns[1] + d]["pic"]) for d in (-600, -200, 30))
        check("[the feed] the third time is the first over again; the finished drawing fades over its own ground, which stays; then bare", apart(fs[U]["pic"], fs[turns[1] + U]["pic"]) < 0.02 and 0.3 * whole_ < faded < 0.7 * whole_ and bare < 0.04 * whole_ and len({tuple(v["ground"]) for v in fs.values()}) == 1,
              json.dumps([apart(fs[U]["pic"], fs[turns[1] + U]["pic"]), whole_, faded, bare, [v["ground"] for v in fs.values()]]))
        fp.close(); lp.close()

        # A SAVED VIDEO: its own frames, the encoder stood in for.
        FRAMES = """async (at) => { window.SkriblCredit = null; const M = window.SkriblMp4, was = [M.prepare, M.aacSupported, M.encode]; M.prepare = async (w, h) => ({ w: w - w % 2, h: h - h % 2 }); M.aacSupported = async () => true;
          const done = new Promise(ok => { M.encode = async (o) => { const out = [], want = at.map(ms => Math.round(ms * 30 / 1000)), n = Math.ceil(o.durationSec * 30); for (let f = 0; f < n; f++) { o.drawFrame(f, f === n - 1); if (want.includes(f)) { const [pic, ground] = __over(o.canvas); out.push({ pic, ground }); } if (f % 300 === 0) await new Promise(r => setTimeout(r)); } ok({ n, out }); return new ArrayBuffer(8); }; });
          """ + browsing.MAKE_VIDEO + """; const r = await Promise.race([done, new Promise(r => setTimeout(() => r('late'), 40000))]); [M.prepare, M.aacSupported, M.encode] = was; return r; }"""
        want = [U, turns[1] - 600, turns[1] - 200, turns[1] + 67, turns[1] + U]
        film = pg.evaluate(FRAMES, want)
        v = film["out"] if film != "late" else []
        w2, f2, b2 = (ink(v[i]["pic"]) for i in (1, 2, 3)) if len(v) == 5 else (0, 0, 9)
        check("a saved video draws it again as the screen does: the same picture, whole, fading, bare", len(v) == 5 and film["n"] == SECS * 30 and differs(v[0]["pic"], v[4]["pic"]) < 0.02 and 0.3 * w2 < f2 < 0.75 * w2 and b2 < 0.05 * w2 and len({tuple(x["ground"]) for x in v}) == 1, json.dumps([film if film == "late" else film["n"], len(v), differs(v[0]["pic"], v[4]["pic"]) if len(v) == 5 else None, w2, f2, b2]))
        pg.wait_for_timeout(300)

        # A line put somewhere in the third time is there, and only there.
        pg.evaluate("() => { padDrawer.takeLine(null); musicFollow = { near: 100 }; updateTrimUI(); syncMusicDrawer(); }"); browsing.pad_drawer(pg, "music"); pg.wait_for_timeout(500)
        was = pg.evaluate("() => padFollowKept().follow.at")
        n = 2 * L + 12
        pg.evaluate("(m) => { musicFollow = { near: 100, marks: [m] }; updateTrimUI(); syncMusicDrawer(); }", [12, 41.0, 0, 2]); pg.wait_for_timeout(500)
        now = pg.evaluate("() => padFollowKept().follow.at")
        others = [k for k in range(4) if k != 2 and was[2 * k * L:2 * (k + 1) * L] != now[2 * k * L:2 * (k + 1) * L]]
        check("a line put at a moment of the third time is there to the millisecond, and the other times are as they were", now[2 * n] == 41000 and others == [], json.dumps([was[2 * n], now[2 * n], others]))
        pg.evaluate("(n) => padDrawer.takeLine(n)", n); pg.wait_for_timeout(300)
        lit = pg.evaluate("() => [!!document.querySelector('.line-lit.on'), document.getElementById('musicInTimeAt').textContent]")
        pg.evaluate("(n) => padDrawer.takeLine(n)", 3 * L); pg.wait_for_timeout(300)
        first = pg.evaluate("() => [document.getElementById('musicInTimeHint').textContent, document.getElementById('musicInTimeLater').disabled, padDrawer.lines(), padDrawer.turnSeen()]")
        check("...it is lit on the drawing and its row says that moment; the line that starts a time stays", lit[0] and lit[1].endswith("0:41.00") and first[0] == "Your first line starts each time, so it stays." and first[1] and first[2] == L and first[3] == 3, json.dumps([lit, first]))
        # Moved by its row it is kept as that line's of that time, so it is that line's still when the drawing gains another; and drawn fewer times, it waits.
        pg.evaluate("(n) => padDrawer.takeLine(n)", n); pg.wait_for_timeout(200)
        pg.evaluate("() => document.getElementById('musicInTimeLater').click()"); pg.wait_for_timeout(400)      # (the sheet that said Posted is over it)
        mk = pg.evaluate("() => musicFollow.marks")
        gains = pg.evaluate("""() => { const z = strokes[strokes.length - 1], t = z.t + 400; [0, 40, 80].forEach((d, i) => strokes.push({ x: z.x + d / 4, y: z.y + d / 4, t: t + d, color: '#7c5cff', size: 6, start: !i })); strokeGroups.push(3); updateTrimUI(); syncMusicDrawer();
          const N = strokes.filter((p, i) => !i || p.start).length, at = padFollowKept().follow.at; return { N, there: at[2 * (2 * N + 12)] }; }""")
        pg.evaluate("() => { musicFollow.turns = 1; updateTrimUI(); syncMusicDrawer(); }"); pg.wait_for_timeout(300)
        waits_ = pg.evaluate("() => [Object.keys(padFollow(buildPlaybackTimeline(true)).put).length, musicFollow.marks.length]")
        check("...moved a step by its row it is that line's, in that time, still when the drawing gains a line; and drawn once it waits", len(mk) == 1 and mk[0][0] == 12 and mk[0][3] == 2 and mk[0][1] > 41 and gains["N"] == L + 1 and abs(gains["there"] - mk[0][1] * 1000) <= 1 and waits_ == [0, 1], json.dumps([mk, gains, waits_]))
        # Kept, and no more of it than a phone can hold.
        kept = pg.evaluate("() => { musicFollow.turns = 3; const k = padFollowKept().follow, r = SkriblMusicFit.from(JSON.parse(JSON.stringify(k))); return [k.turns, r.turns, k.at.length]; }")
        guard = pg.evaluate("() => { const own = buildPlaybackTimeline(true), n = own.filter((p, i) => !p.rc && (!i || p.start)).length, mk = k => ({ ms: 6e5, at: Array.from({ length: 2 * n * k }, (_, i) => i) }), a = SkriblHold.lay(buildPlaybackTimeline(true), mk(99)), z = SkriblHold.lay(buildPlaybackTimeline(true), mk(100)); return [(a.turns || []).length, !!z.turns, z.length === own.length, SkriblHold.MAX_TURNS, SkriblHold.MAX_LAID]; }")
        from skribl import validation as V
        check("how many is kept with it; ninety-nine times at the most, here and on the server, and one that asks for more plays as it was drawn", kept[:2] == [3, 3] and kept[2] == 6 * gains["N"] and guard[:3] == [98, False, True] and guard[3:] == [V.MAX_FOLLOW_TURNS, V.MAX_FOLLOW_LAID]
              and V._validate_follow({"turns": 4}) is None and all(V._validate_follow({"turns": x}) for x in (0, 100, 1.5, "4")) and V._validate_follow({"marks": [[12, 41.0, 0, 2]]}) is None and V._validate_follow({"marks": [[12, 41.0, 0, 2, 1]]}), json.dumps([kept, guard]))
        ctx.close()

        # WITH PAINT, and with a line recoloured: each time starts as the first did.
        for name, what in (("watercolor", "its paint"), ("recolor", "a line's first colour")):
            ctx, pg = pad(b, DESK, drawing=name)
            whole(pg, once=False)
            pg.evaluate("() => { musicFollow.turns = Math.max(2, musicFollow.turns || 0); updateTrimUI(); syncMusicDrawer(); }"); pg.wait_for_timeout(400)
            tn = pg.evaluate("() => (buildPlaybackTimeline().turns || []).map(q => q.t)")
            if not tn:
                own = pg.evaluate("() => getPlaybackDuration(true)")
                check(f"[{name}] this one is long enough to be drawn once", own > 28000, str(own)); ctx.close(); continue
            pg.evaluate(PICTURE)
            pg.evaluate("() => { playBtn.click(); }"); pg.wait_for_function("() => playing", timeout=8000)
            LOOK = """async (ms) => { editorSeek(ms / playTotal); playPaused = true; for (let i = 0; i < 400 && seekRacing(); i++) await new Promise(r => setTimeout(r, 10));
              for (let i = 0; i < 600 && !SkriblWatercolor.follow(playTimeline, playIndex, ms); i++) await new Promise(r => setTimeout(r, 8)); if (playTimeline.water) drawWater(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              const c = document.createElement('canvas'); c.width = 160; c.height = 120; const x = c.getContext('2d', { willReadFrequently: true }); if (canvas.__water) x.drawImage(canvas.__water, 0, 0, 160, 120); x.drawImage(canvas, 0, 0, 160, 120); const d = x.getImageData(0, 0, 160, 120).data; return Array.from(d, v => v / 255); }"""
            pg.evaluate("() => { playPaused = true; }")
            u = 0.45 * tn[0]
            one, two, bare = pg.evaluate(LOOK, u), pg.evaluate(LOOK, tn[0] + u), pg.evaluate(LOOK, tn[0] + 20)
            diff = sum(abs(p - q) for p, q in zip(one, two)) / max(1, sum(one))
            check(f"[{name}] the second time starts without {what} and comes to the same picture", sum(bare) < 0.05 * sum(one) and diff < 0.06, json.dumps([tn, round(sum(one)), round(sum(two)), round(sum(bare)), round(diff, 3)]))
            pg.evaluate("() => { playPaused = false; stopPlayback(); }"); pg.wait_for_timeout(200)
            ctx.close()

    # ------------------------------------------------------------------ kind
    if part("kind"):
        print("\nONE NOTHING CAN MAKE SMALL")
        for name, path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
            ctx = b.new_context(**PHONE)
            ctx.add_init_script("if (window.AudioEncoder) AudioEncoder.isConfigSupported = async () => ({ supported: false });")
            if name == "Pad":
                ctx, pg = pad(b, ctx=ctx, heard=False)
                pg.evaluate("() => { trimStart = 0; trimEnd = audioDuration; loopCrossfadeMs = 0; updateTrimUI(); syncMusicDrawer(); audioEl._draftData = 'data:audio/wav;base64,' + 'A'.repeat(17e6); }")
            else:
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errs.append(threw(e)))
                pg.goto(BASE + path)
                pg.wait_for_function("() => typeof applyFlipDraftObject === 'function'")
                pg.evaluate("(p) => { window.SkriblHints && SkriblHints.hide(); applyFlipDraftObject({ version: 2, playbackMode: 'flip', fps: 4, canvasSize: { cssWidth: 320, cssHeight: 240, dpr: 1 }, frames: [p, p] }); }", {"strokes": [{"x": 9, "y": 9, "t": 0, "size": 9, "color": "#7c5cff", "start": True}, {"x": 90, "y": 60, "t": 90, "size": 9, "color": "#7c5cff"}], "strokeGroups": [2]})
                pg.set_input_files("#musicInput", SONG)
                pg.wait_for_function("() => !!currentAudioBuffer && audioDuration > 60", timeout=30000)
                pg.evaluate("() => { trimStart = 0; trimEnd = audioDuration; loopCrossfadeMs = 0; updateTrimUI(); musicData = 'data:audio/wav;base64,' + 'A'.repeat(17e6); }")
            got = sent_by(pg)
            pg.click("#postBtn"); pg.wait_for_timeout(600)
            pg.click("#postSubmitBtn"); pg.wait_for_timeout(900)
            said = pg.evaluate("() => { const e = document.getElementById('postStatusLabel') || document.querySelector('.post-status-label, #postStatus'); return [e ? e.textContent.trim() : null, document.getElementById('postSubmitBtn').disabled, document.getElementById('postSubmitBtn').hidden]; }")
            noun = "drawing" if name == "Pad" else "animation"
            check(f"[{name}] a song nothing here can make small says what would help, nothing is sent, and Post can be pressed again",
                  said[0] == f"Couldn’t post. Your {noun} is still here. This browser can’t make a song this long small enough to send. A shorter piece of it will go, or the song as an MP3 or M4A." and not got and not said[1] and not said[2], json.dumps([said, len(got)], ensure_ascii=False))
            ctx.close()

    # ---------------------------------------------------------------- server
    if part("server"):
        print("\nWHAT THE SERVER TAKES")
        from skribl.validation import _payload_line, _validate_follow  # noqa: E402
        pts = [{"x": 1, "y": 1, "t": 0, "start": True}, {"x": 9, "y": 9, "t": 500}, {"x": 3, "y": 3, "t": 90000, "start": True}, {"x": 9, "y": 3, "t": 90500}]
        P = lambda f, speed="auto": {"playbackMode": "replay", "playSpeed": speed, "frames": [{"strokes": pts, "music": {"data": "x", "follow": f}}]}  # noqa: E731
        ok = [_validate_follow(f) for f in ({"ms": 99000}, {"ms": 99000, "off": True}, {"at": [0, 1], "ms": 99000}, {"near": 40, "off": True})]
        bad_ = [_validate_follow(f) for f in ({"ms": 5}, {"ms": 1e9}, {"ms": "9"}, {"ms": True}, {"at": [0, 1]}, {"off": "yes", "ms": 99000})]
        check("how long a song is may be said alone; a place for each line never without it", ok == [None] * 4 and all(bad_), json.dumps([ok, bad_]))
        line = {k: v for k, v in _payload_line(P({"off": True, "ms": 64000})).items() if k != "shape"}
        shape = _payload_line(P({"off": True, "ms": 64000}))["shape"]
        check("a listing says a drawing at rest under a song is as long as the song, and starts as drawn, where any other as long starts on Fit",
              line == {"drawn": 90500, "play": 64000, "speed": None} and _payload_line(P({"off": True, "ms": 64000}, 2))["speed"] == 2 and _payload_line(P(None))["speed"] == "auto" and set(shape[2:]) == {"0"} and shape[0] != "0", json.dumps([line, shape]))
        intime = _payload_line(P({"at": [0, 900, 2000, 3000], "ms": 64000}))
        check("...and one that follows it still says so", intime.get("intime") is True and intime["play"] == 64000 and intime["speed"] == "auto", json.dumps({k: v for k, v in intime.items() if k != "shape"}))

    check("no page threw", not errs, "; ".join(errs[:3]))
    b.close()

bad = [n for ok, n in results if not ok]
print(f"\n{sum(1 for ok, _ in results if ok)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
