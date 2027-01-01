"""Somebody with a page open from before the change reports the drawing (Skribl's own player: /api/skribls/<id>/report); the admin's queue as the page makes it, and its own Take it down."""
from kit import *
import social.reports as rep
kit = person("kit", "Kit Vale")
def stranger():
    c = app.test_client(); t = re.search(r"skribl_csrf=([^;]+)", " ".join(c.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
    return lambda verb, sid, body, path="": c.open(f"/api/skribls/{sid}{path}", method=verb, json=body, headers={"X-Skribl-CSRF": t}, base_url=BASE, environ_base=addr()).status_code
def queue():
    a = Asks(owner); h = a.page("/reports"); kinds = re.findall(r'name="kind"[^>]*value="(\w+)"|value="(\w+)"[^>]*name="kind"', h); targets = re.findall(r'name="target"[^>]*value="([^"]+)"|value="([^"]+)"[^>]*name="target"', h)
    return sorted({(k[0] or k[1], t[0] or t[1]) for k, t in zip(kinds, targets)})
for answered in (False, True):
    clear(); sql("delete from skribl_reports"); pid = new(); v0 = sid_of(pid)
    if answered: assert Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])}).get("ok")
    assert save(pid) == 200; v1 = sid_of(pid)
    r = stranger()("POST", v0, {"reason": "spam"}, "/report"); q = queue()
    said = [takes_down(t, k) for k, t in q]
    names = {v0: "the drawing as it was", v1: "the drawing as it is", pid: "the post"}
    print(f"{NAME:12} {'somebody drew back on it' if answered else 'nobody drew back on it  '} report {r}; the admin's cards: {[(k, names.get(t, t)) for k, t in q]}; Take it down: {said} | the post: taken down {bool(one('select taken_down_at is not null from social_posts where public_id = ?', pid)[0])}, its drawing {one('select visibility from skribl_posts where public_id = ?', v1)[0]}, a stranger plays it {play(v1)}")
bye()
