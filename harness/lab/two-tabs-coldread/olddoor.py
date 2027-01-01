"""One of Juno's drawings in no post, its page (/b/<id>) open in a tab. In another she posts it, and later changes it there. Then Delete, or the eye, in the first tab."""
from kit import *
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind")
for changed in (False, True):
  for answered in (False, True):
    for what in ("delete", "gallery"):
        clear(); sid, _ = loose(juno, "unlisted")
        pid = Asks(juno).post("/posts", {"words": "My old house", "skribl": sid})["post"]
        Asks(zoe).ask(f"/p/{pid}/comments", {"words": "Oh, this one!"})
        if answered: assert Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])}).get("ok")
        if changed: assert save(pid) == 200
        r = Asks(juno).ask(f"/b/{sid}/{what}", {} if what == "delete" else {"gallery": True})
        now = sid_of(pid); d = one("select visibility from skribl_posts where public_id = ?", now)
        print(f"{NAME:12} posted{', drawn back on' if answered else ''}{', then changed' if changed else ''}; {what:7} from the page of when it was in no post: {r.status_code} {(r.get_json() or {}).get('error') or 'ok'} | the post: there, {one('select count(*) from social_comments')[0]} comment, its drawing {d[0] if d else 'GONE'}; a stranger plays it: {play(now)}")
bye()
