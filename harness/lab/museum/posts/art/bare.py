"""a photo with nothing drawn on it: whether a post takes one, and what its name does"""
from mk import *
with app.app_context(): p = db.session.query(Person).filter_by(handle="ada").first(); ada = (p.id, p.public_id, p.session_gen)
made = json.load(open(S / "art/posts.json"))
if "bare" not in made:
    P_ = payload([], photo=photo(S / "photos/chelsea.png")); T = "She heard the can\nfrom three rooms away."
    with sync_playwright() as pw:
        b = pw.chromium.launch(); q = b.new_page(viewport={"width": 900, "height": 900}); q.route("**/a-picture", lambda r: r.fulfill(body='<!doctype html><link rel="stylesheet" href="/static/skribl/inlineplayer.css"><body>' + "".join(f'<script src="/static/skribl/lib/{n}.js"></script>' for n in ("canvassizes", "photofit", "holdtiming", "audiosession", "replayline", "scrubkeys", "tappause", "seekcache")) + '<script src="/static/skribl/inlineplayer.js"></script>', content_type="text/html")); q.goto(BASE + "/a-picture"); pics = q.evaluate(PIC, P_)
        pg = b.new_page(); pg.route("**/a-bloob", lambda r: r.fulfill(body=bloobpage.PAGE % {"s": "/static/skribl/", "cls": ""}, content_type="text/html")); pg.goto(BASE + "/a-bloob"); pg.evaluate(bloobpage.MOUNT, {"tall": False, "bloob": {"text": T, "look": dict(style="skribl", size=.066)}, "paper": "#f6f2ea"}); pg.wait_for_function("() => B.now().rows.length > 0 && !B.now().bare"); pg.wait_for_timeout(200); got = pg.evaluate("() => ({ ...B.get(), as: B.writing() })"); b.close()
    code, a = send(ada, "/posts", {"payload": {**P_, "bloob": {"v": 1, **got, "for": "all"}, "thumbnailLarge": pics[0], "thumbnail": pics[1], "thumbnailSmall": pics[2]}, "art": True, "title": "Dinner"}); print(code, a)
    if a.get("ok"): made["bare"] = a["post"]; json.dump(made, open(S / "art/posts.json", "w"))
