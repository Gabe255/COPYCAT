"""Marks the loose parts of a finished body, inside its .glb: how far each point follows the jaw or swings with the hair (1 - vertex alpha),
gives it teeth and a dark mouth behind the lips (points with u = 2 show their own colour), and where on the skin the eyelids take their colour from (the eyes' vertex colour). Run it after making or changing a body.
python alive.py ../../game/assets/miles/miles.glb ..."""
import json, os, struct, sys
import numpy as np
from PIL import Image
KIND = {5126: "f4", 5123: "u2", 5121: "u1", 5125: "u4"}
WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


for path in sys.argv[1:]:
    raw = bytearray(open(path, "rb").read()); size = struct.unpack("<I", raw[12:16])[0]; doc = json.loads(raw[20:20 + size]); base = 28 + size
    if "alive" in doc["asset"].get("extras", ""):
        print(path, "already done"); continue

    def get(i):
        a = doc["accessors"][i]; k = WIDE[a["type"]]; v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(raw, KIND[a["componentType"]], a["count"] * k, base + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)      # a view: writing to it writes the file
    part = {doc["materials"][q["material"]]["name"]: q["attributes"] for m in doc["meshes"] for q in m["primitives"]}
    body = part["body"]; v, n, uv, col = (get(body[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")); who = os.path.basename(path)[:-4]
    ax, y, z = abs(v[:, 0]), v[:, 1], v[:, 2]
    # the line between the lips, as the head was sculpted; right at the line the cut's two walls are told apart by which way they face
    line = 1.6390 + (6.2 * ax ** 2 if who == "lex" else 0) if who in ("jade", "lex", "elena", "lady", "sun", "blazer", "mom") else 1.6331 - 5.1 * ax ** 2
    below = np.where((abs(y - line) < .0014) & (abs(n[:, 1]) > .35), n[:, 1] > 0, y < line)
    half = .026 if who in ("jade", "lex", "elena", "lady", "sun", "blazer", "mom") else .034
    chin = step(line - .004, line - .030, y)                                          # the chin goes down whole, the lips only in the middle
    jaw = below * (1 - step(half * .35, half * (1.0 + .9 * chin), ax)) * step(.030, .060, z) * step(1.565, 1.592, y)
    col[:, 3] = ((1 - jaw) * 65535).astype("u2")
    lips = np.where((abs(y - line) < .004) & (ax < half) & (z > .03))[0]; bins = np.linspace(0, half, 9); mid = (bins[1:] + bins[:-1]) / 2
    deep = [z[lips[(ax[lips] >= p) & (ax[lips] < q)]].max(initial=.09) for p, q in zip(bins, bins[1:])]; front = np.interp(ax, mid, deep)
    if "hair" in part:
        h = get(part["hair"]["POSITION"]); get(part["hair"]["COLOR_0"])[:, 3] = ((1 - step(1.77, 1.56, h[:, 1])) * 65535).astype("u2")
    # a patch of lid whose colour is typical, given as a place on the skin picture in 1/255ths
    folder = os.path.dirname(path); skin = next(f for f in (f"{folder}/{who}_body.png", f"{folder}/{who}_0.png", f"{folder}/{who}_1.png") if os.path.exists(f))
    im = np.asarray(Image.open(skin).convert("RGB")).astype(float); near = np.where((z > .05) & (ax > .015) & (ax < .055) & (y > 1.722) & (y < 1.745) & (n[:, 2] > .3))[0]
    spot = np.round((uv[near] % 1) * 255) / 255; c = im[np.minimum((spot[:, 1] * im.shape[0]).astype(int), im.shape[0] - 1), np.minimum((spot[:, 0] * im.shape[1]).astype(int), im.shape[1] - 1)]
    typical = np.median(c, 0); pick = spot[np.argmin(abs(c - np.percentile(c, 60, 0)).sum(1))]
    eye = get(part["eye"]["COLOR_0"]); eye[:, 0] = round(pick[0] * 255) * 257; eye[:, 1] = round(pick[1] * 255) * 257; eye[:, 3] = 0
    # out with the old throat and whatever bridged the lips; in with a dark curtain and a row of teeth
    q = next(q for m in doc["meshes"] for q in m["primitives"] if q["attributes"] is body); f = get(q["indices"]).reshape(-1, 3).astype(int)
    by = (abs(y - line) < .0075) & (ax < half * 1.02) & (z > .03); skin_out = (n[:, 2] > .25) & (z > .085); throat = by & (z < front - .0045) & ~skin_out
    f = f[~(throat[f].any(1) & ~(skin_out & (z < front - .003))[f].any(1) | by[f].all(1) & (ax[f] < half * .72).all(1) & (np.ptp(jaw[f], axis=1) > .45))]
    pv, pc, pj, pf = [], [], [], []
    for back, top, low, wide, tone, hang in ((.0090, .009, -.009, .90, (.055, .012, .020), 1), (.0065, .009, .0042, .70, (.86, .82, .76), .75)):
        for i, x in enumerate(np.linspace(-1, 1, 11) * half * wide):
            a = abs(x); m = 1.6390 + (6.2 * a * a if who == "lex" else 0) if half < .03 else 1.6331 - 5.1 * a * a; zz = np.interp(a, mid, deep) - back - .010 * (a / half) ** 2
            for k, dy in enumerate((top, low)):
                pv.append((x, m + dy * (1 - .55 * (a / half / wide) ** 4 * (1 - (hang == 1) * .3)), zz)); pc.append(tone); pj.append(hang * (k if hang == 1 else 1) * (1 - step(half * .35, half, a)))
            if i: n0 = len(v) + len(pv); pf += [(n0 - 4, n0 - 3, n0 - 1), (n0 - 4, n0 - 1, n0 - 2)]
    like = lambda b: np.repeat(b[np.argmax(by & (z > front - .004))][None], len(pv), 0); new = {}
    for k, at in body.items():
        x = like(get(at)).copy()
        if k == "POSITION": x[:] = pv
        elif k == "NORMAL": x[:] = (0, 0, 1)
        elif k == "TEXCOORD_0": x[:] = (2, .5)
        elif k == "COLOR_0": x[:, :3] = np.array(pc) * 65535; x[:, 3] = (1 - np.array(pj)) * 65535
        elif k == "WEIGHTS_0": x[:] = 0; x[:, 0] = 1 if x.dtype.kind == "f" else np.iinfo(x.dtype).max
        elif k == "JOINTS_0": x[:] = 0; x[:, 0] = [doc["nodes"][b]["name"] for b in doc["skins"][0]["joints"]].index("Head")
        new[k] = np.concatenate([get(at), x])
    blob = raw[base:]
    for at, x in [(body[k], x) for k, x in new.items()] + [(q["indices"], np.concatenate([f, pf]).astype("u4").reshape(-1, 1))]:
        blob += b"\0" * (-len(blob) % 4); doc["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=x.nbytes)); a = doc["accessors"][at]
        a.update(bufferView=len(doc["bufferViews"]) - 1, byteOffset=0, count=len(x), componentType={"f4": 5126, "u2": 5123, "u1": 5121, "u4": 5125}[x.dtype.str[1:]]); blob += x.tobytes()
        if "min" in a: a["min"], a["max"] = x.min(0).tolist(), x.max(0).tolist()
    blob += b"\0" * (-len(blob) % 4); doc["buffers"][0]["byteLength"] = len(blob); doc["asset"]["extras"] = "alive"
    head = json.dumps(doc, separators=(",", ":")).encode(); head += b" " * (-len(head) % 4)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(head) + len(blob)) + struct.pack("<II", len(head), 0x4E4F534A) + head + struct.pack("<II", len(blob), 0x004E4942) + blob)
    print(who, "jaw points", int((jaw > .5).sum()), "lid colour", typical.astype(int))
