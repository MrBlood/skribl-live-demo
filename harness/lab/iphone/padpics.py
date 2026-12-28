"""The pictures of a run of the Pad, printed: each shot small, in sheets of four, and the glide's own frames off the film (each that differs from the one before)."""
import base64, glob, io, os, re, subprocess
from PIL import Image, ImageChops
OUT = "/tmp/lab/"
def out(name, im, q=74):
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=q); t = base64.b64encode(b.getvalue()).decode()
    print(f"PICTURE {name} {len(t)}")
    for i in range(0, len(t), 3000): print("PIC|" + t[i:i + 3000])
    print("ENDPICTURE", flush=True)
key = lambda p: ("dark" in p, os.path.basename(p)[0], int(re.search(r"\d+", os.path.basename(p)).group()), os.path.basename(p))
shots = sorted(glob.glob(OUT + "*.png"), key=key)
for i in range(0, len(shots), 4):
    ims = [Image.open(p).convert("RGB") for p in shots[i:i + 4]]; ims = [m.resize((402, round(m.height * 402 / m.width)), Image.LANCZOS) for m in ims]
    s = Image.new("RGB", (408 * len(ims), max(m.height for m in ims)), "white")
    for k, m in enumerate(ims): s.paste(m, (408 * k, 0))
    out("+".join(os.path.basename(p)[:-4] for p in shots[i:i + 4]), s, 80)
for p in shots:      # (and the ones the owner is shown, twice as large)
    n = os.path.basename(p)[:-4]
    if re.match(os.environ.get("LAB_BIG") or r"a(1|2|4|5|7|8|9|11|12)-", n): m = Image.open(p).convert("RGB"); out("big-" + n, m.resize((804, round(m.height * 804 / m.width)), Image.LANCZOS), 84)
said = open(OUT + "said.txt", encoding="utf-8", errors="replace").read().splitlines()
start = float(open(OUT + "film.at").read()) if os.path.exists(OUT + "film.at") else None
for name in ("bloob", "skribl"):
    a = [float(l.split("|")[0][5:]) for l in said if l.startswith("NOTE ") and "== film " + name in l]
    if not a or not start: print("no moment for", name); continue
    t = a[0] - start
    r = subprocess.run(["/tmp/frames", OUT + "film.mov", f"/tmp/{name}.jpg", "402", "each", f"{t:.3f}", f"{t + 3.4:.3f}", "0.0333"], capture_output=True, text=True)
    if not os.path.exists(f"/tmp/{name}.jpg"): print("no film", name, r.stdout, r.stderr[:200]); continue
    im = Image.open(f"/tmp/{name}.jpg").convert("RGB"); n = im.width // 408; fr = [im.crop((k * 408, 0, k * 408 + 402, 420)) for k in range(n)]
    keep = [k for k in range(1, n) if max(max(c) for c in ImageChops.difference(fr[k], fr[k - 1]).getextrema()) > 40]
    print("GLIDE", name, "frames that differ, at s after it was asked for:", [round(k * .0333, 2) for k in keep])
    if keep:
        a, z = max(0, keep[0] - 1), min(n - 1, keep[-1] + 1); pick = [a] + keep + [z]; step = max(1, len(pick) // 12); pick = pick[::step]
        s = Image.new("RGB", (408 * min(6, len(pick)), 426 * -(-len(pick) // 6)), "white")
        for c, k in enumerate(pick): s.paste(fr[k], (408 * (c % 6), 426 * (c // 6)))
        out("glide-" + name, s.resize((s.width // 2, s.height // 2), Image.LANCZOS), 80)
