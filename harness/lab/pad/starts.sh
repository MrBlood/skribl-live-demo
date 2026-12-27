#!/bin/bash
# Do the glide's pieces begin at one moment in the iPhone's engine? Flip and the Pad.
set -u; cd "$(dirname "$0")/../../.."; harness/lab/pad/boot.sh 5001
for p in /flip /skribl-pad; do echo "=== starts $p"; python harness/lab/pad/starts.py webkit http://127.0.0.1:5001 $p; done
