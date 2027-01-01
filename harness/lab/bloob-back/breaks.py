"""Each break made in a tree of its own, its parts run, and which rows went red: run.py <worker> <of>"""
import json, os, pathlib, subprocess, sys
S = pathlib.Path('/tmp/claude-0/s/642407649465/scratchpad/breaks')
REPO = '/home/user/skribl-live-demo'
me, of = int(sys.argv[1]), int(sys.argv[2])
SUITE, VAR = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ('verify_bloobback.py', 'BLOOBBACK_ONLY')
listed = json.load(open(sys.argv[5] if len(sys.argv) > 5 else S / 'list.json'))
tree = S / f'tree{me}'
if not tree.exists():
    subprocess.run(['git', '-C', REPO, 'worktree', 'add', '-q', '--detach', str(tree), 'HEAD'], check=True)
subprocess.run(['git', '-C', str(tree), 'checkout', '-q', '--detach', subprocess.run(['git', '-C', REPO, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()], check=True)
for n, b in enumerate(listed):
    if n % of != me:
        continue
    subprocess.run(['git', '-C', str(tree), 'checkout', '-q', '--', '.'], check=True)
    ok = True
    for path, old, new in b['edits']:
        p = tree / path
        s = p.read_text()
        if s.count(old) != 1:
            print(f"{b['name']}: NOT MADE ({s.count(old)} of {old[:60]!r} in {path})", flush=True)
            ok = False
            break
        p.write_text(s.replace(old, new))
    if not ok:
        continue
    env = dict(os.environ, **{VAR: b['parts']})
    r = subprocess.run(['/tmp/skribl-venv/bin/python3', str(tree / 'harness' / SUITE)], cwd=tree, env=env, capture_output=True, text=True, timeout=300)
    red = [l.strip()[7:].split('  \u2014 ')[0][:150] for l in r.stdout.splitlines() if '[FAIL]' in l]
    last = [l for l in r.stdout.splitlines() if 'passed' in l][-1:]
    print(f"{b['name']}: {'GREEN, NOT CAUGHT' if not red else 'red'} {last[0][:12] if last else r.stderr[-300:]}", *['\n      ' + x for x in red], flush=True)
subprocess.run(['git', '-C', str(tree), 'checkout', '-q', '--', '.'], check=True)
