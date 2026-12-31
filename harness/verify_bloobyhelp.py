#!/usr/bin/env python3
"""HOW IT WORKS, ON BLOOBY, IS BLOOBY'S.

The owner, Dec 30, of the clip of a post going up: "that's not what it looks like on blooby. There's a lot of that going on ... It seems we have two
separate platforms operating in juxtaposition." It was so. The Pad and Flip are one engine, and stand alone or on Blooby; what they said of themselves in How
it works was, on Blooby too, how Skribl posts by itself (a link to copy, a public gallery to tick, a Library), and every clip in it was filmed there. So:

  1. WHAT IT SAYS. All of it (every tip and step, every answer, the little book, the card on every button), in the Pad and in Flip, as a member has them and
     inside what a member is writing: no word of Skribl's by itself. (Skribl is the name of a lettering, and of nothing else there.)
  2. WHERE IT SAYS WHAT YOU MAKE GOES. The example's card, the answer, the book's last page, the steps and the Post button's own card: on Blooby, all of them;
     inside what you are writing, into that. And the button it says to tap is the one that is there, by the words on it: Post, or Add.
  3. AND IT IS SO. Everything the Post tip names is on the sheet that Post opens, painted; its big button pressed, the post's own page comes, and the drawing
     is drawing itself.
  4. THE CLIPS. Every one, light and dark, was filmed inside Blooby (harness/tools/make_help_clips.py, which films nothing else and writes down each it made).

A practice site of its own (harness/namesite.py). BLOOBYHELP_ONLY=<n>[,<m>] runs those parts alone.
"""
import hashlib
import json
import pathlib
import re

from namesite import BASE, DESK, ERRS, PHONE, Rows, See, juno, sync_playwright
import waits

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = Rows("BLOOBYHELP", __file__)
check = R.check
CLIPS = ROOT / "skribl" / "static" / "help" / "clips"
ANSWERS = re.findall(r"\{ id: '(\w+)'", (ROOT / "skribl/static/lib/ask.js").read_text())
EDITORS = [("the Pad", "/skribl-pad"), ("Flip", "/flip")]
WRITING = "?compose=1&bloob=1"      # (the editor a post being written opens: social/compose.py)

# Everything it says, each piece on its own: the drawer's text and its names for a screen reader, every answer, the book's pages, every button's card.
SAYS = """async (ids) => { const out = [], one = (s) => (s || '').replace(/\\s+/g, ' ').trim(), say = (at, s) => { s = one(s); if (s) out.push([at, s]); };
  const all = (at, e) => { const c = e.cloneNode(true); c.querySelectorAll('script, style').forEach((x) => x.remove());
    // (A style of writing is called Skribl, in the row that names them all: "Skribl, Print, Script".)
    c.querySelectorAll('strong').forEach((s) => { const n = s.nextElementSibling; if (s.textContent === 'Skribl' && n && n.textContent === 'Print') s.remove(); });
    say(at, c.textContent); [c, ...c.querySelectorAll('*')].forEach((x) => ['aria-label', 'title', 'alt', 'placeholder'].forEach((a) => say(at, x.getAttribute && x.getAttribute(a)))); };
  const d = document.getElementById('helpDrawer'); all('the drawer', d);
  const answers = {}; for (const id of ids) { document.getElementById('askAnswer').innerHTML = ''; const r = document.createElement('button'); r.setAttribute('data-answer', id); r.hidden = true;
    document.getElementById('helpWatch').appendChild(r); r.click(); r.remove(); const a = document.getElementById('askAnswer'); if (a.hidden || !a.querySelector('.ask-steps')) continue;
    all('the answer ' + id, a); answers[id] = { title: one(a.querySelector('.ask-answer-t').textContent), steps: [...a.querySelectorAll('.ask-steps li')].map((li) => one(li.textContent)), bold: [...a.querySelectorAll('.ask-steps b')].map((b) => one(b.textContent)) }; }
  const book = []; SkriblBook.open(); for (let i = 0; i < SkriblBook.pages; i++) { book.push(one(document.getElementById('bkTitle').textContent) + ' | ' + one(document.getElementById('bkLine').textContent)); say('the book', book[i]); document.getElementById('bkNext').click(); } SkriblBook.close();
  const cards = SkriblLearnCard.cards.filter((c) => document.querySelector(c.sel)); cards.forEach((c) => say('the card on ' + c.name, [c.name, c.tag, c.line, ...(c.do || []).flat()].join(' ')));
  const post = cards.find((c) => c.sel === '#postBtn'), tip = [...d.querySelectorAll('.help-tip')].find((t) => one(t.querySelector('.help-pill').textContent) === 'Post');
  return { said: out, answers, book, card: { name: post.name, line: post.line }, tip: { text: one(tip.textContent), bold: [...tip.querySelectorAll('strong')].map((s) => one(s.textContent)) },
    start: [...d.querySelectorAll('.learn-card')].map((c) => one(c.textContent)).find((t) => /^(3 ?)?Post/.test(t)) || '', step: [...d.querySelectorAll('.help-step')].map((s) => one(s.textContent)).find((t) => /When it looks right/.test(t)) || '' }; }"""
