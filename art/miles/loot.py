"""Things worth stealing: each is a stand that stays and an item that goes. Usage: loot.py <output folder> (writes loot.glb; Godot reads the nodes by name)"""
import sys
from concurrent.futures import ThreadPoolExecutor
import fast_simplification
import numpy as np
import trimesh
from skimage.measure import marching_cubes
import limbs, paint
from sdf import box, capsule, ellipsoid, length, normals, smax, smin

INK, CREAM, PLUM, GOLD, TEAL, WOOD, PINK = (34, 28, 46), (240, 226, 200), (104, 52, 150), (246, 186, 62), (52, 170, 164), (150, 96, 62), (224, 84, 130)
rod = lambda p, c, r, h, k=.6: smax(length(p[0] - c[0], p[1] - c[1]) - r, abs(p[2] - c[2]) - h, k)                    # upright
disc = lambda p, c, r, h, k=.5: smax(length(p[0] - c[0], p[2] - c[2]) - r, abs(p[1] - c[1]) - h, k)                   # facing the street
ring = lambda p, c, R, r: length(length(p[0] - c[0], p[2] - c[2]) - R, p[1] - c[1]) - r


def star(p, c, R, h):
    x, z = p[0] - c[0], p[2] - c[2]; a = (np.arctan2(x, z) + np.pi / 5) % (2 * np.pi / 5) - np.pi / 5; r = length(x, z)
    return np.maximum(r * np.cos(np.abs(a)) * .62 + r * np.sin(np.abs(a)) * 1.02 - R * .62, abs(p[1] - c[1]) - h)


def plinth(top, w=21, col=PLUM):
    return [(lambda p: box(p, (0, 0, top / 2 - 2), (w - 2, w - 2, top / 2 - 2), 2.0), col, (w, w, 0, top)), (lambda p: box(p, (0, 0, top - 2), (w, w, 2), 1.2), CREAM, (w, w, top - 5, top + 1)),
            (lambda p: box(p, (0, 0, 3), (w, w, 3), 1.2), INK, (w, w, 0, 7))]


def shoes(top):
    v = np.array([0, 0, 0.]); lo = None; out = []
    X = np.linspace(-2, 26, 57); Y = np.linspace(-24, 16, 81); Z = np.linspace(-2, 18, 41); G = np.meshgrid(X, Y, Z, indexing="ij"); d = limbs.shoe([g.astype("f4") for g in G])
    at = np.stack([g[d < 0] for g in G], 1); mid = (at.min(0) + at.max(0)) / 2; base = at[:, 2].min()
    def one(sx, dx, dy, a):
        c, s = np.cos(a), np.sin(a)
        def back(p): x, y = p[0] - dx, p[1] - dy; return [(x * c + y * s) * sx + mid[0], -x * s + y * c + mid[1], p[2] - top + base]
        return (lambda p: limbs.shoe(back(p))), (lambda p: paint.PAINT["shoe"](np.stack(back(p.T), 1))), (24, 24, top - 1, top + 17)
    return [one(1, 7.5, 0, .35), one(-1, -7.5, 1, .15)]


def chain(top):
    a = np.linspace(-2.5, 2.5, 24); links = [(9.2 * np.sin(t), -1.5 - 6.5 * np.cos(t) * .55 - 3.0, top + 9.5 - 5.5 * np.cos(t)) for t in a]
    def field(p): return np.minimum.reduce([length(length(p[0] - x, (p[2] - z) * 1.0) - 1.15, p[1] - y) - .48 if i % 2 else length(length(p[1] - y, p[2] - z) - 1.05, p[0] - x) - .48 for i, (x, y, z) in enumerate(links)])
    return [(lambda p: smin(ellipsoid(p, (0, 1, top + 5), (10, 6.5, 8.5)), rod(p, (0, 1.5, top + 13), 3.6, 5, 1.5), 3), INK, (13, 9, top - 1, top + 20))], \
           [(field, GOLD, (13, 12, top, top + 20)), (lambda p: star(p, (0, -10.2, top + 2.8), 4.6, .8), GOLD, (7, 13, top - 3, top + 9))]


