"""A play whose song's move fails half way, in each way a database can fail (a trigger on the songs' table that raises it, or sleeps while the connection is ended): what the one who pressed Play is given, what is left, whether the next
request on that server is well, and whether the next play moves it. Then the same as the drawing's row is written."""
import hashlib
from rig import *
url = newdb("half"); migrate(LIVE, url); a = serve(LIVE, url, 7160); b = serve(CHANGE, url, 7161, SKRIBL_TRUSTED_PROXIES=1)
P = people(LIVE, url, ["boss", "juno"], admin=["boss"]); juno, boss = P["juno"], P["boss"]
raws = iter(range(1000))
def older(n=300_000):
    r = wav(f"half {next(raws)}", n); pid = newpost(a, juno, drawing(3, music=tune(r)), "x"); return pid, sid_of(url, pid), r
def has(d, r):
    try: return json.loads(d)["skribl"]["frames"][0]["music"]["data"] == url_of(r)
    except (ValueError, KeyError): return d[:120]
def inside(sid): return "data:audio" in json.dumps(q(url, "select payload_json from skribl_posts where public_id = %s", sid)[0][0])
def trig(table, body, when="insert"):
    q(url, "drop trigger if exists t_half on skribl_songs"); q(url, "drop trigger if exists t_half on skribl_posts"); q(url, "drop trigger if exists t_half on skribl_post_media")
    if body:
        q(url, "create or replace function f_half() returns trigger language plpgsql as $$ begin " + body + " return new; end $$"); q(url, f"create trigger t_half before {when} on {table} for each row execute function f_half()")
CODES = {"disk full": "53100", "out of memory": "53200", "cancelled (a statement's time is up)": "57014", "a deadlock": "40P01", "a serialization failure": "40001", "no room for more locks": "53200", "a unique violation": "23505", "a check": "23514", "too long a value": "22001",
         "read only": "25006", "internal error": "XX000", "data corrupted": "XX001", "not allowed": "42501"}
for table, when in (("skribl_songs", "insert"), ("skribl_post_media", "insert"), ("skribl_posts", "update of payload_json")):
    for name, code in CODES.items():
        pid, sid, r = older(60_000); trig(table, f"raise exception using errcode = '{code}', message = 'made to fail';", when)
        s, h, d = NOBODY.get(b, f"/api/skribls/{sid}", far()); first = (s, has(d, r), inside(sid)); views = q(url, "select views_total from skribl_posts where public_id = %s", sid)[0][0]
        s2 = get(b, "/healthz")[0], juno.get(b, "/")[0]; trig(table, None); s, h, d = NOBODY.get(b, f"/api/skribls/{sid}", far()); then = (s, has(d, r), inside(sid))
        ok = first == (200, True, True) and then == (200, True, False) and s2 == (200, 200) and views == 1
        print("ok " if ok else "NOT", f"{table:18} {name:38}", "" if ok else (first, "play counted", views, "others", s2, "then", then))
# the connection itself ended in the middle
for table, when in (("skribl_songs", "insert"), ("skribl_posts", "update of payload_json")):
    for how in ("terminate", "cancel"):
        pid, sid, r = older(60_000); trig(table, "perform pg_sleep(1.5);", when); out = {}
        t = threading.Thread(target=lambda: out.update(r=NOBODY.get(b, f"/api/skribls/{sid}", far()))); t.start(); time.sleep(.7)
        n = q(url, f"select pg_{how}_backend(pid) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and wait_event = 'PgSleep'"); t.join(20)
        s, h, d = out["r"]; trig(table, None); print(f"the connection {how}ed as {table} is written ({n}): the play answered", s, has(d, r), "inside still", inside(sid), "others", get(b, "/healthz")[0], juno.get(b, "/")[0], "then", NOBODY.get(b, f"/api/skribls/{sid}", far())[0], inside(sid), "counted", q(url, "select views_total from skribl_posts where public_id = %s", sid)[0][0])
# ...and on what is live, a connection ended as its play is counted
pid, sid, r = older(60_000); out = {}; q(url, "create or replace function f_half() returns trigger language plpgsql as $$ begin perform pg_sleep(1.5); return new; end $$"); q(url, "create trigger t_v before insert on skribl_views for each row execute function f_half()")
t = threading.Thread(target=lambda: out.update(r=NOBODY.get(a, f"/api/skribls/{sid}", far()))); t.start(); time.sleep(.7); q(url, "select pg_terminate_backend(pid) from pg_stat_activity where datname = current_database() and pid <> pg_backend_pid() and wait_event = 'PgSleep'"); t.join(20); print("live, its connection ended as the play is counted:", out["r"][0], out["r"][2][:80]); q(url, "drop trigger t_v on skribl_views")
# the patience of every connection afterwards
print("orphans", len(orphans(url)), "dangling", len(dangling(url)))
print(open(b.log.name).read()[-1500:])
