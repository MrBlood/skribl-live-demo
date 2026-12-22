#!/usr/bin/env python3
"""Skribl's ears: a new song's pick starts on a bar and is whole bars long,
on the beat Skribl heard (step 3 of the music plan, "the part that loops
best, on the beat"; the mock, with songs to hear, and the owner: "all yes").

THE SONGS ARE MADE IN THE PAGE (harness/songsynth.py), so where every beat
and every bar falls is known exactly, and every row is held to that, never to
the ears' own numbers. A steady song at 124 a minute (an intro of chords and hi-hats, then
the drums); a swung one at 88 (32 beats would be over the 20s a loop can be);
a live band speeding up from 100 to 102, every hit a little early or late; a
rock beat at 120 whose kicks, an 808's with no click, fall between its
snares; slow chords with no drums; and three that must not be heard as a
beat: a steady tone and a sweeping one, the kind of song the other music
suites load, and sounds starting at random, as rain does. Each of the two things that make
a beat steady has one of them only it can tell (lib/musicears.js): the sweep
gathers round a beat's circle but has no sound starting on its beats, and the
rain has sounds on most beats but gathers round no circle.

  ON THE BEAT. A new song with a steady beat starts on the bar where the
  drums come in, within 10ms, and is 32 beats long by the song's own beats,
  within 10ms (the swung song 16, from its groove's first bar; the band 32,
  within 15ms of its bars). The beat heard is the song's, to a twentieth of
  a beat a minute, on the loop's start, and marked heard; the one line
  counts it ("32 beats") under Skribl's pick, and the beat line says so
  ("124 beats a minute, heard by Skribl · tap to change it"), having said
  "Listening for the beat…" while it listened. The rock beat is heard at
  120, not at 60 on its snares (the flux hears a kick least), and its pick
  is 32 of its beats from the bar where its drums come in. Decoded at
  48 kHz, as phones and Windows decode, the swung song is heard as it is at
  44.1 (it was heard at 176).

  KIND. The loop glides to its pick and the beat marks fade in, read on every
  animation frame; at once under Reduce Motion. With no steady beat (slow
  chords, a tone, a sweep, rain) the pick is today's, the first 20 seconds,
  no beat is set, and the beat line says Skribl didn't hear one. A loop
  moved, or a beat tapped, before Skribl has listened stays as it is. Back to
  Skribl's pick goes to the heard pick and beat, and the loop's Undo brings
  back the loop and the beat that were there.

  THE PAD'S LENGTH. With a drawing, whole bars nearest it (the owner's pick):
  a 7-second drawing gets 16 beats.

  BEATS (the owner: "There should be ways to have skribl pick 4 or 8 16
  32"; of the mock, "All yes if it's intuitive"). A count tapped on Skribl's
  pick is Skribl's pick for that many beats where the loop is: from the
  steady song's 32, 8 is inside the loop (picked from the whole song it was
  at 23.5s, the loop at 4.2s), on a bar and 8 of the song's beats long; it is
  still Skribl's pick, and the way back never shows on the way there. Undo
  brings back the 32 and its beat. Longer, 16 from that 8 is around it and
  keeps its start, and Undo of it brings back the 8, still Skribl's pick. A
  band that speeds up keeps the start to the millisecond from its 4 to its
  32 (its bars sit a little apart in each stretch heard). A loop of the
  person's own, its start a beat past the bar, keeps its start.

  KEPT. The loop and the heard beat come back after a reload, still "heard
  by Skribl". The song brought back is heard again, once and quietly: the
  loop and the beat stay as kept, and it is still Skribl's pick (not heard
  again, the pick said "Back to Skribl's pick", and that went to the song's
  first 20 seconds, 40.8 beats from 0:00); while Skribl hears it, Skribl's
  pick is not lit nor the way back offered; moved, the way back (Skribl's
  pick, in the Length door) goes to the heard pick. Snap to the beat's switch
  keeps it heard. (`tag` below is Skribl's pick lit, as the pick line's tag
  said it until the four doors.)

Every row runs on the Pad and on Flip, on a phone: one drawer
(lib/musicdrawer.js) and one pair of ears (lib/musicears.js).
"""
import base64
import json
import os
import re
import sys

from assertions import make_check

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that Skribl hears a song's beat.")
    raise SystemExit(77)
import browsing  # noqa: E402
import waits  # noqa: E402

# For calibration: MUSICEARS_ONLY=Pad (or Flip) runs one editor, and
# MUSICEARS_PART=beat (glide, none, pad, beats, kind, kept, back, listening, worker, late) one part. A real run sets neither.
ONLY = os.environ.get("MUSICEARS_ONLY", "")
PART = os.environ.get("MUSICEARS_PART", "")
EDITORS = [e for e in (("Pad", "/skribl-pad"), ("Flip", "/flip")) if not ONLY or e[0] == ONLY]
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)


def eds(name):
    """The editors a part runs on: none, when calibration asks for another part."""
    return EDITORS if not PART or PART == name else []


# THE SONGS, synthesised in the page (harness/songsynth.py): drums, bass,
# chords and a plucked lead, a section at a time, with every beat's and
# every bar's time kept; the songs in three are verify_musicthree's.
from songsynth import SYNTH, SPECS  # noqa: E402

STATE = """() => { const tl = document.getElementById('musicTimeline'), p = tl && tl._painted;
  return { s: trimStart, e: trimEnd, d: audioDuration, xf: loopCrossfadeMs, tempo: musicTempo,
           line: (document.getElementById('musicPickText') || {}).textContent || '',
           tag: ((c) => !!c && c.getAttribute('aria-pressed') === 'true')(document.getElementById('musicPickCard')),
           back: ((c) => !!c && c.getAttribute('aria-pressed') !== 'true' && !c.disabled)(document.getElementById('musicPickCard')),
           undo: !(document.getElementById('musicUndo') || { disabled: true }).disabled,
           beat: (document.getElementById('musicTempo') || {}).textContent || '', beatIn: p ? p.beatIn : null }; }"""
# Every animation frame from now: the loop's ends, how far the marks have
# faded in, and the beat line's words (the glide, the fade and "Listening").
RECORD = """() => { window.__rec = []; const t0 = performance.now();
  (function tick() { const tl = document.getElementById('musicTimeline'), p = tl && tl._painted;
    window.__rec.push({ t: performance.now() - t0, s: trimStart, e: trimEnd, bi: p && musicTempo ? p.beatIn : null,
                        w: (document.getElementById('musicTempo') || {}).textContent || '', tempo: !!musicTempo });
    if (window.__rec.length < 900) requestAnimationFrame(tick); })(); }"""
