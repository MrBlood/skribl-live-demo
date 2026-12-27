import re, collections, statistics, sys
t=open(sys.argv[1]).read(); side=None; g=collections.defaultdict(list)
for l in t.split("\n"):
    m=re.match(r"== (\w) turn",l)
    if m: side=m.group(1); continue
    m=re.match(r"(\w+)\s+warm=(\d) (\w+)\s+ink ([\d.]+|None).*stroke# (\S+) .*html in (\d+) \(([\d.]+) KB\) painted (\d+) ready (\d+|None)",l)
    if m: g[(m[1],m[2],m[3],side)].append((float(m[4]) if m[4]!="None" else None,int(m[6]),int(m[9]) if m[9]!="None" else None, m[7], m[5]))
md=lambda v:(round(statistics.median(v),2) if v else None)
for k in sorted(g):
    v=g[k]; print(f"{k[0]:7}{'again' if k[1]=='1' else 'first':6}{k[2]:5}{k[3]}  first ink {md([x[0] for x in v if x[0]])} {[x[0] for x in v]} by stroke {[x[4] for x in v]} | ready {md([x[2] for x in v if x[2]])} {[x[2] for x in v]} | page {v[0][3]} KB in at {md([x[1] for x in v])}")
