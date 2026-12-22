"""Loop-state ownership: the two bugs behind iPhone-silent shared links (v210).

BUG A — the player's loop bounds were installed only inside the <audio>
element's 'loadedmetadata' handler. trimEnd starts at 0; iOS defers media
loading until playback is requested, so on a shared link the event routinely
had not fired when the user tapped Play. buildLoopAudioBuffer() then saw a
zero-length window, returned null WITHOUT throwing, and no source was ever
constructed. Silent on iPhone, fine on desktop, invisible to the harness —
until the event was suppressed here, which reproduces it exactly.

BUG B — the post-time loop crop guarded on payload.music, a field
serializeSkribl() stopped producing at the v2 frame migration (media lives in
frames[0].music). The branch was dead on every v2 Pad post, so shared posts
carried the whole song. The server had been migrated for frames; this client
consumer had not.

BUG C -- a song's own element says its length a moment after it is made, and
the song may be gone by then: taken away, or another chosen (Dec 22, a page
error seen twice in six runs on a busy machine, in code years older). The
three listeners read `audioEl`, whatever it was by then: nothing, and threw;
or the next song, and set the loop from a length it did not have yet. Each
asks now whether it is still the song.

Both are pinned behaviourally. Bug A suppresses the event PERMANENTLY rather
than delaying it, because the claim is that the event is not load-bearing, not
that it is merely slow.
"""
import json
import math
import os
import struct
import sys
import urllib.request

from playwright.sync_api import sync_playwright
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
SRC_SECONDS = 30.0
LOOP_SECONDS = 20.0          # the editor's default trim window
RATE = 22050

results = []


check = make_check(results, with_detail=True)


def wav_bytes(seconds, rate=RATE):
    n = int(seconds * rate)
    frames = b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate)))
                      for i in range(n))
    return (b"RIFF" + struct.pack("<I", 36 + len(frames)) + b"WAVEfmt "
            + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(frames)) + frames)


