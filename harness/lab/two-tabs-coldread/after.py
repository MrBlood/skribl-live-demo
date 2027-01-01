"""There before, and still: what is left up, and who can open it or take it back."""
from kit import *
zoe = person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
for k in range(3):
    w = person(f"af{k}", "Af"); s = race(lambda: Asks(w).ask("/posts", {"words": "new", "payload": drawing()}).status_code, lambda: leaves(w), "done")
    left = [u["id"] for u in up() if u["who"] == w[1]]
    print(NAME, "a new post as its maker's account goes:", s, "left up:", len(left), "| a stranger opens it:", [(play(x), app.test_client().get(f"/s/{x}", base_url=BASE).status_code) for x in left])
for k in range(3):
    clear(); pid = new(); s = race(lambda: Asks(zoe).ask(f"/p/{pid}/comments", {"words": "Oh!", "payload": DR}).status_code, lambda: delete(pid), "done")
    left = [u["id"] for u in up() if u["who"] == zoe[1]]
    print(NAME, "a drawn comment as its post goes:", s, "left up:", len(left), "| a stranger opens it:", [(play(x), app.test_client().get(f"/s/{x}", base_url=BASE).status_code) for x in left], "| Zoe deletes it at /b/:", [Asks(zoe).ask(f"/b/{x}/delete", {}).status_code for x in left])
bye()
