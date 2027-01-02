"""The server as it is really started (its own gunicorn.conf.py, its files made ready, the stand-in beside it): its memory before anybody has come, and after an ordinary few minutes' looking."""
import pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); url = copydb()
e = env_for(url); e.pop("SKRIBL_STAND_IN"); log = open(WORK + "/logs/baseline_server.log", "w"); p = subprocess.Popen([PY, "-m", "gunicorn", "app:app", "-b", "127.0.0.1:7320"], cwd=CHANGE, env=e, stdout=log, stderr=log, start_new_session=True)
class S: port, base = 7320, "http://localhost:7320"
def rss(): return sum(int(next(l for l in open(f"/proc/{w}/status") if l.startswith("VmRSS")).split()[1]) >> 10 for w in subprocess.run(["pgrep", "-P", str(p.pid)], capture_output=True, text=True).stdout.split())
end = time.time() + 120
while time.time() < end:
    try:
        if get(S, "/healthz")[0] == 200: break
    except OSError: time.sleep(.5)
print("as it answers", rss(), "MB"); time.sleep(35); print("half a minute on, the stand-in made ready too", rss(), "MB"); sids = [r[0] for r in q(url, "select public_id from skribl_posts where has_audio limit 20")]
for i in range(60): P["ana"].get(S, "/?feed=everyone"); P["ana"].get(S, "/skribl-pad"); NOBODY.get(S, f"/api/skribls/{sids[i % 20]}", {"Accept-Encoding": "gzip"}) if i < 20 else None
print("after sixty pages and twenty first plays", rss(), "MB"); os.killpg(p.pid, 15); p.wait(20)
