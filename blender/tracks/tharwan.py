"""Bir Tharwan: a racing circuit under one roof. Cistern, ground, gallery and high road; a lake with a dhow nobody can explain; a spiral round a tower of cars."""
import math
import multiprocessing as mp
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely import affinity
from shapely.ops import unary_union
import bpy  # noqa: F401  (brings bmesh with it)
from kit.core import box, lathe, cyl, tube
from tracks import common as C
from tracks.layouts import tharwan

STONE, PALE, SAND, BRONZE, DARK, INK = (.66, .61, .53), (.80, .77, .71), (.52, .40, .27), (.23, .135, .060), (.085, .080, .078), (.022, .022, .026)
GOLD, TEAL, GREEN, LEAF, SOIL = (.62, .39, .13), (.020, .125, .130), (.012, .20, .095), (.050, .130, .032), (.10, .065, .040)
WARM, WHITE, AQUA, AMBER, JADE = (1., .66, .34), (1., .90, .76), (.10, .78, .82), (1., .46, .10), (.06, .74, .36)
X0, X1, Y0, Y1 = -416., 440., -326., 286.   # the walls


def roofz(x, y):
    u, v = (np.asarray(x) - 12) / 428, (np.asarray(y) + 20) / 306
    return 31 + 23 * np.clip(1 - u * u, 0, 1) * np.clip(1 - v * v, 0, 1) ** .9


def yaw(v):
    return math.atan2(v[1], v[0]) + math.pi / 2


def level_colour(z):  # every floor has its own light, so that nobody is ever lost for long
    z = np.asarray(z, float)[..., None]; k = [(-9., AQUA), (-5., AQUA), (-1., WHITE), (3., WHITE), (7., AMBER), (12., AMBER), (16.5, JADE), (30., JADE)]
    return np.concatenate([np.interp(z, [a for a, _ in k], [c[j] for _, c in k]) for j in range(3)], -1)


