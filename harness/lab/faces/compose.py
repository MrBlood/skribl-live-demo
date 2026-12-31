"""Films side by side at a phone's own size, a word over each, and where a finger is, shown. compose.py OUT.mp4 [cols] frames_a:Word:down:up frames_b:Word ..."""
import pathlib, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; FPS = 60; GAP, TOP = 22, 60
FONT = ImageFont.truetype(next(f for f in ('/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if pathlib.Path(f).exists()), 30)
out, cols = sys.argv[1], int(sys.argv[2]); parts = [a.split(':') for a in sys.argv[3:]]
rows = [sorted((HERE/'frames'/p[0]).glob('*.jpg')) for p in parts]; W, H = Image.open(rows[0][0]).size; H = min(H, 392); R = (len(parts) + cols - 1) // cols
def finger(im, t, down, up, desk):
    a = min(1, max(0, (t - down) / .1)) * min(1, max(0, (up + .12 - t) / .12))
    if a <= 0: return im
    k = 3; r = 44 * (1.22 - .22 * min(1, max(0, (t - down) / .1))); cx, cy = (W / 2 + 34, 14 * 2 + 112 + 66) if not desk else (26 * 2 + 168 + 50, 14 * 2 + 168 + 96); o = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=(109, 76, 240, int(92 * a)), outline=(255, 255, 255, int(235 * a)), width=4 * k)
    im = im.convert('RGBA'); im.alpha_composite(o.resize((W, H), Image.LANCZOS)); return im.convert('RGB')
def one(n):
    o = Image.new('RGB', (cols * W + (cols + 1) * GAP, R * (H + TOP) + GAP), '#1b1730'); d = ImageDraw.Draw(o); m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W * 2 - 1, H * 2 - 1), 56, fill=255); m = m.resize((W, H), Image.LANCZOS)
    for i, (p, r) in enumerate(zip(parts, rows)):
        x, y = GAP + i % cols * (W + GAP), TOP + i // cols * (H + TOP); im = Image.open(r[min(n, len(r) - 1)]).convert('RGB').crop((0, 0, W, H))
        if len(p) > 3: im = finger(im, n / FPS, float(p[2]), float(p[3]), 'desk' in p[0])
        o.paste(im, (x, y), m); d.text((x + W / 2 - d.textlength(p[1], FONT) / 2, y - 45), p[1], fill='#efeaff', font=FONT)
    f = pathlib.Path(sys.argv[1] + '.tmp')/f'{n + 1:04d}.jpg'; o.save(f, quality=94); return str(f)
if __name__ == '__main__':
    t = pathlib.Path(out + '.tmp'); t.mkdir(exist_ok=True); N = min(map(len, rows))
    with ProcessPoolExecutor(4) as ex: fs = list(ex.map(one, range(N), chunksize=20))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(t/'%04d.jpg'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-movflags', '+faststart', out], check=True)
    few = [Image.open(fs[round(i * (N - 1) / 11)]) for i in range(12)]; w, h = few[0].size; s = Image.new('RGB', (6 * w // 3, 2 * h // 3)); [s.paste(m.resize((w // 3, h // 3), Image.LANCZOS), (i % 6 * (w // 3), i // 6 * (h // 3))) for i, m in enumerate(few)]; s.save(out[:-4] + '.png')
    subprocess.run(['rm', '-rf', str(t)]); print(out, (w, h), N / FPS, 's', pathlib.Path(out).stat().st_size)
