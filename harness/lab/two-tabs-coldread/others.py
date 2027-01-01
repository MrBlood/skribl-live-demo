"""What other people press on a post while its maker saves a change, deletes it, or sends it back: held (the maker's done and not committed): does anybody wait, and what are they told? And free."""
from kit import *
from collections import Counter
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind")
DRAWN = lambda: drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
WHO = {"heart": lambda p: Asks(zoe).ask(f"/p/{p}/like", {"like": True, "on": True, "liked": True}).status_code,
       "comment": lambda p: Asks(zoe).ask(f"/p/{p}/comments", {"words": "Oh!"}).status_code,
       "drawn comment": lambda p: Asks(zoe).ask(f"/p/{p}/comments", {"words": "Oh!", "payload": DRAWN()}).status_code,
       "quote": lambda p: Asks(zoe).ask("/posts", {"words": "Look", "quote": p}).status_code,
       "page": lambda p: app.test_client().get(f"/p/{p}", base_url=BASE, environ_base=addr()).status_code}
for it, f in (("save", save), ("save words", lambda p: Asks(juno).ask(f"/p/{p}/edit", {"words": "W"}).status_code)):
    for name_, g in WHO.items():
        clear(); pid = new(); t = {}
        def timed():
            a = time.time(); r = g(pid); t["s"] = time.time() - a; t["w"] = stop_.go.is_set(); return r
        stop_ = Stop("done")
        def first():
            HELD.at = stop_
            try: return f(pid)
            finally: HELD.at = None; stop_.there.set()
        th = threading.Thread(target=first); th.start(); stop_.there.wait(10)
        o = threading.Thread(target=timed); o.start(); o.join(2.5); waited = o.is_alive(); stop_.go.set(); th.join(20); o.join(20)
        print(f"{NAME:12} HELD, the {it} done and not committed: a {name_} {'WAITS for it' if waited else 'waits for nobody'}")
# the original's maker hides a draw-back / turns a quote out, as its own maker deletes it; nothing held
def shown(p): return Asks(juno).ask(f"/p/{p}/shown", {"shown": False}).status_code
def gallery(p): return Asks(kit).ask(f"/p/{p}/gallery", {"gallery": False}).status_code
for title, act in (("Juno hides Kit's draw-back from her post as Kit deletes it", shown), ("Kit's own eye, as Kit deletes it in another tab", gallery)):
    said = Counter()
    for k in range(40):
        clear(); pid = new(); b = Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": DRAWN()})["post"]
        s = free([lambda: act(b), lambda: delete(b, kit)], .025, k); said[(f"the eye {s[0]}", f"the delete {s[1]}")] += 1
    tally("NOTHING HELD: " + title, said)
# a drawn comment beside the post's delete: is its drawing left up in nobody's place?
said = Counter()
for k in range(40):
    clear(); pid = new(); s = free([lambda: WHO["drawn comment"](pid), lambda: delete(pid)], .025, k)
    said[(f"drawn comment {s[0]}", f"delete {s[1]}", f"drawings left: {len(up())}")] += 1
tally("NOTHING HELD: Zoe's drawn comment as the post goes", said)
bye()
