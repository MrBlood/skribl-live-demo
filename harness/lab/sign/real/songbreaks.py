import os, re, subprocess, sys, time, shutil
S="/tmp/claude-0/s/369627140072/scratchpad/songs"; W=sys.argv[1]; T=f"/tmp/claude-0/s/369627140072/scratchpad/sbrk{W}"
R,J,V="skribl/room.py","social/static/running.js","harness/verify_songsonce.py"
B=[("a drawing with nowhere to go is asked for all the same",R,"    return empty * 12 < held or empty <= most\n","    return empty * 12 < held\n",15),
("nothing finds out that what was let go of is stuck",R,"        if int(s.execute(dead).scalar() or 0) < STUCK:\n","        if True:\n",15),
("the first go is as large as any",R,"(1_000_000 if first else min(16_000_000, max(1_000_000, empty // 8)))","min(16_000_000, max(1_000_000, empty // 8))",15),
("all that is empty is said to be there to give",R,"0 if dialect != \"postgresql\" or _near(empty, held, most) else empty","0 if dialect != \"postgresql\" else empty",15),
("asked again though it waits",J,"if (j.still && !j.waits && ++goes < 3)","if (j.still && ++goes < 3)",14),
("asked only once",J,"if (j.still && !j.waits && ++goes < 3) { tidy(null); return; }","",14),
("the next press gets fewer",J,"      goes = 0;\n      return again()","      return again()",14),
("the database is blamed for what is only as near as it comes",J,"(j.waits ? 'The database had '","(1 ? 'The database had '",14),
("the first sweep isn't asked what it left",R,"        if not _sweep() or _stuck(s, commit):","        if not _sweep():",15)]
only=[int(v) for v in sys.argv[2].split(",")] if len(sys.argv)>2 else None
for i,(what,f,a,b,part) in enumerate(B):
    if only and i not in only: continue
    if not only and i%2!=(W=="B"): continue
    shutil.copy(f"{S}/{V}",f"{T}/{V}"); src=open(f"{S}/{f}").read()
    if src.count(a)!=1: print("??",src.count(a),what,flush=True); continue
    open(f"{T}/{f}","w").write(src.replace(a,b)); t=time.time()
    try: r=subprocess.run(["/tmp/skribl-venv/bin/python3",V],cwd=T,env={**os.environ,"SONGSONCE_ONLY":str(part)},capture_output=True,text=True,timeout=200); out=r.stdout+r.stderr
    except subprocess.TimeoutExpired: out="[FAIL] timeout"
    open(f"{T}/{f}","w").write(src)
    red=[re.sub(r"\s+—.*","",x).strip()[7:130] for x in out.splitlines() if "[FAIL]" in x]; print("RED  " if red else "GREEN",i,what,"<-",red[:2],f"({time.time()-t:.0f}s)",flush=True)
print("done")
