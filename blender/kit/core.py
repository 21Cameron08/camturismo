"""Cam Turismo modelling kit: numpy geometry in, Blender booleans/rendering/export out.

Design space: x forward, y left, z up, metres, x=0 at the middle of the wheelbase, z=0 ground.
"""
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
from scipy.interpolate import BSpline

# ---------------------------------------------------------------- materials
MATS = [
    "Paint", "Paint2", "Trim", "Gloss", "Carbon", "Chrome", "Metal", "Glass", "Lens", "Rubber",
    "Rim", "Rim2", "Disc", "Caliper", "Head", "Tail", "Amber", "Drl", "Interior", "Seat",
    "Gap", "Liner", "Plate", "Accent", "Wood", "Cone", "Cream", "White", "Glow", "Skin", "Cut", "RedLens",
    "Suit", "Helmet", "Curtain", "Brass", "Reverse", "Mesh",
]
MI = {m: i for i, m in enumerate(MATS)}
CFG = dict(low=False)  # race LOD: fewer corner segments, no text, no bevels


# ---------------------------------------------------------------- curves
def bsp(cv, n=1200):
    cv = np.asarray(cv, float)
    k = min(3, len(cv) - 1)
    t = np.concatenate([np.zeros(k), np.linspace(0, 1, len(cv) - k + 1), np.ones(k)])
    return BSpline(t, cv, k)(np.linspace(0, 1, n))


class Fn:
    """Smooth function of x from control vertices [(x, v), ...] or a constant."""

    def __init__(self, cv):
        if np.isscalar(cv):
            self.c = float(cv)
            self.x = None
        else:
            s = bsp(cv)
            o = np.argsort(s[:, 0], kind="stable")
            self.x, self.v = s[o, 0], s[o, 1]

    def __call__(self, x):
        x = np.asarray(x, float)
        if self.x is None:
            return np.full(x.shape, self.c)
        return np.interp(x, self.x, self.v)


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


# ---------------------------------------------------------------- Part
class Part:
    def __init__(self, V, T, M, src=None, uv=None, flat=False, ang=35):
        self.V = np.asarray(V, float).reshape(-1, 3)
        self.T = np.asarray(T, int).reshape(-1, 3)
        self.M = np.full(len(self.T), MI[M]) if isinstance(M, str) else np.asarray(M, int)
        self.src = src
        self.ang = 0 if flat else ang
        self.deco = False  # lettering: never shades its surroundings

    def copy(self):
        p = Part(self.V.copy(), self.T.copy(), self.M.copy(), self.src, ang=self.ang); p.deco = self.deco
        return p

    def move(self, x=0, y=0, z=0):
        p = self.copy(); p.V = p.V + np.array([x, y, z]); p.src = None if (x or y or z) else p.src
        return p

    def scale(self, x=1, y=1, z=1):
        p = self.copy(); p.V = p.V * np.array([x, y, z]); p.src = None
        if x * y * z < 0:
            p.T = p.T[:, ::-1]
        return p

    def rot(self, axis, deg, o=(0, 0, 0)):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        R = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
             "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
        p = self.copy(); o = np.asarray(o, float); p.V = (p.V - o) @ np.array(R).T + o; p.src = None
        return p

    def flipy(self):
        p = self.copy(); p.V[:, 1] *= -1; p.T = p.T[:, ::-1]
        return p  # lofts are symmetric so src stays valid

    def mat(self, name, only=None):
        p = self.copy()
        if only is None:
            p.M[:] = MI[name]
        else:
            p.M[p.M == MI[only]] = MI[name]
        return p

    def keep(self, mask):
        p = self.copy(); p.T = p.T[mask]; p.M = p.M[mask]
        return p.compact()

    def compact(self):
        used, inv = np.unique(self.T, return_inverse=True)
        self.V = self.V[used]; self.T = inv.reshape(-1, 3)
        return self

    def fnormals(self):
        a, b, c = self.V[self.T[:, 0]], self.V[self.T[:, 1]], self.V[self.T[:, 2]]
        n = np.cross(b - a, c - a)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-14)


