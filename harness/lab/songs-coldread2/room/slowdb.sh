#!/bin/bash
# slowdb.sh fast|slow|stop -- a PostgreSQL of its own on 5544: as fast as this box, or with a tenth of a processor and 256 MB, as Render's Basic $6 has it
BIN=/usr/lib/postgresql/16/bin; D=/var/lib/postgresql/slow; O="-p 5544 -k /tmp -c shared_buffers=64MB -c max_connections=40"
su postgres -c "$BIN/pg_ctl -D $D -m fast -w -t 120 stop > /dev/null 2>&1"
case $1 in
 fast) su postgres -c "$BIN/pg_ctl -D $D -w -l $D.log -o '$O' start > /dev/null" && echo up, fast ;;
 slow) (echo $BASHPID > /sys/fs/cgroup/cpu/slow_pg/tasks; echo $BASHPID > /sys/fs/cgroup/memory/slow_pg/tasks; su postgres -c "$BIN/pg_ctl -D $D -w -t 120 -l $D.log -o '$O' start > /dev/null" && echo up, slow) ;;
esac