def wav_duration(raw):
    """Seconds of PCM in a RIFF/WAVE byte string, from its own header.

    WHY THIS AND NOT trimEnd. An UNCROPPED payload carries the authored trim
    too, so `trimEnd == 20` is true whether or not the crop ran — asserting it
    proves nothing and passed happily against the broken build. Only the
    generated media's own length distinguishes a baked loop from the full
    source. Do not "simplify" this back into a metadata assertion.
    """
    if raw[:4] != b"RIFF":
        return None
    pos, channels, rate, bits, data = 12, None, None, None, None
    while pos + 8 <= len(raw):
        cid = raw[pos:pos + 4]
        size = struct.unpack("<I", raw[pos + 4:pos + 8])[0]
        body = raw[pos + 8:pos + 8 + size]
        if cid == b"fmt ":
            channels, rate = struct.unpack("<HI", body[2:8])
            bits = struct.unpack("<H", body[14:16])[0]
        elif cid == b"data":
            data = size
        pos += 8 + size + (size & 1)
    if not (channels and rate and bits and data):
        return None
    return data / float(rate * channels * (bits // 8))


def post_with_music(pg, audio):
    browsing.goto(pg, BASE, "/skribl-pad")
    browsing.pad_drawer(pg, "music")
    pg.wait_for_timeout(300)
    pg.set_input_files("#musicInput",
                       {"name": "t.wav", "mimeType": "audio/wav", "buffer": audio})
    pg.wait_for_timeout(3000)
    state = pg.evaluate("() => ({trimStart, trimEnd, dur: audioDuration})")
    browsing.pad_drawer_close(pg)
    pg.wait_for_timeout(400)
    box = pg.evaluate("() => { const r = document.getElementById('canvas')"
                      ".getBoundingClientRect(); return {x: r.x, y: r.y}; }")
    pg.mouse.move(box["x"] + 80, box["y"] + 80)
    pg.mouse.down()
    pg.mouse.move(box["x"] + 300, box["y"] + 200, steps=10)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    pg.click("#recordBtn")
    pg.wait_for_timeout(800)
    pg.click("#postBtn")
    pg.wait_for_timeout(500)
    pg.fill("#postTitleInput", "audiostate")
    pg.click("#postSubmitBtn")
    pg.wait_for_timeout(5000)
    pid = pg.evaluate("() => (window.SkriblPosted && SkriblPosted.list "
                      "&& SkriblPosted.list()[0] || {}).id || null")
    return pid, state


SUPPRESS = """
  // PERMANENT suppression, not a delay: the claim under test is that
  // loadedmetadata is not load-bearing for playback at all.
  const proto = HTMLMediaElement.prototype;
  const add = proto.addEventListener;
  proto.addEventListener = function (type) {
    if (type === 'loadedmetadata') { window.__suppressed = (window.__suppressed || 0) + 1; return; }
    return add.apply(this, arguments);
  };
  window.__srcCreated = 0;
  const AC = window.AudioContext || window.webkitAudioContext;
  const cbs = AC.prototype.createBufferSource;
  AC.prototype.createBufferSource = function () {
    window.__srcCreated++;
    return cbs.apply(this, arguments);
  };
"""

COUNT_ONLY = """
  window.__srcCreated = 0;
  const AC = window.AudioContext || window.webkitAudioContext;
  const cbs = AC.prototype.createBufferSource;
  AC.prototype.createBufferSource = function () {
    window.__srcCreated++;
    return cbs.apply(this, arguments);
  };
"""

AUD = wav_bytes(SRC_SECONDS)

with sync_playwright() as browser_ctx:
    b = browser_ctx.chromium.launch()

    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pid, editor_state = post_with_music(pg, AUD)
    pg.close()
    check("a Skribl with music posts", bool(pid), str(pid))
    check("the editor's default loop window is a subset of the source",
          editor_state["trimEnd"] < editor_state["dur"],
          f"trim {editor_state['trimStart']}..{editor_state['trimEnd']} of {editor_state['dur']}s")

    envelope = json.loads(urllib.request.urlopen(f"{BASE}/api/skribls/{pid}").read())
    sk = envelope.get("skribl") or {}
    frames = sk.get("frames") or []
    fmusic = (frames[0].get("music") if frames else None) or {}
    check("v2: current-frame media lives in frames[0].music, not top level",
          bool(fmusic) and not sk.get("music"), str(sorted(fmusic)))

    raw = fmusic.get("data") or ""
    payload_seconds = None
    if raw.startswith("data:"):
        import base64
        payload_seconds = wav_duration(base64.b64decode(raw.split(",", 1)[1]))

    # ---- BUG B ----------------------------------------------------------
    check("BUG B: the POSTED MEDIA is the baked loop, measured from its own "
          "WAV header — not inferred from trimEnd, which an uncropped payload "
          "carries identically",
          payload_seconds is not None
          and abs(payload_seconds - LOOP_SECONDS) < 1.0,
          f"posted media is {payload_seconds:.2f}s; loop {LOOP_SECONDS}s, "
          f"source {SRC_SECONDS}s")
    check("BUG B: and it is not the full source",
          payload_seconds is not None
          and abs(payload_seconds - SRC_SECONDS) > 1.0,
          f"{payload_seconds}s")
    check("BUG B: the baked clip's trims collapse to 0..len",
          fmusic.get("trimStart") == 0
          and abs((fmusic.get("trimEnd") or 0) - (payload_seconds or 0)) < 0.5,
          f"trims {fmusic.get('trimStart')}..{fmusic.get('trimEnd')}")

    # ---- BUG A ----------------------------------------------------------
    pg = b.new_page(viewport={"width": 390, "height": 860})
    pg.add_init_script(SUPPRESS)
    pg.goto(f"{BASE}/s/{pid}", wait_until="load")
    pg.wait_for_timeout(2500)
    pg.click("#playerPlayBtn")
    pg.wait_for_timeout(2500)
    got = pg.evaluate("() => ({suppressed: window.__suppressed || 0, "
                      "srcCreated: window.__srcCreated || 0})")
    pg.close()
    check("BUG A setup: loadedmetadata really was suppressed",
          got["suppressed"] > 0, str(got))
    check("BUG A: playback constructs a source with loadedmetadata suppressed "
          "FOREVER — the event is not load-bearing",
          got["srcCreated"] > 0,
          f"{got['srcCreated']} sources — zero means the loop window was never installed")

    pg = b.new_page(viewport={"width": 390, "height": 860})
    pg.add_init_script(COUNT_ONLY)
    pg.goto(f"{BASE}/s/{pid}", wait_until="load")
    pg.wait_for_timeout(2500)
    # LOOP OFF FOR THE CONTROL. The link player shipped with Loop on (#297;
    # off to start since Nov 15), and this fixture's drawing is a fraction of a
    # second, so in 2.5s it went round 14 times and each lap rightly started
    # its music again: 14 sources, every one of them correct. The question
    # here is ONE press of Play, so it is asked of one pass, whatever Loop
    # starts as.
    pg.evaluate("() => { const l = document.getElementById('playerLoopBtn');"
                " if (l && l.getAttribute('aria-pressed') === 'true') l.click(); }")
    pg.click("#playerPlayBtn")
    pg.wait_for_timeout(2500)
    normal = pg.evaluate("() => window.__srcCreated || 0")
    pg.close()
    check("CONTROL: the ordinary path still builds exactly one source",
          normal == 1, f"{normal} sources")

    # ---- BUG A, the invariant itself ---------------------------------------
    # A payload that OMITS trimEnd (legacy shape; the fixed crop always writes
    # it now, so this is posted straight through the API) with loadedmetadata
    # suppressed forever must still resolve trimEnd from the DECODED duration
    # and build a source. Pinning the value as well as the source construction
    # matters: without it a later change could make playback "work" only
    # because some unrelated fallback happened to mask invalid bounds.
    import base64
    # It needs SOMETHING to play: play() returns before touching audio when the
    # timeline is empty, so a strokeless fixture proves nothing about audio (a
    # first draft of this pin failed for exactly that reason and looked like a
    # real regression for ten minutes).
    legacy_frame = {"strokes": [{"x": 20, "y": 20, "t": 0, "color": "#ffffff", "size": 4},
                                {"x": 200, "y": 160, "t": 400, "color": "#ffffff", "size": 4}],
                    "strokeGroups": [2], "background": {"color": "#101418"},
                    "music": {"data": "data:audio/wav;base64," + base64.b64encode(AUD).decode(),
                              "name": "legacy.wav", "trimStart": 0}}   # no trimEnd
    req = urllib.request.Request(BASE + "/api/skribls",
                                 data=json.dumps({"frames": [legacy_frame]}).encode(),
                                 headers={"Content-Type": "application/json"})
    legacy_id = json.loads(urllib.request.urlopen(req).read())["id"]
    pg = b.new_page(viewport={"width": 390, "height": 860})
    pg.add_init_script(SUPPRESS)
    pg.goto(f"{BASE}/s/{legacy_id}", wait_until="load")
    pg.wait_for_timeout(2500)
    pg.click("#playerPlayBtn")
    pg.wait_for_timeout(2500)
    inv = pg.evaluate("() => ({trimEnd, dur: audioDuration, srcCreated: window.__srcCreated || 0, "
                      "hasBuf: !!(typeof currentAudioBuffer !== 'undefined' && currentAudioBuffer)})")
    pg.close()
    check("INVARIANT setup: the buffer decoded", inv["hasBuf"], str(inv))
    check("INVARIANT: with trimEnd OMITTED and metadata suppressed, trimEnd == "
          "min(decoded duration, 20)",
          abs(inv["trimEnd"] - min(inv["dur"], 20)) < 0.01,
          f"trimEnd={inv['trimEnd']} decoded={inv['dur']}")
    check("INVARIANT: ...and a source is still constructed",
          inv["srcCreated"] > 0, f"{inv['srcCreated']} sources")

    b.close()

# ---- v211: v210 review F1 + H1 — a suspended context whose resume() NEVER
# settles. The reviewer's exact counterexample. On the broken Flip, a source
# was constructed and start()ed on the still-suspended context and the
# function returned true, suppressing the native fallback. Now: no source
# while suspended, and native <audio> is asked to play within the 600ms
# unlock timeout. Same test on the shared player (H1) and Pad (parity).
HANG = """
  const AC = window.AudioContext || window.webkitAudioContext;
  window.__ev = [];
  Object.defineProperty(AC.prototype, 'state', { configurable: true, get() { return 'suspended'; } });
  AC.prototype.resume = function () { window.__ev.push('resume'); return new Promise(() => {}); };   // never settles
  const cbs = AC.prototype.createBufferSource;
  AC.prototype.createBufferSource = function () { window.__ev.push('createBufferSource'); return cbs.apply(this, arguments); };
  const st = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function () { window.__ev.push('start'); return st.apply(this, arguments); };
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { window.__ev.push('native-play'); return play.apply(this, arguments); };
"""

with sync_playwright() as browser_ctx:
    b = browser_ctx.chromium.launch()

    # Flip (F1): load music, press Preview Loop under a hung unlock.
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.add_init_script(HANG)
    pg.goto(BASE + "/flip", wait_until="load"); pg.wait_for_timeout(700)
    browsing.pad_drawer(pg, "music"); pg.wait_for_timeout(300)
    pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD}); pg.wait_for_timeout(2500)
    pg.evaluate("() => { window.__ev = []; document.getElementById('previewLoopBtn').click(); }")
    pg.wait_for_timeout(1200)
    ev = pg.evaluate("() => window.__ev")
    check("F1 Flip: resume() was asked for", "resume" in ev, str(ev))
    check("F1 Flip: NO source constructed while the context stays suspended",
          "createBufferSource" not in ev and "start" not in ev, str(ev))
    check("F1 Flip: native <audio> was handed the loop within the unlock timeout",
          "native-play" in ev, str(ev))
    pg.close()

    # Pad (parity): same, Preview Loop.
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.add_init_script(HANG)
    pg.goto(BASE + "/skribl-pad", wait_until="load"); pg.wait_for_timeout(700)
    browsing.pad_drawer(pg, "music"); pg.wait_for_timeout(300)
    pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD}); pg.wait_for_timeout(2500)
    pg.evaluate("() => { window.__ev = []; document.getElementById('previewLoopBtn').click(); }")
    pg.wait_for_timeout(1200)
    ev = pg.evaluate("() => window.__ev")
    check("F1 Pad: no source while suspended", "createBufferSource" not in ev and "start" not in ev, str(ev))
    check("F1 Pad: native fallback taken", "native-play" in ev, str(ev))
    pg.close()

    # Shared player (H1): a posted skribl with music, Play under a hung unlock.
    # The drawing must OUTLAST the 600ms unlock timeout: on a 400ms stroke the
    # replay ended (audioPause -> paStop) before the fallback could fire, and
    # the fallback correctly refused to start music after the end — a fixture
    # trap, caught while building this. 3s of drawing here.
    import base64 as _b64
    long_frame = {"strokes": [{"x": 20 + i * 8, "y": 40 + (i % 7) * 20, "t": i * 150, "color": "#ffffff", "size": 4} for i in range(21)],
                  "strokeGroups": [21], "background": {"color": "#101418"},
                  "music": {"data": "data:audio/wav;base64," + _b64.b64encode(AUD).decode(),
                            "name": "h1.wav", "trimStart": 0, "trimEnd": 20}}
    _req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps({"frames": [long_frame]}).encode(),
                                  headers={"Content-Type": "application/json"})
    long_id = json.loads(urllib.request.urlopen(_req).read())["id"]
    pg = b.new_page(viewport={"width": 390, "height": 860})
    pg.add_init_script(HANG)
    pg.goto(f"{BASE}/s/{long_id}", wait_until="load"); pg.wait_for_timeout(2500)
    pg.evaluate("() => { window.__ev = []; }")
    pg.click("#playerPlayBtn"); pg.wait_for_timeout(1500)
    ev = pg.evaluate("() => window.__ev")
    check("H1 player: no source while suspended", "createBufferSource" not in ev and "start" not in ev, str(ev))
    check("H1 player: native <audio> handed the loop instead of going silent", "native-play" in ev, str(ev))
    pg.close()

    # ---- v315: STOP STANDS THE HAND-OFF DOWN, on each editor. The loop
    # engine is one copy now (lib/audioloop.js); before, Flip's fail() stood
    # down after a Stop and Pad's did not, so Play -> Stop -> an unlock that
    # hung or was refused started the native <audio> AFTER Stop. Reproduced on
    # Pad (1 hand-off after Stop, both ways) before the engine moved. Both
    # directions are pinned, so "never hand off" cannot pass for the fix: with
    # no Stop the hand-off must still happen, exactly once.
    STOPPED = """async (a) => {
      const [mode, doStop] = a;
      let rej = null;
      audioCtx.resume = () => new Promise((_, r) => { rej = r; });
      window.__handoff = 0;
      startWebAudioLoop(() => { window.__handoff++; });
      if (doStop) stopWebAudioLoop();
      if (mode === 'reject') rej(new Error('denied'));
      await new Promise(r => setTimeout(r, 900));      // past the 600 ms unlock timeout
      return window.__handoff; }"""
    for _route in ("/skribl-pad", "/flip"):
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.add_init_script(HANG)
        pg.goto(BASE + _route, wait_until="load"); pg.wait_for_timeout(700)
        pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD})
        pg.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer"
                             " && typeof audioCtx !== 'undefined' && !!audioCtx", timeout=20000)
        _got = {(m, st): pg.evaluate(STOPPED, [m, st]) for m in ("hang", "reject") for st in (True, False)}
        _name = "Pad" if _route == "/skribl-pad" else "Flip"
        check(f"v315 {_name}: after Stop, neither a hung nor a refused unlock hands off to native <audio>",
              _got[("hang", True)] == 0 and _got[("reject", True)] == 0, str(_got))
        check(f"v315 {_name}: with no Stop, each hands off exactly once",
              _got[("hang", False)] == 1 and _got[("reject", False)] == 1, str(_got))
        pg.close()
    b.close()