# Every animation frame from just before a tap on Beats: the loop's start,
# and whether Skribl's pick is lit (`tag`, as the pick line's tag said until
# the four doors) and the way back is offered; and when the tap landed.
TAGS = """() => { const out = window.__rec = [], t0 = performance.now(), q = (id) => document.getElementById(id), card = q('musicPickCard');
  window.__tapAt = null;
  q('musicBeatsSeg').addEventListener('click', () => { window.__tapAt = performance.now() - t0; }, { capture: true, once: true });
  (function f() { const lit = card.getAttribute('aria-pressed') === 'true';
    out.push([performance.now() - t0, trimStart, lit, !lit && !card.disabled]);
    if (performance.now() - t0 < 800) requestAnimationFrame(f); })(); }"""
# Skribl's answer held until released, so what a person does meanwhile can be done.
HOLD = """() => { const E = window.SkriblEars, real = E.listen; window.__held = [];
  E.listen = (buf, done) => { let h = null; window.__held.push(() => { h = real(buf, done); }); return { cancel() { if (h) h.cancel(); } }; }; }"""
RELEASE = "() => { (window.__held || []).splice(0).forEach((go) => go()); }"
# How many times the ears are asked to listen, from before the page's scripts
# run; each answer held until RELEASE, so what shows while Skribl listens can
# be read.
COUNT_INIT = """Object.defineProperty(window, 'SkriblEars', { configurable: true, get() { return this.__ears; },
  set(v) { const real = v.listen; window.__held = [];
    v.listen = function (b, d) { window.__listens = (window.__listens || 0) + 1; let h = null;
      window.__held.push(() => { h = real(b, d); }); return { cancel() { if (h) h.cancel(); } }; }; this.__ears = v; } });"""
LONGDRAW = """(secs) => { strokes.length = 0;
  for (let i = 0; i <= secs * 20; i++) strokes.push({ x: 40 + (i % 20) * 9, y: 60 + Math.floor(i / 20) % 8 * 20, color: '#7c5cff', size: 6, t: i * 50, start: i % 20 === 0 });
  updateDrawingTimeLabels(); }"""
EARS_DONE = "() => !!window.__earsDone"
# The page's audio at 48 kHz, as phones and Windows decode (this box's Chromium decodes at 44.1).
AT48K = """(() => { const A = window.AudioContext; if (!A) return;
  window.AudioContext = class extends A { constructor(o) { super(Object.assign({ sampleRate: 48000 }, o || {})); } }; })();"""
LISTENED = """() => { const E = window.SkriblEars; if (!E || E.__wrapped) return; const real = E.listen; E.__wrapped = true;
  E.listen = (b, d) => real(b, (H) => { d(H); window.__earsDone = true; }); }"""

SONGS = {}


def songs(b):
    c = b.new_context()
    q = c.new_page()
    browsing.goto(q, BASE, "/skribl-pad")
    for name, spec in SPECS.items():
        r = q.evaluate(SYNTH, spec)
        SONGS[name] = {"file": {"name": name + ".wav", "mimeType": "audio/wav", "buffer": base64.b64decode(r["wav"])},
                       "truth": r["truth"], "seconds": r["seconds"]}
    c.close()


def editor(b, path, *, still=False, init=None, late=None):
    """`late`: what becomes of the ears' own file, a route's handler; they are not waited for then."""
    c = waits.instrument(b.new_context(reduced_motion="reduce" if still else "no-preference", **PHONE))
    if late:
        c.route(re.compile(r"/lib/musicears\.js"), late)
    if init:
        c.add_init_script(init)
    q = c.new_page()
    errs = []
    q.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(q, BASE, path)
    q.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
    if late is None:
        browsing.ears(q)
    q.evaluate(LISTENED)
    return c, q, errs


def add(q, name, wait=True):
    browsing.pad_drawer(q, "music")
    q.set_input_files("#musicInput", SONGS[name]["file"])
    q.wait_for_function("(d) => document.getElementById('musicUploadBtn').classList.contains('loaded') && !!currentAudioBuffer"
                        " && Math.abs(audioDuration - d) < 0.2", arg=SONGS[name]["seconds"], timeout=20000)
    if wait:
        q.wait_for_function(EARS_DONE, timeout=20000)
        waits.settle(q, 600)
    return q.evaluate(STATE)


def length_door(q):
    """The Length door open: Skribl's pick, Beats and their Undo are in it."""
    t = '#musicDoors .dp-tile[data-dp="length"]'
    if q.get_attribute(t, "aria-expanded") != "true":
        q.click(t); waits.settle(q, 400)


def tap(q, sel):
    """A real click on a count of Beats (or on Skribl's pick, or on the loop's
    Undo), with the Length door open, then the glide: a control a broken
    build hides makes a row say so in red, not a timeout."""
    length_door(q)
    try:
        q.click(sel if str(sel).startswith("#") else f'#musicBeatsSeg button[data-beats="{sel}"]', timeout=3000)
    except Exception:
        return False
    waits.settle(q, 500)
    return True


def heard_len(st):
    n = st["e"] - st["s"]
    return n - min(st["xf"] / 1000, n / 2)


def nearest(ts, t):
    return min(ts, key=lambda v: abs(v - t))


def bars_from(truth, start, k):
    """The song's own length of k beats from the bar nearest `start`."""
    db = nearest(truth["downbeats"], start)
    j = min(range(len(truth["beats"])), key=lambda i: abs(truth["beats"][i] - db))
    return truth["beats"][j + k] - truth["beats"][j] if j + k < len(truth["beats"]) else None


