"""Pairs nobody named: two faces at once; a drawing claimed into an account as it is changed by its key; the art fill at a server's start beside a delete; a drawn comment as its post goes; a new post as its maker's account goes."""
from kit import *
from collections import Counter
from skribl import moving
zoe = person("zoe", "Zoe Lind")
def quietly(f):
    try: return f()
    except Exception as e: return type(e).__name__
# 1 two faces at once, one person (held: the first has read its row, the second runs to its end; and free)
def face(col): return Asks(zoe).ask("/you/face", {"payload": drawing(lines=[line(col, (.2, .2), (.8, .8))])}).status_code
for how in ("held", "free"):
    said = Counter(); 
    for k in range(3 if how == "held" else 25):
        clear(); sql("update social_people set face_id = null where id = ?", zoe[0]); face("#111111")
        s = race(lambda: face("#aa0000"), lambda: face("#00aa00"), "done") if how == "held" else free([lambda: face("#aa0000"), lambda: face("#00aa00")], .03, k)
        f = one("select face_id from social_people where id = ?", zoe[0])[0]; d = up()
        said[(f"{s}", f"her face is there: {f in [u['id'] for u in d]}", f"faces left that are nobody's: {len([u for u in d if u['id'] != f])}")] += 1
    tally(f"{how}: two faces saved at once", said)
# 2 claimed into an account, as it is changed by its key in the old app
c0 = app.test_client(); T = re.search(r"skribl_csrf=([^;]+)", " ".join(c0.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
for first in ("the change", "the claim"):
  for when in ("reads", "done"):
    said = Counter()
    for k in range(2):
        clear(); sid, key = loose(None)
        with app.test_request_context("/", base_url=BASE): tok = moving.pack([{"id": sid, "tok": key}], [])["token"]; db.session.commit()
        def claims():
            with app.test_request_context("/", base_url=BASE): g = moving.claim(tok, juno[1]); db.session.commit(); return g["posts"]
        def puts(): return app.test_client().open(f"/api/skribls/{sid}", method="PUT", json={"payload": drawing(lines=CHANGED), "deleteToken": key}, headers={"X-Skribl-CSRF": c0.get_cookie("skribl_csrf").value if c0.get_cookie("skribl_csrf") else T, "Cookie": f"skribl_csrf={T}"}, base_url=BASE, environ_base=addr()).status_code
        s = race(puts, claims, when, "skribl_posts") if first == "the change" else race(claims, puts, when, "skribl_posts")[::-1]
        mine = [u for u in up() if u["who"] == juno[1] and not u["newer"]]
        said[(f"changed {s[0]}", f"claimed {s[1]}", f"in her account: {len(mine)}", f"not in it: {len([u for u in up() if not u['who'] and not u['newer']])}")] += 1
    tally(f"HELD ({when}), first {first}: a drawing claimed as it is changed by its key", said)
# 3 the art fill (flask social art --write, at a start) beside its maker's delete
from social.art import adopt
for when in ("reads", "done"):
    said = Counter()
    for k in range(2):
        clear(); sid, _ = loose(juno, "public")
        def fills():
            with app.test_request_context("/", base_url=BASE): who = db.session.get(Person, juno[0]); r = adopt(db.session, sid, who, title="x"); db.session.commit(); return r is not None
        def gone(): return Asks(juno).ask(f"/b/{sid}/delete", {}).status_code
        for who_first in ("delete", "fill"):
            s = race(gone, fills, when) if who_first == "delete" else race(fills, gone, when)[::-1]
            p = one("select skribl_id from social_posts where skribl_id = ?", sid); said[(f"{who_first} first", f"deleted {s[0]}", f"made art {s[1]}", "A POST WITH NO DRAWING" if p and sid not in [u["id"] for u in up()] else "right")] += 1
            clear(); sid, _ = loose(juno, "public")
    tally(f"HELD ({when}): the art fill beside a delete", said)
# 4 a new post / a drawn comment, done and not committed, as the account / the post goes
said = Counter()
for k in range(3):
    w = person(f"np{k}", "Np"); s = race(lambda: Asks(w).ask("/posts", {"words": "new", "payload": drawing()}).status_code, lambda: leaves(w), "done")
    said[(f"new post {s[0]}", f"account {s[1]}", f"person there: {bool(one('select 1 from social_people where id = ?', w[0]))}", f"drawings of theirs left up: {len([u for u in up() if u['who'] == w[1]])}")] += 1
tally("HELD (done): a new post, as its maker's account goes", said)
bye()
