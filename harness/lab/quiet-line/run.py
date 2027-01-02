"""run.py N K: the Kth of N shares of the breaks, each made in a worktree of its own (qb<K>), its part asked, and put back. Prints what each turned red."""
import sys, subprocess, os, re
S = "/tmp/claude-0/s/687834978695/scratchpad/qbrk"; sys.path.insert(0, S); from list import B
n, k = int(sys.argv[1]), int(sys.argv[2]); T = f"/home/user/qb{k}"; only = sys.argv[3:]
if not os.path.isdir(T): subprocess.run(["git", "worktree", "add", "-q", "--detach", T, "cal/quiet-home"], cwd="/home/user/quiet", check=True)
else: subprocess.run(["git", "checkout", "-q", "--detach", "cal/quiet-home"], cwd=T, check=True)
for i, (name, f, a, z, (suite, env)) in enumerate(B):
    if i % n != k or only and str(i) not in only: continue
    p = f"{T}/{f}"; was = open(p).read()
    if was.count(a) != 1: print(f"{i} NOT MADE ({was.count(a)}) {name}", flush=True); continue
    open(p, "w").write(was.replace(a, z))
    try:
        r = subprocess.run(["/tmp/skribl-venv/bin/python3", f"{T}/harness/{suite}"], cwd=T, env={**os.environ, **env, "PATH": "/tmp/skribl-venv/bin:" + os.environ["PATH"]}, capture_output=True, text=True, timeout=420); out = r.stdout
    except subprocess.TimeoutExpired as e: out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "") + "\n  [FAIL] took too long"
    open(p, "w").write(was); red = re.findall(r"\[FAIL\] (.*?)(?:  —|\n)", out); print(f"{i} {'red  ' if red else 'GREEN'} {name}: " + " | ".join(v[:90] for v in red[:3]) + (f" (+{len(red) - 3})" if len(red) > 3 else ""), flush=True)