with sync_playwright() as p:
    b = p.chromium.launch()
    songs(b)
    T = SONGS["steady"]["truth"]

    print("\nON THE BEAT -- a new song starts on a bar, whole bars long, on the beat heard")
    for name, path in eds("beat"):
        c, q, errs = editor(b, path)
        q.evaluate(RECORD)
        st = add(q, "steady")
        rec = q.evaluate("() => window.__rec")
        check(f"{name}: a new song with a steady beat starts on the bar where the drums come in, within 10ms",
              abs(st["s"] - T["drums"][0]) <= 0.010, f"start {st['s']:.4f}, the drums come in at {T['drums'][0]:.4f}")
        L, want = heard_len(st), bars_from(T, st["s"], 32)
        check(f"{name}: it is 32 beats long by the song's own beats, within 10ms",
              want is not None and abs(L - want) <= 0.010, f"heard {L:.4f}s, 32 beats from that bar {want}")
        tp = st["tempo"] or {}
        check(f"{name}: the beat heard is the song's, on the loop's start, and marked heard",
              abs(tp.get("bpm", 0) - 124) <= 0.05 and abs(tp.get("phase", -1) - st["s"]) <= 0.001 and tp.get("heard") is True,
              f"tempo {tp}, start {st['s']:.4f}")
        check(f"{name}: the one line counts it under Skribl's pick",
              "32 beats" in st["line"] and st["tag"] and not st["back"], f"line {st['line']!r}, tag {st['tag']}, back {st['back']}")
        check(f"{name}: the beat line says it was heard",
              st["beat"] == "124 beats a minute, heard by Skribl\u00a0· tap to change it", repr(st["beat"]))
        said = [r["w"] for r in rec]
        check(f"{name}: while it listened the beat line said so",
              any(w == "Listening for the beat…" for w in said), " | ".join(dict.fromkeys(said))[:200])
        check(f"{name}: nothing went wrong on the page", not errs, "; ".join(errs)[:200])
        c.close()

        c, q, errs = editor(b, path)
        st = add(q, "swung")
        TS = SONGS["swung"]["truth"]
        L, want = heard_len(st), bars_from(TS, st["s"], 16)
        check(f"{name}: at 88 a minute (32 beats would be over 20s) it is 16 beats from the groove's first bar, within 10ms",
              abs(st["s"] - TS["drums"][0]) <= 0.010 and want is not None and abs(L - want) <= 0.010
              and abs((st["tempo"] or {}).get("bpm", 0) - 88) <= 0.05,
              f"start {st['s']:.4f} (groove {TS['drums'][0]:.4f}), heard {L:.4f}s against {want}, tempo {st['tempo']}")
        c.close()

        c, q, errs = editor(b, path)
        st = add(q, "band")
        TB = SONGS["band"]["truth"]
        L, want = heard_len(st), bars_from(TB, st["s"], 32)
        off = st["s"] - nearest(TB["downbeats"], st["s"])
        check(f"{name}: a band speeding up starts within 15ms of a bar and is 32 of its beats long, within 15ms",
              abs(off) <= 0.015 and want is not None and abs(L - want) <= 0.015,
              f"start {st['s']:.4f} ({off * 1000:+.1f}ms from a bar), heard {L:.4f}s against {want}")
        c.close()

        c, q, errs = editor(b, path)
        st = add(q, "rock")
        TR, tp = SONGS["rock"]["truth"], st["tempo"] or {}
        L, want = heard_len(st), bars_from(TR, st["s"], 32)
        check(f"{name}: a rock beat at 120, an 808's kicks between its snares, is heard at 120, not at 60 on its snares",
              abs(tp.get("bpm", 0) - 120) <= 0.05 and tp.get("heard") is True and "32 beats" in st["line"],
              f"tempo {tp}, line {st['line']!r}")
        check(f"{name}: and its pick is 32 of its beats from the bar where its drums come in, within 10ms",
              abs(st["s"] - TR["drums"][0]) <= 0.010 and want is not None and abs(L - want) <= 0.010,
              f"start {st['s']:.4f} (the drums come in at {TR['drums'][0]:.4f}), heard {L:.4f}s against {want}")
        c.close()

        c, q, errs = editor(b, path, init=AT48K)
        st = add(q, "swung")
        rate = q.evaluate("() => currentAudioBuffer.sampleRate")
        L, want = heard_len(st), bars_from(TS, st["s"], 16)
        check(f"{name}: decoded at 48 kHz, as phones and Windows decode, the swung song is heard as at 44.1: 88 a minute, 16 beats from its groove's first bar",
              rate == 48000 and abs((st["tempo"] or {}).get("bpm", 0) - 88) <= 0.05
              and abs(st["s"] - TS["drums"][0]) <= 0.010 and want is not None and abs(L - want) <= 0.010,
              f"decoded at {rate}; start {st['s']:.4f} (groove {TS['drums'][0]:.4f}), heard {L:.4f}s against {want}, tempo {st['tempo']}")
        c.close()

    print("\nKIND -- the loop glides to its pick and the marks fade in; at once under Reduce Motion")
    for name, path in eds("glide"):
        for still in (False, True):
            c, q, errs = editor(b, path, still=still)
            q.evaluate(RECORD)
            st = add(q, "steady")
            rec = q.evaluate("() => window.__rec")
            moving = [r for r in rec if 0.01 < r["s"] < st["s"] - 0.01]
            fading = [r for r in rec if r["bi"] is not None and 0.02 < r["bi"] < 0.98]
            if not still:
                check(f"{name}: the loop glides to its pick, frame by frame",
                      len(moving) >= 3 and all(b2["s"] >= a["s"] - 1e-6 for a, b2 in zip(moving, moving[1:])),
                      f"{len(moving)} frames on the way: " + ", ".join(f"{r['s']:.2f}" for r in moving[:8]))
                check(f"{name}: and the beat marks fade in, frame by frame",
                      len(fading) >= 3 and all(b2["bi"] >= a["bi"] for a, b2 in zip(fading, fading[1:])),
                      f"{len(fading)} frames fading: " + ", ".join(f"{r['bi']:.2f}" for r in fading[:8]))
            else:
                first = next((r for r in rec if r["bi"] is not None), None)
                check(f"{name}: under Reduce Motion the loop and the marks are there at once",
                      not moving and not fading and first is not None and first["bi"] == 1,
                      f"{len(moving)} frames moving, {len(fading)} fading, first {first}")
            c.close()

    print("\nNO STEADY BEAT -- the pick is today's and nothing is set")
    for name, path in eds("none"):
        for song, what in (("chords", "slow chords"), ("tone", "a steady tone"), ("sweep", "a sweeping tone"),
                           ("scatter", "sounds starting at random, as rain does")):
            c, q, errs = editor(b, path)
            st = add(q, song)
            check(f"{name}: with {what}, the pick is today's, the first 20 seconds, and no beat is set",
                  abs(st["s"]) < 1e-6 and abs(st["e"] - min(20, st["d"])) < 1e-3 and st["tempo"] is None,
                  f"loop {st['s']:.3f}-{st['e']:.3f} of {st['d']:.2f}s, tempo {st['tempo']}")
            check(f"{name}: with {what}, the beat line says Skribl didn't hear one",
                  st["beat"] == "Skribl didn’t hear a steady beat. Tap along with the music to count one.", repr(st["beat"]))
            c.close()

    print("\nTHE PAD'S LENGTH -- with a drawing, whole bars nearest it")
    for name, path in [e for e in eds("pad") if e[0] == "Pad"]:
        c, q, errs = editor(b, path)
        q.evaluate(LONGDRAW, 7)
        secs = q.evaluate("() => getPlaybackDuration() / 1000")
        st = add(q, "steady")
        L = heard_len(st)
        check(f"{name}: a {secs:.1f}-second drawing gets 16 beats, the count nearest it, from the bar where the drums come in",
              abs(st["s"] - T["drums"][0]) <= 0.010 and abs(L - bars_from(T, st["s"], 16)) <= 0.010 and "16 beats" in st["line"],
              f"start {st['s']:.4f}, heard {L:.4f}s, line {st['line']!r}")
        c.close()

    print("\nBEATS -- a count tapped on Skribl's pick is Skribl's pick for that many, where the loop is")
    for name, path in eds("beats"):
        c, q, errs = editor(b, path)
        st = add(q, "steady")
        check(f"{name}: what Skribl does once it has listened is not a step: the loop's Undo is still greyed",
              not st["undo"], f"undo {st['undo']} after the pick it glided to, {st['s']:.3f}-{st['e']:.3f}")
        length_door(q)
        q.evaluate("() => document.getElementById('musicBeatsRow').scrollIntoView({ block: 'center' })"); q.wait_for_timeout(300)
        q.evaluate(TAGS)
        tap(q, 8)
        a8 = q.evaluate(STATE)
        rec, at = q.evaluate("() => window.__rec"), q.evaluate("() => window.__tapAt")
        after = [f for f in rec if at is not None and f[0] >= at]
        L, want = heard_len(a8), bars_from(T, a8["s"], 8)
        off = a8["s"] - nearest(T["downbeats"], a8["s"])
        check(f"{name}: from the pick's 32 beats, 8 is inside the loop, on a bar within 10ms, and 8 of the song's beats long within 10ms",
              st["s"] - 1e-6 <= a8["s"] and a8["e"] <= st["e"] + 1e-6 and abs(off) <= 0.010 and want is not None and abs(L - want) <= 0.010,
              f"the pick {st['s']:.3f}-{st['e']:.3f}; 8: {a8['s']:.4f}-{a8['e']:.4f} ({off * 1000:+.1f}ms from a bar), heard {L:.4f}s against {want}")
        way = [f for f in after if abs(f[1] - st["s"]) > 1e-6 and abs(f[1] - a8["s"]) > 1e-6]
        check(f"{name}: it is still Skribl's pick, and the way back never shows on the way there; Undo is offered",
              a8["tag"] and not a8["back"] and a8["undo"] and len(way) >= 3 and all(f[2] and not f[3] for f in after),
              f"tag {a8['tag']}, the way back {a8['back']}, Undo {a8['undo']}; {len(way)} frames on the way, "
              f"{sum(1 for f in after if not f[2] or f[3])} of {len(after)} without the tag or with the way back")
        tap(q, "#musicUndo")
        u = q.evaluate(STATE)
        check(f"{name}: Undo brings back the pick's 32 beats and their beat",
              abs(u["s"] - st["s"]) < 1e-9 and abs(u["e"] - st["e"]) < 1e-9 and u["tempo"] == st["tempo"] and u["tag"] and not u["back"],
              f"{u['s']:.4f}-{u['e']:.4f}, tempo {u['tempo']} (the pick's {st['tempo']}), tag {u['tag']}")
        tap(q, 8)
        e8 = q.evaluate(STATE)
        tap(q, 16)
        a16 = q.evaluate(STATE)
        L16, want16 = heard_len(a16), bars_from(T, a16["s"], 16)
        check(f"{name}: longer, 16 from that 8 is around it and keeps its start, where it joins as well, 16 of the song's beats long within 10ms",
              abs(a16["s"] - e8["s"]) < 1e-9 and a16["e"] >= e8["e"] - 1e-6 and want16 is not None and abs(L16 - want16) <= 0.010 and a16["tag"],
              f"the 8 {e8['s']:.4f}-{e8['e']:.4f}; 16: {a16['s']:.4f}-{a16['e']:.4f}, heard {L16:.4f}s against {want16}, tag {a16['tag']}")
        tap(q, "#musicUndo")
        u8 = q.evaluate(STATE)
        check(f"{name}: and Undo of it brings back the 8, still Skribl's pick",
              abs(u8["s"] - e8["s"]) < 1e-9 and abs(u8["e"] - e8["e"]) < 1e-9 and u8["tag"] and not u8["back"],
              f"{u8['s']:.4f}-{u8['e']:.4f}, tag {u8['tag']}, the way back {u8['back']}")
        check(f"{name}: nothing went wrong on the page", not errs, "; ".join(errs)[:200])
        c.close()

        c, q, errs = editor(b, path)
        st = add(q, "band")
        TB = SONGS["band"]["truth"]
        tap(q, 4)
        a4 = q.evaluate(STATE)
        tap(q, 32)
        a32 = q.evaluate(STATE)
        off = a4["s"] - nearest(TB["downbeats"], a4["s"])
        L, want = heard_len(a32), bars_from(TB, a32["s"], 32)
        check(f"{name}: a band speeding up, from its 4 beats (on a bar within 15ms), 32 keeps the start to the millisecond, 32 of its beats long within 15ms",
              "4 beats" in a4["line"] and abs(off) <= 0.015 and abs(a32["s"] - a4["s"]) < 0.0005 and want is not None and abs(L - want) <= 0.015,
              f"the 4 {a4['s']:.4f}-{a4['e']:.4f} ({off * 1000:+.1f}ms from a bar); 32: {a32['s']:.4f}-{a32['e']:.4f}, heard {L:.4f}s against {want}")
        c.close()

        c, q, errs = editor(b, path)
        st = add(q, "steady")
        p = 60 / st["tempo"]["bpm"]
        q.evaluate("(p) => { trimStart += p; trimEnd += p; updateTrimUI(); }", p)
        own = q.evaluate(STATE)
        tap(q, 8)
        a = q.evaluate(STATE)
        check(f"{name}: a loop of the person's own, its start a beat past the bar, keeps its start: 8 beats from it, theirs and not Skribl's pick",
              not own["tag"] and abs(a["s"] - own["s"]) < 1e-9 and abs(heard_len(a) - 8 * p) < 1e-6 and not a["tag"],
              f"their loop {own['s']:.4f}-{own['e']:.4f} (tag {own['tag']}); 8: {a['s']:.4f}-{a['e']:.4f}, heard {heard_len(a) / p:.3f} beats, tag {a['tag']}")
        c.close()

    # HEARD IS KEPT (the owner's yes, after v330: "It finds a beat, just not
    # in flip"): a loop moved before Skribl answered stays where it was put,
    # and the beat Skribl heard is set beside it (it was dropped: no beat,
    # the magnet grey, "Tap it"). Set quietly, not a step of its own.
    print("\nKIND -- what a person does before Skribl has listened stays, and the beat it hears is kept")
    for name, path in eds("kind"):
        # a loop moved
        c, q, errs = editor(b, path)
        q.evaluate(HOLD)
        before = add(q, "steady", wait=False)
        q.evaluate("() => { trimEnd = 12.5; updateTrimUI(); }")
        q.evaluate(RELEASE)
        q.wait_for_function(EARS_DONE, timeout=20000); waits.settle(q, 600)
        st = q.evaluate(STATE)
        check(f"{name}: a loop moved before Skribl has listened stays where it was put, and the beat it heard is set",
              abs(st["s"] - before["s"]) < 1e-6 and abs(st["e"] - 12.5) < 1e-6 and (st["tempo"] or {}).get("heard") is True
              and abs((st["tempo"] or {}).get("bpm", 0) - 124) < 0.5,
              f"loop {st['s']:.3f}-{st['e']:.3f}, tempo {st['tempo']}")
        # and the way back (Skribl's pick, in the Length door), then the loop's
        # Undo (each offered only when it applies: a broken build that moved
        # the loop anyway offers neither, and says so here)
        length_door(q)
        offered = q.evaluate(STATE)["back"]
        if offered:
            q.click("#musicPickCard"); waits.settle(q, 600)
        back = q.evaluate(STATE)
        check(f"{name}: the way back goes to the heard pick, with the beat heard",
              offered and abs(back["s"] - T["drums"][0]) <= 0.010 and (back["tempo"] or {}).get("heard") is True,
              f"offered {offered}; loop {back['s']:.3f}-{back['e']:.3f}, tempo {back['tempo']}")
        offered = q.is_enabled("#musicUndo")
        if offered:
            q.click("#musicUndo"); waits.settle(q, 600)
        und = q.evaluate(STATE)
        check(f"{name}: and the loop's Undo brings back the loop and the beat that were there (the one heard)",
              offered and abs(und["s"] - before["s"]) < 1e-6 and abs(und["e"] - 12.5) < 1e-6 and und["tempo"] == st["tempo"],
              f"offered {offered}; loop {und['s']:.3f}-{und['e']:.3f}, tempo {und['tempo']} (heard {st['tempo']})")
        c.close()
        # a beat tapped
        c, q, errs = editor(b, path)
        q.evaluate(HOLD)
        before = add(q, "steady", wait=False)
        q.evaluate("() => { musicTempo = { bpm: 120, phase: 0.25 }; updateTrimUI(); }")
        q.evaluate(RELEASE)
        q.wait_for_function(EARS_DONE, timeout=20000); waits.settle(q, 600)
        st = q.evaluate(STATE)
        check(f"{name}: a beat tapped before Skribl has listened stays, and so does the loop",
              st["tempo"] == {"bpm": 120, "phase": 0.25} and abs(st["s"] - before["s"]) < 1e-6 and abs(st["e"] - before["e"]) < 1e-6,
              f"tempo {st['tempo']}, loop {st['s']:.3f}-{st['e']:.3f}")
        c.close()

    print("\nKEPT -- the heard beat comes back with the song, and is not listened for again")
    for name, path in eds("kept"):
        c, q, errs = editor(b, path, init=COUNT_INIT)
        add(q, "steady", wait=False)
        q.wait_for_function("() => (window.__listens || 0) >= 1", timeout=20000)
        q.evaluate(RELEASE)
        q.wait_for_function(EARS_DONE, timeout=20000); waits.settle(q, 600)
        st = q.evaluate(STATE)
        if q.is_visible("#musicSnap"):
            q.click("#musicSnap"); waits.settle(q, 300)
        off = q.evaluate(STATE)
        if q.is_visible("#musicSnap"):
            q.click("#musicSnap"); waits.settle(q, 300)
        on = q.evaluate(STATE)
        check(f"{name}: Snap to the beat's magnet keeps the beat heard, off and on",
              (off["tempo"] or {}).get("heard") is True and (off["tempo"] or {}).get("snap") is False
              and (on["tempo"] or {}).get("heard") is True and "snap" not in (on["tempo"] or {}),
              f"off {off['tempo']}, on {on['tempo']}")
        q.evaluate("() => (typeof scheduleAutosave === 'function' ? scheduleAutosave : scheduleSave)()")
        q.wait_for_timeout(2500)
        q.reload()
        q.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded') && !!currentAudioBuffer", timeout=20000)
        waits.settle(q, 1500)
        mid = q.evaluate(STATE)
        asked = q.evaluate("() => window.__listens || 0")
        q.evaluate(RELEASE)
        try:
            q.wait_for_function("() => document.getElementById('musicPickCard').getAttribute('aria-pressed') === 'true'", timeout=15000)
        except Exception:
            pass
        waits.settle(q, 600)
        again = q.evaluate(STATE)
        check(f"{name}: after a reload the loop and the heard beat come back, still heard by Skribl",
              abs(again["s"] - st["s"]) < 1e-3 and abs(again["e"] - st["e"]) < 1e-3 and (again["tempo"] or {}).get("heard") is True
              and again["beat"] == "124 beats a minute, heard by Skribl\u00a0· tap to change it",
              f"loop {again['s']:.4f}-{again['e']:.4f}, tempo {again['tempo']}, beat {again['beat']!r}")
        check(f"{name}: the song brought back is heard again, once and quietly: its loop and beat stay as kept, and it is still Skribl's pick",
              asked == 1 and q.evaluate("() => window.__listens || 0") == 1 and again["tempo"] == st["tempo"]
              and abs(again["s"] - st["s"]) < 1e-9 and abs(again["e"] - st["e"]) < 1e-9 and again["tag"] and not again["back"],
              f"asked to listen {asked} times; loop {again['s']:.4f}-{again['e']:.4f}, tempo {again['tempo']}, tag {again['tag']}, the way back {again['back']}")
        check(f"{name}: while Skribl hears it again, Skribl's pick is not lit and the way back is not offered",
              asked == 1 and not mid["tag"] and not mid["back"], f"asked {asked}; while it listened: tag {mid['tag']}, the way back {mid['back']}")
        p = 60 / st["tempo"]["bpm"]
        browsing.pad_drawer(q, "music")
        q.evaluate("(p) => { trimStart += 4 * p; trimEnd += 4 * p; updateTrimUI(); }", p)
        moved = q.evaluate(STATE)
        went = tap(q, "#musicPickCard")
        k = q.evaluate(STATE)
        check(f"{name}: and moved a bar, the way back goes to the heard pick, not to the song's first 20 seconds",
              moved["back"] and went and abs(k["s"] - st["s"]) < 1e-6 and abs(k["e"] - st["e"]) < 1e-6 and k["tag"],
              f"moved to {moved['s']:.4f} (the way back {moved['back']}, tapped {went}); Back: {k['s']:.4f}-{k['e']:.4f}, the pick {st['s']:.4f}-{st['e']:.4f}")
        c.close()
    # A SONG BACK FROM A DRAFT WITH NO BEAT IS LISTENED TO AGAIN (the owner's
    # yes, after v330): one saved while the loop had moved before Skribl
    # answered came back with no beat and was never heard again, "Tap it"
    # for good. Now it is listened to again, quietly, its loop kept, and the
    # beat heard set beside it. A beat tapped is never listened over.
    print("\nBACK -- a song a draft brings back with no beat is listened to again; a beat tapped never is")
    SAVE = "() => (typeof scheduleAutosave === 'function' ? scheduleAutosave : scheduleSave)()"
    RELOADED = "() => document.getElementById('musicUploadBtn').classList.contains('loaded') && !!currentAudioBuffer"
    for name, path in eds("back"):
        for kept in (None, {"bpm": 120, "phase": 0.25}):
            c, q, errs = editor(b, path, init=COUNT_INIT)
            add(q, "steady", wait=False)
            q.wait_for_function("() => (window.__listens || 0) >= 1", timeout=20000)
            # Skribl's answer never let go: the loop moved and the song saved
            # with no beat (as the build before this kept it), or a beat tapped
            q.evaluate("(t) => { trimStart = 1.0; trimEnd = 9.0; musicTempo = t; updateTrimUI(); }", kept)
            q.evaluate(SAVE)
            q.wait_for_timeout(2500)
            q.reload()
            q.wait_for_function(RELOADED, timeout=20000)
            q.wait_for_timeout(1500)
            asked = q.evaluate("() => window.__listens || 0")
            q.evaluate(RELEASE)
            if kept is None:
                try:
                    q.wait_for_function("() => !!musicTempo && musicTempo.heard === true", timeout=15000)
                except Exception:
                    pass
            waits.settle(q, 600)
            st = q.evaluate(STATE)
            if kept is None:
                check(f"{name}: a song a draft brings back with no beat is listened to again, its loop kept, and the beat heard is set",
                      asked == 1 and abs(st["s"] - 1.0) < 1e-6 and abs(st["e"] - 9.0) < 1e-6 and (st["tempo"] or {}).get("heard") is True
                      and abs((st["tempo"] or {}).get("bpm", 0) - 124) < 0.5,
                      f"asked to listen {asked} time(s); loop {st['s']:.3f}-{st['e']:.3f}, tempo {st['tempo']}")
            else:
                check(f"{name}: a song a draft brings back with a beat tapped is not listened to again, and its beat and loop stay",
                      asked == 0 and st["tempo"] == kept and abs(st["s"] - 1.0) < 1e-6 and abs(st["e"] - 9.0) < 1e-6,
                      f"asked to listen {asked} time(s); loop {st['s']:.3f}-{st['e']:.3f}, tempo {st['tempo']}")
            c.close()

    # LISTENING (the owner's yes, after v330, then their C: "Yes and yes"):
    # while Skribl listens to a new song the Beat tile says "Listening…" in
    # the accent's ink and the line under the timeline "listening for the
    # beat"; a soft light sweeps the song, the tile's own dots dance like a
    # music meter, and the magnet breathes, on one clock. Read on every frame
    # from before the song is added until after the beat is heard: the bars
    # set off as the dots they were, nothing hops while it moves (the light
    # goes back to its start only out of sight), and it ends fading, still
    # moving, the magnet gliding to its new look, nothing of it running
    # after. Under Reduce Motion nothing that would move is shown, and the
    # words say it.
    LISTEN_REC = """() => { const out = window.__lrec = []; window.__lstop = false; const q = (s) => document.querySelector(s);
      const op = (el) => el ? +getComputedStyle(el).opacity : null;
      (function f(ts) { const tile = q('#musicDoors .dp-tile[data-dp="beat"]'), meter = tile.querySelector('.mt-beat-meter'), box = q('.mt-tl-listen'), band = box && box.querySelector('i');
        const B = band ? band.getBoundingClientRect() : null, X = box ? box.getBoundingClientRect() : null;
        out.push({ t: ts == null ? performance.now() : ts, moving: q('#musicPanel').classList.contains('listen-moving'), meter: op(meter), dots: op(tile.querySelector('.mt-beat-dots')), light: op(box),
                   bars: meter ? [...meter.querySelectorAll('line')].map((l) => l.getBoundingClientRect().height) : [],
                   band: B ? [B.left, B.right] : null, box: X ? [X.left, X.right] : null, snap: op(q('#musicSnap')) });
        if (!window.__lstop) requestAnimationFrame(f); })(); }"""
    LISTEN_SEEN = """() => { const q = (s) => document.querySelector(s), panel = q('#musicPanel'), tile = q('#musicDoors .dp-tile[data-dp="beat"]');
      const ink = document.createElement('span'); ink.style.color = 'var(--accent-ink)'; tile.appendChild(ink); const want = getComputedStyle(ink).color; ink.remove();
      const bars = [...tile.querySelectorAll('.mt-beat-meter line')], band = q('.mt-tl-listen i'), snap = q('#musicSnap');
      const run = (el) => el ? el.getAnimations().filter((a) => a.playState === 'running') : [];
      const anims = [...bars, band, snap].flatMap(run);
      return { word: tile.querySelector('.dp-v').textContent, wordInk: getComputedStyle(tile.querySelector('.dp-v')).color === want,
               line: q('#musicPickText').innerText.replace(/\\s+/g, ' '), moving: panel.classList.contains('listen-moving'),
               meter: +getComputedStyle(tile.querySelector('.mt-beat-meter')).opacity, dots: +getComputedStyle(tile.querySelector('.mt-beat-dots')).opacity,
               light: +getComputedStyle(q('.mt-tl-listen')).opacity, running: anims.length,
               clocks: [...new Set(anims.map((a) => Math.round(a.startTime * 1000)))].length,
               bars: bars.filter((el) => run(el).length).length, band: run(band).length > 0,
               breath: run(snap).some((a) => a.effect.getTiming().iterations === Infinity) }; }"""
    print("\nLISTENING -- you can see Skribl listening, and it ends without a jump")
    for name, path in eds("listening"):
        for still in (False, True):
            c, q, errs = editor(b, path, still=still, init=COUNT_INIT)
            browsing.pad_drawer(q, "music")
            q.evaluate(LISTEN_REC)
            add(q, "steady", wait=False)
            q.wait_for_function("() => (window.__listens || 0) >= 1", timeout=20000)
            q.wait_for_timeout(1500)
            seen = q.evaluate(LISTEN_SEEN)
            q.evaluate(RELEASE)
            q.wait_for_function("() => !!musicTempo", timeout=20000)
            q.wait_for_timeout(800)
            q.evaluate("() => { window.__lstop = true; }")
            rec = q.evaluate("() => window.__lrec")
            after = q.evaluate(LISTEN_SEEN)
            ed = f"{name}{' under Reduce Motion' if still else ''}"
            check(f"{ed}: while Skribl listens the Beat tile says Listening… in the accent's ink, and the line under the timeline says listening for the beat",
                  seen["word"] == "Listening…" and seen["wordInk"] and "listening for the beat" in seen["line"],
                  f"tile {seen['word']!r} (accent ink {seen['wordInk']}); line {seen['line']!r}")
            if still:
                check(f"{ed}: nothing that would move is shown: no light, the dots stay dots, no breath",
                      not any(r["moving"] for r in rec) and all((r["meter"] or 0) == 0 and (r["light"] or 0) == 0 for r in rec)
                      and seen["running"] == 0 and seen["dots"] == 1,
                      f"moving in {sum(1 for r in rec if r['moving'])} of {len(rec)} frames; meter seen {sorted({r['meter'] for r in rec})}, "
                      f"light seen {sorted({r['light'] for r in rec})}; running {seen['running']}; the dots {seen['dots']}")
                c.close()
                continue
            check(f"{ed}: the song shimmers and the Beat tile's dots dance, the magnet breathing, all on one clock",
                  seen["moving"] and seen["meter"] == 1 and seen["dots"] == 0 and seen["light"] == 1 and seen["bars"] == 4
                  and seen["band"] and seen["breath"] and seen["clocks"] == 1,
                  f"moving {seen['moving']}; meter {seen['meter']}, dots {seen['dots']}, light {seen['light']}; running: bars {seen['bars']}, "
                  f"light {seen['band']}, breath {seen['breath']}, on {seen['clocks']} clock(s)")
            on = [i for i, r in enumerate(rec) if r["moving"]]
            if on:
                first, last = on[0], on[-1]
                mid = rec[first + 20:last]
                # SPEED, not a step a frame: a frame the page skips doubles a
                # step but not a speed, and a jump is a speed no glide has.
                # By design a bar is at most about 0.073px a ms (1.2px a
                # frame), the light about 0.53.
                dt = lambda a, z: max(z["t"] - a["t"], 1.0)
                bar_speed = max((abs(z["bars"][k] - a["bars"][k]) / dt(a, z) for a, z in zip(mid, mid[1:]) for k in range(4)), default=99)
                hops = [(a, z) for a, z in zip(mid, mid[1:]) if abs(z["band"][0] - a["band"][0]) > 40]
                out = lambda r: r["band"][0] >= r["box"][1] - 0.5 or r["band"][1] <= r["box"][0] + 0.5
                band_speed = max((abs(z["band"][0] - a["band"][0]) / dt(a, z) for a, z in zip(mid, mid[1:]) if abs(z["band"][0] - a["band"][0]) <= 40), default=99)
                check(f"{ed}: read on every frame, the bars set off as the dots they were, and nothing hops: the bars change smoothly, the light sweeps, going back to its start only out of sight",
                      max(rec[first]["bars"]) <= 1.0 and len(mid) >= 40 and bar_speed <= 0.12 and band_speed <= 1.0 and bool(hops) and all(out(a) and out(z) for a, z in hops),
                      f"bars at the first frame {[round(x, 2) for x in rec[first]['bars']]}px; {len(mid)} frames; a bar at most {bar_speed:.3f}px a ms; "
                      f"the light at most {band_speed:.2f}px a ms; went back to its start {len(hops)} time(s), out of sight {all(out(a) and out(z) for a, z in hops) if hops else None}")
                fade = [r for r in rec[last + 1:] if 0 < r["meter"] < 1]
                # a step a frame of the fade, by part: a frame the page skips
                # as it draws the beat just heard doubles one (0.19 on Flip);
                # a snap is the whole way, 1, in one. The magnet's glide steps
                # about 0.03; without it, it jumps at least 0.15 (its breath
                # is 0.35 to 0.85, its look once there is a beat 1)
                steps = {k: max((abs(z[k] - a[k]) for a, z in zip(rec[last:last + 30], rec[last + 1:last + 31])), default=99) for k in ("meter", "light", "snap")}
                step = max(steps.values())
                check(f"{ed}: heard, the light and the dancing dots fade out still moving, the magnet glides to its new look, and nothing of it runs after",
                      len(fade) >= 8 and len({tuple(r["bars"]) for r in fade}) >= 4 and step <= 0.35 and steps["snap"] <= 0.1
                      and after["running"] == 0 and after["dots"] == 1 and after["meter"] == 0 and after["light"] == 0 and "beats" in after["line"],
                      f"faded over {len(fade)} frames, the bars in {len({tuple(r['bars']) for r in fade})} shapes meanwhile; most a step {', '.join(f'{k} {v:.3f}' for k, v in steps.items())}; "
                      f"after: running {after['running']}, the dots {after['dots']}, meter {after['meter']}, light {after['light']}, line {after['line']!r}")
            else:
                check(f"{ed}: read on every frame, the bars set off as the dots they were, and nothing hops", False, "never moving")
                check(f"{ed}: heard, the light and the dancing dots fade out still moving", False, "never moving")
            check(f"{ed}: nothing went wrong on the page", not errs, "; ".join(errs)[:200])
            c.close()

    # LATE (Dec 22). The ears come once the page is idle, so a first open does
    # not wait for them (verify_firstopen). A song added before they are here is
    # heard as they come, the Beat door listening meanwhile; and where they
    # cannot come at all the pick stands as it was set, said as it always was.
    print("\nLATE -- the ears come after the page, and a song added before them is heard all the same")
    TILE = """() => ({ ears: !!window.SkriblEars, says: document.querySelector('#musicDoors .dp-tile[data-dp="beat"]').textContent.trim(), tempo: musicTempo && musicTempo.bpm, s: trimStart, e: trimEnd })"""
    for ed, path in eds("late"):
        held = []
        c, q, errs = editor(b, path, late=lambda r: r.continue_() if held else held.append(r))   # the worker asks for the same file after
        add(q, "steady", wait=False)
        q.wait_for_timeout(700)
        was = q.evaluate(TILE)
        held[0].continue_()
        try:
            q.wait_for_function("() => !!musicTempo && musicTempo.heard === true", timeout=15000)
        except Exception:
            pass
        waits.settle(q, 600)
        now = q.evaluate(TILE)
        check(f"{ed}: a song added before the ears have come waits for them, listening, and is heard as they come",
              len(held) == 1 and not was["ears"] and "Listening" in was["says"] and was["tempo"] is None and abs((now["tempo"] or 0) - 124) < 0.05
              and now["s"] > 1 and not errs, f"asked for {len(held)}; {was}; {now}; {errs}")
        c.close()
        c, q, errs = editor(b, path, late=lambda r: r.abort())
        if ed == "Pad":
            q.evaluate(LONGDRAW, 7)
        add(q, "steady", wait=False)
        q.wait_for_timeout(900)
        gone = q.evaluate(TILE)
        said = q.evaluate("() => [...document.querySelectorAll('[role=status], .toast, #toast')].map(e => e.textContent).join(' ')")
        check(f"{ed}: where they cannot come the pick stands as it was set, nothing listening" + (", and as long as the drawing, said" if ed == "Pad" else ""),
              not gone["ears"] and "Listening" not in gone["says"] and gone["tempo"] is None and gone["s"] == 0 and not errs
              and (ed != "Pad" or (6.9 < gone["e"] < 7.6 and "Loop set to your drawing length" in said)), f"{gone}; {said[:120]!r}; {errs}")
        c.close()

    # IN A WORKER (FUTURE.md 6z item 12; the owner's "all yes" to the speed
    # fixes, Nov 4). At a slower phone's pace a two-minute song held the page:
    # the mix-down at once, about half a second, the last sums 0.37 s, and the
    # slices 11 s in all. The ears listen in a worker now. Read with the page's
    # own profiler, adding a song, the page's thread spends next to nothing in
    # the ears' listening (the mix-down, the steps, the last sums: only the
    # worker runs them). What is heard there is what is heard on the page,
    # every number and array of it, and so is each pick, the stretches the
    # worker heard for it kept and the page's heard as asked. With no worker to
    # be had, the ears listen on the page as they did.
    print("\nIN A WORKER -- the ears listen off the page, and hear what they would have heard on it")
    LISTENING = {"mono", "F.step", "finish", "listenHere", "go"}
    for ed, path in eds("worker"):
        c, q, errs = editor(b, path)
        cdp = c.new_cdp_session(q)
        cdp.send("Profiler.enable"); cdp.send("Profiler.setSamplingInterval", {"interval": 200})
        cdp.send("Profiler.start")
        st = add(q, "steady")
        prof = cdp.send("Profiler.stop")["profile"]
        nodes = {n["id"]: n for n in prof["nodes"]}
        up = {k: n["id"] for n in prof["nodes"] for k in n.get("children", [])}

        def listening(nid):
            while nid in nodes:
                cf = nodes[nid]["callFrame"]
                if "musicears" in cf["url"] and cf["functionName"] in LISTENING:
                    return True
                nid = up.get(nid)
            return False
        ms = sum(d for nid, d in zip(prof["samples"], prof["timeDeltas"]) if listening(nid)) / 1000
        check(f"{ed}: adding a song, the page's own thread spends next to nothing in the ears' listening ({ms:.0f} ms): a worker hears it",
              ms < 15 and bool(st["tempo"]) and abs(st["tempo"]["bpm"] - 124) < 0.05, f"{ms:.0f} ms of the mix-down, the steps and the last sums here; tempo {st['tempo']}")
        SAME = """async () => { const E = window.SkriblEars, buf = currentAudioBuffer;
          const heard = (noWorker) => new Promise((done) => { const W = window.Worker; if (noWorker) window.Worker = undefined;
            const t = setTimeout(() => { window.Worker = W; done(null); }, 20000);
            E.listen(buf, (H) => { clearTimeout(t); window.Worker = W; done(H); }); });
          const w = await heard(false), h = await heard(true);
          if (!w || !h) return { never: !w ? 'the worker' : 'the page', nums: ['never answered'], arrays: [], picksDiffer: 0, picks: 0, warmed: 0, some: false };
          const eq = (a, b) => !!a && !!b && a.length === b.length && Array.prototype.every.call(a, (v, i) => v === b[i] || (v !== v && b[i] !== b[i]));
          const nums = ['bpm', 'period', 'phase', 'sure', 'hits', 'beatsPlayed', 'bar', 'duration', 'loud', 'hop', 'lag'].filter((k) => w[k] !== h[k]);
          const arrays = [['o', w.o, h.o], ['raw', w.raw, h.raw], ['low', w.low, h.low], ['flux', w.F.flux, h.F.flux],
                          ['bands', w.F.bands, h.F.bands], ['chroma', w.F.chroma, h.F.chroma]].filter((x) => !eq(x[1], x[2])).map((x) => x[0]);
          const o = (bar, target) => ({ duration: buf.duration, target: target, maxLoop: 20, minLoop: 1, fadeMs: 250, bar: bar });
          const picks = [[4, 20], [4, 7], [3, 20], [4, 3]].map(([bar, t]) => [JSON.stringify(E.pick(w, o(bar, t))), JSON.stringify(E.pick(h, o(bar, t)))]);
          return { nums: nums, arrays: arrays, picksDiffer: picks.filter((p) => p[0] !== p[1]).length, picks: picks.length,
                   warmed: Object.keys(w.stretches || {}).length, some: picks[0][0] !== 'null' }; }"""
        same = q.evaluate(SAME)
        # The band speeding up: its 32 beats need a stretch of 27.5 s, longer
        # than the 24 s the worker hears first, so a stretch is kept by where
        # it ends as well as where it starts.
        add(q, "band")
        band = q.evaluate(SAME)
        check(f"{ed}: what the worker heard is what the page hears, every number and array of it, and each of "
              f"{same['picks'] + band['picks']} picks the same, a steady song's and a band's speeding up",
              all(not r["nums"] and not r["arrays"] and r["picksDiffer"] == 0 and r["some"] and r["warmed"] > 0 for r in (same, band)),
              f"steady {same}; band {band}")
        check(f"{ed}: nothing went wrong on the page", not errs, "; ".join(errs)[:200])
        c.close()
        # No worker to be had: the ears listen on the page, as they did.
        c, q, errs = editor(b, path, init="try { window.Worker = undefined; } catch (e) {}")
        try:
            st = add(q, "steady")
        except Exception as e:  # the ears never answered: the row says so in red, the suite goes on
            st = {"tempo": None, "never": repr(e)[:120]}
        check(f"{ed}: with no worker to be had, the ears hear the song on the page all the same",
              bool(st["tempo"]) and st["tempo"].get("heard") is True and abs(st["tempo"]["bpm"] - 124) < 0.05,
              str(st["tempo"]) + (" " + st["never"] if st.get("never") else ""))
        c.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
