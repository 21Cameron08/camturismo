"""Track toolkit: control points -> road frame -> racing line, terrain, kerbs, barriers, JSON for the game.

Plan space: x east, y north, z up (metres). d is the lateral offset, positive to the left of travel.
"""
import bpy  # noqa: provides mathutils
import json
import math
import os
import sys
import numpy as np
from scipy.interpolate import CubicSpline, make_interp_spline
from scipy.optimize import lsq_linear
from scipy.spatial import cKDTree
import scipy.sparse as sp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def periodic_bspline(P, n):
    """Uniform closed cubic B-spline (C2, no overshoot)."""
    P = np.asarray(P, float); k = len(P)
    t = np.linspace(0, k, n, endpoint=False); i = np.floor(t).astype(int); f = (t - i)[:, None]
    g = lambda j: P[(i + j) % k]
    return (g(-1) * (1 - f) ** 3 + g(0) * (3 * f ** 3 - 6 * f ** 2 + 4) + g(1) * (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) + g(2) * f ** 3) / 6


def psmooth(a, w):
    """Periodic gaussian smoothing, w in samples."""
    n = len(a); r = int(w * 3); k = np.exp(-.5 * (np.arange(-r, r + 1) / w) ** 2); k /= k.sum()
    idx = (np.arange(n)[:, None] + np.arange(-r, r + 1)) % n
    return (a[idx] * k).sum(1)