# ---- v211: v210 review F2 — the crop/decode readiness race, both editors.
# mediaBusy is cleared by the FileReader; decodeAudioData is a separate
# promise. Hold the decode UNRESOLVED, get the editor to the point where the
# post button is enabled, submit, THEN release the decode, and inspect the
# posted WAV. Before the fix: currentAudioBuffer was null at submit, the crop
# silently skipped, and the full 30s shipped. After: submit awaits the
# retained decode and the 20s loop ships. Measured from the WAV header, never
# from trimEnd (an uncropped payload carries the authored trim too).
HOLD_DECODE = """
  const AC = window.AudioContext || window.webkitAudioContext;
  const real = AC.prototype.decodeAudioData;
  window.__releaseDecode = null;
  AC.prototype.decodeAudioData = function (buf) {
    const ctx = this;
    return new Promise((res, rej) => {
      window.__releaseDecode = () => real.call(ctx, buf).then(res, rej);
    });
  };
"""

def post_under_held_decode(pg, editor):
    browsing.pad_drawer(pg, "music"); pg.wait_for_timeout(300)   # Media, then Music (both editors)
    pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD})
    pg.wait_for_timeout(2500)          # FileReader done; decode HELD
    held = pg.evaluate("() => ({busy: (typeof mediaBusy!=='undefined')?mediaBusy:0, buf: !!(typeof currentAudioBuffer!=='undefined' && currentAudioBuffer), rel: !!window.__releaseDecode})")
    check(f"F2 {editor} setup: media read complete but decode still held (the race window)",
          held["busy"] == 0 and not held["buf"] and held["rel"], str(held))
    if editor == "pad":
        browsing.pad_drawer_close(pg); pg.wait_for_timeout(300)
        box = pg.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return {x: r.x, y: r.y}; }")
        pg.mouse.move(box["x"] + 80, box["y"] + 80); pg.mouse.down(); pg.mouse.move(box["x"] + 300, box["y"] + 200, steps=10); pg.mouse.up()
        pg.wait_for_timeout(400); pg.click("#recordBtn"); pg.wait_for_timeout(800)
        pg.click("#postBtn"); pg.wait_for_timeout(500)
        pg.fill("#postTitleInput", "f2 race")
        pg.click("#postSubmitBtn")
    else:
        browsing.pad_drawer_close(pg, settle=200)
        box = pg.evaluate("() => { const r = document.getElementById('pad').getBoundingClientRect(); return {x: r.x, y: r.y}; }")
        pg.mouse.move(box["x"] + 80, box["y"] + 80); pg.mouse.down(); pg.mouse.move(box["x"] + 300, box["y"] + 200, steps=10); pg.mouse.up()
        pg.wait_for_timeout(400)
        pg.click("#postBtn"); pg.wait_for_timeout(500)
        # Flip posts through the Pad's sheet, so the ids are the same
        pg.fill("#postTitleInput", "f2 race")
        pg.click("#postSubmitBtn")
    pg.wait_for_timeout(600)           # submit is now waiting on the decode
    pg.evaluate("() => { if (window.__releaseDecode) window.__releaseDecode(); }")
    pg.wait_for_timeout(5000)
    if editor == "pad":
        return pg.evaluate("() => (window.SkriblPosted && SkriblPosted.list && SkriblPosted.list()[0] || {}).id || null")
    url = pg.evaluate("() => (SkriblPosted.list()[0] || {}).url || ''")
    return url.rstrip('/').split('/')[-1] if url else None


