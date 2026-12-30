#!/usr/bin/env python3
"""FOLLOW THE MUSIC: a drawing fitted to its song (the owner's "Music yes to your
picks", Dec 22, to https://claude.ai/artifact/8xBGga19nSPLvcDHkVkDV4; FUTURE.md 6bf).

What it holds, on How it works' own examples, drawn with a real pen:

  fit    THE RULES (lib/musicfit.js). The first line starts with the music and the
         last is done as it ends; its lines are in order and start on a beat,
         halfway, or a quarter of the way when they must; inside a line the hand
         keeps its proportions, and its pace never falls under six tenths of as
         drawn. At 0% every line and pause is stretched by one number. A line put
         somewhere is there to the millisecond. Round more than once, a waltz, a
         loop that starts off the beat, a song with no beat, three thousand lines.
  lay    ONE REPLAY EVERYWHERE. The Pad, the link page and the server (the line
         under a post, skribl/validation.py) put every point at the same time: with
         recolours, with each Pauses; one that names fewer lines than there are,
         or more, is not this drawing's, and it plays as drawn.
  pad    THE SWITCH. Its card is there with a song and a drawing. On, the replay is
         as long as the music, and the music and the drawing go together all the
         way; the drawing's own times are untouched; off, the replay is the one it
         was, point for point. The lines glide in the strip. The slider, and how
         many times round.
  song   THE SONG AND THE DRAWING STAY TOGETHER on the Pad: by the song's clock as it
         is heard (headphones a fifth of a second behind), and through a drag of the
         replay's bar, a key, a pause and a new speed. And what reaches the speakers
         ends on the last beat, on the Pad, a link and the feed, where a moment of
         the next first beat was heard.
  hold   A LINE HELD. A finger takes one to a beat, its picture over it; its row
         moves it by a step and lets it go; the keyboard does all of that; Undo and
         Redo; a finger going down the page takes nothing.
  tap    A LINE TAPPED ON THE DRAWING (the whole-song mock's second pick, "All yes",
         Dec 22): on a finished drawing it lights and the rest goes faint, its block
         is ringed and its row there, the page still; a finger that slides takes the
         line it comes to; the paper puts it down. A drag anywhere near its block is
         that line's; zoomed in, the strip goes to it and keeps still in the hand. No
         light over a replay, over a drawing being drawn on, or with the drawer shut;
         and nothing of it with Follow the music off.
  kept   Reloaded, in a backup, through New and its Undo, and through the bin's.
  post   POSTED: the link page and the feed play it in time and say so; another
         speed says that; edited, it is as it was set; what the server refuses; a
         draw-back on it has their song and is fitted to nothing (theirs is its
         overture, then yours, as every draw-back plays).
  file   A SAVED VIDEO follows it too, and ends as its music does, to the frame, where
         one that follows nothing holds its last picture a moment longer.
  flip   No card on Flip (its Beat turns its pages in time) or for a gift's tune.

FOLLOW_PART=<part>[,<part>] runs those alone."""
import gzip
import io
import json
import math
import os
import struct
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
ONLY = {x.strip() for x in os.environ.get("FOLLOW_PART", "").split(",") if x.strip()}
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
results = []
check = make_check(results)


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"FOLLOW_PART={','.join(sorted(ONLY))}: part of the suite, not its run")


def _wav(seconds, bpm, rate=8000):
    """A pulse on every beat, the bar's first the loudest."""
    buf, n = io.BytesIO(), int(seconds * rate)
    w = wave.open(buf, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
    beat, out = 60 / bpm, bytearray()
    for i in range(n):
        t = i / rate
        k, ph = int(t / beat), t % beat
        v = math.exp(-ph * 26) * math.sin(2 * math.pi * 90 * ph) * (0.85 if k % 4 == 0 else 0.5) + 0.03 * math.sin(2 * math.pi * 220 * t)
        out += struct.pack("<h", int(max(-1, min(1, v)) * 30000))
    w.writeframes(bytes(out)); w.close()
    return buf.getvalue()


SONG = {"name": "pulse.wav", "mimeType": "audio/wav", "buffer": _wav(16.0, 120)}   # 32 beats
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 900})
errs = []


def demo(name):
    return json.loads((DEMOS / f"{name}.json").read_text())


def pad(b, opts=DESK, *, drawing="cat", song=True, on=False, ctx=None, path="/skribl-pad"):
    """The Pad with a drawing and a song: the loop all of it, cut clean, its beat at 120 from 0:00."""
    ctx = ctx or b.new_context(**opts)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + path)
    pg.wait_for_function("() => typeof loadSkribl === 'function' && !!window.SkriblMusicFit")
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide(); }")
    if drawing:
        pg.evaluate("(d) => { loadSkribl(d, false); }", demo(drawing) if isinstance(drawing, str) else drawing)
        pg.wait_for_function("(n) => strokes.length >= n", arg=1)
    if song:
        pg.set_input_files("#musicInput", SONG)
        pg.wait_for_function("() => !!currentAudioBuffer && audioDuration > 15", timeout=20000)
        pg.wait_for_function("() => !document.querySelector('#musicDoors .dp-tile[data-dp=\"beat\"]').classList.contains('listening')", timeout=20000)
        # HEARD, AND ITS ENDS AT REST, in that order. A song Skribl has heard is given its beat, and its loop glides to the part Skribl would pick: a loop set
        # here in the middle of that glide is glided over, and this one of 16 s became 8.25. (Main red after #1609, the postgresql lane: a half beat at
        # 8.2452, a line let go of in the second round. The same two rows, with the same numbers, every time on a page slowed six times.)
        pg.wait_for_function("() => !!musicTempo && !!musicTempo.heard", timeout=20000)
        pg.wait_for_function("() => { const z = window.__ends = (window.__ends || []).concat(trimEnd).slice(-10); return z.length === 10 && z.every((v) => v === trimEnd); }", timeout=20000)
        pg.evaluate("(on) => { trimStart = 0; trimEnd = 16; loopCrossfadeMs = 0; musicTempo = { bpm: 120, phase: 0 }; musicFollow = on ? { near: 100 } : null; updateTrimUI(); syncMusicDrawer(); }", on)
    return ctx, pg


