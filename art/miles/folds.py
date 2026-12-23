"""Creases in the clothes: where cloth bunches at elbows, cuffs, waist, hips, knees and ankles. Written into the alpha of a body's pictures as a height (player/toon.gdshader bends the light with it).
Run after surface.py, again whenever the body or its pictures are remade: python folds.py ../../game/assets/people/guy.glb ..."""
import glob, json, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from build import raster
KIND = {5126: "f4", 5123: "u2", 5121: "u1", 5125: "u4"}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
R = np.random.default_rng(11); WAVES = R.standard_normal((4, 9, 3)); PHASE = R.random((4, 9)) * 6.28
drift = lambda p, i, k: sum(np.sin(p @ (WAVES[i, j] * k) + PHASE[i, j]) for j in range(9)) / 3       # slow wandering, about -1..1
near = lambda x, at, w: np.exp(-((x - at) / w) ** 2)


def crease(p, arm, leg, bone, long):
    x, y, z = p.T; side = np.where(x > 0, 1, -1); q = np.c_[np.abs(x), y, z]; h = np.zeros(len(p)); at = {k: v * [1 if v[0] > 0 else -1, 1, 1] for k, v in bone.items()}

    def limb(a, b, c, length, bunch):
        """rings round a bent tube, broken up so none goes all the way"""
        A, B, C = at[a], at[b], at[c]; u1, u2 = (B - A) / np.linalg.norm(B - A), (C - B) / np.linalg.norm(C - B); L1, L2 = np.linalg.norm(B - A), np.linalg.norm(C - B)
        s1, s2 = (q - A) @ u1, (q - B) @ u2; s = np.where(s1 < L1, s1, L1 + np.maximum(s2, 0)); mid = np.where((s1 < L1)[:, None], A + s1[:, None] * u1, B + s2[:, None] * u2); r = q - mid; th = np.arctan2(r[:, 2], r[:, 0])
        o = p * [1, 1, 1] + side[:, None] * [.0, .37, .0]                       # left and right are not copies
        ph = s / length + .75 * np.sin(th + 1.3 * side) + 1.5 * drift(o, 0, 8); ring = (.5 + .5 * np.cos(6.283 * ph)) ** 1.7
        return ring * np.clip(.35 + 1.0 * drift(o, 1, 13), 0, 1) * bunch(s, L1, L1 + L2, th)
    ha = limb("ArmL", "ForeArmL", "HandL", .052, lambda s, e, w, t: .10 + .95 * near(s, e, .07) + .75 * near(s, w - .045, .05) + .55 * near(s, .05, .07))
    hl = limb("LegL", "ShinL", "FootL", .070, lambda s, k, a, t: .08 + .80 * near(s, k - .01, .075) * (.6 + .4 * np.cos(t + 1.57)) + 1.0 * near(s, a - .10, .075) + .60 * near(s, .06, .07))
    th = np.arctan2(x, z); hem = y[(arm < .2) & (leg < .3)].min() if ((arm < .2) & (leg < .3)).any() else 1.0
    pull = (.5 + .5 * np.cos(6.283 * ((y * .75 - np.abs(x) * .85 + z * .25) / .075 + 1.2 * drift(p, 2, 6)))) ** 2.2 * np.clip(.35 + .8 * drift(p, 3, 8), 0, 1)      # from the armpit across to the hip
    gather = (.5 + .5 * np.cos(th * 17 + 2.2 * drift(p, 0, 9))) ** 1.6 * np.clip(.6 + .6 * drift(p, 1, 12), 0, 1) * near(y, hem + .035, .075)
    ht = pull * (.34 + .55 * near(y, 1.34, .10) * near(np.abs(x), .17, .07)) + (0 if long else .75) * gather
    return ha * arm + hl * leg * (1 - arm) + ht * np.clip(1 - arm - leg, 0, 1)


for path in sys.argv[1:]:
    raw = open(path, "rb").read(); size = struct.unpack("<I", raw[12:16])[0]; doc = json.loads(raw[20:20 + size]); base = 28 + size; who = path[:-4].split("/")[-1]

    def get(i):
        a = doc["accessors"][i]; k = WIDE.get(a["type"], 16); v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(raw, KIND[a["componentType"]], a["count"] * k, base + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    prim = next(q for m in doc["meshes"] for q in m["primitives"] if doc["materials"][q["material"]]["name"] == "body"); A = prim["attributes"]
    v, uv, col, w, j, f = (get(A[k]) for k in ("POSITION", "TEXCOORD_0", "COLOR_0", "WEIGHTS_0", "JOINTS_0")), None, None, None, None, get(prim["indices"]).reshape(-1, 3).astype(int); v, uv, col, w, j = v
    w = w / w.sum(1, keepdims=True); names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]; bone = {}

    def walk(i, o):
        n = doc["nodes"][i]; o = o + np.array(n.get("translation", (0, 0, 0)), float); bone[n["name"]] = o
        for c in n.get("children", ()): walk(c, o)
    walk(doc["skins"][0]["joints"][names.index("Hips")], np.zeros(3))
    of = lambda *k: sum((w * np.isin(j, [i for i, n in enumerate(names) if n.startswith(b)])).sum(1) for b in k)
    extra = np.c_[of("Arm", "ForeArm", "Hand"), of("Leg", "Shin", "Foot"), np.abs(col[:, 1] / 65535 - .25) < .1].astype(float); real = (uv[f, 0] < 1.5).all(1) & (extra[f, 2] > .5).all(1)
    pictures = [p for p in glob.glob(path[:-4] + "_*.png") if p.rsplit("_", 1)[1][:-4].isdigit() or p.endswith("_body.png")]; n = Image.open(pictures[0]).size[0]
    pos, ex, hit = raster(uv, f[real], v.astype("f4"), extra.astype("f4"), n); H = np.zeros((n, n), "f4")
    H[hit] = np.clip(crease(pos[hit].astype(float), np.clip(ex[hit][:, 0], 0, 1), np.clip(ex[hit][:, 1], 0, 1), bone, who in ("elena", "suit", "officer", "rex", "vincent", "blazer", "mom", "dad")), 0, 1)
    d, (iy, ix) = distance_transform_edt(~hit, return_indices=True); H = np.where(d < 8, H[iy, ix], 0); H = gaussian_filter(H, n / 1024 * .8)
    for p in pictures: im = np.asarray(Image.open(p).convert("RGB")); Image.fromarray(np.dstack([im, (40 + H * 215).astype("u1")])).save(p, optimize=False, compress_level=6)
    print(who, len(pictures), "pictures", n, "px, cloth", round(float(hit.mean()), 2), "creased", round(float((H[hit] > .3).mean()), 2))
