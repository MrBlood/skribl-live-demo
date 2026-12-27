# The speed session's stopwatches (Dec 26)

Kept on this branch for the session after it; not for merging as they are. The
finished ones are in harness/tools (firstink.py, firstline.py, firstopen.py,
h2front.py). USE main's OWN h2front.py: what the front packs was put right there
on Dec 26 (it packs what the server sends plain, as blooby.app's edge does).

    harness/tools/speed/setup.sh          # once: the HTTP/2 front, a certificate Chrome is told to trust, env.sh
    . /tmp/speed/env.sh
    PATH=/tmp/skribl-venv/bin:$PATH python3 harness/tools/practice_site.py $SPEED/site 5002 --dressed   # then --stop

STATE.json and site.json in the site's folder are keys to its accounts: never in the repository.

| what | how |
| --- | --- |
| two trees in turns, from the tap to a first line or a first drawing | `ab.sh TREE_A TREE_B "make,flip,home" "1,0" RUNS OUT`, then `abread.py OUT` (it frees ports 5002, 5003, 5443, 5444) |
| one tree, each journey whole and with one thing taken away at a time | `where.py $SPEED/site/STATE.json https://localhost:5443 RUNS` |
| the splash idea beside the pencil's touch | `ahead.py STATE BASE RUNS`, WAYS=none,touch,splash CASES=app-first,app-again,tab, on the branch cal/pad-while-the-splash-plays |
| a page opened again: its first drawing, and how long a finger would wait | `homefinger.py STATE A=http://127.0.0.1:5002,B=http://127.0.0.1:5003 RUNS /` over two `serve.sh TREE $SPEED/site PORT` |
| what a page does with a slow phone's processor, by function | `homecpu.py STATE BASE PATH` |
| what a page of Blooby asks the database | `reads.py TREE $SPEED/site owner /explore` (a copy of the site's database) |
| How it works, tapped straight after drawing | `helptap.py BASE harness 900` over a `plain.sh TREE PORT` |

A CERTIFICATE CHROME DOES NOT TRUST KEEPS NOTHING in its cache, so "opened again"
reads as the first time: that is what SPKI is for.
