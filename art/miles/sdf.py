"""Small sculpting kit: every form is a distance field in cm (z up, character faces -Y), meshed with marching cubes."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes

f32 = np.float32


def length(*v):
    return np.sqrt(sum(a * a for a in v))


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ellipsoid(p, c, r):
    x, y, z = ((p[i] - c[i]) / r[i] for i in range(3))
    k0 = length(x, y, z)
    k1 = length(x / r[0], y / r[1], z / r[2]) + 1e-9
    return k0 * (k0 - 1) / k1


def capsule(p, a, b, ra, rb=None):
    a, b = np.asarray(a, f32), np.asarray(b, f32)
    rb = ra if rb is None else rb
    ab = b - a
    t = np.clip(sum((p[i] - a[i]) * ab[i] for i in range(3)) / (ab @ ab), 0, 1)
    return length(*(p[i] - a[i] - ab[i] * t for i in range(3))) - (ra + (rb - ra) * t)


def chain(p, pts, k=0.0):
    """Capsules through (x, y, z, r) points, blended by k."""
    d = None
    for a, b in zip(pts[:-1], pts[1:]):
        c = capsule(p, a[:3], b[:3], a[3], b[3])
        d = c if d is None else (smin(d, c, k) if k else np.minimum(d, c))
    return d


def box(p, c, h, r=0.0, rot=None):
    q = [p[i] - c[i] for i in range(3)]
    if rot is not None:
        q = [sum(rot[j][i] * q[j] for j in range(3)) for i in range(3)]  # columns of rot = local axes
    q = [np.abs(q[i]) - h[i] + r for i in range(3)]
    return length(*(np.maximum(v, 0) for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def rows(table):
    """Smooth interpolation of a table whose first column is the key."""
    t = np.asarray(sorted(table), float)
    fs = [PchipInterpolator(t[:, 0], t[:, i], extrapolate=False) for i in range(1, t.shape[1])]
    lo, hi = t[0, 0], t[-1, 0]
    return lambda z: [f(np.clip(z, lo, hi)).astype(f32) for f in fs]


def gauss(p, c, r):
    """Clay brush: 1 at c, fading over radii r."""
    r = (r, r, r) if np.isscalar(r) else r
    return np.exp(-sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)))


def spaced(lo, hi, h, focus=None):
    """Axis samples `h` apart, finer inside focus=(a, b, fine)."""
    if focus is None:
        return np.arange(lo, hi + h, h, f32)
    a, b, fine = focus
    out = [lo]
    while out[-1] < hi:
        x = out[-1]
        d = max(a - x, x - b, 0)
        out.append(x + min(h, fine + d * .12))
    return np.array(out, f32)


def mesh(field, xs, ys, zs, slab=48):
    """Sample field over the grid in slabs, then extract the surface. Returns vertices (cm) and outward faces."""
    vol = np.empty((len(xs), len(ys), len(zs)), f32)
    for i in range(0, len(xs), slab):
        g = np.meshgrid(xs[i:i + slab], ys, zs, indexing="ij")
        vol[i:i + slab] = field(g)
    v, f, _, _ = marching_cubes(vol, 0.0, gradient_direction="ascent")
    ax = [np.interp(v[:, k], np.arange(len(a)), a) for k, a in enumerate((xs, ys, zs))]
    return np.stack(ax, 1).astype(f32), f.astype(np.int32)


def normals(field, v, e=.03):
    """Surface normals from the field itself, so they carry more detail than the mesh."""
    g = np.zeros_like(v)
    for k in range(3):
        d = np.zeros(3, f32)
        d[k] = e
        g[:, k] = field([v[:, i] + d[i] for i in range(3)]) - field([v[:, i] - d[i] for i in range(3)])
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)
