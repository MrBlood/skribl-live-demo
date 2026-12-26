#!/usr/bin/env python3
"""One drawing open in two tabs, the second file: the same sections on Flip.

verify_twotabs.py runs the Pad and the rule itself; this runs it again with
TWOTABS_HALF=Flip, so the two take a shard's time in two. What it reads, and
why, is verify_twotabs.py's docstring. TWOTABS_PART and TWOTABS_ED work here
as they do there.
"""
import os
import runpy
from pathlib import Path

os.environ["TWOTABS_HALF"] = "Flip"
runpy.run_path(str(Path(__file__).with_name("verify_twotabs.py")), run_name="__main__")
