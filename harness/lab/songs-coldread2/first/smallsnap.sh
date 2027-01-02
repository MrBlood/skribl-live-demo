#!/bin/bash
# The small disk's database as it is once every song has moved and before the room is given back, kept to be put back for each go.
cd /tmp/claude-0/s/828744287579/scratchpad/cold/work
OPT="-c max_connections=100 -c max_wal_size=${MAXWAL:-128MB} -c min_wal_size=32MB -c checkpoint_timeout=30s"
./ownpg.sh stop $PWD/small/pg immediate >/dev/null 2>&1; rm -rf small/pg small/ballast small/pg.log; mkdir -p small/pg; chmod 700 small/pg
./ownpg.sh start $PWD/small/pg 5545 $OPT && createdb -h 127.0.0.1 -p 5545 -U postgres cold_day && pg_restore -h 127.0.0.1 -p 5545 -U postgres -d cold_day pgown/day.dump
RIG_PG=postgresql://postgres@127.0.0.1:5545 /tmp/skribl-venv/bin/python3 - <<'PY'
import pickle
from rig import *
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); url = PG + "/cold_day"; nolimits(url); b = serve(CHANGE, url, 7171); at = 0
while True:
    s, j = P["boss"].post(b, "/running/songs", {"after": at}); at = j["after"]
    if not j["more"]: break
print(j, q(url, "select pg_database_size('cold_day') >> 20, pg_total_relation_size('skribl_posts') >> 20"))
q(url, "checkpoint")
PY
./ownpg.sh stop $PWD/small/pg >/dev/null; rm -rf pgown/snap; cp -a small/pg pgown/snap; du -sh pgown/snap
