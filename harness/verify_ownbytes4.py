#!/usr/bin/env python3
"""Each drawing's own bytes, the fourth file: WHAT THE THIRD COLD READ LEFT,
sections 19 on of verify_ownbytes.py (each older than the fix, and each made
final by a sweep that takes what nothing names): a store that was late or
refused as the page opened is asked again; a paper that did not come back is
said; New and its Undo keep what the store still owes; and Saved is not said
before an opened drawing's bytes have landed.

It runs that file again with OWNBYTES_HALF=4. OWNBYTES_PART works here as it
does there.
"""
import os
import runpy
from pathlib import Path

os.environ["OWNBYTES_HALF"] = "4"
runpy.run_path(str(Path(__file__).with_name("verify_ownbytes.py")), run_name="__main__")
