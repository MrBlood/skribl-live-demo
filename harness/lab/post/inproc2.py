"""Breaks of code an in-process suite reads, each in a worktree of HEAD, only the parts named for it: inproc2.py REPO SUITE VAR BREAKS.py [JOBS] [only...]
BREAKS.py: a list B of (name, file, old, new, "parts")."""
import concurrent.futures as cf, os, re, runpy, subprocess, sys, tempfile
repo, suite, var, spec = sys.argv[1:5]; jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 4; only = sys.argv[6:]
B = [b for b in runpy.run_path(spec)["B"] if not only or b[0] in only]; top = tempfile.mkdtemp(prefix="inproc-", dir=os.path.dirname(repo))
def one(k):
    name, f, a, b, parts = B[k]; w = os.path.join(top, name)
    subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "--detach", w, "HEAD"], check=True, capture_output=True)
    try:
        for f_, a_, b_ in ([(f, a, b)] if isinstance(f, str) else f):
            p = os.path.join(w, f_); s = open(p, encoding="utf-8").read()
            if s.count(a_) != 1: return name, f"DID NOT APPLY ({s.count(a_)})"
            open(p, "w", encoding="utf-8").write(s.replace(a_, b_))
        open(os.path.join(w, suite), "w").write(open(os.path.join(repo, suite)).read())
        try: r = subprocess.run([sys.executable, suite], cwd=w, capture_output=True, text=True, timeout=300, env=dict(os.environ, **{var: parts}))
        except subprocess.TimeoutExpired: return name, "TIMED OUT (red)"
        reds = [l.strip()[7:120] for l in r.stdout.splitlines() if l.strip().startswith("[FAIL]")]
        s = next((l for l in r.stdout.splitlines() if re.match(r"\d+/\d+ passed", l)), "no summary: " + r.stderr[-200:])
        return name, s.split("  FAIL")[0] + "; red: " + (" | ".join(reds) or "NONE")
    finally:
        subprocess.run(["git", "-C", repo, "worktree", "remove", "--force", w], capture_output=True)
with cf.ThreadPoolExecutor(jobs) as ex:
    for n, s in ex.map(one, range(len(B))): print(f"{n:<22}{s}"[:330], flush=True)
