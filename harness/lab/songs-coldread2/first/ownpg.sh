#!/bin/bash
# A PostgreSQL of this reader's own: ownpg.sh start <folder> <port> [-c x=y ...] | stop <folder>
BIN=/usr/lib/postgresql/16/bin; U="unshare --user --map-user=1000 --map-group=1000"
case $1 in
 start) D=$2; P=$3; shift 3
   [ -d $D/base ] || $U $BIN/initdb -D $D -U postgres -A trust --locale=C.UTF-8 >/dev/null || exit 1
   $U $BIN/pg_ctl -D $D -w -l $D.log -o "-p $P -k /tmp/claude-0/s/828744287579/scratchpad/cold/work $*" start >/dev/null && echo up on $P ;;
 stop) $U $BIN/pg_ctl -D $2 -m ${3:-fast} -w stop ;;
esac
