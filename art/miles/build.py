"""Game model of Miles: thins the sculpt, unwraps it, paints textures from paint.py, adds bones and weights, writes miles.glb.
Usage: build.py <all.npz from the sculpt> <hair.npz> <output folder>"""
import json, os, struct, sys, time
from concurrent.futures import ThreadPoolExecutor
import fast_simplification
import numpy as np
import xatlas
from PIL import Image
import hair, head, limbs, outfit, paint
from sdf import normals, step

SIZE = int(os.environ.get("SIZE", 2048))
HS, HO = limbs.HEAD_SCALE, limbs.HEAD_AT
to_head = lambda p: [(p[i] - HO[i]) / HS for i in range(3)]
# part: (triangles, field, texture density, mirrored partner)
PARTS = dict(jacket=(11000, outfit.jacket, 1.0, 0), tee=(900, outfit.tee, .7, 0), hem=(2600, outfit.hoodie_hem, .8, 0), hood=(2800, outfit.hood, .9, 0), jeans=(7000, outfit.jeans, .85, 0), pocket=(700, outfit.pocket, 1.0, 0),
             head=(12000, lambda p: head.head(to_head(p)) * HS, 2.0, 0), handL=(2300, limbs.hand, 1.3, 1), shoeL=(2600, limbs.shoe, 1.5, 1), lacesL=(900, limbs.laces, .8, 1))
BONES = [("Hips", None, (0, 1, 98)), ("Spine", 0, (0, 1.5, 108)), ("Chest", 1, (0, 1.5, 122)), ("Neck", 2, (0, 1.4, 152)), ("Head", 3, (0, .6, 160))]
for s, sx in (("L", 1), ("R", -1)):
    n = len(BONES); m = np.array([sx, 1, 1])
    BONES += [("Arm" + s, 2, outfit.SH * m), ("ForeArm" + s, n, outfit.EL * m), ("Hand" + s, n + 1, outfit.WR * m), ("Leg" + s, 0, (9.4 * sx, .8, 93)), ("Shin" + s, n + 3, (11.9 * sx, .4, 54)), ("Foot" + s, n + 4, (14.3 * sx, 3.5, 11)), ("Toe" + s, n + 5, (15.6 * sx, -11, 3))]
for s, sx in (("L", 1), ("R", -1)):          # the four fingers curl together: knuckles, then middle joints
    for n, l in (("Fingers", 8.6), ("Tips", 12.3)): BONES.append((n + s, len(BONES) - 1 if n == "Tips" else [b[0] for b in BONES].index("Hand" + s), (limbs.W0 + limbs.L * l * limbs.HS) * [sx, 1, 1]))
ID = {b[0]: i for i, b in enumerate(BONES)}


def weights(name, v):
    x, y, z = v.T; w = np.zeros((len(v), len(BONES)))
    def spine(k=1.0):
        a, b = step(101, 111, z), step(114, 128, z)
        w[:, 0] += k * (1 - a); w[:, 1] += k * a * (1 - b); w[:, 2] += k * a * b
    base = name.rstrip("LR") if name[:-1] in ("hand", "shoe", "laces", "pocket") else name
    if base in ("jacket", "vest", "arms", "bare", "coat"):
        p = [x, y, z]; t, r, _ = outfit.arm(p); side = step(-3, 3, outfit.section(p, outfit.TORSO) - (r - outfit.SLEEVE(t)[0]))
        k = side * step(-.35, .30, t); e = step(.78, 1.22, t)
        for s, on in (("L", x > 0), ("R", x <= 0)): w[on, ID["Arm" + s]] = (k * (1 - e))[on]; w[on, ID["ForeArm" + s]] = (k * e)[on]
        spine(1 - k)
        if base == "bare": a = w[:, 2] * step(147, 153, z); w[:, 2] -= a; w[:, 3] += a
        if base == "coat":                       # the skirt of a long coat swings with the legs
            a = w[:, 0] * step(101, 80, z) * .97; w[:, 0] -= a; l = step(-6, 6, x); w[:, ID["LegL"]] += a * l; w[:, ID["LegR"]] += a * (1 - l)
    elif base in ("tee", "hem", "belt", "hipchain", "strap"): spine()
    elif base == "figure": a = step(147, 153, z); spine(1 - a); w[:, 3] += a
    elif base in ("jeans", "pocket", "cargo"):
        k, l, q = step(99, 80, z), step(-1, 1, x / (.4 + 2.8 * step(66, 90, z))), step(62, 46, z); w[:, 0] = 1 - k
        for s, a in (("L", l), ("R", 1 - l)): w[:, ID["Leg" + s]] = k * a * (1 - q); w[:, ID["Shin" + s]] = k * a * q
        if base == "cargo": a = w[:, 0] * step(101, 111, z); w[:, 0] -= a; w[:, 1] += a      # high waist bends with the spine
    elif base == "hand":
        l, t, _ = limbs.hand_frame([np.abs(x), y, z]); on = step(4.95, 4.6, t); a, b = on * step(7.6, 9.4, l), on * step(11.5, 13.1, l)
        for k, q in (("Hand", 1 - a), ("Fingers", a * (1 - b)), ("Tips", a * b)): w[:, ID[k + name[-1]]] = q
    elif base in ("shoe", "laces"):
        f = limbs.shoe_frame([np.abs(x), y, z])[1]; t = step(18.5, 24, f) * (base == "shoe"); w[:, ID["Toe" + name[-1]]] = t; w[:, ID["Foot" + name[-1]]] = 1 - t
    elif base == "head": a, b = step(147, 153, z), step(153, 161, z); w[:, 2] = 1 - a; w[:, 3] = a * (1 - b); w[:, 4] = a * b
    elif base == "mane": a = step(140, 158, z); w[:, 4] = a; w[:, 2] = 1 - a      # long hair lies on the back
    elif base in ("hood", "collar", "chain0", "chain1", "tag"): w[:, 2] = 1
    else: w[:, 4] = 1
    return w