def join(*parts):
    parts = [p for p in parts if p is not None and len(p.T)]
    if not parts:
        return Part(np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, int))
    V, T, M, o = [], [], [], 0
    for p in parts:
        V.append(p.V); T.append(p.T + o); M.append(p.M); o += len(p.V)
    src = parts[0].src if all(p.src is parts[0].src for p in parts) else None
    return Part(np.vstack(V), np.vstack(T), np.concatenate(M), src, ang=parts[0].ang)


def both(p):
    return join(p, p.flipy())


# ---------------------------------------------------------------- blender bridge
def materials():
    out = []
    for m in MATS:
        out.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    return out


def to_mesh(p, name="tmp"):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(p.V)); me.vertices.foreach_set("co", p.V.astype(np.float32).ravel())
    n = len(p.T)
    me.loops.add(n * 3); me.loops.foreach_set("vertex_index", p.T.astype(np.int32).ravel())
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32))
    for m in materials():
        me.materials.append(m)
    me.polygons.foreach_set("material_index", p.M.astype(np.int32))
    me.update(calc_edges=True)
    return me


def from_mesh(me):
    me.calc_loop_triangles()
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V)
    n = len(me.loop_triangles)
    T = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get("vertices", T)
    M = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", M)
    return V.reshape(-1, 3).astype(float), T.reshape(-1, 3), M


def boolean(a, b, op="DIFFERENCE", solver="MANIFOLD"):
    if not len(a.T):
        return a
    if not len(b.T):
        return a if op != "INTERSECT" else Part(np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, int))
    ma, mb = to_mesh(a, "A"), to_mesh(b, "B")
    oa, ob = bpy.data.objects.new("A", ma), bpy.data.objects.new("B", mb)
    sc = bpy.context.scene.collection
    sc.objects.link(oa); sc.objects.link(ob)
    md = oa.modifiers.new("b", "BOOLEAN"); md.operation = op; md.object = ob; md.solver = solver
    dg = bpy.context.evaluated_depsgraph_get()
    ev = oa.evaluated_get(dg); me = ev.to_mesh()
    V, T, M = from_mesh(me)
    ev.to_mesh_clear()
    for o in (oa, ob):
        bpy.data.objects.remove(o)
    bpy.data.meshes.remove(ma); bpy.data.meshes.remove(mb)
    if not len(T) and solver == "MANIFOLD" and op != "INTERSECT":
        return boolean(a, b, op, "EXACT")
    return Part(V, T, M, a.src, ang=a.ang)


def cut(a, *bs):
    for b in bs:
        a = boolean(a, b, "DIFFERENCE")
    return a


def inter(a, b):
    return boolean(a, b, "INTERSECT")


def union(a, *bs):
    for b in bs:
        a = boolean(a, b, "UNION")
    return a


