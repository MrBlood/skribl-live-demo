#!/bin/bash
# The database as the live plan gives it, near enough: a tenth of a processor and 256 MB (Render Basic, $6), on a real disk with fsync. slowpg.sh start|stop
cd /tmp/claude-0/s/828744287579/scratchpad/cold/work
case $1 in
 start) echo $$ > /sys/fs/cgroup/cpu/cold_pg/tasks; echo $$ > /sys/fs/cgroup/memory/cold_pg/tasks; ./ownpg.sh start $PWD/pgown/main 5544 -c max_connections=100 -c shared_buffers=64MB ;;
 stop) ./ownpg.sh stop $PWD/pgown/main ;;
esac
