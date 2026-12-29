"""the practice site's owner is called You; and a wrapped post, Juno's house in hearts, for the page"""
import json, sys
from mk import *
with app.app_context():
    p = db.session.query(Person).filter_by(handle="owner").first(); p.display_name = "You"; db.session.commit()
    J = db.session.query(Person).filter_by(handle="juno").first(); juno = (J.id, J.public_id, J.session_gen)
made = json.load(open(S / "art/posts.json"))
if "wrapped" not in made:
    paper = json.load(open(ROOT / "skribl/static/papers/hearts.json"))
    with sync_playwright() as pw:
        b = pw.chromium.launch(); q = b.new_page(viewport={"width": 900, "height": 900})
        q.route("**/a-picture", lambda r: r.fulfill(body='<!doctype html><link rel="stylesheet" href="/static/skribl/inlineplayer.css"><body>' + "".join(f'<script src="/static/skribl/lib/{n}.js"></script>' for n in ("canvassizes", "photofit", "holdtiming", "audiosession", "replayline", "scrubkeys", "tappause", "seekcache", "grain", "watercolor", "recolorplay", "photoblur", "strokelayers")) + '<script src="/static/skribl/inlineplayer.js"></script>', content_type="text/html"))
        q.goto(BASE + "/a-picture"); pics = q.evaluate(PIC, {**paper, "playbackMode": "replay"})
        pg = b.new_page(); pg.route("**/a-bloob", lambda r: r.fulfill(body=bloobpage.PAGE % {"s": "/static/skribl/", "cls": ""}, content_type="text/html")); pg.goto(BASE + "/a-bloob"); T = "Turn left where the moss begins.\nThe door is never locked.\nShe hears you on the path\nand puts the kettle on."
        pg.evaluate(bloobpage.MOUNT, {"tall": False, "bloob": {"text": T, "look": dict(style="script", size=.058, ink="#4b2fd0")}, "paper": "#f6f2ea"}); pg.wait_for_function("() => B.now().rows.length > 0 && !B.now().bare"); pg.wait_for_timeout(300); got = pg.evaluate("() => ({ ...B.get(), as: B.writing() })")
        P = payload(lab("house")); code, a = send(juno, "/posts", {"payload": {**P, "bloob": {"v": 1, **got, "for": "all"}, "wrap": {"paper": {"see": 0, "ready": "hearts"}}, "wrapPaper": pics[0], "thumbnailLarge": pics[0], "thumbnail": pics[1], "thumbnailSmall": pics[2]}, "art": True, "title": "For Nana"}); print(code, a); b.close()
        if a.get("ok"): made["wrapped"] = a["post"]; json.dump(made, open(S / "art/posts.json", "w"))
