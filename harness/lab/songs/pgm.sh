#!/bin/bash
# pgm.sh start <name> <port> [slow|mem] [-c x=y ...] | stop <name> [mode] : as pg.sh, each slow one in a cgroup of its own, reader_pg_<name>
BIN=/usr/lib/postgresql/16/bin; HERE=/tmp/claude-0/s/687834978695/scratchpad/reader/mine; U="unshare --user --map-user=1000 --map-group=1000"
case $1 in
 start) N=$2; P=$3; shift 3; D=${PGDIR:-$HERE/pg/$N}; mkdir -p $D; chmod 700 $D; G=reader_pg_$N
   if [ "$1" = slow ]; then shift; for g in cpu memory; do mkdir -p /sys/fs/cgroup/$g/$G; done
     echo 100000 > /sys/fs/cgroup/cpu/$G/cpu.cfs_period_us; echo ${QUOTA:-10000} > /sys/fs/cgroup/cpu/$G/cpu.cfs_quota_us; echo ${MEMB:-268435456} > /sys/fs/cgroup/memory/$G/memory.limit_in_bytes; SLOW=1; fi
   [ -d $D/base ] || $U $BIN/initdb -D $D -U postgres -A trust --locale=en_US.UTF-8 >/dev/null || exit 1
   [ -n "$SLOW" ] && { echo $BASHPID > /sys/fs/cgroup/cpu/$G/tasks; echo $BASHPID > /sys/fs/cgroup/memory/$G/tasks; }
   $U $BIN/pg_ctl -D $D -w -t 120 -l $D.log -o "-p $P -k $HERE $*" start >/dev/null && echo up on $P ${SLOW:+slow}, pid $(head -1 $D/postmaster.pid) ;;
 stop) D=${PGDIR:-$HERE/pg/$2}; $U $BIN/pg_ctl -D $D -m ${3:-fast} -w -t 120 stop ;;
esac
