#!/bin/bash
# killtree.sh PID: that process and every one under it, by number
all=($1); i=0
while [ $i -lt ${#all[@]} ]; do for c in $(ps -o pid= --ppid ${all[$i]}); do all+=($c); done; i=$((i+1)); done
echo "stopping ${#all[@]}"; kill ${all[@]} 2>/dev/null; sleep 1; kill -9 ${all[@]} 2>/dev/null; true
