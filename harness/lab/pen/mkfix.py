"""Words as the Pad itself writes them, kept for the rig: fix/words.json; and drawings with their strokes: fix/draws.json"""
import json, pathlib, sys
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R), str(R / 'harness')]
from namesite import *  # noqa
H = pathlib.Path(__file__).parent / 'fix'
W = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(); pen = Pen(b)
    J = [('cat', "She found the warm spot\nbefore I did, and looked at me\nas if I had been late.", {"style": "script", "size": .062}, WIDE, PAPER),
         ('cat-s', "She found the warm spot\nbefore I did, and looked at me\nas if I had been late.", {"style": "skribl", "size": .056}, WIDE, PAPER),
         ('poem', POEM, {"style": "script", "size": .058}, WIDE, PAPER),
         ('jelly', "All night it opens\nand closes, a small lamp\ngoing nowhere, gladly.\n\nI would like to be\nthat sure of the water.", {"style": "script", "size": .056}, WIDE, PAPER),
         ('short', "Come home soon.", {"style": "script", "size": .09}, WIDE, PAPER),
         ('tall', "You can let go\nof almost\nanything.\n\nHold on\nto the string.", {"style": "script", "size": .1}, TALL, PAPER),
         ('night', "The moon was up first.\nWe only came to look.", {"style": "script", "size": .064}, WIDE, NIGHT),
         ('long', "\n".join(["When I was nine I drew the river", "on every page of my school book,", "and in the margins, small, the boats.", "My mother kept it. Yesterday", "I found it in a kitchen drawer", "between the string and birthday candles,", "and every boat was still afloat.", "I counted them. There were eleven.", "I gave the last one somebody", "to steer it, and I wrote your name."]), {"style": "script", "size": .046}, WIDE, PAPER)]
    for k, t, look, size, g in J: W[k] = pen.write(t, look, size, g); print(k, len(t), 'cap', W[k]['as']['cap'], 'pace', W[k]['as']['pace'], 'letters', len(W[k]['as']['letters']))
    pen.close(); b.close()
(H / 'words.json').write_text(json.dumps(W))
D = {}
for n in ('cat', 'jellyfish', 'snail', 'pug', 'scene', 'footballer', 'watercolor', 'mirror'):
    j = json.loads((R / f'skribl/static/help/demos/{n}.json').read_text()); D[n] = j['frames'][0]['strokes']
D['house'] = drawing()['frames'][0]['strokes']
(H / 'draws.json').write_text(json.dumps(D)); print({k: len(v) for k, v in D.items()})
SRV.shutdown()
