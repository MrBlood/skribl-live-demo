"""On the slow database: an export of it begun (pg_dump, as a host's own "create export" runs), and the button pressed a second later: what the database holds after, and what the card says."""
import os; os.environ["RIG_PG"] = "postgresql://postgres@127.0.0.1:5562"
from lib import *
P, MADE = load(); boss = P["boss"]; name = f"cold2_o_{uuid.uuid4().hex[:6]}"
with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c: c.execute(f'create database "{name}" template cold2_in strategy file_copy')
DBS.append(name); url = f"{rig.PG}/{name}"; nolimits(url); b = serve(MINE + "/" + os.environ["TREE"] if os.environ.get("TREE") else CHANGE, url, int(os.environ.get("PORT", 7330))); print("before", sizes(url), flush=True)
t0 = time.monotonic(); d = subprocess.Popen(["pg_dump", "-Fc", "-Z6", "-f", MINE + "/dump.out", url]); time.sleep(1.5)
for go in range(3):
    t = time.monotonic(); o = press(b, boss); print(f"pressed ({go + 1}), the export still going {d.poll() is None} -> ", told(o), f"{time.monotonic() - t:.0f} s;", sizes(url), "; the card", [c for c in card(b, boss) if "iv" in str(c) or "MB" == str(c)[-2:]], "; the export still going", d.poll() is None, flush=True)
    if d.poll() is not None: break
d.wait(); print(f"the export took {time.monotonic() - t0:.0f} s"); o = press(b, boss); print("pressed once it was over:", told(o), sizes(url)); os.remove(MINE + "/dump.out"); b.stop(); dropdb(url)
