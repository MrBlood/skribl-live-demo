#!/bin/bash
R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# ab.sh TREE_A TREE_B "JOURNEYS" "WARM" RUNS OUT : two trees over the same practice site, in turns, slow phone, HTTP/2
S=${SPEED:-/tmp/speed}
for p in 5002 5003 5443 5444; do fuser -k $p/tcp >/dev/null 2>&1; done; sleep 1
setsid $R/serve.sh $1 $S/site 5002 > $S/site/a.log 2>&1 & 
setsid $R/serve.sh $2 $S/site 5003 > $S/site/b.log 2>&1 &
setsid $R/front.sh 5002 5443 > $S/h2a.log 2>&1 &
setsid $R/front.sh 5003 5444 > $S/h2b.log 2>&1 &
for i in $(seq 60); do curl -sk -o /dev/null https://localhost:5443/healthz && curl -sk -o /dev/null https://localhost:5444/healthz && break; sleep 0.5; done
for u in /skribl-pad /flip /; do curl -sk -o /dev/null https://localhost:5443$u; curl -sk -o /dev/null https://localhost:5444$u; done
cd $R; : > $6
for r in $(seq $5); do for x in 5443:A 5444:B; do
  echo "== ${x#*:} turn $r" >> $6
  JOURNEYS="$3" KINDS=${KINDS:-slow} WARM="$4" OUT=$6.$r.${x#*:}.json /tmp/skribl-venv/bin/python3 where.py $S/site/STATE.json https://localhost:${x%%:*} 1 >> $6 2>&1
done; done
for p in 5002 5003 5443 5444; do fuser -k $p/tcp >/dev/null 2>&1; done
echo DONE >> $6
