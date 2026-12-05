"""Film step 4 on the real Pad and link page, at 2x, on a touch phone (402 x 874):
  1-sheet: Wrapping paper chosen, the Gift music line; Add a tune opens the music drawer; a song chosen; Use this
           tune; the card. (Silent: nothing on the sheet plays.)
  2-open:  the posted gift on its link page, its sound recorded as it reaches the speakers: the tap, the paper
           comes off with its tune, which hands over to the drawing's own music.
The two songs are made here (original, a music box and soft chords), so nothing anyone owns is in the film.
usage: film4.py BASE OUTDIR [1-sheet] [2-open]"""
import base64, json, math, pathlib, struct, subprocess, sys, wave
from array import array
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/user/skribl-live-demo/harness')
import browsing
BASE, OUT = sys.argv[1], pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
ONLY = set(sys.argv[3:])
CAT = json.loads(pathlib.Path('/home/user/skribl-live-demo/skribl/static/help/demos/cat.json').read_text())
RATE = 44100

# ---- the two songs ----------------------------------------------------------------------------------------------
def to_wav(x):
    pk = max(1e-9, max(abs(v) for v in x))
    a = array('h', (int(32767 * 0.42 * v / pk) for v in x))
    return (b"RIFF" + struct.pack("<I", 36 + 2 * len(a)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, RATE, RATE * 2, 2, 16)
            + b"data" + struct.pack("<I", 2 * len(a)) + a.tobytes())

def hz(n):            # semitones from A4
    return 440.0 * 2 ** (n / 12)

def music_box(secs=6.0):
    """A little music-box phrase: bell notes (a sine and its octave, struck and dying away)."""
    C5, D5, E5, G5, A5, C6, D6, E6 = (hz(n) for n in (3, 5, 7, 10, 12, 15, 17, 19))
    notes = [(0.00, E5), (0.30, G5), (0.60, C6), (0.90, G5), (1.20, A5), (1.50, C6), (1.80, E6), (2.40, D6),
             (2.70, C6), (3.00, A5), (3.30, G5), (3.60, E5), (3.90, G5), (4.20, D5), (4.80, C5), (4.80, E5)]
    n = int(secs * RATE)
    x = [0.0] * n
    for at, f in notes:
        s0 = int(at * RATE)
        for i in range(min(n - s0, int(1.6 * RATE))):
            t = i / RATE
            env = min(1.0, t / 0.004) * math.exp(-t * 2.6)
            x[s0 + i] += env * (math.sin(2 * math.pi * f * t) + 0.32 * math.sin(4 * math.pi * f * t) + 0.08 * math.sin(6 * math.pi * f * t))
    for i in range(int(0.3 * RATE)):            # its last moment let go softly
        x[n - 1 - i] *= i / (0.3 * RATE)
    return to_wav(x)

def soft_chords(secs=8.0):
    """Soft held chords, two seconds each (C major 7, A minor 7, F major 7, G), warm sines, each flowing into the
    next over a fifth of a second, the last into the first, so the loop has no seam."""
    chords = [(-9, -5, -2, 2), (-12, -9, -5, -2), (-16, -12, -9, -5), (-14, -10, -7, -2)]
    n = int(secs * RATE)
    x = [0.0] * n
    per, X = n // len(chords), int(0.1 * RATE)
    for c, notes in enumerate(chords):
        fs = [hz(m) for m in notes]
        s0 = c * per
        for i in range(-X, per + X):
            t = i / RATE
            up = min(1.0, (i + X) / (2 * X)); down = min(1.0, (per + X - i) / (2 * X))
            env = max(0.0, min(up, down)) * (0.85 + 0.15 * math.sin(math.pi * max(0, min(per, i)) / per))
            v = 0.0
            for k, f in enumerate(fs):
                v += (0.9 if k == 0 else 0.6) * math.sin(2 * math.pi * f * t + k)
            x[(s0 + i) % n] += env * v
    return to_wav(x)

