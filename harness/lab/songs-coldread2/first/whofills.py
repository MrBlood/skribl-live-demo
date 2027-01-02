"""Once every song has moved and the table has had a plain vacuum: who fills the room that is empty? Ten new drawings with a photo; then ten with a song nobody has; the database before and after each."""
import pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); url = copydb(); b = serve(CHANGE, url, 7450); at = 0
while True:
    s, j = P["boss"].post(b, "/running/songs", {"after": at}); at = j["after"]
    if not j["more"]: break
q(url, "vacuum skribl_posts"); size = lambda: q(url, "select pg_database_size(current_database()) >> 20, pg_total_relation_size('skribl_posts') >> 20, pg_total_relation_size('skribl_songs') >> 20")[0]
print("moved, and a plain vacuum: whole, drawings, songs (MB)", size())
for i in range(10): newpost(b, P["ana"], drawing(i, 300, photo=jpeg(900 + i, 1300)))
print("ten new drawings with a photo of 1.3 MB each         ", size())
for i in range(10): newpost(b, P["ana"], drawing(i, 300, music=tune(wav(f"fills {i}", 2_200_000))))
print("ten new drawings with a new song of 2.2 MB each      ", size())