with sync_playwright() as browser_ctx:
    b = browser_ctx.chromium.launch()
    for editor, url in (("pad", "/skribl-pad"), ("flip", "/flip")):
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.add_init_script(HOLD_DECODE)
        pg.goto(BASE + url, wait_until="load"); pg.wait_for_timeout(700)
        rid = post_under_held_decode(pg, editor)
        pg.close()
        check(f"F2 {editor}: the post went through", bool(rid), str(rid))
        if not rid:
            continue
        env = json.loads(urllib.request.urlopen(f"{BASE}/api/skribls/{rid}").read())
        fm = ((env.get("skribl") or {}).get("frames") or [{}])[0].get("music") or {}
        raw = fm.get("data") or ""
        secs = None
        if raw.startswith("data:"):
            import base64 as _b64
            secs = wav_duration(_b64.b64decode(raw.split(",", 1)[1]))
        check(f"F2 {editor}: posted media is the {LOOP_SECONDS:.0f}s LOOP even though decode was still pending at submit "
              f"— submit awaited it (WAV header, not trimEnd)",
              secs is not None and abs(secs - LOOP_SECONDS) < 1.0,
              f"posted media {secs}s (source {SRC_SECONDS}s)")
    b.close()

# BUG C: the length arrives after its song has gone, or after the next one came.
# BEFORE ITS DECODE, as it is when it happens (audioDuration 0): once decoded, the late length has nothing left to set, and
# a handler that forgot to ask passed here (two of the three did, Dec 22). And past the bin's question, or nothing is taken.
LATE = """(taken) => { const el = audioEl; let threw = null; const said = (e) => { threw = e.message; e.preventDefault(); }; window.addEventListener('error', said);
  if (taken) { if (typeof removeMusic === 'function') removeMusic(); else SkriblPendingCards.removeNow('music'); trimEnd = null; } else { audioEl = new Audio(); trimStart = 1; trimEnd = 4; }
  audioDuration = 0;
  const was = [trimStart, trimEnd, audioDuration, document.getElementById('musicDetail').hidden], gone = audioEl === null;
  el.dispatchEvent(new Event('loadedmetadata')); window.removeEventListener('error', said);
  return { had: !!el, gone, threw, was, now: [trimStart, trimEnd, audioDuration, document.getElementById('musicDetail').hidden] }; }"""