def thin(v, f, n):
    if len(f) <= n: return v.astype("f4"), f
    v, f = fast_simplification.simplify(v.astype("f4"), f.astype("i4"), target_count=n); return v, f


def raster(uv, f, v, nrm, SIZE):
    """World position and normal under every texel."""
    pos, nor, hit = np.zeros((SIZE, SIZE, 3), "f4"), np.zeros((SIZE, SIZE, 3), "f4"), np.zeros((SIZE, SIZE), bool); P = uv * SIZE - .5
    for t in f:
        a, b, c = P[t]; lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1, 0); hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 2, SIZE)
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; l2 = 1 - l0 - l1
        m = (l0 > -.02) & (l1 > -.02) & (l2 > -.02)
        if not m.any(): continue
        L = np.stack([l0[m], l1[m], l2[m]], 1); pos[Y[m], X[m]] = L @ v[t]; nor[Y[m], X[m]] = L @ nrm[t]; hit[Y[m], X[m]] = True
    return pos, nor, hit


IRIS = .8                            # smaller = bigger iris
MARKS = dict(mole=1.0, jaw=1.0)      # drawn on the face; people.py turns them off


def colour(name, p):
    if name == "head":
        q = (p - HO) / HS; m, up = head.lip_mask(q); c = np.tile(paint.SKIN, (len(q), 1)); c = paint.lay(c, m, (138, 82, 66)); c = paint.lay(c, m * up, (88, 48, 38))
        ax = np.abs(q[:, 0]); blush = np.exp(-(((ax - 4.6) / 1.8) ** 2 + ((q[:, 2] + 2.4) / 1.5) ** 2)) * (q[:, 1] < -4); c = paint.lay(c, blush * .08, (188, 98, 62)); jaw = step(-3.5, -9.0, q[:, 2] + .35 * np.maximum(ax - 3, 0)) * step(-14, -11, q[:, 2]); c = paint.lay(c, jaw * .13 * MARKS["jaw"], (70, 42, 36))    # faint shaved shadow
        c = paint.lay(c, step(.9, 1.5, q[:, 2]) * step(3.0, 1.6, q[:, 2]) * step(5.8, 5.0, ax) * (q[:, 1] < -5) * .15, (108, 58, 40))   # soft eyeshade under the brow
        r = q[:, 2] + head.shorten(q[:, 2]) * .30; f = q[:, 1] < -5; dim = (84, 46, 34)          # painted shading, like the sheet
        c = paint.lay(c, np.exp(-(((ax - .84) / .42) ** 2 + ((r + 3.70) / .24) ** 2)) * f * .95, (38, 20, 17))                       # nostrils
        c = paint.lay(c, np.exp(-((ax / 2.2) ** 4 + ((r + 4.0) / .42) ** 2)) * f * .45, dim); c = paint.lay(c, np.exp(-((ax / 2.0) ** 4 + ((r + 8.25) / .45) ** 2)) * f * .55, dim)   # under the nose and the lower lip
        zm = head.lip_curves(ax)[1]; c = paint.lay(c, np.exp(-((r - zm) / .09) ** 2) * step(head.MOUTH + .25, head.MOUTH - .1, ax) * f * .85, (40, 20, 18))       # the line of the mouth
        c = paint.lay(c, np.exp(-(((ax - 1.35 - .10 * (r + 3)) / .45) ** 2)) * step(-3.6, -2.4, r) * step(1.6, .2, r) * f * .32, dim)   # sides of the bridge
        u = (ax - head.EYE[0]) / head.EYE_W; hu, hl = head.eyelid_heights(np.clip(u, -1, 1)); e = q[:, 2] - head.EYE[2]
        c = paint.lay(c, np.exp(-((e - hu - .52 + .10 * u * u) / .07) ** 2) * step(1.12, .9, np.abs(u)) * f * .75, (66, 34, 26))       # fold of the lid
        c = paint.lay(c, step(.62, .0, e - hu) * step(-.3, .1, e - hu) * step(1.3, .9, np.abs(u)) * f * .30, dim); c = paint.lay(c, np.exp(-((e - hl + .10) / .10) ** 2) * step(1.05, .8, np.abs(u)) * f * .45, dim)
        c = paint.lay(c, step(.17, .10, np.hypot(q[:, 0] - 4.3, q[:, 2] + 1.95)) * (q[:, 1] < -5) * MARKS["mole"], (74, 40, 30))                         # his mole
        c = paint.lay(c, step(.30, .12, hair.cap(q.T)), (30, 22, 24))                                                               # scalp under the locs
        return paint.lay(c, step(-11.5, -14, q[:, 2]) * .35, (112, 62, 42))
    flat = dict(tee=(26, 23, 30), hem=(226, 210, 180), hood=(230, 214, 184), lacesL=(236, 228, 212))
    if name in flat:
        c = np.tile(np.array(flat[name], float), (len(p), 1))
        if name in ("hem", "hood"): c = c * (.97 + .03 * np.cos(p[:, 2] * 14))[:, None]
        return c
    return paint.PAINT[name.rstrip("L")](p)


