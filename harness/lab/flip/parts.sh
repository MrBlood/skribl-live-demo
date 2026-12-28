#!/bin/bash
# parts.sh SUITE VAR JOBS PORT part...: a suite's parts, each by itself, JOBS at a time; what each said, briefly
S=/tmp/flip-rig; suite=$1; var=$2; jobs=$3; port=$4; shift 4; mkdir -p $S/parts; cd ${TREE:-/home/user/skribl-live-demo}
printf '%s\n' "$@" | xargs -P $jobs -I{} bash -c "t=\$(date +%s); SKRIBL_BASE=http://127.0.0.1:$port $var={} timeout ${LIMIT:-240} /tmp/skribl-venv/bin/python3 harness/$suite.py > $S/parts/$suite-{}.txt 2>&1; echo \"part {} \$((\$(date +%s)-t))s \$(tail -1 $S/parts/$suite-{}.txt | cut -c1-120)\""
grep -h -A1 "FAIL\]\|NOTE\]\|Traceback\|Error" $(for i in "$@"; do echo $S/parts/$suite-$i.txt; done) | cut -c1-${W:-900}