class Track:
    def __init__(self, cps, ds=2.5, start=0.0, bank_gain=.9, bank_max=.10, smooth_xy=0):
        """cps: (x, y, z, half_width)"""
        raw = periodic_bspline(cps, 12000)
        seg = np.linalg.norm(np.diff(np.vstack([raw, raw[:1]])[:, :2], axis=0), axis=1)
        s = np.r_[0, np.cumsum(seg)]; L = s[-1]
        n = int(round(L / ds)); q = (np.arange(n) * L / n + start) % L
        W = np.vstack([raw, raw[:1]])
        P = np.stack([np.interp(q, s, W[:, i]) for i in range(W.shape[1])], 1)
        self.n, self.L, self.ds = n, L, L / n
        self.p = P[:, :2]; self.z = psmooth(P[:, 2], 8); self.w = P[:, 3]
        self.frames(bank_gain, bank_max)

    def frames(self, bg, bm):
        d1 = (np.roll(self.p, -1, 0) - np.roll(self.p, 1, 0)) / (2 * self.ds)
        d2 = (np.roll(self.p, -1, 0) - 2 * self.p + np.roll(self.p, 1, 0)) / self.ds ** 2
        self.t = d1 / np.linalg.norm(d1, axis=1, keepdims=True)
        self.nl = np.c_[-self.t[:, 1], self.t[:, 0]]
        self.k = psmooth((d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / np.linalg.norm(d1, axis=1) ** 3, 2)
        # bank: slope of z with d; left turn (k>0) leans in -> inside (left, d>0) lower
        self.bank = -np.clip(psmooth(self.k, 8) * bg * 10, -1, 1) * bm

    def at(self, i, d):
        return self.p[i] + self.nl[i] * np.asarray(d)[..., None]

    def height(self, i, d):
        """Surface height, shared with the game's physics: flat shoulder that falls away gently."""
        w = self.w[i]; dc = np.clip(d, -w, w)
        return self.z[i] + self.bank[i] * dc - .035 * np.maximum(np.abs(d) - w, 0)

    def barriers(self, default, wide=None, corner_r=90, minimum=None, taper=14, level=1e9):
        """Barrier distance each side. Outside of corners gets run-off, inside is limited by radius. Road more than `level` metres higher or lower is no neighbour."""
        n = self.n; b = np.full((n, 2), default, float) + self.w[:, None]
        if wide:
            sev = np.clip(np.abs(psmooth(self.k, 6)) * corner_r, 0, 1)
            for i in range(n):
                side = 1 if self.k[i] > 0 else 0  # left turn: outside is right (index 1)
                for j in range(-12, 26):
                    m = (i + j) % n
                    b[m, side] = max(b[m, side], self.w[m] + default + wide * sev[i] * (1 - abs(j - 7) / 22 if abs(j - 7) < 22 else 0))
        b = np.stack([psmooth(b[:, 0], taper), psmooth(b[:, 1], taper)], 1)
        R = 1 / np.maximum(np.abs(self.k), 1e-6)
        for side, sg in ((0, 1), (1, -1)):
            inside = self.k * sg > 0
            lim = np.where(inside, np.maximum(R * .62, self.w + 1.2), 1e9)
            for r in range(8):
                lim = np.minimum(lim, np.minimum(np.roll(lim, 1), np.roll(lim, -1)) + .8)
            b[:, side] = np.minimum(b[:, side], lim)
        # do not cross into neighbouring pieces of track
        T = cKDTree(self.p)
        for side, sg in ((0, 1), (1, -1)):
            for i in range(n):
                while b[i, side] > self.w[i] + 1.2:
                    q = self.p[i] + self.nl[i] * sg * b[i, side]
                    near = [j for j in T.query_ball_point(q, b[i, side] * .98) if min((j - i) % n, (i - j) % n) * self.ds > b[i, side] * 3 and abs(self.z[i] - self.z[j]) < level]
                    if not near:
                        break
                    b[i, side] -= .5
            m = b[:, side].copy()
            for r in range(10):
                m = np.minimum(m, np.minimum(np.roll(m, 1), np.roll(m, -1)) + .5)
            b[:, side] = np.maximum(psmooth(m, 2), self.w + 1.0)
        self.b = b
        return b

    def raceline(self, margin=1.35, step=3):
        """Minimum curvature line inside the road, as lateral offset per sample."""
        idx = np.arange(0, self.n - self.n % step, step); m = len(idx)
        P, N = self.p[idx], self.nl[idx]; w = self.w[idx] - margin
        e = np.ones(m)
        D = sp.lil_matrix((m, m))
        for i in range(m):
            D[i, i] = -2; D[i, (i + 1) % m] = 1; D[i, (i - 1) % m] = 1
        D = D.tocsr()
        G = sp.lil_matrix((m, m))
        for i in range(m):
            G[i, i] = -1; G[i, (i + 1) % m] = 1
        G = G.tocsr() * .055  # a little path length keeps the line honest
        A = sp.vstack([D @ sp.diags(N[:, 0]), D @ sp.diags(N[:, 1]), G @ sp.diags(N[:, 0]), G @ sp.diags(N[:, 1])]).tocsr()
        b = -np.concatenate([D @ P[:, 0], D @ P[:, 1], (G @ P[:, 0]), (G @ P[:, 1])])
        r = lsq_linear(A, b, bounds=(-w, w), max_iter=200, tol=1e-9)
        cs = CubicSpline(np.r_[idx, self.n], np.r_[r.x, r.x[0]], bc_type="periodic")
        self.rl = np.clip(cs(np.arange(self.n)), -(self.w - 1), self.w - 1)
        q = self.p + self.nl * self.rl[:, None]
        a = np.roll(q, -1, 0) - q; h = np.arctan2(a[:, 1], a[:, 0]); dh = np.angle(np.exp(1j * (h - np.roll(h, 1))))
        self.rk = psmooth(dh / np.maximum(np.linalg.norm(a, axis=1), .1), 2.5)
        return self.rl

    def kerbs(self, thr=1 / 150, grow=5):
        """[(start, end, side)] index ranges: inside of corners, plus outside on exit."""
        out = []
        for sg in (1, -1):
            on = self.k * sg > thr
            for _ in range(grow):
                on = on | np.roll(on, 1) | np.roll(on, -1)
            for a, b in runs(on):
                out.append([int(a), int(b), 0 if sg > 0 else 1])
                L = (b - a) % self.n
                e = int(min(26, 10 + L * .4))
                out.append([int((b - 6) % self.n), int((b + e) % self.n), 1 if sg > 0 else 0])
        self.kb = out
        return out

    def lap_time(self, mu=1.15, a=6, brake=11, vmax=75):
        v = np.minimum(np.sqrt(mu * 9.81 / np.maximum(np.abs(self.rk), 1e-5)), vmax)
        for _ in range(2):
            for i in range(self.n):
                v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * a * self.ds))
            for i in range(self.n - 1, -1, -1):
                v[i] = min(v[i], math.sqrt(v[(i + 1) % self.n] ** 2 + 2 * brake * self.ds))
        return (self.ds / v).sum(), v

    def nearest(self, Q):
        if not hasattr(self, "_t"):
            self._t = cKDTree(self.p)
        d, i = self._t.query(Q)
        lat = ((Q - self.p[i]) * self.nl[i]).sum(1)
        return d, i, lat

    def json(self, **extra):
        r = lambda a, k=3: np.round(a, k).tolist()
        kb = self.kb
        return dict(n=self.n, length=round(self.L, 2), ds=round(self.ds, 5),
                    x=r(self.p[:, 0]), y=r(self.p[:, 1]), z=r(self.z), w=r(self.w, 2), bl=r(self.b[:, 0], 2), br=r(self.b[:, 1], 2),
                    bank=r(self.bank, 4), rl=r(self.rl, 2), rk=r(self.rk, 5), kerbs=kb, **extra)