ALONE = re.compile(r"(?<![.\w])skribl\b|public gallery|\blibrary\b|\ba link\b[^.]{0,30}\banyone\b|copy the link", re.I)      # (what is Skribl's alone; a .skribl is a file anywhere)
# What a button says, as it is painted, and whether anything is said there at all.
WORDS = "(q) => { const e = document.querySelector(q); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : ''; }"
DRAW = """() => { const p = document.getElementById('pad') || document.getElementById('canvas') || document.querySelector('canvas'); const r = p.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"""


def editor(b, route, **kw):
    s = See(b, juno, **kw)
    s.pg.goto(BASE + route)
    s.pg.wait_for_function(waits.EDITOR_UP)
    return s


def reading(b, route, **kw):
    s = editor(b, route, **kw)
    waits.help_in(s.pg)
    s.pg.evaluate("() => openHelpDrawer()")
    s.pg.wait_for_timeout(500)
    got = s.pg.evaluate(SAYS, ANSWERS)
    s.pg.evaluate("() => { document.getElementById('postBtn').disabled = false; }")      # (as once there is something to post: until then it isn't there, verify_start)
    s.pg.wait_for_timeout(60)
    got["button"] = s.pg.evaluate(WORDS, "#postBtn .btn-label")
    s.close()
    return got


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()
    READ = {}

    def read(name, route, writing):
        if (name, writing) not in READ:
            READ[name, writing] = reading(b, route + (WRITING if writing else ""), **PHONE)
        return READ[name, writing]

    @R.part(1)
    def what_it_says():
        for name, route in EDITORS:
            for writing in (False, True):
                g = read(name, route, writing)
                hits = [f"{at}: …{t[max(0, m.start() - 50):m.end() + 30]}…" for at, t in g["said"] for m in ALONE.finditer(t)]
                check(f"{name}{', inside what you are writing' if writing else ''}: nothing How it works says is Skribl's by itself, in all its tips, its {len(g['answers'])} answers, the little book and the buttons' cards",
                      not hits and len(g["said"]) > 80 and len(g["answers"]) >= 9 and len(g["book"]) >= 5, " // ".join(hits[:5]) or f"read {len(g['said'])} pieces, {len(g['book'])} pages")

    @R.part(2)
    def where_it_goes():
        for name, route in EDITORS:
            g = read(name, route, False)
            five = {"the example's card": g["start"], "the answer": g["answers"]["post"]["title"], "the book's last page": g["book"][-1], "the button's card": g["card"]["line"]}
            check(f"{name}: every place that teaches posting says it goes on Blooby: the example's card, the answer, the little book's last page and the button's own card",
                  all("on Blooby" in t for t in five.values()), json.dumps(five))
            w = read(name, route, True)
            check("...and inside what you are writing, the answer, the book and the button's card say it goes into that; and nobody is told their drawing is posted",
                  all("what you’re writing" in t for t in (w["answers"]["post"]["title"], w["book"][-1], w["card"]["line"], w["step"], w["tip"]["text"])) and "Nobody sees it until you post" in w["tip"]["text"] and w["tip"]["bold"][0] == "Add" and "Post as art" not in w["tip"]["bold"],
                  json.dumps([w["answers"]["post"]["title"], w["book"][-1], w["card"]["line"], w["step"][-120:], w["tip"]["text"][:160]]))
            seen = []
            for kind, wide in (("a phone", PHONE), ("a desk", DESK)):
                for writing in (False, True):
                    x = read(name, route, writing) if wide is PHONE else reading(b, route + (WRITING if writing else ""), **DESK)
                    seen.append([kind, "writing" if writing else "alone", x["button"], x["answers"]["post"]["bold"][0], x["card"]["name"]])
            # (On its own its long name is "Post to Blooby": the first word is what everybody calls it.)
            check("...and the button it says to tap is the one that is there, by the words on it, on a phone and on a desk: Post, and inside what you are writing, Add",
                  all((said == btn == card if how == "writing" else btn.split()[0] == said == card == "Post") and btn.split()[0] == ("Add" if how == "writing" else "Post") for _k, how, btn, said, card in seen), json.dumps(seen))

    @R.part(3)
    def and_it_is_so():
        for name, route in EDITORS:
            g = read(name, route, False)
            s = editor(b, route, **PHONE)
            x, y, w, h = s.pg.evaluate(DRAW)
            s.pg.mouse.move(x + w * .3, y + h * .3)
            s.pg.mouse.down()
            for i in range(12):
                s.pg.mouse.move(x + w * (.3 + .03 * i), y + h * (.3 + .02 * (i % 5)))
            s.pg.mouse.up()
            s.pg.evaluate("() => { if (typeof recording !== 'undefined' && recording) endRecordingTake(); }")
            s.pg.wait_for_function("() => !document.getElementById('postBtn').disabled && !document.getElementById('postBtn').hidden")
            s.pg.locator("#postBtn").tap()
            s.pg.wait_for_function("() => { const o = document.getElementById('postOverlay'); return !o.hidden && o.getAnimations({ subtree: true }).every((a) => a.playState !== 'running'); }")
            s.pg.wait_for_timeout(300)
            there = s.pg.evaluate("""() => [...document.querySelectorAll('#postSheet button')].filter((e) => { const r = e.getBoundingClientRect(), at = r.width && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return at && (e === at || e.contains(at)); })
              .map((e) => e.innerText.replace(/\\s+/g, ' ').trim()).filter(Boolean)""")
            named = [t for t in g["tip"]["bold"] if t != "Post"]
            gone = [t for t in named if not any(p == t or p.startswith(t + " ") for p in there)]
            check(f"{name}: all that the Post tip names is on the sheet Post opens, painted ({', '.join(named)})", len(named) >= 5 and not gone, f"not there: {gone}; there: {there}")
            line = s.pg.evaluate(WORDS, "#postSub")
            s.pg.locator("#postSubmitBtn").tap()
            s.pg.wait_for_url("**/p/**", timeout=20000)
            s.pg.wait_for_function("() => { const p = document.querySelector('.post-page [data-skribl-inline]'); return p && p._skriblInline && p._skriblInline.state().elapsedMs > 0; }", timeout=20000)
            check("...it goes where the tip says, on Home and in the Gallery; and pressed, its own page comes, with the drawing at it by itself",
                  "Home" in line and "Gallery" in line and "on Home and in the Gallery" in g["tip"]["text"], line)
            s.close()

    b.close()

    @R.part(4)
    def the_clips():
        kept = json.loads((CLIPS / "filmed.json").read_text()) if (CLIPS / "filmed.json").exists() else {}
        films = sorted(p.stem for p in CLIPS.glob("*.mp4"))
        wrong = [f for f in films if kept.get(f) != ["Blooby", hashlib.sha256((CLIPS / f"{f}.mp4").read_bytes()).hexdigest()[:16]]]
        check(f"every clip was filmed inside Blooby, and is the one that was: all {len(films)}, light and dark", len(films) >= 70 and not wrong and sorted(kept) == films
              and {f.rsplit('-', 1)[0] + '-dark' for f in films} == {f for f in films if f.endswith('-dark')} and len(films) % 2 == 0, f"not: {wrong[:12]}; written down and not there: {sorted(set(kept) - set(films))[:6]}")
        cards = set(re.findall(r"clip(?:=|: )'([\w-]+)'", " ".join((ROOT / p).read_text() for p in ("skribl/templates/skribl/_skribl_help.html", "skribl/static/lib/ask.js", "skribl/static/lib/book.js", "skribl/static/lib/learncard.js"))))
        check("...and every clip How it works plays is one of them", len(cards) >= 30 and not [c for c in cards if c + "-dark" not in kept or c + "-light" not in kept], str(sorted(c for c in cards if c + "-dark" not in kept)))

R.end(5)
