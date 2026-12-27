#!/usr/bin/env python3
"""Blooby as an app, the second file: the sections of verify_socialapp.py that
its LATER names (21, with no signal a page of Blooby's is Blooby's own; 22,
an editor that does not come is put away; 23, what did not go is said where
the person is looking; 24, the Pad's files come while the splash plays), and 10
(no page errors) with them.

That file runs every other section; this runs it again with SOCIALAPP_HALF=2,
so the two take a shard's time in two (Dec 24: whole, with 21 and 22, it
would have passed four fifths of its ten minutes on CI). What it reads, and
why, is verify_socialapp.py's docstring; its TWO FILES says how a section
finds its file. SOCIALAPP_PART works here as it does there.
"""
import os
import runpy
from pathlib import Path

os.environ["SOCIALAPP_HALF"] = "2"
runpy.run_path(str(Path(__file__).with_name("verify_socialapp.py")), run_name="__main__")