def runs(on):
    n = len(on)
    if on.all() or not on.any():
        return []
    st = np.flatnonzero(on & ~np.roll(on, 1)); en = np.flatnonzero(on & ~np.roll(on, -1))
    if en[0] < st[0]:
        en = np.roll(en, -1)
    return list(zip(st, en))


# ---------------------------------------------------------------- mesh accumulation
class Mesh:
    """Vertex coloured triangle soup per material."""

    def __init__(self):
        self.m = {}

    def add(self, mat, V, T, C=None, UV=None):
        g = self.m.setdefault(mat, dict(V=[], T=[], C=[], UV=[], n=0))
        V = np.asarray(V, float).reshape(-1, 3); T = np.asarray(T, int).reshape(-1, 3)
        C = np.ones((len(V), 3)) if C is None else np.broadcast_to(np.asarray(C, float), (len(V), 3)) if np.ndim(C) == 1 else np.asarray(C, float)
        UV = np.zeros((len(V), 2)) if UV is None else np.asarray(UV, float)
        g["V"].append(V); g["T"].append(T + g["n"]); g["C"].append(C); g["UV"].append(UV); g["n"] += len(V)

    def grid(self, mat, P, C=None, UV=None, closed=False, flip=False):
        """P: (n, m, 3) rows along travel."""
        n, m = P.shape[:2]; I = np.arange(n * m).reshape(n, m)
        J = np.roll(I, -1, 0) if closed else I[1:]
        A = I if closed else I[:-1]
        q = np.stack([A[:, :-1], J[:, :-1], J[:, 1:], A[:, 1:]], -1).reshape(-1, 4)
        if flip:
            q = q[:, ::-1]
        self.add(mat, P.reshape(-1, 3), np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), None if C is None else np.asarray(C).reshape(-1, 3), None if UV is None else np.asarray(UV).reshape(-1, 2))

    def part(self, p, colors, M=None):
        """Add a kit Part; colors: material name -> (target mat, rgb)."""
        from kit.core import MATS
        for mi in np.unique(p.M):
            t, c = colors[MATS[mi]]
            q = p.keep(p.M == mi); f = q.V[q.T].reshape(-1, 3)
            self.add(t, f, np.arange(len(f)).reshape(-1, 3), c)

    def export(self, path, smooth=()):
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for mat, g in self.m.items():
            V = np.vstack(g["V"]); T = np.vstack(g["T"]); C = np.vstack(g["C"]); UV = np.vstack(g["UV"])
            me = bpy.data.meshes.new(mat)
            me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
            k = len(T); me.loops.add(k * 3); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
            me.polygons.add(k); me.polygons.foreach_set("loop_start", np.arange(0, k * 3, 3, dtype=np.int32))
            me.polygons.foreach_set("use_smooth", np.full(k, mat in smooth))
            at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            at.data.foreach_set("color", np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
            uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", UV[T.reshape(-1)].astype(np.float32).ravel())
            m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m)
            me.update(calc_edges=True)
            o = bpy.data.objects.new(mat, me); bpy.context.scene.collection.objects.link(o)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)

    def tris(self):
        return {k: sum(len(t) for t in g["T"]) for k, g in self.m.items()}


