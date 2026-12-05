#!/usr/bin/env python3
"""The lamp's light on Blooby, for the Blooby app's splash.

The owner, Dec 5, with a picture of a figure under a lamp: "Look at the top of
blooby in the second image. The light effect on him?", then "I like d, but the
light could be more lilac" and "Your pick": the lamp hung over him, its narrow
cone in the icon's lilac (splash.js, THE STAGE). Read off their picture, the
light on him: inside his line, where he faces the lamp (the top of his head,
the tops of his hand balls), a white highlight hugging the line, fading
through lavender to his own purple; nothing on his sides or underneath; and
outside him only a faint halo where the light catches his top.

His drawn line is kept as it is: the light lies over his fill, never over his
line, and how much each part of him faces up is read off his own outline,
softened, so the light follows his shape smoothly. The little gaps where his
hand-drawn purple stops short of his line are filled with it, as in their
picture, so the light sits right under his line (left as drawn, the night
showed through them in specks).

    from lamplight import light
    lit = light(strip)          # an RGBA strip of FRAMES poses side by side

blooby.py splash-jump lights each pose with it before writing the strip
(brand/blooby-splash-jump.webp). Needs numpy and scipy, for this tool alone
(pip install numpy scipy): nothing the app or a suite imports uses them.
"""

FRAMES = 7
SPEC = (253, 251, 255)     # the white the light leaves right under his line
SHEEN = (204, 188, 255)    # the lavender it fades through, to his own purple
HALO = (222, 212, 255)     # just outside him, where his top catches the light
HALO_STRENGTH = 0.35


def light(strip, frames=FRAMES):
    """STRIP (a PIL RGBA image of FRAMES poses side by side, each pose 180
    units of the splash wide) lit by the lamp above, as a new RGBA image."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage

    im = np.asarray(strip.convert("RGBA")).astype(np.float32)
    fw = im.shape[1] // frames
    U = fw / 180.0                         # strip pixels to a unit of the splash (his box is 180 wide)

    def blur(mask, sigma):
        return ndimage.gaussian_filter(mask.astype(np.float32), sigma)

    def up_of(field):
        """Where the edge in FIELD faces up: the share of its slope that is up (0..1)."""
        gy = np.zeros_like(field)
        gy[1:-1] = (field[2:] - field[:-2]) / 2
        gx = np.zeros_like(field)
        gx[:, 1:-1] = (field[:, 2:] - field[:, :-2]) / 2
        mag = np.sqrt(gy * gy + gx * gx) + 1e-6
        return np.clip(gy / mag, 0, 1)

    res = im.copy()
    for f in range(frames):
        fr = im[:, f * fw:(f + 1) * fw]
        solid = fr[..., 3] > 127
        # HIS SILHOUETTE: his shape with the gaps in his fill counted in (a gap is not an edge the light catches)
        sil = ndimage.binary_fill_holes(solid)
        lum = 0.2126 * fr[..., 0] + 0.7152 * fr[..., 1] + 0.0722 * fr[..., 2]
        ink = solid & (lum < 90)
        body = solid & ~ink
        # HIS LINE: the ink that reaches his outside edge (his face's strokes are inside him, not edges the light meets)
        lab, _ = ndimage.label(ink)
        keep = np.unique(lab[ink & ndimage.binary_dilation(~sil, iterations=2)])
        line = np.isin(lab, keep[keep > 0])
        # INSIDE HIS LINE: his fill, his face, and the little gaps where his fill stops short of his line
        inside = sil & ~line
        gaps = inside & ~solid
        # how deep inside his line each point is, and which point of his line is nearest it
        d_in, (iy, ix) = ndimage.distance_transform_edt(inside, return_indices=True)
        # HOW MUCH HIS LINE FACES THE LAMP, read along his line: its slope (softened), and whether the lamp can see
        # it (nothing of him above it: no light under his hand balls), smoothed along the line; each point inside
        # him takes the facing of the nearest point of his line, so the light follows his shape all the way in
        up_e = up_of(blur(inside, 3.0 * U))
        above = np.maximum.accumulate(sil, axis=0)
        shift = int(5 * U)
        above = np.vstack([np.zeros((shift, sil.shape[1]), bool), above[:-shift]])
        seen = blur(~above, 1.5 * U)
        edge = line & ndimage.binary_dilation(inside, iterations=1)
        up_e = blur(up_e * seen * edge, 2.0 * U) / np.maximum(blur(edge, 2.0 * U), 1e-6)
        face = (np.clip((up_e - 0.12) / 0.88, 0, 1) ** 1.05)[iy, ix]   # their highlight: from about ten to two o'clock
        # softened inside him, so where two parts of his line meet deep inside there is no seam
        face = blur(face * inside, 3.5 * U) / np.maximum(blur(inside, 3.5 * U), 1e-6)
        spec = np.clip(0.95 * np.exp(-np.maximum(d_in - 3.2 * U, 0) / (1.5 * U)) * face, 0, 1)    # the white
        sheen = np.clip(0.95 * (0.62 * np.exp(-d_in / (3.6 * U)) + 0.38 * np.exp(-d_in / (15.0 * U))) * face, 0, 1)
        purple = np.median(fr[body][:, :3], axis=0)
        o = fr.copy()
        for c in range(3):
            base = np.where(body, fr[..., c], purple[c])            # a gap is lit as his fill would be
            lav = base + (SHEEN[c] - base) * sheen
            o[..., c] = np.where(body | gaps, lav + (SPEC[c] - lav) * spec, fr[..., c])
        o[..., 3] = np.where(gaps, 255, fr[..., 3])
        # inside his line nothing lets the night through: what was see-through there (a soft edge of his purple, the
        # inner edge of his line) is laid over his lit purple; his line's outer edge keeps its own softness
        inner = sil & ~(sil & ndimage.binary_dilation(~sil, iterations=2))
        a_now = o[..., 3] / 255.0
        for c in range(3):
            lav = purple[c] + (SHEEN[c] - purple[c]) * sheen
            under = lav + (SPEC[c] - lav) * spec
            o[..., c] = np.where(inner, o[..., c] * a_now + under * (1 - a_now), o[..., c])
        o[..., 3] = np.where(inner, 255, o[..., 3])
        # THE HALO: just outside his silhouette, where it faces up, faint
        outside = ~sil
        d_out = ndimage.distance_transform_edt(outside)
        face_o = np.clip((blur(up_of(blur(sil, 2.0 * U)), 2.5 * U) - 0.3) / 0.7, 0, 1) ** 1.5
        halo = HALO_STRENGTH * np.exp(-np.maximum(d_out - 1, 0) / (2.2 * U)) * face_o
        halo = np.where(outside, np.clip(halo, 0, 0.6), 0)
        for c in range(3):
            o[..., c] = np.where(outside & (halo > 0.004), HALO[c], o[..., c])
        o[..., 3] = np.where(outside, np.maximum(fr[..., 3], halo * 255), o[..., 3])
        res[:, f * fw:(f + 1) * fw] = o
    return Image.fromarray(np.clip(res + 0.5, 0, 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    import sys
    from PIL import Image
    if len(sys.argv) != 3:
        raise SystemExit("python3 harness/tools/lamplight.py STRIP.png OUT.png   (an unlit strip, lit)")
    light(Image.open(sys.argv[1])).save(sys.argv[2])
    print("wrote", sys.argv[2])
