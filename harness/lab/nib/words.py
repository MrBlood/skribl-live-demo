"""The other words of the ten, written by the Pad itself, as a post keeps them."""
import sys, json, pathlib
root = pathlib.Path('/tmp/claude-0/s/719999496223/scratchpad/nib'); sys.path[:0] = [str(root / 'harness')]; sys.argv = sys.argv[:1]
from namesite import *  # noqa
OUT = pathlib.Path(__file__).parent / 'words'
W = {'1': ("Not my cat.\nShe says otherwise.", {'style': 'script', 'size': .07}, WIDE), '2': ("No bones, no plans.\nStill gets there.", {'style': 'script', 'size': .07, 'ink': '#3a2690'}, WIDE), '3': ("Stay a minute.", {'style': 'script', 'size': .1}, WIDE),
     '4': ("Dad ran.\nI held on.", {'style': 'skribl', 'size': .1}, TALL), '5': ("Tuesday,\nmostly.", {'style': 'skribl', 'size': .1}, WIDE), '6': ("First cup is for me.\nThe second one\nis for everybody else.", {'style': 'script', 'size': .074}, WIDE)}
with sync_playwright() as pw:
    b = pw.chromium.launch(); pen = Pen(b)
    for k, (t, look, size) in W.items():
        d = pen.write(t, look, size); (OUT / f'{k}.json').write_text(json.dumps({'as': d['as'], 'comes': 'pen', 'text': d['text'], 'v': 1}, separators=(',', ':'))); print(k, d['as']['page'], len(json.dumps(d['as'])))
    pen.close(); b.close()
SRV.shutdown()