with sync_playwright() as browser_ctx:
    b = browser_ctx.chromium.launch()
    for name, url in (("the Pad, a song chosen", "/skribl-pad"), ("the Pad, a drawing opened with its song", "/skribl-pad"), ("Flip", "/flip")):
        got = []
        for taken in (True, False):
            pg = b.new_page(viewport={"width": 1280, "height": 900})
            pg.goto(BASE + url, wait_until="load"); pg.wait_for_timeout(700)
            browsing.pad_drawer(pg, "music"); pg.wait_for_timeout(300)
            pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": wav_bytes(SRC_SECONDS)})
            pg.wait_for_function("() => !!audioEl && !!currentAudioBuffer && audioDuration > 0", timeout=20000)
            if "opened" in name:
                pg.wait_for_function("() => !!audioEl._draftData", timeout=10000)
                pg.evaluate("() => { const s = serializeSkribl(); s.frames[0].strokes = [{ x: 9, y: 9, t: 0, color: '#111111', size: 4, start: true }, { x: 90, y: 90, t: 90, color: '#111111', size: 4 }]; s.frames[0].strokeGroups = [2]; loadSkribl(s, false); }")
                pg.wait_for_function("() => !!audioEl && !!currentAudioBuffer && audioDuration > 0", timeout=20000)
            got.append(pg.evaluate(LATE, taken)); pg.close()
        next_ = got[1]
        check(f"BUG C [{name}]: its length arriving after it was taken away is nobody's: nothing throws and nothing is set; after another"
              " was chosen, the other's loop is as it was", all(m["had"] and m["threw"] is None and m["now"] == m["was"] for m in got) and got[0]["gone"]
              and next_["was"][:2] == [1, 4], json.dumps(got))
    b.close()

