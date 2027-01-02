"""The owner's own picture with the light taken off those words, and a deeper ink: each dot of the letters is so much ground, so much white light and so much ink; the light is given back to the ground. Nothing else of the picture is touched."""
import numpy as np
from PIL import Image
O = "/tmp/claude-0/s/828744287579/scratchpad/halo/"
im = Image.open(O + "yours_srgb.png").convert("RGB"); a = np.asarray(im).astype(float); H, W, _ = a.shape; k = W / 919
boxes = {"left": (36, 1644, 126, 1694), "right": (792, 1644, 884, 1694), "words": (150, 1696, 619, 1754)}
INK = np.array([36, 26, 82.]); DEEP = np.array([18, 12, 46.]); WHITE = np.array([255, 255, 255.])
out = a.copy()
for n, (x0, y0, x1, y1) in boxes.items():
    x0, y0, x1, y1 = [int(round(v * k)) for v in (x0, y0, x1, y1)]; r = a[y0:y1, x0:x1]; h, w, _ = r.shape
    # the ground under it, from the four edges of the box (the soft shade at the left is the phone's own)
    t, b, l, e = r[:3].mean(0), r[-3:].mean(0), r[:, :3].mean(1), r[:, -3:].mean(1)
    from numpy import linspace
    sm = lambda v: np.stack([np.convolve(np.pad(v[:, c], 20, mode="edge"), np.ones(41) / 41, "valid") for c in range(3)], 1)
    t, b, l, e = map(sm, (t, b, l, e)); yy, xx = linspace(0, 1, h)[:, None, None], linspace(0, 1, w)[None, :, None]
    G = (1 - yy) * t[None] + yy * b[None]
    if n == "left": G = np.broadcast_to(b[None], r.shape).copy()      # (the phone's own tab stands over this one's corner: its ground is read from under it)
    M = np.stack([G - INK, np.broadcast_to(WHITE - INK, G.shape)], -1)      # px = u G + v W + w I, u + v + w = 1
    p = (r - INK)[..., None]; MT = np.swapaxes(M, -1, -2); uv = np.linalg.solve(MT @ M + 1e-3 * np.eye(2), MT @ p)[..., 0]
    u, v = uv[..., 0], np.clip(uv[..., 1], 0, None); cov = np.clip(1 - u - v, 0, 1)
    print(n, "darkest", r.reshape(-1, 3)[r.sum(-1).argmin()], "ground", G[h // 2, w // 2].round(), "ink at most", cov.max().round(2), "light at most", v.max().round(2))
    cov = np.where(cov < .07, 0, cov)
    edge = np.minimum(np.minimum(np.arange(h)[:, None], h - 1 - np.arange(h)[:, None]) / 6, np.minimum(np.arange(w)[None], w - 1 - np.arange(w)[None]) / 6).clip(0, 1)[..., None]
    new = G * (1 - cov[..., None]) + DEEP * cov[..., None]
    if n == "left":
        X, Y = np.arange(x0, x1)[None] / k, np.arange(y0, y1)[:, None] / k; edge = edge * (((X > 57) | (Y > 1663)) & ((X > 46) | (Y > 1668)))[..., None]
    out[y0:y1, x0:x1] = r * (1 - edge) + new * edge
Image.fromarray(out.round().clip(0, 255).astype("uint8")).save(O + "own_A_full.png"); im.save(O + "own_now_full.png")
c = (0, int(1500 * k), W, int(1900 * k))
for n in ("now", "A"): Image.open(O + f"own_{n}_full.png").crop(c).save(O + f"own_{n}.png")
for n in ("now", "A"): Image.open(O + f"own_{n}_full.png").crop((int(140 * k), int(1690 * k), int(770 * k), int(1758 * k))).save(O + f"own_{n}_close.png")
a_, b_ = Image.open(O + "own_now.png"), Image.open(O + "own_A.png"); s = Image.new("RGB", (a_.width, a_.height * 2 + 20), "white"); s.paste(a_, (0, 0)); s.paste(b_, (0, a_.height + 20)); s.save(O + "own_both.png"); print(a_.size)
