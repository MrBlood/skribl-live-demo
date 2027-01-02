cd /tmp/claude-0/s/828744287579/scratchpad/cold2/mine
SUITES="verify_songsonce.py:SONGSONCE_ONLY=1,10,11,12,13" /tmp/skribl-venv/bin/python3 breaks.py "none|the page list itself written into|the page itself written into|the slot itself written into|learned with no savepoint|learned waits|the patience not put back|on a photo not put right|backfill takes no row"
SUITES="verify_atonce.py:ATONCE_ONLY=6" /tmp/skribl-venv/bin/python3 breaks.py "none|not committed after each|it waits for a row somebody has"
