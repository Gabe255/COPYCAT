"""Last touches to a face: no glints on the thin rims of lids and nostrils, no black specks in the corners of the mouth. surface.py calls it; run alone it does the same to finished files."""
import glob, json, struct, sys
import numpy as np


def tidy(v, n, u, c, wide):
    skin = (u[:, 0] < 1.5) & (c[:, 1] < 1000) & (v[:, 2] > .035) & (v[:, 1] > 1.60) & (v[:, 1] < 1.77); i = np.where(skin)[0]; p, m = v[i], n[i].astype(float); new = m.copy()
    for k in range(len(i)):
        w = np.maximum(1 - ((p - p[k]) ** 2).sum(1) / .009 ** 2, 0) * np.maximum(m[:, 2], .02); new[k] = (m * w[:, None]).sum(0)
    new /= np.linalg.norm(new, axis=1, keepdims=True) + 1e-9; t = np.clip(((m * new).sum(1) - .93) / (.55 - .93), 0, 1)[:, None] * .9
    m = m * (1 - t) + new * t; n[i] = m / np.linalg.norm(m, axis=1, keepdims=True)
    inside = u[:, 0] > 1.5; t = np.clip((np.abs(v[inside, 0]) / wide - .50) / .28, 0, 1)[:, None]; c[inside, :3] = (c[inside, :3] * (1 - t) + np.array([.20, .095, .08]) * 65535 * t).astype("u2")


if __name__ == "__main__":
    for path in sys.argv[1:]:
        raw = bytearray(open(path, "rb").read()); size = struct.unpack("<I", raw[12:16])[0]; doc = json.loads(raw[20:20 + size])
        A = next(q for m in doc["meshes"] for q in m["primitives"] if doc["materials"][q["material"]]["name"] == "body")["attributes"]

        def get(i, k, t):
            a = doc["accessors"][i]; b = doc["bufferViews"][a["bufferView"]]; return np.frombuffer(raw, t, a["count"] * k, 28 + size + b.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
        tidy(get(A["POSITION"], 3, "f4"), get(A["NORMAL"], 3, "f4"), get(A["TEXCOORD_0"], 2, "f4"), get(A["COLOR_0"], 4, "u2"), .026 if any(w in path for w in ("jade", "lex", "elena", "lady", "sun", "blazer", "mom")) else .034)
        open(path, "wb").write(raw)
