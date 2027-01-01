"""A drawing made with no account, changed by its key in one tab (the old app's Library) as it is brought into an account in another."""
from kit import *
from collections import Counter
from skribl import moving
def client():
    c = app.test_client(); return c, re.search(r"skribl_csrf=([^;]+)", " ".join(c.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
for how in ("the change first, held (reads)", "the change first, held (done)", "the claim first, held (reads)", "the claim first, held (done)", "free"):
    said = Counter()
    for k in range(25 if how == "free" else 2):
        clear(); sid, key = loose(None); c, t = client()
        with app.test_request_context("/", base_url=BASE): tok = moving.pack([{"id": sid, "tok": key}], [])["token"]; db.session.commit()
        def claims():
            with app.test_request_context("/", base_url=BASE): g = moving.claim(tok, juno[1]); db.session.commit(); return g["posts"]
        def puts(): return c.open(f"/api/skribls/{sid}", method="PUT", json={"payload": drawing(lines=CHANGED), "deleteToken": key}, headers={"X-Skribl-CSRF": t}, base_url=BASE, environ_base=addr()).status_code
        when = "reads" if "reads" in how else "done"
        s = free([puts, claims], .03, k) if how == "free" else race(puts, claims, when, "skribl_posts") if "change first" in how else race(claims, puts, when, "skribl_posts")[::-1]
        mine = [u for u in up() if u["who"] == juno[1] and not u["newer"]]
        said[(f"changed {s[0]}", f"claimed {s[1]}", f"in her account: {len(mine)}", f"still nobody's: {len([u for u in up() if not u['who'] and not u['newer']])}")] += 1
    tally(how, said)
bye()
