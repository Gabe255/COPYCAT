"""Stitches the six street photos from tests/env.tscn into one soft all-round picture for car paint, glass and wet roads. Usage: env.py <photo folder> <out png>"""
import sys
import numpy as np
from PIL import Image, ImageFilter

D = {k: np.asarray(Image.open(f"{sys.argv[1]}/env_{k}.png").convert("RGB"), float) for k in ("px", "nx", "py", "ny", "nz", "pz")}; W, H = 512, 256; n = D["px"].shape[0]
u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); a, e = (u - .5) * 2 * np.pi, (.5 - v) * np.pi; d = np.stack([np.cos(e) * np.sin(a), np.sin(e), -np.cos(e) * np.cos(a)], -1); m = np.abs(d).argmax(-1); out = np.zeros((H, W, 3))
for k, ax, s, right, up in (("px", 0, 1, (0, 0, 1), (0, 1, 0)), ("nx", 0, -1, (0, 0, -1), (0, 1, 0)), ("py", 1, 1, (1, 0, 0), (0, 0, 1)), ("ny", 1, -1, (1, 0, 0), (0, 0, -1)), ("nz", 2, -1, (1, 0, 0), (0, 1, 0)), ("pz", 2, 1, (-1, 0, 0), (0, 1, 0))):
    q = (m == ax) & (np.sign(d[..., ax]) == s); p = d[q] / np.abs(d[q][:, ax])[:, None]; x, y = ((p @ np.array(right, float) + 1) / 2 * (n - 1)).round().astype(int), ((1 - p @ np.array(up, float)) / 2 * (n - 1)).round().astype(int); out[q] = D[k][y.clip(0, n - 1), x.clip(0, n - 1)]
im = Image.fromarray(out.astype("u1")); big = Image.new("RGB", (W * 3, H)); [big.paste(im, (i * W, 0)) for i in range(3)]; big.filter(ImageFilter.GaussianBlur(2.2)).crop((W, 0, 2 * W, H)).save(sys.argv[2])
