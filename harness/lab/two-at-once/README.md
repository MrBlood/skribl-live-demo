# Two things at once: the breaks, and how the parts are asked (Jan 1)

What `harness/verify_atonce.py` (two tabs, one post: #1679) and `harness/verify_songsonce.py` (each song kept once) were shown red with, and the three small scripts that ask them side by side.

    python3 breaks.py atonce ~/skribl-live-demo                 all of them, three at a time, about seven minutes
    python3 breaks.py songs ~/skribl-live-demo not-weighed      one
    ./parts.sh ~/skribl-live-demo verify_atonce /tmp/logs 1 2,3 4 5
    ./suites.sh ~/skribl-live-demo 2 /tmp/logs verify_editpost verify_told

A break that says GREEN is a row that pins nothing, or a line that isn't needed: both have been met. One that says NOT MADE wants writing again.

THE POSTGRESQL they ask, beside anything else on the box. NOT UNDER THE SCRATCHPAD: the folders above it are closed to the user postgres between one command and the next, and the server dies.

    sudo -u postgres mkdir -p /var/lib/postgresql/lab
    sudo -u postgres /usr/lib/postgresql/16/bin/initdb -D /var/lib/postgresql/lab/main --locale=en_US.UTF-8 -A trust
    sudo -u postgres /usr/lib/postgresql/16/bin/pg_ctl -D /var/lib/postgresql/lab/main -w -l /var/lib/postgresql/lab/log \\
      -o "-p 5433 -c listen_addresses=127.0.0.1 -c unix_socket_directories=/tmp -c max_connections=300 -c shared_buffers=512MB -c fsync=off" start

(en_US, as CI's is, so that the order of letters is the dictionary's. `locale -a` says whether the box has it; `locale-gen en_US.UTF-8` makes it.) Never beside a seal.

THE CROWDS, which hope for a moment where the suites make one happen, and find what nobody thought to list: the readers' own, in `../two-tabs-coldread` and `../songs-coldread`.
