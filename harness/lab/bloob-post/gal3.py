import os, sys, sqlite3, datetime
S = "/tmp/claude-0/s/008126436390/scratchpad"; os.environ["SITE"] = S + "/filmsite"; sys.path[:0] = [S]
from kit import *
DB = S + "/filmsite/site.db"
def rows():
    c = sqlite3.connect(DB); return c.execute("select p.id, p.public_id, q.handle, s.title, b.front, s.ground, b.doc_json, p.gallery_hidden_at from social_posts p join social_people q on q.id=p.person_id join skribl_posts s on s.public_id=p.skribl_id left join skribl_post_bloobs b on b.post_id=s.id order by p.id desc").fetchall()
def order(ids, hide):
    c = sqlite3.connect(DB, timeout=20); t = datetime.datetime.utcnow() - datetime.timedelta(minutes=3)
    for i, k in enumerate(ids): c.execute("update social_posts set created_at=?, gallery_hidden_at=null where id=?", ((t - datetime.timedelta(minutes=7 * i)).strftime("%Y-%m-%d %H:%M:%S.%f"), k))
    for k in hide: c.execute("update social_posts set gallery_hidden_at=created_at where id=?", (k,))
    c.commit(); c.close()
if __name__ == "__main__":
    for r in rows(): print(r[0], r[1], r[2], repr((r[3] or "")[:26]), r[4], r[5], (r[6] or "")[:0], bool(r[7]), '"comes": "evening"' in (r[6] or ""))
