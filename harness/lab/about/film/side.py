"""The two lights side by side: the leap, then the very first; the spotlight on the left and the backlight on the right. -> two-lights.mp4, and two-home.png (the end of Home under each)."""
import base64, io, pathlib, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
L = pathlib.Path('/tmp/claude-0/s/651654901693/scratchpad/leap'); O = L / 'frames/side'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True)
W, H, PAD, TOP = 540, 1091, 24, 96; FULL = (2 * W + 3 * PAD, H + TOP + PAD); BG = '#1b1730'
def font(s):
    for f in ('/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if pathlib.Path(f).exists(): return ImageFont.truetype(f, s)
    return ImageFont.load_default(s)
F = font(40); base = Image.new('RGB', FULL, BG); d = ImageDraw.Draw(base)
for i, t in enumerate(('Spotlight', 'Backlight')):
    x = PAD + i * (W + PAD) + W / 2; d.text((x - d.textlength(t, F) / 2, 26), t, fill='#efeaff', font=F)
mask = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, W * 2 - 1, H * 2 - 1), 72, fill=255); mask = mask.resize((W, H), Image.LANCZOS)
n = 0
for a, b in (('p-spot', 'p-glow'), ('f-spot', 'f-glow')):
    fa, fb = sorted((L / 'frames' / a).glob('*.jpg')), sorted((L / 'frames' / b).glob('*.jpg'))
    for k in range(min(len(fa), len(fb))):      # (thirty a second)
        o = base.copy()
        for i, f in enumerate((fa[k], fb[k])): o.paste(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS), (PAD + i * (W + PAD), TOP), mask)
        n += 1; o.save(O / f'{n:04d}.jpg', quality=94)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(O / '%04d.jpg'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-movflags', '+faststart', str(L / 'two-lights.mp4')], check=True)
print(n, 'frames', (L / 'two-lights.mp4').stat().st_size)
ims = [Image.open(O / f'{i:04d}.jpg').resize((FULL[0] // 4, FULL[1] // 4)) for i in (12, 24, 32, 44, 56, 66, 162, 172, 184, 196, 206, 230)]
s = Image.new('RGB', (6 * ims[0].width, 2 * ims[0].height)); [s.paste(m, (i % 6 * m.width, i // 6 * m.height)) for i, m in enumerate(ims)]; s.save(L / 'side.png')