# ---- the recorder: what reaches the speakers, by the audio thread's own frame count -------------------------------
REC_JS = """class SkrRec extends AudioWorkletProcessor {
  constructor() { super(); this.buf = []; }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    this.buf.push(ch ? new Float32Array(ch) : new Float32Array(128));
    if (this.buf.length >= 8) { this.port.postMessage({ f: currentFrame - 128 * (this.buf.length - 1), d: this.buf }); this.buf = []; }
    return true;
  }
}
registerProcessor('skr-rec', SkrRec);"""
REC = """(() => {
  const oc = AudioNode.prototype.connect, buses = new Map();
  const url = URL.createObjectURL(new Blob([""" + json.dumps(REC_JS) + """], { type: 'application/javascript' }));
  const R = window.__rec = { ctxs: [] };
  function bus(ctx) {
    let g = buses.get(ctx);
    if (g) return g;
    const me = { sr: ctx.sampleRate, chunks: [], map: [] };
    R.ctxs.push(me);
    g = ctx.createGain(); buses.set(ctx, g);
    oc.call(g, ctx.destination);
    ctx.audioWorklet.addModule(url).then(() => {
      const w = new AudioWorkletNode(ctx, 'skr-rec'), sink = ctx.createGain();
      sink.gain.value = 0;
      w.port.onmessage = (e) => { me.chunks.push(e.data); me.map.push(performance.now() - ctx.currentTime * 1000); };
      oc.call(g, w); oc.call(w, sink); oc.call(sink, ctx.destination);
    });
    return g;
  }
  AudioNode.prototype.connect = function (d, ...rest) {
    if (typeof AudioDestinationNode !== 'undefined' && d instanceof AudioDestinationNode)
      return oc.call(this, bus(this.context), ...rest);
    return oc.call(this, d, ...rest);
  };
  const Orig = window.AudioContext || window.webkitAudioContext;
  if (Orig) {
    const Rec = function (...a) { const c = new Orig(...a); bus(c); return c; };
    Rec.prototype = Orig.prototype;
    window.AudioContext = Rec; if (window.webkitAudioContext) window.webkitAudioContext = Rec;
  }
  // Each context's record as 16-bit samples, and the moment (ms since the epoch) its first one played.
  window.__pcm = () => R.ctxs.filter(c => c.chunks.length).map(c => {
    const f0 = c.chunks[0].f, z = c.chunks[c.chunks.length - 1], n = z.f + z.d.length * 128 - f0;
    const x = new Int16Array(n); let gaps = 0, at = f0;
    for (const ch of c.chunks) { if (ch.f !== at) gaps++; let o = ch.f - f0;
      for (const blk of ch.d) { for (let i = 0; i < blk.length; i++) x[o + i] = Math.max(-32768, Math.min(32767, Math.round(blk[i] * 32767))); o += blk.length; }
      at = ch.f + ch.d.length * 128; }
    const m = c.map.slice().sort((p, q) => p - q), off = m[m.length >> 1];
    let s = ''; const u = new Uint8Array(x.buffer); for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    return { sr: c.sr, start: performance.timeOrigin + off + f0 / c.sr * 1000, gaps, b64: btoa(s) };
  });
})();"""

TAPMARK = """([x, y]) => { const d = document.createElement('div');
  d.style.cssText = 'position:fixed;left:' + (x - 22) + 'px;top:' + (y - 22) + 'px;width:44px;height:44px;border-radius:50%;background:rgba(31,27,46,.28);box-shadow:0 0 0 2px rgba(255,255,255,.9);z-index:2147483647;pointer-events:none;transition:opacity .5s .15s,transform .5s .15s';
  document.body.appendChild(d); requestAnimationFrame(() => requestAnimationFrame(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }));
  setTimeout(() => d.remove(), 900); }"""

def tap(pg, sel=None, xy=None, frac=(0.5, 0.5), frame=None):
    """A finger on the phone, its mark shown where it lands (on the page, over a layer's frame too)."""
    if xy is None:
        fr = frame or pg
        xy = fr.evaluate("([s, f]) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width * f[0], r.top + r.height * f[1]]; }", [sel, list(frac)])
        if frame is not None:
            box = pg.evaluate("() => { const f = [...document.querySelectorAll('iframe.drawpaper-frame')].pop().getBoundingClientRect(); return [f.left, f.top]; }")
            xy = [xy[0] + box[0], xy[1] + box[1]]
    pg.evaluate(TAPMARK, xy); pg.wait_for_timeout(140)
    pg.touchscreen.tap(*xy)

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)

def screencast(ctx, pg):
    cdp = ctx.new_cdp_session(pg); frames = []
    def on_frame(ev):
        frames.append((ev["metadata"]["timestamp"], ev["data"]))
        try: cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception: pass
    cdp.on("Page.screencastFrame", on_frame)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 804, "maxHeight": 1748, "everyNthFrame": 1})
    return cdp, frames

def write_frames(d, frames, tail=0.6):
    for f in d.glob("f_*.jpg"): f.unlink()
    lines = []
    for i, (ts, data) in enumerate(frames):
        (d / f"f_{i:04d}.jpg").write_bytes(base64.b64decode(data))
    for i in range(len(frames)):
        dur = (frames[i + 1][0] - frames[i][0]) if i + 1 < len(frames) else tail
        lines.append(f"file 'f_{i:04d}.jpg'\nduration {max(0.001, dur):.4f}\n")
    lines.append(f"file 'f_{len(frames) - 1:04d}.jpg'\n")
    (d / "frames.txt").write_text("".join(lines))
    return frames[0][0], frames[-1][0] + tail