THINGS = {
    "shoes": (plinth(62), shoes(62)),
    "token": (plinth(70, col=(48, 78, 158)) + [(lambda p: box(p, (0, 0, 72), (7, 4, 3), 1), INK, (9, 6, 68, 76))],
              [(lambda p: smax(disc(p, (0, 0, 89), 15, 2.2), -(length(p[0], p[2] - 89) - 12.2 + 100 * (p[1] > -1.6) * (p[1] < 1.6)), .3), GOLD, (17, 5, 72, 106)), (lambda p: star(p, (0, 0, 89), 9.5, 2.3), (255, 214, 110), (13, 4, 76, 102))]),
    "records": ([(lambda p: np.maximum(box(p, (0, 0, 40), (24, 19, 14), 1), -box(p, (0, 0, 46), (22, 17, 16), .5)), WOOD, (25, 20, 25, 55))] + [((lambda x, y: lambda p: box(p, (x, y, 13), (1.6, 1.6, 13.5), .5))(x, y), INK, (25, 20, 0, 28)) for x in (-20, 20) for y in (-15, 15)]
                + [((lambda i: lambda p: box(p, (0, 13 - i * 4.4, 43), (18.5, .5, 14.5), .3))(i), c, (20, 18, 27, 60)) for i, c in enumerate(((60, 90, 170), PINK, CREAM, TEAL, (220, 120, 60)))],
                [(lambda p: box(p, (0, -11.5, 47), (18.5, .8, 17), .3), PLUM, (20, 15, 29, 66)), (lambda p: disc(p, (0, -12.9, 48), 13, .7), GOLD, (15, 15, 33, 63)), (lambda p: disc(p, (0, -13.8, 48), 4.4, .5), INK, (6, 16, 42, 54))]),
    "tips": ([(lambda p: rod(p, (0, 0, 57), 15, 2.4), WOOD, (17, 17, 53, 61))] + [((lambda a: lambda p: capsule(p, (7 * np.cos(a), 7 * np.sin(a), 56), (13 * np.cos(a), 13 * np.sin(a), 1.4), 1.4))(a), INK, (17, 17, 0, 58)) for a in (.6, 2.7, 4.8)],
             [(lambda p: smin(rod(p, (0, 0, 69), 7.2, 9, 1.5), rod(p, (0, 0, 79.5), 5.8, 1.4, .5), .8), (150, 214, 200), (10, 10, 58, 84)), (lambda p: rod(p, (0, 0, 69), 7.5, 3.2, .2), CREAM, (10, 10, 64, 74))]
             + [((lambda x, r: lambda p: box(p, (x, .5 * x, 84), (3.2, .5, 5.5), .3, np.array([[np.cos(r), 0, np.sin(r)], [0, 1, 0], [-np.sin(r), 0, np.cos(r)]])))(x, r), (96, 168, 96), (12, 8, 76, 94)) for x, r in ((-2.6, -.4), (.4, .12), (3, .5))]),
    "boombox": ([(lambda p: np.minimum(box(p, (0, 0, 16), (24, 16, 16), 1), 99), (96, 66, 60), (26, 18, 0, 33))] + [((lambda z: lambda p: box(p, (0, 0, z), (24.8, 16.8, 2), .6))(z), WOOD, (26, 18, z - 3, z + 3)) for z in (5, 16, 27)],
                [(lambda p: box(p, (0, 0, 46), (26, 7.5, 13), 3), PLUM, (28, 10, 32, 60)), (lambda p: np.minimum(ring(p, (-15, -7.6, 45), 8.2, 1.2), ring(p, (15, -7.6, 45), 8.2, 1.2)), TEAL, (27, 10, 34, 56)),
                 (lambda p: np.minimum(disc(p, (-15, -7.4, 45), 7.6, .7), disc(p, (15, -7.4, 45), 7.6, .7)), INK, (27, 10, 34, 56)), (lambda p: np.minimum(ellipsoid(p, (-15, -7.8, 45), (3, 1.6, 3)), ellipsoid(p, (15, -7.8, 45), (3, 1.6, 3))), CREAM, (27, 11, 38, 52)),
                 (lambda p: box(p, (0, -7.6, 43), (5, .9, 4.4), .5), CREAM, (7, 10, 36, 50)), (lambda p: np.minimum.reduce([box(p, (x, -7.6, 52.5), (1.3, 1.2, 1.1), .4) for x in (-5, -1.7, 1.7, 5)]), PINK, (8, 11, 49, 56)),
                 (lambda p: np.minimum(capsule(p, (-20, 0, 66), (20, 0, 66), 1.6), np.minimum(capsule(p, (-20, 0, 57), (-20, 0, 66), 1.6), capsule(p, (20, 0, 57), (20, 0, 66), 1.6))), INK, (24, 4, 54, 70))]),
    "duffel": ([], [(lambda p: np.maximum(smin(box(p, (0, 0, 11), (31, 14, 10.5), 9), 99 + 0 * p[0], 1), -ellipsoid(p, (0, 0, 24), (23, 7, 8))), (44, 62, 78), (33, 16, -1, 24)), (lambda p: np.minimum.reduce([abs(p[0] - x) + 0 * p[1] for x in (-15, 15)]) - 1.7 + 50 * (np.abs(box(p, (0, 0, 11), (31, 14, 10.5), 9)) > .9), TEAL, (33, 17, -1, 24)),
                    (lambda p: np.minimum.reduce([length(length(p[0], p[2] - 17) - 14, p[1] - y) - 1.2 + 50 * (p[2] < 16) for y in (-12.5, 12.5)]), TEAL, (18, 16, 14, 34)), (lambda p: np.minimum.reduce([box(p, (x, 0, 18.5 + abs(x) * .05), (6, 4.6, 2.2), .8) for x in (-12, 2, 14)]), (104, 176, 104), (24, 8, 14, 24))]),
}
top = 58; a, b = chain(top); THINGS["chain"] = (plinth(top, 17) + a, b)