# ---------------------------------------------------------------- shared geometry
def road(tr, me, mat="Road", lat=8, thick=None):
    """Road surface; vertex colour r = rubbered-in racing line, g = edge factor. uv = (d metres, s metres)."""
    u = np.linspace(-1, 1, lat + 1)
    n = tr.n; P = np.zeros((n + 1, lat + 1, 3)); C = np.zeros((n + 1, lat + 1, 3)); UV = np.zeros((n + 1, lat + 1, 2))
    for i in range(n + 1):
        j = i % n; d = u * tr.w[j]
        P[i, :, :2] = tr.at(j, d); P[i, :, 2] = tr.height(j, d)
        g = np.exp(-((d - tr.rl[j]) / 1.6) ** 2)
        C[i, :, 0] = g; C[i, :, 1] = np.abs(u); C[i, :, 2] = 1
        UV[i, :, 0] = d; UV[i, :, 1] = i * tr.ds
    me.grid(mat, P, C, UV, flip=False)


def strip(tr, me, mat, prof, rng=None, colour=None, side=1, offset=None, uv=False, cap=False):
    """Sweep a (d, z) profile along the barrier/edge line. offset: per-sample lateral base (signed)."""
    idx = np.arange(tr.n + 1) if rng is None else np.arange(rng[0], rng[0] + ((rng[1] - rng[0]) % tr.n) + 1)
    prof = np.asarray(prof, float); P = np.zeros((len(idx), len(prof), 3)); C = np.zeros((len(idx), len(prof), 3)); UV = np.zeros((len(idx), len(prof), 2))
    for a, i in enumerate(idx):
        j = i % tr.n; b = offset[j]; d = b + side * prof[:, 0]
        P[a, :, :2] = tr.at(j, d); P[a, :, 2] = tr.height(j, np.full(1, b))[0] + prof[:, 1]
        C[a] = colour(i, prof) if callable(colour) else (colour if colour is not None else (1, 1, 1))
        UV[a, :, 0] = np.linspace(0, 1, len(prof)); UV[a, :, 1] = i * tr.ds
    me.grid(mat, P, C, UV, flip=side < 0)


def kerb_mesh(tr, me, c0, c1, width=1.15, block=2.0, mat="Kerb"):
    for a, b, side in tr.kb:
        sg = 1 if side == 0 else -1
        m = (b - a) % tr.n
        sub = 2; k = m * sub + 1; prof = np.array([(-.12, .0), (.10, .035), (.75, .055), (width, .015), (width + .1, -.06)])
        P = np.zeros((k, 5, 3)); C = np.zeros((k, 5, 3))
        for r in range(k):
            f = (a + r / sub); i0 = int(math.floor(f)) % tr.n; i1 = (i0 + 1) % tr.n; q = f - math.floor(f)
            taper = min(1, r / 6, (k - 1 - r) / 6)
            for i, wgt in ((i0, 1 - q), (i1, q)):
                d = sg * (tr.w[i] + prof[:, 0] * np.where(prof[:, 0] > 0, taper, 1))
                P[r, :, :2] += wgt * tr.at(i, d); P[r, :, 2] += wgt * (tr.height(i, d) + prof[:, 1] * taper)
            C[r] = c0 if int(f * tr.ds / block) % 2 == 0 else c1
        # hard colour steps: duplicate rows per block
        for r in range(k - 1):
            c = c0 if int((a + (r + .5) / sub) * tr.ds / block) % 2 == 0 else c1
            me.grid(mat, P[r:r + 2], np.broadcast_to(np.asarray(c, float), (2, 5, 3)), flip=sg > 0 and False or sg < 0)


def noise2(x, y, seed=0, octaves=4, scale=200.):
    """Smooth value noise in -1..1."""
    rng = np.random.default_rng(seed); out = 0; amp = 1; tot = 0
    for o in range(octaves):
        G = rng.uniform(-1, 1, (64, 64)); u = x / scale + 17.3 * o; v = y / scale + 9.1 * o
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = u - i, v - j
        f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g)
        a = G[i % 64, j % 64]; b = G[(i + 1) % 64, j % 64]; c = G[i % 64, (j + 1) % 64]; d = G[(i + 1) % 64, (j + 1) % 64]
        out = out + amp * ((a * (1 - f) + b * f) * (1 - g) + (c * (1 - f) + d * f) * g); tot += amp; amp *= .5; scale *= .5
    return out / tot


