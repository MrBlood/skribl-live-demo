"""People, and three posts whose maker's name is in the corner, for the site boot.sh has up on PORT (the same database): seatnames.py PORT OUT.js
Juno is looking (an admin, who has never signed); Mira has signed, with a finger; Theo's words come with the evening."""
import gzip, hashlib, hmac, json, os, sqlite3, sys
PORT, OUT = sys.argv[1:3]
os.environ.update(DATABASE_URL=f"sqlite:////tmp/lab-{PORT}.db", SECRET_KEY="lab", SKRIBL_ALLOW_SQLITE="1", SKRIBL_STAND_IN="0", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_SOCIAL_HOME_HOSTS="localhost", BLOOBY_LOCK="0", SKRIBL_CSRF_PROTECT="1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(HERE + "/../../.."))
from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
security.LIMITS.update({k: (10 ** 9, v[1]) for k, v in security.LIMITS.items()})
from social import signature  # noqa: E402
from social.models import Follow, Person, new_person_id, utcnow  # noqa: E402
BASE = f"http://localhost:{PORT}"
WHO = {}
with app.app_context():
    for h, n in (("mira", "Mira"), ("juno", "Juno"), ("theo", "Theo")):
        p = Person(public_id=new_person_id(), handle=h, handle_key=h, display_name=n, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), is_admin=h == "juno"); db.session.add(p); db.session.commit()
        WHO[h] = (p.id, p.public_id)
    for a, b in (("juno", "mira"), ("juno", "theo")): db.session.add(Follow(follower_id=WHO[a][0], followed_id=WHO[b][0]))
    db.session.commit()


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "lab-" + WHO[who][1][-12:], "p": WHO[who][1], "g": 1})


def ask(who, path, body):
    c, sid = app.test_client(), "lab-" + WHO[who][1][-12:]
    with app.test_request_context("/"):
        h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
    c.set_cookie(security.COOKIE, cookie(who), domain="localhost"); c.set_cookie(signature.TRY_COOKIE, "names", domain="localhost")
    a = c.post(path, json=body, headers=h, base_url=BASE).get_json(); assert a and a.get("ok"), a
    return a


def flat(line):
    at, out = [0, 0, 0, 0], []
    for p in line:
        q = [round(p[0] * 10), round(p[1] * 10), 50, p[2]]; out += [a - b for a, b in zip(q, at)]; at = q
    return out


posts, links, keep = {}, {}, None
for r in json.loads(gzip.open(HERE + "/posts.json.gz").read()):
    p = r["payload"]
    if r["who"] == "theo": p["bloob"]["comes"] = "evening"; keep = p
    posts[r["who"]] = ask(r["who"], "/posts", {"words": "", "payload": p, "art": True, "title": r["title"]})["post"]
with app.app_context():      # (Mira, as a finger wrote it)
    import math
    M = [(40 + i * 1.2, 120 - 60 * abs(math.sin(i / 14)), i * 9) for i in range(90)]; T = [(150 + i, 118 - 14 * math.sin(i / 7), 900 + i * 8) for i in range(110)]
    db.session.add(__import__("social.models", fromlist=["Signature"]).Signature(person_id=WHO["mira"][0], lines=signature.check({"wide": 350, "lines": [flat(M), flat(T)]}))); db.session.commit()
d = sqlite3.connect(f"/tmp/lab-{PORT}.db")
for k, v in posts.items(): links[k] = d.execute("select skribl_id from social_posts where public_id = ?", (v,)).fetchone()[0]
keep = {k: v for k, v in keep.items() if not k.startswith("thumb")}; keep["bloob"] = {k: v for k, v in keep["bloob"].items() if k not in ("as", "comes")}
open(OUT, "w").write("window.SEAT = " + json.dumps({"name": security.COOKIE, "value": cookie("juno"), "posts": posts, "links": links, "payload": keep}) + ";\n")
print("seated", posts, links)
