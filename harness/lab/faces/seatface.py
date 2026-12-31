"""Three people with faces drawn on the real Pad, two of them blinking, for the site boot.sh has up on PORT (the same database): seatface.py PORT OUT.js
OUT.js is what the rig puts into a page: who is looking (Juno, whose own face does not blink yet)."""
import gzip, hashlib, hmac, json, os, sys
PORT, OUT = sys.argv[1:3]
os.environ.update(DATABASE_URL=f"sqlite:////tmp/lab-{PORT}.db", SECRET_KEY="lab", SKRIBL_ALLOW_SQLITE="1", SKRIBL_STAND_IN="0", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_SOCIAL_HOME_HOSTS="localhost", BLOOBY_LOCK="0", SKRIBL_CSRF_PROTECT="1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(HERE + "/../../.."))
from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
security.LIMITS.update({k: (10 ** 9, v[1]) for k, v in security.LIMITS.items()})
from social.models import Person, new_person_id, utcnow  # noqa: E402
BASE, WHO, FACES = f"http://localhost:{PORT}", {}, json.loads(gzip.open(HERE + "/seat.json.gz").read())
with app.app_context():
    for h, n, src in (("theo", "Theo", "theo"), ("pip", "Pip", "pip_test"), ("juno", "Juno", "juno")):
        p = Person(public_id=new_person_id(), handle=h, handle_key=h, display_name=n, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow()); db.session.add(p); db.session.commit(); WHO[h] = (p.public_id, FACES[src])


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "lab-" + WHO[who][0][-12:], "p": WHO[who][0], "g": 1})


for h, (pid, f) in WHO.items():
    c, sid = app.test_client(), "lab-" + pid[-12:]
    with app.test_request_context("/"):
        k = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
    c.set_cookie(security.COOKIE, cookie(h), domain="localhost")
    p = f["payload"]; a = c.post("/you/face", json={"payload": {k_: v for k_, v in p.items() if k_ in ("canvasSize", "fps", "frames", "pauseMode", "playSpeed", "playbackMode", "schemaVersion", "version", "background")}}, headers=k, base_url=BASE); j = a.get_json(); assert a.status_code == 200, (h, a.status_code, j)
    if f["blink"]: b = c.post("/you/face-blink", json={"face": j["face"], "blink": f["blink"]}, headers=k, base_url=BASE); assert b.status_code == 200, (h, b.status_code, b.get_json())
    print("seated", h, j["face"], "blinks" if f["blink"] else "")
open(OUT, "w").write("window.SEAT = " + json.dumps({"name": security.COOKIE, "value": cookie("juno")}) + ";\n")
