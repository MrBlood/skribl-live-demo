#!/usr/bin/env python3
"""REPORT A PROBLEM, AND IT ARRIVES (the owner, Dec 29: "where do I report the problem?", "Just that dead end"; social/problems.py, Skribl's
_skribl_report.html and lib/report.js, posttarget.py set_problem_url).

  1. told by somebody signed in, by somebody signed out and with no script: kept as it was typed, with whose it is where that is known; what is not one is
     refused in a word; nobody else's page can tell one for them, nor anybody more than a few a day.
  2. it lands on the admins' Reports page with their name and a way to write to them, and nowhere for anybody else; the count that says something waits has
     it; marked done it is off the list, and a month on it is gone; it leaves with its teller's account.
  3. on the Pad and on Flip: what goes is what is shown, and no drawing, title or sound is in it; Cancel, an empty one, one that does not go (the words
     stay), one that does; the phone's keyboard waits to be asked for; a second one after it.
  4. the site's own page: from Settings, signed out too, and said so.
  5. a host that says nowhere: the sheet copies, as it always has; and what is not a path on this site is refused.
  6. no page error.

PROBLEM_ONLY=<n>[,<m>] runs those parts (calibration). PROBLEM_ENGINE=webkit asks another engine.
"""
import json
import pathlib
import re
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from namesite import Asks, BASE, OWN, PHONE, Person, Rows, See, app, db, drawing, juno, line, INK, owner, sa, security, sync_playwright, utcnow, waits  # noqa: E402
import skribl  # noqa: E402
from social.accounts import delete_person  # noqa: E402
from social.models import Problem, new_person_id  # noqa: E402
from social.reports import open_count  # noqa: E402

rows = Rows("PROBLEM", __file__)
part, check = rows.part, rows.check
WORDS = "I drew for a while, pressed Save draft.\nWhen I came back my song wasn\u2019t there."


def kept(where="1 = 1"):
    return [tuple(r) for r in OWN.connect().execute("select words, details, place, person_id, done_at from social_problems where " + where + " order by id").fetchall()]


def tell(who, body, **kw):
    return who.c.post("/problems", json=body, base_url=BASE, headers={"Origin": BASE, **kw})


def somebody(handle):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=handle.title(), user_handle=handle.encode() * 4, session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        return p.id