def make(d, parts, paints, extras, path, SIZE):
    """One model: thinned, unwrapped, rigged. paints: {texture file ending: colour(name, points)}, so one body can have several looks."""
    t0 = time.time(); done = {}
    for k, (n, field, dens, pair) in parts.items():
        v, f = thin(d[k + "_v"], d[k + "_f"], n); done[k] = (v, f, normals(field, v, .12))
    at = xatlas.Atlas()
    for k, (v, f, n) in done.items(): at.add_mesh(v * parts[k][2], f.astype("u4"))
    co, po = xatlas.ChartOptions(), xatlas.PackOptions(); co.max_iterations = 1; co.normal_deviation_weight = 1.2; po.resolution = SIZE; po.padding = 5; po.bilinear = True
    at.generate(co, po); print("unwrap", at.width, at.height, round(time.time() - t0, 1), "s")
    prims = {m: dict(v=[], n=[], uv=[], c=[], w=[], f=[], base=0) for m in ("body", "hair", "eye", "metal", "dark")}
    def add(mat, name, v, f, n, uv=None, c=(1, 1, 1)):
        q = prims[mat]
        if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * n[f].sum(1)).sum() < 0: f = f[:, ::-1]      # outside faces out
        q["v"].append(v); q["n"].append(n); q["uv"].append(np.zeros((len(v), 2)) if uv is None else uv); q["c"].append(np.broadcast_to(np.asarray(c, float), (len(v), 3))); q["w"].append(weights(name, v)); q["f"].append(f + q["base"]); q["base"] += len(v)
    img = {t: np.zeros((SIZE, SIZE, 3)) for t in paints}; full = np.zeros((SIZE, SIZE), bool); jobs = []
    for i, k in enumerate(done):
        v, f, n = done[k]; mp, idx, uv = at[i]; V, N = v[mp], n[mp]; uv = uv * [at.width / max(at.width, at.height), at.height / max(at.width, at.height)] if at.width != at.height else uv
        add("body", k, V, idx.astype(int), N, uv)
        if parts[k][3]: add("body", k[:-1] + "R", V * [-1, 1, 1], idx.astype(int)[:, ::-1], N * [-1, 1, 1], uv)
        jobs.append((k, uv, idx, V, N))
    def bake(j):
        k, uv, idx, V, N = j; pos, nor, hit = raster(uv, idx, V, N, SIZE); p, n = pos[hit], nor[hit]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; field = parts[k][1]
        ao = np.zeros(len(p), "f4")
        for i in range(0, len(p), 400000):
            q, m = p[i:i + 400000], n[i:i + 400000]; e = (.8, 2.2) if k != "head" else (.5, 1.2)
            ao[i:i + 400000] = sum(np.clip(field([q[:, a] + m[:, a] * r for a in range(3)]) / r, 0, 1) for r in e) / 2       # crevices: how open is it just above the surface
        return hit, {t: c(k, p) * (.42 + .58 * ao ** .9)[:, None] for t, c in paints.items()}
    with ThreadPoolExecutor(4) as ex:
        for hit, c in ex.map(bake, jobs):
            for t in paints: img[t][hit] = c[t]
            full |= hit
    print("painted", round(time.time() - t0, 1), "s", "used", round(full.mean(), 2))
    for _ in range(6):                                              # bleed colours past the seams
        step4 = [((dy, dx), np.roll(full, (dy, dx), (0, 1))) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))]; cnt = sum(s.astype(float) for _, s in step4); g = ~full & (cnt > 0)
        for i in img.values(): i[g] = sum(np.roll(i, o, (0, 1))[g] * s[g][:, None] for o, s in step4) / cnt[g][:, None]
        full |= g
    for t, i in img.items(): Image.fromarray(np.clip(i, 0, 255).astype("u1")).save(path + t + ".png", optimize=True)
    def smooth(v, f):
        w = v - v.mean(0)
        if (w[f[:, 0]] * np.cross(w[f[:, 1]], w[f[:, 2]])).sum() < 0: f = f[:, ::-1]
        n = np.zeros_like(v, "f8"); q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], q) for i in range(3)]; key = np.round(v * 50).astype("i8"); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); s = np.stack([np.bincount(inv, n[:, i]) for i in range(3)], 1)[inv]; return s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-9)
    extras(add, smooth)
    import trimesh
    s = trimesh.creation.icosphere(3, 1.0); dv, df = np.asarray(s.vertices), np.asarray(s.faces); keep = (dv[df][:, :, 1] < .25).all(1); df = df[keep]
    for sx in (1, -1):
        e = dv * head.EYE_R * .975 + getattr(head, "BALL", head.EYE) * [sx, 1, 1]; u = (e[:, 0] - head.EYE[0] * sx) / (head.EYE_R * .975)
        add("eye", "eye", e * HS + HO, df[(np.abs(u[df]).max(1) * head.EYE_R < head.EYE_W + .1) & (dv[df][:, :, 1].max(1) < .1)], dv, np.stack([.5 + u * IRIS, .5 - dv[:, 2] * IRIS], 1))      # only the part a lid can uncover
    prims = {k: q for k, q in prims.items() if q["f"]}
    write(path + ".glb", prims); print("tris", {k: sum(len(f) for f in q["f"]) for k, q in prims.items()}, round(time.time() - t0, 1), "s")


