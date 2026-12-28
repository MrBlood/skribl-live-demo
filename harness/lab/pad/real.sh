#!/bin/bash
# The Pad's or Flip's own suite of its Bloob, as the branch merged in here has it, in the iPhone's engine (Playwright's WebKit, on Linux): real.sh pad|flip PARTS
set -u; cd "$(dirname "$0")/../../.."; harness/lab/pad/boot.sh 5001; export SKRIBL_BASE=http://127.0.0.1:5001 PADBLOOB_ENGINE=webkit FLIPBLOOB_ENGINE=webkit PADBLOOB_ONLY=$2 FLIPBLOOB_ONLY=$2
timeout 900 python harness/verify_$1bloob.py > /tmp/real.txt 2>&1; echo "=== $1 $2"; cut -c1-1600 /tmp/real.txt | tail -60
