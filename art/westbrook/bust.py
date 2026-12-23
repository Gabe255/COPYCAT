"""Turns a character head sculpt into a small marble head for the auction hall. Usage: bust.py <head sculpt npz>; writes bust.npz, which town uses."""
import sys
import numpy as np, trimesh, fast_simplification as fs

d = np.load(sys.argv[1]); V, F, n = [], [], 0
for a, b, keep in ((d["head_v"], d["head_f"], 3200), (d["brow_v"], d["brow_f"], 160), (d["eyeL_v"], d["eyeL_f"], 120), (d["eyeR_v"], d["eyeR_f"], 120)):
    v, f = fs.simplify(a.astype("f4"), b.astype("i4"), target_count=keep); m = trimesh.Trimesh(v, f, process=False); f = f if m.volume > 0 else f[:, ::-1]; V.append(v); F.append(f + n); n += len(v)
v = np.concatenate(V) / 100; f = np.concatenate(F); v = v * [.92, .97, 1.05]; print(v.min(0), v.max(0), len(f))
np.savez(__file__.replace("bust.py", "bust.npz"), v=v.astype("f4"), f=f.astype("i4"))
