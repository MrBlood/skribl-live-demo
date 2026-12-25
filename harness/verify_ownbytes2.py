#!/usr/bin/env python3
"""Each drawing's own bytes, the second file: THE EDGES, sections 10 on of
verify_ownbytes.py, which its own docstring names (what the fix's cold read
found on Dec 25, each made to happen before it was mended: a page of the code
before still open beside a page of this; a paper's bytes; what another tab
still holds; a refused pick; a post's own Pad; the holder; a copy from before
by itself, and the version before put back).

That file runs sections 1 to 9; this runs it again with OWNBYTES_HALF=2, so
the two take a shard's time in two. What it reads, and why, is
verify_ownbytes.py's docstring. OWNBYTES_PART works here as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["OWNBYTES_HALF"] = "2"
runpy.run_path(str(Path(__file__).with_name("verify_ownbytes.py")), run_name="__main__")