with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    nobody = Asks(None)

    @part(1)
    def _():
        a = tell(Asks(juno), {"words": "  " + WORDS + "\r\nTwice. \u202e ", "details": "Blooby Pad\nJS errors: none", "place": "pad"})
        z = tell(nobody, {"words": "I can\u2019t sign in.", "details": 7, "place": "nowhere"})
        k = kept()
        check("told by somebody signed in, it is kept as they typed it, lines and all, with what their page said and whose it is; signed out, with nobody's name",
              a.status_code == 202 and a.get_json() == {"ok": True, "named": True} and z.status_code == 202 and z.get_json() == {"ok": True, "named": False}
              and k[0][:3] == (WORDS + "\nTwice.", "Blooby Pad\nJS errors: none", "pad") and k[0][3] is not None and k[1][:4] == ("I can\u2019t sign in.", "", "site", None), json.dumps([str(x)[:160] for x in k]))
        bad = {n: (r.status_code, (r.get_json(silent=True) or {}).get("error")) for n, r in (
            ("nothing typed", tell(nobody, {"words": " \n "})), ("too long", tell(nobody, {"words": "a" * 1001})), ("not words", tell(nobody, {"words": ["a"]})), ("a list", tell(nobody, [1])),
            ("another site", tell(nobody, {"words": "hello"}, Origin="https://elsewhere.example")))}
        check("...what is not one is refused in a word, and so is another site's page", bad == {"nothing typed": (400, "nothing"), "too long": (400, "long"), "not words": (400, "nothing"), "a list": (400, "nothing"), "another site": (403, "stale")} and len(kept()) == 2, json.dumps(bad))
        long_ = tell(nobody, {"words": "It says a lot", "details": "x" * 9000})
        check("...and what a page says of itself is kept to a length", long_.status_code == 202 and len(kept("words = 'It says a lot'")[0][1]) == 6000)
        form = nobody.c.post("/problems", data={"words": "With no script"}, base_url=BASE, headers={"Origin": BASE})
        page = nobody.page(form.headers.get("Location", "/problems"))
        check("with no script it is a form, and says that it was sent", form.status_code == 303 and "sent=1" in form.headers["Location"] and "Sent. Thank you." in page and kept("words = 'With no script'")[0][1:3] == ("", "site"), form.headers.get("Location"))
        off = nobody.c.post("/problems", data={"words": "From another's <b>page"}, base_url=BASE, headers={"Origin": "https://elsewhere.example"})
        check("...and one not taken comes back with its words still in it, and why", off.status_code == 403 and "From another&#39;s &lt;b&gt;page</textarea>" in off.get_data(as_text=True) and "Your words are still here" in off.get_data(as_text=True)
              and kept("words like 'From another%'") == [], str(off.status_code))
        was = security.LIMITS["problem"]
        try:
            security.LIMITS["problem"] = (2, 86400)
            who = Asks(owner)
            n = [tell(who, {"words": w}).status_code for w in ("One of a few", " ", "a" * 1001, "Two of a few", "Three", "Four")]
        finally:
            security.LIMITS["problem"] = was
        check("...a few a day from one person, and no more; what is not one is not counted", n == [202, 400, 400, 202, 429, 429], str(n))

    @part(2)
    def _():
        pid = somebody("wendel")
        with app.app_context():
            db.session.add(Problem(public_id="told-by-wendel", person_id=pid, place="flip", words="The onion <b>skin</b> went", details="Pages: 4"))
            db.session.commit()
            before = open_count()
        page = Asks(owner).page("/reports")
        card = page.split("data-problem-card")[1].split("</li>")[0]
        check("it lands on the admins' Reports page: their name, where they were, their words as words, what their page said, and a way to write to them",
              "Wendel" in card and "@wendel" in card and "in Flip" in card and "The onion &lt;b&gt;skin&lt;/b&gt; went" in card and "Pages: 4" in card and "/letters/with/wendel" in card.replace("/letters/@", "/letters/with/") and "Mark it done" in card, card[:300])
        with app.app_context():
            run = Asks(owner).page("/running")
        check("...counted with what waits for somebody, on their Settings and on Running Blooby", before >= 1 and f"{before} report" in Asks(owner).page("/you") and f"{before} report" in run, str(before))
        shut = [Asks(juno).c.get("/reports", base_url=BASE).status_code, nobody.c.get("/reports", base_url=BASE).status_code]
        ask = Asks(juno)
        no = ask.c.post("/reports/problem", data={"which": "told-by-wendel", "csrf": ask.h[security.CSRF_HEADER]}, base_url=BASE, headers={"Origin": BASE}).status_code
        check("...and nowhere for anybody else, who cannot answer one either", shut == [404, 404] and no == 404 and "onion" not in ask.page("/you") and kept("public_id = 'told-by-wendel'")[0][4] is None, json.dumps([shut, no]))
        me = Asks(owner)
        ok = me.c.post("/reports/problem", data={"which": "told-by-wendel", "csrf": me.h[security.CSRF_HEADER]}, base_url=BASE, headers={"Origin": BASE})
        again = me.c.post("/reports/problem", data={"which": "told-by-wendel", "csrf": me.h[security.CSRF_HEADER]}, base_url=BASE, headers={"Origin": BASE})
        with app.app_context():
            after = open_count()
        check("marked done, it is off the list, once, and says so", ok.headers["Location"].endswith("note=done") and again.headers["Location"].endswith("note=gone") and "onion" not in me.page("/reports") and after == before - 1, json.dumps([ok.headers["Location"], again.headers["Location"], before, after]))
        with app.app_context():
            from datetime import timedelta
            db.session.execute(sa.update(Problem).where(Problem.public_id == "told-by-wendel").values(done_at=utcnow() - timedelta(days=31)))
            db.session.add(Problem(public_id="another", person_id=pid, place="pad", words="Another", details=""))
            db.session.add(Problem(public_id="by-owner", person_id=None, place="pad", words="Seen to by Wendel", details="", done_at=utcnow(), done_by_id=pid))
            db.session.commit()
        still = len(kept("public_id = 'told-by-wendel'"))
        me.page("/reports")
        check("...and a month on it is gone, the next time anybody looks", still == 1 and kept("public_id = 'told-by-wendel'") == [] and len(kept("public_id = 'another'")) == 1 and len(kept("public_id = 'by-owner'")) == 1)
        with app.app_context():
            delete_person(db.session, pid)
            db.session.commit()
        check("what somebody told leaves with their account, and what they had seen to, where they were an admin, stays seen to", kept("public_id = 'another'") == [] and kept("public_id = 'by-owner'")[0][4] is not None)

    @part(3)
    def _():
        for path, place in (("/skribl-pad", "pad"), ("/flip", "flip")):
            s = See(b, who=juno, **PHONE)
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP)
            d = {**{k: v for k, v in drawing([line(INK, (.2, .2), (.6, .5))]).items() if not k.startswith("thumb")}, "title": "A secret heron"}
            s.pg.evaluate("(p) => { loadSkribl(p); }" if place == "pad" else "(p) => { applyFlipDraftObject(p); }", d if place == "pad" else {**d, "playbackMode": "flip", "fps": 4, "frames": [d["frames"][0]] * 2})
            s.pg.wait_for_timeout(500)
            UP = "() => { const o = document.getElementById('reportOverlay'); return !o.hidden && o.classList.contains('open'); }"
            s.pg.evaluate("() => document.querySelector('[data-skribl-report]').click()")
            s.pg.wait_for_function(UP)
            s.pg.wait_for_timeout(500)
            calm = s.pg.evaluate("() => document.activeElement.id")
            shown = s.pg.locator("#reportDetails").text_content()
            check(f"{place}: it opens calm, no field asked for a keyboard yet; and what goes is there to be read, with no drawing, title or sound in it", calm == "reportSheet" and "Browser:" in shown and bool(re.search(r"Points: [1-9]", shown)) and "heron" not in shown and len(shown) < 1500, json.dumps([calm, len(shown)]))
            n = len(kept())
            s.pg.locator("#reportSend").tap()
            said = s.pg.locator("#reportSay").text_content(), s.pg.evaluate("() => document.activeElement.id")
            s.pg.fill("#reportWords", WORDS)
            gone = s.pg.locator("#reportSay").is_hidden()
            s.pg.route("**/problems", lambda r: r.abort())
            s.pg.locator("#reportSend").tap()
            s.pg.wait_for_function("() => !document.getElementById('reportSay').hidden")
            no = s.pg.locator("#reportSay").text_content()
            s.pg.locator("#reportClose").tap()
            s.pg.wait_for_function("() => document.getElementById('reportOverlay').hidden")
            s.pg.evaluate("() => document.querySelector('[data-skribl-report]').click()")
            s.pg.wait_for_function(UP)
            still = s.pg.input_value("#reportWords")
            again = s.pg.locator("#reportSay").text_content(), s.pg.locator("#reportSay").is_visible()
            check("...sent empty it asks for a word; one that does not go says so and keeps the words and the line, closed and opened again too", said == ("Tell us what happened first.", "reportWords") and gone and "Your words are still here" in no and still == WORDS
                  and again == (no, True) and len(kept()) == n, json.dumps([said, gone, no, still[:20], again]))
            s.pg.unroute("**/problems")
            # (one nobody ever answers: its twenty seconds are a fifth of one here)
            s.pg.evaluate("() => { const was = window.ownClock = window.setTimeout; window.setTimeout = (f, ms, ...a) => was(f, ms === 20000 ? 200 : ms, ...a); }")
            held = []
            s.pg.route("**/problems", lambda r: held.append(r))
            s.pg.locator("#reportSend").tap()
            going = s.pg.locator("#reportSend").text_content(), s.pg.locator("#reportSay").is_hidden()
            s.pg.wait_for_function("() => !document.getElementById('reportSay').hidden")
            check("...one that nobody answers is given up on, and says so", going == ("Sending\u2026", True) and s.pg.locator("#reportSend").text_content() == "Send" and s.pg.locator("#reportSay").text_content() == no and s.pg.input_value("#reportWords") == WORDS, json.dumps(going))
            [r.abort() for r in held]
            s.pg.unroute("**/problems")
            s.pg.evaluate("() => { window.setTimeout = window.ownClock; }")      # (the real one below has its twenty seconds: a busy machine took longer than a fifth of one, Dec 29)
            # A phone's keyboard, stood in: the window keeps its height and less of it is seen.
            KEYS = """(h) => { const vv = window.realView || (window.realView = window.visualViewport); Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => ({ width: innerWidth, height: h, offsetTop: 0, offsetLeft: 0, scale: 1, addEventListener() {}, removeEventListener() {} }) });
              vv.dispatchEvent(new Event('resize')); }"""
            s.pg.evaluate(KEYS, 476)
            up = s.pg.evaluate("() => { const at = id => { const r = document.getElementById(id).getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; }; return { sheet: at('reportSheet'), words: at('reportWords'), send: at('reportSend') }; }")
            s.pg.evaluate(KEYS, 812)
            down = s.pg.evaluate("() => Math.round(document.getElementById('reportSheet').getBoundingClientRect().bottom)")
            check("...over a phone's keyboard, the sheet stands on it: the field and Send are both seen, and it comes down again with it", abs(up["sheet"][1] - 476) <= 1 and up["words"][0] >= 0 and up["send"][1] <= 476 and up["send"][0] > up["words"][1] and abs(down - 812) <= 1, json.dumps([up, down]))
            shown = s.pg.locator("#reportDetails").text_content()
            s.pg.wait_for_timeout(450)
            s.pg.locator("#reportSend").tap()
            s.pg.wait_for_function("() => !document.getElementById('reportSent').hidden")
            k = kept()[n:]
            told = s.pg.evaluate("() => { const e = document.getElementById('reportSent'), r = e.querySelector('b').getBoundingClientRect(); return [e.innerText, e.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)), document.getElementById('reportForm').hidden]; }")
            check("...sent, it says so where it was pressed, and that an answer would come as a letter; and what was kept is what was shown", len(k) == 1 and k[0][0] == WORDS and k[0][1] == shown and k[0][2] == place and k[0][3] is not None
                  and "Sent. Thank you." in told[0] and "as a letter" in told[0] and told[1] and told[2], json.dumps([told, [str(x)[:60] for x in k]]))
            s.pg.locator("#reportDone").tap()
            s.pg.wait_for_function("() => document.getElementById('reportOverlay').hidden")
            s.pg.evaluate("() => document.querySelector('[data-skribl-report]').click()")
            s.pg.wait_for_function(UP)
            check("...and opened again it is a clean one", s.pg.input_value("#reportWords") == "" and s.pg.locator("#reportForm").is_visible() and s.pg.locator("#reportSent").is_hidden())
            s.close()

        for path in ("/skribl-pad", "/flip"):
            s = See(b, who=juno, viewport={"width": 1280, "height": 800})
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP)
            HELD = "() => JSON.stringify([window.SkriblReport.collect().split('\\n').filter(l => /^(Points|Pages|Canvas)/.test(l)), /playing/.test(document.body.className)])"
            s.pg.evaluate("() => document.querySelector('[data-skribl-report]').click()")
            s.pg.wait_for_function("() => document.getElementById('reportOverlay').classList.contains('open')")
            was = s.pg.evaluate(HELD)
            s.pg.locator("#reportWords").click()
            s.pg.keyboard.type("bezel 12 [x] nzg\n?")
            box = s.pg.evaluate("() => { const r = document.getElementById('reportSheet').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round); }")
            check(f"{path}, on a desk: what is typed is typed, and no key of it reaches the drawing; the whole sheet is in the window", s.pg.input_value("#reportWords") == "bezel 12 [x] nzg\n?" and s.pg.evaluate(HELD) == was and box[0] >= 0 and box[1] >= 0 and box[2] <= 1280 and box[3] <= 800, json.dumps([was, box]))
            s.pg.keyboard.press("Escape")
            s.pg.wait_for_function("() => document.getElementById('reportOverlay').hidden")
            s.close()

    @part(4)
    def _():
        s = See(b, who=juno, **PHONE)
        s.pg.goto(BASE + "/you")
        s.pg.locator(".legal-foot a", has_text="Report a problem").tap()
        s.pg.wait_for_url("**/problems")
        s.pg.wait_for_selector("[data-problem-with]:not([hidden])")
        shown = s.pg.locator("[data-problem-details]").text_content()
        hid = s.pg.locator("[data-problem-sent]").is_hidden()
        s.pg.fill("#problemWords", "The bell never clears")
        n = len(kept())
        s.pg.locator('[data-problem] [type="submit"]').tap()
        s.pg.wait_for_selector("[data-problem-sent]:not([hidden])")
        k = kept()[n:]
        text = s.pg.locator("[data-problem-sent]").inner_text()
        check("from Settings it is a page of the site's own: what goes is there to be read, sent it says so in its place, and it is kept as shown", hid and "Browser:" in shown and len(k) == 1 and k[0][:3] == ("The bell never clears", shown, "site") and "as a letter" in text
              and s.pg.locator("[data-problem]").is_hidden(), json.dumps([hid, [str(x)[:80] for x in k], text]))
        s.close()
        s = See(b, who=None, **PHONE)
        s.pg.goto(BASE + "/problems?from=/join")
        s.pg.fill("#problemWords", "My link says it was used")
        s.pg.locator('[data-problem] [type="submit"]').tap()
        s.pg.wait_for_selector("[data-problem-sent]:not([hidden])")
        text = s.pg.locator("[data-problem-sent]").inner_text()
        k = kept("words = 'My link says it was used'")
        check("...signed out too, and it says that nobody can write back", "can\u2019t write back" in text and len(k) == 1 and k[0][3] is None and k[0][1].startswith("On the site, from /join"), json.dumps([text, str(k)[:160]]))
        s.close()
        odd = {q: re.search(r'data-came="([^"]*)"', nobody.page("/problems?from=" + q)).group(1) for q in ("//elsewhere.example", "https://elsewhere.example", "/ok", "%22%3E%3Cb%3E")}
        check("...and where somebody came from is a page of this site's or nothing", odd == {"//elsewhere.example": "", "https://elsewhere.example": "", "/ok": "/ok", "%22%3E%3Cb%3E": ""}, json.dumps(odd))

    @part(5)
    def _():
        was = app.extensions["skribl"].get("problem_url")
        try:
            skribl.set_problem_url(None, app=app)
            page = Asks(juno).page("/skribl-pad")
            link = Asks(juno).page("/library")
            check("where a host has said nowhere, the sheet copies the details as it always has, and so does the menu of Skribl's other pages", "data-tell" not in page and 'id="reportCopy"' in page and "Copy details" in page and "reportWords" not in page
                  and ("data-pm-report " in link or "data-pm-report>" in link or "pm-foot" not in link), str(["pm-foot" in link]))
            bad = []
            for u in ("https://elsewhere.example/p", "//elsewhere.example", "problems", 7, "/a\\b"):
                try:
                    skribl.set_problem_url(u, app=app)
                    bad.append(u)
                except ValueError:
                    pass
            check("...and an address that is not a path on this site is refused", bad == [], str(bad))
        finally:
            app.extensions["skribl"]["problem_url"] = was
        check("...and it is a name a host may lean on", "set_problem_url" in skribl.__all__ and 'data-tell="/problems"' in Asks(juno).page("/skribl-pad"))

    b.close()

rows.end(6)