def mesh(piece, ao, h=None, target=800):
    field, col, (w, d, z0, z1) = piece; h = h or (.55 if max(w, d) < 20 else .7)
    ax = [np.arange(-w - 1, w + 1 + h, h, "f4"), np.arange(-d - 1, d + 1 + h, h, "f4"), np.arange(z0 - 1.5, z1 + 1.5, h, "f4")]; f = np.asarray(field(np.meshgrid(*ax, indexing="ij")), "f4")
    v, t, _, _ = marching_cubes(f, 0.); v = np.stack([np.interp(v[:, i], np.arange(len(ax[i])), ax[i]) for i in range(3)], 1)
    if len(t) > target: v, t = fast_simplification.simplify(v.astype("f4"), t.astype("i4"), target_count=target, agg=3)
    n = normals(field, v.astype("f4"), .2)
    if (np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) * n[t].sum(1)).sum() < 0: t = t[:, ::-1]
    c = np.asarray(col(v) if callable(col) else np.tile(np.array(col, float), (len(v), 1)), float)
    shade = np.mean([np.clip(np.min([g([v[:, i] + n[:, i] * r for i in range(3)]) for g in ao], 0) / r, 0, 1) for r in (1.5, 4.0)], 0); c = c * (.45 + .55 * shade)[:, None]
    return v, t, n, c


def main(out):
    s = trimesh.Scene()
    def one(k):
        res = []
        for part, pieces in zip(("stand", "item"), THINGS[k]):
            if not pieces: continue
            done = [mesh(q, [g[0] for g in pieces + THINGS[k][0]]) for q in pieces]; base = np.cumsum([0] + [len(d[0]) for d in done]); g = lambda a: np.asarray(a, float)[:, [0, 2, 1]] * [1, 1, -1]
            m = trimesh.Trimesh(g(np.vstack([d[0] for d in done])) / 100, np.vstack([d[1] + b for d, b in zip(done, base)]), vertex_normals=g(np.vstack([d[2] for d in done])), process=False)
            m.visual.vertex_colors = np.c_[np.clip(np.vstack([d[3] for d in done]), 0, 255).astype("u1"), np.full(base[-1], 255, "u1")]; res.append((f"{k}_{part}", m))
        return res
    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(one, THINGS):
            for name, m in res: s.add_geometry(m, node_name=name, geom_name=name); print(name, len(m.faces))
    open(out + "loot.glb", "wb").write(trimesh.exchange.gltf.export_glb(s, include_normals=True))


if __name__ == "__main__": main(sys.argv[1])
