"""Juno sends a post with a 6 MB song Back to her Studio; within a quarter of a second Zoe changes the words of her quote of it."""
from kit import *
from collections import Counter
zoe = person("zoe", "Zoe Lind"); raw = wav("eq", 6_000_000); said, slow = Counter(), []
for k in range(14):
    clear(); a = with_song(raw); b = Asks(zoe).post("/posts", {"words": "Look", "quote": a})["post"]; t = {}
    def z():
        time.sleep(random.Random(k).uniform(.02, .25)); x = time.time(); r = Asks(zoe).ask(f"/p/{b}/edit", {"words": "Look at this"}).status_code; slow.append(time.time() - x); return r
    s = free([lambda: studio(a), z], .001, k); said[f"Juno {s[0]}, Zoe {s[1]}; her words now: {(one('select words from social_posts where public_id = ?', b) or ['-'])[0]}; Juno's post {'there' if one('select 1 from social_posts where public_id = ?', a) else 'gone'}"] += 1
tally(f"Zoe waited at most {max(slow):.1f} s", said); bye()
