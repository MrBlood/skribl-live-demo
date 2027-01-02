import sys, os
HERE = "/tmp/claude-0/s/687834978695/scratchpad/reader"; sys.path.insert(0, HERE); os.chdir(HERE)
from lib import *
import rig
def _webcg():
    """Half a processor and 512 MB, in a group of my own."""
    for g in ("cpu", "memory"):
        with open(f"/sys/fs/cgroup/{g}/{os.environ['WEBCG']}/tasks", "w") as f: f.write(str(os.getpid()))
class Mine(rig.Server):
    """As rig's, of wrapapp (a pool of my saying), or of any tree."""
    def __init__(self, tree, url, port, log=None, threads=8, **more):
        self.port, self.base, self.tree, self.url = port, f"http://localhost:{port}", tree, url
        self.log = open(log or f"{HERE}/mine/logs/web_{port}.log", "w")
        e = env_for(url, **more); e["PYTHONPATH"] = HERE + "/mine"
        self.p = subprocess.Popen([PY, "-m", "gunicorn", "-c", WORK + "/fast.conf.py", "wrapapp:app", "-b", f"127.0.0.1:{port}", "--threads", str(threads), "--log-level", "warning"], cwd=tree, env=e, stdout=self.log, stderr=self.log, start_new_session=True, preexec_fn=_webcg if os.environ.get("WEBCG") else None)
        rig.SERVERS.append(self); end = time.time() + 90
        while time.time() < end:
            try:
                if get(self, "/healthz")[0] in (200, 503): return
            except OSError: time.sleep(.2)
            assert self.p.poll() is None, open(self.log.name).read()[-3000:]
        raise SystemExit("server never answered")
