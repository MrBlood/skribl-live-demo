"""DRAWING BACK ON A BLOOB (FUTURE.md 6az, the fifth piece; the owner, Dec 31: "Yes", to "Should somebody be able to draw back on a Bloob, with its words faint under their pen?";
and Jan 1, to its film: "Yes").

   1. THE WORDS AS LINES (skribl/bloobink.py): point for point what the page writes; on the paper what its card shows, a long one gone at the same place; bounded, whatever a record says.
   2. WHAT LIES UNDER THE PEN: the side they are looking at; of a Bloob alone its words; never words just for their maker; by what way they come is nothing to it.
   3. THE ANSWER: her words first, as long as they take to read, and then what was drawn; it keeps them; it is posted though she has written more since; drawn back on, it is a drawing.
   4. WORDS NO PEN CAN WRITE: their own picture, whole; on a drawing's back, what of them a pen wrote.
   5. SOMEBODY DOES IT, on a phone: the pen on Home, the words faint, a line, Done, Post; it plays both and rests on both.
   6. WHICHEVER SIDE IS UP, on a card, a page and in BloobToob, and posted on that one; and each side's unfinished answer waits by itself.
   7. NOTHING STAYS ON THE WORDS: the pill folds by itself where it lies on one, and its button stands where there is none.
   8. WHAT IT SAYS: a Bloob is called one, wherever a drawing was; and nobody is told a time for words.
   9. THE GALLERY SAYS HOW MANY LINES.
  10. WHO CAN: as their maker says, asked where a Bloob is posted.
  11. WHEN ITS WORDS ARE WRITTEN: Watch again and Draw back, in the foot of their own paper, and never on a word; one of them beside a name.
  12. no page error, and nothing the page's own policy refused.

A site of its own (harness/namesite.py). BLOOBBACK_ONLY=<n>[,<m>] runs those parts; BLOOBBACK_ENGINE=webkit asks another engine.
"""
import json
import math
import re
import time
import tracemalloc

import browsing
from namesite import (app, Asks, BASE, cookie, db, DESK, drawing, ERRS, Follow, Image, juno, line, NIGHT, OWN, owner, PAPER, Pen, person, PHONE, photo, Post, post, Rows, sa, See, still, sync_playwright, TALL, VIOLET, WIDE)  # noqa: F401
import io
import skribl.bloobink as ink
import skribl.bloobs as bloobs
from skribl import bloob_drawing, describe_posts, read_payload
from skribl.validation import _validate_payload_complexity

R = Rows("BLOOBBACK", __file__)
part, check = R.part, R.check
kit = person("kit", "Kit Vale")
POEM = "The hill remembers\neveryone who sat on it\nand watched the moon."
LONG = "\n".join(f"Line {i} of a long one" for i in range(1, 27))
MINE = [line(VIOLET, (.04, .93), (.5, .86), (.96, .93))]
NONE = dict(lines=[])


def sid_of(pid):
    return OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]


def under(pid, side=None, who=owner):
    """What the site lays under somebody's pen: how it answers, and with what."""
    r = Asks(who).c.get(f"/p/{pid}/drawback" + (f"?side={side}" if side else ""), base_url=BASE)
    return r.status_code, r.get_json()


def pen_on(pid, who=owner):
    """Whether a post's own page has the pen on it. (Asked for as what is pressed: a page's tips name its class.)"""
    return f'data-drawback="{pid}"' in Asks(who).page("/p/" + pid)


def strokes(p):
    return p["frames"][0]["strokes"]


def answer(pid, size=WIDE, side=None, who=owner, lines=MINE, **more):
    """Somebody's drawing posted as an answer, and what the site said."""
    p = {**drawing(lines=lines, size=size), **more}
    return Asks(who).ask("/posts", {"words": "", "draw_back": pid, **({"draw_back_side": side} if side else {}), "payload": p})


def kept(pid, who=owner):
    with app.app_context():
        return read_payload(sid_of(pid), viewer_id=who[1])


def row(pid):
    with app.app_context():
        p = db.session.execute(sa.select(Post).where(Post.public_id == pid)).scalar_one()
        return {"hands": json.loads(p.hands_json or "null"), "two": bool(p.two_hands), "on": p.drawn_on_id, "back": bool(p.is_drawback)}


