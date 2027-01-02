"""The room given back on a disk that fills up as it goes (a backup's transaction open, so nothing let go of is room again; or nothing in the way but very little room at all): what the page is told, whether the database stays up, whether people can post, whether any drawing is changed, and what a press after that does.
python3 full.py <MB free> [hold]"""
import os; os.environ["RIG_PG"] = "postgresql://postgres@127.0.0.1:5563"
from lib import *
import shutil
SMALL = MINE + "/small"; leave = int(sys.argv[1]); held = "hold" in sys.argv
env = dict(os.environ, PGDIR=SMALL + "/pg")
def pg(*a): return subprocess.run([MINE + "/pg.sh", *a], env=env, capture_output=True, text=True)
free = lambda: shutil.disk_usage(SMALL).free >> 20
pg("stop", "x", "immediate"); subprocess.run(["rm", "-rf", SMALL + "/pg", SMALL + "/pg.log", SMALL + "/ballast"])
print(pg("start", "x", "5563", "-c", "max_connections=60", "-c", "max_wal_size=" + os.environ.get("MAXWAL", "64MB"), "-c", "min_wal_size=32MB", "-c", "checkpoint_timeout=" + os.environ.get("CKPT", "30s")).stdout.strip(), "free", free())
subprocess.run(["createdb", "-h", "127.0.0.1", "-p", "5563", "-U", "postgres", "cold2_day"], check=True)
a = subprocess.Popen(["pg_dump", "-Fc", "-Z0", "postgresql://postgres@127.0.0.1:5433/cold2_day"], stdout=subprocess.PIPE); subprocess.run(["pg_restore", "-h", "127.0.0.1", "-p", "5563", "-U", "postgres", "-d", "cold2_day"], stdin=a.stdout, check=True); a.wait()
P, MADE = load(); boss, juno = P["boss"], P["juno"]; url = rig.PG + "/cold2_day"; nolimits(url); b = serve(CHANGE, url, int(os.environ.get("PORT", 7170)))
hold = None
if held: hold = psycopg.connect(url); hold.execute("set transaction isolation level repeatable read"); hold.execute("select count(*) from skribl_posts")
print("moved", told(press(b, boss, room=False)), sizes(url), "free", free()); q(url, "checkpoint"); was = letters(url)
n = free() - leave
with open(SMALL + "/ballast", "wb") as f:
    for _ in range(max(0, n)): f.write(b"\0" * (1 << 20))
print("free as it is pressed", free())
STOP, CODES = threading.Event(), collections.Counter()
def poster():
    i = 0
    while not STOP.is_set():
        i += 1
        try: s = juno.post(b, "/posts", {"words": "now", "payload": drawing(i, 120, photo=jpeg(1, 60))})[0]
        except Exception as e: s = type(e).__name__
        CODES["post", s] += 1; time.sleep(.3)
def reader():
    sids = [r for r in MADE.values()]
    while not STOP.is_set():
        try: s = get(b, "/s/" + random.choice(SIDS) + "/poster?w=s")[0]
        except Exception as e: s = type(e).__name__
        CODES["picture", s] += 1; time.sleep(.1)
SIDS = [r[0] for r in q(url, "select public_id from skribl_posts")]
T = [threading.Thread(target=poster), threading.Thread(target=reader)]; [t.start() for t in T]
for go in range(int(os.environ.get("GOES", 2))):
    o = press(b, boss, songs=False); up = subprocess.run(["pg_isready", "-q", "-h", "127.0.0.1", "-p", "5563"]).returncode == 0
    print(f"pressed ({go + 1}):", [(x[1], str(x[2])[:120], x[3]) for x in o][-2:], "askings", len(o), "; free", free(), "; the database is", "up" if up else "DOWN", flush=True)
    if not up: break
time.sleep(1); STOP.set(); [t.join(30) for t in T]; print({f"{a} {c}": n for (a, c), n in CODES.items()})
L = open(SMALL + "/pg.log", errors="replace").read(); print("the database's log: no space", L.count("No space left"), "; PANIC", L.count("PANIC"), "; in", collections.Counter(re.findall(r"STATEMENT:\s+(.{0,60})", L)).most_common(4))
if hold:
    try: hold.rollback(); hold.close()
    except Exception as e: print("the open one:", type(e).__name__)
os.path.exists(SMALL + "/ballast") and os.remove(SMALL + "/ballast"); up = subprocess.run(["pg_isready", "-q", "-h", "127.0.0.1", "-p", "5563"]).returncode == 0
if not up: print("started again:", pg("start", "x", "5563", "-c", "max_connections=60").stdout.strip())
now = letters(url); print("every drawing there was the same to the letter:", all(now.get(i) == v for i, v in was.items()), "; free", free()); o = press(b, boss, songs=False); print("and with room again, pressed:", told(o), sizes(url)); b.stop(); pg("stop", "x")
