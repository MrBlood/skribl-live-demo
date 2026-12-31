#!/bin/bash
# all.sh light|dark: every part of the page, three at a time; its reds, and one sheet of pictures
T=$1; cd "$(dirname "$0")"; PY=${PY:-/tmp/skribl-venv/bin/python3}
export T PY; echo 1 2 3 4 5 6 7 | tr ' ' '\n' | xargs -P 4 -I{} sh -c 'PART={} timeout 55 $PY press.py p-$T-{}.png $T > p-$T-{}.log 2>&1'
grep -h "^NOT\|^[0-9]*/" p-$T-*.log | sort | uniq -c