def encode(d, name, audio=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "frames.txt")]
    if audio:
        cmd += ["-i", str(audio)]
    cmd += ["-vf", "scale=804:-2,format=yuv420p", "-r", "30", "-c:v", "libx264", "-crf", "18", "-preset", "slow"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", str(OUT / f"{name}.mp4")]
    subprocess.run(cmd, check=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-device-scale-factor=2", "--autoplay-policy=no-user-gesture-required"])
    TUNE = music_box()
    MUSIC = soft_chords()
    (OUT / "gift-tune.wav").write_bytes(TUNE)
    (OUT / "drawing-music.wav").write_bytes(MUSIC)
    # ---- 1. the sheet -------------------------------------------------------------------------------------------
    ctx = b.new_context(color_scheme="light", **PHONE)
    pg = ctx.new_page()
    browsing.goto(pg, BASE, "/"); pg.wait_for_timeout(900)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
    pg.evaluate("(d) => loadSkribl(d)", CAT); pg.wait_for_timeout(1200)
    # The drawing's own music, chosen in the Pad's music drawer.
    pg.set_input_files("#musicInput", {"name": "Soft chords.wav", "mimeType": "audio/wav", "buffer": MUSIC})
    pg.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer", timeout=20000)
    pg.wait_for_timeout(1200)
    pg.click("#postBtn"); pg.wait_for_selector("#postSheet", state="visible"); pg.wait_for_timeout(900)
    pg.click("#postWrapMode button[data-mode=paper]"); pg.wait_for_timeout(700)
    pg.click(".post-wrap-tile[data-paper=hearts]"); pg.wait_for_timeout(900)
    pg.evaluate("() => document.getElementById('postTuneAdd').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(800)
    d1 = OUT / "1-sheet"; d1.mkdir(exist_ok=True)
    if not ONLY or "1-sheet" in ONLY:
        cdp, frames = screencast(ctx, pg)
    pg.wait_for_timeout(1400)
    tap(pg, "#postTuneAdd")
    pg.wait_for_function("() => [...document.querySelectorAll('iframe.drawpaper-frame')].some(f => { try {"
                         " return /tune=1/.test(f.contentWindow.location.href) && f.contentWindow.document.readyState === 'complete'"
                         " && !!f.contentWindow.SKRIBL_TUNE && !f.closest('.drawpaper-layer').hidden; } catch (e) { return false; } })",
                         timeout=20000)
    pg.wait_for_timeout(1600)
    f = [x for x in pg.frames if "tune=1" in x.url][-1]
    f.set_input_files("#musicInput", {"name": "Music box.wav", "mimeType": "audio/wav", "buffer": TUNE})
    f.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer", timeout=20000)
    pg.wait_for_timeout(2600)
    tap(pg, "#postBtn", frame=f)
    pg.wait_for_function("() => !document.querySelector('.drawpaper-layer:not([hidden])')", timeout=20000)
    pg.wait_for_timeout(2600)
    if not ONLY or "1-sheet" in ONLY:
        cdp.send("Page.stopScreencast"); pg.wait_for_timeout(200)
        write_frames(d1, frames)
        encode(d1, "1-sheet")
        print("1-sheet", len(frames), "frames", flush=True)
    card = pg.evaluate("() => ({ name: (document.getElementById('postTuneName') || {}).textContent, meta: (document.getElementById('postTuneMeta') || {}).textContent })")
    print("the card:", card, flush=True)
    pg.fill("#postTitleInput", "A gift with a tune")
    with pg.expect_response(lambda r: r.request.method == "POST" and "/api/skribls" in r.url, timeout=30000) as got:
        pg.click("#postSubmitBtn")
    pg.wait_for_selector("#postDone:not([hidden])", timeout=30000)
    pid = got.value.json().get("id")
    print("posted", pid, flush=True)
    ctx.close()
    # ---- 2. the gift opened, as heard -----------------------------------------------------------------------------
    if not ONLY or "2-open" in ONLY:
        ctx = b.new_context(color_scheme="light", bypass_csp=True, **PHONE)
        ctx.add_init_script(REC)
        pg = ctx.new_page()
        pg.goto(f"{BASE}/s/{pid}")
        pg.wait_for_selector(".canvas-wrap > .wrap-open", timeout=20000)
        pg.wait_for_timeout(900)
        cdp, frames = screencast(ctx, pg)
        pg.wait_for_timeout(1800)
        r = pg.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left + r.width * 0.62, r.top + r.height * 0.36]; }")
        tap(pg, xy=r)
        pg.wait_for_timeout(9000)
        cdp.send("Page.stopScreencast"); pg.wait_for_timeout(200)
        pcm = pg.evaluate("() => window.__pcm()")
        ctx.close()
        d2 = OUT / "2-open"; d2.mkdir(exist_ok=True)
        v0, v1 = write_frames(d2, frames, tail=0.4)
        # The page's contexts added on one line of time, from the film's first frame.
        sr = pcm[0]["sr"] if pcm else RATE
        n = int((v1 - v0) * sr)
        mix = [0] * n
        for c in pcm:
            x = array('h'); x.frombytes(base64.b64decode(c["b64"]))
            o = int(round((c["start"] / 1000 - v0) * c["sr"]))
            for i, v in enumerate(x):
                j = o + i
                if 0 <= j < n:
                    mix[j] += v
        out = array('h', (max(-32768, min(32767, v)) for v in mix))
        with wave.open(str(d2 / "sound.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())
        encode(d2, "2-open", d2 / "sound.wav")
        print("2-open", len(frames), "frames;", [(round(c["start"] / 1000 - v0, 3), c["gaps"]) for c in pcm], flush=True)
    b.close()
