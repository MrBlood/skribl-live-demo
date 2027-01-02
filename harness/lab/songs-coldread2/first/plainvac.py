import pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); url = copydb(); b = serve(CHANGE, url, 7360); at = 0
while True:
    s, j = P["boss"].post(b, "/running/songs", {"after": at}); at = j["after"]
    if not j["more"]: break
size = lambda: q(url, "select pg_database_size(current_database()) >> 20, pg_total_relation_size('skribl_posts') >> 20")[0]
print("moved", size()); t = time.monotonic(); q(url, "vacuum skribl_posts"); print("a plain vacuum (nobody waits for it)", size(), round(time.monotonic() - t, 1), "s")
