"""Puts colour, light and geometry together: game/assets/westbrook/block.glb (split into pieces so off-screen parts are skipped) + collision."""
import json, struct, sys
import numpy as np

EXPOSE, RANGE = 1.18, 6.0
GLOWS = ("windows", "signs", "marks", "glow", "towers", "neon")


def main(raw, light, out):
    d = np.load(raw); L = np.load(light)["light"]; v, uv, f, c, m, mats = d["v"], d["uv"], d["f"], d["c"], d["m"], list(d["mats"])
    for _ in range(12):                                            # corners hidden under props baked black: borrow light from their neighbours
        dark = L.max(1) < .03
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); e = e[dark[e[:, 0]] & ~dark[e[:, 1]]]
        if not len(e): break
        n = np.bincount(e[:, 0], minlength=len(v)); new = np.stack([np.bincount(e[:, 0], L[e[:, 1], i], len(v)) for i in range(3)], 1); L[n > 0] = new[n > 0] / n[n > 0, None]
    glow = np.zeros(len(v), bool); glow[f[np.isin(m, [mats.index(g) for g in GLOWS if g in mats])].ravel()] = True
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); n = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1)
    L = L * .5 + .5 * np.stack([np.bincount(e[:, 0], L[e[:, 1], i], len(v)) for i in range(3)], 1) / n[:, None]                 # soften leftover grain
    L = L / (1 + L.max(1, keepdims=True) * .22)                    # hot spots under lamps roll off instead of burning out
    col = np.where(glow[:, None], c, c * L * EXPOSE)
    col = np.sqrt(np.clip(col / RANGE, 0, 1))                      # square root keeps the dark end smooth in 8 bits
    mid = v[f].mean(1); far = np.hypot(mid[:, 0] - 28, mid[:, 1] + 10) > 166
    roof = (mid[:, 0] > 5) & (mid[:, 0] < 27) & (mid[:, 1] > 8) & (mid[:, 1] < 26) & (mid[:, 2] > 17.3)
    inside = (mid[:, 0] > 8.2) & (mid[:, 0] < 27.8) & (mid[:, 1] > -24.8) & (mid[:, 1] < -9.3) & (mid[:, 2] < 6.7)
    house = (mid[:, 0] > 108.3) & (mid[:, 0] < 137.7) & (np.abs(mid[:, 1]) < 12.7) & (mid[:, 2] < 7.4)
    ix = np.clip((mid[:, 0] + 104) // 34, 0, 7).astype(int); iy = np.clip((mid[:, 1] + 126) // 36, 0, 5).astype(int)
    piece = np.where(far, 100, np.where(roof, 101, np.where(inside, 102, np.where(house, 103, ix * 6 + iy))))
    blob, views, acc, meshes, nodes = b"", [], [], [], []

    def put(a, kind, target, comp, **k):
        nonlocal blob
        b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)); blob += b + b"\0" * (-len(b) % 4)
        acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    for p in np.unique(piece):
        prims = []
        for i, name in enumerate(mats):
            g = f[(piece == p) & (m == i)]
            if not len(g): continue
            used, idx = np.unique(g, return_inverse=True); q = v[used][:, [0, 2, 1]] * [1, 1, -1]; q = q.astype("f4")
            rgba = (np.c_[col[used], np.ones(len(used))] * 65535).round().astype("u2")
            prims.append(dict(material=i, indices=put(idx.reshape(-1).astype("u4"), "SCALAR", 34963, 5125), attributes=dict(
                POSITION=put(q, "VEC3", 34962, 5126, min=q.min(0).tolist(), max=q.max(0).tolist()), TEXCOORD_0=put(uv[used].astype("f4"), "VEC2", 34962, 5126), COLOR_0=put(rgba, "VEC4", 34962, 5123, normalized=True))))
        name = {100: "far", 101: "roof", 102: "garage", 103: "house"}.get(int(p), f"block{int(p)}"); meshes.append(dict(name=name, primitives=prims)); nodes.append(dict(name=name, mesh=len(meshes) - 1))
    js = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name=n, doubleSided=True) for n in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode()
    js += b" " * (-len(js) % 4)
    with open(out + "block.glb", "wb") as h:
        h.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    json.dump([[round(float(x), 3) for x in (l[0], l[2], -l[1], *l[3:7])] for l in d["lights"]], open(out + "lights.json", "w"))
    print("glb MB", round((28 + len(js) + len(blob)) / 1e6, 1), "pieces", len(nodes), "draws", sum(len(q["primitives"]) for q in meshes))


main(*sys.argv[1:4])