def main(src, hsrc, out):
    d = np.load(src)
    def extras(add, smooth):
        h = np.load(hsrc); v, f, uv, _, _ = hair.tubes(h["P"], h["R"], 8, 12); v = v * HS + HO
        add("hair", "hair", v, f, smooth(v, f), uv * [1, 3])
        for k, n, c in (("cap", 900, (24, 17, 18)), ("brow", 500, (30, 21, 22)), ("lash", 700, (16, 11, 13))): v, f = thin(d[k + "_v"], d[k + "_f"], n); add("dark", k, v, f, smooth(v, f), None, (np.array(c) / 255) ** 2.2)
        for k in ("chain0", "chain1", "tag", "hoopL", "hoopR"): v, f = thin(d[k + "_v"], d[k + "_f"], 2400 if "chain" in k else 260); add("metal", k, v, f, smooth(v, f), None, (.42, .42, .48))
    make(d, PARTS, {"_body": colour}, extras, out + "miles", SIZE)
    y, x = np.mgrid[0:256, 0:256] / 255 - .5; r = np.hypot(x, y) / .8 / .76; e = np.full((256, 256, 3), 222.)
    lay = lambda m, c: e.__setitem__(slice(None), e * (1 - m[..., None]) + np.array(c, float) * m[..., None])
    lay(step(.47, .45, r), (14, 9, 9)); lay(step(.405, .385, r), (26, 16, 13)); lay(step(.40, .10, np.hypot(x, y - .16) / .8), (50, 30, 22)); lay(step(.215, .195, r), (13, 9, 11)); lay(step(-.02, -.12, y) * .5, (70, 50, 62)); lay(step(.05, .038, np.hypot(x + .10, y + .045)), (255, 255, 255)); lay(step(.04, .03, np.hypot(x - .08, y - .09)) * .35, (255, 236, 214))
    Image.fromarray(e.astype("u1")).save(out + "miles_eye.png")
    Y, X = np.mgrid[0:256, 0:128]; tw = (Y / 256 * 7 + X / 128 * 1.0 + .06 * np.sin(X / 128 * 12.57 + Y * .1)) % 1; rope = np.sin(np.pi * tw) ** .5; fz = np.random.default_rng(1).random((256, 128)); c = np.array([27, 21, 24.])[None, None] * (.62 + .30 * rope + .10 * fz)[..., None]; c += 0
    Image.fromarray(np.clip(c, 0, 255).astype("u1")).save(out + "miles_loc.png")


