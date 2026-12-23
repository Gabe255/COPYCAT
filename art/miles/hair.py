"""Miles's locs: chunky tubes grown from the scalp, falling away from the crown and resting on the head and each other."""
import numpy as np
from sdf import *
from head import head, loft

CROWN = np.array([0, 1.6, 11.0])


def hairline(p):
    """Positive where hair grows."""
    x, y, z = p
    ax = np.abs(x)
    front = 6.3 + .30 * np.maximum(ax - 2.6, 0) ** 1.2 * 0 - 1.1 * step(3.5, 6.0, ax)
    side = np.interp(y, [-8, -5.2, -3.4, -1.6, 0.2, 2.0, 4.0, 6.0, 10], [6.3, 5.6, 2.4, 1.2, 1.6, .6, -3.0, -5.6, -6.6])
    return z - np.minimum(np.where(y < -5.2, front, side), 9)


def cap(p):
    """Close-cropped base under the locs."""
    d = loft(p)
    return smax(d - .15, -hairline(p) * .8, .25)


def grow(seed=7):
    r = np.random.default_rng(seed)
    n = 420
    i = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i
    d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    o = np.array([0, .8, 2.5])
    lo, hi = np.full(n, 2.0), np.full(n, 16.0)
    for _ in range(30):                       # find the scalp in each direction
        t = (lo + hi) / 2
        out = loft(list((o + d * t[:, None]).T)) > 0
        lo, hi = np.where(out, lo, t), np.where(out, t, hi)
    root = o + d * t[:, None]
    root = root[hairline(list(root.T)) > .35]
    keep = []
    for k in r.permutation(len(root)):        # even spacing
        if all(np.linalg.norm(root[k] - root[j]) > 2.12 for j in keep):
            keep.append(k)
    root = root[keep]
    N = 11
    locs, rad = [], []
    for c in root:
        nrm = normals(lambda p: loft(p), c[None].astype(np.float32), .1)[0]
        out = c - CROWN; out[2] = 0; out /= np.linalg.norm(out) + 1e-6
        front = np.clip((-c[1] - 2.5) / 4, 0, 1)
        back = np.clip((c[1] - 3) / 5, 0, 1)
        top = np.clip((c[2] - 6) / 5, 0, 1)
        wide = np.clip((abs(c[0]) - 2.2) / 2.5, 0, 1); L = 14.2 + 1.6 * top - .8 * back - (5.6 - 4.4 * wide) * front * (1 - .6 * top) + r.uniform(-1.2, 1.2)
        if front > .3:                        # fringe parts away from the middle of the face
            side = np.sign(c[0]) if abs(c[0]) > .6 else r.choice([-1, 1])
            out = out + np.array([side * (1.15 - .5 * wide), 0, 0])
        dirn = nrm * (.95 - .35 * top) + out * (.52 + .60 * top) + np.array([0, 0, .26 * top + .05]) + r.normal(0, .12, 3)
        dirn /= np.linalg.norm(dirn)
        sway = r.normal(0, .06, 3)
        pt, pts = c - nrm * .3, []
        for k in range(N):
            pts.append(pt.copy())
            dirn = dirn + np.array([0, 0, -.15 - .036 * k]) + sway
            dirn /= np.linalg.norm(dirn)
            pt = pt + dirn * L / (N - 1)
        locs.append(pts)
        rad.append(r.uniform(.90, 1.12))
    P, R = np.array(locs, np.float32), np.array(rad, np.float32)
    P0 = P.copy()
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2, keepdims=True)
    face = lambda q: head([q[:, 0], q[:, 1], q[:, 2]])
    M = len(P)
    own = np.repeat(np.arange(M), N)
    from scipy.spatial import cKDTree
    for it in range(60):
        Q = P.reshape(-1, 3)
        rr = np.repeat(R, N) * .93
        for a, b in cKDTree(Q).query_pairs(1.9, output_type="ndarray"):
            if own[a] != own[b] and a % N > 1 and b % N > 1:
                v = Q[a] - Q[b]; l = np.linalg.norm(v) + 1e-6; o = (rr[a] + rr[b]) * .9 - l
                if o > 0:
                    Q[a] += v / l * o * .3; Q[b] -= v / l * o * .3
        h = face(Q); g = normals(head, Q, .08)
        push = np.clip(rr * .85 - h, 0, .6); push[np.arange(len(Q)) % N < 2] = 0
        Q += g * push[:, None]
        P = Q.reshape(M, N, 3)
        P[:, :2] = P0[:, :2]
        for k in range(1, N):                 # keep the length
            v = P[:, k] - P[:, k - 1]
            P[:, k] = P[:, k - 1] + v / np.linalg.norm(v, axis=1, keepdims=True) * seg[:, k - 1]
    return P, R


def tubes(P, R, sides=9, rings=13, shape=((0, .15, .55, .9, .955, .985, 1.0), (.80, 1.0, .98, .66, .50, .32, .04))):
    """Rounded tubes with a gentle knobbly outline. Returns v, f, uv, loc index per vertex, position along loc."""
    from scipy.interpolate import CubicSpline
    V, F, UV, ID, T = [], [], [], [], []
    base = 0
    rng = np.random.default_rng(3)
    for i, (p, r0) in enumerate(zip(P, R)):
        s = CubicSpline(np.linspace(0, 1, len(p)), p)
        t = np.r_[np.linspace(0, .9, rings - 3), .955, .985, 1.0]
        prof = np.interp(t, *shape) * r0
        prof *= 1 + .045 * np.sin(np.arange(len(t)) * 2.1 + rng.uniform(0, 6))
        c, tan = s(t), s(t, 1)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        up = np.cross(tan[0], [0.3, 1, .2]); up /= np.linalg.norm(up)
        for k in range(len(t)):
            up = up - tan[k] * (up @ tan[k]); up /= np.linalg.norm(up)
            w = np.cross(tan[k], up)
            a = np.linspace(0, 2 * np.pi, sides + 1)          # doubled seam keeps the texture whole
            V.append(c[k] + prof[k] * (np.cos(a)[:, None] * up + np.sin(a)[:, None] * w))
            UV.append(np.stack([a / (2 * np.pi), np.full(sides + 1, t[k])], 1))
            ID.append(np.full(sides + 1, i)); T.append(np.full(sides + 1, t[k]))
        for k in range(len(t) - 1):
            for j in range(sides):
                q = base + k * (sides + 1) + j
                F += [(q, q + 1, q + sides + 2), (q, q + sides + 2, q + sides + 1)]
        base += len(t) * (sides + 1)
    return np.concatenate(V).astype(np.float32), np.array(F, np.int32), np.concatenate(UV), np.concatenate(ID), np.concatenate(T)


if __name__ == "__main__":
    import sys
    P, R = grow()
    v, f, uv, ID, T = tubes(P, R)
    h = .25
    cv, cf = mesh(cap, spaced(-8.5, 8.5, h), spaced(-10, 11, h), spaced(-8, 13.5, h))
    np.savez(sys.argv[1], locs_v=v, locs_f=f, cap_v=cv, cap_f=cf, P=P, R=R)
    print("locs", len(P), "tris", len(f))