# Where the replay's list has each line, and each point: [[start, end] ms per line], end of the replay.
LINES = """() => { const tl = buildPlaybackTimeline(), L = []; tl.forEach((p) => { if (p.rest || p.rc) return; if (p.start || !L.length) L.push([p.playT, p.playT]); else L[L.length - 1][1] = p.playT; });
  return { lines: L, end: tl[tl.length - 1].playT, rest: !!tl[tl.length - 1].rest, all: tl.map(p => p.playT) }; }"""

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

    # ------------------------------------------------------------------- fit
    if part("fit"):
        print("\nFIT — the rules, on How it works' own examples")
        ctx, pg = pad(b, song=False, drawing=None)
        FIT = """async ([names, o]) => { const F = SkriblMusicFit, out = {};
          for (const n of names) { const d = await (await fetch('/static/skribl/help/demos/' + n + '.json')).json(); loadSkribl(d, false);
            const own = buildPlaybackTimeline(true), L = F.lines(own, strokes), r = F.fit(L, o), T = own.map(p => p.playT), Z = SkriblHold.lay(buildPlaybackTimeline(true), r);
            // Inside each line, a point's place between its ends, before and after.
            let odd = 0, k = -1, a = 0; const at = []; own.forEach((p, i) => { if (!i || p.start) at.push(i); }); at.push(own.length);
            for (let q = 0; q + 1 < at.length; q++) { const i = at[q], j = at[q + 1] - 1, w = T[j] - T[i], v = Z[j].playT - Z[i].playT; for (let z = i; z <= j; z++) if (w > 0) odd = Math.max(odd, Math.abs((T[z] - T[i]) / w * v - (Z[z].playT - Z[i].playT))); }
            out[n] = { n: L.length, own: L.map(l => [l.s, l.e, l.tail]), at: r.at, ms: r.ms, times: r.times, odd, end: Z[Z.length - 1].playT, rest: !!Z[Z.length - 1].rest }; }
          return out; }"""
        NAMES = ["cat", "pug", "skull", "footballer", "text", "pen", "blooby-card", "scene", "brushes", "watercolor"]
        T120 = {"bpm": 120, "phase": 0, "bar": 4}

        def read(r, p=0.5, phase=0.0, length=16.0):
            s, e = [x / 1000 for x in r["at"][::2]], [x / 1000 for x in r["at"][1::2]]
            off = [abs(((x % length) - phase) / (p / 4) - round(((x % length) - phase) / (p / 4))) * p / 4 for x in s]
            whole = [abs(((x % length) - phase) / (p / 2) - round(((x % length) - phase) / (p / 2))) * p / 2 < 0.003 for x in s]
            pace = [(w[1] - w[0]) / max(1e-3, b2 - a2) for w, a2, b2 in zip(r["own"], s, e) if w[1] - w[0] > 0.1]
            return {"order": all(x <= y + 1e-9 for x, y in zip(r["at"], r["at"][1:])), "first": s[0], "last": r["ms"] / 1000 - e[-1],
                    "off": round(max(off), 4), "half": round(sum(whole) / len(whole), 2), "pace": [round(min(pace), 2), round(max(pace), 2)] if pace else None,
                    "ends": r["end"] == r["ms"] and r["rest"], "odd": round(r["odd"], 3), "n": r["n"], "times": r["times"]}
        got = {k: read(v) for k, v in pg.evaluate(FIT, [NAMES, {"len": 16, "start": 0, "tempo": T120, "near": 1}]).items()}
        check("every example, fitted to sixteen seconds at 120: its first line starts with the music, its last is done as it ends (its last beat and a half), all of them in order",
              all(g["order"] and g["first"] == 0 and 0 <= g["last"] <= 0.76 and g["ends"] for g in got.values()), json.dumps(got))
        check("...each starts on a beat, halfway to the next, or a quarter of the way, and most on one of the first two",
              all(g["off"] <= 0.002 for g in got.values()) and sum(g["half"] >= 0.5 for g in got.values()) >= 8, json.dumps({k: [g["off"], g["half"]] for k, g in got.items()}))
        check("...and the hand is its own: inside a line every point keeps its place, and no line is drawn slower than six tenths of its pace",
              all(g["odd"] < 0.6 and g["pace"][0] >= 0.58 for g in got.values()), json.dumps({k: [g["odd"], g["pace"]] for k, g in got.items()}))
        slow = {k: read(v, length=40.0) for k, v in pg.evaluate(FIT, [["pen", "shape", "text", "brushes"], {"len": 40, "start": 0, "tempo": T120, "near": 1}]).items()}
        check("...and a quick little one in forty seconds of music is drawn at no crawl and is done as the music ends all the same, the wait before its last line", all(g["last"] <= 0.76 and g["pace"][0] >= 0.58 and g["order"] for g in slow.values()),
              json.dumps({k: [g["n"], g["last"], g["pace"]] for k, g in slow.items()}))
        even = pg.evaluate(FIT, [["cat"], {"len": 16, "start": 0, "tempo": T120, "near": 0}])["cat"]
        k = [((even["at"][2 * i]) / 1000) / o[0] for i, o in enumerate(even["own"]) if o[0] > 0.5]
        check("at 0% it is the hand's own timing, all of it stretched by one number", max(k) / min(k) < 1.002 and even["ms"] == 16000, f"{min(k):.4f} to {max(k):.4f}")
        half = pg.evaluate(FIT, [["cat"], {"len": 16, "start": 0, "tempo": T120, "near": 0.5}])["cat"]
        full = pg.evaluate(FIT, [["cat"], {"len": 16, "start": 0, "tempo": T120, "near": 1}])["cat"]
        check("...and at 50% each line is halfway from one to the other", all(abs(h - (a + c) / 2) <= 1.5 for h, a, c in zip(half["at"][::2], even["at"][::2], full["at"][::2])),
              json.dumps([max(abs(h - (a + c) / 2) for h, a, c in zip(half["at"][::2], even["at"][::2], full["at"][::2]))]))
        put = pg.evaluate(FIT, [["cat"], {"len": 16, "start": 0, "tempo": T120, "near": 1, "marks": [[18, 7.913], [27, 12.5]]}])["cat"]
        g = read({**put, "at": [x for i, x in enumerate(put["at"]) if i // 2 not in (18,)], "own": [x for i, x in enumerate(put["own"]) if i != 18]})
        check("a line put somewhere is there to the millisecond, on a beat or not, and the rest fit round it on theirs, in order",
              put["at"][36] == 7913 and put["at"][54] == 12500 and g["order"] and g["off"] <= 0.002 and all(x <= y for x, y in zip(put["at"], put["at"][1:])),
              json.dumps([put["at"][36], put["at"][54], g["off"]]))
        where = pg.evaluate("""() => { const F = SkriblMusicFit, own = buildPlaybackTimeline(true), L = F.lines(own, strokes), T = { bpm: 120, phase: 0 }, M = [[18, 9]];
          const at = (o) => { const r = F.fit(L, Object.assign({ tempo: T, near: 1, marks: M }, o)); return [r.at[36], r.put[18] == null ? null : +r.put[18].toFixed(3)]; };
          const again = F.mark(18, 21.25, { start: 2, len: 8 }), g = F.fit(L, { len: 8, start: 2, times: 3, tempo: T, near: 1, marks: [again] });
          return [at({ len: 16, start: 0 }), at({ len: 15, start: 1 }), at({ len: 6, start: 10 }), again, g.at[36], F.moved({ near: 5, marks: M.concat([[20, 15]]) }, -2, 12), F.most(20)]; }""")
        check("...and stays on its moment of the song: the loop's start a second later, it is a second sooner in the drawing; its moment cut out of the loop, it waits; and the third time round is the third",
              where[0] == [9000, 9] and where[1] == [8000, 8] and where[2][1] is None and where[3] == [18, 7.25, 2] and where[4] == 21250 and where[5] == {"near": 5, "marks": [[18, 7]]} and where[6] == 45, json.dumps(where))
        w = pg.evaluate(FIT, [["cat"], {"len": 6.3, "times": 3, "start": 2.2, "tempo": {"bpm": 90, "phase": 0.4, "bar": 3}, "near": 1}])["cat"]
        first = 0.4 + math.ceil((2.2 - 0.4) / (2 / 3)) * (2 / 3) - 2.2
        g = read(w, p=2 / 3, phase=first, length=6.3)
        check("three times round a loop that starts off the beat, in three: each time round its lines are on that round's own beats",
              w["ms"] == 18900 and w["times"] == 3 and sum(1 for x in w["at"][::2] if abs((((x / 1000) % 6.3) - first) / (1 / 6) - round((((x / 1000) % 6.3) - first) / (1 / 6))) < 0.03) >= 31 and g["order"], json.dumps(g))
        none = pg.evaluate(FIT, [["cat"], {"len": 11, "start": 0, "tempo": None, "near": 1}])["cat"]
        check("a song with no beat: it lasts as long, evenly", none["ms"] == 11000 and 0 < 11 - none["at"][-1] / 1000 <= 0.61, json.dumps([none["ms"], none["at"][-1]]))
        rounds = pg.evaluate("() => [[13.7, 9.6], [13.7, 16], [30, 4], [47 * 60, 10], [3, 20]].map(a => SkriblMusicFit.timesFor(a[0], a[1]))")
        check("how many times round is what keeps nearest the pace it was drawn at; a drawing of an hour, about half a minute of music", rounds == [1, 1, 8, 3, 1], json.dumps(rounds))
        many = pg.evaluate("""() => { const L = []; for (let i = 0; i < 3000; i++) L.push({ s: i * 0.1, e: i * 0.1 + 0.06, tail: 0 });
          const r = SkriblMusicFit.fit(L, { len: 16, start: 0, tempo: { bpm: 120, phase: 0 }, near: 1 }); let ok = r.at.length === 6000; for (let i = 1; i < r.at.length; i++) ok = ok && r.at[i] >= r.at[i - 1];
          const on = r.at.filter((x, i) => i % 2 === 0 && x % 125 === 0).length; return [ok, r.ms, r.at[5999], on]; }""")
        check("three thousand lines, more than the music has places: in order to the end, in runs that share one", many[0] and many[1] == 32000 and many[2] <= 32000 and many[3] >= 100, json.dumps(many))
        ctx.close()

    # ------------------------------------------------------------------- lay
    if part("lay"):
        print("\nLAY — one replay, on the Pad, the link page and the server")
        from skribl.validation import _play_times, _payload_line  # noqa: E402
        ctx, pg = pad(b, song=False, drawing=None)
        # The replay's list as a player builds it from a payload, its points' own times by index.
        LAY = """(d) => { musicFollow = null; const f = d.frames[0]; loadSkribl(d, false); recolors = f.recolors || []; const keep = window.padFollow; musicFollow = d.frames[0].music.follow;
          const was = [typeof padFollow]; const tl = SkriblHold.lay(buildPlaybackTimeline(true), musicFollow), by = []; tl.forEach(p => { if (!p.rc && !p.rest) by[p.i] = p.playT; }); musicFollow = null; return { by, end: tl[tl.length - 1].playT }; }"""
        FITS = """([d, o]) => { loadSkribl(d, false); recolors = d.frames[0].recolors || []; return SkriblMusicFit.fit(SkriblMusicFit.lines(buildPlaybackTimeline(true), strokes), o); }"""
        rows = {}
        for name, change in (("cat", {}), ("cat, two recolours", {"recolors": [{"k": 0, "n": 500, "lines": [{"g": 3, "to": "#7c5cff", "was": "#1f1b2e"}]}, {"k": 1, "n": 726, "lines": [{"g": 5, "to": "#7c5cff", "was": "#1f1b2e"}]}]}),
                             ("pug, Trim", {"pauseMode": "trim"}), ("watercolor, Keep", {"pauseMode": "keep"}), ("skull, fewer named than there are", {"cut": 20}), ("scene, more named than there are", {"add": 6})):
            d = demo(name.split(",")[0])
            d["frames"][0]["recolors"] = change.get("recolors", [])
            if change.get("pauseMode"):
                d["pauseMode"] = change["pauseMode"]
            fit = pg.evaluate(FITS, [d, {"len": 16, "start": 0, "tempo": {"bpm": 120, "phase": 0}, "near": 1}])
            if change.get("cut"):
                fit["at"] = fit["at"][:2 * change["cut"]]
            if change.get("add"):
                fit["at"] += [fit["ms"]] * (2 * change["add"])
            d["frames"][0]["music"] = {"follow": {"near": 100, "at": fit["at"], "ms": fit["ms"]}}
            js, (_, _, py, play, *_) = pg.evaluate(LAY, d), _play_times(d)
            plain = {**d, "frames": [{**d["frames"][0], "music": None}]}
            # A line's two ends are exact; between them a bundle of points that came together is spread out
            # over what was before it by the players (holdtiming.js untie), and is one moment to the server.
            st = d["frames"][0]["strokes"]
            ends = [i for i in range(len(st)) if not i or st[i].get("start") or i == len(st) - 1 or st[i + 1].get("start")]
            rows[name] = [round(max(abs(js["by"][i] - py[i]) for i in ends), 3), round(max(abs(x - y) for x, y in zip(js["by"], py)), 1), round(abs(js["end"] - play), 3), round(play), round(_play_times(plain)[3]), _payload_line(d).get("intime")]
        check("every point is at the same time in the player and on the server, the replay as long: recolours in it, Trim, Keep",
              all(r[0] < 0.01 and r[1] < 45 and r[2] < 1 for k, r in rows.items()), json.dumps(rows))
        check("...a drawing that follows it is as long as its music, going round as often as it takes; one that names fewer lines than there are, or more, plays as it was drawn",
              rows["cat"][3] == 16000 and rows["pug, Trim"][3] == 32000 and all(rows[k][3] == rows[k][4] for k in ("skull, fewer named than there are", "scene, more named than there are")),
              json.dumps({k: r[3:5] for k, r in rows.items()}))
        ctx.close()

    # ------------------------------------------------------------------- pad
    if part("pad"):
        print("\nTHE SWITCH")
        ctx, pg = pad(b)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(500)
        SAY = """() => { const v = e => !!e && e.getClientRects().length > 0, q = i => document.getElementById(i); return { card: v(q('musicInTime')), on: q('musicInTimeOn').getAttribute('aria-checked'), sub: q('musicInTimeSub').innerText,
          near: v(q('musicInTimeNearRow')), times: v(q('musicInTimeTimesRow')), n: q('musicInTimeTimes').innerText, line: q('musicPickText').innerText.replace(/\\s+/g, ' '), name: q('musicTlName').innerText, badge: durationBadge.textContent, hint: q('musicInTimeHint').innerText }; }"""
        PART = "() => +(document.getElementById('musicInTime').getBoundingClientRect().height % 1).toFixed(3)"
        whole = [pg.evaluate(PART)]
        before, own, pts = pg.evaluate(SAY), pg.evaluate(LINES), pg.evaluate("() => JSON.stringify(strokes)")
        check("off to start: its card says the drawing keeps its own pace, and nothing more", before["card"] and before["on"] == "false" and before["sub"] == "Your drawing keeps its own pace." and not before["near"], json.dumps(before))
        # The lane's blocks, on every frame of the change, by the frames' own time. (This looks before the lane has moved in the same frame, so what it sees is what the
        # frame before it left: read against its own time, a page held up made the step after it a hop.)
        pg.evaluate("""() => { window.__g = []; let was = document.timeline.currentTime; const root = document.getElementById('musicTimeline'), f = (t) => { if (root._painted && root._painted.marks.length) __g.push([was, root._painted.marks.map(m => m[0])]); was = t; if (__g.length < 90) requestAnimationFrame(f); }; requestAnimationFrame(f); }""")
        pg.click("#musicInTimeOn")
        pg.wait_for_timeout(1700)
        on, fitted, glide = pg.evaluate(SAY), pg.evaluate(LINES), pg.evaluate("() => window.__g")
        whole.append(pg.evaluate(PART))
        check("its card is a whole number of pixels tall, off and on, so the buttons under it keep crisp edges", whole == [0, 0], json.dumps(whole))
        check("on, the replay is as long as the music, and the drawer says so in its own words", fitted["end"] == 16000 and fitted["rest"] and on["on"] == "true" and "lasts as long" in on["line"] and on["name"].endswith("16s") and on["badge"] == "0:16"
              and on["sub"] == "It lasts as long, and its lines start on the beat." and on["near"] and not on["times"], json.dumps({**on, "end": fitted["end"]}))
        last = [(t, m[-1]) for t, m in glide]           # her last whisker's block: the one with the farthest to go
        # (A step is judged for a frame of ordinary length, however long the frame before it was; and a glide takes its time, by the frames' own clock, where a hop
        #  is one frame. Counted in frames, and a long one's step taken for three frames' at most, a page held up was "19 of 35px in a step", and main was red, Dec 30.)
        moved = [abs(c[1] - a[1]) * 16.7 / max(16.7, c[0] - a[0]) for a, c in zip(last, last[1:])]
        far = abs(last[-1][1] - last[0][1])
        off = max((t for t, x in last if abs(x - last[0][1]) <= 0.3), default=0)
        took = min((t for t, x in last if t > off and abs(x - last[-1][1]) <= 0.3), default=0) - off
        check("...its lines glide to their places in the strip, no frame's step more than a third of the way, and it takes its time", far > 20 and max(moved) < far / 3 and took > 100, f"{far:.0f}px, the biggest step {max(moved):.1f}px, in {took:.0f} ms")
        check("...and the drawing itself is not touched: every point where it was, at the time it was drawn", pg.evaluate("() => JSON.stringify(strokes)") == pts)
        PLAY = """() => { window.__p = []; window.__e = 0; const t0 = performance.now(); document.getElementById('playBtn').click();
          const f = () => { if (playing) { const e = performance.now() - playStart; __p.push([e, playIndex, playTimeline.filter(p => p.playT <= e).length, _waLoop.playing() ? _waLoop.elapsed() * 1000 : null]); } else if (__p.length) { __e = performance.now() - t0; return; } requestAnimationFrame(f); }; requestAnimationFrame(f); }"""
        pg.evaluate("() => { trimEnd = 4; updateTrimUI(); syncMusicDrawer(); musicFollow = { near: 100, times: 1 }; }")   # four seconds of it, once: a short watch
        pg.evaluate(PLAY)
        pg.wait_for_function("() => window.__e > 0", timeout=20000)
        p, e = pg.evaluate("() => [window.__p, window.__e]")
        # Sound a tenth of a second behind its picture is not noticed (ITU-R BT.1359 has it at
        # 125 ms); on a busy box the song's first sample can be some of that late, and stays so.
        gap = [x[0] - x[3] for x in p[10:] if x[3] is not None]
        mid = lambda v: sorted(v)[len(v) // 2]  # noqa: E731
        q = max(1, len(gap) // 4)
        check("played, the music and the drawing go together all the way and end together", len(gap) > 40 and -45 < mid(gap) < 100 and abs(mid(gap[-q:]) - mid(gap[:q])) < 15 and 3950 <= e <= 4500,
              f"the music {mid(gap):.0f} ms behind; {mid(gap[-q:]) - mid(gap[:q]):+.0f} ms of that come on the way; ended after {e:.0f} ms of 4000")
        pg.evaluate("() => { trimEnd = 16; musicFollow = { near: 100 }; updateTrimUI(); syncMusicDrawer(); }")
        pg.evaluate("() => { const s = document.getElementById('musicInTimeNear'); s.value = 0; s.dispatchEvent(new Event('input', { bubbles: true })); }")
        pg.wait_for_timeout(300)
        zero, z = pg.evaluate(SAY), pg.evaluate(LINES)
        k = [n[0] / o[0] for n, o in zip(z["lines"], own["lines"]) if o[0] > 500]
        check("the slider all the way back is the hand's own timing, stretched by one number", zero["sub"] == "It lasts as long, at your own timing." and max(k) / min(k) < 1.003 and z["end"] == 16000, f"{min(k):.3f} to {max(k):.3f}; {zero['sub']}")
        pg.evaluate("() => { trimEnd = 4; updateTrimUI(); syncMusicDrawer(); }")
        many = pg.evaluate(SAY)
        # A drag of the slider, as a pointer makes it: many moves, one step.
        pg.wait_for_timeout(900)
        was = pg.evaluate("() => musicFollow.near")
        r = pg.evaluate("() => { const s = document.getElementById('musicInTimeNear'); s.scrollIntoView({ block: 'center' }); const r = s.getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2]; }")
        pg.mouse.move(r[0] + r[1] * 0.02, r[2]); pg.mouse.down()
        for i in range(1, 9):
            pg.mouse.move(r[0] + r[1] * 0.08 * i, r[2]); pg.wait_for_timeout(30)
        pg.mouse.up()
        pg.wait_for_timeout(900)
        slid = pg.evaluate("() => musicFollow.near")
        pg.click("#musicUndo")
        pg.wait_for_timeout(400)
        check("a slide of the slider is one step to its Undo, however many moves it took", was == 0 and slid > 40 and pg.evaluate("() => musicFollow.near") == 0, json.dumps([was, slid, pg.evaluate("() => musicFollow.near")]))
        pg.click("#musicInTimeFewer")
        pg.wait_for_timeout(200)
        fewer, f = pg.evaluate(SAY), pg.evaluate(LINES)
        check("a drawing long enough for more than one round says how many, and one fewer is one fewer", many["times"] and many["n"] == "3 times" and "3 times round" in many["line"] and fewer["n"] == "2 times" and f["end"] == 8000, json.dumps([many["n"], many["line"], fewer["n"], f["end"]]))
        pg.evaluate("() => { trimEnd = 16; updateTrimUI(); syncMusicDrawer(); }")
        pg.click("#musicInTimeOn")
        pg.wait_for_timeout(500)
        off = pg.evaluate(LINES)
        check("off again, the replay is the one it was, point for point, and its settings wait for the next time", off["all"] == own["all"] and not off["rest"] and pg.evaluate("() => musicFollow && musicFollow.off === true && musicFollow.near === 0 && musicFollow.times === 2"),
              json.dumps(pg.evaluate("() => musicFollow")))
        pg.evaluate("() => { musicEnabled = false; musicFollow = { near: 100 }; syncMusicDrawer(); }")
        check("the song switched off, the drawing keeps its own pace and the card is away", pg.evaluate(LINES)["all"] == own["all"] and not pg.evaluate(SAY)["card"])
        ctx.close()

    # ------------------------------------------------------------------ song
    if part("song"):
        print("\nTHE SONG AND THE DRAWING, TOGETHER")
        # Where each is: the drawing by its own clock, the song by the audio's, in ms of the replay.
        BOTH = """() => { const n = _waLoop.duration() * 1000, d = (performance.now() - playStart) * replayRate, b = _waLoop.began(), s = (b.off + (audioCtx.currentTime - b.t) * musicRate()) * 1000;
          let g = (d - s) % n; if (g > n / 2) g -= n; if (g < -n / 2) g += n; return [Math.round(d), Math.round(g), Math.round(((audioCtx.baseLatency || 0) + (audioCtx.outputLatency || 0)) * 1000), playing]; }"""

        def apart(pg, wait=500):
            pg.wait_for_timeout(wait)
            got = []
            for _ in range(5):
                got.append(pg.evaluate(BOTH)); pg.wait_for_timeout(40)
            return sorted(got, key=lambda g: g[1])[2]
        ctx = b.new_context(**DESK)
        ctx.add_init_script("Object.defineProperty(AudioContext.prototype, 'outputLatency', { get: () => window.__late || 0 });")
        ctx, pg = pad(b, on=True, ctx=ctx)
        pg.evaluate("() => { window.__late = 0.2; document.getElementById('playBtn').click(); }")
        far = apart(pg, 900)
        pg.evaluate("() => { stopPlayback(); window.__late = 0; }")
        check("on headphones a fifth of a second behind, the drawing is where the song is heard to be", abs(far[1] + far[2]) <= 25 and far[2] >= 200, json.dumps(far))
        pg.click("#playBtn")
        went = {"played": apart(pg)}
        r = pg.evaluate("() => { const r = document.getElementById('playScrub').getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2]; }")
        pg.mouse.move(r[0] + r[1] * 0.1, r[2]); pg.mouse.down()
        for i in range(1, 9):
            pg.mouse.move(r[0] + r[1] * (0.1 + 0.06 * i), r[2]); pg.wait_for_timeout(25)
        pg.mouse.up()
        went["dragged on"] = apart(pg)
        pg.focus("#playScrub")
        for _ in range(3):
            pg.keyboard.press("ArrowLeft")
        went["a key back"] = apart(pg)
        pg.evaluate("() => { pausePlayback(); }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => { resumePlayback(); }")
        went["paused, and on"] = apart(pg)
        pg.evaluate("() => { setPreviewSpeed(2); }")
        went["at 2x"] = apart(pg)
        pg.evaluate("() => { setPreviewSpeed(1); }")
        went["at 1x again"] = apart(pg)
        pg.evaluate("() => { stopPlayback(); }")
        check("the drawing and its song stay together: played, dragged along the bar, moved by a key, paused, and at another speed",
              all(g[3] and abs(g[1] + g[2]) <= 45 for g in went.values()) and went["dragged on"][0] > 8000, json.dumps(went))
        # A phone call: the sound asleep and refusing to wake (an iPhone leaves the asking unanswered), the bar moved meanwhile.
        pg.click("#playBtn")
        pg.wait_for_timeout(400)
        asleep = pg.evaluate("""async () => { audioCtx.resume = () => new Promise(() => {}); await audioCtx.suspend(); editorSeek(0.5); const at = () => Math.round((performance.now() - playStart) * replayRate), out = [];
          for (let k = 0; k < 3; k++) { await new Promise(r => setTimeout(r, 500)); out.push(at()); } delete audioCtx.resume; await audioCtx.resume(); stopPlayback(); return out; }""")
        check("a sound that will not wake holds up no drawing: moved along the bar meanwhile, it goes on from there", 8300 <= asleep[0] <= 8900 and all(400 <= y - x <= 650 for x, y in zip(asleep, asleep[1:])), json.dumps(asleep))
        ctx.close()

        # What reaches the speakers: four seconds of song, all of it but the start's 30 ms (lib/audioloop.js LEAD).
        ctx = b.new_context(bypass_csp=True, **DESK)
        ctx.add_init_script(TAP)
        ctx, pg = pad(b, on=True, ctx=ctx)
        pg.evaluate("() => { trimEnd = 4; musicFollow = { near: 100, times: 1 }; updateTrimUI(); syncMusicDrawer(); }")
        LEN = "() => { const e = __cap.edges(); return e.sound ? [+((e.last - e.first) / e.sr * 1000).toFixed(1), e.gaps] : [0, e.gaps]; }"
        heard = {}

        def sounds(page, name, play, over):
            for _ in range(3):          # a record with a block missing cannot be read (soundtap.py): again
                page.evaluate("() => __cap.reset()")
                page.evaluate(play)
                page.wait_for_timeout(over)
                heard[name] = page.evaluate(LEN)
                if not heard[name][1]:
                    return
        sounds(pg, "the Pad", "() => document.getElementById('playBtn').click()", 4900)
        r = pg.evaluate("""async () => { const p = serializeSkribl(); p.title = 'Ends on its beat'; p.visibility = 'public'; const c = SkriblPostedAudio.buildPostedLoopWav({ currentAudioBuffer, trimStart, trimEnd, loopCrossfadeMs, cut: false });
          Object.assign(p.frames[0].music, { data: c.dataUrl, trimStart: 0, trimEnd: c.duration, crossfadeMs: 0 }); delete p.music;
          const q = await fetch(window.SKRIBL_API_BASE, { method: 'POST', headers: skriblPostHeaders(), body: JSON.stringify(p) }); return await q.json(); }""")
        lp = ctx.new_page()
        lp.goto(BASE + "/s/" + r["id"])
        lp.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !!currentAudioBuffer", timeout=20000)
        lp.wait_for_timeout(500)
        sounds(lp, "a link", "() => document.getElementById('playerPlayBtn').click()", 4900)
        lp.goto(BASE + "/feed")
        lp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=r["id"], timeout=20000)
        lp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); const m = p.el.parentElement.querySelector('[aria-label=Unmute]') || document.querySelector('[aria-label=Unmute]'); if (m) m.click(); p.play(); }", r["id"])
        lp.wait_for_timeout(5200)       # the first play fetches and decodes its song
        sounds(lp, "the feed", f"() => SkriblInline.find('{r['id']}').play()", 4900)
        check("the song ends on its last beat, with nothing of the next first one: on the Pad, a link and the feed", len(heard) == 3 and all(abs(v[0] - 3970) < 6 and not v[1] for v in heard.values()), json.dumps(heard))
        # Asked to repeat after its song was told to end: it goes round again with it.
        lp.evaluate("(id) => { const p = SkriblInline.find(id); p.play(); }", r["id"])
        lp.wait_for_timeout(3700)
        lp.evaluate("(id) => { __cap.reset(); SkriblInline.find(id).setLoop(true); }", r["id"])
        lp.wait_for_timeout(1500)
        again = lp.evaluate("(id) => { const e = __cap.edges(), s = SkriblInline.find(id).state(); return [s.state, e.sound && Math.round((e.n - e.last) / e.sr * 1000)]; }", r["id"])
        check("...and one asked to repeat as it ends goes round with its song", again[0] == "playing" and again[1] is not False and again[1] < 60, json.dumps(again))
        ctx.close()

    # ------------------------------------------------------------------ hold
    if part("hold"):
        print("\nA LINE HELD")
        ctx, pg = pad(b, PHONE, on=True)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(900)
        pg.evaluate("() => document.getElementById('musicTimeline').scrollIntoView({ block: 'center' })")
        pg.wait_for_timeout(500)
        cd = ctx.new_cdp_session(pg)

        def touch(kind, x=0, y=0):
            cd.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [] if kind == "touchEnd" else [{"x": x, "y": y}]})
        AT = """([n, t]) => { const r = document.getElementById('musicTlCanvas').getBoundingClientRect(), v = document.getElementById('musicTimeline').dataset.view.split(' ').map(Number), m = padDrawer && lanes().find(q => q[4] === n), X = s => r.left + (s - v[0]) / v[1] * r.width; return [X(m[0]) + 1, r.top + 13, t == null ? 0 : X(t) + 1]; }"""
        pg.evaluate("() => { window.lanes = () => { const tl = buildPlaybackTimeline(), out = []; let n = -1; tl.forEach(p => { if (p.rest || p.rc) return; if (p.start || n < 0) out.push([p.playT / 1000, 0, 0, 0, ++n]); }); return out; }; }")
        NOW = """() => { const q = i => document.getElementById(i), h = document.querySelector('.mt-tl-held'), r = h && h.getBoundingClientRect(); return { marks: (musicFollow || {}).marks || null, at: Object.fromEntries(lanes().map(m => [m[4], +m[0].toFixed(3)])), row: q('musicInTimeLine').hidden ? null : q('musicInTimeAt').innerText,
          free: q('musicInTimeFree').disabled, stems: q('musicTimeline')._painted.stems.length, tip: !!h && h.classList.contains('on') && +getComputedStyle(h).opacity > 0.5, tipIn: !!r && r.left >= 0 && r.right <= innerWidth && r.top >= 0, undo: !q('musicUndo').disabled, redo: !q('musicRedo').disabled, y: scrollY, hint: q('musicInTimeHint').innerText }; }"""
        was = pg.evaluate(NOW)
        x, y, to = pg.evaluate(AT, [18, 8.0])
        to += 1.4                                       # a tenth of a second past the beat, as a finger is: it lands on it (half a beat is 4px here)
        touch("touchStart", x, y)
        for i in range(1, 13):
            touch("touchMove", x + (to - x) * i / 12, y)
            pg.wait_for_timeout(20)
        pg.wait_for_timeout(300)
        held = pg.evaluate(NOW)
        ink = pg.evaluate("""() => { const c = document.querySelector('.mt-tl-held canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 2] > 200 && d[i] < 170 && d[i + 1] < 150) n++; return n; }""")
        touch("touchEnd")
        pg.wait_for_timeout(400)
        done = pg.evaluate(NOW)
        check("a finger takes a line to a beat: it is there, the rest in order round it, and a stem stands on the beat",
              was["marks"] is None and done["marks"] == [[18, 8]] and done["at"]["18"] == 8 and done["stems"] == 1 and all(done["at"][str(i)] <= done["at"][str(i + 1)] for i in range(32)), json.dumps([done["marks"], done["at"]["17"], done["at"]["18"], done["at"]["19"]]))
        check("...its picture over the finger while it is held, that line in its own ink, on the screen; gone soon after", held["tip"] and held["tipIn"] and ink > 20, json.dumps([held["tip"], held["tipIn"], ink]))
        check("...and its row says which it is and when", done["row"] == "Line 19 \u00b7 8.00s" and not done["free"], str(done["row"]))
        pg.tap("#musicInTimeLater")
        pg.wait_for_timeout(250)
        later = pg.evaluate(NOW)
        pg.tap("#musicUndo")
        pg.wait_for_timeout(300)
        undone = pg.evaluate(NOW)
        pg.tap("#musicRedo")
        pg.wait_for_timeout(300)
        again = pg.evaluate(NOW)
        check("+ moves it to the next half beat, Undo puts it back, Redo again, each one step", later["marks"] == [[18, 8.25]] and undone["marks"] == [[18, 8]] and undone["redo"] and again["marks"] == [[18, 8.25]], json.dumps([later["marks"], undone["marks"], again["marks"]]))
        pg.tap("#musicInTimeFree")
        pg.wait_for_timeout(300)
        free = pg.evaluate(NOW)
        check("Let go, it is where the beat has it again", free["marks"] is None and free["at"] == was["at"] and free["stems"] == 0, json.dumps([free["marks"], free["at"]["18"], was["at"]["18"]]))
        # Two lines put somewhere, and a third dragged at them: it stops beside the nearer.
        pg.evaluate("() => { musicFollow = { near: 100, marks: [[18, 8]] }; syncMusicDrawer(); }")
        pg.wait_for_timeout(600)
        x, y, to = pg.evaluate(AT, [22, 6.0])
        touch("touchStart", x, y)
        for i in range(1, 13):
            touch("touchMove", x + (to - x) * i / 12, y)
            pg.wait_for_timeout(20)
        touch("touchEnd")
        pg.wait_for_timeout(500)
        beside = pg.evaluate(NOW)
        check("a line dragged at one put before it stops beside it, and that one stays", beside["at"]["18"] == 8 and 8.04 <= beside["at"]["22"] <= 8.06 and beside["stems"] == 2, json.dumps([beside["marks"], beside["at"]["18"], beside["at"]["22"]]))
        AFRESH = "(f) => { musicFollow = null; syncMusicDrawer(); musicFollow = f; updateTrimUI(); syncMusicDrawer(); }"   # no line tapped or held
        pg.evaluate("() => { trimStart = 1; }")
        pg.evaluate(AFRESH, {"near": 100, "marks": [[18, 8]]})
        pg.wait_for_timeout(700)
        later = pg.evaluate(NOW)
        pg.evaluate("() => { trimStart = 9; updateTrimUI(); syncMusicDrawer(); }")
        pg.wait_for_timeout(700)
        outside = pg.evaluate(NOW)
        pg.evaluate("() => { trimStart = 0; updateTrimUI(); syncMusicDrawer(); }")
        pg.wait_for_timeout(700)
        home = pg.evaluate(NOW)
        check("the loop's start moved, a line put on a drum is on that drum still; with its moment out of the loop it has no stem and nothing says it is there; and it is back when that is",
              later["at"]["18"] == 7 and later["stems"] == 1 and outside["stems"] == 0 and "Want a line at a certain moment?" in outside["hint"] and home["at"]["18"] == 8 and home["stems"] == 1 and "where you put it" in home["hint"],
              json.dumps([later["at"]["18"], later["stems"], outside["stems"], outside["hint"], home["at"]["18"], home["stems"], home["hint"]]))
        pg.evaluate(AFRESH, {"near": 100})
        pg.wait_for_timeout(600)
        x, y, _ = pg.evaluate(AT, [5, None])
        touch("touchStart", x, y)
        for i in range(1, 9):
            touch("touchMove", x + i * 0.4, y + i * 14)      # the way there is room to go: up the page
            pg.wait_for_timeout(16)
        touch("touchEnd")
        pg.wait_for_timeout(500)
        past = pg.evaluate(NOW)
        check("a finger going down the page over the strip takes no line, and the page goes with it", past["marks"] is None and abs(past["y"] - free["y"]) > 30, json.dumps([past["marks"], free["y"], past["y"]]))
        pg.focus("#musicInTimeNear")
        for _ in range(8):
            pg.keyboard.press("Tab")
            if pg.evaluate("() => document.activeElement.id") == "musicInTimePick":
                break
        seen = pg.evaluate("() => { const r = document.getElementById('musicInTimePick').getBoundingClientRect(); return [r.width, r.height]; }")
        for key in ("ArrowRight", "ArrowRight", "ArrowLeft"):
            pg.keyboard.press(key)
        pg.wait_for_timeout(250)
        one = pg.evaluate(NOW)
        pg.focus("#musicInTimeLater")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(250)
        two = pg.evaluate(NOW)
        check("without a pointer: Choose a line shows once it has the focus, the arrows go from line to line, and + moves the one chosen",
              seen[0] > 60 and seen[1] >= 32 and one["row"].startswith("Line 2 ") and two["marks"] and two["marks"][0][0] == 1 and two["at"]["1"] > one["at"]["1"], json.dumps([seen, one["row"], two["marks"], two["row"]]))
        pg.evaluate("() => { musicTempo = Object.assign({}, musicTempo, { snap: false }); musicFollow = { near: 100 }; syncMusicDrawer(); document.activeElement.blur(); document.getElementById('musicTimeline').scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(700)
        x, y, to = pg.evaluate(AT, [20, 9.37])
        touch("touchStart", x, y)
        for i in range(1, 13):
            touch("touchMove", x + (to - x) * i / 12, y)
            pg.wait_for_timeout(20)
        touch("touchEnd")
        pg.wait_for_timeout(300)
        loose = pg.evaluate(NOW)
        loose["under"] = pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e && (e.id || e.className); }", [x, y])
        check("with Snap off it stays where the finger leaves it, off the beat", loose["marks"] and loose["marks"][0][0] == 20 and abs(loose["marks"][0][1] - 9.37) < 0.06 and loose["marks"][0][1] * 4 % 1 > 0.02, json.dumps([loose["marks"], loose["under"], x, y, to]))
        ctx.close()

    # ------------------------------------------------------------------ kept
    # ------------------------------------------------------------------- tap
    if part("tap"):
        print("\nA LINE TAPPED ON THE DRAWING")
        # A point of line n that is that line's alone, on the page; or of the bare paper (null).
        SPOT = """(n) => { const r = canvas.getBoundingClientRect(), k = r.width / getCanvasLogicalSize().width, ix = SkriblRecolor.index(strokes, strokeGroups), at = []; strokes.forEach((p, i) => { if (!i || p.start) at.push(i); }); at.push(strokes.length);
          const clear = (x, y, g) => { for (let a = 0; a < 8; a++) { const h = SkriblRecolor.hit(ix, x + 5 / k * Math.cos(a * .785), y + 5 / k * Math.sin(a * .785), 6 / k); if (h && h.g !== g) return false; } return true; };
          if (n == null) { for (let y = 40; y < 560; y += 12) for (let x = 40; x < 780; x += 12) if (!SkriblRecolor.hit(ix, x, y, 30 / k)) return [r.left + x * k, r.top + y * k]; return null; }
          for (const strict of [1, 0]) for (let i = at[n]; i < at[n + 1]; i++) { const p = strokes[i], h = SkriblRecolor.hit(ix, p.x, p.y, 0); if (h && h.g === n && (!strict || clear(p.x, p.y, n))) return [r.left + p.x * k, r.top + p.y * k]; } return null; }"""
        # What is on the screen: the line chosen, the light as it is painted there and at another line, and the strip.
        SEE = """([n, o]) => { const q = i => document.getElementById(i), c = document.querySelector('.line-lit'), lg = getCanvasLogicalSize(), at = []; strokes.forEach((p, i) => { if (!i || p.start) at.push(i); });
          const px = (cv, m) => { const p = strokes[at[m] + 3] || strokes[at[m]], k = cv.width / lg.width; return [...cv.getContext('2d').getImageData(Math.round(p.x * k), Math.round(p.y * k), 1, 1).data]; };
          const op = c ? +getComputedStyle(c).opacity : 0, r = c && c.getBoundingClientRect(), R = canvas.getBoundingClientRect(), L = q('musicTimeline')._painted;
          return { line: padDrawer.line(), op, mine: c && n != null ? px(c, n) : null, other: c && o != null ? px(c, o) : null, on: r ? Math.max(Math.abs(r.left - R.left), Math.abs(r.top - R.top), Math.abs(r.width - R.width), Math.abs(r.height - R.height)) : null,
            row: q('musicInTimeLine').hidden ? null : q('musicInTimeAt').textContent, hint: q('musicInTimeHint').hidden ? '' : q('musicInTimeHint').textContent, off: [q('musicInTimeEarlier').disabled, q('musicInTimeLater').disabled, q('musicInTimeFree').disabled],
            y: scrollY, points: strokes.length, done: finishedRecording, cur: getComputedStyle(canvas).cursor, nudge: q('addTakePill').classList.contains('nudge'), pill: !q('addTakePill').hidden, marks: (musicFollow || {}).marks || null, view: q('musicTimeline').dataset.view.split(' ').map(Number) }; }"""
        ctx, pg = pad(b, PHONE, on=True)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(1500)
        cd = ctx.new_cdp_session(pg)

        def touch(kind, x=0, y=0):
            cd.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [] if kind == "touchEnd" else [{"x": x, "y": y}]})

        def up_to_it():
            """The page at its top, where the drawing is, as a finger takes it."""
            for _ in range(2):
                x0 = 30
                y0 = pg.evaluate("() => document.getElementById('mediaCard').getBoundingClientRect().top + 14")
                touch("touchStart", x0, y0)
                for i in range(1, 25):
                    touch("touchMove", x0, y0 + i * 18)
                    pg.wait_for_timeout(8)
                touch("touchEnd")
                pg.wait_for_timeout(350)
        up_to_it()
        A, Z = 20, 6
        was = pg.evaluate(SEE, [None, None])
        x, y = pg.evaluate(SPOT, A)
        touch("touchStart", x, y); pg.wait_for_timeout(60); touch("touchEnd")
        pg.wait_for_timeout(1700)                       # past every take-back of the page (lib/drawerdetent.js)
        now = pg.evaluate(SEE, [A, Z])
        art = pg.evaluate("(n) => { const at = []; strokes.forEach((p, i) => { if (!i || p.start) at.push(i); }); const a = padArtwork(), p = strokes[at[n] + 3] || strokes[at[n]], k = a.width / getCanvasLogicalSize().width; return [...a.getContext('2d').getImageData(Math.round(p.x * k), Math.round(p.y * k), 1, 1).data]; }", A)
        check("a finger on a line of the finished drawing chooses it: that line as it is, the rest faint under the drawing's own paper",
              was["line"] is None and now["line"] == A and now["op"] == 1 and now["on"] < 1 and all(abs(p - q) <= 3 for p, q in zip(now["mine"], art)) and 180 <= now["other"][3] <= 210, json.dumps([now["line"], now["op"], now["on"], now["mine"], art, now["other"]]))
        check("...its row says which it is and when, and nothing was drawn and nothing moved: the drawing finished still, the page where it was",
              now["row"] is not None and now["row"].startswith(f"Line {A + 1} \u00b7 ") and now["points"] == was["points"] and now["done"] and not now["nudge"] and now["marks"] is None and abs(now["y"] - was["y"]) <= 1, json.dumps([now["row"], was["y"], now["y"]]))
        check("the hint says so, on a finished drawing", was["hint"] == "Want a line at a certain moment? Tap it on your drawing.", was["hint"])
        # A finger that slides: from the paper beside one line to another.
        x2, y2 = pg.evaluate(SPOT, Z)
        touch("touchStart", x, y)
        seen = []
        for i in range(1, 25):
            touch("touchMove", x + (x2 - x) * i / 24, y + (y2 - y) * i / 24)
            pg.wait_for_timeout(16)
            seen.append(pg.evaluate("() => padDrawer.line()"))
        touch("touchEnd")
        pg.wait_for_timeout(300)
        slid = pg.evaluate(SEE, [Z, A])
        check("a finger that slides takes each line it comes to, and leaves the last", slid["line"] == Z and slid["mine"][3] == 255 and slid["other"][3] < 215 and None not in seen, json.dumps([seen, slid["line"], slid["mine"], slid["other"]]))
        px, py = pg.evaluate(SPOT, None)
        touch("touchStart", px, py); pg.wait_for_timeout(50); touch("touchEnd")
        pg.wait_for_timeout(500)
        down = pg.evaluate(SEE, [Z, A])
        touch("touchStart", px, py); pg.wait_for_timeout(50); touch("touchEnd")
        pg.wait_for_timeout(120)
        said = pg.evaluate(SEE, [Z, A])
        check("the paper puts it down; with none chosen a press there says what a finished drawing always says", down["line"] is None and down["op"] == 0 and down["row"] is None and not down["nudge"] and said["nudge"] and said["points"] == was["points"], json.dumps([down["line"], down["op"], down["nudge"], said["nudge"]]))
        # Two fingers are the pinch; a lift the page never heard does not hold the next finger off.
        touch("touchStart", x, y); pg.wait_for_timeout(50); touch("touchEnd"); pg.wait_for_timeout(200)
        def two(kind, pts):
            cd.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": q[0], "y": q[1], "id": i} for i, q in enumerate(pts)]})
        zoom0 = pg.evaluate("() => canvas.getBoundingClientRect().width")
        two("touchStart", [(x2, y2)]); pg.wait_for_timeout(30)
        two("touchStart", [(x2, y2), (x2 + 50, y2 - 70)])         # both on the drawing, clear of its Keep drawing pill
        for i in range(1, 9):
            two("touchMove", [(x2 - i * 5, y2 + i * 2), (x2 + 50 + i * 6, y2 - 70 - i * 6)]); pg.wait_for_timeout(16)
        two("touchEnd", []); pg.wait_for_timeout(500)
        pinched = pg.evaluate("(w) => [padDrawer.line(), canvas.getBoundingClientRect().width / w]", zoom0)
        check("two fingers zoom the drawing and leave the line that was chosen", pinched[0] == A and pinched[1] > 1.2, json.dumps(pinched))
        pg.evaluate("() => { const b = document.querySelector('[data-zoom=reset], #zoomResetBtn'); if (window.ZoomView && ZoomView.reset) ZoomView.reset(); else if (b) b.click(); }"); pg.wait_for_timeout(500)
        lost = pg.evaluate("""([a, b]) => { const down = (id, p) => canvas.dispatchEvent(new PointerEvent('pointerdown', { pointerId: id, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, clientX: p[0], clientY: p[1], button: 0 }));
          down(71, a); const one = padDrawer.line(); down(72, b); const two = padDrawer.line(); window.dispatchEvent(new PointerEvent('pointerup', { pointerId: 72, bubbles: true })); return [one, two]; }""", [pg.evaluate(SPOT, A), pg.evaluate(SPOT, Z)])
        check("a finger whose lift was never heard does not hold the next one off", lost == [A, Z], json.dumps(lost))
        # The first line starts the music.
        fx, fy = pg.evaluate(SPOT, 0)
        touch("touchStart", fx, fy); pg.wait_for_timeout(50); touch("touchEnd")
        pg.wait_for_timeout(300)
        first = pg.evaluate(SEE, [0, A])
        check("the first line lights too, and says it stays where it is", first["line"] == 0 and first["op"] == 1 and first["row"] == "Line 1 \u00b7 0.00s" and first["off"] == [True, True, True] and first["hint"] == "Your first line starts the music, so it stays.", json.dumps([first["row"], first["off"], first["hint"]]))
        # Chosen in the strip, by the keyboard's way: lit here as well.
        pg.evaluate("() => { padDrawer.takeLine(null); }")
        pg.focus("#musicInTimePick")
        pg.keyboard.press("ArrowRight")
        pg.keyboard.press("ArrowRight")
        pg.wait_for_timeout(400)
        keyed = pg.evaluate(SEE, [2, A])
        check("a line chosen in the drawer is lit on the drawing as well", keyed["line"] == 2 and keyed["op"] == 1 and keyed["mine"][3] == 255, json.dumps([keyed["line"], keyed["op"], keyed["mine"]]))
        # A drag near the chosen line's block is that line's, though another's is nearer; a press that moves nothing picks the nearest.
        BLOCKS = """() => { const r = document.getElementById('musicTlCanvas').getBoundingClientRect(), v = document.getElementById('musicTimeline').dataset.view.split(' ').map(Number), tl = buildPlaybackTimeline(), out = []; tl.forEach(p => { if (p.rest || p.rc) return; if (p.start || !out.length) out.push(p.playT / 1000); });
          return { x: out.map(s => r.left + (s - v[0]) / v[1] * r.width), at: out, y: r.top + 13, perSec: r.width / v[1] }; }"""
        pg.evaluate("() => { padDrawer.takeLine(null); document.getElementById('musicTimeline').scrollIntoView({ block: 'center' }); }")
        pg.wait_for_timeout(900)
        B = pg.evaluate(BLOCKS)
        n = next(i for i in range(8, len(B["x"]) - 2) if 5 < B["x"][i + 1] - B["x"][i] < 16)     # two lines side by side, a finger's width apart
        pg.evaluate("(n) => padDrawer.takeLine(n)", n)
        pg.wait_for_timeout(300)
        X0 = B["x"][n + 1] + 2                               # on its neighbour's own block
        touch("touchStart", X0, B["y"])
        for i in range(1, 15):
            touch("touchMove", X0 - i * 3, B["y"])
            pg.wait_for_timeout(16)
        touch("touchEnd")
        pg.wait_for_timeout(400)
        drag = pg.evaluate(SEE, [n, A])
        check("a drag that lands near its block moves the line chosen, not the one whose block is under the finger", drag["marks"] is not None and [m[0] for m in drag["marks"]] == [n] and drag["line"] == n and drag["op"] == 1, json.dumps([n, drag["marks"], drag["line"]]))
        pg.evaluate("(n) => { musicFollow = { near: 100 }; syncMusicDrawer(); padDrawer.takeLine(n); }", n)
        pg.wait_for_timeout(700)
        B = pg.evaluate(BLOCKS)
        touch("touchStart", B["x"][n + 1] + 2, B["y"]); pg.wait_for_timeout(60); touch("touchEnd")
        pg.wait_for_timeout(300)
        check("...and a press that moves nothing picks the one it is on", pg.evaluate("() => padDrawer.line()") == n + 1)
        # Zoomed in: the strip goes to the line, and is still while the line is in the hand.
        for _ in range(3):
            pg.click('.mt-tl-mag-btn[data-mag="1"]')
            pg.wait_for_timeout(120)
        pg.wait_for_timeout(500)
        pg.evaluate("() => padDrawer.takeLine(24)")
        pg.wait_for_timeout(900)
        z = pg.evaluate(SEE, [24, None])
        B = pg.evaluate(BLOCKS)
        mid = B["at"][24] - z["view"][0]
        touch("touchStart", B["x"][24] + 1, B["y"])
        views = []
        for i in range(1, 13):
            touch("touchMove", B["x"][24] + 1 + i * 5, B["y"])
            pg.wait_for_timeout(20)
            views.append(pg.evaluate("() => document.getElementById('musicTimeline').dataset.view"))
        touch("touchEnd")
        pg.wait_for_timeout(900)
        zd = pg.evaluate(SEE, [24, None])
        B2 = pg.evaluate(BLOCKS)
        check("zoomed in, the strip goes to the line chosen, is still under it while a finger moves it, and is on it again after",
              z["view"][1] < 6 and 0.3 < mid / z["view"][1] < 0.7 and len(set(views)) == 1 and zd["marks"] and zd["marks"][0][0] == 24 and 0.3 < (B2["at"][24] - zd["view"][0]) / zd["view"][1] < 0.7, json.dumps([z["view"], mid, len(set(views)), zd["marks"], zd["view"], B2["at"][24]]))
        # Over a replay, and on the way back from it.
        pg.click("#playBtn")
        pg.wait_for_function("() => playing", timeout=5000)
        pg.wait_for_timeout(500)
        during = pg.evaluate(SEE, [24, None])
        pg.evaluate("() => { if (playing) playBtn.click(); }")
        pg.wait_for_function("() => !playing", timeout=5000)
        pg.wait_for_timeout(500)
        after = pg.evaluate(SEE, [24, None])
        check("nothing lies over the drawing while it plays, and the line is lit again after", during["op"] == 0 and after["op"] == 1 and after["line"] == 24, json.dumps([during["op"], after["op"], after["line"]]))
        browsing.pad_drawer_close(pg)
        pg.wait_for_timeout(500)
        shut = pg.evaluate(SEE, [24, None])
        check("the drawer put away puts it down, and the drawing is as it is", shut["line"] is None and shut["op"] == 0 and shut["cur"] == "not-allowed", json.dumps([shut["line"], shut["op"], shut["cur"]]))
        ctx.close()
        # A desk's mouse; and what it is not for.
        ctx, pg = pad(b, DESK, on=True)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(1200)
        x, y = pg.evaluate(SPOT, A)
        pg.mouse.click(x, y)
        pg.wait_for_timeout(400)
        desk = pg.evaluate(SEE, [A, Z])
        check("a desk's mouse does the same, and its pointer says a line can be pressed", desk["line"] == A and desk["op"] == 1 and desk["cur"] == "pointer" and desk["on"] < 1, json.dumps([desk["line"], desk["op"], desk["cur"], desk["on"]]))
        pg.set_viewport_size({"width": 1100, "height": 760})
        pg.wait_for_timeout(900)
        small = pg.evaluate(SEE, [A, Z])
        check("...and it stays on the drawing as the window changes", small["op"] == 1 and small["on"] < 1, json.dumps([small["op"], small["on"]]))
        pg.evaluate("() => { document.getElementById('addTakePill').click(); }")
        pg.wait_for_timeout(600)
        again = pg.evaluate(SEE, [A, Z])
        n0 = again["points"]
        x, y = pg.evaluate(SPOT, A)
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + 60, y + 30, steps=8); pg.mouse.up()
        pg.wait_for_timeout(400)
        drew = pg.evaluate(SEE, [A, Z])
        check("Keep drawing puts the light away, and a press on a line draws again", again["op"] == 0 and drew["op"] == 0 and drew["points"] > n0, json.dumps([again["op"], n0, drew["points"], drew["op"]]))
        ctx.close()
        ctx, pg = pad(b, DESK, on=False)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(1000)
        x, y = pg.evaluate(SPOT, A)
        pg.mouse.click(x, y)
        pg.wait_for_timeout(120)
        off = pg.evaluate(SEE, [None, None])
        check("with Follow the music off a finished drawing is what it always was", off["line"] is None and off["op"] == 0 and off["nudge"] and off["cur"] == "not-allowed", json.dumps([off["line"], off["op"], off["nudge"], off["cur"]]))
        ctx.close()

    if part("kept"):
        print("\nKEPT")
        ctx, pg = pad(b, on=True)
        pg.evaluate("() => { musicFollow = { near: 85, marks: [[18, 8]] }; syncMusicDrawer(); updateTrimUI(); }")
        full = pg.evaluate(LINES)
        SET = "() => musicFollow && ({ near: musicFollow.near, marks: musicFollow.marks || null, times: musicFollow.times || null, off: !!musicFollow.off })"
        file = pg.evaluate("() => JSON.parse(JSON.stringify(serializeSkribl()))")
        pg.evaluate("() => { scheduleAutosave(); }")
        pg.wait_for_timeout(2600)
        pg.reload()
        pg.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !!currentAudioBuffer", timeout=20000)
        pg.wait_for_timeout(500)
        back, l2 = pg.evaluate(SET), pg.evaluate(LINES)
        check("a reload brings it back as it was set, and the same replay", back == {"near": 85, "marks": [[18, 8]], "times": None, "off": False} and l2["all"] == full["all"], json.dumps([back, l2["end"]]))
        f = file["frames"][0]["music"].get("follow") or {}
        check("a backup keeps it, and where each line went", f.get("near") == 85 and f.get("marks") == [[18, 8]] and len(f.get("at") or []) == 66 and f.get("ms") == 16000, json.dumps({k: (v if k != "at" else len(v)) for k, v in f.items()}))
        pg.evaluate("(d) => { loadSkribl(d, false); }", file)
        early = pg.evaluate(LINES)                      # its song not decoded yet
        pg.wait_for_function("() => !!currentAudioBuffer", timeout=20000)
        pg.wait_for_timeout(400)
        check("...opened, it follows from the first moment, before its song has loaded, and after", early["end"] == 16000 and pg.evaluate(LINES)["all"] == full["all"] and pg.evaluate(SET)["marks"] == [[18, 8]], json.dumps([early["end"], pg.evaluate(SET)]))
        ctx.close()
        ctx, pg = pad(b, on=True)
        browsing.pad_drawer(pg, "music")
        pg.wait_for_timeout(400)
        pg.click("#musicRemove")            # the bin's two taps: the first asks
        pg.wait_for_timeout(250)
        pg.click("#musicRemove")
        pg.wait_for_timeout(500)
        out = pg.evaluate("() => [musicFollow, buildPlaybackTimeline().some(p => p.rest)]")
        pg.click("#toast button", timeout=4000)
        pg.wait_for_timeout(600)
        check("the song in the bin takes it away, and the bin's Undo brings both back", out == [None, False] and pg.evaluate("() => musicFollow && musicFollow.near === 100 && buildPlaybackTimeline().slice(-1)[0].playT === 16000"), json.dumps([out, pg.evaluate("() => musicFollow")]))
        plain = pg.evaluate("() => { musicFollow = null; return Object.keys(serializeSkribl().frames[0].music); }")
        check("a song nothing follows is written as it always was", "follow" not in plain, json.dumps(plain))
        ctx.close()

    # ------------------------------------------------------------------ post
    if part("post"):
        print("\nPOSTED")
        ctx, pg = pad(b, on=True)
        pg.evaluate("() => { musicFollow = { near: 100, marks: [[18, 8]] }; trimStart = 2; trimEnd = 14; syncMusicDrawer(); updateTrimUI(); }")
        full = pg.evaluate(LINES)
        # Posted by its own sheet, and what it sent read on the way.
        sent = []
        pg.on("request", lambda q: sent.append(q.post_data_buffer) if q.method == "POST" and q.url.rstrip("/").endswith("/api/skribls") else None)
        pg.click("#postBtn")
        pg.wait_for_timeout(500)
        hint = pg.evaluate("() => document.getElementById('postSpeedHint').textContent")
        pg.click("#postSubmitBtn")
        for _ in range(60):
            if sent:
                break
            pg.wait_for_timeout(100)
        body = sent[0] if sent else b""
        payload = json.loads(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body) if body else None
        song = ((payload or {}).get("frames") or [{}])[0].get("music") or {}
        check("the Post sheet says how it will start: in time with its music", hint == "In time with its music. Anyone watching can change it.", hint)
        check("a post says where each line goes, with its beat and its own marks as they fall in the clip", bool(payload) and song["follow"].get("marks") == [[18, 6]] and len(song.get("follow", {}).get("at", [])) == 66 and song["follow"]["ms"] == 12000 and song.get("tempo", {}).get("phase") == -2 and song.get("trimStart") == 0, json.dumps({k: (v if k not in ("data", "follow") else len(str(v))) for k, v in song.items()}))

        def send(d):
            tok = next((k["value"] for k in ctx.cookies(BASE) if k["name"] == "skribl_csrf"), "")
            r = ctx.request.post(BASE + "/api/skribls", data=json.dumps(d), headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
            return r.status, (r.json() or {})
        payload.update(title="In time, verify_follow", caption="", visibility="public")
        code, r = send(payload)
        sid = r.get("id")
        check("...and is taken", code in (200, 201) and bool(sid), f"{code} {str(r)[:200]}")
        page = ctx.request.get(BASE + "/s/" + sid).text()
        check("...and its page knows it is in time before the drawing has come", '"intime": true' in page or '"intime":true' in page or "&#34;intime&#34;: true" in page or "&#34;intime&#34;:true" in page, str("intime" in page))
        bad = []
        for ch in ({"at": [0, 5, 3, 9]}, {"ms": -4}, {"ms": None}, {"near": 140}, {"marks": [[1]]}, {"at": [0, 1, 2]}, {"times": 0}, {"off": "yes"}, {"marks": [[2, 1, -1]]}):
            d = json.loads(json.dumps(payload))
            f = d["frames"][0]["music"]["follow"]
            for k, v in ch.items():
                f[k] = v
                if v is None:
                    del f[k]
            bad.append(send(d)[0])
        check("what is out of order, too long, or not a number is refused", all(c == 400 for c in bad), str(bad))
        lp = ctx.new_page()
        lp.on("pageerror", lambda e: errs.append(str(e)))
        lp.goto(BASE + "/s/" + sid)
        lp.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !!musicFollow", timeout=20000)
        lp.wait_for_timeout(600)
        link = lp.evaluate(LINES)
        words = lp.evaluate("() => { const l = document.querySelector('.replay-line'); return l ? l.innerText.replace(/\\s+/g, ' ') : null; }")
        check("its link plays every point where the Pad did", max(abs(x - y) for x, y in zip(link["all"], full["all"])) < 1.01 and link["end"] == 12000, json.dumps([link["end"], full["end"]]))
        check("...and says it is in time with its music, with no word of pauses skipped", "in time with its music" in (words or "") and "watching at" not in (words or "") and "skipped" not in (words or ""), str(words))
        lp.evaluate("() => { const l = document.querySelector('.replay-line'); l.querySelector('.rl-speed').click(); l.querySelector('[data-r=\"2\"]').click(); }")
        lp.wait_for_timeout(200)
        check("...at another speed it says that speed", "watching at 2×" in lp.evaluate("() => document.querySelector('.replay-line').innerText.replace(/\\s+/g, ' ')"), lp.evaluate("() => document.querySelector('.replay-line').innerText.replace(/\\s+/g, ' ')"))
        lp.close()
        fp = ctx.new_page()
        fp.on("pageerror", lambda e: errs.append(str(e)))
        fp.goto(BASE + "/feed")
        fp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=sid, timeout=20000)
        ROW = "(id) => { const p = SkriblInline.find(id); return [p.el.parentElement.innerText.replace(/\\s+/g, ' ').slice(0, 300), p.state().totalMs]; }"
        early = fp.evaluate(ROW, sid)
        fp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); p.play(); }", sid)
        fp.wait_for_function("(id) => SkriblInline.find(id).state().state === 'playing'", arg=sid, timeout=20000)
        fp.wait_for_timeout(700)
        st = fp.evaluate(ROW, sid)
        check("in the feed it says so before it is played and while it plays, and lasts as long as its music", "in time with its music" in early[0] and "in time with its music" in st[0] and st[1] == 12000, json.dumps([early, st]))
        fp.close()
        # A LONG DRAWING, over a minute, left on Auto: any other starts on Fit.
        slow = json.loads(json.dumps(payload))
        slow["playSpeed"] = "auto"
        for p in slow["frames"][0]["strokes"]:
            p["t"] = p["t"] * 6
        slow["title"] = "In time, long"
        plain = json.loads(json.dumps(slow))
        plain["title"] = "Long, its own pace"
        del plain["frames"][0]["music"]["follow"]
        other = json.loads(json.dumps(slow))
        other["title"] = "Another drawing's fit"
        other["frames"][0]["music"]["follow"]["at"] = other["frames"][0]["music"]["follow"]["at"][:40]
        got = {}
        for name, d in (("follows", slow), ("own", plain), ("another's", other)):
            code, r = send(d)
            lp = ctx.new_page()
            lp.goto(BASE + "/s/" + r["id"])
            lp.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0", timeout=20000)
            lp.wait_for_timeout(500)
            got[name] = lp.evaluate("() => [replayChoice, document.querySelector('.replay-line').innerText.replace(/\\s+/g, ' ')]")
            lp.goto(BASE + "/feed")
            lp.wait_for_function("(id) => window.SkriblInline && SkriblInline.find(id)", arg=r["id"], timeout=20000)
            words = "(id) => SkriblInline.find(id).el.parentElement.innerText.replace(/\\s+/g, ' ').slice(0, 200)"
            got[name].append(lp.evaluate(words, r["id"]))
            lp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); p.play(); }", r["id"])
            lp.wait_for_function("(id) => SkriblInline.find(id).state().state === 'playing'", arg=r["id"], timeout=20000)
            lp.wait_for_timeout(300)
            got[name].append(lp.evaluate(words, r["id"]))
            lp.close()
        T = "in time with its music"
        check("a drawing of over a minute left on Auto starts in time with its music, on its page and in the feed, before it plays and as it does",
              got["follows"][0] == 1 and all(T in w for w in got["follows"][1:]), json.dumps(got["follows"]))
        check("...where one at its own pace starts on Fit, and one with another drawing's fit is that and says no such thing",
              all(got[k][0] == "fit" and all("Fit" in w and T not in w for w in got[k][1:]) for k in ("own", "another's")), json.dumps([got["own"], got["another's"]]))
        ed = ctx.new_page()
        ed.goto(BASE + "/skribl-pad")
        ed.wait_for_function("() => typeof loadSkribl === 'function' && !!window.SkriblMusicFit")
        got = ctx.request.get(BASE + f"/api/skribls/{sid}").json()
        ed.evaluate("(d) => { loadSkribl(d, false); }", got["skribl"])
        ed.wait_for_function("() => !!currentAudioBuffer", timeout=20000)
        ed.wait_for_timeout(700)
        check("opened to be edited, it is as it was set, fitted to the same beats", ed.evaluate("() => musicFollow && musicFollow.near === 100 && JSON.stringify(musicFollow.marks) === '[[18,6]]'") and max(abs(x - y) for x, y in zip(ed.evaluate(LINES)["all"], full["all"])) < 3,
              json.dumps([ed.evaluate("() => musicFollow && [musicFollow.near, musicFollow.marks]"), ed.evaluate(LINES)["end"]]))
        ed.close()
        # A DRAW-BACK on it (social/drawback.py join), the two as the site joins them.
        from social import drawback  # noqa: E402
        his = {"version": 2, "schemaVersion": 2, "pauseMode": "tight", "frames": [{"strokes": [{"x": 10, "y": 10, "t": 0, "size": 4, "color": "#7c5cff", "start": True}, {"x": 90, "y": 60, "t": 400, "size": 4, "color": "#7c5cff"}], "strokeGroups": [2]}]}
        for name, both in (("joined", drawback.join(got["skribl"], his)), ("his alone", drawback.view(got["skribl"], drawback.own(got["skribl"], his), "his"))):
            m = both["frames"][0]["music"]
            check(f"a draw-back on it ({name}) has their song, fitted to nothing", bool(m) and bool(m.get("data")) and "follow" not in m, str(sorted(m or {})))
        check("...and theirs is as it was", got["skribl"]["frames"][0]["music"].get("follow") is not None)
        ctx.close()

    # ------------------------------------------------------------------ file
    if part("file"):
        print("\nA SAVED VIDEO")
        ctx, pg = pad(b, on=True)
        # The encoder stood in for: what it was asked for, and the drawing on its canvas at half way.
        FILM = """async () => { window.SkriblCredit = null; const M = window.SkriblMp4 || (window.SkriblMp4 = {}); M.prepare = async (w, h) => ({ w: w - w % 2, h: h - h % 2 }); M.aacSupported = async () => true;
          const done = new Promise(ok => { M.encode = async (o) => { const N = Math.round(o.durationSec * 30), at = Math.round(N / 2); o.drawFrame(at, false);   // the one frame: what is due by then is laid at once
            const c = o.canvas, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] + d[i + 1] + d[i + 2] < 300) n++; ok([o.durationSec, n, o.audio ? o.audio.duration : null]); return new ArrayBuffer(8); }; });
          """ + browsing.MAKE_VIDEO + """; return Promise.race([done, new Promise(r => setTimeout(() => r('late'), 12000))]); }"""
        on = pg.evaluate(FILM)
        pg.wait_for_timeout(500)
        pg.evaluate("() => { musicFollow = null; }")
        off = pg.evaluate(FILM)
        check("a saved video is as long as its music, to the frame; one that follows nothing is its drawing and a moment more",
              on != "late" and off != "late" and abs(on[0] - 16) < 0.034 and abs(off[0] - 14.4) < 0.06, json.dumps([on, off]))
        check("...and half way through it, less of the drawing is there: it is in the music's time", on != "late" and off != "late" and 0 < on[1] < off[1] * 1.02 and on[1] != off[1], json.dumps([on[1], off[1]]))
        ctx.close()

    # ------------------------------------------------------------------ flip
    if part("flip"):
        print("\nNOT FOR FLIP, OR A GIFT'S TUNE")
        ctx = b.new_context(**DESK)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + "/flip")
        pg.wait_for_timeout(700)
        check("Flip has no such card: its Beat turns its pages in time already", pg.evaluate("() => !document.getElementById('musicInTime') && !!document.getElementById('musicPickLine') && !window.SkriblMusicFit"))
        pg.goto(BASE + "/skribl-pad?compose=1&tune=1")
        pg.wait_for_timeout(700)
        check("nor has a gift's tune, which plays once under no drawing", pg.evaluate("() => !document.getElementById('musicInTime')"))
        ctx.close()

    check("no page threw", not errs, "; ".join(errs[:3]))
    b.close()

bad = [n for ok, n in results if not ok]
print(f"\n{sum(1 for ok, _ in results if ok)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
