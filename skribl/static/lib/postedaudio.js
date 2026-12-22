/* What a POST stores, which is deliberately not what an EXPORT downloads.
 *
 * A posted loop is at most MAX_LOOP_SECONDS long (lib/looptrim.js) and plays
 * under a drawing. Stored as source-rate STEREO it is the single largest term
 * in a music-bearing payload_json row — an order of magnitude over the strokes
 * — and those rows sit inline in Postgres, so the audio term is the practical
 * ceiling on how many posts the database holds. Downmixing to mono halves it,
 * exactly, for a background loop nobody is listening to in stereo.
 *
 * ================= 22.05 kHz WAS TRIED, MEASURED, AND REVERTED =============
 *
 * The obvious next step is to halve it again by resampling to 22.05 kHz. It was
 * implemented, including a wrapping box filter so the loop's last sample
 * averages across the join. DO NOT DO IT AGAIN. It puts an audible click on
 * every loop repeat, and the click is not in this file:
 *
 *   mono @ source rate   verify_audio.py seam 1.32x the mid-loop delta   PASS
 *   mono @ 22.05 kHz     verify_audio.py seam 12.36x                     FAIL
 *
 * `decodeAudioData` resamples a clip whose rate differs from the AudioContext's
 * (44.1 kHz on the player) and its edge handling pads with zeros, so the
 * decoded buffer's end no longer joins its start — which is the whole game for
 * something played with `loop = true`. Proof that the fault is downstream of
 * this file rather than in the filter: adding the wrap left the seam figure
 * byte-identical at 0.13114, and dropping the resample restored the exact
 * pre-change 1.32x. A compressed codec would hit the same wall from the other
 * side, plus Opus-in-WebM does not decode on iOS Safari before 17.4, where it
 * fails silently as a Skribl with no music.
 *
 * So: mono, at whatever rate the source already is. A certain 2x, no playback
 * risk anywhere, and verify_audio.py's seam assertion is what stops the 22.05
 * kHz idea coming back without anyone noticing.
 *
 * EXPORTS DO NOT USE THIS. buildTrimmedLoopWav (lib/audioloop.js) stays full
 * width for the export paths in editor_export.js — that file is a download the
 * user keeps, where bytes are not the constraint and a downmix would be audible
 * damage. verify_loopcap.py asserts the two bakes DIFFER, so they cannot
 * quietly converge back into one.
 *
 * WHY THIS IS NOT IN lib/audioloop.js. The player loads audioloop.js — it
 * builds the playback loop — and the player never posts. Putting this there
 * cost the player code it can never execute and blew
 * verify_player_isolation.py's byte ratchet on the first run. Same reasoning as
 * the note in lib/eventpoint.js about the pinch helpers: this file is loaded by
 * skribl_editor.html and skribl_flip.html and by nothing else.
 *
 * A WHOLE SONG, KEPT SMALL (the owner's "All yes", Dec 22, to the whole-song
 * mock; DECISIONS.md, "A whole song"). All of the above is a loop's: at most
 * LOOP_SECONDS, uncompressed. A longer stretch (lib/looptrim.js long()) is a
 * song, listened to for itself, so it keeps both its channels, and squeezed:
 * AAC where the browser can make it (an iPhone, Chrome and Edge on Windows and
 * a Mac), else Opus, at 128 kbit/s in an MP4, by the encoder and the muxer the
 * video export has (lib/mp4export.js). A minute is about 1 MB, so a whole song
 * weighs about what twenty seconds of a WAV does.
 *
 * AND STILL EXACT TO THE SAMPLE. A squeezed file comes back with a moment of
 * silence at its head, and how much is the decoder's own affair (none, 21 ms,
 * 48 ms), which would put a drawing that follows its song that much ahead of
 * its beats, and a gap in a long loop. So a MARK is laid before the song, two
 * thousandths of a second of tone in the quiet: whoever decodes the file finds
 * it (lib/holdtiming.js songAt()) and knows where the song is. It is never
 * heard, for nothing plays from before the song begins. The song's last tenth
 * of a second goes before its first as well, and its first after its last, so
 * the encoder is under way at both ends and a long loop joins.
 *
 * WHERE NOTHING HERE MAKES AAC (Firefox, an iPhone before iOS 26, Linux) a
 * song that is an MP3 or an M4A already, and small enough, goes as the file it
 * is, its stretch said beside it: those play everywhere, and Opus is silent on
 * an older iPhone. Anything else is squeezed as Opus.
 *
 *   posted(state)  what a post carries, at once: a loop's WAV; or a song's
 *                  file once ready() has it, and null until then. { dataUrl,
 *                  duration }
 *   ready(state)   a promise: the song squeezed and kept for the stretch as it
 *                  is now (asked again for the same one, the same promise), or
 *                  null: a loop, a song that goes as it is (`state.file`, its
 *                  data URL), or one nothing here can squeeze
 *   opened(buffer, music)  a song as decoded, or, for one Skribl kept small
 *                  (a post opened to change, a draft of one), the song alone,
 *                  cut out of its file; and its file is kept, so posted again
 *                  as it was it is the very same one, never squeezed twice
 *   small(file)    whether a song may go as the file it is: the server's size
 *
 * NO PER-SURFACE SHIM, deliberately. The obvious shape is a one-line
 * buildPostedLoopWav() in app.js and the same line in flip.js, and that is a
 * 61st name defined in both editors — which verify_surfaces.py ratchets against
 * precisely because every such pair is a fix that has to be made twice. Both
 * post paths call this module directly instead.
 */