RESHAPE = None                       # points -> points: makes a finished body, bones and all, into somebody of another build


def reshape(v, n):
    """The points moved, and the way they face turned with them."""
    e = .05; J = np.stack([(RESHAPE(v + d) - RESHAPE(v - d)) / (2 * e) for d in np.eye(3) * e], 2); n = np.stack([(np.cross(J[:, :, 1], J[:, :, 2]) * n[:, :1] + np.cross(J[:, :, 2], J[:, :, 0]) * n[:, 1:2] + np.cross(J[:, :, 0], J[:, :, 1]) * n[:, 2:])], 0)[0]
    return RESHAPE(v), n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


def write(path, prims):
    if RESHAPE:
        for q in prims.values(): v, n = reshape(np.concatenate(q["v"]).astype(float), np.concatenate(q["n"]).astype(float)); q["v"], q["n"] = [v], [n]
    blob, views, acc = b"", [], []
    g = lambda a: np.asarray(a, float)[:, [0, 2, 1]] * [1, 1, -1]
    def put(a, kind, comp, target=34962, **k):
        nonlocal blob
        b = a.tobytes(); view = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); view.update(dict(target=target) if target else {}); views.append(view); blob += b + b"\0" * (-len(b) % 4); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **k)); return len(acc) - 1
    P = []
    for i, q in enumerate(prims.values()):
        v = (g(np.concatenate(q["v"])) / 100).astype("f4"); w = np.concatenate(q["w"]); top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1); tw /= tw.sum(1, keepdims=True); c = np.c_[np.concatenate(q["c"]), np.ones(len(v))]
        P.append(dict(material=i, indices=put(np.concatenate(q["f"]).reshape(-1).astype("u4"), "SCALAR", 5125, 34963), attributes=dict(POSITION=put(v, "VEC3", 5126, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(g(np.concatenate(q["n"])).astype("f4"), "VEC3", 5126), TEXCOORD_0=put(np.concatenate(q["uv"]).astype("f4"), "VEC2", 5126),
                 COLOR_0=put((c * 65535).astype("u2"), "VEC4", 5123, normalized=True), JOINTS_0=put(top.astype("u2"), "VEC4", 5123), WEIGHTS_0=put(tw.astype("f4"), "VEC4", 5126))))
    at = np.array([b[2] for b in BONES], float); at = g(RESHAPE(at) if RESHAPE else at) / 100; nodes = [dict(name=b[0], translation=(at[i] - (at[b[1]] if b[1] is not None else 0)).tolist()) for i, b in enumerate(BONES)]
    for i, b in enumerate(BONES):
        if b[1] is not None: nodes[b[1]].setdefault("children", []).append(i)
    ibm = np.tile(np.eye(4, dtype="f4"), (len(BONES), 1, 1)); ibm[:, 3, :3] = -at
    n = len(BONES); nodes += [dict(name="Miles", mesh=0, skin=0), dict(name="Rig", children=[0, n])]
    js = json.dumps(dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[n + 1])], nodes=nodes, meshes=[dict(name="Miles", primitives=P)], skins=[dict(joints=list(range(n)), skeleton=0, inverseBindMatrices=put(ibm.reshape(len(BONES), 16), "MAT4", 5126, None))], materials=[dict(name=k) for k in prims], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); js += b" " * (-len(js) % 4)
    with open(path, "wb") as h: h.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


if __name__ == "__main__": main(*sys.argv[1:4])
