#!/bin/bash
R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# the HTTP/2 front over a local server: front.sh UPSTREAM_PORT FRONT_PORT
cd $R
MODE=0 UP=http://localhost:$1 exec ${SPEED:-/tmp/speed}/h2v/bin/hypercorn --certfile ${SPEED:-/tmp/speed}/c.pem --keyfile ${SPEED:-/tmp/speed}/k.pem -b 127.0.0.1:$2 h2front:app
