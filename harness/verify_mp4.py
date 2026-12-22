"""The MP4 export HAPPY path — encode, mux, and check the container.

`verify_muxer.py` already covers the GATE thoroughly: that `pickAvcCodec` returns
falsy on a browser without H.264, that Flip's MP4 path declines rather than
throwing, that the Pad's label promises WebM rather than MP4 it cannot deliver.
What has never been exercised, since v103, is the path where the encoder EXISTS
and an MP4 is actually produced.

That needs a browser with WebCodecs and an H.264 encoder. Playwright's bundled
Chromium does not ship one — `typeof VideoEncoder` is undefined — which is
precisely why this was never verified. So this suite SKIPS rather than pretending,
and CI runs it on a browser that does have it.

Read the skip literally: a skipped run contributes zero assertions and proves
nothing about MP4. It is not a pass.
"""
import json
import os
import sys
from assertions import make_check
import browsing

SKIP_EXIT = 77

results = []
check = make_check(results)


def skip(reason):
    print(f"SUITE-SKIPPED: {reason}")
    raise SystemExit(SKIP_EXIT)


try:
    from playwright.sync_api import sync_playwright
except ImportError:
    skip("playwright is not installed")

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
CHANNEL = os.environ.get("SKRIBL_BROWSER_CHANNEL") or None

