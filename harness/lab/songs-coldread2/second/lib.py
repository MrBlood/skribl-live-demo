"""What the scripts beside it stand on: a copy of the day's site, the button pressed as its page presses it, and every drawing read to the letter."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold2/work")
import pickle, collections
import rig
from rig import *
MINE = COLD + "/mine"
def load(): return pickle.load(open(MINE + "/day.pkl", "rb"))
def copydb(src="cold2_day", label="d"):
    name = f"cold2_{label}_{uuid.uuid4().hex[:6]}"
    for go in range(15):      # (the database's own sweepers are in it now and then)
        try:
            with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c: c.execute(f'create database "{name}" template "{src}"')
            break
        except psycopg.errors.ObjectInUse: time.sleep(1)
    else: raise SystemExit("the template is in use")
    DBS.append(name); nolimits(f"{rig.PG}/{name}"); return f"{rig.PG}/{name}"
def sizes(url):
    """The database, the drawings' table (all of it), its toast, the songs, in MB; and how much its drawings say they are."""
    r = q(url, "select pg_database_size(current_database()), pg_total_relation_size('skribl_posts'), (select pg_relation_size(reltoastrelid) from pg_class where oid = 'skribl_posts'::regclass), pg_total_relation_size('skribl_songs'), (select coalesce(sum(pg_column_size(payload_json)), 0) from skribl_posts)")[0]
    return dict(zip(("database", "table", "toast", "songs", "held"), (round(int(x) / 1e6, 1) for x in r)))
def letters(url):
    """Every drawing's row to the letter, whatever column: {id: md5}"""
    return dict(q(url, "select id, md5(p::text) from skribl_posts p order by id"))
def press(server, boss, songs=True, room=True, log=None, pause=0, stop=None):
    """As running.js: the songs until there is no more, then the room until there is no more. [(what, answer, seconds)]"""
    out, after = [], 0
    while songs and not (stop and stop.is_set()):
        t = time.monotonic(); s, j = boss.post(server, "/running/songs", {"after": after}, timeout=600); out.append(("songs", s, j, round(time.monotonic() - t, 2)))
        if s != 200 or not j.get("ok"): return out
        after = j["after"]
        if not j["more"]: break
    before = None
    while room and not (stop and stop.is_set()):
        t = time.monotonic(); s, j = boss.post(server, "/running/songs", {"tidy": True, "before": before}, timeout=600); out.append(("room", s, j, round(time.monotonic() - t, 2)))
        if s != 200 or not j.get("ok"): return out
        before = j["before"]
        if not j["more"]: break
        if pause: time.sleep(pause)
    return out
def told(out):
    r = [o for o in out if o[0] == "room"]; s = [o for o in out if o[0] == "songs"]
    return f"songs: {len(s)} askings, {sum(o[2].get('moved', 0) for o in s if isinstance(o[2], dict))} moved, left {s[-1][2].get('left') if s else '-'}; room: {len(r)} askings, {sum(o[2].get('written', 0) for o in r if isinstance(o[2], dict))} written, the longest {max([o[3] for o in r] or [0])} s, the last {r[-1][1:3] if r else '-'}"
def card(server, boss):
    s, h, d = boss.get(server, "/running"); t = d.decode(); return re.findall(r"The database holds ([\d.]+ [KMG]B)", t) + re.findall(r"<li><b>([^<]+)</b><span>([^<]+)</span>", t) + re.findall(r'data-songs="(\d+)"', t) + re.findall(r'data-songs-(?:name|meta)>([^<]+)<', t)