# Static guards on the ownership itself, so a later edit cannot quietly move
# the state back under the event.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
appjs = open(os.path.join(ROOT, "skribl", "static", "app.js")).read()
postjs = open(os.path.join(ROOT, "skribl", "static", "editor_post.js")).read()
# Comments EXPLAIN the old field by name, so the guard must read code only —
# the first version of this check failed against the fixed tree.
import re as _re
postcode = "\n".join(_re.sub(r"//.*$", "", ln) for ln in postjs.split("\n"))
check("BUG A: trims are installed synchronously, outside the media event",
      "trimEnd = data.music.trimEnd != null ? data.music.trimEnd : null;" in appjs,
      "the synchronous install is gone")
# currentAudioBuffer: what was decoded, or the song cut out of it (a whole song
# kept small starts a moment into its file, lib/postedaudio.js opened()).
check("BUG A: the decoded buffer is the authoritative duration",
      "audioDuration = currentAudioBuffer.duration;" in appjs
      and "if (trimEnd == null) trimEnd = Math.min(audioDuration, 20);" in appjs)
check("BUG B: posting locates media through the shared accessor",
      "currentFrameMedia(payload)" in postcode and "payload.music" not in postcode,
      "editor_post.js still reaches for a top-level field")
check("BUG B: a failed crop is reported, not swallowed",
      "loop crop failed" in postjs)

bad = [n for ok, n, _ in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} passed")
for n in bad:
    print(f"  FAILED: {n}")
sys.exit(1 if bad else 0)
