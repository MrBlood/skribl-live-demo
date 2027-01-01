"""A drawing made with no account, changed once by its key, then moved into an account (skribl.moving.claim) and posted there. The OLD KEY, and the id it
had first: what can they still do? And: a drawing somebody drew back on, changed since; Delete / private from a page that was open before."""
from kit import *
from skribl import moving, replace_post
c0 = app.test_client()
TOKEN = re.search(r"skribl_csrf=([^;]+)", " ".join(c0.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
def api(c, verb, sid, body, path=""):
    return c.open(f"/api/skribls/{sid}{path}", method=verb, json=body, headers={"X-Skribl-CSRF": TOKEN}, base_url=BASE, environ_base=addr())
def state(pid):
    p = one("select skribl_id from social_posts where public_id = ?", pid)
    return {"post": bool(p), "its drawing": (one("select visibility from skribl_posts where public_id = ?", p[0]) or ["NONE: the post has no drawing"])[0] if p else None,
            "a stranger opens it": app.test_client().get(f"/api/skribls/{p[0]}", base_url=BASE, environ_base=addr()).status_code if p else None}
for what in ("DELETE", "PATCH private"):
    clear()
    sid, key = loose(None)
    r = api(c0, "PUT", sid, {"payload": drawing(lines=CHANGED), "deleteToken": key}); v1 = r.get_json()["id"]
    with app.test_request_context("/", base_url=BASE):
        tok = moving.pack([{"id": v1, "tok": key}], [])["token"]; got = moving.claim(tok, juno[1]); db.session.commit()
    a = Asks(juno).post("/posts", {"words": "An older one", "skribl": v1}); pid = a["post"]
    was = state(pid)
    by_new = (api(c0, "DELETE", v1, {"deleteToken": key}) if what == "DELETE" else api(c0, "PATCH", v1, {"visibility": "private", "deleteToken": key})).status_code
    by_old = (api(c0, "DELETE", sid, {"deleteToken": key}) if what == "DELETE" else api(c0, "PATCH", sid, {"visibility": "private", "deleteToken": key})).status_code
    print(NAME, what, "claimed", got, "| signed out, the old key, on its id now:", by_new, "| on its first id:", by_old, "\n     before", was, "\n     after ", state(pid))
# ---- kept whole, because Kit drew back on it; Juno has a page open from before her change
kit = person("kit", "Kit Vale")
for answered in (False, True):
    for what in ("DELETE", "PATCH private"):
        clear()
        pid = new(); v0 = sid_of(pid)
        if answered:
            b = Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])}); assert b.get("ok"), b
        assert save(pid) == 200
        v1 = sid_of(pid)
        me = Asks(juno).c
        r = api(me, "DELETE", v0, {}) if what == "DELETE" else api(me, "PATCH", v0, {"visibility": "private"})
        st = state(pid)
        hers = one("select drawn_on_skribl_id from social_posts where is_drawback") if answered else None
        print(NAME, "drawn back on" if answered else "not drawn back on", what, "on the id from before:", r.status_code, r.get_json(silent=True), "| after:", st,
              "| /s/<the old link>, a stranger:", app.test_client().get(f"/s/{v0}", base_url=BASE, follow_redirects=True).status_code,
              "| the one Kit's answers is there:", bool(one("select 1 from skribl_posts where public_id = ? ", hers[0])) if hers and hers[0] else None)
bye()