class Hall(C.Mesh):
    """Mesh whose texture coordinates carry baked light: (roof light, lamp light)."""

    def quads(self, mat, P, col=PALE, UV=None, flip=False):
        P = np.asarray(P, float); c = np.asarray(col, float); c = np.broadcast_to(c, P.shape) if c.ndim == 1 else c
        self.grid(mat, P, c, UV, flip=flip)

    def quad(self, mat, a, b, c, d, col=PALE, uv=None, n=1, m=1):
        """Corners in turn; normal towards the viewer who sees them anticlockwise. n by m pieces."""
        a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d)); u = np.linspace(0, 1, n + 1)[:, None, None]; v = np.linspace(0, 1, m + 1)[None, :, None]
        P = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * u * v + d * (1 - u) * v; UV = None
        if uv is not None:
            q = [np.asarray(w, float) for w in uv]; UV = (q[0] * (1 - u) * (1 - v) + q[1] * u * (1 - v) + q[2] * u * v + q[3] * (1 - u) * v)
        self.quads(mat, P, col, UV)

    def block(self, mat, cx, cy, z0, sx, sy, h, col, a=0., top=True):
        """Upright box turned by a, standing on z0."""
        c, s = math.cos(a), math.sin(a); q = [(cx + c * x - s * y, cy + s * x + c * y) for x, y in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2))]
        for i in range(4):
            p, r = q[i], q[(i + 1) % 4]; k = max(1, int(math.dist(p, r) // 14)); self.quad(mat, (*p, z0), (*r, z0), (*r, z0 + h), (*p, z0 + h), col, n=k)
        if top:
            self.quad(mat, *[(*p, z0 + h) for p in q], col)

    def poly(self, mat, g, z, col, cell=7., up=True, uv=None):
        """Flat polygon cut into cells, so light has somewhere to land. z may be a function."""
        g = g.buffer(0); sh.prepare(g); x0, y0, x1, y1 = g.bounds; V, T = [], []; idx = {}
        def vid(x, y):
            k = (round(x, 3), round(y, 3))
            if k not in idx:
                idx[k] = len(V); V.append(k)
            return idx[k]
        for i in range(int(x0 // cell), int(x1 // cell) + 1):
            for j in range(int(y0 // cell), int(y1 // cell) + 1):
                q = rect(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                if not g.intersects(q):
                    continue
                if g.contains(q):
                    a, b, c, d = vid(i * cell, j * cell), vid((i + 1) * cell, j * cell), vid((i + 1) * cell, (j + 1) * cell), vid(i * cell, (j + 1) * cell); T += [(a, b, c), (a, c, d)]; continue
                r = g.intersection(q)
                for p in getattr(r, "geoms", [r]):
                    if p.geom_type != "Polygon" or p.area < .02:
                        continue
                    for t in sh.constrained_delaunay_triangles(p).geoms:
                        w = list(t.exterior.coords)[:3]
                        if sh.Polygon(w).area < 1e-4:
                            continue
                        if (w[1][0] - w[0][0]) * (w[2][1] - w[0][1]) - (w[1][1] - w[0][1]) * (w[2][0] - w[0][0]) < 0:
                            w = w[::-1]
                        T.append(tuple(vid(*v) for v in w))
        if not V:
            return
        V = np.array(V); zz = z(V[:, 0], V[:, 1]) if callable(z) else np.full(len(V), z); T = np.array([t for t in T if len(set(t)) == 3])
        self.add(mat, np.c_[V, zz], T if up else T[:, ::-1], np.broadcast_to(col, (len(V), 3)), None if uv is None else uv(V[:, 0], V[:, 1]))

    def plate(self, mat, g, O, U, W, depth, col, back=True):
        """Polygon (with holes) in the plane through O spanned by U and up; thickness along W."""
        O, U, W = (np.asarray(v, float) for v in (O, U, W)); up = np.array((0, 0, 1.)); N = np.cross(U, up); s = 1 if N @ W > 0 else -1
        for p in getattr(g, "geoms", [g]):
            for off, sg in ((depth if s > 0 else 0, 1), (0 if s > 0 else depth, -1)):
                V, T = [], []
                for t in sh.constrained_delaunay_triangles(p).geoms:
                    w = np.array(t.exterior.coords)[:3]
                    if (w[1][0] - w[0][0]) * (w[2][1] - w[0][1]) - (w[1][1] - w[0][1]) * (w[2][0] - w[0][0]) < 0:
                        w = w[::-1]
                    if sg < 0:
                        w = w[::-1]
                    T.append((len(V), len(V) + 1, len(V) + 2)); V += [O + U * a + up * b + W * off for a, b in w]
                self.add(mat, V, T, col)
            for ring in [p.exterior, *p.interiors]:
                r = np.array(ring.coords); a = [O + U * u + up * v for u, v in r]
                ccw = Polygon(ring).exterior.is_ccw; hole = ring is not p.exterior; f = (ccw != hole) == (s > 0)
                P = np.array([[q, q + W * depth] for q in a])
                for i in range(len(a) - 1):
                    self.quads(mat, P[i:i + 2], col, flip=not f)


def pointed(w, spring, rise, n=10, base=0.):
    """Outline of a pointed arch opening: half width w, straight to `spring`, then two arcs to the apex."""
    R = (w * w + rise * rise) / (2 * w); a1 = math.asin(min(1, rise / R)); r = [(-w, base), (w, base)]
    r += [(w - R + R * math.cos(a), spring + R * math.sin(a)) for a in np.linspace(0, a1, n)]; r += [(-(w - R + R * math.cos(a)), spring + R * math.sin(a)) for a in np.linspace(a1, 0, n)[1:]]
    return Polygon(r).buffer(0)


def star8(r, cx=0., cy=0., k=.765):
    return Polygon([(cx + r * (1 if i % 2 == 0 else k) * math.cos(i * math.pi / 8), cy + r * (1 if i % 2 == 0 else k) * math.sin(i * math.pi / 8)) for i in range(16)])


# ---------------------------------------------------------------- light
_G = {}


def _bake(job):
    from mathutils import Vector
    a, b = job; bv, P, N, L, LT = _G["bv"], _G["P"], _G["N"], _G["L"], _G["T"]; K = _G["K"]; out = np.zeros((b - a, 2), np.float32); near = LT.query_ball_point(P[a:b], 24.)
    for m in range(a, b):
        p, n = P[m], N[m]; t = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); t /= np.linalg.norm(t); u = np.cross(n, t); o = Vector(p + n * .06); s = 0.; R = K[m % 16]
        D = R[:, :1] * t + R[:, 1:2] * u + R[:, 2:] * n
        for d in D:
            h = bv.ray_cast(o, Vector(d), 170.)
            if h[0] is None:
                s += 1. if d[2] > -.05 else .25
            elif h[3] > 24.:
                s += .30  # light coming back off something far away
            elif h[3] > 5.:
                s += .12
        q = 0.
        for j in near[m - a]:
            lx, ly, lz, li, lr = L[j]; v = np.array((lx, ly, lz)) - p; dd = v @ v
            if dd > lr * lr * 2.2:
                continue
            d = math.sqrt(dd) + 1e-6; c = max(0., (v @ n) / d) * .92 + .08
            if c < .09 and d > 3:
                continue
            f = li * c * math.exp(-dd / (lr * lr) * 1.9) * 1.5
            if f < .004:
                continue
            if d > 1. and bv.ray_cast(o, Vector(v / d), d - .45)[0] is not None:
                f *= .06
            q += f
        out[m - a] = s / len(D), q
    return out


def bake(P, N, tris, lamps, rays=26, seed=5):
    """(roof light 0..1, lamp light) at every point with a normal. tris: occluders."""
    from mathutils.bvhtree import BVHTree
    from scipy.spatial import cKDTree
    V, T = tris; q = np.random.default_rng(seed); K = []
    for _ in range(16):  # cosine weighted, stratified
        i = np.arange(rays); u = (i + q.random(rays)) / rays; a = (i * .618034 + q.random()) % 1 * 2 * np.pi; r = np.sqrt(u); K.append(np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - u)])
    _G.update(bv=BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True), P=P, N=N, L=np.asarray(lamps, float), K=K); _G["T"] = cKDTree(_G["L"][:, :3]); m = len(P); st = 1500; jobs = [(a, min(m, a + st)) for a in range(0, m, st)]
    with mp.get_context("fork").Pool(4) as pool:
        return np.vstack(pool.map(_bake, jobs, chunksize=2))


def normals(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], f)
    l = np.linalg.norm(N, axis=1, keepdims=True); return np.where(l > 1e-9, N / np.maximum(l, 1e-9), (0., 0., 1.))


# ---------------------------------------------------------------- the building
def build():
    tr = tharwan(); me = Hall(); n, ds = tr.n, tr.ds; S = np.arange(n) * ds; rng = np.random.default_rng(1961); pl = tr.place; z = tr.z; BL, BR = tr.b[:, 0], tr.b[:, 1]
    inst, lamps, screens, jets = {}, [], [], []; near = lambda x, y, lo=0, hi=1e9: int(min((i for i in range(n) if lo <= S[i] <= hi), key=lambda i: math.hypot(tr.p[i, 0] - x, tr.p[i, 1] - y)))
    put = lambda name, x, y, zz, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(zz), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])
    lamp = lambda x, y, zz, i=1., r=9.: lamps.append((float(x), float(y), float(zz), float(i), float(r)))
    H = lambda i, d: tr.height(i % n, np.asarray(d, float)); pt = lambda i, d, h: np.array([*tr.at(i % n, float(d)), h])
    tree = C.cKDTree(tr.p); CLEAR = lambda x, y, pad=0., lo=-99., hi=99.: all(math.hypot(tr.p[j, 0] - x, tr.p[j, 1] - y) > max(BL[j], BR[j]) + .4 + pad for j in tree.query_ball_point((x, y), 14 + pad) if lo < z[j] < hi)

    # ---- which stretch is what
    pe = int(np.flatnonzero((z < -7.3) & (S > pl["t2"]))[0]); pw = int(np.flatnonzero((z < -7.3) & (S > pl["t2"]) & (S < pl["t4"]))[-1]); BAY = 13.5; cb = round((pw - pe) * ds / BAY); step = (pw - pe) / cb; D0 = float(max(BL[pe:pw].max(), BR[pe:pw].max())) + 1.5; ROW = 10.6; ROWS = 4; DW = D0 + ROW * ROWS
    inside = np.zeros(n, bool); inside[pe:pw + 1] = True
    def corridor(on, pad=.30):
        g = []
        for a, b in C.runs(on):
            idx = np.arange(a, a + (b - a) % n + 2) % n; L_ = [tr.at(i, BL[i] + pad) for i in idx]; R_ = [tr.at(i, -BR[i] - pad) for i in idx]
            g += [Polygon([L_[k], L_[k + 1], R_[k + 1], R_[k]]).buffer(.01) for k in range(len(idx) - 1)]
        return unary_union(g) if g else Polygon()
    ground = corridor((z < 3.) & ~inside); low = corridor((z < 6.) & ~inside, 1.2); every = corridor(~inside, .6); high = corridor(z > 3., 0.); cist = Polygon([*[tr.at(i, DW) for i in range(pe, pw + 1, 4)], tr.at(pw, DW), tr.at(pw, -DW), *[tr.at(i, -DW) for i in range(pw, pe - 1, -4)]]).buffer(0)

    lake = Polygon([(-318, 0), (-322, 60), (-312, 120), (-270, 146), (-190, 150), (-120, 128), (-60, 122), (10, 142), (92, 138), (150, 112), (170, 66), (166, 20), (120, -2), (60, -4), (-20, -14), (-60, 2), (-130, 0), (-200, -10), (-262, -14)]).buffer(-14).buffer(28).buffer(-14).difference(low.buffer(5)).buffer(-3).buffer(3)
    lake = max(getattr(lake, "geoms", [lake]), key=lambda g: g.area); sh.prepare(lake); lake_has = lambda q: lake.contains(Point(*q))

    # ---- road, run-off, walls, decks
    C.road(tr, me); C.kerb_mesh(tr, me, (.78, .76, .70), (.012, .185, .10))
    def knots(a, b, tol=.012, most=4):
        out = [a]; W = lambda i: np.array([*pt(i, BL[i % n], H(i, BL[i % n])), *pt(i, -BR[i % n], H(i, -BR[i % n])), *pt(i, tr.w[i % n], z[i % n]), *pt(i, -tr.w[i % n], z[i % n])])
        while out[-1] < b:
            i = out[-1]; k = 1
            for q in range(2, most + 1):
                if i + q > b:
                    break
                A, B = W(i), W(i + q)
                if max(np.abs(W(i + r) - A - (B - A) * r / q).max() for r in range(1, q)) > tol:
                    break
                k = q
            out.append(min(b, i + k))
        return out
    KN = knots(0, n)
    def sweep(mat, idx, prof, col, sd, uv=None):
        """prof(i) -> [(d, z)...] from the road outwards, sd +1 left, -1 right; several rows, one smooth surface."""
        P = []; U = []
        for i in idx:
            q = prof(i); P.append([pt(i, sd * d, h) for d, h in q]); U.append([(i * ds, k / (len(q) - 1)) for k in range(len(q))])
        c = col if not callable(col) else np.array([[col(i)] * len(P[0]) for i in idx]); me.quads(mat, P, c, np.array(U) if uv else None, flip=sd < 0)
    def spans(on, idx=None):  # pieces of the knot list where a condition holds
        out, cur = [], []
        for i in KN if idx is None else idx:
            if on(i % n):
                cur.append(i)
            else:
                out.append(cur) if len(cur) > 1 else None; cur = []
        return out + ([cur] if len(cur) > 1 else [])
    for sd, B in ((1, BL), (-1, BR)):
        b = lambda i: float(B[i % n]); hb = lambda i, B=B, sd=sd: float(H(i, sd * B[i % n])); w = lambda i: float(tr.w[i % n]); hh = lambda i, d, sd=sd: float(H(i, sd * d))
        zone = lambda i: np.where(z[i % n] < -1., 0, 1)
        sweep("Apron", KN, lambda i: [(w(i) - .10, hh(i, w(i) - .10) - .012), (w(i), hh(i, w(i)) - .006), (w(i) + 1.2, hh(i, w(i) + 1.2)), (b(i) + .03, hb(i))], SAND, sd)
        sweep("Wall", KN, lambda i: [(b(i), hb(i) - .06), (b(i) + .02, hb(i) + .56)], PALE, sd)
        sweep("Led", KN, lambda i: [(b(i) + .02, hb(i) + .56), (b(i) + .022, hb(i) + .66)], lambda i: level_colour(z[i % n]), sd)
        sweep("Wall", KN, lambda i: [(b(i) + .022, hb(i) + .66), (b(i) + .03, hb(i) + .80), (b(i) + .08, hb(i) + .87), (b(i) + .27, hb(i) + .87), (b(i) + .33, hb(i) + .80)], PALE, sd)
        up = lambda i: z[i] > .3
        sweep("Wall", [i for i in KN], lambda i: [(b(i) + .33, hb(i) + .80), (b(i) + .34, hb(i) - .40)], PALE, sd)
        for q in spans(up):  # a deck: rounded edge beam, soffit
            sweep("Stone", q, lambda i: [(b(i) + .34, hb(i) - .02), (b(i) + .62, hb(i) - .20), (b(i) + .70, hb(i) - .46), (b(i) + .56, hb(i) - .78), (b(i) - .10, hb(i) - 1.12), (b(i) - 1.2, hb(i) - 1.30)], STONE, sd)
            sweep("Stone", q, lambda i: [(b(i) - 1.2, hb(i) - 1.30), (b(i) * .45, float(H(i, sd * b(i) * .45)) - 1.42), (.22, z[i % n] - 1.45)], SAND, sd)
        for q in spans(lambda i: .3 < z[i] < 5.2):  # and where it comes down to the floor, a wall
            sweep("Stone", q, lambda i: [(b(i) + .10, hb(i) - 1.0), (b(i) + .10, -.05)], STONE, sd)
        for q in spans(lambda i: z[i] < -.06 and not (pe < i < pw)):  # the cutting down to the cistern
            top = lambda i: max(.95, hb(i) + .88)
            sweep("Stone", q, lambda i: [(b(i) + .33, hb(i) + .60), (b(i) + .33, hb(i) * .5 + .4), (b(i) + .33, top(i) - .14)], STONE, sd); sweep("Led", q, lambda i: [(b(i) + .32, top(i) - .14), (b(i) + .32, top(i) - .06)], lambda i: WHITE, sd)
            sweep("Stone", q, lambda i: [(b(i) + .31, top(i) - .06), (b(i) + .31, top(i)), (b(i) + .75, top(i))], PALE, sd); sweep("Stone", q, lambda i: [(b(i) + .75, top(i)), (b(i) + .75, -.1)], PALE, sd)
        glass = lambda i: z[i] > 2.2 or (S[i] < pl["t2"] - 130 or S[i] > n * ds - 300)
        for q in spans(glass):
            sweep("Glass", q, lambda i: [(b(i) + .18, hb(i) + .87), (b(i) + .18, hb(i) + 1.95)], (1, 1, 1), sd, uv=True)
            sweep("Stone", q, lambda i: [(b(i) + .14, hb(i) + 1.95), (b(i) + .14, hb(i) + 2.02), (b(i) + .22, hb(i) + 2.02), (b(i) + .22, hb(i) + 1.95)], GOLD, sd)
    for q in spans(lambda i: z[i] > 1.4):  # the light under every deck
        me.quads("Led", [[pt(i, .22, z[i % n] - 1.45), pt(i, -.22, z[i % n] - 1.45)] for i in q], np.array([[np.array(WARM) * 1.0] * 2 for i in q]), flip=False)
        for i in range(q[0], q[-1], 3):
            if z[i % n] > 4.5:
                lamp(*pt(i, 0, z[i % n] - 1.7), .55, 8.5)

    # ---- piers: wherever there is floor to stand on and no road in the way
    feet = []
    def pier(x, y, z0, z1, a, wide=1.5):
        feet.append((x, y))
        c, s = math.cos(a), math.sin(a); P = []; m = 14
        for h, k, f in ((0, 1.16, 1.25), (.35, 1.0, 1.0), (.55, .94, .9), (.82, .98, 1.0), (.93, 1.25, 1.7), (1., 1.55, 2.9)):
            t = np.arange(m + 1) * 2 * np.pi / m; u, v = np.cos(t) * .62 * k, np.sin(t) * wide * .62 * f; P.append(np.c_[x + c * u - s * v, y + s * u + c * v, np.full(m + 1, z0 + (z1 - z0) * h)])
        me.quads("Stone", P, PALE, flip=True)
    npier = 0; last = -99
    for i in range(0, n):
        if z[i] < 5.0 or (i - last) * ds < 21:
            continue
        for ds_ in ((0.,), (BL[i] - 1.6, -(BR[i] - 1.6)), (BL[i] + 1.3, -(BR[i] + 1.3)), (BL[i] + 2.6, -(BR[i] + 2.6))):
            Q = [tr.at(i, d) for d in ds_]; ok = True
            for q in Q:
                for j in tree.query_ball_point(q, 16):
                    if z[j] < z[i] - 3.5 and not inside[j] and np.linalg.norm(tr.p[j] - q) < max(BL[j], BR[j]) + 1.7:
                        ok = False
            if ok:
                for q, d in zip(Q, ds_):
                    pier(*q, -.1 if not lake_has(q) else -1.2, float(H(i, np.clip(d, -BR[i] + .6, BL[i] - .6))) - 1.30, math.atan2(tr.t[i, 1], tr.t[i, 0]), 2.2 if d == 0 else 1.1); npier += 1
                last = i; break

    # ---- the cistern: vaults on columns, water between them, daylight through the lake
    zt, rise = -1.55, 2.7; dline = [-D0 - ROW * k for k in range(ROWS, -1, -1)] + [D0 + ROW * k for k in range(ROWS + 1)]; fi = lambda f, d: (lambda a, q: tr.at(a % n, d) * (1 - q) + tr.at((a + 1) % n, d) * q)(int(f), f - int(f)); m = 8
    for r in range(cb):
        for c in range(len(dline) - 1):
            P = np.zeros((m + 1, m + 1, 3)); u = np.linspace(-1, 1, m + 1)
            for a in range(m + 1):
                for e in range(m + 1):
                    d = dline[c] + (dline[c + 1] - dline[c]) * e / m; P[a, e, :2] = fi(pe + step * (r + a / m), d); P[a, e, 2] = zt - rise * max(0., (math.hypot(u[a], u[e]) - .42) / .994) ** 1.7
            me.quads("Stone", P, STONE, flip=True)
            q = fi(pe + step * (r + .5), (dline[c] + dline[c + 1]) / 2); mid = c == len(dline) // 2 - 1; R_ = 2.3 if mid else 1.35; zo = zt - (.26 if mid else .22); t = np.arange(25) * np.pi / 12; ring = np.c_[q[0] + R_ * np.cos(t), q[1] + R_ * np.sin(t), np.full(25, zo)]; rim = lambda k, h: np.c_[q[0] + (R_ + k) * np.cos(t), q[1] + (R_ + k) * np.sin(t), np.full(25, h)]  # each skylight has a bronze rim
            if mid or (r + c) % 2 == 0:
                me.quads("Oculus", [np.repeat([[*q, zo]], 25, 0), ring], (1, 1, 1), np.array([[(0, 0)] * 25, [(1, k / 24) for k in range(25)]]), flip=False); me.quads("Stone", [ring, rim(.02, zo - .14), rim(.24, zo - .14), rim(.30, zt + .1)], BRONZE, flip=False); lamp(*q, zo - .5, .75 if mid else .42, 10. if mid else 8.)
    base = -9.55
    for r in range(cb + 1):
        for d in dline:
            q = fi(min(pw, pe + step * r), d); t = np.arange(11) * np.pi / 5; lo = []
            for zz, k in ((base, .92), (base + .55, .92), (base + .62, .62), (base + 1.2, .56), (base + 3., .54), (-5.6, .50), (-5.45, .62), (-5.2, .62), (-4.7, .95), (zt - rise + .06, 1.30)):
                lo.append(np.c_[q[0] + k * np.cos(t), q[1] + k * np.sin(t), np.full(11, zz)])
            me.quads("Stone", lo, PALE, flip=True); a = np.pi / 2 * (1 if d < 0 else -1) + math.atan2(tr.t[int(pe + step * r) % n, 1], tr.t[int(pe + step * r) % n, 0]); g = np.array((math.cos(a), math.sin(a))) if abs(d) < D0 + 1 else np.array((1., 0)); lamp(*(q + g * 1.05), base + .75, .85, 5.2)
            me.quads("Led", [np.c_[q[0] + .93 * np.cos(t), q[1] + .93 * np.sin(t), np.full(11, base + .43)], np.c_[q[0] + .93 * np.cos(t), q[1] + .93 * np.sin(t), np.full(11, base + .52)]], np.array(WARM) * .9, flip=True)
    for sd in (1, -1):  # its walls: niches
        for r in range(cb):
            a, b_ = fi(pe + step * r, sd * DW), fi(min(pw, pe + step * (r + 1)), sd * DW); a, b_ = (a, b_) if sd < 0 else (b_, a); me.quad("Stone", (*a, base), (*b_, base), (*b_, zt), (*a, zt), SAND, n=4, m=3)
    for i, sg in ((pe, 1), (pw, -1)):
        for sd in (1, -1):
            a, b_ = tr.at(i, sd * DW), tr.at(i, sd * (D0 - .9)); a, b_ = (a, b_) if (sd * sg) > 0 else (b_, a); me.quad("Stone", (*a, base), (*b_, base), (*b_, zt), (*a, zt), SAND, n=6, m=3)
        hw = D0 - .9; g = rect(-hw - 1.6, -2.9, hw + 1.6, 1.0)  # the portal: a lintel over the road, with a parapet
        me.plate("Stone", g, (*(tr.p[i] + tr.t[i] * (-.6 if sg > 0 else .6)), 0), (*(tr.nl[i] * -1), 0), (*(tr.t[i] * sg), 0), 1.1, PALE)
        k = tr.p[i] - tr.t[i] * sg * .72; screens.append([*np.round(k, 2).tolist(), -.95, round(yaw(-tr.t[i] * sg), 3), 11., 2.2, 'khazzan'])
    pool = cist.difference(corridor(inside, .30)); me.poly("Pool", pool, -9.36, (1, 1, 1), cell=16.)

    # ---- the floor of the hall, the lake, the garden
    hall = rect(X0, Y0, X1, Y1); rim = lake.buffer(1.1); garden = Polygon([(-268, -152), (-268, -72), (-236, -62), (-196, -74), (-150, -26), (-60, -14), (20, -26), (90, -34), (150, -44), (224, -62), (232, -124), (214, -140), (150, -128), (60, -136), (-20, -146), (-120, -166), (-200, -158)]).buffer(-6).buffer(12).buffer(-6)
    beds = garden.difference(ground.buffer(2.6)).difference(high.buffer(-2.)).difference(rim.buffer(3.5)); paths = unary_union([LineString([(-300, y), (260, y)]).buffer(1.7) for y in (-140, -112, -84, -56, -28)] + [LineString([(x, -200), (x, 20)]).buffer(1.7) for x in range(-252, 260, 28)] + [Point(x, y).buffer(6.5) for x in range(-252, 260, 56) for y in (-140, -84, -28)])
    beds = unary_union([g for g in getattr(beds.difference(paths).buffer(-.4).buffer(.4), "geoms", []) if g.area > 30]); basins = unary_union([Point(x, y).buffer(3.3) for x in range(-252, 260, 56) for y in (-140, -84, -28) if garden.buffer(-8).contains(Point(x, y)) and CLEAR(x, y, 6.)])
    floor = hall.difference(ground).difference(rim).difference(beds).difference(basins); me.poly("Floor", floor, -.02, PALE, cell=8.)
    for g in getattr(beds, "geoms", [beds]):
        me.poly("Bed", g.buffer(-.25), .34, LEAF, cell=7.)
        for ring in [g.exterior, *g.interiors]:
            q = np.array(ring.simplify(.05).coords); ccw = ring.is_ccw == (ring is g.exterior)
            for a, b_ in zip(q[:-1], q[1:]):
                d = b_ - a; l = np.linalg.norm(d); o = np.array((d[1], -d[0])) / max(l, 1e-6) * (1 if ring.is_ccw == (ring is g.exterior) else -1)
                me.quad("Stone", (*a, -.02), (*b_, -.02), (*b_, .42), (*a, .42), PALE) if ccw else me.quad("Stone", (*b_, -.02), (*a, -.02), (*a, .42), (*b_, .42), PALE); e = [(*a, .42), (*b_, .42), (*(b_ - o * .28), .42), (*(a - o * .28), .42)]; me.quad("Stone", *(e if ccw else e[::-1]), PALE)
    def coping(g, h, w_, col, inner=-.9):
        for ring in [g.exterior, *g.interiors]:
            q = np.array(ring.segmentize(9.).coords); q = q if ring.is_ccw == (ring is g.exterior) else q[::-1]; t = np.gradient(q, axis=0); t[0] = t[-1] = q[1] - q[-2]; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); o = np.c_[t[:, 1], -t[:, 0]]; f = lambda d, zz: np.c_[q + o * d, np.full(len(q), zz)]
            me.quads("Stone", np.stack([f(w_, -.05), f(w_, h - .05)], 1), col); me.quads("Stone", np.stack([f(w_, h - .05), f(w_ - .05, h), f(0, h)], 1), col); me.quads("Stone", np.stack([f(0, h), f(0, inner)], 1), col); me.quads("Led", np.stack([f(-.01, h - .10), f(-.01, h - .16)], 1), np.array(WARM) * .8)
    for g in getattr(lake, "geoms", [lake]):
        coping(g, .46, 1.12, PALE)
    me.poly("Water", lake, -.30, (.02, .10, .11), cell=14.)
    for g in getattr(basins, "geoms", [basins]):
        coping(g, .50, .42, PALE, .0); me.poly("Water", g, .30, (.02, .10, .11), cell=14.); c_ = g.centroid; jets.append([round(c_.x, 2), round(c_.y, 2), .30, 2.6, round(float(rng.random()), 2)])
    for k in range(46):  # the lake performs on the hour: two arcs that cross, and one tall one in the middle
        f = k / 45; x, y = -262 + 172 * f, 78 + 44 * math.sin(f * math.pi * 1.0); jets.append([round(x, 2), round(y, 2), -.3, round(5 + 6 * math.sin(f * math.pi), 2), round(f * 2, 2)]) if lake.buffer(-3).contains(Point(x, y)) and CLEAR(x, y, 4) else None
        x, y = -40 + 184 * f, 96 - 40 * math.sin(f * math.pi); jets.append([round(x, 2), round(y, 2), -.3, round(4 + 5 * math.sin(f * math.pi), 2), round(1 + f * 2, 2)]) if lake.buffer(-3).contains(Point(x, y)) and CLEAR(x, y, 4) else None
    jets.append([-176., 92., -.3, 24., .5]) if CLEAR(-176, 92, 5) else print("no room for the tall jet")

    # ---- walls and the glass to the west, roof, columns like palms
    def arcade(a, b_, out):  # (a -> b_) with the hall on the left hand; drawn arches come from the shader
        a, b_ = np.array(a, float), np.array(b_, float); L_ = np.linalg.norm(b_ - a); k = int(L_ // 13); g = np.linspace(0, 1, k + 1); P = []; U = []
        for f in g:
            q = a * (1 - f) + b_ * f; top = float(roofz(*(q + out * .5))) + .6; P.append([(*q, h) for h in np.r_[np.linspace(-.05, 24, 5), top]]); U.append([(f * L_, h) for h in np.r_[np.linspace(-.05, 24, 5), top]])
        me.quads("Arcade", P, PALE, np.array(U), flip=False)
    arcade((X1, Y1), (X0, Y1), np.array((0, -1.))); arcade((X1, Y0), (X1, Y1), np.array((-1., 0))); arcade((X0, Y0), (X1, Y0), np.array((0, 1.)))
    gy = np.linspace(Y0, Y1, 52)
    for k, y in enumerate(gy):  # the west front: glass between bronze blades
        t_ = float(roofz(X0 + .5, y)) + .6; me.block("Stone", X0 + .2, y, -.05, 1.5, .28, t_, BRONZE, top=False)
        if k:
            t0 = float(roofz(X0 + .5, gy[k - 1])) + .6; me.quad("Glass", (X0, y, 0), (X0, gy[k - 1], 0), (X0, gy[k - 1], t0), (X0, y, t_), (0, 0, 0), uv=[(0, 0)] * 4)
            for h in (7.5, 15., 22.5):
                me.quad("Stone", (X0 + .3, y, h), (X0 + .3, gy[k - 1], h), (X0 + .3, gy[k - 1], h + .22), (X0 + .3, y, h + .22), BRONZE); me.quad("Stone", (X0 + .3, gy[k - 1], h), (X0 + .3, y, h), (X0 - .3, y, h), (X0 - .3, gy[k - 1], h), BRONZE)
    gx, gy2 = np.linspace(X0, X1, 58), np.linspace(Y0, Y1, 42); R_ = np.array([[(x, y, roofz(x, y)) for y in gy2] for x in gx]); me.quads("Roof", R_, (1, 1, 1), flip=True)
    trees = []
    for cx in range(-362, 440, 112):
        for cy in range(-292, 286, 108):
            best = None
            for ox, oy in sorted([(a, b_) for a in range(-36, 37, 6) for b_ in range(-36, 37, 6)], key=lambda q: q[0] ** 2 + q[1] ** 2):
                x, y = cx + ox + (56 if ((cy + 292) // 108) % 2 else 0), cy + oy
                if X0 + 16 < x < X1 - 16 and Y0 + 14 < y < Y1 - 14 and CLEAR(x, y, 3.4) and not (math.hypot(x - 240, y - 122) < 48) and not (-286 < x < -86 and -250 < y < -212) and not (-330 < x < 90 and y < -270) and abs(x + 176) + abs(y - 92) > 20 and all(math.hypot(x - a, y - b_) > 74 for a, b_ in trees):
                    best = (x, y); break
            if best:
                trees.append(best)
    for x, y in trees:
        zb = -1.4 if lake_has((x, y)) else -.05; zr = float(roofz(x, y)); m = 32; P = []; ph = np.arange(m + 1) * 2 * np.pi / m
        for h, r_, f in ((zb, 2.5, 0), (zb + 1.0, 2.1, .02), (zb + 5, 1.55, .05), (zr - 17, 1.35, .07), (zr - 11.5, 2.0, .10), (zr - 7.5, 3.9, .12), (zr - 4.4, 7.2, .13), (zr - 2.2, 12., .13), (zr - .5, 19., .12)):
            rr = r_ * (1 + f * np.cos(ph * 16)); xx, yy = x + rr * np.cos(ph), y + rr * np.sin(ph); P.append(np.c_[xx, yy, np.minimum(np.full(m + 1, h), roofz(xx, yy) - .25)])
        me.quads("Stone", P, PALE, flip=True); t = np.arange(m + 1) * 2 * np.pi / m; me.quads("Led", [np.c_[x + 2.62 * np.cos(t), y + 2.62 * np.sin(t), np.full(m + 1, h)] for h in (max(zb, -.02) + .50, max(zb, -.02) + .62)], np.array(WARM), flip=True); lamp(x, y, zr - 13, 0., 1.)
        for a in range(4):
            lamp(x + 3.3 * math.cos(a * math.pi / 2), y + 3.3 * math.sin(a * math.pi / 2), max(zb, 0) + .8, .8, 9.)
        g = Point(x, y).buffer(2.75, 8); me.poly("Stone", g, max(zb, -.02) + .5, PALE, cell=9.); q = np.array(g.exterior.coords); q = q if g.exterior.is_ccw else q[::-1]; me.quads("Stone", np.stack([np.c_[q, np.full(len(q), max(zb, -.05) - .3)], np.c_[q, np.full(len(q), max(zb, -.02) + .5)]], 1), PALE)

    # ---- stands: rows of seats, people, boxes behind glass
    def stand(o, along, away, L_, rows, z0=0., fill=.55, dep=.92, rise=.50, box_=True, cols=(TEAL, PALE)):
        o, u, v = np.array(o, float), np.array(along, float), np.array(away, float); lft = u[0] * v[1] - u[1] * v[0] > 0; k = max(1, round(L_ / 11.)); E = np.linspace(0, L_, k + 1); P3 = lambda a, b_, h: (*(o + u * a + v * b_), h)
        def q(a, b_, c, d, col, mat="Stone"):
            me.quad(mat, *((a, b_, c, d) if lft else (b_, a, d, c)), col)
        for e0, e1 in zip(E[:-1], E[1:]):
            q(P3(e0, 0, z0 - .05), P3(e1, 0, z0 - .05), P3(e1, 0, z0 + 1.35), P3(e0, 0, z0 + 1.35), PALE)
            for r_ in range(rows):
                y0, h = r_ * dep, z0 + .9 + r_ * rise; q(P3(e0, y0, h), P3(e1, y0, h), P3(e1, y0 + dep, h), P3(e0, y0 + dep, h), STONE); q(P3(e0, y0 + dep, h), P3(e1, y0 + dep, h), P3(e1, y0 + dep, h + rise), P3(e0, y0 + dep, h + rise), STONE)
                c = np.array(cols[int(rng.random() < .16 + .55 * (r_ / rows))]) * rng.uniform(.8, 1.15); a, b_ = e0 + .55, e1 - .55  # one strip of seats
                q(P3(a, y0 + .42, h + .40), P3(b_, y0 + .42, h + .40), P3(b_, y0 + .82, h + .42), P3(a, y0 + .82, h + .42), c); q(P3(a, y0 + .80, h + .42), P3(b_, y0 + .80, h + .42), P3(b_, y0 + .88, h + .82), P3(a, y0 + .88, h + .82), c)
                for x in np.arange(a + .3, b_ - .2, .62):
                    if rng.random() < fill * (.55 + .45 * math.sin(x * .13 + e0) ** 2):
                        put(f"person{rng.integers(6)}", *(o + u * x + v * (y0 + .58)), h + .02, yaw(-v), rng.uniform(1.25, 1.5))
        W_ = rows * dep; h = z0 + .9 + rows * rise
        for e, s_ in ((0, -1), (L_, 1)):
            a, b_, c, d = P3(e, 0, z0 - .05), P3(e, W_, z0 - .05), P3(e, W_, h), P3(e, 0, z0 + 1.35); me.quad("Stone", *((a, b_, c, d) if (s_ > 0) == lft else (b_, a, d, c)), PALE)
        if box_:  # the boxes: glass, somebody else's coffee
            hb_ = 3.4; me.quad("Suite", *((P3(0, W_ + .1, h), P3(L_, W_ + .1, h), P3(L_, W_ + .1, h + hb_), P3(0, W_ + .1, h + hb_)) if lft else (P3(L_, W_ + .1, h), P3(0, W_ + .1, h), P3(0, W_ + .1, h + hb_), P3(L_, W_ + .1, h + hb_))), WARM, uv=[(0, 0), (L_, 0), (L_, hb_), (0, hb_)] if lft else [(L_, 0), (0, 0), (0, hb_), (L_, hb_)])
            c = o + u * L_ / 2 + v * (W_ + 2.0); a = math.atan2(u[1], u[0]); me.block("Stone", *c, h + hb_, L_ + .8, 6.2, .45, PALE, a); me.block("Stone", *(o + u * L_ / 2 + v * (W_ + 3.2)), z0 - .05, L_, 3.6, h + hb_ - z0, STONE, a, top=False); me.quads("Led", [[P3(0, W_ - 1.12, h + hb_ + .10), P3(0, W_ - 1.12, h + hb_ + .22)], [P3(L_, W_ - 1.12, h + hb_ + .10), P3(L_, W_ - 1.12, h + hb_ + .22)]], np.array(WARM), flip=not lft)
            for x in np.arange(4, L_, 8.):
                lamp(*P3(x, W_ - .8, h + 2.2), .5, 8.)
        else:
            q(P3(0, W_, z0 - .05)[:3], P3(L_, W_, z0 - .05), P3(L_, W_, h), P3(0, W_, h), PALE) if False else me.quad("Stone", *((P3(L_, W_, z0 - .05), P3(0, W_, z0 - .05), P3(0, W_, h), P3(L_, W_, h)) if lft else (P3(0, W_, z0 - .05), P3(L_, W_, z0 - .05), P3(L_, W_, h), P3(0, W_, h))), PALE, n=k)
    stand((-318, -272.5), (1, 0), (0, -1), 300, 26, fill=.17)                                     # the long one, behind the lower straight
    stand((-262, -191.5), (1, 0), (0, 1), 78, 11, fill=.30, box_=False, cols=(SAND, PALE))       # opposite the garages
    stand((-168, -191.5), (1, 0), (0, 1), 86, 11, fill=.30, box_=False, cols=(SAND, PALE))
    stand((395.5, -168), (0, 1), (1, 0), 116, 20, fill=.26, cols=(TEAL, GOLD))                     # Al-Bab, where they brake
    stand((-168, 154.5), (1, 0), (0, 1), 74, 8, fill=.30, box_=False, cols=(TEAL, SAND))         # the lake
    stand((-74, 151.5), (1, 0), (0, 1), 74, 8, fill=.30, box_=False, cols=(TEAL, SAND))

    # ---- garages and the long terrace, between the two straights
    gx0, gx1, gy0, gy1 = -272., -92., -245.5, -218.5; L_ = gx1 - gx0; k = 15
    me.quad("Suite", (gx1, gy1, 0), (gx0, gy1, 0), (gx0, gy1, 4.6), (gx1, gy1, 4.6), (.9, .95, 1.), uv=[(0, 100), (L_, 100), (L_, 104.6), (0, 104.6)]); me.quad("Suite", (gx1, gy1 - 1.8, 5.4), (gx0, gy1 - 1.8, 5.4), (gx0, gy1 - 1.8, 9.0), (gx1, gy1 - 1.8, 9.0), WARM, uv=[(0, 0), (L_, 0), (L_, 3.6), (0, 3.6)]); me.quad("Suite", (gx0, gy0, .3), (gx1, gy0, .3), (gx1, gy0, 9.0), (gx0, gy0, 9.0), WARM, uv=[(0, 0), (L_, 0), (L_, 8.7), (0, 8.7)])
    for e, sg in ((gx0, -1), (gx1, 1)):
        q = [(e, gy0, -.05), (e, gy1, -.05), (e, gy1, 9.), (e, gy0, 9.)]; me.quad("Stone", *(q if sg > 0 else [q[1], q[0], q[3], q[2]]), PALE, n=2)
    me.block("Stone", (gx0 + gx1) / 2, (gy0 + gy1) / 2 + .3, 4.6, L_ + 1.6, gy1 - gy0 + 1.6, .8, PALE); me.block("Stone", (gx0 + gx1) / 2, (gy0 + gy1) / 2 + .4, 9.0, L_ + 2.4, gy1 - gy0 + 2.6, .5, PALE); me.quad("Led", (gx1 + 1.25, gy1 + 1.72, 9.12), (gx0 - 1.25, gy1 + 1.72, 9.12), (gx0 - 1.25, gy1 + 1.72, 9.24), (gx1 + 1.25, gy1 + 1.72, 9.24), WARM)
    for i in range(k + 1):
        me.block("Stone", gx0 + L_ * i / k, gy1 + .2, -.05, .34, .9, 4.7, BRONZE, top=False)
    for x in np.arange(gx0 + 2, gx1, 3.2):
        if rng.random() < .8:
            put(f"person{rng.integers(6)}", x, gy1 + rng.uniform(-4, .9), 9.52, rng.uniform(0, 6.28), rng.uniform(1.6, 1.8))
        if rng.random() < .3:
            put(f"person{rng.integers(6)}", x, gy0 + rng.uniform(-.4, 5), 9.52, rng.uniform(0, 6.28), rng.uniform(1.6, 1.8))
    for x in range(-262, -96, 24):
        put("parasol", x, -231, 9.5, 0, 1.15); [lamp(x + e, gy1 + 1.4, 4.0, .7, 8.) for e in (0, 12)]
    # the start: a bronze arch over the line, with the lamps
    a0 = pt(2, BL[2] + 1.4, 0); W_ = BL[2] + BR[2] + 2.8; g = affinity.translate(pointed(W_ / 2 + 1.9, 4.5, (W_ / 2 + 1.9) * 1.10, 22), 0, 0).difference(pointed(W_ / 2 - .1, 4.5, (W_ / 2 - .1) * 1.05, 22, base=-1)); c0 = tr.p[2] + tr.nl[2] * (BL[2] - BR[2]) / 2; me.plate("Stone", g, (*(c0 - tr.t[2] * .8), -.05), (*-tr.nl[2], 0), (*tr.t[2], 0), 1.6, GOLD); screens.append([*np.round(c0 - tr.t[2] * .95, 2).tolist(), 8.1, round(yaw(-tr.t[2]), 3), 13.5, 1.9, 'start']); screens.append([*np.round(c0 + tr.t[2] * .95, 2).tolist(), 8.1, round(yaw(tr.t[2]), 3), 13.5, 1.9, 'start'])
    me.block("Stone", *(c0 - tr.t[2] * .8), 9.12, W_ - .6, .5, .30, BRONZE, yaw(-tr.t[2]))
    for j in range(5):
        q = c0 + tr.nl[2] * (j - 2) * 1.0 - tr.t[2] * .9; me.block("Stone", *q, 6.35, .62, .26, .62, INK, yaw(-tr.t[2])); lamp(*q, 6.2, 0, 1)

    # ---- Al-Bab: the gate at the end of the straight
    def gate(c, f, w, sp, ri, fr, dep, col, lattice=True):  # f: the way it faces
        f = np.array(f, float); u = np.array((-f[1], f[0])); hole = pointed(w, sp, ri, 14); g = pointed(w + fr, sp + fr * .3, ri + fr * .9, 14).difference(hole.union(rect(-w, -2, w, .1))); me.plate("Stone", g, (*(np.array(c) - f * dep), -.05), (*u, 0), (*f, 0), dep, col)
        if lattice:
            H_ = sp + ri; pat = hole.buffer(-.02); cell = w / 3.; cut = unary_union([star8(cell * .46, x * cell, y * cell) for x in range(-3, 4) for y in range(0, int(H_ // cell) + 2)] + [Point(( x + .5) * cell, (y + .5) * cell).buffer(cell * .20, 2) for x in range(-4, 4) for y in range(0, int(H_ // cell) + 2)]); me.plate("Stone", pat.difference(cut), (*(np.array(c) - f * dep * .55), -.05), (*u, 0), (*f, 0), .35, GOLD); me.plate("Led", pat, (*(np.array(c) - f * dep * .98), -.05), (*u, 0), (*f, 0), .02, np.array(WARM) * .55)
            for h in range(3, int(H_), 6):
                lamp(*(np.array(c) + f * 2.2), h, .9, 10.)
    gate((397.5, -205.), (-1., 0.), 10.5, 15., 11., 5., 5., PALE)

    # ---- the tower: twelve floors of other people's cars, behind glass
    tx, ty = 240., 122.; m = 40; ph = np.arange(m + 1) * 2 * np.pi / m; cs, sn = np.cos(ph), np.sin(ph); RT = 15.; FL, FH = 10, 3.35; cyl_ = lambda r_, h: np.c_[tx + r_ * cs, ty + r_ * sn, np.full(m + 1, h)]
    me.quads("Stone", [cyl_(RT + 2.4, -.05), cyl_(RT + 2.4, .9), ], BRONZE, flip=True); me.quads("Stone", [cyl_(RT + 2.4, .9), cyl_(4., .9)], PALE, flip=True); me.quads("Stone", [cyl_(4.4, .9), cyl_(4.4, 1.2 + FL * FH + 3)], GOLD, flip=True)
    for f in range(FL + 1):
        h = 1.2 + f * FH; me.quads("Stone", [cyl_(RT, h - .28), cyl_(RT, h)], PALE, flip=True); me.quads("Stone", [cyl_(RT, h), cyl_(4.4, h)], STONE, flip=True); me.quads("Stone", [cyl_(4.4, h - .28), cyl_(RT, h - .28)], PALE, flip=True); me.quads("Led", [cyl_(RT + .03, h - .20), cyl_(RT + .03, h - .08)], np.array(WARM) * 1.1, flip=True)
        if f < FL:
            me.quads("Led", [cyl_(5.2, h + FH - .30), cyl_(4.9, h + FH - .30)], np.array(WHITE) * 1.2, flip=True)
            for c in range(12):
                a = (c + .5 * (f % 2)) * math.pi / 6; put(f"dcar{int(rng.integers(4))}", tx + 10.4 * math.cos(a), ty + 10.4 * math.sin(a), h + .02, a + math.pi / 2, 1.); lamp(tx + 12 * math.cos(a), ty + 12 * math.sin(a), h + 2.7, .75, 6.)
    me.quads("Glass", [cyl_(RT + .25, .9), cyl_(RT + .25, 1.2 + FL * FH)], (1, 1, 1), np.array([[(k * 2.4, 0) for k in range(m + 1)], [(k * 2.4, 1) for k in range(m + 1)]]), flip=True); me.quads("Stone", [cyl_(RT + .7, 1.2 + FL * FH), cyl_(RT + .7, 1.9 + FL * FH), cyl_(4.4, 3.4 + FL * FH)], PALE, flip=True)
    for a in range(12):
        lamp(tx + 18.5 * math.cos(a * math.pi / 6), ty + 18.5 * math.sin(a * math.pi / 6), 1.2, .8, 9.)
    for a in range(10):  # more of them on the ground, for those in a hurry
        q = (tx + 27 * math.cos(a * math.pi / 5), ty + 27 * math.sin(a * math.pi / 5)); me.poly("Stone", Point(q).buffer(3.4, 6), .32, PALE, cell=9.); g = np.array(Point(q).buffer(3.4, 6).exterior.coords)[::-1]; me.quads("Stone", np.stack([np.c_[g, np.full(len(g), -.05)], np.c_[g, np.full(len(g), .32)]], 1), PALE); me.quads("Led", np.stack([np.c_[g + (g - q) * .004, np.full(len(g), .20)], np.c_[g + (g - q) * .004, np.full(len(g), .27)]], 1), WARM); put(f"dcar{a % 4}", *q, .33, a * math.pi / 5 + .6); lamp(*q, 3.4, .5, 5.)

    # ---- the hotel on the north and east walls, and shops under it
    for x0, x1, wall in ((40, 420, "n"), (-396, 10, "n"), (-40, 270, "e")):
        hotel = wall == "e" or x0 > 0; fl = 6 if hotel else 1; L_ = x1 - x0; dep = 9. if hotel else 6.
        for f in range(fl):
            h0 = f * 4.2; out = dep - (0 if f == 0 else 1.0); P = lambda a, b_, h: (x0 + a, Y1 - b_, h) if wall == "n" else (X1 - b_, x0 + a, h); q = [P(0, out, h0 + .1), P(L_, out, h0 + .1), P(L_, out, h0 + 3.6), P(0, out, h0 + 3.6)]; q = q if wall == "n" else [q[1], q[0], q[3], q[2]]; uu = [(0, 0), (L_, 0), (L_, 3.5), (0, 3.5)]; uu = uu if wall == "n" else [uu[1], uu[0], uu[3], uu[2]]; me.quad("Suite", *q, WARM if f else (1., .84, .62), uv=[(a + 1000 * (f + 1), b_ + (0 if f else 200)) for a, b_ in uu])
            c = P(L_ / 2, dep / 2 + (.9 if f == 0 else .3), 0); me.block("Stone", c[0], c[1], h0 + 3.6, *((L_ + .6, dep + 1.8 if f == 0 else dep + .6) if wall == "n" else (dep + 1.8 if f == 0 else dep + .6, L_ + .6)), .6, PALE)
            if hotel and f:
                a, b_ = P(0, dep + .5, h0 + .55), P(L_, dep + .5, h0 + .55); q = [a, b_, (*b_[:2], h0 + .62), (*a[:2], h0 + .62)]; me.quad("Led", *(q if wall == "n" else [q[1], q[0], q[3], q[2]]), np.array(WARM) * .8)
            for e, sg in ((0, -1), (L_, 1)):
                q = [P(e, 0, h0), P(e, out, h0), P(e, out, h0 + 3.7), P(e, 0, h0 + 3.7)]; me.quad("Stone", *(q if (sg < 0) == (wall == "n") else [q[1], q[0], q[3], q[2]]), PALE)
        for a in np.arange(6, L_, 12.):
            q = P(a, dep + 1.6, 3.2); lamp(*q, .55, 9.)
        for a in np.arange(3, L_, 5.):
            if rng.random() < .6:
                q = P(a + rng.uniform(-2, 2), dep + rng.uniform(1.5, 9), 0.); put(f"person{rng.integers(6)}", q[0], q[1], .0, rng.uniform(0, 6.28), rng.uniform(1.6, 1.8)) if CLEAR(q[0], q[1], 1, -2, 4) else None

    # ---- palms, lamps, furniture
    pts = []
    for g in getattr(beds, "geoms", [beds]):
        x0, y0, x1, y1 = g.bounds
        for _ in range(int(g.area / 34)):
            q = rng.uniform((x0, y0), (x1, y1))
            if g.buffer(-1.6).contains(Point(q)) and CLEAR(*q, 4.2, 2., 40.) and CLEAR(*q, 1.6) and all(math.dist(q, p) > 7.5 for p in pts) and all(math.dist(q, p) > 7 for p in trees):
                pts.append(q); put(f"nakhl{int(rng.integers(3))}", *q, .3, rng.uniform(0, 6.28), rng.uniform(.85, 1.1))
        for _ in range(int(g.area / 7)):
            q = rng.uniform((x0, y0), (x1, y1))
            if g.buffer(-.9).contains(Point(q)):
                put(f"shrub{int(rng.integers(3))}", *q, .30, rng.uniform(0, 6.28), rng.uniform(.7, 1.3))
    edge = lake.buffer(5.5).exterior; k = 0
    for f in np.arange(0, edge.length, 15.):
        q = edge.interpolate(f); k += 1
        if CLEAR(q.x, q.y, 3.6) and not garden.contains(q):
            put("nakhl%d" % (k % 3), q.x, q.y, -.02, f, 1.); put("planter", q.x, q.y, -.02, f)
            e = edge.interpolate(f + 7.5); put("fanous", e.x, e.y, -.02, f) if CLEAR(e.x, e.y, 1.5) else None; lamp(e.x, e.y, 1.6, .8, 6.) if CLEAR(e.x, e.y, 1.5) else None
    for x in range(20, 340, 26):  # the paddock, beyond the bridge
        for y in (-224, -240):
            if CLEAR(x, y, 1.5):
                put(f"dcar{(x + y) % 4}", x, y, 0., 1.1 + .1 * math.sin(x), 1.); lamp(x, y, 3.2, .35, 6.)
        put("nakhl%d" % (x % 3), x + 13, -232, -.02, x, 1.05) if CLEAR(x + 13, -232, 3.8) else None; put("planter", x + 13, -232, -.02, 0) if CLEAR(x + 13, -232, 3.8) else None
    if lake_has((-60, 62)):
        put("dhow", -98, 92, -.36, .5, 1.)
    mj = (62., 100.); print("majlis afloat", lake.buffer(-9).contains(Point(mj)), CLEAR(*mj, 10), "dhow", lake.buffer(-9).contains(Point(-98, 92)), CLEAR(-98, 92, 12)); put("majlis", *mj, -.3, 0., 1.); lamp(*mj, 4.0, .5, 9.)
    # ---- somewhere to sit, something to look at: star gardens, carpets, people who are in no hurry
    shut = unary_union([rect(-324, -304, -12, -264), rect(-268, -195, -78, -176), rect(391, -174, 440, -46), rect(-174, 148, 4, 168), rect(388, -226, 440, -184), rect(X0, 268, X1, Y1), rect(X1 - 16, Y0, X1, Y1), rect(-284, -254, -80, -210), rect(14, -246, 366, -218), Point(240, 122).buffer(35)] + [Point(p).buffer(4.2) for p in trees] + [Point(p).buffer(2.4) for p in feet] + [Point(p).buffer(3.) for p in pts]); free = floor.difference(shut).difference(lake.buffer(9.)); sh.prepare(free); taken = []
    def spot(r, gap, tries, most, sky=False):
        out = []
        for _ in range(tries):
            q = rng.uniform((X0 + 6, Y0 + 6), (X1 - 6, Y1 - 6))
            if free.contains(Point(q).buffer(r, 4)) and all(math.dist(q, p) > r + e + gap for p, e in taken) and (not sky or CLEAR(*q, 3.5, 2., 40.)):
                out.append(q); taken.append((q, r))
                if len(out) >= most:
                    break
        return out
    gardens = spot(10.5, 12., 5000, 14, True)
    for q in gardens:
        g = star8(9.4, *q); coping(g, .55, .42, PALE, .0); me.poly("Bed", g.buffer(-.1), .44, LEAF, cell=5.); put("nakhl2", *q, .4, 0., 1.12)
        for a in range(8):
            t = a * math.pi / 4; put(f"nakhl{a % 2}", q[0] + 5.6 * math.cos(t), q[1] + 5.6 * math.sin(t), .4, a * 2.1, .72) if a % 2 == 0 else None
            for r_ in (3.2, 6.9):
                put("shrub%d" % (1 + (a + int(r_)) % 2), q[0] + r_ * math.cos(t + .39 * (r_ < 5)), q[1] + r_ * math.sin(t + .39 * (r_ < 5)), .42, a, 1.15)
        lamp(*q, 2.2, .7, 9.)
    carpets = spot(5.6, 7., 5000, 34)
    for k, q in enumerate(carpets):
        a = float(rng.integers(8)) * math.pi / 4; c_, s_ = math.cos(a), math.sin(a); w_, h_ = 4.6, 3.3; me.quad("Rug", *[(q[0] + c_ * u - s_ * v, q[1] + s_ * u + c_ * v, .012) for u, v in ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))], WARM, uv=[(u + 100 * (k % 4), v) for u, v in ((0, 0), (2 * w_, 0), (2 * w_, 2 * h_), (0, 2 * h_))], n=3)
        put("diwan", *q, .012, a); lamp(*q, 2.0, .9, 6.5)
        if k % 3 == 0:
            put("saqr", q[0] + c_ * 3.7 - s_ * -2.5, q[1] + s_ * 3.7 + c_ * -2.5, .012, a + 2.4)
        for _ in range(int(rng.integers(0, 4))):
            u, v = rng.uniform(-3.8, 3.8), rng.uniform(-2.9, -1.9); put(f"person{rng.integers(6)}", q[0] + c_ * u - s_ * v, q[1] + s_ * u + c_ * v, .012, rng.uniform(0, 6.28), rng.uniform(1.6, 1.8))
    for q in spot(2.0, 5., 5000, 84, True):
        put(f"nakhl{int(rng.integers(3))}", *q, -.02, rng.uniform(0, 6.28), rng.uniform(.9, 1.1)); put("planter", *q, -.02, 0.); lamp(*q, .9, .55, 6.)
    for q in spot(1.8, 1.5, 6000, 150):  # in twos and threes, as people are
        for j in range(int(rng.integers(1, 5))):
            put(f"person{rng.integers(6)}", q[0] + rng.uniform(-1.1, 1.1), q[1] + rng.uniform(-1.1, 1.1), -.02, rng.uniform(0, 6.28), rng.uniform(1.6, 1.8))
    print("star gardens", len(gardens), "carpets", len(carpets))
    last = -99
    for i in range(0, n):  # lamps bend over the road wherever nothing else is above it
        if (i - last) * ds < 26 or inside[i] or pe - 24 < i < pw + 24:
            continue
        sd = 1 if (i // 11) % 2 else -1; b_ = (BL if sd > 0 else BR)[i] + .85
        q = tr.at(i, sd * b_)
        if any(z[j] > z[i] + 3 and np.linalg.norm(tr.p[j] - q) < max(BL[j], BR[j]) + 6 for j in tree.query_ball_point(q, 18)) or not CLEAR(*q, .35, z[i] - 6, z[i] + 6) or any(math.dist(q, p) < 3.4 for p in trees):
            continue
        last = i; h = float(H(i, sd * b_)) - (.5 if z[i] > .3 else .0); put("qandil", *q, h if z[i] > .3 else -.05, yaw(-sd * tr.nl[i]), 1.); lamp(*tr.at(i, sd * (b_ - 4.6)), h + 7.3, 2.1, 13.5)
    for j, (x, y, R_, h) in enumerate(((-176, 92, 24, 27), (-176, 92, 15, 31), (-10, 70, 20, 30), (104, 86, 17, 28), (-60, -96, 21, 29), (90, -90, 15, 27), (-230, -110, 15, 27), (352, -110, 16, 27), (-120, -232, 22, 26), (180, -232, 18, 26), (-300, 250, 14, 24), (-40, 250, 14, 25))):  # rings of light, hung from nothing one can see
        t = np.arange(65) * np.pi / 32; rg = lambda r_, e: np.c_[x + r_ * np.cos(t), y + r_ * np.sin(t), np.full(65, h + e)]; me.quads("Led", [rg(R_, 0), rg(R_ - .55, 0)], np.array(WHITE) * 1.1, flip=True); me.quads("Led", [rg(R_, 0), rg(R_, .35)], np.array(WHITE) * .9, flip=True); me.quads("Led", [rg(R_ - .55, .35), rg(R_ - .55, 0)], np.array(WHITE) * .9, flip=True); me.quads("Stone", [rg(R_, .35), rg(R_ - .55, .35)], GOLD, flip=True)
        [lamp(x + R_ * math.cos(a), y + R_ * math.sin(a), h - .3, .55, 15.) for a in np.arange(8) * math.pi / 4]
        for a in np.arange(6) * math.pi / 3:
            px, py = x + (R_ - .28) * math.cos(a), y + (R_ - .28) * math.sin(a); me.quad("Stone", (px - .03, py, h + .3), (px + .03, py, h + .3), (px + .03, py, float(roofz(px, py))), (px - .03, py, float(roofz(px, py))), BRONZE); me.quad("Stone", (px + .03, py, h + .3), (px - .03, py, h + .3), (px - .03, py, float(roofz(px, py))), (px + .03, py, float(roofz(px, py))), BRONZE)

    # ---- boards: which way it goes, and who paid for it
    for a, b_, sd in ((pl["t2"] - 118, pl["t2"] + 2, -1), (pl["t2"] + 74, pl["t2"] + 140, -1), (pl["k3"] + 40, pl["k3"] + 100, 1), (pl["t4"] + 26, pl["t4"] + 118, 1), (pl["top"] + 30, pl["top"] + 350, 1), (pl["out"] + 30, pl["out"] + 88, 1), (pl["bal"] - 150, pl["bal"] - 70, 1), (pl["dn"] - 60, pl["dn"] - 5, -1), (pl["well"] - 45, pl["well"] + 45, 1), (pl["S1"] + 75, pl["S1"] + 160, 1)):
        k_ = np.median([tr.k[int(i) % n] for i in np.arange(a / ds, b_ / ds)]); sd = -1 if k_ > 0 else 1; B = BL if sd > 0 else BR
        for i in range(int(a / ds), int(b_ / ds), 5):
            P = []; U = []
            for j in range(i, i + 4):
                h = float(H(j, sd * B[j % n])); P.append([pt(j, sd * (B[j % n] + .10), h + 1.0), pt(j, sd * (B[j % n] + .10), h + 2.05)]); U.append([((j - i) / 3 * 2, 0), ((j - i) / 3 * 2, 1)])
            me.quads("Arrow", P, level_colour(max(z[i % n], -8.)), np.array(U), flip=sd < 0)
    def screen(x, y, h, f, w, hh, kind, frame=True):
        f = np.array(f, float); f /= np.linalg.norm(f); a = yaw(f); screens.append([round(x + f[0] * .32, 2), round(y + f[1] * .32, 2), round(h, 2), round(a, 3), w, hh, kind])
        if frame:
            me.block("Stone", x, y, h - hh / 2 - .3, w + .6, .5, hh + .6, INK, a)
    ei = 0
    for i in list(range(8, int((pl["t2"] - 150) / ds), 9)) + list(range(int((n * ds - 260) / ds), n - 6, 9)):  # boards along the straight, behind the wall
        for sd in (1, -1):
            B = BL if sd > 0 else BR; q = tr.at(i, sd * (B[i % n] + .55)); screens.append([round(float(q[0]), 2), round(float(q[1]), 2), .52 + .84, round(yaw(-sd * tr.nl[i % n]), 3), 12., 1.0, f"ad{ei % 8}"]); ei += 1
    screen(-226, -186 + 14.5, 15.5, (0, -1), 30, 11, "live"); screen(-124, -186 + 14.5, 15.5, (0, -1), 30, 11, "live")
    screen(150, 176, 25., (-.75, -.66), 26, 10, "live"); screen(-330, 252, 21., (.35, -1), 26, 10, "live"); screen(330, -262, 17., (-.7, .7), 28, 11, "live"); screen(-396, -250, 15., (1, .2), 24, 10, "live")
    for i, name in ((near(302, 60, 2450, 2850), "lawlab"), (near(-92, 182, 1700, 2100) - 34, "sarab"), (near(-20, -205, 4100, 4700), "bab"), (near(-283, -37, 3300, 3700), "shurfa")):  # names on the sides of the bridges
        for sd in (1, -1):
            B = BL if sd > 0 else BR; q = tr.at(i, sd * (B[i] + .76)); screens.append([round(float(q[0]), 2), round(float(q[1]), 2), round(float(H(i, sd * B[i])) - .47, 2), round(yaw(sd * tr.nl[i]), 3), 8.4, .74, name])

    print("trees", [tuple(int(v) for v in t[:2]) for t in trees]); print("columns", len(trees), "piers", npier, "beds", len(getattr(beds, "geoms", [1])), "jets", len(jets), "vaults", cb, "x", len(dline) - 1)
    return locals()


def dunes(me):
    """What there is outside: a great deal of it."""
    x = np.r_[np.linspace(X0 - 1, X0 - 200, 22), np.linspace(X0 - 230, X0 - 1700, 30)]; y = np.linspace(-1100, 1100, 90); A, B = np.meshgrid(x, y, indexing="ij"); D = X0 - A
    h = C.noise2(A * .8 + B * .35, B * .55 - A * .2, 7, 3, 330.); r = 1 - np.abs(h) * 2.2; Z = np.clip(D / 160, 0, 1) ** 1.3 * (9 * r + 7 * np.clip(C.noise2(A, B, 11, 2, 700.), 0, 1)) * (1 + D / 700) - 1.4 + .12 * C.noise2(A, B, 3, 2, 30.)
    me.quads("Dune", np.stack([A, B, Z], -1), np.array((.62, .36, .17)), flip=False)


def main(rays=26):
    import time
    t0 = time.time(); q = build(); me, tr, z, S, n, ds, inst, pl = (q[k] for k in ("me", "tr", "z", "S", "n", "ds", "inst", "pl")); lamps = [l for l in q["lamps"] if l[3] > 0]; print("built", round(time.time() - t0, 1), "s, lamps", len(lamps))
    solid = {"Road", "Apron", "Wall", "Stone", "Floor", "Bed", "Suite", "Arcade"}; V, T, o = [], [], 0
    for m in solid & set(me.m):
        g = me.m[m]; v = np.vstack(g["V"]); V.append(v); T.append(np.vstack(g["T"]) + o); o += len(v)
    occ = np.vstack(V), np.vstack(T); want = [m for m in ("Road", "Apron", "Kerb", "Wall", "Stone", "Floor", "Bed", "Arcade", "Rug", "Pool", "Water") if m in me.m]; P, N, cut = [], [], [0]
    for m in want:
        g = me.m[m]; v = np.vstack(g["V"]); P.append(v); N.append(normals(v, np.vstack(g["T"]))); cut.append(cut[-1] + len(v))
    ip = [(k, j, e) for k, L in inst.items() for j, e in enumerate(L)]; Pi = np.array([(e[0], e[1], e[2] + (1.4 if not k.startswith("person") else 1.1)) for k, _, e in ip]); mid = np.array([(*tr.p[i], z[i] + .9) for i in range(n)]); E = np.vstack([Pi, mid]); allP = np.vstack(P + [E]); allN = np.vstack(N + [np.tile((0, 0, 1.), (len(E), 1))])
    key = np.round(np.c_[allP, allN * 8], 2); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); light = bake(allP[first], allN[first], occ, lamps, rays)[inv.ravel()]; print("light on", len(u), "points", round(time.time() - t0, 1), "s")
    for m, a, b in zip(want, cut, cut[1:]):
        g = me.m[m]; l = light[a:b]
        if m != "Road":  # corners buried in something else take the light of the corners next to them
            T = np.vstack(g["T"])
            for _ in range(3):
                bad = l.sum(1) < .025; s_, c_ = np.zeros_like(l), np.zeros(len(l))
                for p_, q_ in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)):
                    ok = ~bad[T[:, q_]] & bad[T[:, p_]]; np.add.at(s_, T[ok, p_], l[T[ok, q_]]); np.add.at(c_, T[ok, p_], 1)
                l = np.where((bad & (c_ > 0))[:, None], s_ / np.maximum(c_, 1)[:, None] * .7, l)
        if m == "Road":
            c = np.vstack(g["C"]); g["C"] = [np.c_[c[:, 0], l[:, 0], np.sqrt(np.clip(l[:, 1] / 4, 0, 1))]]
        elif m not in ("Arcade", "Rug"):
            g["UV"] = [l]
        else:  # the arches need their texture coordinates, so the light goes in the colour
            g["C"] = [np.c_[l[:, 0], np.sqrt(np.clip(l[:, 1] / 4, 0, 1)), np.zeros(len(l))]]
    li = light[cut[-1]:cut[-1] + len(ip)]; lm = light[cut[-1] + len(ip):]
    for (k, j, e), l in zip(ip, li):
        e += [round(float(l[0]), 2), round(float(l[1]), 2)]
    near_road = lambda l: bool((np.hypot(np.hypot(tr.p[:, 0] - l[0], tr.p[:, 1] - l[1]), z - l[2] + 3) < 24).any())  # only those a car could be lit by
    dunes(me); near = lambda x, y, lo, hi: int(min((i for i in range(n) if lo <= S[i] <= hi), key=lambda i: math.hypot(tr.p[i, 0] - x, tr.p[i, 1] - y))); at = lambda v: int(v / ds)
    data = tr.json(name="Bir Tharwan", env="hall", inst=inst, sectors=[at(1500), at(3260)], sky=C.psmooth(lm[:, 0], 2).round(3).tolist(), lamp=C.psmooth(lm[:, 1], 2).round(3).tolist(), screens=q["screens"], jets=q["jets"], lights=[[round(float(v), 2) for v in l] for l in lamps if near_road(l)], cistern=[q["pe"], q["pw"]], lake=[round(float(v), 1) for v in (q["lake"].centroid.x, q["lake"].centroid.y)],
                   corners=[dict(name=k, at=at(v)) for k, v in (("Al-Bab", pl["t2"] - 60), ("Al-Khazzan", pl["t2"] + 230), ("Al-Zujaj", pl["t4"] + 60), ("As-Sarab", pl["sar"]), ("Al-Lawlab", pl["top"] + 40), ("Al-Arabesk", pl["out"] + 180), ("Ash-Shurfa", pl["bal"] - 90), ("Al-Hadiqa", pl["dn"] + 90), ("Al-Bir", pl["well"]), ("Al-Qantara", pl["S0"]), ("Al-Akhir", pl["S1"] + 110))])
    C.save("tharwan", tr, me, data, smooth=tuple(me.m)); print({k: len(v) for k, v in sorted(inst.items())}); print("lap estimate", round(tr.lap_time()[0], 1), "s, total", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 26)