def bevel(p, w=0.004, seg=2, ang=40):
    if CFG["low"]:
        return p
    me = to_mesh(p); ob = bpy.data.objects.new("bv", me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("w", "WELD"); md.merge_threshold = 1e-5
    md = ob.modifiers.new("b", "BEVEL"); md.width = w; md.segments = seg; md.limit_method = "ANGLE"
    md.angle_limit = math.radians(ang); md.use_clamp_overlap = True
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh()
    V, T, M = from_mesh(m2); ev.to_mesh_clear()
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return Part(V, T, M, p.src, ang=p.ang or 35)


# ---------------------------------------------------------------- 2D outlines
def rpoly(pts, seg=6):
    """Rounded polygon: pts are (a, b) or (a, b, radius)."""
    if CFG["low"]:
        seg = max(1, seg // 3)
    P = [np.array(p[:2], float) for p in pts]
    R = [p[2] if len(p) > 2 else 0 for p in pts]
    out = []
    n = len(P)
    for i in range(n):
        p, a, b = P[i], P[i - 1], P[(i + 1) % n]
        if R[i] <= 0:
            out.append(p); continue
        da, db = a - p, b - p
        la, lb = np.linalg.norm(da), np.linalg.norm(db)
        da, db = da / la, db / lb
        half = math.acos(np.clip(da @ db, -1, 1)) / 2
        t = min(R[i] / max(math.tan(half), 1e-6), la * .49, lb * .49)
        A, B = p + da * t, p + db * t
        for s in np.linspace(0, 1, seg + 1):  # G2-ish quartic corner
            q = [A, (A + p) / 2, p, (B + p) / 2, B]
            while len(q) > 1:
                q = [q[k] * (1 - s) + q[k + 1] * s for k in range(len(q) - 1)]
            out.append(q[0])
    return clean(np.array(out))


def clean(o, eps=1e-5):
    o = np.asarray(o, float)
    d = np.linalg.norm(o - np.roll(o, 1, axis=0), axis=1)
    return o[d > eps]


def spline_poly(cv, n=60):
    """Closed smooth outline through a control polygon (uniform cubic B-spline)."""
    cv = np.asarray(cv, float); k = len(cv)
    t = np.linspace(0, k, n, endpoint=False)
    i = np.floor(t).astype(int); f = (t - i)[:, None]
    g = lambda j: cv[(i + j) % k]
    return (g(-1) * (1 - f) ** 3 + g(0) * (3 * f ** 3 - 6 * f ** 2 + 4) + g(1) * (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) + g(2) * f ** 3) / 6


def circle(cx, cz, r, n=48, a0=0, a1=360):
    a = np.radians(np.linspace(a0, a1, n, endpoint=(a1 - a0) % 360 != 0))
    return np.c_[cx + r * np.cos(a), cz + r * np.sin(a)]


def area2(o):
    x, y = o[:, 0], o[:, 1]
    return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def offset(o, d):
    """Offset closed outline outward by d (mitred)."""
    o = clean(o)
    if area2(o) < 0:
        o = o[::-1]
    e = np.roll(o, -1, axis=0) - o
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    n = np.c_[e[:, 1], -e[:, 0]]
    np_ = np.roll(n, 1, axis=0)
    m = n + np_
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    c = np.maximum(np.sum(m * n, axis=1, keepdims=True), .4)
    return o + m * d / c


def stroke(path, w):
    """Open polyline path -> thin closed outline."""
    p = np.asarray(path, float)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-5]]
    e = np.diff(p, axis=0); e /= np.linalg.norm(e, axis=1, keepdims=True)
    n = np.c_[-e[:, 1], e[:, 0]]
    nv = np.vstack([n[:1], (n[:-1] + n[1:]), n[-1:]])
    nv /= np.linalg.norm(nv, axis=1, keepdims=True)
    c = np.ones(len(p)); c[1:-1] = np.maximum(np.sum(nv[1:-1] * n[1:], axis=1), .4)
    off = nv * (w / 2 / c)[:, None]
    return np.vstack([p + off, (p - off)[::-1]])


def curve2(cv, n=40):
    return bsp(cv, n)


# ---------------------------------------------------------------- solids
AX = {"y": (0, 2, 1), "z": (0, 1, 2), "x": (1, 2, 0)}  # outline axes -> (a, b, extrude)


