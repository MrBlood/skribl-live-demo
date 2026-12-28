#!/bin/bash
# dress.sh TREE PORT: that tree's server in Blooby's own dress (asked for at localhost), a fresh database
fuser -k $2/tcp >/dev/null 2>&1; sleep .3; cd $1; rm -f /tmp/dress-$2.db
export DATABASE_URL="sqlite:////tmp/dress-$2.db" SECRET_KEY=lab SKRIBL_ALLOW_SQLITE=1 SKRIBL_STAND_IN=0 SKRIBL_RATE_MAX_POSTS=100000 SKRIBL_SOCIAL_HOME_HOSTS=localhost BLOOBY_LOCK=0
/tmp/skribl-venv/bin/python3 -c "from app import app, db; app.app_context().push(); db.create_all()" >/dev/null 2>&1
nohup /tmp/skribl-venv/bin/python3 -m flask --app app run --port $2 --no-reload > /tmp/dress-$2.log 2>&1 &
for i in $(seq 60); do c=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:$2/flip); [ "$c" = 200 ] && break; sleep .4; done; echo "$1 on $2: $c"
