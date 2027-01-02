"""What one break the suite stays green over would do: the line that gives the connection its patience back (room.py, RESET lock_timeout) left out. The room given back once; then twelve saves, each of a post whose row somebody else has for half
a second: how many are refused. TREE=noreset|change"""
from rig import *
for tag, tree in (("change", CHANGE), ("noreset", WORK + "/trees/noreset")):
    url = newdb("imp"); migrate(LIVE, url); b = serve(tree, url, 7330); P = people(LIVE, url, ["boss", "juno"], admin=["boss"]); pid = newpost(b, P["juno"], drawing(1))
    for _ in range(3): P["boss"].post(b, "/running/songs", {"tidy": True})
    said = []
    for i in range(12):
        c = psycopg.connect(url); c.execute("select 1 from social_posts where public_id = %s for update", (pid,)); t = threading.Timer(.5, c.rollback); t.start(); said.append(P["juno"].post(b, f"/p/{pid}/edit", {"payload": drawing(i)})[0]); t.join(); c.close()
    print(tag, {s: said.count(s) for s in set(said)}); b.stop(); dropdb(url)