def terrain(tr, hills, extent, far_step=26, seed=1, extra=None, natural=None, cap=None, drop=None, up=None, blend=30, lip=.45):
    """Constrained triangulation stitched to the road edges. hills(x, y, dist) adds height away from the road.
    extra: more vertices (never thinned). natural(x, y): landscape height that replaces the average of nearby road.
    cap(x, y): highest the land may be (sea cliffs). drop[i]: ground falls away under the road (viaducts). up[i, side]: bank height behind the barrier, lip[i, side] metres behind it.
    Returns V, T, dist, lateral info."""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    n = tr.n; pts, zs = [], []; edges = []
    st = 1
    ids = []
    for side, sg in ((0, 1), (1, -1)):
        base = len(pts); loop = list(range(0, n, st))
        for i in loop:
            d = sg * tr.w[i]; pts.append(tr.at(i, np.array([d]))[0]); zs.append(tr.height(i, np.array([d]))[0])
        m = len(loop); edges += [(base + a, base + (a + 1) % m) for a in range(m)]; ids.append((base, m))
    # offset rings
    for off in (2.5, 6, 11, 18, 28, 42, 62):
        stp = max(1, int(off / 5)) * 2
        for side, sg in ((0, 1), (1, -1)):
            for i in range(0, n, stp):
                d = sg * (tr.w[i] + off); q = tr.at(i, np.array([d]))[0]
                pts.append(q); zs.append(None)
    x0, y0, x1, y1 = extent; rng = np.random.default_rng(seed)
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1, far_step), np.arange(y0, y1 + 1, far_step))
    G = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-.3, .3, (gx.size, 2)) * far_step
    P = np.array(pts); Z = np.array([np.nan if z is None else z for z in zs])
    nedge = ids[1][0] + ids[1][1]
    ring = P[nedge:]
    dist, ii, lat = tr.nearest(ring)
    # keep ring points that really belong to their distance band
    want = np.concatenate([np.concatenate([tr.w[np.arange(0, n, max(1, int(o / 5)) * 2)] + o] * 2) for o in (2.5, 6, 11, 18, 28, 42, 62)])
    ok = dist > want - .6
    ring = ring[ok]
    # thin out rings that crowd each other
    dg, _, _ = tr.nearest(G); G = G[dg > 75]
    Q = np.vstack([ring, G])
    # poisson-ish thinning
    order = np.arange(len(Q)); T = cKDTree(Q); dd, _, _ = tr.nearest(Q); keep = np.ones(len(Q), bool)
    for i in order:
        if keep[i]:
            r = np.clip(dd[i] * .22, 1.6, 9)
            for j in T.query_ball_point(Q[i], r):
                if j > i:
                    keep[j] = False
    Q = Q[keep]
    if extra is not None:
        de, ie, le = tr.nearest(extra); extra = extra[de > tr.w[ie] + .8]
        dq, _ = cKDTree(extra).query(Q); Q = np.vstack([Q[dq > 3.2], extra])
    A = np.vstack([P[:nedge], Q])
    v, e, f, ov, oe, of = delaunay_2d_cdt([Vector(p) for p in A], edges, [], 0, 1e-4)
    V2 = np.array([(a.x, a.y) for a in v]); F = np.array(f)
    c = V2[F].mean(1); dc, ic, lc = tr.nearest(c)
    # drop triangles on the road
    inside = np.abs(lc) < tr.w[ic] - .02
    F = F[~(inside & (dc < tr.w[ic] + .01) & (True if drop is None else drop[ic] < .6))]
    # heights
    d, i, l = tr.nearest(V2)
    z = np.zeros(len(V2))
    T3 = cKDTree(tr.p[::3]); dk, ik = T3.query(V2, 40); wz = 1 / (dk ** 4 + 1); far = (tr.z[::3][ik] * wz).sum(1) / wz.sum(1)
    own = np.array([tr.height(a, np.array([b]))[0] for a, b in zip(i, l)])
    lim = np.where(l > 0, tr.b[i, 0], tr.b[i, 1])
    if natural is not None:
        far = natural(V2[:, 0], V2[:, 1]) + .6
    if drop is not None:
        own = own - drop[i]; Z = Z.copy(); Z[:nedge] -= np.concatenate([drop, drop])
    if up is not None:
        own = own + np.where(d > lim + (lip if np.isscalar(lip) else np.where(l > 0, lip[i, 0], lip[i, 1])), np.where(l > 0, up[i, 0], up[i, 1]), 0)
    t = np.clip((d - lim) / blend, 0, 1); t = t * t * (3 - 2 * t)
    z = own * (1 - t) + (far - .6) * t + hills(V2[:, 0], V2[:, 1], np.maximum(d - lim, 0))
    if cap is not None:
        z = np.where(d > lim + .4, np.minimum(z, cap(V2[:, 0], V2[:, 1])), z)
    # exact edges
    src = [o[0] if o else -1 for o in ov]
    for a, s in enumerate(src):
        if 0 <= s < nedge:
            z[a] = Z[s]
    e1, e2 = V2[F[:, 1]] - V2[F[:, 0]], V2[F[:, 2]] - V2[F[:, 0]]
    F = np.where((e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0)[:, None], F[:, ::-1], F)
    V = np.c_[V2, z]
    return V, F, d, i, l


