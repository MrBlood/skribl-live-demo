#!/usr/bin/env python3
"""Kept while it is made, the second half: TWO TABS OF ONE DOOR (section 12 of
verify_keepdrawing.py) and THE LAST WORDS AS THE PAGE GOES (13), and 11 (no
page errors) after them.

That file runs sections 1 to 11; this runs it again with KEEPDRAWING_HALF=2,
so the two take a shard's time in two halves (Dec 23: whole, it ran past its
600 s on CI in both lanes, main after #1485, every row it had read green).
What it reads, and why, is verify_keepdrawing.py's docstring; its TWO HALVES
says how a section finds its half. KEEP_PART works here as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["KEEPDRAWING_HALF"] = "2"
runpy.run_path(str(Path(__file__).with_name("verify_keepdrawing.py")), run_name="__main__")
