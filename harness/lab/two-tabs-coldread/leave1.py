"""Somebody deletes their account; in another tab one of their drawings in no post is deleted the same moment. And a change saved; a new post; back to the Studio."""
from kit import *
n = 0
def person_(): 
    global n; n += 1
    return person(f"lv{n}", f"Lv {n}")
# held: the loose drawing's delete done and not committed, then the account's; and the account's page having read the list
for when in ("done",):
    said = collections.Counter()
    for _ in range(3):
        w = person_(); sids = [loose(w)[0] for _ in range(3)]
        s = race(lambda: Asks(w).ask(f"/b/{sids[1]}/delete", {}).status_code, lambda: leaves(w), when)
        said[(f"delete {s[0]}", f"account {s[1]}", f"person there: {bool(one('select 1 from social_people where id = ?', w[0]))}", f"drawings left {len([u for u in up() if u['who'] == w[1]])}")] += 1
    tally("HELD: a drawing's delete done and not committed, then the account", said)
# nothing held
for title, act, mk in (("a drawing in no post deleted by its page", lambda w, x: Asks(w).ask(f"/b/{x}/delete", {}).status_code, lambda w: [loose(w)[0] for _ in range(6)][3]),
                       ("a change saved to a post", lambda w, x: save(x, w), lambda w: [new(who=w) for _ in range(3)][1]),
                       ("a post deleted", lambda w, x: delete(x, w), lambda w: [new(who=w) for _ in range(3)][1]),
                       ("a post back to the Studio", lambda w, x: studio(x, w), lambda w: [new(who=w) for _ in range(3)][1]),
                       ("a new post", lambda w, x: Asks(w).ask("/posts", {"words": "new", "payload": drawing()}).status_code, lambda w: new(who=w))):
    said = collections.Counter(); t0 = time.time(); k = 0
    while time.time() - t0 < float(os.environ.get("SEC", "7")):
        k += 1; w = person_(); x = mk(w)
        s = free([lambda: leaves(w), lambda: act(w, x)], .04, k)
        there = bool(one("select 1 from social_people where id = ?", w[0])); left = [u for u in up() if u["who"] == w[1]]
        said[(f"account {s[0]}", f"the other {s[1]}", f"person there: {there}", "" if there else f"DRAWINGS LEFT UP: {len(left)} ({left[0]['seen']})" if left else "nothing left", "" if there else f"drafts left: {one('select count(*) from skribl_drafts where user_id = ?', w[1])[0]}")] += 1
    tally(f"NOTHING HELD: the account, and {title} ({k} goes)", said)
bye()