def prism(o, axis, lo, hi, mat="Cut"):
    """Extrude 2D outline. axis y: outline is (x,z). axis z: (x,y). axis x: (y,z)."""
    o = clean(o)
    if area2(o) < 0:
        o = o[::-1]
    n = len(o)
    ia, ib, ic = AX[axis]
    V = np.zeros((2 * n, 3))
    V[:n, ia] = V[n:, ia] = o[:, 0]; V[:n, ib] = V[n:, ib] = o[:, 1]
    V[:n, ic] = lo; V[n:, ic] = hi
    tri = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in o]]))
    # ensure ccw
    a, b, c = o[tri[:, 0]], o[tri[:, 1]], o[tri[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    tri[s < 0] = tri[s < 0][:, ::-1]
    i = np.arange(n); j = (i + 1) % n
    T = np.vstack([tri[:, ::-1], tri + n, np.c_[i, j, j + n], np.c_[i, j + n, i + n]])
    if axis == "y":  # (x,z,y) is left handed
        T = T[:, ::-1]
    return Part(V, T, mat)


def ring_prism(o, w, axis, lo, hi, mat="Gap"):
    return cut(prism(offset(o, w / 2), axis, lo, hi, mat), prism(offset(o, -w / 2), axis, lo - .01, hi + .01, mat))


def box(cx, cy, cz, sx, sy, sz, mat="Trim", r=0.0, seg=2):
    o = np.array([[-sx / 2, -sy / 2], [sx / 2, -sy / 2], [sx / 2, sy / 2], [-sx / 2, sy / 2]])
    p = prism(o, "z", -sz / 2, sz / 2, mat)
    if r > 0:
        p = bevel(p, r, seg)
    return p.move(cx, cy, cz)


def lathe(prof, n=48, axis="y", mat="Trim", closed=True):
    """Revolve (r, h) profile about axis through origin. closed: profile is a closed loop."""
    prof = np.asarray(prof, float)
    if closed and area2(prof) < 0:
        prof = prof[::-1]
    k = len(prof)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.zeros((n, k, 3))
    V[..., 0] = prof[:, 0] * np.cos(a)[:, None]
    V[..., 2] = prof[:, 0] * np.sin(a)[:, None]
    V[..., 1] = prof[:, 1]
    idx = np.arange(n * k).reshape(n, k)
    i2 = np.roll(idx, -1, axis=0)
    if closed:
        j2 = np.roll(idx, -1, axis=1); ij = np.roll(i2, -1, axis=1)
        q = np.stack([idx, i2, ij, j2], -1).reshape(-1, 4)
    else:
        q = np.stack([idx[:, :-1], i2[:, :-1], i2[:, 1:], idx[:, 1:]], -1).reshape(-1, 4)
    T = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    p = Part(V.reshape(-1, 3), T[:, ::-1], mat)  # faces look outwards: the game, unlike Blender, draws one side only
    if axis == "x":
        p.V = p.V[:, [1, 0, 2]]; p.T = p.T[:, ::-1]
    elif axis == "z":
        p.V = p.V[:, [0, 2, 1]]; p.T = p.T[:, ::-1]
    return weld(p)


def cyl(c, r, h, axis="y", n=32, mat="Trim", r2=None):
    """Solid cylinder/cone centred at c, length h along axis, r at low end, r2 at high end."""
    r2 = r if r2 is None else r2
    p = lathe([(0, -h / 2), (r, -h / 2), (r2, h / 2), (0, h / 2)], n, axis, mat)
    return p.move(*c)


def sphere(c, r, n=24, mat="Trim", sx=1, sy=1, sz=1):
    a = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1)
    p = lathe(np.c_[np.cos(a) * r, np.sin(a) * r], n, "z", mat, closed=False)
    return p.scale(sx, sy, sz).move(*c)


def weld(p, eps=1e-6):
    q = np.round(p.V / eps).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    T = inv.reshape(-1)[p.T]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    return Part(p.V[first], T[ok], p.M[ok], p.src, ang=p.ang)


def tube(path, r, n=10, mat="Metal", closed=False):
    """Round tube along a 3D path; r scalar or per-point."""
    P = np.asarray(path, float); m = len(P)
    r = np.full(m, r) if np.isscalar(r) else np.asarray(r, float)
    tan = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    up = np.array([0, 0, 1.0]) if abs(tan[0, 2]) < .9 else np.array([1.0, 0, 0])
    rings = []
    u = np.cross(tan[0], up); u /= np.linalg.norm(u)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for i in range(m):
        u = u - tan[i] * (u @ tan[i]); u /= np.linalg.norm(u)
        v = np.cross(tan[i], u)
        rings.append(P[i] + r[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    return skin(rings, mat, closed)


def skin(rings, mat="Trim", closed=False, cap=True):
    """Loft closed rings (list of (k,3)) into a solid."""
    R = np.asarray(rings, float); m, k = R.shape[:2]
    idx = np.arange(m * k).reshape(m, k)
    a = idx if closed else idx[:-1]; b = np.roll(idx, -1, 0) if closed else idx[1:]
    q = np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], -1).reshape(-1, 4)
    T = [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    V = R.reshape(-1, 3)
    if cap and not closed:
        c0, c1 = len(V), len(V) + 1
        V = np.vstack([V, R[0].mean(0), R[-1].mean(0)])
        j = np.arange(k); j2 = (j + 1) % k
        T += [np.c_[idx[0][j2], idx[0][j], np.full(k, c0)], np.c_[idx[-1][j], idx[-1][j2], np.full(k, c1)]]
    p = Part(V, np.vstack(T), mat)
    # orient outward
    a, b, c = p.V[p.T[:, 0]], p.V[p.T[:, 1]], p.V[p.T[:, 2]]
    if np.sum(np.cross(a, b) * c) < 0:
        p.T = p.T[:, ::-1]
    return p


def hull(pts, mat="Paint", ang=9):
    """Convex solid round a set of points: armour plate, folded sheet, anything made of flat faces."""
    bm = bmesh.new(); vs = [bm.verts.new(tuple(float(q) for q in p)) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs); bmesh.ops.delete(bm, geom=list({v for v in r["geom_interior"] + r["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    V = [v.co[:] for v in bm.verts]; T = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    p = Part(np.array(V), np.array(T), mat, ang=ang); a, b, c = (p.V[p.T[:, q]] - p.V.mean(0) for q in range(3))
    f = np.sum(np.cross(a, b) * c, axis=1) < 0; p.T[f] = p.T[f][:, ::-1]
    return p


def text(s, size=.1, depth=.002, mat="Chrome", font=None, bold=0.0, extr=True, res=2):
    """Text solid in the x-z plane facing -y (readable from the right side), centred at origin."""
    if CFG["low"]:
        return join()
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size; cu.extrude = depth; cu.resolution_u = res
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.offset = bold
    if font:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ob)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    V, T, M = from_mesh(me); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    p = Part(V, T, mat); p.deco = True
    return p.rot("x", 90)


# ---------------------------------------------------------------- Loft
class Loft:
    """Car body surface from character lines.

    lines: list of dicts from top centre to bottom centre: {y: cv, z: cv, r: rounding 0..0.5}
      first and last line have y == 0. y/z are Fn control vertices over station X.
    front/rear: dict(d=corner depth, p=squareness, prof=[(z, setback)...], blend=length or None for linear remap)
    flares: list of dict(x, z, r, a=amount, w=width, box=bool, zmax)
    """

    def __init__(self, xf, xr, lines, front, rear, flares=(), nu=(16, 72, 16), ns=5, nc=6, warp=None):
        self.args = (xf, xr, lines, front, rear, flares, nu, ns, nc)
        self.xf, self.xr = xf, xr
        th = np.linspace(0, np.pi / 2, nu[0] + 1)
        tf = np.sin(th[::-1]) ** (2 / front["p"]); cf = np.cos(th[::-1]) ** (2 / front["p"]); cf[0] = 0
        th = np.linspace(0, np.pi / 2, nu[2] + 1)
        tr = np.sin(th) ** (2 / rear["p"]); cr = np.cos(th) ** (2 / rear["p"]); cr[-1] = 0
        Xf = xf - front["d"] + front["d"] * tf
        Xr = xr + rear["d"] - rear["d"] * tr
        Xm = np.linspace(Xf[-1], Xr[0], nu[1] + 1)[1:-1]
        X = np.concatenate([Xf, Xm, Xr]); C = np.concatenate([cf, np.ones(len(Xm)), cr])
        k = len(lines)
        Y = np.stack([Fn(l["y"])(X) * C ** l.get("c", 1) for l in lines], 1)
        Z = np.stack([Fn(l["z"])(X) for l in lines], 1)
        rr = [l.get("r", .3) for l in lines]
        Y[:, 0] = 0; Y[:, -1] = 0
        # sections
        ctrl = np.stack([Y, Z], -1)  # nu,k,2
        mir0 = ctrl[:, 1] * np.array([-1, 1]); mir1 = ctrl[:, -2] * np.array([-1, 1])
        ext = np.concatenate([mir0[:, None], ctrl, mir1[:, None]], 1)
        cols = []

        def corner(j, s):  # j index in ctrl, s in 0..1
            p, a, b = ext[:, j + 1], ext[:, j], ext[:, j + 2]
            ra = rr[j]
            A, B = p + (a - p) * ra, p + (b - p) * ra
            q = [A, (A + p) / 2, p, (B + p) / 2, B]
            while len(q) > 1:
                q = [q[i] * (1 - s) + q[i + 1] * s for i in range(len(q) - 1)]
            return q[0]

        for j in range(k):
            s0, s1 = (0.5, 1) if j == 0 else ((0, .5) if j == k - 1 else (0, 1))
            m = nc if 0 < j < k - 1 else max(2, nc // 2)
            for s in np.linspace(s0, s1, m + 1):
                cols.append(corner(j, s))
            if j < k - 1:
                e0, e1 = corner(j, 1), corner(j + 1, 0)
                for s in np.linspace(0, 1, ns + 1)[1:-1]:
                    cols.append(e0 * (1 - s) + e1 * s)
        S = np.stack(cols, 1)  # nu, nv, 2
        # drop duplicate columns (full rounding leaves zero length segments)
        keep = [0] + [i for i in range(1, S.shape[1]) if np.abs(S[:, i] - S[:, i - 1]).max() > 1e-4]
        S = S[:, keep]
        P = np.zeros(S.shape[:2] + (3,))
        P[..., 1] = S[..., 0]; P[..., 2] = S[..., 1]
        z = S[..., 1]; XX = X[:, None] * np.ones_like(z)
        ff, fr = Fn(front["prof"])(z), Fn(rear["prof"])(z)
        if front.get("blend"):
            XX = XX - ff * smooth(xf - front["blend"], xf, X)[:, None]
        if rear.get("blend"):
            XX = XX + fr * smooth(xr + rear["blend"], xr, X)[:, None]
        if not front.get("blend") and not rear.get("blend"):
            t = (X - xr)[:, None] / (xf - xr)
            XX = (xr + fr) + ((xf - ff) - (xr + fr)) * t
        P[..., 0] = XX
        P[0, :, 1] = 0; P[-1, :, 1] = 0; P[:, 0, 1] = 0; P[:, -1, 1] = 0
        self._build(P)
        if flares:
            ny = np.abs(self.N[self.iL][..., 1])
            for f in flares:
                r = np.hypot(P[..., 0] - f["x"], (P[..., 2] - f["z"]) / f.get("sz", 1))
                R, w = f["r"], f["w"]
                g = 1 - smooth(R, R + w, r)
                if f.get("box"):
                    g = 1 - smooth(R + w * (1 - f["box"]), R + w, r)
                wt = smooth(.25, .7, ny) * smooth(f.get("zmax", 9) + .02, f.get("zmax", 9) - .1, P[..., 2])
                P[..., 1] += f["a"] * g * wt
            P[0, :, 1] = 0; P[-1, :, 1] = 0; P[:, 0, 1] = 0; P[:, -1, 1] = 0
            self._build(P)
        if warp:
            P2 = warp(P.copy()); P2[0, :, 1] = 0; P2[-1, :, 1] = 0; P2[:, 0, 1] = 0; P2[:, -1, 1] = 0
            self._build(P2)
        self._inset = {}

    def _build(self, P):
        nu, nv = P.shape[:2]
        iL = np.arange(nu * nv).reshape(nu, nv)
        inner = np.zeros((nu, nv), bool); inner[1:-1, 1:-1] = True
        iR = iL.copy(); iR[inner] = nu * nv + np.arange(inner.sum())
        V = np.vstack([P.reshape(-1, 3), P[inner] * np.array([1, -1, 1])])

        def quads(I, flip):
            q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
            return q[:, ::-1] if flip else q
        Q = np.vstack([quads(iL, True), quads(iR, False)])
        a, b, c, d = (V[Q[:, i]] for i in range(4))
        fn = np.cross(c - a, d - b)
        vol = np.sum(a * fn)
        if vol < 0:
            Q = Q[:, ::-1]; fn = -fn
        N = np.zeros_like(V)
        for i in range(4):
            np.add.at(N, Q[:, i], fn)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
        self.P, self.V, self.N, self.T, self.iL = P, V, N, T, iL
        self._bvh = None

    def solid(self, d=0.0, mat="Skin"):
        """Closed solid offset inward by d."""
        V = self.V - self.N * d if d else self.V
        p = Part(V, self.T, mat, self)
        return weld(p)

    def sheet(self, d, *shapes, mat="Trim", minus=(), side=None):
        """Piece of the (offset) surface inside all prisms."""
        p = self.solid(d, "Skin")
        for s in shapes:
            p = inter(p, s.mat("Cut"))
        for s in minus:
            p = cut(p, s.mat("Cut"))
        p = p.keep(p.M == MI["Skin"])
        p.src = self
        return p.mat(mat)

    def pocket(self, shape, depth, wall="Trim", floor="Trim"):
        """Tool: cut this from the body to recess `shape` by `depth` along the surface normal."""
        return cut(shape.mat(wall), self.solid(depth, floor))

    def normals_at(self, pts):
        if self._bvh is None:
            self._bvh = BVHTree.FromPolygons([tuple(v) for v in self.V], [tuple(t) for t in self.T.tolist()])
        out = np.zeros((len(pts), 3)); dist = np.zeros(len(pts))
        find = self._bvh.find_nearest
        idx = np.zeros(len(pts), int); loc = np.zeros((len(pts), 3))
        for i, p in enumerate(pts):
            l, n, k, d = find(p)
            idx[i] = k; loc[i] = l; dist[i] = d
        t = self.T[idx]; a, b, c = self.V[t[:, 0]], self.V[t[:, 1]], self.V[t[:, 2]]
        v0, v1, v2 = b - a, c - a, loc - a
        d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1)
        d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1); den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)[:, None]; w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1)[:, None]
        out = self.N[t[:, 0]] * (1 - v - w) + self.N[t[:, 1]] * v + self.N[t[:, 2]] * w
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
        return out, dist

    def y_at(self, x, z):
        """Outer half-width at side-view point."""
        hit = self.ray((x, 3, z), (0, -1, 0)); return hit[1] if hit else 0

    def z_at(self, x, y):
        hit = self.ray((x, y, 5), (0, 0, -1)); return hit[2] if hit else 0

    def x_at(self, y, z, front=True):
        hit = self.ray((9 if front else -9, y, z), (-1 if front else 1, 0, 0)); return hit[0] if hit else 0

    def ray(self, o, d):
        self.normals_at(np.zeros((1, 3))) if self._bvh is None else None
        l, n, i, k = self._bvh.ray_cast(o, d)
        return None if l is None else tuple(l)


# ---------------------------------------------------------------- shading normals
def corner_normals(p):
    """Per-corner normals: exact loft normals on skin, angle-limited smoothing elsewhere."""
    fn = p.fnormals()
    out = np.repeat(fn[:, None], 3, 1)
    nt = len(p.T)
    if p.ang:
        q = np.round(p.V / 2e-5).astype(np.int64)
        _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1)
        a, b, c = p.V[p.T[:, 0]], p.V[p.T[:, 1]], p.V[p.T[:, 2]]
        E = [b - a, c - b, a - c]
        L = [np.maximum(np.linalg.norm(e, axis=1), 1e-12) for e in E]
        angs = np.stack([np.arccos(np.clip(-(E[(i - 1) % 3] * E[i]).sum(1) / (L[(i - 1) % 3] * L[i]), -1, 1)) for i in range(3)], 1)
        cv = inv[p.T].reshape(-1); order = np.argsort(cv, kind="stable")
        cs = cv[order]; starts = np.r_[0, np.flatnonzero(np.diff(cs)) + 1, len(cs)]
        cosl = math.cos(math.radians(p.ang)); fidx = order // 3; aw = angs.reshape(-1)[order]
        res = np.empty((nt * 3, 3))
        for s, e in zip(starts[:-1], starts[1:]):
            f = fidx[s:e]; n = fn[f]
            W = ((n @ n.T) > cosl) * aw[s:e][None]
            res[order[s:e]] = W @ n
        res /= np.maximum(np.linalg.norm(res, axis=1, keepdims=True), 1e-12)
        out = res.reshape(nt, 3, 3)
    if p.src is not None:
        vn, dist = p.src.normals_at(p.V)
        cn = vn[p.T]
        avg = cn.mean(1); avg /= np.maximum(np.linalg.norm(avg, axis=1, keepdims=True), 1e-12)
        ok = ((avg * fn).sum(1) > .8) & (dist[p.T].max(1) < .13)
        # degenerate slivers: trust the source
        ar = np.linalg.norm(np.cross(p.V[p.T[:, 1]] - p.V[p.T[:, 0]], p.V[p.T[:, 2]] - p.V[p.T[:, 0]]), axis=1)
        ok |= (ar < 2e-7) & (dist[p.T].max(1) < .002)
        out[ok] = cn[ok]
    return out
