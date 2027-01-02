"""strip.py OUT.png HEIGHT a.png b.png ...: pictures side by side."""
import sys
from PIL import Image
h = int(sys.argv[2]); ims = [Image.open(f).convert("RGB") for f in sys.argv[3:]]; ims = [m.resize((round(m.width * h / m.height), h), Image.LANCZOS) for m in ims]
o = Image.new("RGB", (sum(m.width for m in ims) + 10 * (len(ims) - 1), h), "#888"); x = 0
for m in ims: o.paste(m, (x, 0)); x += m.width + 10
o.save(sys.argv[1]); print(o.size)