(function (global) {
  'use strict';

  function downmixToMono(channels, frames) {
    var n = channels.length;
    if (n === 1) return channels[0];
    var out = new Float32Array(frames);
    for (var i = 0; i < frames; i++) {
      var sum = 0;
      for (var c = 0; c < n; c++) sum += channels[c][i] || 0;
      out[i] = sum / n;
    }
    return out;
  }

  // Same window and the same crossfade fold as buildTrimmedLoopWav — it shares
  // audioloop's loopChannels() so the two bakes can never disagree about WHICH
  // audio the loop is — then mono, at the source's own sample rate.
  function buildPostedLoopWav(state) {
    var AL = global.SkriblAudioLoop;
    var lc = AL.loopChannels(state);
    if (!lc) return null;
    var mono = downmixToMono(lc.channels, lc.frames);
    return { dataUrl: AL.encodeWavFromChannels([mono], lc.sampleRate),
             duration: mono.length / lc.sampleRate };
  }

  /* ---- a whole song (the header, A WHOLE SONG) ---------------------------- */
  var MARK = 0.1, FROM = 0.4, EDGE = 0.1, BITS = 128000;   // seconds: where the mark is, how far on the song begins, what goes round either end
  var MOST = 12000000;                                     // skribl/validation.py MAX_AUDIO_BYTES
  var ANYWHERE = /^data:audio\/(mpeg|mp3|mp4|m4a|x-m4a|aac)[;,]/i;
  var kept = null;

  function near(a, b) { return Math.abs(a - b) < 0.002; }
  function isLong(st) {
    var T = global.SkriblLoopTrim;
    return !!(T && st && st.currentAudioBuffer && T.long(Math.min(st.currentAudioBuffer.duration, st.trimEnd) - st.trimStart));
  }
  function same(k, st) {
    return !!k && k.buffer === st.currentAudioBuffer && near(k.start, st.trimStart) && near(k.end, Math.min(st.trimEnd, k.buffer.duration)) && k.fade === st.loopCrossfadeMs && k.cut === !!st.cut;
  }
  function small(file) { return typeof file === 'string' && (file.length - file.indexOf(',') - 1) * 3 / 4 <= MOST; }
  async function codecFor(rate, n, file) {
    if (typeof AudioEncoder === 'undefined' || !AudioEncoder.isConfigSupported) return null;
    var ways = [['aac', 'mp4a.40.2']];
    if (!(ANYWHERE.test(file || '') && small(file))) ways.push(['opus', 'opus']);
    for (var i = 0; i < ways.length; i++) {
      try {
        var c = { codec: ways[i][1], sampleRate: rate, numberOfChannels: n, bitrate: BITS }, r = await AudioEncoder.isConfigSupported(c);
        if (r && r.supported) return { name: ways[i][0], config: c };
      } catch (e) {}
    }
    return null;
  }
  async function squeeze(st) {
    var lc = global.SkriblAudioLoop.loopChannels(st);
    if (!lc) return null;
    var rate = lc.sampleRate, N = lc.frames, n = Math.min(2, lc.channels.length);
    var c = await codecFor(rate, n, st.file);
    if (!c) return null;
    await global.skriblLoadVendor('mp4muxer');
    var MM = global.Mp4Muxer, wrong = null;
    var mux = new MM.Muxer({ target: new MM.ArrayBufferTarget(), audio: { codec: c.name, numberOfChannels: n, sampleRate: rate }, fastStart: 'in-memory' });
    var enc = new AudioEncoder({ output: function (chunk, meta) {
      try { mux.addAudioChunk(chunk, c.name === 'aac' ? global.SkriblMp4.aacConfig(meta) : meta); } catch (e) { wrong = wrong || e; }
    }, error: function (e) { wrong = wrong || e; } });
    try {
      enc.configure(c.config);
      var mid = Math.round(MARK * rate), head = mid + Math.round(FROM * rate), edge = Math.min(Math.round(EDGE * rate), N), all = head + N + edge, soft = rate / 100, BLOCK = 8192;
      for (var p = 0; p < all; p += BLOCK) {
        var m = Math.min(BLOCK, all - p), d = new Float32Array(m * n);
        for (var k = 0; k < n; k++) {
          var x = lc.channels[k], o = k * m;
          for (var i = 0; i < m; i++) {
            var q = p + i - head, w = (p + i - mid) / rate * 1000;       // the song's own frame; thousandths of a second from the mark
            if (q >= 0) d[o + i] = x[q < N ? q : q - N];
            else if (q >= -edge) d[o + i] = x[N + q] * Math.min(1, (q + edge) / soft);
            else if (w > -1 && w < 1) d[o + i] = 0.9 * Math.pow(Math.cos(Math.PI / 2 * w), 2) * Math.cos(6 * Math.PI * w);
          }
        }
        var ad = new AudioData({ format: 'f32-planar', sampleRate: rate, numberOfFrames: m, numberOfChannels: n, timestamp: Math.round(p / rate * 1e6), data: d });
        enc.encode(ad); ad.close();
        if (wrong) throw wrong;
        if (enc.encodeQueueSize > 24) await new Promise(function (r) { setTimeout(r, 0); });
      }
      await enc.flush();
      if (wrong) throw wrong;
      mux.finalize();
    } finally { try { enc.close(); } catch (e) {} }
    var url = await new Promise(function (ok, no) {
      var r = new FileReader();
      r.onload = function () { ok(String(r.result)); };
      r.onerror = function () { no(r.error || new Error('the song could not be read back')); };
      r.readAsDataURL(new Blob([mux.target.buffer], { type: 'audio/mp4' }));
    });
    return { dataUrl: url, duration: N / rate };
  }
  function ready(st) {
    if (!isLong(st)) return Promise.resolve(null);
    if (same(kept, st)) return kept.going;
    var k = kept = { buffer: st.currentAudioBuffer, start: st.trimStart, end: Math.min(st.trimEnd, st.currentAudioBuffer.duration), fade: st.loopCrossfadeMs, cut: !!st.cut, out: null };
    k.going = squeeze(st).catch(function (e) {
      console.warn('skribl: the song could not be made small', e);
      return null;
    }).then(function (out) {
      k.out = out;
      if (!out && kept === k) kept = null;          // the next ask tries again
      return out;
    });
    return k.going;
  }
  function posted(st) {
    return isLong(st) ? same(kept, st) ? kept.out : null : buildPostedLoopWav(st);
  }
  function opened(b, m) {
    var H = global.SkriblHold, at = H ? H.songAt(b) : 0, rate = b.sampleRate, i = Math.round(at * rate), n = b.length - i - Math.round(EDGE * rate), end = m && +m.trimEnd;
    if (!at || !(n > 0) || typeof AudioBuffer === 'undefined') return b;
    // All of it, as it was posted: to the sample. (What the encoder padded the file's end with is a few hundredths.)
    var whole = end > 0 && Math.abs(n / rate - end) < 0.1;
    if (whole) n = Math.min(b.length - i, Math.round(end * rate));
    var out = new AudioBuffer({ length: n, numberOfChannels: b.numberOfChannels, sampleRate: rate });
    for (var c = 0; c < b.numberOfChannels; c++) out.copyToChannel(b.getChannelData(c).subarray(i, i + n), c);
    if (whole && !(m.trimStart > 0) && !m.crossfadeMs) {
      kept = { buffer: out, start: 0, end: out.duration, fade: 0, cut: false, out: { dataUrl: m.data, duration: end } };
      kept.going = Promise.resolve(kept.out);
    }
    return out;
  }

  var api = {
    downmixToMono: downmixToMono,
    buildPostedLoopWav: buildPostedLoopWav,
    isLong: isLong, ready: ready, posted: posted, opened: opened, small: small
  };
  if (typeof window !== 'undefined') window.SkriblPostedAudio = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
