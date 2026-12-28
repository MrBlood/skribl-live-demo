"""People, and three posts with something on their back, for the site boot.sh has up on PORT (the same database): seat.py PORT OUT.js
OUT.js is what the rig puts into a page: who is looking (Juno), and where the posts are."""
import gzip, hashlib, hmac, json, os, sys
PORT, OUT = sys.argv[1:3]
os.environ.update(DATABASE_URL=f"sqlite:////tmp/lab-{PORT}.db", SECRET_KEY="lab", SKRIBL_ALLOW_SQLITE="1", SKRIBL_STAND_IN="0", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_SOCIAL_HOME_HOSTS="localhost", BLOOBY_LOCK="0", SKRIBL_CSRF_PROTECT="1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(HERE + "/../../.."))
from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
security.LIMITS.update({k: (10 ** 9, v[1]) for k, v in security.LIMITS.items()})
from social.models import Follow, Person, new_person_id, utcnow  # noqa: E402
BASE = f"http://localhost:{PORT}"
WHO = {}
with app.app_context():
    for h, n in (("mira", "Mira"), ("juno", "Juno"), ("theo", "Theo")):
        p = db.session.query(Person).filter_by(handle_key=h).first()
        if not p:
            p = Person(public_id=new_person_id(), handle=h, handle_key=h, display_name=n, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow()); db.session.add(p); db.session.commit()
        WHO[h] = (p.id, p.public_id)
    for a, b in (("juno", "mira"), ("juno", "theo")):
        if not db.session.query(Follow).filter_by(follower_id=WHO[a][0], followed_id=WHO[b][0]).first(): db.session.add(Follow(follower_id=WHO[a][0], followed_id=WHO[b][0]))
    db.session.commit()


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "lab-" + WHO[who][1][-12:], "p": WHO[who][1], "g": 1})


def post(who, body):
    c, sid = app.test_client(), "lab-" + WHO[who][1][-12:]
    with app.test_request_context("/"):
        h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
    c.set_cookie(security.COOKIE, cookie(who), domain="localhost")
    a = c.post("/posts", json=body, headers=h, base_url=BASE).get_json(); assert a and a.get("ok"), a
    return a


posts, links = {}, {}
for r in json.loads(gzip.open(HERE + "/posts.json.gz").read()):
    a = post(r["who"], {"words": "", "payload": r["payload"], "art": True, "title": r["title"]}); assert a.get("bloob") == "all", a
    posts[r["who"]] = a["post"]
import sqlite3  # noqa: E402
d = sqlite3.connect(f"/tmp/lab-{PORT}.db")
for k, v in posts.items(): links[k] = d.execute("select skribl_id from social_posts where public_id = ?", (v,)).fetchone()[0]
open(OUT, "w").write("window.SEAT = " + json.dumps({"name": security.COOKIE, "value": cookie("juno"), "posts": posts, "links": links}) + ";\n")
print("seated", posts, links)
