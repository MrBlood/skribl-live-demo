"""The small switches on a post (each reads the post, then writes its row without taking it first), pressed as the post is deleted or sent Back to the Studio. Nothing held; a song of SIZE in the drawing."""
from kit import *
from collections import Counter
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
SIZE = int(os.environ.get("SIZE", "1500000")); raw = wav("sw", SIZE)
S = {"who can draw back": lambda p: Asks(juno).ask(f"/p/{p}/drawback-by", {"by": "nobody"}).status_code, "the eye (Gallery)": lambda p: Asks(juno).ask(f"/p/{p}/gallery", {"gallery": False}).status_code}
for act, f in (("Delete", delete), ("Back to your Studio", studio)):
    for name_, g in S.items():
        said = Counter()
        for k in range(14):
            clear(); pid = with_song(raw); s = free([lambda: g(pid), lambda: f(pid)], .12, k); said[(f"the switch {s[0]}", f"{act} {s[1]}")] += 1
        tally(f"NOTHING HELD: {name_}, as the post goes by {act}", said)
# a drawn comment, done and not committed, as the post goes: where is its drawing?
said = Counter()
for k in range(3):
    clear(); pid = new(); s = race(lambda: Asks(zoe).ask(f"/p/{pid}/comments", {"words": "Oh!", "payload": DR}).status_code, lambda: delete(pid), "done")
    said[(f"drawn comment {s[0]}", f"delete {s[1]}", f"comments left {one('select count(*) from social_comments')[0]}", f"Zoe's drawings left up in no place: {len([u for u in up() if u['who'] == zoe[1]])}")] += 1
tally("HELD (done): Zoe's drawn comment, then the post's Delete", said)
bye()
