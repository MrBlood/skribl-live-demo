"""His leap as it is built: two phones, by day and in the dark; then a computer, by day over in the dark. -> his-leap.mp4, show.png"""
import pathlib, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
L = pathlib.Path('/tmp/claude-0/s/651654901693/scratchpad/leap'); O = L / 'frames/show'; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True)
FULL = (1152, 1236); BG = '#1b1730'; F = ImageFont.truetype(next(f for f in ('/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if pathlib.Path(f).exists()), 36)
def card(places, words):
    base = Image.new('RGB', FULL, BG); d = ImageDraw.Draw(base); out = []
    for (x, y, w, h, r), t in zip(places, words):
        d.text((x + w / 2 - d.textlength(t, F) / 2, y - 54), t, fill='#efeaff', font=F); m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255); out.append((x, y, w, h, m.resize((w, h), Image.LANCZOS)))
    return base, out
n = 0; pick = []
for names, places, words in ((('day-phone', 'night-phone'), [(24, 84, 540, 1091, 36), (588, 84, 540, 1091, 36)], ('By day', 'In the dark')), (('day-desk', 'night-desk'), [(36, 72, 1080, 534, 16), (36, 680, 1080, 534, 16)], ('On a computer, by day', 'In the dark')), (('h-day', 'h-night'), [(24, 84, 540, 1091, 36), (588, 84, 540, 1091, 36)], ('The end of Home', 'In the dark'))):
    base, ps = card(places, words); fs = [sorted((L / 'frames' / a).glob('*.jpg')) for a in names]
    for k in range(min(map(len, fs))):
        o = base.copy()
        for (x, y, w, h, m), f in zip(ps, fs): o.paste(Image.open(f[k]).convert('RGB').resize((w, h), Image.LANCZOS), (x, y), m)
        n += 1; o.save(O / f'{n:04d}.jpg', quality=94)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(O / '%04d.jpg'), '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-movflags', '+faststart', str(L / 'both.mp4')], check=True)
ims = [Image.open(O / f'{i:04d}.jpg').resize((384, 412), Image.LANCZOS) for i in (24, 40, 126, 142, 215, 250, 290, 330)]; s = Image.new('RGB', (4 * 388, 2 * 416), '#555'); [s.paste(m, (i % 4 * 388, i // 4 * 416)) for i, m in enumerate(ims)]; s.save(L / 'both.png'); print(n, (L / 'both.mp4').stat().st_size)
