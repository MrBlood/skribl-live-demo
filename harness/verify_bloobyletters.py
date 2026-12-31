#!/usr/bin/env python3
"""BLOOBY'S LETTERS IN TEXT (Dec 26; the owner: "I want it to BE blooby. It will be blooby", then "I love the letters ... For
now can they be a font in the text tool"; lib/textwrite.js, skribl/static/fonts/text-blooby.json, made by
harness/tools/make_blooby_letters.py). On the Pad and on Flip:

  1. THE LETTERS THEMSELVES, read out of the file: every letter, number and the punctuation people write; each one marker first
     and then ink; every o and O him, three of them and no two alike, with two eyes, a mouth and a pink cheek; the dots of i, j,
     !, ?, . and , pink with ink round them; a letter come again another drawing; each line's time running forward; and the file
     small enough for a phone (under 60 KB as it is sent).
  2. HIS PLACE IN THE DRAWER: Style is five in one row, each a finger's height, his name written in his own letters inside its
     button with nothing past its edge, from a 320 phone to a desk, light and dark; and on a phone's keyboard the same row.
  3. THE WORDS: chosen and typed, they show in marker, ink and pink where they will be written; Write it writes them letter by
     letter in time; what is kept is those three inks, the marker the pen's own colour, each line's width in keeping with the
     letters' height; one Undo takes them back and Redo brings them.
  4. HIS INK SHOWS WHEREVER HE IS: dark on a light paper, light on a dark one, dark again for a pale marker on a dark paper,
     light on a black marker; his pink pales on a pink marker; and a paper or a pen changed while the drawer is up is followed.
  5. THICKNESS IS HIS INK'S: his own until it is moved; moved, his ink alone changes and the marker does not; and it is not the
     other styles', nor theirs his. SPEED is his own at 1x and four times quicker at 4x.
  6. NOTHING TYPED IS LEFT OUT: a character he has no letter for (an accent, an @) comes from Print, inked and filled as he is.
  7. IT IS A DRAWING LIKE ANY OTHER: saved, it comes back point for point, and the server takes it as a post's.
  8. HIS OUTLINE'S COLOUR (the owner: "Is there a way to pick the outline color?"): with his letters the Thickness tile is his
     Outline's, with the pen's own colours and picker under the slider and Auto first; one picked, all his ink is in it, words and
     tile alike, and the marker and his pink stay; Auto brings his own back; it is kept for next time, and a setting spoiled on
     the way is his own again. Another style's tile is its Thickness, and his colour is not its. The colour
     picked wears its ring, black as any other, here and among the pen's own (on a light page black had none until Dec 26).
  9. THE WORDS IN SIGHT: on a phone, a tile open, big words near the top stand under the header and above the tools, gliding there;
     a press on them moves nothing and a drag moves them from where they show; the tile closed they are back, and they are written
     where they were put.
 10. NOT IN THE FIRST OPEN: what Text's drawer needs once it is open (lib/textlook.js) comes after the page is up; while it will
     not come, Text still writes in the other styles, and it is asked for again the next time.
 11. AN OUTLINE ON EVERY STYLE (the owner: "will the outline be available for all fonts?", and "Yes" to its picture): under
     Thickness, None first, and the words are as they always were. A colour picked, each word is written in it first, as wide as
     its line and the outline on both sides, and then in the pen's over it, a word at a time: Skribl, Print, Script and Yours. Its
     thickness is its own slider's, which unfolds with a colour and folds away with None, the page gliding; it is kept for next
     time, comes on by itself where the file that draws it is late, and is not Blooby's, nor his its.

LETTERS_PART=<n>[,<m>] runs those alone (calibration); LETTERS_ED=pad or flip one editor.
"""
import gzip
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assertions import make_check
import browsing

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    raise SystemExit(77)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "skribl" / "static" / "fonts" / "text-blooby.json"
PART, ONLY_ED = os.environ.get("LETTERS_PART", ""), os.environ.get("LETTERS_ED", "")
PURPLE, DARK, LIGHT, PINK, PALE = "#7c5cff", "#1f1b2e", "#d8ceff", "#ff6f91", "#ffd3de"
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nLETTERS {n} — {label}")
    return True


def undelta(a, w=4):
    out, prev = [], [0] * w
    for i in range(0, len(a), w):
        prev = [p + d for p, d in zip(prev, a[i:i + w])]
        out.append(prev)
    return out


DOC = json.loads(FILE.read_text(encoding="utf-8"))
G, U = DOC["g"], DOC["u"]

if part(1, "the letters themselves"):
    want = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?'\"-:;&()/+=*"
    missing = [c for c in want if c not in G]
    order = [c for c, tries in G.items() for t in tries if c not in ".,:;'\"" and "f" in [x[0] for x in t[1:]]
             and [x[0] for x in t[1:]].index("k") < max(i for i, x in enumerate(t[1:]) if x[0] == "f")]
    check("every letter, number and the punctuation people write is there, and in each the marker goes down before his ink",
          DOC["kind"] == "drawn" and not missing and not order, json.dumps({"missing": missing, "ink before marker": order}))
    faces = {}
    for c in "oO":
        for t in G[c]:
            small = [x for x in t[1:] if x[0] == "k" and x[1] < 0.85 * max(y[1] for y in t[1:] if y[0] == "k")]
            faces.setdefault(c, []).append([len(small), sum(1 for x in t[1:] if x[0] == "p")])
    # (Two eyes and a mouth in his thinner ink, one cheek in pink; three moods, the drawings of them different.)
    moods = {c: len({json.dumps(t[1:]) for t in G[c]}) for c in "oO"}
    check("every o and O is him: two eyes and a mouth, one pink cheek, and three of each, no two alike",
          all(f == [3, 1] for v in faces.values() for f in v) and moods == {"o": 3, "O": 3} and [len(G[c]) for c in "oO"] == [3, 3], json.dumps({"faces": faces, "different": moods}))
    dots = {c: [[x[0] for x in t[1:]].count("p") for t in G[c]] for c in "ij!?.,"}
    inked = all([x[0] for x in t[1:]][-1] == "k" for c in "ij!?.," for t in G[c])
    bare = [c for c, tries in G.items() if c not in "ijoO!?.,:;'’\"" for t in tries if any(x[0] == "p" for x in t[1:])]
    check("the dots are pink with his ink round them, last, and no other letter has pink in it",
          all(min(v) >= 1 for v in dots.values()) and inked and not bare, json.dumps({"pink lines": dots, "ink last": inked, "pink elsewhere": bare}))
    again = [c for c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" if len(G.get(c, [])) < 2 or json.dumps(G[c][0]) == json.dumps(G[c][1])]
    back = [c for c, tries in G.items() for t in tries for a, b in [(p, q) for x in t[1:] for p, q in zip(undelta(x[2]), undelta(x[2])[1:])] if b[2] < a[2]]
    ends = [max(undelta(x[2])[-1][2] for x in t[1:]) for c in "abcdefghijklmnopqrstuvwxyz" for t in G[c]]
    heavy = len(gzip.compress(FILE.read_bytes(), 6))
    check("a letter come again is another drawing of it; every line's time runs forward, a letter taking a letter's time (0.3 to 2 s); and"
          " the file is under 60 KB as it is sent", not again and not back and 300 <= min(ends) and max(ends) <= 2000 and heavy < 60_000,
          json.dumps({"the same twice": again, "time runs back": sorted(set(back)), "a letter takes, ms": [min(ends), max(ends)], "bytes sent": heavy}))

PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860})
ED = {"pad": {"route": "/skribl-pad", "canvas": "#canvas", "undo": "#undoBtn", "redo": "#redoBtn", "got": "() => [strokes, strokeGroups]", "paper": "(c) => setCanvasGround(c)"},
      "flip": {"route": "/flip", "canvas": "#pad", "undo": "#undo", "redo": "#redo", "got": "() => [frame().strokes, frame().strokeGroups]", "paper": "(c) => setBg(c)"}}