with sync_playwright() as p:
    launch = {"channel": CHANNEL} if CHANNEL else {}
    browser = p.chromium.launch(**launch)
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    browsing.goto(page, BASE, "/flip")

    caps = page.evaluate("""async () => {
        if (typeof VideoEncoder === 'undefined') return {webcodecs: false};
        const out = {webcodecs: true, codecs: {}};
        for (const c of ['avc1.42001f', 'avc1.4d0028', 'avc1.640028']) {
            try { out.codecs[c] = !!(await VideoEncoder.isConfigSupported(
                {codec: c, width: 320, height: 240, bitrate: 800000, framerate: 30})).supported; }
            catch (e) { out.codecs[c] = false; }
        }
        return out;
    }""")

    if not caps.get("webcodecs"):
        browser.close()
        skip("this browser has no WebCodecs VideoEncoder — set "
             "SKRIBL_BROWSER_CHANNEL=chrome, or run the CI job that does")
    usable = [c for c, ok in caps.get("codecs", {}).items() if ok]
    if not usable:
        browser.close()
        skip(f"WebCodecs present but no H.264 profile is supported: {caps['codecs']}")

    print(f"\nMP4 — encoder available ({', '.join(usable)})")
    # WITH DIMENSIONS. pickAvcCodec(w, h) feeds them straight to
    # VideoEncoder.isConfigSupported, so calling it bare asked the browser
    # whether it could encode an undefined-by-undefined video, and every
    # candidate profile was declined -- the function returned null and this
    # assertion blamed the page for it. 640x460 is what verify_muxer passes;
    # 320x240 is what the encode block below actually uses, so ask about the
    # size this suite goes on to encode.
    #
    # The mistake survived because this line is unreachable without H.264: the
    # gate above SKIPs first on every browser the sandbox has, and CI could not
    # run at all until the exec bit was fixed. Its first real execution failed
    # here, 11/12, on a browser that does support H.264.
    picked = page.evaluate(
        "async () => (typeof pickAvcCodec === 'function') ? await pickAvcCodec(320, 240) : null")
    check("the page picks a codec rather than declining", bool(picked),
          f"pickAvcCodec(320, 240) -> {picked!r} on a browser that DOES support "
          f"H.264 (isConfigSupported reported {usable})")

    # mp4-muxer stopped being a <script> tag at v218: it is 9,504 B that only
    # matters when somebody exports an MP4, so it is fetched on the click via
    # skriblLoadVendor(). verify_gifenc, verify_muxer and verify_csp were all
    # updated for that; this suite was not, and kept reading window.Mp4Muxer
    # directly. It went unnoticed for five releases because the only browsers
    # that reach this line are ones with H.264 -- which the sandbox does not
    # have (it skips at the gate above) and which CI never got to run, because
    # run_harness.sh was not executable and every job died at exit 126. The
    # first CI run that actually executed failed here:
    #     TypeError: Cannot destructure property 'Muxer' of 'window.Mp4Muxer'
    # Ask for the library the same way the export path does.
    page.evaluate("() => window.skriblLoadVendor('mp4muxer')")
    page.wait_for_timeout(200)
    check("the vendored muxer is loaded once asked for",
          page.evaluate("() => typeof window.Mp4Muxer !== 'undefined'"),
          "skriblLoadVendor('mp4muxer') did not define window.Mp4Muxer")

    # Encode a handful of synthetic frames through the same vendored muxer the
    # export path uses, and inspect the container it produces. This exercises
    # encoder -> muxer -> bytes, which is the half that has never run.
    result = page.evaluate("""async (codec) => {
        const {Muxer, ArrayBufferTarget} = window.Mp4Muxer;
        const target = new ArrayBufferTarget();
        const W = 320, H = 240, FPS = 10, N = 12;
        const muxer = new Muxer({
            target, fastStart: 'in-memory',
            video: {codec: 'avc', width: W, height: H, frameRate: FPS}
        });
        let encoded = 0, encErr = null;
        const enc = new VideoEncoder({
            output: (chunk, meta) => { muxer.addVideoChunk(chunk, meta); encoded++; },
            error: e => { encErr = String(e); }
        });
        enc.configure({codec, width: W, height: H, bitrate: 800000, framerate: FPS});

        const cv = document.createElement('canvas');
        cv.width = W; cv.height = H;
        const ctx = cv.getContext('2d');
        for (let i = 0; i < N; i++) {
            ctx.fillStyle = i % 2 ? '#101418' : '#e0c060';
            ctx.fillRect(0, 0, W, H);
            ctx.fillStyle = '#ffffff';
            ctx.fillRect((i * 20) % W, 100, 40, 40);
            const frame = new VideoFrame(cv, {timestamp: (i * 1e6) / FPS,
                                              duration: 1e6 / FPS});
            enc.encode(frame, {keyFrame: i === 0});
            frame.close();
        }
        await enc.flush();
        enc.close();
        muxer.finalize();
        const buf = new Uint8Array(target.buffer);

        // Walk the top-level boxes: 4-byte big-endian size, 4-char type.
        const boxes = [];
        let off = 0;
        const dv = new DataView(buf.buffer);
        while (off + 8 <= buf.length && boxes.length < 24) {
            const size = dv.getUint32(off);
            const type = String.fromCharCode(buf[off+4], buf[off+5], buf[off+6], buf[off+7]);
            boxes.push({type, size});
            if (size < 8) break;
            off += size;
        }
        return {bytes: buf.length, encoded, encErr, boxes,
                brand: String.fromCharCode(buf[8], buf[9], buf[10], buf[11])};
    }""", usable[0])

    check("the encoder produced chunks", result["encoded"] > 0,
          f"{result['encoded']} chunks")
    check("no encoder error", not result["encErr"], str(result["encErr"]))
    check("the muxer produced a non-trivial file", result["bytes"] > 1024,
          f"{result['bytes']} bytes")

    types = [b["type"] for b in result["boxes"]]
    check("the file starts with an ftyp box", types[:1] == ["ftyp"], str(types[:3]))
    check("the brand is an ISO-BMFF/MP4 brand",
          result["brand"].startswith(("isom", "mp42", "avc1", "iso")),
          repr(result["brand"]))
    check("it contains a moov box (without it nothing can play the file)",
          "moov" in types, str(types))
    check("it contains an mdat box (the actual samples)", "mdat" in types, str(types))
    check("box sizes tile the file exactly, with no gap or overrun",
          sum(b["size"] for b in result["boxes"]) == result["bytes"],
          f"boxes sum {sum(b['size'] for b in result['boxes'])} vs file {result['bytes']}")
    check("fastStart put moov BEFORE mdat, so the file streams",
          "moov" in types and "mdat" in types
          and types.index("moov") < types.index("mdat"),
          str(types))
    check("no page errors during the export", not errors, "; ".join(errors[:2]))

    # ---- THE EDITORS' OWN EXPORT, clicked, on each editor (v315). ----------
    # Everything above drives the vendored muxer with synthetic frames. NEITHER
    # editor's exportViaWebCodecsMp4 had ever run anywhere: the sandbox has no
    # WebCodecs, and this suite did not call it. So the real button is pressed
    # on each editor and the file it hands to the download is inspected --
    # captured at URL.createObjectURL, which both editors' downloads go
    # through. video/mp4 (not the WebM fallback) proves the WebCodecs path was
    # taken; the boxes prove the file is a streamable MP4 with one video track.
    CAPTURE = """
      window.__exports = [];
      const _mk = URL.createObjectURL.bind(URL);
      URL.createObjectURL = function (obj) {
        if (obj && obj.type && obj.type.indexOf('video/') === 0) window.__exports.push(obj);
        return _mk(obj);
      };"""
    INSPECT = """async () => {
        const blob = window.__exports[window.__exports.length - 1];
        const buf = new Uint8Array(await blob.arrayBuffer()), dv = new DataView(buf.buffer);
        const boxes = []; let off = 0, moov = null;
        while (off + 8 <= buf.length && boxes.length < 24) {
            const size = dv.getUint32(off);
            const type = String.fromCharCode(buf[off+4], buf[off+5], buf[off+6], buf[off+7]);
            boxes.push({type, size}); if (type === 'moov') moov = buf.subarray(off, off + size);
            if (size < 8) break; off += size;
        }
        let traks = 0;
        if (moov) for (let i = 0; i + 4 <= moov.length; i++)
            if (moov[i] === 0x74 && moov[i+1] === 0x72 && moov[i+2] === 0x61 && moov[i+3] === 0x6b) traks++;
        return {type: blob.type, bytes: buf.length, boxes, traks}; }"""

    def _draw(pg, sel, x0, y0, n=24):
        box = pg.locator(sel).bounding_box()
        pg.mouse.move(box["x"] + x0, box["y"] + y0); pg.mouse.down()
        for i in range(n):
            pg.mouse.move(box["x"] + x0 + i * 6, box["y"] + y0 + (i % 5) * 8)
            pg.wait_for_timeout(15)
        pg.mouse.up()

    import math as _m, struct as _st
    def _wav(seconds=2.0, rate=44100):
        n = int(seconds * rate)
        fr = b"".join(_st.pack("<h", int(9000 * _m.sin(2 * _m.pi * 330 * i / rate))) for i in range(n))
        return (b"RIFF" + _st.pack("<I", 36 + len(fr)) + b"WAVEfmt " + _st.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
                + b"data" + _st.pack("<I", len(fr)) + fr)
    AAC = page.evaluate("""async () => (typeof AudioEncoder !== 'undefined' && AudioEncoder.isConfigSupported)
        ? !!(await AudioEncoder.isConfigSupported({codec: 'mp4a.40.2', sampleRate: 44100, numberOfChannels: 1, bitrate: 128000})).supported
        : false""")
    print(f"  (AAC encoding in this browser: {AAC})")

    # KEEP THE FILES, WHEN ASKED (after v325). An auditor asked for the
    # real-Chrome exports themselves, not only this suite's word for them.
    # With SKRIBL_KEEP_EXPORTS naming a directory, each file inspected below
    # is also written there (pad.mp4, flip-music.mp4, ...) for the mp4 CI
    # job's ffprobe report; unset, nothing is written. Keeping is evidence,
    # not a check: a file that cannot be written is said, and the CI step
    # that counts the files is what fails.
    KEEP = os.environ.get("SKRIBL_KEEP_EXPORTS")
    BYTES = """async () => {
        const u = new Uint8Array(await window.__exports[window.__exports.length - 1].arrayBuffer());
        let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
        return btoa(s); }"""

    # Two passes per editor. Silent: the video path. With music: the shared
    # encoder also tiles the loop into the audio track -- or, where AAC cannot
    # be encoded, the export must fall back to WebM rather than ship a silent MP4.
    for editor, music in (("Pad", False), ("Flip", False), ("Pad", True), ("Flip", True)):
        pg = browser.new_page(viewport={"width": 1280, "height": 900})
        perrs = []
        pg.on("pageerror", lambda e: perrs.append(str(e)))
        pg.add_init_script(CAPTURE)
        route = "/skribl-pad" if editor == "Pad" else "/flip"
        browsing.goto(pg, BASE, route)
        if music:
            pg.set_input_files("#musicInput", files=[{"name": "m.wav", "mimeType": "audio/wav", "buffer": _wav()}])
            pg.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer", timeout=30000)
        if editor == "Pad":
            _draw(pg, "#canvas", 80, 80)
            pg.evaluate("() => document.getElementById('exportItem').click()")
        else:
            for i in range(3):
                if i: pg.evaluate("() => addFrame()")
                _draw(pg, "#pad", 90 + i * 15, 100)
            pg.evaluate("() => openExportSheet()")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { " + browsing.MAKE_VIDEO + "; }" if editor == "Pad" else "() => document.getElementById('exportVideo').click()")
        try:
            pg.wait_for_function("() => window.__exports.length > 0", timeout=90000)
            got = pg.evaluate(INSPECT)
        except Exception as e:
            got = {"type": None, "bytes": 0, "boxes": [], "traks": 0, "error": str(e)[:160]}
        if KEEP and got["bytes"]:
            try:
                import base64
                name = editor.lower() + ("-music" if music else "") + (".mp4" if got["type"] == "video/mp4" else ".webm")
                os.makedirs(KEEP, exist_ok=True)
                with open(os.path.join(KEEP, name), "wb") as fh:
                    fh.write(base64.b64decode(pg.evaluate(BYTES)))
                print(f"  (kept {name}: {got['bytes']} B)")
            except Exception as e:
                print(f"  (could not keep the {editor} export: {e})")
        types = [b["type"] for b in got["boxes"]]
        tag = editor + (" with music" if music else "")
        if music and not AAC:
            check(f"{tag}: no AAC here, so the export fell back to WebM rather than a silent MP4",
                  got["type"] == "video/webm", f"{got.get('type')} {got.get('error', '')}")
        else:
            check(f"{tag}: the Video button produced an MP4, not the WebM fallback",
                  got["type"] == "video/mp4", f"{got.get('type')} {got.get('error', '')}")
            check(f"{tag}: ftyp first, moov before mdat (streamable), boxes tile the file",
                  types[:1] == ["ftyp"] and "moov" in types and "mdat" in types
                  and types.index("moov") < types.index("mdat")
                  and sum(b["size"] for b in got["boxes"]) == got["bytes"], f"{types} {got['bytes']} B")
            want = 2 if music else 1
            check(f"{tag}: {want} track(s) ({'video + audio' if music else 'video'}), and the file is not a stub",
                  got["traks"] == want and got["bytes"] > 4096, f"{got['traks']} trak, {got['bytes']} B")
        check(f"{tag}: no page errors during its export", not perrs, "; ".join(perrs[:2]))
        pg.close()

    browser.close()

bad = [r for r in results if not r[0]]
print(f"\n{'='*62}\n{len(results)-len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
