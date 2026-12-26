"""Bodies that are modelled like an animal instead of a car: soft shapes that grow into one another.

A Blob is given as a distance field (numpy functions below), turned into one closed skin, and from then on behaves like a Loft:
solid, sheet, pocket, y_at and the rest work the same, so doors, glass and lamps are cut into a paw as they are into a wing.
"""
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter
from .core import *


# ---------------------------------------------------------------- shapes, all negative inside
def soft(*d, k=.2):
    """Union with a fillet about k wide; the curvature has no step in it, so reflections run through."""
    a = d[0]
    for b in d[1:]:
        h = np.maximum(k - np.abs(a - b), 0) / k; a = np.minimum(a, b) - h * h * h * k / 6
    return a


def carve(a, b, k=.1):
    """a without b, with a soft edge."""
    return -soft(-a, b, k=k)


def egg(X, Y, Z, c, r):
    p = [(X - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]]; k0 = np.sqrt(p[0] ** 2 + p[1] ** 2 + p[2] ** 2)
    k1 = np.sqrt((p[0] / r[0]) ** 2 + (p[1] / r[1]) ** 2 + (p[2] / r[2]) ** 2); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def even(d, h):
    """Turn any field that is zero on the surface into something close to a true distance."""
    g = np.gradient(d, h); return d / np.clip(np.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2), .25, 40)


def barrel(X, Y, Z, h, xf, xr, a, top, bot, df, dr, n=2.6, nx=2.4):
    """A long body: half width a(x), upper edge top(x), lower edge bot(x), rounded off over df in front and dr behind."""
    f = lambda q: Fn(q)(X[:, 0, 0])[:, None, None]; A, T, B = f(a), f(top), f(bot); C, H = (T + B) / 2, (T - B) / 2
    e = np.maximum(np.maximum((X - (xf - df)) / df, ((xr + dr) - X) / dr), 0)
    F = ((np.abs(Y) / A) ** n + (np.abs(Z - C) / H) ** n + e ** nx) ** (1 / n); return even((F - 1) * .5, h)


def limb(X, Y, Z, path, r, n=34, squash=(1, 1, 1)):
    """Round, tapering limb along a smooth path through control points; r is given at the same points."""
    P = bsp(np.c_[np.asarray(path, float), np.asarray(r, float)], n if X.size > 4e5 else n // 2 + 2); S = np.array(squash); d = None
    for p, q in zip(P[:-1], P[1:]):
        a, b = p[:3] / S, q[:3] / S; u = b - a; x, y, z = X / S[0] - a[0], Y / S[1] - a[1], Z / S[2] - a[2]
        t = np.clip((x * u[0] + y * u[1] + z * u[2]) / max(u @ u, 1e-9), 0, 1); e = np.sqrt((x - t * u[0]) ** 2 + (y - t * u[1]) ** 2 + (z - t * u[2]) ** 2) - (p[3] + t * (q[3] - p[3]))
        d = e if d is None else np.minimum(d, e)
    return d * min(squash)


# ---------------------------------------------------------------- skin
def nets(F, lo, h):
    """Surface nets: one vertex in every cell the surface passes through, one quad across every edge it cuts."""
    s = F < 0; n = np.array(F.shape); c = np.zeros(n - 1, bool); acc = np.zeros((*(n - 1), 3)); cnt = np.zeros(n - 1)
    G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).astype(np.float32); sl = lambda o, m: tuple(slice(o[i], m[i] - 1 + o[i]) for i in range(3))
    for ax in range(3):
        for o1 in (0, 1):
            for o2 in (0, 1):
                o = [0, 0, 0]; o[(ax + 1) % 3] = o1; o[(ax + 2) % 3] = o2; q = list(o); q[ax] = 1; A, B = F[sl(o, n)], F[sl(q, n)]; x = (A < 0) != (B < 0)
                t = np.where(x, A / np.where(x, A - B, 1), 0); p = G[sl(o, n)] * 1.0; p[..., ax] += t; acc += p * x[..., None]; cnt += x; c |= x
    I = -np.ones(n - 1, int); I[c] = np.arange(c.sum()); V = np.asarray(lo) + h * acc[c] / cnt[c][:, None]; Q = []
    for ax in range(3):
        b, d = (ax + 1) % 3, (ax + 2) % 3; m = [slice(None)] * 3; m[ax] = slice(0, n[ax] - 1); m2 = list(m); m2[ax] = slice(1, n[ax]); A, B = s[tuple(m)], s[tuple(m2)]; x = np.argwhere(A != B)
        x = x[(x[:, b] > 0) & (x[:, d] > 0) & (x[:, b] < n[b] - 1) & (x[:, d] < n[d] - 1)]; g = []
        for i, j in ((1, 1), (0, 1), (0, 0), (1, 0)):
            y = x.copy(); y[:, b] -= i; y[:, d] -= j; g.append(I[y[:, 0], y[:, 1], y[:, 2]])
        q = np.stack(g, 1); f = ~A[x[:, 0], x[:, 1], x[:, 2]]; q[f] = q[f][:, ::-1]; Q.append(q)
    return V, np.vstack(Q)


class Blob(Loft):
    def __init__(self, field, lo, hi, h, keep=.35):
        """field(X, Y, Z, h) -> distance on a grid from lo to hi with step h. It is always symmetrical about y = 0. keep: share of the triangles that stay."""
        lo, hi = np.array(lo, float), np.array(hi, float); ny = int(np.ceil(hi[1] / h)); y = np.arange(-ny, ny + 1) * h
        x, z = (np.arange(lo[i], hi[i] + h, h) for i in (0, 2)); X, Y, Z = np.meshgrid(x, y[ny:], z, indexing="ij"); F = field(X, Y, Z, h); F = gaussian_filter(np.concatenate([F[:, :0:-1], F], 1), min(1.1, .027 / h))  # a hand over the clay: takes the ripples out of the fillets
        self.lo = np.array([x[0], y[0], z[0]]); self.h = h; self.C = spline_filter(F, 3); V, Q = nets(F, self.lo, h)
        T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); V = self.snap(V, 3)
        if keep < 1:
            me = to_mesh(Part(V, T, "Skin")); ob = bpy.data.objects.new("blob", me); bpy.context.scene.collection.objects.link(ob); md = ob.modifiers.new("d", "DECIMATE"); md.ratio = keep  # not with use_symmetry: it folds triangles over
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh(); V, T, _ = from_mesh(m2); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); V = self.snap(V, 2)
        a, b, c = (V[T[:, i]] for i in range(3))
        if np.sum(np.cross(a, b) * c) < 0:
            T = T[:, ::-1]
        N = self.slope(V)[1]
        self.V, self.T, self.N = V, T, N; self._bvh = None; self._inset = {}

    def slope(self, V):
        g = lambda P: map_coordinates(self.C, ((P - self.lo) / self.h).T, order=3, prefilter=False, mode="nearest"); e = self.h * .5; f = g(V)
        n = np.stack([(g(V + d) - g(V - d)) / (2 * e) for d in np.eye(3) * e], 1); l = np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); return f / l[:, 0], n / l

    def snap(self, V, k):
        for _ in range(k):
            f, n = self.slope(V); V = V - n * np.clip(f, -self.h, self.h)[:, None]
        return V
