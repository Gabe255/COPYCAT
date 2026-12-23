"""Light for people: takes probes.py's result through the same grading as the walls (export.py) -> game/assets/<city>/probes.png
Six pictures side by side (light from +x -x +y -y +z -z), street level on top, roofs below. Alpha is the height of the floor: (metres + 10) / 60.
python grade_probes.py raw.npz probes.npz ../../game/assets/<city>/"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
exec(Path(__file__).with_name("export.py").read_text().split("\nmain(*sys.argv")[0])
raw, d, out = np.load(sys.argv[1]), np.load(sys.argv[2]), sys.argv[3]
L, at = d["light"].copy(), d["at"]; F, H, W = L.shape[:3]
dark = L.max((3, 4)) < .03                                    # spots inside solid buildings: borrow from the pavement next to them
for _ in range(60):
    if not dark.any(): break
    ok = np.pad((~dark).astype(float), ((0, 0), (1, 1), (1, 1))); P = np.pad(L * ~dark[..., None, None], ((0, 0), (1, 1), (1, 1), (0, 0), (0, 0)))
    n = sum(np.roll(ok, s, (1, 2)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0)))[:, 1:-1, 1:-1]; t = sum(np.roll(P, s, (1, 2)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0)))[:, 1:-1, 1:-1]
    new = dark & (n > 0); L[new] = t[new] / n[new][:, None, None]; dark &= ~new
t = L.max(-1, keepdims=True); L = L * np.where(t > .9, (.9 + (t - .9) / (1 + (t - .9) * .55)) / np.maximum(t, 1e-6), 1) + np.array([.115, .095, .190])
p = np.repeat(at[:, :, :, None], 6, 3).reshape(-1, 3); one = np.ones_like(p); none = np.zeros((0, 3), int)
c = finish_light(dict(v=p, c=one, lights=raw["lights"], f=none, m=np.zeros(0, int), mats=raw["mats"]), L.reshape(-1, 3) * EXPOSE, np.zeros(len(p), bool), Path(out).name)
c = np.sqrt(np.clip(c / RANGE, 0, 1)).reshape(F, H, W, 6, 3).transpose(0, 1, 3, 2, 4).reshape(F * H, W * 6, 3)
z = np.repeat(np.clip((d["floor"] + 10) / 60, 0, 1)[:, :, None], 6, 2).reshape(F * H, W * 6, 1)
Image.fromarray((np.concatenate([c, z], 2) * 255).round().astype("u1")).save(out + "probes.png", optimize=True); print("probes", W, H, Path(out + "probes.png").stat().st_size // 1024, "KB", "mean", (c ** 2 * 6).mean().round(3))
