#!/usr/bin/env bash
# build.sh: freeze the pages and put the deck round them (both servers up)
S=/tmp/claude-0/s/327586703794/scratchpad; cd $S/mk; rm -rf page; mkdir -p page/a page/img
/tmp/skribl-venv/bin/python3 settings.py > set.log 2>&1 & /tmp/skribl-venv/bin/python3 post.py > post.log 2>&1 & wait
grep -h -v ": \[\]" set.log post.log; cp src/index.html src/deck.js page/; cp img/*.webp page/img/; echo "$(find page -type f | wc -l) files, $(du -sh page | cut -f1)"