def sampler(V, F):
    """Height lookup on the terrain mesh."""
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons([tuple(p) for p in V.tolist()], [tuple(t) for t in F.tolist()])

    def f(x, y):
        h = b.ray_cast((x, y, 900), (0, 0, -1)); return h[0][2] if h[0] is not None else None
    return f


def save(name, tr, mesh, data, smooth=()):
    out = os.path.join(ROOT, "blender", "_export"); os.makedirs(out, exist_ok=True)
    mesh.export(os.path.join(out, name + ".track.glb"), smooth)
    with open(os.path.join(out, name + ".track.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(name, "tris", mesh.tris(), "glb", os.path.getsize(os.path.join(out, name + ".track.glb")) // 1024, "KB json", os.path.getsize(os.path.join(out, name + ".track.json")) // 1024, "KB")


def plot(tr, path, v=None, extra=None, scale=1.1):
    from PIL import Image, ImageDraw
    lo = tr.p.min(0) - 60; hi = tr.p.max(0) + 60; W, H = ((hi - lo) * scale).astype(int)
    im = Image.new("RGB", (W, H), (245, 245, 242)); d = ImageDraw.Draw(im)
    q = lambda p: tuple(((np.asarray(p) - lo) * scale * [1, -1] + [0, H]).tolist())
    for i in range(tr.n):
        j = (i + 1) % tr.n
        for sd, sg in ((0, 1), (1, -1)):
            d.line([q(tr.p[i] + tr.nl[i] * sg * tr.b[i, sd]), q(tr.p[j] + tr.nl[j] * sg * tr.b[j, sd])], fill=(170, 170, 170))
        d.line([q(tr.p[i]), q(tr.p[j])], fill=(60, 60, 64), width=int(tr.w[i] * 2 * scale))
    for i in range(tr.n):
        j = (i + 1) % tr.n; s = 0 if v is None else np.clip((v[i] - 15) / 60, 0, 1)
        d.line([q(tr.p[i] + tr.nl[i] * tr.rl[i]), q(tr.p[j] + tr.nl[j] * tr.rl[j])], fill=(int(255 * (1 - s)), int(200 * s), 40), width=3)
    for a, b, sd in tr.kb:
        sg = 1 if sd == 0 else -1
        for i in range(a, a + (b - a) % tr.n):
            d.line([q(tr.p[i % tr.n] + tr.nl[i % tr.n] * sg * tr.w[i % tr.n]), q(tr.p[(i + 1) % tr.n] + tr.nl[(i + 1) % tr.n] * sg * tr.w[(i + 1) % tr.n])], fill=(220, 30, 40), width=3)
    for i in range(0, tr.n, 40):
        d.text(q(tr.p[i] + tr.nl[i] * 26), f"{i * tr.ds:.0f}m z{tr.z[i]:.0f}", fill=(0, 0, 0))
    d.ellipse([q(tr.p[0])[0] - 7, q(tr.p[0])[1] - 7, q(tr.p[0])[0] + 7, q(tr.p[0])[1] + 7], outline=(0, 0, 255), width=3)
    im.save(path)
