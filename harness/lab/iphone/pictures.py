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
start = next((float(l.split()[1]) for l in said if l.startswith("FILM ")), None)
def when(pat, n=0):
    a = [float(l.split("|")[0][5:]) for l in said if l.startswith("NOTE ") and re.search(pat, l)]
    return a[n] - start if start and len(a) > n else None
def film(name, t, ats, w=230):
    if t is None: return print("no moment for", name)
    r = subprocess.run(["/tmp/frames", OUT + "film.mov", f"/tmp/{name}.jpg", str(w)] + [f"{max(0, t + a):.3f}" for a in ats], capture_output=True, text=True)
    if os.path.exists(f"/tmp/{name}.jpg"): out("film-" + name, Image.open(f"/tmp/{name}.jpg"), 70)
    else: print("no film", name, r.stdout, r.stderr[:200])
film("up", when(r"\| *\+\d+ focus "), [-0.05, 0.05, 0.12, 0.2, 0.28, 0.36, 0.46, 0.6, 0.9])
film("down", when(r"\| *\+\d+ blur "), [-0.05, 0.05, 0.12, 0.2, 0.28, 0.36, 0.46, 0.6, 0.9])
film("held", when(r"== held"), [0.3, 0.7, 1.0, 1.3, 1.6, 1.9, 2.2])
