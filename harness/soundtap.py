"""What reaches the speakers, recorded: verify_soundfade.py's recorder, shared with
verify_follow.py (a drawing that follows its music: the song ends on its last beat) and
verify_wholesong.py. REC_JS, the part that runs beside the sound, is verify_wrapopen.py's
and verify_socialposts.py's too, each with a way of its own to read what it kept.

TAP is an init script; __cap.reset() starts a record afresh and __cap.edges() reads it."""
import json

# THE RECORDER. Every connect() to an AudioDestinationNode goes to the
# context's bus instead, which passes it on to the destination unchanged; an
# AudioWorklet on the bus keeps channel 0, block by block, each with its
# place, so a record cannot miss a block unseen (a ScriptProcessorNode's
# blocks are the page's to deliver, and a busy page delays them; its
# playbackTime jitters by a block and cannot say). A BLOCK'S PLACE IS COUNTED,
# AND THE CLOCK ONLY EVER MOVES THE COUNT ON: `currentFrame` is not wound on
# for a block that begins while the page is holding the audio graph (a
# connect, a disconnect, a node let go of), so read by itself it says two
# holes where there is none. (Main's red after #1657: three takes of a fade
# that was right.) A block this was never asked for leaves the clock ahead of
# the count for good, and that is a hole. verify_soundfade asks both of it. The
# worklet's script is a blob, which the page's script-src refuses, and a
# route cannot serve it at the page's origin (Playwright does not route a
# worklet's fetch): so these contexts bypass the page's CSP. This suite
# measures sound; verify_csp pins the policy. __cap.edges() reads what
# was kept since __cap.reset().
REC_JS = """class SkrRec extends AudioWorkletProcessor {
  constructor() { super(); this.buf = []; this.at = 0; }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    this.at = Math.max(this.at, currentFrame) + 128;
    this.buf.push(ch ? new Float32Array(ch) : new Float32Array(128));
    if (this.buf.length >= 8) { this.port.postMessage({ f: this.at - 128 * this.buf.length, d: this.buf }); this.buf = []; }
    return true;
  }
}
registerProcessor('skr-rec', SkrRec);"""
TAP = """(() => {
  const oc = AudioNode.prototype.connect, buses = new Map();
  const url = URL.createObjectURL(new Blob([""" + json.dumps(REC_JS) + """], { type: 'application/javascript' }));
  const R = window.__rec = { chunks: [], sr: 0, ready: 0 };
  function bus(ctx) {
    let g = buses.get(ctx);
    if (g) return g;
    g = ctx.createGain(); buses.set(ctx, g); R.sr = ctx.sampleRate;
    oc.call(g, ctx.destination);
    ctx.audioWorklet.addModule(url).then(() => {
      const w = new AudioWorkletNode(ctx, 'skr-rec'), sink = ctx.createGain();
      sink.gain.value = 0;
      w.port.onmessage = (e) => { R.chunks.push(e.data); };
      oc.call(g, w); oc.call(w, sink); oc.call(sink, ctx.destination);
      R.ready++;
    });
    return g;
  }
  AudioNode.prototype.connect = function (d, ...rest) {
    if (typeof AudioDestinationNode !== 'undefined' && d instanceof AudioDestinationNode)
      return oc.call(this, bus(this.context), ...rest);
    return oc.call(this, d, ...rest);
  };
  // From the context's first moment, so the silence before a first sound is
  // on the record too.
  const Orig = window.AudioContext || window.webkitAudioContext;
  if (Orig) {
    const Rec = function (...a) { const c = new Orig(...a); bus(c); return c; };
    Rec.prototype = Orig.prototype;
    window.AudioContext = Rec; if (window.webkitAudioContext) window.webkitAudioContext = Rec;
  }
  window.__cap = {
    reset() { R.chunks = []; },
    edges() {
      const C = R.chunks; let n = 0, gaps = 0;
      for (let k = 0; k < C.length; k++) { n += C[k].d.length * 128; if (k && C[k].f !== C[k - 1].f + C[k - 1].d.length * 128) gaps++; }
      const x = new Float32Array(n), sr = R.sr || 44100;
      let o = 0; for (const c of C) for (const blk of c.d) { x.set(blk, o); o += blk.length; }
      let f = -1, l = -1;
      for (let i = 0; i < n; i++) if (Math.abs(x[i]) > 1e-3) { if (f < 0) f = i; l = i; }
      if (f < 0) return { n, sr, sound: false, gaps };
      const ms = (v) => Math.round(v / 1000 * sr);
      const step = (a, b) => { let m = 0; for (let i = Math.max(1, a); i < Math.min(n, b); i++) m = Math.max(m, Math.abs(x[i] - x[i - 1])); return m; };
      const level = (a, b) => { const v = []; for (let i = Math.max(0, a); i < Math.min(n, b); i++) v.push(Math.abs(x[i])); v.sort((p, q) => p - q); return v.length ? v[v.length >> 1] : 0; };
      const lin = level(f + ms(12), f + ms(40)), lout = level(l - ms(40), l - ms(12));
      let up = f; while (up < n && Math.abs(x[up]) < 0.9 * lin) up++;
      let down = l; while (down > 0 && Math.abs(x[down]) < 0.9 * lout) down--;
      return { n, sr, sound: true, first: f, last: l,
               startStep: +step(f - 2, f + ms(12)).toFixed(5), endStep: +step(l - ms(12), l + 3).toFixed(5),
               levelIn: +lin.toFixed(4), levelOut: +lout.toFixed(4),
               riseMs: +((up - f) / sr * 1000).toFixed(2), fallMs: +((l - down) / sr * 1000).toFixed(2),
               endsBefore: n - 1 - l, startsAfter: f, maxStep: +step(1, n).toFixed(5), gaps };
    }
  };
})();"""
