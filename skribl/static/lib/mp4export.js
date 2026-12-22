/* MP4 export through WebCodecs + the vendored mp4-muxer: one encoder pipeline
 * for both editors (SK312-003, v315). exportViaWebCodecsMp4 was ported from
 * Pad to Flip by copy (0.69 alike by harness/tools/editordup.py), and neither
 * copy had ever been run by a suite until verify_mp4 started clicking each
 * editor's real Video button.
 *
 * What is shared is everything that does not depend on WHAT is drawn: the
 * capability checks, loading the muxer, the video encoder loop, the music loop
 * tiled across the clip into the audio encoder, and the finished container.
 * Each editor keeps its own frames (Pad replays a stroke timeline, Flip steps
 * through pages), its own progress UI and its own download.
 *
 * Everything is capability-gated: prepare() returns null when WebCodecs, an
 * H.264 profile or the muxer is missing, and the caller falls back to the
 * MediaRecorder (WebM) path -- never worse than having no MP4 at all.
 *
 * Editors only; the player does not export.
 */
(function (global) {
  'use strict';

  /* BASELINE FIRST: NO B-FRAMES (Firefox 155, Oct 30). High and Main let an
   * encoder send frames out of the order they show in (B-frames); Chrome's
   * never did, Firefox 155's does, and the vendored mp4-muxer cannot take
   * them: it threw on the third frame and the export handed over a file of
   * 29 frames out of 83. Baseline has no B-frames by definition, and for a
   * line drawing at 6 Mbit/s it looks the same. 42e028 is Constrained
   * Baseline at level 4.0, the reach 640028 had; the rest stay behind it. */
  var AVC = ['avc1.42e028', 'avc1.640028', 'avc1.4d0028', 'avc1.42001f', 'avc1.42e01e'];
  var FPS = 30;

  async function pickAvcCodec(w, h) {
    if (typeof VideoEncoder === 'undefined' || !VideoEncoder.isConfigSupported) return null;
    for (var i = 0; i < AVC.length; i++) {
      try {
        var r = await VideoEncoder.isConfigSupported({ codec: AVC[i], width: w, height: h, bitrate: 6000000, framerate: FPS });
        if (r && r.supported) return AVC[i];
      } catch (e) {}
    }
    return null;
  }

  async function aacSupported(sr, ch) {
    if (typeof AudioEncoder === 'undefined' || !AudioEncoder.isConfigSupported) return false;
    try {
      var r = await AudioEncoder.isConfigSupported({ codec: 'mp4a.40.2', sampleRate: sr, numberOfChannels: ch, bitrate: 128000 });
      return !!(r && r.supported);
    } catch (e) { return false; }
  }

  /* {MM, avcCodec, w, h} ready to encode, or null (no side effects). w and h
   * are rounded down to even: H.264 encoders want even dimensions. */
  async function prepare(width, height) {
    try { await global.skriblLoadVendor('mp4muxer'); } catch (e) { return null; }
    var MM = global.Mp4Muxer;
    if (!(MM && MM.Muxer && MM.ArrayBufferTarget)) return null;
    if (typeof VideoEncoder === 'undefined' || typeof VideoFrame === 'undefined') return null;
    var w = width & ~1, h = height & ~1;
    if (w < 2 || h < 2) return null;
    var avcCodec = await pickAvcCodec(w, h);
    if (!avcCodec) return null;
    return { MM: MM, avcCodec: avcCodec, w: w, h: h };
  }

  function yieldNow() { return new Promise(function (r) { setTimeout(r, 0); }); }

  /* SAFARI'S AAC DESCRIPTION IS A WHOLE DESCRIPTOR (after v325, the owner's
   * iPhone exports). WebCodecs gives the AudioSpecificConfig (two bytes for
   * AAC-LC) as decoderConfig.description, and the muxer writes it into the
   * file's esds. Safari gave a whole MPEG-4 ES_Descriptor instead, with the
   * config buried three levels down, and the muxer wrapped it again: Apple's
   * player coped, but ffmpeg, and every player built on it, read the
   * wrapper's first byte as the config ("audio object type 0") and played the
   * video with no sound. The music itself was all there. So the config is dug
   * out before the muxer sees it; a description that is already a config
   * (Chrome's) passes through untouched, and so does one this cannot read. */
  function descriptor(b, i) {                       // {tag, start, end} of the MPEG-4 descriptor at i
    if (i >= b.length) return null;
    var tag = b[i++], len = 0, n = 0, c;
    do { if (i >= b.length || n++ === 4) return null; c = b[i++]; len = (len << 7) | (c & 0x7f); } while (c & 0x80);
    return i + len > b.length ? null : { tag: tag, start: i, end: i + len };
  }
  function audioConfigIn(b) {
    var es = descriptor(b, b[0] === 0x03 ? 0 : 4);   // a bare descriptor, or an esds body (version and flags first)
    if (!es || es.tag !== 0x03) return null;
    var f = b[es.start + 2], i = es.start + 3;
    if (f & 0x80) i += 2;                            // dependsOn_ES_ID
    if (f & 0x40) i += 1 + (b[i] || 0);              // URL
    if (f & 0x20) i += 2;                            // OCR_ES_ID
    for (var d = descriptor(b, i); d && d.end <= es.end; d = descriptor(b, d.end)) {
      if (d.tag !== 0x04) continue;                  // DecoderConfigDescriptor: 13 bytes, then its own descriptors
      for (var s = descriptor(b, d.start + 13); s && s.end <= d.end; s = descriptor(b, s.end)) {
        if (s.tag === 0x05) return b.slice(s.start, s.end);   // DecoderSpecificInfo: the AudioSpecificConfig
      }
    }
    return null;
  }
  function aacConfig(meta) {
    var dc = meta && meta.decoderConfig, d = dc && dc.description;
    if (!d) return meta;
    var b = d instanceof ArrayBuffer ? new Uint8Array(d) : new Uint8Array(d.buffer, d.byteOffset, d.byteLength);
    if (b[0] !== 0x03 && !(b.length > 4 && b[0] === 0 && b[4] === 0x03)) return meta;   // already a config
    var asc = audioConfigIn(b);
    if (!asc || !asc.length) return meta;
    var cfg = {}, out = {}, k;
    for (k in dc) cfg[k] = dc[k];
    cfg.description = asc;
    for (k in meta) out[k] = meta[k];
    out.decoderConfig = cfg;
    return out;
  }

  /* o: { ready (from prepare), canvas (w x h, the frame source),
   *      durationSec, audio (AudioBuffer of ONE loop, or null; or song()'s,
   *                   a whole song where it is, not copied first),
   *      once                  the audio plays once through, with silence
   *                            after it: a whole song, never begun again under
   *                            a credit or the end of a Flip's last round,
   *      level(sec)            the music's level at sec, 0 to 1, or null for
   *                            full throughout (the credit at the end fades
   *                            it out: lib/exportcredit.js gain),
   *      drawFrame(f, isLast)  paints frame f into canvas (called in order),
   *      aborted()             true to stop, progress(frac, label) }
   * Resolves to the MP4's ArrayBuffer, or null if aborted. Throws on an
   * encoder error; the caller decides the fallback. */
  async function encode(o) {
    var rd = o.ready, MM = rd.MM, w = rd.w, h = rd.h, audio = o.audio;
    var muxer = new MM.Muxer({
      target: new MM.ArrayBufferTarget(),
      video: { codec: 'avc', width: w, height: h },
      audio: audio ? { codec: 'aac', numberOfChannels: audio.numberOfChannels, sampleRate: audio.sampleRate } : undefined,
      fastStart: 'in-memory'      // moov at the front: the file plays while it downloads
    });
    var encErr = null, lastTs = -1;
    /* A frame that comes back out of order (a B-frame, from an encoder that
     * took a profile with them) stops the export as an error, so the caller
     * falls back to WebM, instead of throwing inside the encoder's own
     * callback, where nothing caught it and the export finished a broken file. */
    var vEnc = new VideoEncoder({ output: function (c, m) {
      if (encErr) return;
      if (c.timestamp < lastTs) { encErr = new Error('The encoder sent frames out of order'); return; }
      lastTs = c.timestamp;
      try { muxer.addVideoChunk(c, m); } catch (e) { encErr = e; }
    }, error: function (e) { encErr = e; } });
    // The whole file is held in memory until it is done (fastStart, above), so
    // past a minute and a half it is made a little lighter: a whole song's video
    // is about 70 MB at the most, and ten minutes about 150.
    vEnc.configure({ codec: rd.avcCodec, width: w, height: h, bitrate: Math.round(6000000 * Math.max(1 / 3, Math.min(1, 90 / o.durationSec))), framerate: FPS });
    var aEnc = null;
    if (audio) {
      aEnc = new AudioEncoder({ output: function (c, m) { muxer.addAudioChunk(c, aacConfig(m)); }, error: function (e) { encErr = e; } });
      aEnc.configure({ codec: 'mp4a.40.2', numberOfChannels: audio.numberOfChannels, sampleRate: audio.sampleRate, bitrate: 128000 });
    }
    function close() {
      try { vEnc.close(); } catch (e) {}
      try { if (aEnc) aEnc.close(); } catch (e) {}
    }
    var videoShare = audio ? 0.8 : 1;
    try {
      var frameDurUs = 1000000 / FPS;
      var totalFrames = Math.max(1, Math.ceil(o.durationSec * FPS));
      o.progress(0, 'Encoding video…');
      for (var f = 0; f < totalFrames; f++) {
        if (o.aborted()) { close(); return null; }
        await o.drawFrame(f, f === totalFrames - 1);
        var vf = new VideoFrame(o.canvas, { timestamp: Math.round(f * frameDurUs), duration: Math.round(frameDurUs) });
        vEnc.encode(vf, { keyFrame: (f % (FPS * 2)) === 0 });
        vf.close();
        if (encErr) throw encErr;
        if (vEnc.encodeQueueSize > 8) await yieldNow();
        if ((f & 7) === 0) { o.progress((f / totalFrames) * videoShare); await yieldNow(); }
      }
      await vEnc.flush();
      if (encErr) throw encErr;

      // The music: ONE loop, tiled across the whole clip, in 1024-frame blocks.
      if (audio) {
        o.progress(0.82, 'Encoding audio…');
        var sr = audio.sampleRate, ch = audio.numberOfChannels, loopLen = audio.length;
        var chans = [];
        for (var c = 0; c < ch; c++) chans.push(audio.getChannelData(c));
        var totalSamples = Math.ceil(o.durationSec * sr), blk = 1024, pos = 0, over = o.once ? loopLen : Infinity;
        var level = typeof o.level === 'function' ? o.level : null;
        while (pos < totalSamples) {
          if (o.aborted()) { close(); return null; }
          var n = Math.min(blk, totalSamples - pos);
          var data = new Float32Array(n * ch);          // f32-planar: [ch0…, ch1…]
          for (var k = 0; k < ch; k++) {
            var src = chans[k], off = k * n;
            var m = Math.max(0, Math.min(n, over - pos));      // (silence past a song's end)
            if (level) for (var q = 0; q < m; q++) data[off + q] = src[(pos + q) % loopLen] * level((pos + q) / sr);
            else for (var j = 0; j < m; j++) data[off + j] = src[(pos + j) % loopLen];
          }
          var ad = new AudioData({ format: 'f32-planar', sampleRate: sr, numberOfFrames: n, numberOfChannels: ch,
                                   timestamp: Math.round((pos / sr) * 1000000), data: data });
          aEnc.encode(ad); ad.close();
          if (encErr) throw encErr;
          pos += n;
          if ((pos % (blk * 32)) === 0) { o.progress(0.82 + (pos / totalSamples) * 0.16); await yieldNow(); }
        }
        await aEnc.flush();
      }
      if (encErr) throw encErr;
      muxer.finalize();
      o.progress(1, 'Done!');
      return muxer.target.buffer;
    } finally {
      close();
    }
  }

  /* A WHOLE SONG FOR encode(), where it is: what it asks of an AudioBuffer,
   * read from the song itself (lib/audioloop.js loopChannels). A copy of three
   * and a half minutes is another 80 MB of a phone's memory, on top of the
   * video's. Null when there is no such song. */
  function song(state) {
    var lc = global.SkriblPostedAudio && global.SkriblPostedAudio.isLong(state) ? global.SkriblAudioLoop.loopChannels(state) : null;
    return lc && { numberOfChannels: Math.min(2, lc.channels.length), sampleRate: lc.sampleRate, length: lc.frames, getChannelData: function (c) { return lc.channels[c]; } };
  }

  global.SkriblMp4 = { song: song, pickAvcCodec: pickAvcCodec, aacSupported: aacSupported, prepare: prepare, encode: encode, aacConfig: aacConfig, FPS: FPS };
})(window);
