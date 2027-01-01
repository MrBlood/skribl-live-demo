#!/bin/bash
# the films encoded with their colors said (bt709), and everything put in page/
S=/tmp/claude-0/s/423820022039/scratchpad; cd $S
enc() { ffmpeg -y -loglevel error -framerate 30 -i "$1/%04d.jpg" -vf "scale=out_color_matrix=bt709:out_range=tv,pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -crf 19 -preset slow -movflags +faststart "$2"; }
for t in light dark; do enc film/frames-$t page/door-phone-$t.mp4 & for w in phone desk; do enc sizes/frames-$w-$t page/pull-$w-$t.mp4 & done; done; wait
/tmp/skribl-venv/bin/python3 - <<'PY'
from PIL import Image
import glob, os
S="/tmp/claude-0/s/423820022039/scratchpad/"; P=S+"page/"
for f in glob.glob(S+"sizes/*.png"):
    n=os.path.basename(f)[:-4]
    if n.startswith("a-open"): continue
    im=Image.open(f).convert("RGB"); im=im.resize((1920,1200), Image.LANCZOS) if "-desk-" in n else im; im.save(P+n+".webp", quality=88, method=6)
for t in ("light","dark"):
    Image.open(sorted(glob.glob(S+f"film/frames-{t}/*.jpg"))[60]).convert("RGB").save(P+f"door-phone-{t}.webp", quality=82)
    for w in ("phone","desk"): Image.open(sorted(glob.glob(S+f"sizes/frames-{w}-{t}/*.jpg"))[2]).convert("RGB").save(P+f"pull-{w}-{t}.webp", quality=82)
print(len(os.listdir(P)), sum(os.path.getsize(P+f) for f in os.listdir(P))//1024, "KB")
PY
