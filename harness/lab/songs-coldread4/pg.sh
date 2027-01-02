#!/bin/bash
# pg.sh start <name> <port> [slow] [-c x=y ...] | stop <name> [mode]: a PostgreSQL 16 of this (third) reader's own. "slow": a tenth of a processor and 256 MB.
BIN=/usr/lib/postgresql/16/bin; HERE=/tmp/claude-0/s/369627140072/scratchpad/coldread4-scripts; U="unshare --user --map-user=1000 --map-group=1000"
case $1 in
 start) N=$2; P=$3; shift 3; D=${PGDIR:-$HERE/pg/$N}; mkdir -p $D; chmod 700 $D
   if [ "$1" = slow ]; then shift; for g in cpu memory; do mkdir -p /sys/fs/cgroup/$g/cold4_pg; done
     echo 100000 > /sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_period_us; echo 10000 > /sys/fs/cgroup/cpu/cold4_pg/cpu.cfs_quota_us; echo 268435456 > /sys/fs/cgroup/memory/cold4_pg/memory.limit_in_bytes
     SLOW=1; fi
   [ -d $D/base ] || $U $BIN/initdb -D $D -U postgres -A trust --locale=C.UTF-8 >/dev/null || exit 1
   [ -n "$SLOW" ] && { echo $BASHPID > /sys/fs/cgroup/cpu/cold4_pg/tasks; echo $BASHPID > /sys/fs/cgroup/memory/cold4_pg/tasks; }
   $U $BIN/pg_ctl -D $D -w -t 120 -l $D.log -o "-p $P -k $HERE $*" start >/dev/null && echo up on $P ${SLOW:+slow}, pid $(head -1 $D/postmaster.pid) ;;
 stop) D=${PGDIR:-$HERE/pg/$2}; $U $BIN/pg_ctl -D $D -m ${3:-fast} -w -t 120 stop ;;
esac
