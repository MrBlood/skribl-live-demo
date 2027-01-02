"""My breaks, each alone, in a copy of the tree, and the suite's parts on PostgreSQL (5570): first the quick ones, then, where nothing was noticed, all the others. mutate.py <copy> <list file> -> mine/logs/mut_<copy>.txt"""
import sys, os, subprocess, re, time, json
HERE = "/tmp/claude-0/s/687834978695/scratchpad/reader"; copy, lst = sys.argv[1], sys.argv[2]
ROOT = f"{HERE}/mine/mut/{copy}"; PY = "/tmp/skribl-venv/bin/python3"
MUTS = {}; exec(open(lst).read())
def run(parts, lite=False):
    e = dict(os.environ, SONGSONCE_ONLY=parts, PYTHONDONTWRITEBYTECODE="1")
    if not lite: e["DATABASE_URL"] = "postgresql+psycopg://postgres@127.0.0.1:5570/postgres"
    else: e.pop("DATABASE_URL", None)
    try: r = subprocess.run([PY, "harness/verify_songsonce.py"], cwd=ROOT, env=e, capture_output=True, text=True, timeout=420)
    except subprocess.TimeoutExpired: return "TIMEOUT", ["(the suite never ended)"]
    t = r.stdout + r.stderr; red = re.findall(r"FAIL[^\n]*", t); m = re.findall(r"(\d+)/(\d+) passed", t)
    return (m[-1] if m else ("?", "?")), red or ([] if r.returncode == 0 and m and m[-1][0] == m[-1][1] else [t[-300:]])
out = open(f"{HERE}/mine/logs/mut_{copy}_{os.path.basename(lst)}.txt", "a")
for name, (path, old, new, *first) in MUTS.items():
    f = f"{ROOT}/{path}"; was = open(f).read()
    if was.count(old) != 1: print(f"{name}: NOT APPLIED, {was.count(old)} places", file=out, flush=True); continue
    open(f, "w").write(was.replace(old, new)); t = time.time()
    try:
        red = []
        for parts in ([first[0]] if first else []) + ["6,11,13,16,17,18", "1,2,3,4,5,7,8,9,10,12", "14,15"]:
            n, red = run(parts)
            if red: break
        line = f"{name}: " + (f"noticed by {red[0][:200]}" if red else "*** NOT NOTICED ***") + f" ({round(time.time() - t)} s)"
    finally: open(f, "w").write(was)
    print(line, file=out, flush=True)
print("DONE", file=out, flush=True)