LINES = """(src) => { const [s, g] = (0, eval)('(' + src + ')')(); let i = 0; return g.map(n => { const l = s.slice(i, i + n); i += n;
  return { ink: l[0].color, w: Math.max(...l.map(p => p.size)), n: l.length, x: [Math.min(...l.map(p => p.x)), Math.max(...l.map(p => p.x))],
           y: [Math.min(...l.map(p => p.y)), Math.max(...l.map(p => p.y))], t: [l[0].t, l[l.length - 1].t] }; }); }"""
# The inks the words show in before they are written: how much of the preview is near each colour.
SHOWS = """(cols) => { const c = document.getElementById('txPreview'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, n = cols.map(() => 0);
  const rgb = cols.map(h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)));
  for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) rgb.forEach((q, k) => { if (Math.abs(d[i] - q[0]) + Math.abs(d[i + 1] - q[1]) + Math.abs(d[i + 2] - q[2]) < 24) n[k]++; });
  return n; }"""


def hand():
    """Your hand, made of Skribl's own a to z (as verify_text's hand_seed makes one), so Yours has letters to write."""
    owner = json.loads((FILE.parent / "text-skribl.json").read_text(encoding="utf-8"))
    g = {}
    for k in "abcdefghijklmnopqrstuvwxyz":
        p, n = [], []
        for line in owner["g"][k]:
            pts = undelta(line, 3)
            n.append(len(pts))
            # (Pressed harder in the middle of each line than at its ends, as a pen is.)
            p += [[round(100 + x / owner["u"] * 116, 2), round(148 - y / owner["u"] * 116, 2), round(4 + 5 * min(i, len(pts) - 1 - i) / max(1, len(pts) / 2), 2), t] for i, (x, y, t) in enumerate(pts)]
        g[k] = {"p": p, "n": n, "b": [0, 0, 200, 200], "l": [0.16, 0.334, 0.74, 0.94], "c": PURPLE}
    return {"v": 1, "o": 2, "at": None, "mode": "tiles", "r": True, "g": g}


def opened(b, ed, *, dev=PHONE, theme="light", prefs=None, own=None):
    c = b.new_context(color_scheme=theme, **dev)
    if own:
        c.add_init_script("if (!sessionStorage.getItem('seeded')) localStorage.setItem('skribl.letters.v1', %s);" % json.dumps(json.dumps(own)))
    c.add_init_script("if (!sessionStorage.getItem('seeded')) { sessionStorage.setItem('seeded', '1'); localStorage.setItem('skribl.text.v1', %s); }"
                      % json.dumps(json.dumps(dict({"style": "blooby", "size": 0.12, "weight": None, "line": None, "speed": 12}, **(prefs or {})))))
    q = c.new_page()
    q._errs = []
    q.on("pageerror", lambda e: q._errs.append(str(e)[:200]))
    q.on("console", lambda m: q._errs.append(m.text[:200]) if m.type == "error" else None)
    browsing.goto(q, BASE, ED[ed]["route"] + "?theme=" + theme)
    q.wait_for_function("() => !!window.SkriblText", timeout=20000)
    q.wait_for_timeout(400)
    q.evaluate("() => window.SkriblHints && SkriblHints.hide()")
    return c, q


def text(q, words):
    """Text chosen, as a person chooses it, his letters in, and the words typed."""
    q.evaluate("() => document.querySelector('#shapeSeg [data-shape=\"text\"]').click()")
    q.wait_for_function("() => { const s = document.querySelector('.tx-style[data-style=blooby] svg'); return !!s; }", timeout=15000)
    q.wait_for_timeout(450)
    typed(q, words)


def typed(q, words):
    q.evaluate("(w) => { const f = document.getElementById('txField'); f.value = w; f.dispatchEvent(new Event('input', { bubbles: true })); }", words)
    q.wait_for_timeout(250)


def written(q, ed):
    # (Watched from before the press: three letters at the quickest are written in a quarter of a second, and a box that is busy can look away for longer.)
    q.evaluate("""() => { let on = false; window.WROTE = false; new MutationObserver((m, o) => { const now = document.body.classList.contains('text-writing');
      if (now) on = true; else if (on) { window.WROTE = true; o.disconnect(); } }).observe(document.body, { attributes: true, attributeFilter: ['class'] }); }""")
    q.click("#txGo")
    q.wait_for_function("() => window.WROTE", timeout=65000)
    q.wait_for_timeout(300)
    return q.evaluate(LINES, ED[ed]["got"])


errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    if part(2, "his place in the drawer"):
        ROW = """() => { const row = document.getElementById('txStyles').getBoundingClientRect(), bs = [...document.querySelectorAll('.tx-style')];
          return { n: bs.length, tops: new Set(bs.map(e => Math.round(e.getBoundingClientRect().top))).size, tall: Math.min(...bs.map(e => e.getBoundingClientRect().height)),
            wide: Math.round(document.documentElement.scrollWidth - innerWidth), past: Math.round(Math.max(...bs.map(e => e.getBoundingClientRect().right)) - row.right),
            his: (() => { const e = bs.find(x => x.dataset.style === 'blooby'), s = e.querySelector('svg'), r = e.getBoundingClientRect(), inks = new Set([...s.querySelectorAll('path')].map(q => q.getAttribute('stroke')));
              const ps = [...s.querySelectorAll('path')].map(q => q.getBoundingClientRect()), l = Math.min(...ps.map(q => q.left)), t = Math.min(...ps.map(q => q.top)), R = Math.max(...ps.map(q => q.right)), B = Math.max(...ps.map(q => q.bottom));
              return { inks: inks.size, spare: [l - r.left, t - r.top, r.right - R, r.bottom - B].map(v => Math.round(v * 10) / 10), says: e.getAttribute('aria-label'), on: e.getAttribute('aria-pressed') }; })(),
            spill: bs.filter(e => { const c = e.firstElementChild; if (!c) return false; const a = c.getBoundingClientRect(), z = e.getBoundingClientRect(); return a.left < z.left || a.right > z.right || a.top < z.top || a.bottom > z.bottom; }).map(e => e.dataset.style) }; }"""
        for ed in ED:
            if ONLY_ED and ed != ONLY_ED:
                continue
            seen = {}
            for name, dev, theme in (("320", dict(PHONE, viewport={"width": 320, "height": 700}), "light"), ("402", PHONE, "dark"), ("desk", DESK, "light")):
                c, q = opened(b, ed, dev=dev, theme=theme)
                text(q, "")
                seen[name] = q.evaluate(ROW)
                if name == "402":
                    # (Up on a phone's keyboard the row stays under the words: the class the keyboard's own check puts on.)
                    q.evaluate("() => document.getElementById('txSheet').classList.add('typing')")
                    q.wait_for_timeout(150)
                    seen["402, typing"] = q.evaluate(ROW)
                errs += q._errs
                c.close()
            good = all(v["n"] == 5 and v["tops"] == 1 and v["tall"] >= 44 and v["wide"] <= 0 and v["past"] <= 0 and not v["spill"]
                       and v["his"]["inks"] == 3 and min(v["his"]["spare"]) >= 1 and v["his"]["says"] == "Blooby" and v["his"]["on"] == "true" for v in seen.values())
            check(f"{ed}: Style is five in one row, a finger's height, his name in his own three inks inside its button: on a 320 phone, the owner's (dark), on"
                  " its keyboard, and on a desk", good, json.dumps(seen))

    for ed in ED:
        if ONLY_ED and ed != ONLY_ED:
            continue
        e = ED[ed]
        if part(3, f"the words, on {ed}"):
            c, q = opened(b, ed)
            text(q, "hi Blooby!")
            shows = q.evaluate(SHOWS, [PURPLE, DARK, PINK])
            cap = q.evaluate("() => { const s = typeof getCanvasLogicalSize === 'function' ? getCanvasLogicalSize() : { width: CW, height: CH }; return SkriblText.dials().size * Math.min(s.width, s.height); }")
            before = len(q.evaluate(LINES, e["got"]))
            got = written(q, ed)
            inks = {k: [l for l in got if l["ink"] == k] for k in (PURPLE, DARK, PINK)}
            wide = {k: [round(min(l["w"] for l in v) / cap, 3), round(max(l["w"] for l in v) / cap, 3)] if v else None for k, v in inks.items()}
            left = [l["x"][0] for l in got if l["ink"] == PURPLE]
            forward = all(a["t"][0] <= z["t"][0] for a, z in zip(got, got[1:])) and got[-1]["t"][1] > got[0]["t"][0] + 300
            q.click(e["undo"])
            q.wait_for_timeout(300)
            undone = len(q.evaluate(LINES, e["got"]))
            q.click(e["redo"])
            q.wait_for_timeout(300)
            redone = len(q.evaluate(LINES, e["got"]))
            check(f"{ed}: typed, they show in marker, ink and pink before they are written; written, they are kept in those three and no other, letter by letter,"
                  " in time; the marker about a quarter of a capital wide and his ink a sixteenth; one Undo takes them and Redo brings them back",
                  before == 0 and min(shows) > 15 and shows[0] > shows[1] and sum(len(v) for v in inks.values()) == len(got) and all(inks.values()) and forward
                  and wide[PURPLE] and 0.12 < wide[PURPLE][1] < 0.3 and 0.045 < wide[DARK][1] < 0.09 and left[0] < left[-1] and undone == 0 and redone == len(got),
                  json.dumps({"shown, px": shows, "lines": {k: len(v) for k, v in inks.items()}, "widths, in capitals": wide, "in time": forward, "Undo, Redo": [undone, redone, len(got)]}))
            errs += q._errs
            c.close()

        if part(4, f"his ink shows wherever he is, on {ed}"):
            c, q = opened(b, ed)
            text(q, "oh hi!")
            said = {}
            for name, paper, pen, ink, pink in (("his own, on paper", "#f6f2ea", PURPLE, DARK, PINK), ("on a dark paper", "#17132b", PURPLE, LIGHT, PINK), ("yellow on a dark paper", "#17132b", "#ffe066", DARK, PINK),
                                                ("a black marker", "#f6f2ea", "#111318", LIGHT, PINK), ("a pink marker", "#f6f2ea", PINK, DARK, PALE)):
                q.evaluate(e["paper"], paper)
                q.evaluate("(k) => { color = k; }", pen)
                q.wait_for_timeout(350)
                other = LIGHT if ink == DARK else DARK
                said[name] = dict(zip(("marker", "ink", "the other ink", "pink"), q.evaluate(SHOWS, [pen, ink, other, pink])))
            check(f"{ed}: his ink is the one that shows, dark or light, by the marker and the paper, and his pink pales on a pink marker; the paper and the pen changed"
                  " while the drawer is up, the words follow", all(v["marker"] > 60 and v["ink"] > 60 and v["the other ink"] < 0.03 * v["ink"] and v["pink"] > 4 for v in said.values()), json.dumps(said))
            errs += q._errs
            c.close()

        if part(5, f"thickness is his ink's, on {ed}"):
            c, q = opened(b, ed)
            text(q, "hey")

            def widths():
                return q.evaluate("""([m, k]) => { const p = SkriblText.plan ? SkriblText.plan() : null; if (!p) return null; const w = c => Math.round(100 * Math.max(...p.strokes.filter(s => s[0].color === c).flat().map(z => z.size))) / 100;
                  return { marker: w(m), ink: w(k), ms: p.ms, says: document.getElementById('txWeightOut').textContent }; }""", [PURPLE, DARK])

            def dial(sel, v):
                q.evaluate("([s, v]) => { const r = document.querySelector(s); r.value = String(v); r.dispatchEvent(new Event('input', { bubbles: true })); }", [sel, v])
                q.wait_for_timeout(200)
            own = widths()
            top = q.evaluate("() => [document.getElementById('txWeight').min, document.getElementById('txWeight').max].map(Number)")
            dial("#txWeight", 2)
            thin = widths()
            dial("#txWeight", top[1])
            fat = widths()
            q.evaluate("() => document.querySelector('.tx-style[data-style=print]').click()")
            q.wait_for_timeout(300)
            print_ = q.evaluate("() => SkriblText.dials()")
            dial("#txWeight", 9)
            q.evaluate("() => document.querySelector('.tx-style[data-style=blooby]').click()")
            q.wait_for_timeout(300)
            back = widths()
            slow = q.evaluate("() => { const r = document.getElementById('txSpeed'); r.value = '4'; r.dispatchEvent(new Event('input', { bubbles: true })); return 0; }")
            q.wait_for_timeout(200)
            at1 = widths()
            dial("#txSpeed", 8)
            at4 = widths()
            check(f"{ed}: his ink is his own until it is moved, and moved it is his ink alone that changes, never the marker; Print's thickness is not his, nor his Print's; and"
                  " at 4x he is written four times as fast as at 1x",
                  bool(own) and own["marker"] == thin["marker"] == fat["marker"] and thin["ink"] < own["ink"] * 0.75 and fat["ink"] > own["ink"] * 1.8 and print_["own"] is False
                  and back["ink"] == fat["ink"] and slow == 0 and at1["ms"] > 1000 and abs(at1["ms"] / at4["ms"] - 4) < 0.1,
                  json.dumps({"his own": own, "2px": thin, "the most": [top, fat], "Print": print_, "back to him": back, "1x, 4x": [at1["ms"], at4["ms"]]}))
            errs += q._errs
            c.close()

        if part(6, f"nothing typed is left out, on {ed}"):
            c, q = opened(b, ed)
            text(q, "café @ noon")
            note = q.evaluate("() => { const s = document.getElementById('txSkip'); return !!s && !s.hidden; }")
            got = written(q, ed)
            per = {k: sum(1 for l in got if l["ink"] == k) for k in (PURPLE, DARK, PINK)}
            other = [l["ink"] for l in got if l["ink"] not in per]
            # The é and the @ are Print's lines, each laid twice: in his ink, over a quarter of a capital wide (his own ink is a
            # sixteenth), and in the marker over it, narrower, along the very same way.
            cap = q.evaluate("() => { const s = typeof getCanvasLogicalSize === 'function' ? getCanvasLogicalSize() : { width: CW, height: CH }; return SkriblText.dials().size * Math.min(s.width, s.height); }")
            broad = [l for l in got if l["ink"] == DARK and l["w"] > 0.2 * cap]
            dressed = sum(1 for a in broad if any(z["ink"] == PURPLE and z["w"] < a["w"] * 0.8 and abs(z["x"][0] - a["x"][0]) < 1 and abs(z["x"][1] - a["x"][1]) < 1 for z in got))
            check(f"{ed}: an accent and an @, which he has no letters for, are written too, inked and filled as he is, and nothing is said to be left out",
                  not note and not other and len(broad) >= 2 and dressed == len(broad) and min(per.values()) >= 1, json.dumps({"said": note, "lines": per, "another ink": other, "his ink laid broad, and the marker over it": [len(broad), dressed]}))
            errs += q._errs
            c.close()

        if part(7, f"a drawing like any other, on {ed}"):
            c, q = opened(b, ed)
            text(q, "ooo")
            got = written(q, ed)
            q.wait_for_timeout(1500)
            q.reload(wait_until="load")
            q.wait_for_function("(src) => { const [s] = (0, eval)('(' + src + ')')(); return s.length > 0; }", arg=e["got"], timeout=20000)
            q.wait_for_timeout(400)
            again = q.evaluate(LINES, e["got"])
            near = lambda a, z: len(a) == len(z) and all(m["ink"] == n["ink"] and m["n"] == n["n"] and abs(m["w"] - n["w"]) < 0.02 and abs(m["x"][0] - n["x"][0]) < 0.02 for m, n in zip(a, z))  # noqa: E731
            took = q.evaluate("""async () => { const d = typeof serializeSkribl === 'function' ? serializeSkribl({ draft: true }) : serializeFlip();
              const r = await fetch(SKRIBL_DRAFTS.api, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': SKRIBL_CSRF_TOKEN },
                body: JSON.stringify({ kind: typeof serializeSkribl === 'function' ? 'pad' : 'flip', title: 'Blooby', payload: d }) }); return [r.status, (await r.text()).slice(0, 160)]; }""")
            moods = [l for l in got if l["ink"] == PINK]
            # The three o's, each from its marker to its cheek: another of his tries each time, so no two the same.
            each, cur = [], []
            for l in got:
                cur.append([l["n"], round(l["x"][1] - l["x"][0], 1), round(l["y"][1] - l["y"][0], 1)])
                if l["ink"] == PINK:
                    each.append(json.dumps(cur))
                    cur = []
            check(f"{ed}: three o's in a word are three of him, no two the same; kept on this device and opened again, his letters are the same lines in the same"
                  " inks; and the server finds nothing wrong with them",
                  near(got, again) and len(moods) == 3 and len(set(each)) == 3 and (took[0] in (200, 201) or (took[0] in (401, 403) and "sign" in took[1].lower())),
                  json.dumps({"lines": [len(got), len(again)], "cheeks": len(moods), "different": len(set(each)), "the server": took}))
            errs += q._errs
            c.close()

        INKS = """() => { const p = SkriblText.plan(), n = {}; if (!p) return null; p.strokes.forEach(s => { n[s[0].color] = (n[s[0].color] || 0) + 1; }); return n; }"""
        TILE = """() => { const r = document.getElementById('txOutline'), on = r && !r.hidden, c = document.querySelector('#txTiles canvas[data-art=weight]');
          const d = c.width ? c.getContext('2d').getImageData(0, 0, c.width, c.height).data : [], seen = {};
          for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 250) { const h = '#' + [0, 1, 2].map(k => d[i + k].toString(16).padStart(2, '0')).join(''); seen[h] = (seen[h] || 0) + 1; }
          return { says: document.querySelector('.dp-tile[data-dp=weight] .dp-k').textContent, colours: on ? r.querySelectorAll('#txInks .color-dot').length : 0,
            auto: on ? document.getElementById('txAuto').getAttribute('aria-pressed') : null, marked: on ? [...r.querySelectorAll('.color-dot.active')].map(b => b.dataset.color || 'its own') : [],
            picture: Object.entries(seen).sort((a, z) => z[1] - a[1]).slice(0, 2).map(v => v[0]) }; }"""
        if part(8, f"his outline's colour, on {ed}"):
            c, q = opened(b, ed)
            text(q, "oh hi!")
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(500)
            auto = [q.evaluate(INKS), q.evaluate(TILE)]
            sized = q.evaluate("""() => { const v = e => { const r = e.getBoundingClientRect(); return [r.left, r.right, r.height]; }, a = v(document.getElementById('txAuto')), p = v(document.getElementById('txWeightPanel'));
              const d = [...document.querySelectorAll('#txInks .color-dot')].map(v); return { auto: Math.round(a[2]), apart: Math.min(...d.slice(1).map((r, i) => r[0] - d[i][1])), inside: d[0][0] >= p[0] && d[d.length - 1][1] <= p[1] }; }""")
            q.click("#txInks .color-dot[data-color='#ff6c2f']")
            q.wait_for_timeout(250)
            orange = [q.evaluate(INKS), q.evaluate(TILE), q.evaluate(SHOWS, ["#ff6c2f", DARK])]
            at_once = q.evaluate("() => (JSON.parse(localStorage.getItem('skribl.text.v1')).his || {}).edge")
            q.evaluate("() => { const i = document.getElementById('txInk'); i.value = '#0a7d5b'; i.dispatchEvent(new Event('input', { bubbles: true })); }")
            q.wait_for_timeout(250)
            mine = [q.evaluate(INKS), q.evaluate(TILE)]
            q.click(".tx-style[data-style=print]")
            q.wait_for_timeout(300)
            other = [q.evaluate(INKS), q.evaluate(TILE)]
            q.click(".tx-style[data-style=blooby]")
            q.wait_for_timeout(300)
            got = written(q, ed)
            kept = sorted({l["ink"] for l in got})
            q.reload(wait_until="load")
            q.wait_for_function("() => !!window.SkriblText", timeout=20000)
            q.wait_for_timeout(600)
            text(q, "oh hi!")
            back = q.evaluate(INKS)
            q.evaluate("() => { const p = JSON.parse(localStorage.getItem('skribl.text.v1')); p.his = { line: 'thick', edge: 'url(#x)' }; localStorage.setItem('skribl.text.v1', JSON.stringify(p)); }")
            q.reload(wait_until="load")
            q.wait_for_function("() => !!window.SkriblText", timeout=20000)
            q.wait_for_timeout(600)
            text(q, "oh hi!")
            spoiled = q.evaluate(INKS)
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(500)
            q.click("#txInks .color-dot[data-color='#ffffff']")
            q.wait_for_timeout(200)
            white = q.evaluate(INKS)
            q.click("#txAuto")
            q.wait_for_timeout(200)
            again = [q.evaluate(INKS), q.evaluate(TILE)]
            # The ring that says which colour is picked, on every colour, black too, here and on the pen's own; light, then dark.
            RING = """([row, hex]) => { const d = document.querySelector(row + ' .color-dot[data-color="' + hex + '"]'); d.click(); return new Promise(ok => setTimeout(() => ok([getComputedStyle(d).boxShadow, d.classList.contains('active')]), 260)); }"""
            rings = {}
            for theme in ("light", "dark"):
                if theme == "dark":
                    q.evaluate("() => document.documentElement.setAttribute('data-theme', 'dark')")
                for row in ("#txInks", "#colorGroup"):      # (a pen's colour picked is the pen picked: Text's drawer goes, and its row is still there to read)
                    rings[theme + " " + row] = [q.evaluate(RING, [row, h]) for h in ("#ff6c2f", "#141414")]
            n = auto[0]
            swap = lambda ink: {(ink if k == DARK else k): v for k, v in n.items()}  # noqa: E731
            check(f"{ed}: with his letters the tile is his Outline, its colours the pen's eight and a picker, Auto first and pressed; a finger's height, apart, inside the card",
                  set(n) == {PURPLE, DARK, PINK} and auto[1]["says"] == "Outline" and auto[1]["colours"] == 9 and auto[1]["auto"] == "true" and not auto[1]["marked"]
                  and set(auto[1]["picture"]) == {PURPLE, DARK} and sized["auto"] >= 44 and sized["apart"] >= 6 and sized["inside"], json.dumps({"inks": n, "tile": auto[1], "sizes": sized}))
            check(f"{ed}: orange picked, every line of his ink is orange, on the words and on the tile, and his marker and his pink are as they were; so with a colour from the picker",
                  orange[0] == swap("#ff6c2f") and orange[1]["marked"] == ["#ff6c2f"] and orange[1]["auto"] == "false" and set(orange[1]["picture"]) == {PURPLE, "#ff6c2f"}
                  and orange[2][0] > 60 and orange[2][1] == 0 and mine[0] == swap("#0a7d5b") and mine[1]["marked"] == ["its own"] and set(mine[1]["picture"]) == {PURPLE, "#0a7d5b"},
                  json.dumps({"orange": orange, "from the picker": mine}))
            check(f"{ed}: the colour picked wears its ring, black as well as orange, among his outline's and among the pen's own, light and dark",
                  all(o[1] and k[1] and "0px 0px 0px 4px" in o[0] and k[0] == o[0] for o, k in rings.values()), json.dumps(rings))
            check(f"{ed}: Print's tile is its Thickness, his colour is not its, and its line the pen's alone; back to him his colour is there, written so, kept as it was picked, and there the next time",
                  at_once == "#ff6c2f" and other[1]["says"] == "Thickness" and other[1]["auto"] == "true" and not other[1]["marked"] and set(other[0]) == {PURPLE} and kept == sorted([PURPLE, PINK, "#0a7d5b"]) and back == swap("#0a7d5b"),
                  json.dumps({"kept as picked": at_once, "Print": other, "written in": kept, "next time": back}))
            check(f"{ed}: a setting spoiled on the way is his own again, and Auto brings his own back after a colour", spoiled == n and white == swap("#ffffff") and again[0] == n and again[1]["auto"] == "true",
                  json.dumps({"spoiled": spoiled, "white": white, "Auto": again}))
            errs += q._errs
            c.close()

        if part(9, f"the words in sight, on {ed}"):
            c, q = opened(b, ed)
            BOX = """() => { const p = document.getElementById('txPlace'), r = p.getBoundingClientRect(), a = SkriblText.anchor(), D = window.SkriblDrawerDetent, dock = document.querySelector('#toolBar, .flip-tools').getBoundingClientRect();
              return { top: r.top, bottom: r.bottom, left: r.left, lid: D.stuckBottom(), tools: dock.top, at: a && [a.x, a.y], edge: document.querySelector('%s').getBoundingClientRect().top, paper: getComputedStyle(p).backgroundColor }; }""" % e["canvas"]
            text(q, "hello, Blooby!")
            place0 = q.evaluate(BOX)
            q.click(".dp-tile[data-dp=weight]")
            frames = q.evaluate("(src) => new Promise(ok => { const f = (0, eval)('(' + src + ')'), out = [], t0 = document.timeline.currentTime; const tick = () => { out.push([Math.round(document.timeline.currentTime - t0), Math.round(f().top)]); document.timeline.currentTime - t0 < 1100 ? requestAnimationFrame(tick) : ok(out); }; requestAnimationFrame(tick); })", BOX)
            seen = q.evaluate(BOX)
            mid = (seen["left"] + 60, (seen["top"] + seen["bottom"]) / 2)
            cdp = c.new_cdp_session(q)
            touch = lambda kind, at: cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": at[0], "y": at[1]}] if at else []})  # noqa: E731
            touch("touchStart", mid)
            q.wait_for_timeout(120)
            touch("touchEnd", None)
            q.wait_for_timeout(300)
            pressed = q.evaluate(BOX)
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(1100)
            home = q.evaluate(BOX)
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(1100)
            touch("touchStart", mid)
            q.wait_for_timeout(60)
            off = []                     # (how far from where the finger holds them; at the drawing's own top edge they stop, as every drag's do)
            touch("touchMove", (mid[0] + 9, mid[1] + 6))
            q.wait_for_timeout(34)
            carried = q.evaluate(BOX)
            for i in range(12):              # (the drawer steps aside and the drawing comes back under the finger)
                touch("touchMove", (mid[0] + 9, mid[1] + 6 + 3 * i))
                q.wait_for_timeout(50)
                w = q.evaluate(BOX)
                off.append(0 if abs(w["top"] - w["edge"]) < 5 else round(w["top"] - seen["top"] - (6 + 3 * i), 1))
            touch("touchEnd", None)
            q.wait_for_timeout(1200)
            let = q.evaluate(BOX)
            H = q.evaluate("() => (typeof getCanvasLogicalSize === 'function' ? getCanvasLogicalSize() : { height: CH }).height")
            still = lambda a, z: abs(a["at"][0] - z["at"][0]) < 0.5 and abs(a["at"][1] - z["at"][1]) < 0.5  # noqa: E731
            hid = place0["tools"]        # (what the words would have stood at, the page brought up and nothing done: over the header)
            check(f"{ed}: a tile open on a phone, big words stand under the header and clear of the tools, though the page came up; and they are still to be written where they were put",
                  seen["top"] >= seen["lid"] + 20 and seen["bottom"] <= seen["tools"] - 4 and still(place0, seen) and hid - seen["tools"] > 60,
                  json.dumps({"before": place0, "with the tile open": seen}))
            q.evaluate("() => SkriblText.close()")
            c2, q2 = opened(b, ed)
            text(q2, "hello, Blooby!")
            q2.click(".dp-tile[data-dp=weight]")
            q2.wait_for_timeout(1100)
            say = q2.evaluate("""() => { const a = SkriblText.anchor(), ys = SkriblText.plan().strokes.flat().map(p => p.y), sb = document.getElementById('txPlace').getBoundingClientRect(), c = document.querySelector('%s').getBoundingClientRect();
              return { due: [a.y + Math.min(...ys), a.y + Math.max(...ys)], shown: Math.round(sb.top - c.top) }; }""" % e["canvas"])
            ink = written(q2, ed)
            fell = [min(l["y"][0] for l in ink), max(l["y"][1] for l in ink)]
            errs += q2._errs
            c2.close()
            check(f"{ed}: written with the tile open, they are where they were put, not where they stood to be seen", all(abs(a - z) < 1.5 for a, z in zip(fell, say["due"])),
                  json.dumps({"due": say["due"], "written": fell, "stood, px down the drawing": say["shown"]}))
            steps = [z[1] - a[1] for a, z in zip(frames, frames[1:])]
            check(f"{ed}: a press on them there moves nothing, and with the tile closed they are back in their place; a drag begins from where they show, and they stay under the finger"
                  " while the drawing comes back under it; let go, they are in the drawing",
                  still(place0, pressed) and abs(pressed["top"] - seen["top"]) < 1.5 and still(place0, home) and abs((home["top"] - place0["top"]) - (home["tools"] - place0["tools"])) < 2
                  and abs(carried["top"] - seen["top"] - 6) < 4 and abs(carried["left"] - seen["left"] - 9) < 4 and max(map(abs, off)) < 4 and 0 < let["at"][1] < H
                  and let["top"] >= let["lid"] and let["bottom"] <= let["tools"],
                  json.dumps({"pressed": pressed, "closed": home, "a drag of 9 and 6": [round(carried["left"] - seen["left"], 1), round(carried["top"] - seen["top"], 1)], "off the finger by": off, "let go": let, "the furthest in a frame": [min(steps), max(steps)]}))
            errs += q._errs
            c.close()

        if part(10, f"not in the first open, on {ed}"):
            c = b.new_context(**PHONE)
            c.add_init_script("localStorage.setItem('skribl.text.v1', %s);" % json.dumps(json.dumps({"style": "print", "size": 0.12, "weight": None, "speed": 12})))
            q = c.new_page()
            bad_, asked = [], []
            q.on("pageerror", lambda e: bad_.append(str(e)[:200]))
            hold = {"on": True}
            q.route("**/lib/textlook.js*", lambda r: (asked.append(1), r.abort() if hold["on"] else r.continue_())[1])
            browsing.goto(q, BASE, ED[ed]["route"])
            q.wait_for_function("() => !!window.SkriblText", timeout=20000)
            q.wait_for_timeout(500)
            q.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); document.querySelector('#shapeSeg [data-shape=\"text\"]').click(); }")
            try:
                q.wait_for_function("() => !!document.querySelector('.tx-style[data-style=print] svg')", timeout=8000)
            except Exception:  # noqa: BLE001 -- Print never there is this row's red
                pass
            q.wait_for_timeout(500)
            typed(q, "hey")
            ready = q.evaluate("() => !document.getElementById('txGo').disabled")
            without = {"tile": q.evaluate("() => document.getElementById('txWeightTile').textContent"), "his name": q.evaluate("() => document.querySelector('.tx-style[data-style=blooby]').textContent.trim()"),
                       "lines": len(written(q, ed)) if ready else 0, "asked": len(asked)}
            hold["on"] = False
            q.evaluate("() => document.querySelector('#shapeSeg [data-shape=\"text\"]').click()")
            q.wait_for_timeout(500)
            if not q.evaluate("() => SkriblText.isOpen()"):
                q.touchscreen.tap(*q.evaluate("(s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height * 0.7]; }", e["canvas"]))
            try:
                q.wait_for_function("() => !!document.querySelector('.tx-style[data-style=blooby] svg')", timeout=8000)
            except Exception:  # noqa: BLE001 -- his name never drawn is this row's red
                pass
            after = {"his name drawn": q.evaluate("() => !!document.querySelector('.tx-style[data-style=blooby] svg')"), "asked": len(asked)}
            check(f"{ed}: with that file refused, Text opens, says its thickness and writes in Print, and his button says his name in plain letters; the next time it is asked for and he is there",
                  without["tile"].endswith("px") and without["his name"] == "Blooby" and without["lines"] >= 4 and without["asked"] >= 1 and after["his name drawn"] and after["asked"] > without["asked"] and not bad_,
                  json.dumps({"without it": without, "the next time": after, "errors": bad_[:2]}))
            c.close()

        if part(11, f"an outline on every style, on {ed}"):
            BLACK = "#141414"
            PL = """() => { const p = SkriblText.plan(); return p && { ms: p.ms, lines: p.strokes.map(s => { const w = s.map(q => q.size), z = s[s.length - 1];
              return { ink: s[0].color, w: Math.max(...w), lo: Math.min(...w), at: [s[0].x, s[0].y, z.x, z.y].map(v => Math.round(v * 10) / 10), t: [s[0].t, z.t] }; }) }; }"""
            CARD = """() => { const v = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(k => Math.round(k * 10) / 10); }, $ = i => document.getElementById(i), n = $('txAuto'), s = $('txRimRow');
              const d = [...document.querySelectorAll('#txInks .color-dot')].map(v), p = v($('txWeightPanel'));
              return { tile: document.querySelector('.dp-tile[data-dp=weight] .dp-k').textContent, none: [n.textContent, n.getAttribute('aria-pressed'), v(n)[3] - v(n)[1]], dots: d.length, apart: Math.min(...d.slice(1).map((r, i) => r[0] - d[i][2])),
                inside: d[0][0] >= p[0] && d[d.length - 1][2] <= p[2] && v(n)[2] <= p[2], slider: s.hidden ? null : { box: v(s), says: $('txRimOut').textContent, at: +$('txRim').value }, foot: innerHeight, over: document.documentElement.scrollWidth - innerWidth,
                held: document.documentElement.style.minHeight, finger: Math.min(...[...document.querySelectorAll('#txInks .color-dot[data-color]')].map(b => parseFloat(getComputedStyle(b, '::before').height))),
                tracks: ['txWeight', 'txRim'].map(i => Math.round($(i).getBoundingClientRect().width)) }; }"""

            def pick(q, hex_):
                q.click(f"#txInks .color-dot[data-color='{hex_}']" if hex_ else "#txAuto")

            def words(plan, bare, edge, ink, wide):
                """Each word in the outline's colour, whole, and then in the pen's along the very same way; None where it is not so."""
                a, z, i, said = plan["lines"], bare["lines"], 0, []
                if len(a) != 2 * len(z):
                    return [len(a), len(z)]
                while i < len(a):
                    n = 0
                    while i + n < len(a) and a[i + n]["ink"] == edge:
                        n += 1
                    under, over = a[i:i + n], a[i + n:i + 2 * n]
                    k = i // 2
                    good = n and all(o["ink"] == ink and u["at"] == o["at"] == b_["at"] and abs(o["w"] - b_["w"]) < 0.06 and abs(u["w"] - o["w"] - 2 * wide) < 0.06
                                     and abs(u["lo"] - o["lo"] - 2 * wide) < 0.06 for u, o, b_ in zip(under, over, z[k:k + n])) and len(over) == n
                    said.append(n if good else -1)
                    i += 2 * n or 1
                run = [t for l in a for t in l["t"][:1]]
                return said if min(said) > 0 and run == sorted(run) and 1.7 < plan["ms"] / bare["ms"] < 2.6 else said + [plan["ms"] / bare["ms"], "in time" if run == sorted(run) else "out of time"]
            c, q = opened(b, ed, prefs={"style": "print", "weight": 12, "speed": 4}, own=hand())
            text(q, "good day")
            before = q.evaluate(PL)
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(700)
            card0 = q.evaluate(CARD)
            pick(q, BLACK)
            under_way = q.evaluate("() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(document.getElementById('txRimRow').getAnimations().length))))")
            q.wait_for_timeout(1300)
            card1 = q.evaluate(CARD)
            check(f"{ed}: under Thickness is Outline color, None first and pressed, with the pen's eight and a picker, and the words are the pen's one line as ever; a colour picked,"
                  " its own thickness unfolds, on screen",
                  {l["ink"] for l in before["lines"]} == {PURPLE} and card0["tile"] == "Thickness" and card0["none"][:2] == ["None", "true"] and card0["none"][2] >= 44 and card0["dots"] == 9 and card0["slider"] is None
                  and card1["none"][1] == "false" and card1["slider"] and card1["slider"]["box"][3] <= card1["foot"] and card1["slider"]["says"] == f"{card1['slider']['at']}px" and under_way == 1 and not card1["held"],
                  json.dumps({"before": card0, "black picked": card1, "unfolding": under_way}))
            said, bares = {}, {}
            for st in ("skribl", "print", "script", "yours"):
                q.click(f".tx-style[data-style={st}]")
                q.wait_for_timeout(250)
                lined, auto_ = q.evaluate(PL), q.evaluate("() => +document.getElementById('txRim').value")
                shows = q.evaluate(SHOWS, [BLACK, PURPLE])
                pick(q, None)
                q.wait_for_timeout(500)
                bares[st] = q.evaluate(PL)
                pick(q, BLACK)
                q.wait_for_timeout(500)
                said[st] = {"lines a word": words(lined, bares[st], BLACK, PURPLE, auto_), "shown, px": shows, "its own thickness": auto_}
            check(f"{ed}: Skribl, Print, Script and your own hand: each word in the outline's colour first, wider by it on both sides all the way along, and then the pen's over the very same lines,"
                  " word after word, in about twice the time; and None is the words as they were",
                  all(len(v["lines a word"]) == 2 and min(v["lines a word"]) > 0 and min(v["shown, px"]) > 60 and v["its own thickness"] >= 2 for v in said.values()) and bares["print"] == before
                  and len({json.dumps(v) for v in bares.values()}) == 4 and any(l["w"] > 1.4 * l["lo"] for l in bares["yours"]["lines"]), json.dumps(said))
            q.click(".tx-style[data-style=print]")
            q.wait_for_timeout(250)
            q.evaluate("() => { const r = document.getElementById('txRim'); r.value = '9'; r.dispatchEvent(new Event('input', { bubbles: true })); }")
            q.wait_for_timeout(250)
            nine, tile = q.evaluate(PL), q.evaluate(TILE)["picture"]
            q.click(".tx-style[data-style=blooby]")
            q.wait_for_timeout(700)
            him, hiscard = q.evaluate(INKS), q.evaluate(CARD)
            pick(q, "#ff6c2f")
            q.wait_for_timeout(500)
            hiscard["with a colour"] = q.evaluate(CARD)["slider"]
            q.click(".tx-style[data-style=print]")
            q.wait_for_timeout(700)
            still_ = q.evaluate(PL)
            check(f"{ed}: its thickness moved to 9, it is 9 on both sides, and the tile shows both colours; Blooby is not touched by it, nor it by the colour picked for him",
                  words(nine, bares["print"], BLACK, PURPLE, 9) == said["print"]["lines a word"] and set(tile) == {BLACK, PURPLE} and set(him) == {PURPLE, DARK, PINK} and hiscard["none"][0] == "Auto"
                  and hiscard["slider"] is None and hiscard["with a colour"] is None and still_ == nine, json.dumps({"at 9": words(nine, bares["print"], BLACK, PURPLE, 9), "tile": tile, "Blooby": him, "his card": hiscard["none"], "back to Print the same": still_ == nine}))
            q.evaluate("() => { const r = document.getElementById('txSpeed'); r.value = '12'; r.dispatchEvent(new Event('input', { bubbles: true })); }")
            got = written(q, ed)
            q.click(e["undo"])
            q.wait_for_timeout(300)
            left = len(q.evaluate(LINES, e["got"]))
            q.reload(wait_until="load")
            q.wait_for_function("() => !!window.SkriblText", timeout=20000)
            q.wait_for_timeout(600)
            text(q, "good day")
            again = q.evaluate(PL)
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(900)
            q.evaluate("""() => { window.__slid = []; const s = document.scrollingElement, tick = () => { window.__slid.push([document.timeline.currentTime, s.scrollTop]); if (window.__slid.length < 120) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }""")
            pick(q, None)
            q.wait_for_timeout(1500)
            slid = q.evaluate("() => window.__slid")
            steps = [abs(z[1] - a[1]) for a, z in zip(slid, slid[1:]) if z[0] - a[0] <= 40]       # (a frame of ordinary length)
            none = [q.evaluate(PL), q.evaluate(CARD)]
            none[1]["the page went, and its longest step"] = [round(abs(slid[-1][1] - slid[0][1])), round(max(steps))]
            thin = lambda ls: [[l["ink"], l["at"]] for l in ls]  # noqa: E731
            check(f"{ed}: written, they are those lines in those two colours, and one Undo takes them; the next time the outline is there as it was; None takes it off, its slider folds away, the page gliding, and is let go",
                  [l["ink"] for l in got] == [l["ink"] for l in nine["lines"]] and left == 0 and thin(again["lines"]) == thin(nine["lines"]) and thin(none[0]["lines"]) == thin(before["lines"])
                  and none[1]["slider"] is None and none[1]["held"] == "" and none[1]["none"][1] == "true" and 10 < abs(slid[-1][1] - slid[0][1]) and max(steps) < 0.85 * abs(slid[-1][1] - slid[0][1]), json.dumps({"written": len(got), "after Undo": left, "None": none[1]}))
            errs += q._errs
            c.close()
            c, q = opened(b, ed, dev=dict(PHONE, reduced_motion="reduce"), prefs={"style": "print"})
            text(q, "hi")
            q.click(".dp-tile[data-dp=weight]")
            q.wait_for_timeout(500)
            pick(q, BLACK)
            calm = q.evaluate("() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok([document.getElementById('txRimRow').hidden, document.getElementById('txRimRow').getAnimations().length]))))")
            pick(q, None)
            calm.append(q.evaluate("() => document.getElementById('txRimRow').hidden"))
            errs += q._errs
            c.close()
            check(f"{ed}: with Reduce Motion the outline's slider is simply there, and simply gone", calm == [False, 0, True], json.dumps(calm))
            sizes = {}
            for name, dev in (("320", dict(PHONE, viewport={"width": 320, "height": 700})), ("375", dict(PHONE, viewport={"width": 375, "height": 667})), ("desk", DESK)):
                c, q = opened(b, ed, dev=dev, theme="dark" if name == "375" else "light", prefs={"style": "script", "size": 0.04 if name == "320" else 0.12, "rim": {"line": None, "edge": "#ff48b0"}})
                text(q, "hi")
                q.click(".dp-tile[data-dp=weight]")
                q.wait_for_timeout(900)
                sizes[name] = q.evaluate(CARD)
                errs += q._errs
                c.close()
            check(f"{ed}: on a 320 phone, a 375 one (dark) and a desk: the colours stand apart inside the card, each with a finger's room, None is a finger's height, the page is no wider for it, neither slider's knob lies under its buttons, and round small letters the outline is thin until it is moved",
                  all(v["apart"] >= 3 and v["finger"] >= 44 and v["inside"] and v["none"][2] >= 44 and v["over"] <= 0 and v["slider"] and min(v["tracks"]) >= 24 for v in sizes.values()) and sizes["320"]["slider"]["at"] <= 2 < sizes["desk"]["slider"]["at"], json.dumps(sizes))
            c = b.new_context(**PHONE)
            c.add_init_script("localStorage.setItem('skribl.text.v1', %s);" % json.dumps(json.dumps({"style": "print", "size": 0.12, "weight": 12, "speed": 12, "rim": {"line": 5, "edge": BLACK}})))
            q = c.new_page()
            wait_ = []
            q.route("**/lib/textlook.js*", lambda r: wait_.append(r))
            browsing.goto(q, BASE, ED[ed]["route"])
            q.wait_for_function("() => !!window.SkriblText", timeout=20000)
            q.wait_for_timeout(500)
            q.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); document.querySelector('#shapeSeg [data-shape=\"text\"]').click(); }")
            q.wait_for_function("() => !!document.querySelector('.tx-style[data-style=print] svg')", timeout=15000)
            typed(q, "good day")
            early = {l["ink"] for l in q.evaluate(PL)["lines"]}
            for r in wait_:
                r.continue_()
            try:
                q.wait_for_function("(k) => { const p = SkriblText.plan(); return !!p && p.strokes.some(s => s[0].color === k); }", arg=BLACK, timeout=6000)
            except Exception:  # noqa: BLE001 -- the outline never coming on is this row's red
                pass
            late = {l["ink"] for l in q.evaluate(PL)["lines"]}
            check(f"{ed}: where the file that draws it is late, the words show without it, and it comes on by itself as the file is in", early == {PURPLE} and late == {PURPLE, BLACK} and bool(wait_),
                  json.dumps({"before": sorted(early), "after": sorted(late)}))
            c.close()
    if not PART:
        real = [x for x in errs if "401" not in x and "403" not in x and "Failed to load resource" not in x]
        check("no page errors and no console errors on any page this suite opened", not real, "; ".join(real[:5]))
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed" + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
