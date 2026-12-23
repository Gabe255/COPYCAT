"""Daytime for a city, laid next to the night it already has: the night's own light is not touched.
  daylight.py split raw.npz <prefix>                     -> <prefix>sky.npz, <prefix>sun.npz: the same city under nothing but sky, and nothing but sun; bake.py each of them
  daylight.py add raw.npz sky_light.npz sun_light.npz <block.glb>      each corner gets a second colour: sqrt(paint x daylight / 6), and how much of that is the sun
  daylight.py probes raw.npz sky_probes.npz sun_probes.npz <out.png>   the same for people (probes.py)"""
import json, struct, sys
from pathlib import Path
import numpy as np

exec(Path(__file__).with_name("export.py").read_text().split("\nmain(*sys.argv")[0])
SUN = (.38, -.60, .70)                                                 # towards it: over the right shoulder of anybody facing the shops
AT_NOON = dict(windows=.10, glow=.30, towers=.62, lobby=.30, lot=.30, reel=.25, leds=.6, rooms=.45, neon=.3)      # things with a light of their own, seen in daylight


def split(raw, to):
    d = dict(np.load(raw)); none = np.zeros((0, 9))
    np.savez(to + "sky.npz", **{**d, "lights": none, "mood": np.array([.50, .70, 1., .86, .92, 1., 1., 0., 1, 1, 1, *SUN])})
    np.savez(to + "sun.npz", **{**d, "lights": none, "mood": np.array([1., 1, 1, 1, 1, 1, 0., 4.2, 1., .93, .80, *SUN])})


def two(sky, sun):
    """Both lights together, and how much of it is sun."""
    t = sky + sun; return t, sun.sum(-1) / np.maximum(t.sum(-1), 1e-4)


def pack(col, part):
    """Red and green in one number, blue and sun in the other: Godot's light renderer only passes whole numbers through properly here."""
    b = (np.c_[np.sqrt(np.clip(col / RANGE, 0, 1)), part] * 255).round(); return np.c_[b[:, 0] * 256 + b[:, 1], b[:, 2] * 256 + b[:, 3]].astype("<f4")


def smooth(L, f):
    for _ in range(12):                                                # corners hidden under props: borrow from their neighbours
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); dark = L.max(1) < .02; e = e[dark[e[:, 0]] & ~dark[e[:, 1]]]
        if not len(e): break
        n = np.bincount(e[:, 0], minlength=len(L)); new = np.stack([np.bincount(e[:, 0], L[e[:, 1], i], len(L)) for i in range(3)], 1); L[n > 0] = new[n > 0] / n[n > 0, None]
    return L


def add(raw, sky, sun, glb):
    d = np.load(raw); v, f, m, mats = d["v"], d["f"], d["m"], list(d["mats"]); c = np.clip(d["c"], 0, None)
    sky, sun = smooth(np.load(sky)["light"].astype(float), f), np.load(sun)["light"].astype(float); light, part = two(sky + np.array([.12, .13, .16]), sun); day = c * light      # nothing outdoors is black at noon
    for i, name in enumerate(mats):
        if name in GLOWS:
            q = np.unique(f[m == i]); own = c[q] / np.maximum(c[q].max(1, keepdims=True), 1.)
            day[q], part[q] = own * AT_NOON.get(name, 1.1), .45
    out = pack(day, part)
    b = Path(glb).read_bytes(); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); blob = bytearray(b[28 + n:])
    where = {}                                                         # corner -> its number, told apart by place, picture and piece of paint
    old = lambda a: np.frombuffer(blob, dict([(5126, "<f4"), (5123, "<u2")])[js["accessors"][a]["componentType"]], js["accessors"][a]["count"] * int(js["accessors"][a]["type"][-1]), js["bufferViews"][js["accessors"][a]["bufferView"]]["byteOffset"]).reshape(js["accessors"][a]["count"], -1).copy()
    q = np.c_[v[:, [0, 2, 1]] * [1, 1, -1], d["uv"]].astype("<f4"); used = [np.unique(f[m == i]) for i in range(len(mats))]
    book = [{q[k].tobytes(): k for k in used[i]} for i in range(len(mats))]
    for mesh in js["meshes"]:
        for p in mesh["primitives"]:
            a = p["attributes"]; key = np.c_[old(a["POSITION"]), old(a["TEXCOORD_0"])]; ids = [book[p["material"]][k.tobytes()] for k in key]
            x = out[ids].tobytes(); js["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(x), target=34962)); blob += x
            js["accessors"].append(dict(bufferView=len(js["bufferViews"]) - 1, componentType=5126, count=len(ids), type="VEC2")); a["TEXCOORD_2"] = len(js["accessors"]) - 1
    js["buffers"][0]["byteLength"] = len(blob); j = json.dumps(js).encode(); j += b" " * (-len(j) % 4)
    Path(glb).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print("daylight added", len(blob) // 1000000, "MB; mean", day.mean(0).round(2), "sun", part.mean().round(2))


def probes(raw, sky, sun, png):
    from PIL import Image
    a, b = np.load(sky)["light"].astype(float), np.load(sun)["light"].astype(float); F, H, W = a.shape[:3]
    dark = a.max((3, 4)) < .02
    for L in (a, b):
        left = dark.copy()
        for _ in range(60):
            if not left.any(): break
            ok = np.pad((~left).astype(float), ((0, 0), (1, 1), (1, 1))); P = np.pad(L * ~left[..., None, None], ((0, 0), (1, 1), (1, 1), (0, 0), (0, 0)))
            n = sum(np.roll(ok, s, (1, 2)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0)))[:, 1:-1, 1:-1]; t = sum(np.roll(P, s, (1, 2)) for s in ((0, 1), (0, -1), (1, 0), (-1, 0)))[:, 1:-1, 1:-1]
            new = left & (n > 0); L[new] = t[new] / n[new][:, None, None]; left &= ~new
    t, part = two(a + .05, b); x = np.concatenate([np.sqrt(np.clip(t / RANGE, 0, 1)), part[..., None]], -1).transpose(0, 1, 3, 2, 4).reshape(F * H, W * 6, 4)
    Image.fromarray((x * 255).round().astype("u1")).save(png, optimize=True); print("probes", W, H, Path(png).stat().st_size // 1024, "KB mean", t.mean().round(2))


dict(split=split, add=add, probes=probes)[sys.argv[1]](*sys.argv[2:])