def lasts(pts):
    """How long some points take, by the replay's own rule."""
    return sum(max(0, b["t"] - a["t"]) for a, b in zip(pts, pts[1:]))


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()
    pen = Pen(b)
    W = {}

    def words(n, text=POEM, look=None, size=WIDE, ground=PAPER):
        if n not in W:
            W[n] = pen.write(text, {"style": "skribl", "size": .07, **(look or {})}, size=size, ground=ground)
        return W[n]

    HILL = words("hill")
    MADE = {}

    def made(n, who=juno):
        """A post of somebody's with words, once: alone, front (before a drawing), back (on its back), me (on its back, just for them), evening, long, emoji, russian."""
        if n not in MADE:
            w = {"long": lambda: words("long", LONG, {"size": .08}), "emoji": lambda: words("emoji", "Happy new year \U0001f389\nfrom the hill"),
                 "russian": lambda: words("russian", "\u0421 \u043d\u043e\u0432\u044b\u043c \u0433\u043e\u0434\u043e\u043c")}.get(n, lambda: HILL)()
            if n == "me":
                a = Asks(who).post("/posts", {"words": "Mine", "payload": {**drawing(), "bloob": {**w, "for": "me"}}})
                MADE[n] = a["post"]
            else:
                MADE[n] = post("The " + n, {**w, **({"front": "bloob"} if n in ("front", "evening", "emoji") else {}), **({"comes": "evening"} if n == "evening" else {})}, who=who, **(NONE if n in ("alone", "long") else {}))[0]
        return MADE[n]

    PAINT = """async ([as, far, mine, ground]) => { if (!window.SkriblBloobWatch) await new Promise((ok) => { const s = document.createElement('script'); s.src = '/static/skribl/lib/bloobwatch.js'; s.onload = ok; document.head.appendChild(s); });
      const W = SkriblBloobWatch, F = W.front(as), L = W.lay(F, far), P = as.page, w = 640, of = (draw) => { const c = document.createElement('canvas'); c.width = w; c.height = Math.round(w * P[1] / P[0]); const x = c.getContext('2d'); x.fillStyle = ground; x.fillRect(0, 0, c.width, c.height); draw(x, c); return x.getImageData(0, 0, c.width, c.height).data; };
      const one = of((x) => x.drawImage(W.picture(P, w, (g) => { W.paint(g, L, 0, Infinity); return L.lines[L.lines.length - 1].y + .77 * L.cap; }), 0, 0));
      const two = of((x) => { x.scale(w / P[0], w / P[0]); x.lineCap = x.lineJoin = 'round'; let q = null; mine.forEach((p) => { if (!p.start && q) { x.strokeStyle = p.color; x.lineWidth = p.size; x.beginPath(); x.moveTo(q.x, q.y); x.lineTo(p.x + .01, p.y); x.stroke(); } q = p; }); });
      let off = 0, inked = 0; for (let i = 0; i < one.length; i += 4) { const a = (one[i] + one[i + 1] + one[i + 2]) / 3, b = (two[i] + two[i + 1] + two[i + 2]) / 3; if (a < 200) inked++; if (Math.abs(a - b) > 70) off++; }
      return { strokes: L.strokes.map((s) => [s.color, s.pts.map((p) => [p.x, p.y, p.t, p.size])]), off, inked }; }"""

    @part(1)
    def _():
        looks = {"skribl": {}, "blooby": {"style": "blooby"}, "script": {"style": "script", "align": "center"}, "print": {"style": "print", "weight": 9, "align": "right", "ink": "#c2187a"},
                 "outlined": {"weight": 8, "rim": {"line": 2, "edge": "#7c5cff"}}, "tall": {"size": .05}, "long": {"size": .08}, "small": {"size": .03, "weight": 2}}
        said, bad = {}, {}
        for n, look in {**looks, "held still": None}.items():
            w = words("long" if n == "long" else "ink-" + n, LONG if n == "long" else POEM, look, size=TALL if n in ("tall", "small") else WIDE) if look is not None else HILL
            way = json.loads(json.dumps(w["as"]))
            if look is None:      # (a pen that rested three hundred points long in the middle of its first letter)
                way["letters"][0][0][9:9] = [0, 0, 8, 0] * 300
            f = ink.ink_of(way, PAPER)
            page = pen.pg.evaluate(PAINT, [way, ink.FAR, f["strokes"], PAPER])
            mine, foot = ink._lay(way)
            worst = max([0.0] + [max(abs(p - q) for p, q in zip(a, c)) for (_, s), (_, t) in zip(mine, page["strokes"]) for a, c in zip(s, t)])
            like = all(c == d and len(s) == len(t) for (c, s), (d, t) in zip(mine, page["strokes"])) and (len(mine) == len(page["strokes"]) or foot > way["page"][1])
            said[n] = [len(mine), worst, page["off"], page["inked"]]
            if not (like and worst < 1e-6 and mine):
                bad[n] = said[n]
        check("a Bloob's words written out on the server are the page's own, stroke for stroke and point for point, in every style, with an outline, on a tall paper and a wide one", not bad, json.dumps(bad or said))
        far = {n: v[2] / max(1, v[3]) for n, v in said.items()}
        check("...and painted they are what a card shows, a long one gone at its foot where the card's is (to one dot in fifty of its ink)", all(v <= .02 for v in far.values()) and said["long"][3] > 4000, json.dumps({n: round(v, 4) for n, v in far.items()}))
        f, way = ink.ink_of(W["long"]["as"], PAPER), W["long"]["as"]
        ys, paper = [p["y"] for p in f["strokes"]], way["page"][1]
        p = {"version": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": round(way["page"][0]), "cssHeight": round(paper)}, "frames": [f]}
        times = [q["t"] for q in f["strokes"]]
        check("...none of it is under the paper's foot, every line of it begins one, its parts add up, its times go on, and it is a drawing Skribl takes",
              max(ys) < paper - .15 * way["page"][0] and sum(bool(q.get("start")) for q in f["strokes"]) == len(f["strokeGroups"]) and sum(f["strokeGroups"]) == len(f["strokes"])
              and all(a <= c for a, c in zip(times, times[1:]) if c) and not _validate_payload_complexity(p) and len({q["color"] for q in f["strokes"]}) > 8, json.dumps([max(ys), paper, len(f["strokeGroups"]), _validate_payload_complexity(p)]))
        # Records somebody made by hand, a few hundred KB each: every one of them would come to millions of points, or to millions of questions about a few.
        def by_hand(letter, put, cap=300, lines=1):
            return {"page": [816, 612], "cap": cap, "pace": 1, "pens": [["#1f1b2e", 4, 0]], "letters": [letter], "lines": [{"at": [0, 1], "x": 0, "y": 400, "put": [0, 0, 0] * put}] * lines}
        ways = {"a long letter, many times": by_hand([[0] + [0, 0, 0, 100] + [900, 900, 5, 0, -900, -900, 5, 0] * 2000], 5000), "one line a million long": by_hand([[0, 0, 0, 0, 100] + [10 ** 8, 0, 5, 0, -10 ** 8, 0, 5, 0] * 500], 1, cap=10),
                "a letter of two hundred lines, many times": by_hand([[0, 0, 0, 0, 100]] * 200, 5000, lines=26), "a pen held still": by_hand([[0] + [0, 0, 1, 0] * 9999] * 10, 1)}
        hard = {}
        for name, way in ways.items():
            t0 = time.perf_counter()
            n, took = sum(len(pts) for _, pts in ink._lay(way)[0]), time.perf_counter() - t0
            tracemalloc.start()
            ink._lay(way)
            hard[name] = [n, round(took, 2), round(tracemalloc.get_traced_memory()[1] / 1e6)]      # (...and how many MB it held at once)
            tracemalloc.stop()
        check("...and records made by hand to come to millions of points are cut short at what half a post may hold, in a moment and in no great room", all(n <= ink.MOST and took < 3 and room < 60 for n, took, room in hard.values()), json.dumps(hard))
        letters = len("".join(POEM.split()))
        r = [ink.reads(HILL["as"], POEM), ink.reads(W["long"]["as"], LONG)]
        check("how long they take to read is so much a letter, of those on the paper alone", r[0] == ink.READ * letters and 0 < r[1] < ink.READ * len("".join(LONG.split())), json.dumps([r, letters]))

    @part(2)
    def _():
        plain, _ = post("No words")
        want = {("alone", None): "bloob", ("alone", "skribl"): "bloob", ("front", None): "bloob", ("front", "bloob"): "bloob", ("front", "skribl"): "skribl", ("back", None): "skribl", ("back", "skribl"): "skribl", ("back", "bloob"): "bloob",
                ("me", "bloob"): "skribl", ("me", None): "skribl", ("plain", None): "skribl", ("plain", "bloob"): "skribl", ("back", "sideways"): "skribl"}
        got, n = {}, {}
        for (k, side) in want:
            code, j = under(plain if k == "plain" else made(k), side)
            got[(k, side)] = j.get("side") if code == 200 else code
            n[(k, side)] = len(strokes(j["payload"])) if code == 200 else None
        check("what lies under the pen is the side they were looking at; nothing said, the one in front; of a Bloob alone its words, whatever was said; and where there are no words, the drawing",
              got == want, json.dumps({f"{k[0]} {k[1]}": [got[k], want[k]] for k in want if got[k] != want[k]}))
        house = len(strokes(drawing()))
        check("...the words are every letter a line of the pen's, and the drawing the drawing", n[("front", None)] == n[("alone", None)] == n[("back", "bloob")] > 800 and all(n[k] == house for k, v in want.items() if v == "skribl"), json.dumps([n[("front", None)], n[("alone", None)], n[("back", None)], house]))
        _, mine = under(made("me"), "bloob", who=juno)
        raw = json.dumps([under(made("me"), "bloob")[1], mine])
        check("words just for their maker are under nobody's pen: whoever asks for them, and their maker too, is given the drawing they are on", mine["side"] == "skribl" and len(strokes(mine["payload"])) == house and "watched the moon" not in raw and "reads" not in raw, json.dumps([mine["side"], len(strokes(mine["payload"]))]))
        with app.app_context():
            seam = [bloob_drawing(sid_of(made(k)), viewer_id=who[1]) is not None for k, who in (("alone", owner), ("me", owner), ("me", juno))] + [bloob_drawing("nobody"), bloob_drawing(sid_of(plain), viewer_id=owner[1])]
        check("...and Skribl hands a host none of them, nor of one with no words, nor of no post at all", seam == [True, False, False, None, None], json.dumps(seam))
        ground, song = "#ffe9c9", {"data": "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAESsAABErAAABAAgAZGF0YQAAAAA=", "name": "a.wav", "trimStart": 0, "trimEnd": 1}
        pid, _ = post("On a colour", {**HILL, "front": "bloob", "comes": "evening"}, ground=ground, photo=photo(), more=None)
        _, j = under(pid)
        f = j["payload"]["frames"][0]
        _, day = under(made("front"))
        check("they are on their own paper, its size and its colour, with nothing of what is on the other side; and words that come in the evening are the same words",
              j["payload"]["canvasSize"] == {"cssWidth": 816, "cssHeight": 612} and f["background"]["color"] == ground and not f["photo"] and [q["x"] for q in f["strokes"]] == [q["x"] for q in strokes(day["payload"])] and {q["color"] for q in f["strokes"]} == {HILL["as"]["pens"][0][0]},
              json.dumps([j["payload"]["canvasSize"], f["background"], bool(f["photo"]), sorted({q["color"] for q in f["strokes"]})[:4]]))
        tuned = drawing()
        tuned["frames"][0]["music"] = song
        a = Asks(juno).post("/posts", {"words": "With a song", "payload": {**tuned, "bloob": {**HILL, "for": "all", "front": "bloob"}}})
        _, j = under(a["post"])
        check("...and its maker's song is with them, as it is with a drawing", bool((j["payload"]["frames"][0]["music"] or {}).get("data")), json.dumps(j["payload"]["frames"][0]["music"])[:200])
        out = Asks().c.get(f"/p/{made('alone')}/drawback", base_url=BASE).status_code
        Asks(juno).post(f"/p/{made('alone')}/drawback-by", {"by": "nobody"})
        shut = [under(made("alone"))[0], under(made("alone"), who=juno)[0], answer(made("alone")).status_code]
        pens = [pen_on(made("alone"))]
        Asks(juno).post(f"/p/{made('alone')}/drawback-by", {"by": "everyone"})
        pens.append(pen_on(made("alone")))
        check("signed out nobody is given them; and where their maker says nobody, nobody is, no pen stands there, and only their maker still can", [out, *shut] == [401, 403, 200, 403] and pens == [False, True], json.dumps([out, shut, pens]))

    @part(3)
    def _():
        r = answer(made("alone"))
        j = r.get_json()
        k, w = kept(j["post"]), under(made("alone"))[1]["payload"]
        pts, hers = strokes(k), strokes(w)
        n = len(hers)
        same = [(q["x"], q["y"], q["color"], q["size"]) for q in pts[:n]] == [(q["x"], q["y"], q["color"], q["size"]) for q in hers]
        check("an answer is her words, every line of them, and then what was drawn, on her paper", r.status_code == 200 and same and len(pts) == n + len(strokes(drawing(lines=MINE))) and pts[n]["start"] and pts[n]["color"] == VIOLET and k["canvasSize"]["cssWidth"] == 816, json.dumps([r.status_code, same, len(pts), n]))
        said = {m: [round(lasts(strokes(kept(answer(made(m)).get_json()["post"]))[:len(strokes(under(made(m))[1]["payload"]))])), under(made(m))[1]["payload"]["reads"]] for m in ("alone", "long")}
        few = words("few", "Hi.")
        short, _ = post("Hi", few, **NONE)
        quick = round(lasts(strokes(kept(answer(short).get_json()["post"]))[:len(strokes(under(short)[1]["payload"]))]))
        own = round(lasts(strokes(under(short)[1]["payload"])))
        check("...her words are written in the time they take to read, three seconds at least and eight at most, and never slower than she wrote them",
              all(abs(t - min(8000, max(3000, reads))) < 60 for t, reads in said.values()) and abs(quick - min(3000, own)) < 60, json.dumps([said, quick, own]))
        a = row(j["post"])
        check("...and whose hands: hers says no time, for a post keeps none of when its words were written, and the other's is their drawing's", a["hands"][0] == [juno[0], 0] and a["hands"][1][0] == owner[0] and a["hands"][1][1] >= 1000 and a["back"], json.dumps(a["hands"]))
        from types import SimpleNamespace
        from social.drawback import hands, on_words
        dot = {"frames": [{"strokes": [{"x": 1, "y": 1, "t": 0, "start": True}], "strokeGroups": [1]}]}
        least = {"a dot": dot, "a photo and no line": {"frames": [{"strokes": [], "photo": {"data": "x"}}]}, "a line with no times": {"frames": [{"strokes": [{"x": 1, "y": 1}, {"x": 9, "y": 9}]}]}}
        called = {k: on_words(SimpleNamespace(hands_json=json.dumps(hands(v, dot, None, 1, 2)))) for k, v in least.items()}
        called.update({"her words": on_words(SimpleNamespace(hands_json=json.dumps(a["hands"]))), "somebody gone": on_words(SimpleNamespace(hands_json="[[null, 0], [null, 1000]]")), "before they were kept": on_words(SimpleNamespace(hands_json=None))})
        check("...which is how one is known to be on words, and nothing drawn is ever taken for them, not a dot", called == {**{k: False for k in least}, "her words": True, "somebody gone": True, "before they were kept": False}, json.dumps(called))
        was = app.config.get("SKRIBL_SOCIAL_TWO_HANDS")
        app.config["SKRIBL_SOCIAL_TWO_HANDS"] = "1"
        try:
            j2, j3 = answer(made("alone")).get_json(), answer(made("back")).get_json()
        finally:
            app.config["SKRIBL_SOCIAL_TWO_HANDS"] = was
        check("with Two hands on, one drawn on words is kept whole all the same, and one on a drawing as two", not row(j2["post"])["two"] and len(strokes(kept(j2["post"]))) == len(pts) and row(j3["post"])["two"], json.dumps([row(j2["post"])["two"], row(j3["post"])["two"]]))
        sides = [len(strokes(kept(answer(made("back"), side=s).get_json()["post"]))) for s in ("skribl", "bloob", None)]
        check("one post, both sides: what was drawn goes with the side it was drawn on", sides[0] == sides[2] == len(strokes(drawing())) + len(strokes(drawing(lines=MINE))) and sides[1] == len(pts), json.dumps(sides))

        # She writes more while somebody draws on it: her paper is taller, and what they drew is theirs to post.
        few3, more5 = words("three", POEM, size=(816, 520)), words("five", POEM + "\nAnd then it slept,\nits grass still warm", size=(816, 760))
        pid, _ = post("Growing", few3, size=(816, 520), **NONE)
        before = strokes(under(pid)[1]["payload"])
        e = Asks(juno).post(f"/p/{pid}/edit", {"payload": {**drawing(lines=[], size=(816, 760)), "bloob": {**more5, "for": "all"}}})
        r = answer(pid, size=(816, 520), side="bloob")
        g = kept(r.get_json()["post"]) if r.status_code == 200 else None
        first = strokes(g)[:200] if g else []
        check("her Bloob grown by two lines since it was begun, an answer is posted all the same, on the paper it was drawn on, with her words as they are now and what it has no room for gone at its foot",
              e.get("ok") and r.status_code == 200 and g["canvasSize"]["cssHeight"] == 520 and len(first) == 200 and max(q["y"] for q in strokes(g)[:-len(strokes(drawing(lines=MINE)))]) < 520 and len(before) > 800,
              json.dumps([e, r.status_code, r.get_json(), g and g["canvasSize"]])[:400])
        wrong = [answer(pid, size=s).get_json().get("error") for s in ((612, 612), (816, 5000))]
        check("...but never on a paper that was not theirs: another width, or taller than one can be", wrong == ["drawback_shape", "drawback_shape"], json.dumps(wrong))
        Asks(juno).post(f"/p/{pid}/edit", {"payload": {**drawing(), "bloob": None}})
        gone = answer(pid, size=(816, 520), side="bloob")
        check("...and where she has taken her words back there is nothing to answer, and nothing is posted", gone.status_code == 404 and gone.get_json()["error"] == "drawback_gone", json.dumps([gone.status_code, gone.get_json()]))

        pid, _ = post("To go", HILL, **NONE)
        keeps = answer(pid).get_json()["post"]
        d = Asks(juno).ask(f"/p/{pid}/delete", {}).status_code
        left = kept(keeps)
        check("she lets go of her Bloob: the answer keeps the words it answered, as it keeps a drawing's lines", d in (200, 302, 303) and len(strokes(left)) == len(pts) and under(pid)[0] == 404, json.dumps([d, len(strokes(left)), under(pid)[0]]))
        code, jam = under(j["post"], who=kit)
        r = answer(j["post"], who=kit)
        h = row(r.get_json()["post"])["hands"]
        check("drawn back on in its turn it is a drawing like any other, her words in it, and all three are its hands", code == 200 and jam["side"] == "skribl" and len(strokes(jam["payload"])) == len(pts) and [x[0] for x in h] == [juno[0], owner[0], kit[0]] and h[0][1] == 0, json.dumps([code, jam.get("side"), h]))

    @part(4)
    def _():
        _, j = under(made("emoji"))
        f = j["payload"]["frames"][0]
        seen = still([], WIDE, PAPER, None)["thumbnailLarge"][:30]
        check("words with a letter no lettering has, in front, are under the pen as their own picture, all of them, and none is laid twice", j["side"] == "bloob" and not f["strokes"] and (f["photo"] or {}).get("data", "").startswith("data:image/") and f["photo"]["fit"] == "stretch" and j["payload"]["reads"] > 0, json.dumps([len(f["strokes"]), (f["photo"] or {}).get("data", "")[:30], seen[:20]]))
        r = answer(made("emoji"))
        g = kept(r.get_json()["post"])["frames"][0] if r.status_code == 200 else {}
        with app.app_context():
            d = describe_posts([sid_of(r.get_json()["post"])], viewer_id=owner[1]) if r.status_code == 200 else {}
        check("...and the answer has that picture under what was drawn", r.status_code == 200 and bool((g.get("photo") or {}).get("data")) and len(g["strokes"]) == len(strokes(drawing(lines=MINE))) and list(d.values())[0]["on_photo"], json.dumps([r.status_code, bool((g.get("photo") or {}).get("data"))]))
        russian = words("russian", "\u0421 \u043d\u043e\u0432\u044b\u043c \u0433\u043e\u0434\u043e\u043c")
        back, _ = post("Behind", words("emoji"))
        none, _ = post("Behind in Russian", russian)
        front, _ = post("Before, in Russian", {**russian, "front": "bloob"})
        a, c, d = under(back, "bloob"), under(none, "bloob"), under(front)
        check("on a drawing's back, where they have no picture, what a pen wrote of them is there; and where it wrote none of them, the drawing is, and not an empty paper", a[0] == 200 and a[1]["side"] == "bloob" and len(strokes(a[1]["payload"])) > 200 and c[0] == 200 and c[1]["side"] == "skribl" and len(strokes(c[1]["payload"])) == len(strokes(drawing())) and d[1]["side"] == "bloob" and bool(d[1]["payload"]["frames"][0]["photo"]), json.dumps([a[0], a[1].get("side"), c[0], c[1].get("side"), d[1].get("side")]))
        alone, sid = post("Alone, in Russian", russian, **NONE)
        keep = ink.sharp_for
        try:
            ink.sharp_for = lambda public_id: (None, None)      # (none of them was made, or it is not there)
            e, f = under(alone), under(front)
        finally:
            ink.sharp_for = keep
        check("...and with no picture of them either, in front of a drawing it is the drawing again, and a Bloob alone can't be drawn back on yet, and says so", e[0] == 400 and e[1].get("error") == "drawback_unsupported" and f[0] == 200 and f[1]["side"] == "skribl", json.dumps([e, f[0], f[1].get("side")])[:300])

    UP = "() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip) && window.SkriblDrawBack && SkriblDrawBack.state())"

    class At(See):
        def press(self, where=None):
            """The pen under a post pressed, and the editor up with somebody's on it."""
            with self.pg.expect_response(lambda r: "/drawback" in r.url) as got:
                self.pg.evaluate("(q) => [...document.querySelectorAll(q + ' [data-drawback]')].find((e) => e.getClientRects().length).click()", where or self.q)
            self.said = got.value.json()
            return self.editor()

        def editor(self):
            on = "(window.SkriblDrawBack && SkriblDrawBack.state() && document.fonts.status === 'loaded')"
            self.pg.wait_for_function("(s) => [...document.querySelectorAll(s)].some((f) => { const window = f.contentWindow, SkriblDrawBack = window && window.SkriblDrawBack, document = window && window.document; return !!" + on + "; })", arg="#composePad iframe")
            self.fr = None
            while not self.fr:      # (the other editor's frame may be on its way somewhere as it is asked)
                for f in self.pg.frames[1:]:
                    try:
                        self.fr = f if f.evaluate("() => !!" + on) else self.fr
                    except Exception:  # noqa: BLE001 -- that one; it is asked again
                        pass
            self.pg.wait_for_timeout(500)
            return self

        def draw(self, y=.9):
            r = self.fr.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(), f = frameElement.getBoundingClientRect(); return [r.left + f.left, r.top + f.top, r.width, r.height]; }")
            self.pg.mouse.move(r[0] + .06 * r[2], r[1] + y * r[3])
            self.pg.mouse.down()
            for i in range(1, 25):
                self.pg.mouse.move(r[0] + (.06 + .88 * i / 24) * r[2], r[1] + (y - .05 * math.sin(i / 24 * math.pi)) * r[3], steps=2)
                self.pg.wait_for_timeout(8)
            self.pg.mouse.up()
            self.fr.wait_for_function("() => strokes.length > 4")
            return self

        def done(self):
            self.fr.evaluate("() => { const d = document.getElementById('recordBtn'); if (document.body.classList.contains('recording')) d.click(); }")
            self.pg.wait_for_timeout(400)
            if not self.pg.evaluate("() => { const d = document.getElementById('composeDraft'); return !!d && d.getClientRects().length > 0 && !!d._skriblInline; }"):
                self.fr.evaluate("() => document.getElementById('postBtn').click()")
            self.pg.wait_for_function("() => { const d = document.getElementById('composeDraft'); return !!d && d.getClientRects().length > 0 && !!d._skriblInline; }")
            return self

        def posts(self, on):
            """Post, and the address of what that made; `on`, what it answers."""
            self.pg.evaluate("() => document.querySelector('[data-compose-post]').click()")
            self.pg.wait_for_url(lambda u: "/p/" in u and on not in u)
            return self.pg.url.split("/p/")[1].split("?")[0].split("#")[0]

        def off(self):
            """Put away: the editor's own close, then the sheet's."""
            self.fr.evaluate("() => document.getElementById('composeCloseBtn').click()")
            self.pg.wait_for_timeout(500)
            self.pg.evaluate("() => { const c = [...document.querySelectorAll('#composeSheet [data-make-close], #composeSheet .cmp-cancel')].find((e) => e.getClientRects().length); if (c) c.click(); }")
            self.pg.wait_for_timeout(600)
            return self

        def guide(self):
            """What is laid under the pen: how faint its ink is, and where it is, in shares of the paper."""
            return self.fr.evaluate("""() => { const g = document.querySelector('.db-under'), d = g.getContext('2d').getImageData(0, 0, g.width, g.height).data; let most = 0, n = 0, l = 1e9, r = 0, t = 1e9, b = 0;
              for (let y = 0; y < g.height; y += 2) for (let x = 0; x < g.width; x += 2) { const a = d[4 * (y * g.width + x) + 3]; if (a > most) most = a; if (a > 20) { n++; l = Math.min(l, x); r = Math.max(r, x); t = Math.min(t, y); b = Math.max(b, y); } }
              return { most, n, box: [l / g.width, t / g.height, r / g.width, b / g.height].map((v) => +v.toFixed(3)) }; }""")

    def inks(im):
        """How much of a picture is her ink, near black, and how much is the other's violet."""
        im = im.convert("RGB").resize((im.width // 2, im.height // 2))
        raw = im.tobytes()
        px = list(zip(raw[0::3], raw[1::3], raw[2::3]))
        return sum(max(p) < 90 for p in px), sum(p[2] > 190 and p[0] < 170 and p[1] < 140 for p in px)

    @part(5)
    def _():
        pid, _ = post("The hill at home", HILL, **NONE)
        s = At(b, owner, **PHONE).home(pid, ready=False)
        s.press()
        g = s.guide()
        pill = s.fr.evaluate("() => document.querySelector('.db-pill .db-where').textContent")
        size = s.fr.evaluate("() => SkriblDrawBack.state().size")
        check("on a phone the pen under a Bloob opens the Pad on its paper, her words there and faint, a third as dark as she wrote them, where her card has them; and it says whose they are",
              s.said["side"] == "bloob" and 70 <= g["most"] <= 90 and g["n"] > 900 and g["box"][0] < .12 and g["box"][3] < .84 and pill == "Drawing back on Juno\u2019s" and size == {"w": 816, "h": 612}, json.dumps([s.said["side"], g, pill, size]))
        s.draw().done()
        said = s.pg.evaluate("() => { const w = document.querySelector('.cmp'), q = (x) => { const e = w.querySelector(x); return e && e.getClientRects().length ? e.textContent.trim().replace(/\\s+/g, ' ') : null; }; return [q('[data-compose-backline]'), q('[data-compose-post]'), q('[data-compose-who-words]')]; }")
        s.pg.wait_for_function("() => { const P = document.getElementById('composeDraft')._skriblInline; return P.state().totalMs > 3000; }")
        total = s.pg.evaluate("() => document.getElementById('composeDraft')._skriblInline.state().totalMs")
        check("...a line drawn, Done: the sheet says whose it is on, who can draw back on it in turn, and plays her words and then the line", said == ["Drawing back on Juno\u2019s", "Post draw-back", "Anyone can draw back"] and total > 3100, json.dumps([said, total]))
        a = s.posts(pid)
        s.q = ".post-page"
        s.pg.wait_for_function("() => { const E = document.querySelector('.post-page .skribl-inline'); return E && E._skriblInline && E._skriblInline.state().loaded; }")
        k = kept(a)
        n = len(strokes(s.said["payload"]))
        same = abs(s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline')._skriblInline.state().totalMs") - total)
        check("...posted, it is what the sheet played, her words and the line, and takes as long", len(strokes(k)) > n + 10 and strokes(k)[n]["color"] != strokes(k)[0]["color"] and same < 120, json.dumps([len(strokes(k)), n, same]))
        im = s.pg.evaluate("async (u) => { const r = await fetch(u), b = await r.blob(); return [r.status, b.type, b.size]; }", f"/s/{sid_of(a)}/poster?w=l")
        s.home(a, ready=False)
        s.pg.wait_for_function("(q) => { const i = document.querySelector(q + ' .skribl-inline img'); return i && i.complete && i.naturalWidth > 600; }", arg=s.q)
        box = s.pg.evaluate("(q) => { const r = document.querySelector(q + ' .skribl-inline').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", s.q)
        dark, violet = inks(Image.open(io.BytesIO(s.pg.screenshot(clip={"x": box[0], "y": box[1], "width": box[2], "height": box[3]}))))
        says = s.pg.evaluate("(q) => [document.querySelector(q + ' .post-on').textContent, document.querySelector(q + ' .skribl-inline-play span').textContent]", s.q)
        check("...and on Home it rests on both, her words as dark as she wrote them and the line, says whose it answers, and who made it and how long the drawing took", im[0] == 200 and dark > 500 and violet > 60 and says[0] == "Drew back on Juno\u2019s" and re.fullmatch(r"Juno \+ Mr\. Bloob \u00b7 \d+ sec", says[1]), json.dumps([im, dark, violet, says]))
        s.close()

    @part(6)
    def _():
        s = At(b, owner, **PHONE)
        got = {}
        for n, pid, go in (("a card, its words in front", made("front"), lambda p: s.home(p)), ("a page, its drawing in front", made("back"), lambda p: s.page(p)), ("BloobToob, its words in front", made("front"), lambda p: s.toob(p))):
            go(pid)
            at = [s.run("() => T._two.side()")]
            s.press()
            at.append(s.said["side"])
            go(pid)
            to = "skribl" if at[0] == "bloob" else "bloob"
            See.press(s, to)
            s.press(".ans-bar" if n.startswith("a page") else None)      # (on a page, its other door: the bar's Draw back)
            got[n] = at + [to, s.said["side"]]
        check("the side that is up is the one under the pen, on a card, on a page and in BloobToob, and the other once it is turned to, from the bar at a page's foot too", all(v[0] == v[1] and v[2] == v[3] and v[0] != v[2] for v in got.values()), json.dumps(got))

        # An answer begun on each side, put away, and come back to.
        s.page(made("back"))
        s.press().draw().off()
        See.press(s, "bloob")
        s.press()
        fresh = s.fr.evaluate("() => strokes.length")
        s.draw(.8).off()
        s.page(made("back"))
        s.press()
        s.fr.wait_for_function("() => strokes.length > 4", timeout=6000)
        one = [s.said["side"], s.fr.evaluate("() => Math.max(...strokes.map((p) => p.y))")]
        s.off()
        See.press(s, "bloob")
        s.press()
        s.fr.wait_for_function("() => strokes.length > 4", timeout=6000)
        two = [s.said["side"], s.fr.evaluate("() => Math.max(...strokes.map((p) => p.y))")]
        check("each side's unfinished answer waits by itself: one begun on the drawing is not on the words, and both are there to go on with", fresh == 0 and one[0] == "skribl" and two[0] == "bloob" and one[1] > two[1] + 30, json.dumps([fresh, one, two]))
        a = s.done().posts(made("back"))
        said, k = s.said["payload"], kept(a)
        n = len(strokes(said))
        check("...and what was drawn on the words, its drawing in front of them, is posted on the words", s.said["side"] == "bloob" and len(strokes(k)) > n + 4 and [q["x"] for q in strokes(k)[:n]] == [q["x"] for q in strokes(said)], json.dumps([s.said["side"], len(strokes(k)), n]))
        s.close()

    PILL = """() => { const p = document.querySelector('.db-pill'), r = p.getBoundingClientRect(), f = document.querySelector('.canvas-wrap').getBoundingClientRect(), g = document.querySelector('.db-under'), d = g.getContext('2d'), k = g.width / f.width;
      const x = Math.max(0, (r.left - f.left) * k), y = Math.max(0, (r.top - f.top) * k), w = Math.min(g.width - x, r.width * k), h = Math.min(g.height - y, r.bottom < f.top ? 0 : (r.bottom - Math.max(r.top, f.top)) * k); let n = 0;
      if (w > 1 && h > 1) { const a = d.getImageData(x, y, w, h).data; for (let i = 3; i < a.length; i += 4) if (a[i] > 20) n++; }
      return { folded: p.classList.contains('db-folded'), on: n, at: [(r.left - f.left) / f.width, (r.top - f.top) / f.height].map((v) => +v.toFixed(3)), foot: +(f.bottom - r.bottom).toFixed(1), moving: p.getAnimations().length }; }"""

    @part(7)
    def _():
        tall = words("tall-long", LONG, {"size": .06}, size=TALL)
        long_, _ = post("A long tall one", tall, size=TALL, **NONE)
        s = At(b, owner, **PHONE).home(long_, ready=False)
        s.press()
        a = s.fr.evaluate(PILL)
        t0 = time.monotonic()
        s.fr.wait_for_function("() => document.querySelector('.db-pill').classList.contains('db-folded') && !document.querySelector('.db-pill').getAnimations().length", timeout=9000)
        took = time.monotonic() - t0
        c = s.fr.evaluate(PILL)
        check("where the pill lies on somebody's words it is read and then folds by itself, and its button stands at the paper's foot, on none of them", not a["folded"] and a["on"] > 30 and c["folded"] and c["on"] == 0 and 4 < c["foot"] < 30 and .8 < took < 7, json.dumps([a, c, round(took, 1)]))
        s.home(made("alone"), ready=False)
        s.press()
        s.pg.wait_for_timeout(3600)
        a = s.fr.evaluate(PILL)
        s.draw()
        s.fr.wait_for_function("() => document.querySelector('.db-pill').classList.contains('db-folded') && !document.querySelector('.db-pill').getAnimations().length", timeout=9000)
        c = s.fr.evaluate(PILL)
        check("...where it lies on none it waits for the first line, and its button goes to the corner, as on a drawing", not a["folded"] and a["on"] == 0 and c["folded"] and c["on"] == 0 and c["at"][1] < .2, json.dumps([a, c]))
        d, _ = post("A tall drawing", size=TALL, lines=[line(VIOLET, (.1, .03), (.9, .03)), line(VIOLET, (.1, .06), (.9, .06))])
        s.home(d, ready=False)
        s.press()
        s.pg.wait_for_timeout(3600)
        a = s.fr.evaluate(PILL)
        check("...and on a drawing it is as it was: it stays until the first line, whatever is under it", not a["folded"] and a["on"] > 30, json.dumps(a))
        s.close()

    @part(8)
    def _():
        a, c = answer(made("alone")).get_json()["post"], answer(made("back")).get_json()["post"]
        mine = Asks(juno).ask("/posts", {"words": "", "draw_back": made("alone"), "payload": drawing(lines=MINE)}).get_json()["post"]
        on = lambda pid, who=kit: re.search(r'<span class="post-on">(.*?)</span>(?=\s*(?:<|$))', Asks(who).page("/p/" + pid), re.S).group(1)      # noqa: E731
        text = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h)).strip()      # noqa: E731
        cards = [text(on(a)), text(on(c)), text(on(mine))]
        pid, _ = post("Goes", HILL, **NONE)
        left = answer(pid).get_json()["post"]
        Asks(juno).ask(f"/p/{pid}/delete", {})
        cards.append(text(on(left)))
        check("its card says whose it is on, on their own that it is their own Bloob, and once that is gone, on a Bloob", cards == ["Drew back on Juno\u2019s", "Drew back on Juno\u2019s", "Drew back on their own Bloob", "Drew back on a Bloob"], json.dumps(cards))
        from social.activity import listing, sentence
        with app.test_request_context("/", base_url=BASE):
            from social.models import Person
            me = db.session.get(Person, juno[0])
            rows = [r for s_ in listing(me) for r in s_ if r["kind"] == "drawback"]
            said = {r["post"].public_id: sentence(r) for r in rows}
        page = text(Asks(juno).page("/activity"))
        check("its maker is told that they drew back on their Bloob, in Activity and on their phone in the same words; of a drawing, on their drawing", said.get(a) == "Mr. Bloob drew back on your Bloob" and said.get(c) == "Mr. Bloob drew back on your drawing" and "drew back on your Bloob" in page and "drew back on your drawing" in page, json.dumps([said.get(a), said.get(c)]))
        every = Asks(kit).page(f"/p/{made('alone')}/draw-backs")
        check("the page of every draw-back on it says what it is of", "Draw-backs on Juno\u2019s Bloob" in every and re.search(r"on Juno\u2019s Bloob, newest first", every) is not None and "Juno\u2019s drawing" not in every, str(re.findall(r"<title>.*?</title>", every))[:200])
        from social.gallery import tiles
        with app.test_request_context("/", base_url=BASE):
            me = db.session.get(Person, kit[0])
            got = {x.public_id: x for x in db.session.execute(sa.select(Post).where(Post.public_id.in_((a, c)))).scalars()}
            lab = {k: tiles([{"kind": "p", "post": got[k], "who": db.session.get(Person, owner[0]), "at": got[k].created_at}], me)[0] for k in (a, c)}
        check("to somebody who can't see it a tile of one is a draw-back on Juno's Bloob, and the other on Juno's drawing", [lab[k]["label"].split(", ")[0] for k in (a, c)] == ["A draw-back by Mr. Bloob on Juno\u2019s Bloob", "A draw-back by Mr. Bloob on Juno\u2019s drawing"], json.dumps([lab[a]["label"], lab[c]["label"]]))
        html = Asks(kit).page("/p/" + a)
        info = json.loads(re.search(r"data-skribl-line=(['\"])(.*?)\1", html, re.S).group(2).replace("&#34;", '"').replace("&quot;", '"'))
        check("nobody is told a time for the words: its line says the drawing's alone, and that two people made it", len(info["parts"]) == 1 and info["drawn"] == info["parts"][0] and info["people"] == 2 and info["by"] == "Juno + Mr. Bloob", json.dumps(info)[:300])
        s = At(b, kit, **PHONE)
        s.pg.goto(BASE + "/p/" + a)
        s.pg.wait_for_function("() => { const E = document.querySelector('.post-page .skribl-inline'); return E && E._skriblInline && E._skriblInline.state().loaded; }")
        s.pg.wait_for_timeout(300)
        says = s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline-say').textContent.replace(/\\s+/g, ' ').trim()")
        check("...under it as it plays, too: not how long the two together run", says.startswith(f"Drawn in {max(1, round(info['drawn'] / 1000))} sec"), says)
        s.close()

    @part(9)
    def _():
        from social.gallery import says
        wraps = words("wraps", "One long line of somebody's that runs on past the edge of the paper it is on and has to be broken there", {"size": .08})
        gaps = words("gaps", "First verse\n\n\nSecond verse")
        one = words("one", "Just the one")
        got = {}
        for n, w, kw in (("three", HILL, NONE), ("one", one, NONE), ("a line that runs on", wraps, NONE), ("two verses", gaps, NONE), ("in front of a drawing", {**HILL, "front": "bloob"}, {})):
            pid, sid = post(n, w, **kw)
            with app.app_context():
                d = describe_posts([sid], viewer_id=owner[1])[sid]
            got[n] = [d["lines"], says(d)[0]]
        with app.app_context():
            back = describe_posts([sid_of(made("back"))], viewer_id=owner[1])[sid_of(made("back"))]
        n = sum(1 for r in wraps["as"]["lines"] if r["put"])
        check("a tile says how many lines a Bloob is, as they stand on its paper, the empty ones left out", got["three"] == [3, "3 lines"] and got["one"] == [1, "1 line"] and got["a line that runs on"] == [n, f"{n} lines"] and n > 2 and got["two verses"] == [2, "2 lines"] and got["in front of a drawing"] == [3, "3 lines"], json.dumps(got))
        check("...and one with its drawing in front says how long that took, as ever, and nobody is told that there are lines behind it", back["lines"] is None and re.fullmatch(r"\d+ sec", says(back)[0]), json.dumps([back["lines"], says(back)[0]]))
        # One kept before they were counted; and a table that has no such column yet (a deploy between its code and its migration).
        pid, sid = post("Before", gaps, **NONE)
        with app.app_context():
            db.session.execute(sa.text("update skribl_post_bloobs set lines = null where post_id = (select id from skribl_posts where public_id = :s)"), {"s": sid})
            db.session.commit()
            old = describe_posts([sid], viewer_id=owner[1])[sid]["lines"]
        def table(change):
            with app.app_context():
                db.session.execute(sa.text("alter table skribl_post_bloobs " + change))
                db.session.commit()
            bloobs._columns["lines"].clear()      # (as a server that starts on that table)
        table("drop column lines")
        try:
            pid2, sid2 = post("No column", HILL, **NONE)
            with app.app_context():
                bare = describe_posts([sid2], viewer_id=owner[1])[sid2]["lines"]
                read = bloobs.read_bloob(sid2, viewer_id=juno[1])
        finally:
            table("add column lines integer")
        check("one from before they were counted says the lines it was typed in, and so does a site whose table has no such column yet, where it is posted and read as ever", old == 2 and bare == 3 and read["text"] == POEM, json.dumps([old, bare]))
        a = Asks(juno).post("/posts", {"art": True, "title": "The hill", "payload": {**drawing(lines=[]), "bloob": {**HILL, "for": "all"}}})
        html = Asks(kit).page("/explore")
        t = re.search(r'<a class="gal-tile"[^>]*data-post="%s".*?</a>' % a["post"], html, re.S).group(0)
        who = re.sub(r"<[^>]+>", "", re.search(r'<span class="ga-who">(.*?)</span>', t, re.S).group(1))
        label = re.search(r'aria-label="([^"]*)"', t).group(1)
        check("in the Gallery, under its title and its maker's name; and somebody who can't see it is told what it says and then the same", who == "Juno Park \u00b7 3 lines" and label.endswith("and watched the moon. 3 lines"), json.dumps([who, label]))

    @part(10)
    def _():
        two = {"playbackMode": "flip", "fps": 6, "frames": [dict(drawing(lines=i)["frames"][0]) for i in (MINE, MINE)], "loop": {"from": 0, "to": 1, "times": 2}}
        loop, _ = post("A Flip that loops", {**HILL, "front": "bloob"}, more=two)
        bare, _ = post("The same and no words", more=two)
        pens = [pen_on(x) for x in (made("alone"), loop, bare)]
        check("the pen stands on a Bloob alone, and on one in front of a drawing that can't itself be drawn back on yet; not on that drawing without its words", pens == [True, True, False], json.dumps(pens))
        with app.app_context():
            db.session.add(Follow(follower_id=juno[0], followed_id=kit[0]))
            db.session.commit()
        Asks(juno).post(f"/p/{made('alone')}/drawback-by", {"by": "follow"})
        only = [under(made("alone"), who=w)[0] for w in (kit, owner)]
        Asks(juno).post(f"/p/{made('alone')}/drawback-by", {"by": "everyone"})
        check("their maker may say that only people they follow can", only == [200, 403], json.dumps(only))
        menu = re.search(r'<article[^>]*data-who="(\w+)"', Asks(juno).page("/p/" + made("alone"))) or re.search(r'data-who="(\w+)"', Asks(juno).page("/p/" + made("alone")))
        check("...in its own \u22ef, as on a drawing", menu is not None and menu.group(1) == "everyone", str(menu and menu.group(0))[:200])

    # What stands at its end, as painted: each button's words, where it is, and whether it can be pressed there.
    ENDS = """(q) => { const A = document.querySelector(q + ' .post-art'), E = A.querySelector('.skribl-inline'), b = E.getBoundingClientRect(), all = [...A.querySelectorAll('.wd-end, .db-end')], e = all[0], n = A.querySelector('[data-skribl-name]'), r0 = n && n.getBoundingClientRect();
      const bar = document.querySelector(q + ' .ans-bar .ans-draw'), at = (r) => document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      return { wide: Math.round(b.width), ends: all.map((x) => x.className.split(' ')[0]), up: !!e && e.classList.contains('is-up') && +getComputedStyle(e).opacity === 1, inert: !!e && !!e.inert, lit: !!bar && bar.classList.contains('is-go'), name: n ? !!at(r0) && n.contains(at(r0)) : null, gap: n && e ? Math.round(r0.left - Math.max(...[...e.querySelectorAll('button')].map((x) => x.getBoundingClientRect().right))) : null,
        all: e ? [...e.querySelectorAll('button')].filter((x) => x.getClientRects().length).map((x) => { const r = x.getBoundingClientRect(), a = at(r); return { says: x.textContent.trim(), box: [r.left, r.top, r.right, r.bottom], in: r.left >= b.left + 3 && r.right <= b.right - 3 && r.bottom <= b.bottom - 3 && r.top >= b.top + 3, hit: !!a && x.contains(a) }; }) : [] }; }"""
    SIDE = "(q) => { const E = document.querySelector(q + ' .skribl-inline'); return E._skriblInline.up ? E._skriblInline.up() : E._skriblInline; }"

    class Ends(At):
        def written(self, ms=400):
            """Its words write themselves to their end, from a moment before it. (A hand's press first, where nothing plays by itself.)"""
            if self.pg.evaluate("(q) => !document.querySelector(q + ' .skribl-inline')._skriblInline.up || !document.querySelector(q + ' .skribl-inline.is-words')", self.q):
                self.pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", self.q)
            self.pg.wait_for_function("(q) => { const P = (" + SIDE + ")(q); return P && P.state().loaded && P.state().totalMs > 0 && document.querySelector(q + ' .skribl-inline.is-words'); }", arg=self.q)
            self.pg.evaluate("([q, n]) => { const P = (" + SIDE + ")(q); P.seek(P.state().totalMs - n); P.play(); }", [self.q, ms])
            self.pg.wait_for_function("(q) => { const P = (" + SIDE + ")(q); return P.state().state !== 'playing' && P.state().elapsedMs >= P.state().totalMs - 5; }", arg=self.q)
            self.pg.wait_for_timeout(450)
            return self

        def drawn(self):
            """A drawing plays to its end, the same way."""
            self.pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", self.q)
            self.pg.wait_for_function("(q) => { const P = document.querySelector(q + ' .skribl-inline')._skriblInline; return P.state().loaded && P.state().totalMs > 0; }", arg=self.q)
            self.pg.evaluate("(q) => { const P = document.querySelector(q + ' .skribl-inline')._skriblInline; P.seek(P.state().totalMs - 300); P.play(); }", self.q)
            self.pg.wait_for_selector(self.q + " .db-end.is-up")
            self.pg.wait_for_timeout(450)
            return self

        def ends(self):
            return self.pg.evaluate(ENDS, self.q)

        def fits(self):
            """Whether both would go on this paper with the least air in them, in whatever face this is."""
            return self.pg.evaluate("""(q) => { const e = document.querySelector(q + ' .wd-end, ' + q + ' .db-end'), had = e.className, b = e.parentElement.clientWidth; e.classList.remove('is-one'); e.classList.add('is-snug');
              const n = [...e.querySelectorAll('button')].reduce((m, x) => m + x.offsetWidth, 6); e.className = had; return n <= b - 10 ? true : n > b - 6 ? false : null; }""", self.q)

        def lies_on(self, g, ink):
            """How much of the words' own ink is under what rose, the buttons put by; and how much there is in the band over them, so that none is not a blank picture."""
            self.pg.evaluate("() => { const e = document.createElement('style'); e.id = 'hid'; e.textContent = '.wd-end, .db-end { visibility: hidden !important; }'; document.head.appendChild(e); }")
            im = Image.open(io.BytesIO(self.pg.screenshot())).convert("L")
            self.pg.evaluate("() => document.getElementById('hid').remove()")
            k = im.width / self.pg.evaluate("() => innerWidth")
            dark = lambda b: sum(im.crop([round(v * k) for v in b]).histogram()[slice(*ink)])      # noqa: E731
            boxes = [x["box"] for x in g["all"]]
            over = [min(x[0] for x in boxes), min(x[1] for x in boxes) - .2 * g["wide"], max(x[2] for x in boxes), min(x[1] for x in boxes)]
            return [sum(dark(x) for x in boxes), dark(over)]

    DARK, PALE = (0, 90), (236, 256)

    @part(11)
    def _():
        both, tall = ["Watch again", "Draw back"], lambda g: all(x["box"][3] - x["box"][1] >= 44 for x in g["all"])      # noqa: E731
        says = lambda g: [x["says"] for x in g["all"]]      # noqa: E731
        good = lambda g: g["up"] and not g["inert"] and tall(g) and all(x["in"] and x["hit"] for x in g["all"])      # noqa: E731
        for sky in ("light", "dark"):
            s = Ends(b, owner, **{**PHONE, "color_scheme": sky}).home(made("alone"), ready=False)
            before = s.ends()
            s.written()
            g = s.ends()
            lies = s.lies_on(g, DARK)
            check(f"{'by day' if sky == 'light' else 'at night'}, a Bloob on Home that has written itself out offers Watch again and Draw back, a finger tall, in the foot of its paper, and neither lies on a word",
                  before["ends"] == [] and g["ends"] == ["wd-end"] and says(g) == both and good(g) and lies[0] == 0 and lies[1] > 300, json.dumps([before["ends"], g, lies]))
            if sky == "dark":
                s.close()
        s = Ends(b, owner, **PHONE).home(made("alone"), ready=False).written()
        s.pg.tap(s.q + " .wd-end .db-again")
        s.pg.wait_for_timeout(300)
        now = s.pg.evaluate("(q) => { const P = (" + SIDE + ")(q).state(); return [P.state, P.elapsedMs < P.totalMs / 2]; }", s.q)
        check("Watch again writes the words out from their first line, and both are gone", s.ends()["ends"] == [] and now == ["playing", True], json.dumps([s.ends()["ends"], now]))
        s.home(made("front"), ready=False).written()      # (in front of a drawing, so that it has the other side to open by mistake)
        s.press(s.q + " .wd-end")
        check("...and Draw back opens the Pad on the side that wrote itself out, her words and not the drawing behind them, and is gone from the card", s.said["side"] == "bloob" and s.guide()["n"] > 900 and s.ends()["ends"] == [], json.dumps([s.said["side"], s.ends()["ends"]]))
        s.close()

        # A long one goes up its paper as it is written.
        s = Ends(b, owner, **PHONE).home(made("long"), ready=False).written(2500)
        g = s.ends()
        lies = s.lies_on(g, DARK)
        check("a long one leaves that foot free as it goes up its paper: both are there at its end, and its last line whole above them", says(g) == both and good(g) and lies[0] == 0 and lies[1] > 300, json.dumps([g, lies]))
        up = []
        for to in (-400, 1e6):
            s.pg.evaluate("([q, to]) => { const v = document.querySelector(q + ' .skribl-words-view'); v.scrollTop += to; }", [s.q, to])
            s.pg.wait_for_timeout(450)
            g = s.ends()
            up.append([g["up"], g["inert"], [x["hit"] for x in g["all"]]])
        check("...pushed back up to be read again they step aside, where there are words again, and at its foot they are back", up == [[False, True, [False, False]], [True, False, [True, True]]], json.dumps(up))
        s.pg.evaluate("([q, n]) => { const P = (" + SIDE + ")(q); P.seek(P.state().totalMs - n); P.play(); }", [s.q, 1200])
        s.pg.wait_for_timeout(200)
        s.pg.evaluate("(q) => { const v = document.querySelector(q + ' .skribl-words-view'); v.dispatchEvent(new Event('wheel', { bubbles: true })); v.scrollTop -= 300; }", s.q)
        s.pg.wait_for_function("(q) => (" + SIDE + ")(q).state().state !== 'playing'", arg=s.q)
        held = []
        for to in (0, 1e6):
            s.pg.evaluate("([q, to]) => { document.querySelector(q + ' .skribl-words-view').scrollTop += to; }", [s.q, to])
            s.pg.wait_for_timeout(450)
            g = s.ends()
            held.append([g["ends"], g["up"], [x["hit"] for x in g["all"]]])
        check("...and one a hand was holding as its last line was written has nothing come up over what is being read: they are there once it is at its foot", held == [[["wd-end"], False, [False, False]], [["wd-end"], True, [True, True]]], json.dumps(held))
        s.close()

        two = {"playbackMode": "flip", "fps": 6, "frames": [dict(drawing(lines=i)["frames"][0]) for i in (MINE, MINE)]}
        flip, _ = post("In front of a Flip", {**HILL, "front": "bloob"}, more=two)
        s = Ends(b, kit, **DESK).home(flip, ready=False).written()
        g = s.ends()
        lies = s.lies_on(g, DARK)
        check("in front of a Flip, on a computer, the same", "Draw back" in says(g) and good(g) and lies[0] == 0 and lies[1] > 200, json.dumps([g, lies]))
        s.close()

        # ONE WHOSE LAST LINE IS A SINGLE LETTER is done before the paper has gone up for it: it stood 19px short, and twice as fast 31.
        short, _ = post("It ends in a letter", words("letter", LONG + "\nI", {"size": .08}), **NONE)
        s, got = Ends(b, owner, **PHONE).home(short, ready=False).written(1400), []
        for rate in (1, 2):
            s.pg.evaluate("([q, r]) => (" + SIDE + ")(q).setRate(r)", [s.q, rate])
            s.written(1400 * rate)
            s.pg.wait_for_timeout(500)
            g = s.ends()
            got.append([good(g), s.lies_on(g, DARK)[0], s.pg.evaluate("(q) => { const v = document.querySelector(q + ' .skribl-words-view'); return Math.round(v.scrollHeight - v.clientHeight - v.scrollTop); }", s.q)])
        check("...and where its last line is one letter the paper still comes all the way up for it, as fast as it is watched, and nothing lies on it", all(x[:2] == [True, 0] and x[2] <= 4 for x in got), json.dumps(got))
        s.close()

        # A PAPER NARROWER THAN THE TWO ARE: they were cut off at its edges, a drawing's since November.
        sketch, _ = post("A line", lines=MINE)
        for wide in (375, 360, 320):
            s, got = Ends(b, owner, **{**PHONE, "viewport": {"width": wide, "height": 740}}), []
            for pid in (sketch, made("alone")):
                s.home(pid, ready=False)
                s.drawn() if pid == sketch else s.written()
                g, fits = s.ends(), s.fits()
                got.append([good(g), says(g) in ((both, ["Draw back"]) if fits is None else (both,) if fits else (["Draw back"],)), 0 if pid == sketch else s.lies_on(g, DARK)[0], says(g), [[round(v) for v in x["box"]] for x in g["all"]], g["wide"]])
            check(f"on a phone {wide} across, a drawing's end and a Bloob's are whole on their paper, both where there is room and else Draw back, and no word is under one", all(x[:3] == [True, True, 0] for x in got), json.dumps(got))
            s.close()

        # Its maker's name in the corner, and a post's own page.
        s = Ends(b, owner, **PHONE).home(made("evening"), ready=False).written()
        g = s.ends()
        lies = s.lies_on(g, PALE)
        check("beside its maker's name on Home there is room for one, Draw back, and the name is where it was and can be pressed", says(g) == ["Draw back"] and good(g) and g["name"] is True and g["gap"] >= 40 and lies[0] < 12 and lies[1] > 200, json.dumps([g, lies]))
        s.q = ".post-page"
        for n in ("evening", "alone"):
            s.pg.goto(BASE + "/p/" + made(n))
            s.pg.wait_for_function("(q) => { const e = document.querySelector(q + ' .skribl-inline'); return !!(e && e._skriblInline); }", arg=s.q)
            s.written()
            g = s.ends()
            lies = s.lies_on(g, PALE if n == "evening" else DARK)
            check(f"on its own page{', its name on it,' if n == 'evening' else ''} it is Watch again alone, and the bar's Draw back lights up", says(g) == ["Watch again"] and good(g) and g["lit"] and g["name"] in (True, None) and lies[0] < 12, json.dumps([g, lies]))
        s.pg.tap(".post-page .wd-end .db-again")
        s.pg.wait_for_timeout(300)
        check("...and goes dim again as the words are written again", not s.ends()["lit"] and s.ends()["ends"] == [], json.dumps(s.ends()))
        s.close()

        # FIVE HAVE DRAWN BACK ON IT: the row above this one was red, its button measured in a page 593px wide on a phone of 402. The strip under the post held
        # neither what stands over its tiles nor the words only heard, so they widened the page, and all that stands at its foot went under the screen.
        many, _ = post("Drawn back on five times", HILL, **NONE)
        for _i in range(5):
            answer(many)
        s = Ends(b, owner, **PHONE)
        s.pg.goto(BASE + "/p/" + many)
        s.pg.wait_for_function("() => document.querySelectorAll('.db-row .db-tile').length === 5")
        s.pg.wait_for_timeout(300)
        g = s.pg.evaluate("""() => { const r = document.querySelector('.ans-bar .ans-draw').getBoundingClientRect(), s = document.querySelector('.db-row'), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [innerWidth, document.documentElement.clientWidth,
          s.scrollWidth > s.clientWidth, !!at && !!at.closest('.ans-draw')]; }""")
        check("however many have drawn back on a post its own page is as wide as the phone, the strip of them slides, and Draw back is on the screen in the bar", g == [402, 402, True, True], json.dumps(g))
        s.close()

        # Where nothing rises.
        s = Ends(b, owner, **PHONE).page(made("back"))
        See.press(s, "bloob")
        s.written()
        g = s.ends()      # (The drawing under them has played by then, and has its own end: put by, and nobody can press it.)
        check("the words on a drawing's back end and say nothing, as they did: nothing rises on them", "wd-end" not in g["ends"] and not any(x["hit"] for x in g["all"]), json.dumps(g))
        s.close()
        with app.app_context():
            db.session.query(Follow).filter_by(follower_id=juno[0], followed_id=owner[0]).delete()
            db.session.commit()
        pid, _ = post("For the people she follows", HILL, **NONE)
        Asks(juno).post(f"/p/{pid}/drawback-by", {"by": "follow"})
        s = Ends(b, owner, **PHONE).home(pid, ready=False).written()
        check("where its maker keeps drawing back to people they follow, nobody else is offered it, and nothing rises, as at a drawing's end", s.ends()["ends"] == [], json.dumps(s.ends()))
        s.close()
        s = Ends(b, owner, **PHONE).home(made("alone"), ready=False).written()
        shown = lambda: s.pg.evaluate("() => [...document.querySelectorAll('.wd-end button')].filter((e) => e.getClientRects().length).length")      # noqa: E731
        n = [shown()]
        browsing.full_ready(s.pg)
        s.pg.evaluate("(q) => [...document.querySelectorAll(q + ' .skribl-inline-full')].find((e) => e.getClientRects().length).click()", s.q)
        s.pg.wait_for_function("() => !!document.querySelector('.skribl-inline.is-immersive')")
        n.append(shown())
        s.written()
        n.append(shown())
        s.pg.evaluate("() => document.querySelector('.skribl-inline.is-immersive').dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
        s.pg.wait_for_function("() => !document.querySelector('.skribl-inline.is-immersive')")
        s.pg.wait_for_timeout(450)
        g = s.ends()
        check("in full screen they are put by, risen before it or as the words end there, for the band has Play and Restart; and closed, they are there", n == [2, 0, 0] and says(g) == both and good(g), json.dumps([n, g]))
        s.close()

        # BloobToob.
        s = Ends(b, owner, **PHONE)
        s.pg.goto(BASE + "/watch?show=everyone&start=" + made("long"))
        s.q = f'.wt-slide .post-card[data-post="{made("long")}"]'
        s.pg.wait_for_function("(q) => { const e = document.querySelector(q + ' .skribl-inline'); return !!(e && e._skriblInline); }", arg=s.q)
        s.written(2500)
        g = s.ends()
        lies = s.lies_on(g, DARK)
        check("in BloobToob, the same, and none of it on a word", says(g) == both and good(g) and lies[0] == 0 and lies[1] > 200, json.dumps([g, lies]))
        s.close()

    pen.close()
    b.close()
R.end(12)
