#!/bin/bash
# The side tabs' own suite in the iPad's and the Mac's engine (Playwright's WebKit, on Linux): tabs.sh PARTS
set -u; cd "$(dirname "$0")/../../.."; harness/lab/pad/boot.sh 5001; export SKRIBL_BASE=http://127.0.0.1:5001 SIDETABS_ENGINE=webkit SIDETABS_PART=$1
timeout 900 python harness/verify_sidetabs.py > /tmp/real.txt 2>&1; echo "=== tabs $1"; cut -c1-1800 /tmp/real.txt | tail -60
