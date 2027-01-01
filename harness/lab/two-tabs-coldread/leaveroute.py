"""The account's own page (POST /you/delete; only the passkey's moment is answered for it), as a drawing of theirs in no post is deleted from another tab; from a few drawings to many."""
from kit import *
from collections import Counter
import social.passkeys as pk; pk.proved = lambda p: True
import social.accounts as acc
if hasattr(acc, "passkeys"): acc.passkeys.proved = lambda p: True
def page_(w):
    a = Asks(w)
    with app.test_request_context("/"): token = next(iter(a.h.values()))
    h = one("select handle from social_people where id = ?", w[0])[0]
    r = a.c.post("/you/delete", data={"confirm": h, "csrf": token, "csrf_token": token}, headers=a.h, base_url=BASE, environ_base=addr())
    return r.status_code
n = 0
app.config["PROPAGATE_EXCEPTIONS"] = False
for many in (3, 25):
    said = Counter()
    for k in range(int(os.environ.get("GOES", "16"))):
        n += 1; w = person(f"r{n}", "R"); sids = [loose(w)[0] for _ in range(many)]; x = sids[random.Random(k).randrange(many)]
        s = free([lambda: page_(w), lambda: Asks(w).ask(f"/b/{x}/delete", {}).status_code], .05, k)
        said[(f"the account's page {s[0]}", f"the drawing {s[1]}", f"the account is {'there still' if one('select 1 from social_people where id = ?', w[0]) else 'gone'}")] += 1
    tally(f"NOTHING HELD: somebody with {many} drawings in no post deletes their account, and one of them from another tab", said)
bye()
