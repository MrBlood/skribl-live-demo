"""pub.py: the page's files under short names, the same name for the same file each time"""
import json, os, pathlib, re, shutil
S = pathlib.Path("/tmp/claude-0/s/690668761740/scratchpad"); D, P, M = S / "deck/page", S / "p", S / "deck/names.json"
names = json.load(open(M)) if M.exists() else {}; old = {f.relative_to(P).as_posix(): f.read_bytes() for f in P.rglob("*") if f.is_file()} if P.exists() else {}
for f in sorted((D / "a").iterdir()):
    if f.name not in names: names[f.name] = f"{len(names) + 1}{f.suffix}"
json.dump(names, open(M, "w")); shutil.rmtree(P, ignore_errors=True); (P / "a").mkdir(parents=True)
rx = re.compile("|".join(re.escape(k) for k in sorted(names, key=len, reverse=True)))
for f in sorted(D.rglob("*")):
    if not f.is_file(): continue
    b = f.read_bytes(); r = f.relative_to(D).as_posix(); r = "a/" + names[f.name] if r.startswith("a/") else r
    if f.suffix in (".html", ".js", ".css", ".json"): b = rx.sub(lambda m: names[m.group(0)], b.decode()).encode()
    (P / r).write_bytes(b)
now = {f.relative_to(P).as_posix(): f.read_bytes() for f in P.rglob("*") if f.is_file()}; ch = [k for k in now if old.get(k) != now[k]]; gone = [k for k in old if k not in now]
print(len(now), "files", round(sum(map(len, now.values())) / 1e6, 1), "MB; changed", len(ch), "gone", gone[:9]); json.dump(ch, open(S / "deck/changed.json", "w"))
if len(ch) < 40: print(json.dumps(ch))
