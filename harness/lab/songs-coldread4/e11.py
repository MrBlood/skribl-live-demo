"""HOW MUCH DISK THE WHOLE BUTTON WANTS AS IT GOES, on a site about live's size (70 songs of 1.7 MB inside, 105 MB of other drawings): the database, and PostgreSQL's own log beside it, every tenth of a second."""
from base import *
port = 7520; u = fresh("disk"); P = people(CHANGE, u, ["boss", "juno"], admin=["boss"]); a = serve(CHANGE, u, port, SKRIBL_SONGS_ONCE=0); S_ = [wav(f"s {i}", 1_700_000) for i in range(18)]
from concurrent.futures import ThreadPoolExecutor
r = random.Random(1); bulk(u, [r.choice([5_000, 60_000, 300_000, 900_000, 1_500_000]) for _ in range(95)])
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i: newpost(a, P["juno"], drawing(f"c {i}", 300, music=tune(S_[i % len(S_)])), "x"), range(70)))
bulk(u, [r.choice([5_000, 60_000, 300_000, 900_000, 1_500_000]) for _ in range(95)]); a.stop(); q(u, "checkpoint"); q(u, "select pg_switch_wal()"); q(u, "checkpoint"); stop, seen = threading.Event(), []
def watch():
    with psycopg.connect(u, autocommit=True) as c:
        while not stop.is_set(): seen.append(c.execute("select pg_database_size(current_database()), (select sum(size) from pg_ls_waldir()), pg_current_wal_lsn() - '0/0'").fetchone()); time.sleep(.1)
b = serve(CHANGE, u, port); z = sizes(u); t = threading.Thread(target=watch); t.start(); time.sleep(.3); o = press(b, P["boss"]); stop.set(); t.join(); m = lambda x: round(int(x) / 1e6)
print("before", z, "\nsongs", sum(1 for x in o if x[0] == "songs"), "askings, room", [(x[2]["written"], x[2]["waits"], x[3]) for x in o if x[0] == "room"], "\nafter", sizes(u)); print("the database at its most", m(max(s[0] for s in seen)), "MB, from", m(seen[0][0]), "; its log's folder from", m(seen[0][1]), "to", m(max(s[1] for s in seen)), "MB; both together from", m(seen[0][0] + seen[0][1]), "to", m(max(s[0] + s[1] for s in seen)), "; written to the log", m(seen[-1][2] - seen[0][2]), "MB; max_wal_size", q(u, "show max_wal_size")[0][0]); b.stop(); dropdb(u)
