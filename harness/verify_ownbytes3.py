#!/usr/bin/env python3
"""Each drawing's own bytes, the third file: sections 17 on of
verify_ownbytes.py, WHAT THE FIX'S SECOND AND THIRD COLD READS FOUND (Dec 25),
each made to happen on the code as it stood before it was mended: a store
silent for a whole visit and a file re-added in it; a paper that lands after
another tab has drawn on; the old one key under a waiting drawing's name; a
pick refused late; Open it with something of the drawing still on its way in;
a paper's write still out when the paper goes back; a wrong file picked as
the page opens.

verify_ownbytes.py runs sections 1 to 9 and verify_ownbytes2.py 10 to 16; this
runs the same file again with OWNBYTES_HALF=3, so the three take a shard's
time in three. What it reads, and why, is verify_ownbytes.py's docstring.
OWNBYTES_PART works here as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["OWNBYTES_HALF"] = "3"
runpy.run_path(str(Path(__file__).with_name("verify_ownbytes.py")), run_name="__main__")
