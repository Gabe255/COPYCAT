"""Puts colour, light and geometry together: game/assets/westbrook/block.glb (split into pieces so off-screen parts are skipped) + collision."""
import json, struct, sys
from pathlib import Path
import numpy as np

EXPOSE, RANGE = 1.18, 6.0
GLOWS = ("windows", "signs", "marks", "glow", "towers", "neon", "vice", "north", "lobby", "lot", "reel", "leds", "rooms")


def finish_light(d, col, glow, city):
    """Grade baked irradiance before encoding. Coordinates are metres, Z up."""
    v, c = d["v"], d["c"]
    grades = {
        "losangeles": ((.48, .53, .77), (1.16, .95, .65), .68),
        "miami": ((.66, .48, .83), (1.36, .78, 1.03), .78),
        "westbrook": ((.68, .64, .83), (1.22, .96, .78), .52),
    }
    if city not in grades:
        return col
    shadow, sun, spill = grades[city]
    # Separate paint from illumination so black paint doesn't turn blue in sunlight.
    energy = col.sum(1) / np.maximum(c.sum(1), .08)
    key = np.clip((energy - .65) / 1.55, 0, 1)[:, None]
    key = key * key * (3 - 2 * key)
    light = col * (shadow + key * np.subtract(sun, shadow))

    light += c * spill * lamp_bounce(v, d["lights"])
    light *= contact_shade(v, d["f"], d["mats"][d["m"]])[:, None]
    return np.where(glow[:, None], col, light)


def lamp_bounce(v, lights):
    # Soft pools from practical lights, including fixtures above storefront signs.
    # Sort once so each lamp visits only a narrow strip of the block.
    order = v[:, 0].argsort()
    xs = v[order, 0]
    bounce = np.zeros(v.shape)
    for x, y, z, r, g, b, power, _size, _ in lights:
        radius = np.clip(np.sqrt(power) * .42, 2, 8)
        lo, hi = xs.searchsorted([x - radius, x + radius])
        ids = order[lo:hi]
        delta = v[ids] - (x, y, z)
        weight = np.maximum(1 - np.sum(delta * delta, axis=1) / radius**2, 0)
        bounce[ids] += weight[:, None]**3 * (r, g, b) * min(power / 180, 1.6)
    return bounce / (1 + bounce)


def contact_shade(v, f, material):

    # Slice upright solids just above the curb. Sample their footprints along
    # triangle edges so long walls and thin poles both ground the nearby paving.
    solid = f[~np.isin(material, (*GLOWS, "col", "fence", "leaves", "frond"))]
    z = v[solid, 2]
    cut = solid[(z.min(1) < .32) & (z.max(1) >= .32)]
    ground = np.unique(f[np.isin(material, ("asphalt", "sidewalk", "concrete", "grass", "sand", "plain"))])
    ground = ground[np.abs(v[ground, 2] - .08) < .2]
    distance = np.ones(len(v))
    paving = ground[v[ground, 0].argsort()]
    px = v[paving, 0]
    for tri in v[cut]:
        a, b, h = tri[tri[:, 2].argsort()]
        tip, ends = (a, (b, h)) if b[2] >= .32 else (h, (a, b))
        p, q = [tip[:2] + (end[:2] - tip[:2]) * ((.32 - tip[2]) / (end[2] - tip[2])) for end in ends]
        lo, hi = px.searchsorted([min(p[0], q[0]) - 1, max(p[0], q[0]) + 1])
        ids = paving[lo:hi]
        offset = v[ids, :2] - p
        edge = q - p
        t = np.clip((offset @ edge) / max(edge @ edge, 1e-8), 0, 1)
        distance[ids] = np.minimum(distance[ids], np.linalg.norm(offset - t[:, None] * edge, axis=1))
    return 1 - .64 * (1 - distance)**2


def main(raw, light, out):
    d = np.load(raw); L = np.load(light)["light"]; v, uv, f, c, m, mats = d["v"], d["uv"], d["f"], d["c"], d["m"], list(d["mats"])
    for _ in range(12):                                            # corners hidden under props baked black: borrow light from their neighbours
        dark = L.max(1) < .03
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); e = e[dark[e[:, 0]] & ~dark[e[:, 1]]]
        if not len(e): break
        n = np.bincount(e[:, 0], minlength=len(v)); new = np.stack([np.bincount(e[:, 0], L[e[:, 1], i], len(v)) for i in range(3)], 1); L[n > 0] = new[n > 0] / n[n > 0, None]
    glow = np.zeros(len(v), bool); glow[f[np.isin(m, [mats.index(g) for g in GLOWS if g in mats])].ravel()] = True
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); n = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1)
    for _ in range(2): L = L * .5 + .5 * np.stack([np.bincount(e[:, 0], L[e[:, 1], i], len(v)) for i in range(3)], 1) / n[:, None]                 # soften leftover grain
    t = L.max(1, keepdims=True); L = L * np.where(t > .9, (.9 + (t - .9) / (1 + (t - .9) * .55)) / np.maximum(t, 1e-6), 1)                    # hot spots under lamps roll off instead of burning out
    c = np.where(glow[:, None], c, c + np.array([.022, .020, .029]) * np.clip(1 - c.max(1, keepdims=True) / .08, 0, 1)); L = L + np.array([.115, .095, .190])      # nothing out here is truly black
    col = np.where(glow[:, None], c, c * L * EXPOSE)
    col = finish_light(d, col, glow, Path(out).name)
    col = np.sqrt(np.clip(col / RANGE, 0, 1))                      # square root keeps the dark end smooth in 8 bits
    mid = v[f].mean(1); cut = json.loads(str(d["cut"])); x0, y0, w, h, nx, ny = cut["grid"]; names = {100: "far"}
    piece = np.clip((mid[:, 0] - x0) // w, 0, nx - 1).astype(int) * ny + np.clip((mid[:, 1] - y0) // h, 0, ny - 1).astype(int)
    for i, (name, b) in enumerate(cut["zones"].items()): names[101 + i] = name; piece[np.all((mid > b[::2]) & (mid < b[1::2]), 1)] = 101 + i
    far = np.hypot(mid[:, 0] - cut["far"][0], mid[:, 1] - cut["far"][1]) > cut["far"][2]
    if "near" in cut: a, b, c, e = cut["near"]; far &= ~((mid[:, 0] > a) & (mid[:, 0] < b) & (mid[:, 1] > c) & (mid[:, 1] < e))      # ground he can walk on, however far out
    piece[far] = 100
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
        name = names.get(int(p), f"block{int(p)}"); meshes.append(dict(name=name, primitives=prims)); nodes.append(dict(name=name, mesh=len(meshes) - 1))
    js = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name=n, doubleSided=True) for n in mats], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode()
    js += b" " * (-len(js) % 4)
    with open(out + "block.glb", "wb") as h:
        h.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    json.dump([[round(float(x), 3) for x in (l[0], l[2], -l[1], *l[3:7])] for l in d["lights"]], open(out + "lights.json", "w"))
    print("glb MB", round((28 + len(js) + len(blob)) / 1e6, 1), "pieces", len(nodes), "draws", sum(len(q["primitives"]) for q in meshes))


main(*sys.argv[1:4])
