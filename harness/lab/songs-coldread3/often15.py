"""Part 15 of the suite, the tree as it is, N times, J at once: which rows are ever red, and what the row about one in somebody's hands says each time. often15.py N J [part]"""
import concurrent.futures as cf, os, re, subprocess, sys, time
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/" + os.environ.get("TREE", "coldread")
def one(n):
    env = dict(os.environ, SONGSONCE_ONLY=sys.argv[3] if len(sys.argv) > 3 else "15", DATABASE_URL=os.environ.get("SUITE_PG", "postgresql://postgres@127.0.0.1:5533/postgres"), PYTHONDONTWRITEBYTECODE="1", PATH="/tmp/skribl-venv/bin:" + os.environ["PATH"]); t = time.time()
    r = subprocess.run(["/tmp/skribl-venv/bin/python3", "harness/verify_songsonce.py"], cwd=B, env=env, capture_output=True, text=True, timeout=240); o = r.stdout + r.stderr
    return n, r.returncode, round(time.time() - t), [x[:330] for x in re.findall(r"^.*\[FAIL\].*$", o, re.M)], re.findall(r"in somebody's hands for a moment as its turn comes.*?— (.*)$", o, re.M), re.findall(r"^DIAG.*$", o, re.M)
with cf.ThreadPoolExecutor(int(sys.argv[2])) as ex:
    red = 0
    for n, rc, secs, bad, row, diag in ex.map(one, range(int(sys.argv[1]))): red += rc != 0; print(n + 1, "exit", rc, secs, "s", row, *bad, *diag, sep="\n   ", flush=True)
    print("red", red, "of", sys.argv[1])
