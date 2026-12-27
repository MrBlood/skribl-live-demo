#!/bin/bash
# setup.sh : what the stopwatches here lean on, made once on a fresh box. SPEED is the folder (default /tmp/speed).
R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); S=${SPEED:-/tmp/speed}; mkdir -p $S
[ -x $S/h2v/bin/hypercorn ] || { python3 -m venv $S/h2v && $S/h2v/bin/pip -q install hypercorn httpx; }
[ -f $S/c.pem ] || openssl req -x509 -newkey rsa:2048 -nodes -keyout $S/k.pem -out $S/c.pem -days 9 -subj /CN=localhost 2>/dev/null
echo "export SPEED=$S SPKI=$(openssl x509 -in $S/c.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64)" > $S/env.sh
echo "now: . $S/env.sh ; and the site: python3 harness/tools/practice_site.py $S/site 5002 --dressed, then --stop"
