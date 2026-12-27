"""The pictures of one run, printed: each shot small, in sheets of four, and the film's own frames round the moments that move."""
import base64, glob, io, os, re, subprocess
from PIL import Image
OUT = "/tmp/lab/"
def out(name, im, q=74):
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=q); t = base64.b64encode(b.getvalue()).decode()
    print(f"PICTURE {name} {len(t)}")
    for i in range(0, len(t), 3000): print("PIC|" + t[i:i + 3000])
    print("ENDPICTURE", flush=True)
shots = sorted(glob.glob(OUT + "*.png"), key=lambda p: (os.path.basename(p)[0], int(re.search(r"\d+", os.path.basename(p)).group())))
for i in range(0, len(shots), 4):
    ims = [Image.open(p).convert("RGB") for p in shots[i:i + 4]]; ims = [m.resize((402, round(m.height * 402 / m.width)), Image.LANCZOS) for m in ims]
    s = Image.new("RGB", (408 * len(ims), max(m.height for m in ims)), "white")
    for k, m in enumerate(ims): s.paste(m, (408 * k, 0))
    out("+".join(os.path.basename(p)[:-4] for p in shots[i:i + 4]), s)
said = open(OUT + "said.txt", encoding="utf-8", errors="replace").read().splitlines()
start = float(open(OUT + "film.at").read()) if os.path.exists(OUT + "film.at") else None
def when(pat, n=0):
    a = [float(l.split("|")[0][5:]) for l in said if l.startswith("NOTE ") and re.search(pat, l)]
    return a[n] - start if start and len(a) > n else None
def film(name, t, ats, w=230):
    if t is None: return print("no moment for", name)
    r = subprocess.run(["/tmp/frames", OUT + "film.mov", f"/tmp/{name}.jpg", str(w)] + [f"{max(0, t + a):.3f}" for a in ats], capture_output=True, text=True)
    if os.path.exists(f"/tmp/{name}.jpg"): out("film-" + name, Image.open(f"/tmp/{name}.jpg"), 70)
    else: print("no film", name, r.stdout, r.stderr[:200])
def moves(name, t):      # (the paper's own top edge, and the top of what is over the page from the foot: its keys)
    if t is None: return print("no moment for", name)
    subprocess.run(["/tmp/frames", OUT + "film.mov", f"/tmp/{name}.jpg", "100", "each", str(max(0, t - 0.3)), str(t + 3.2), "0.04"], capture_output=True, text=True)
    if not os.path.exists(f"/tmp/{name}.jpg"): return print("no film for", name)
    im = Image.open(f"/tmp/{name}.jpg").convert("RGB"); n = im.width // 106; k = 402 / 100; rows = []
    for i in range(n):
        x0 = i * 106; paper = next((y for y in range(20, im.height) if abs(im.getpixel((x0 + 8, y))[0] - 246) < 5 and abs(im.getpixel((x0 + 8, y))[2] - 234) < 6), None)
        keys = next((y for y in range(im.height // 3, im.height) if all(abs(im.getpixel((x0 + 50, y + d))[0] - 222) < 8 and abs(im.getpixel((x0 + 50, y + d))[1] - 224) < 8 for d in (0, 3))), None)
        rows.append((round(-0.3 + i * 0.04, 2), paper and round(paper * k), keys and round(keys * k)))
    print("MOVES", name, [r for j, r in enumerate(rows) if j == 0 or r[1:] != rows[j - 1][1:]])
    keep = [j for j, r in enumerate(rows) if j and r[1:] != rows[j - 1][1:]]
    if keep: a, b = max(0, keep[0] - 1), min(n, keep[-1] + 2); step = max(1, (b - a) // 12); s = Image.new("RGB", (106 * len(range(a, b, step)), im.height), "white"); [s.paste(im.crop((j * 106, 0, j * 106 + 100, im.height)), (106 * c, 0)) for c, j in enumerate(range(a, b, step))]; out("moves-" + name, s, 80)
moves("up", when(r"== film up")); moves("down", when(r"== film down"))
