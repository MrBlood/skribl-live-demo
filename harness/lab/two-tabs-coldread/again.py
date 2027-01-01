"""The findings that need no timing, five times each."""
from kit import *
from collections import Counter
from skribl import moving
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
c0 = app.test_client(); T = re.search(r"skribl_csrf=([^;]+)", " ".join(c0.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
def api(verb, sid, body, path=""): return c0.open(f"/api/skribls/{sid}{path}", method=verb, json=body, headers={"X-Skribl-CSRF": T}, base_url=BASE, environ_base=addr())
def the(pid): return (one("select visibility from skribl_posts where public_id = ?", sid_of(pid)) or ["GONE"])[0]
def queue():
    h = Asks(owner).page("/reports"); return sorted(set(zip([a or b for a, b in re.findall(r'name="kind"[^>]*value="(\w+)"|value="(\w+)"[^>]*name="kind"', h)], [a or b for a, b in re.findall(r'name="target"[^>]*value="([^"]+)"|value="([^"]+)"[^>]*name="target"', h)])))
A, K, D, L = Counter(), Counter(), Counter(), Counter()
for _ in range(5):
    clear(); sid, _k = loose(juno); pid = Asks(juno).post("/posts", {"words": "My old house", "skribl": sid})["post"]; Asks(zoe).ask(f"/p/{pid}/comments", {"words": "Oh!"}); save(pid)
    r = Asks(juno).ask(f"/b/{sid}/delete", {}).status_code; A[f"Delete at /b/: {r}; the post's drawing {the(pid)}"] += 1
    clear(); sid, key = loose(None); v1 = api("PUT", sid, {"payload": drawing(lines=CHANGED), "deleteToken": key}).get_json()["id"]
    with app.test_request_context("/", base_url=BASE): tok = moving.pack([{"id": v1, "tok": key}], [])["token"]; moving.claim(tok, juno[1]); db.session.commit()
    pid = Asks(juno).post("/posts", {"words": "Mine", "skribl": v1})["post"]; n = api("DELETE", v1, {"deleteToken": key}).status_code; r = api("DELETE", sid, {"deleteToken": key}).status_code
    K[f"the old key, signed out: on its id {n}, on its first id {r}; the post's drawing {the(pid)}"] += 1
    clear(); sql("delete from skribl_reports"); pid = new(); v0 = sid_of(pid); Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": DR}); save(pid); api("POST", v0, {"reason": "spam"}, "/report")
    D[f"Take it down: {[takes_down(t, k) for k, t in queue()]}; the post's drawing {the(pid)}, a stranger plays it {play(sid_of(pid))}"] += 1
    clear(); pid = new(); v0 = sid_of(pid); Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": DR}); save(pid); r = Asks(juno).ask(f"/b/{v0}/delete", {}).status_code
    L[f"Delete of the earlier version: {r}; the post's drawing {the(pid)}; what Kit answered {'there' if one('select 1 from skribl_posts where public_id = ?', v0) else 'GONE'}"] += 1
for t, s in (("posted and changed since", A), ("an old key", K), ("drawn back on, changed, reported from an old page", D), ("drawn back on, changed, deleted by its earlier id", L)): tally(t, s)
bye()
