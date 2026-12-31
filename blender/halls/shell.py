"""Rooms you can walk through. A Shell is built from flat and rolled-out pieces, each with its own place on one light map;
Cycles then works out the light of every lamp group once, and the game only has to look it up.

Everything here is written in the game's own axes: x across, y up, z along. It is turned into Blender's on the way in and back on the way out.
"""
import math
import os
import numpy as np
import bpy

B = lambda V: np.c_[V[:, 0], -V[:, 2], V[:, 1]]


class Shell:
    def __init__(self, name, px=1024):
        self.name = name; self.px = px; self.ch = []   # charts: (mat, V (r, c, 3), density)

    def grid(self, mat, P, dens=1.0, flip=False):
        """P: (rows, cols, 3) points of a developable patch; faces look along d(cols) x d(rows)."""
        P = np.asarray(P, float); P = P[::-1] if flip else P
        self.ch.append((mat, P, dens)); return self

    def quad(self, mat, o, u, v, dens=1.0, flip=False, cut=None):
        """Parallelogram from corner o, sides u and v, looking along u x v. cut: list of (u0, u1, v0, v1) openings, as shares of the sides."""
        o, u, v = (np.asarray(q, float) for q in (o, u, v))
        if not cut:
            return self.grid(mat, np.array([[o, o + u], [o + v, o + u + v]]), dens, flip)
        us = sorted({0, 1, *[c[0] for c in cut], *[c[1] for c in cut]}); vs = sorted({0, 1, *[c[2] for c in cut], *[c[3] for c in cut]})
        inside = lambda a, b: any(c[0] < a < c[1] and c[2] < b < c[3] for c in cut)
        # join the pieces left standing into columns, then rows, so that there are few seams
        for i in range(len(us) - 1):
            j = 0
            while j < len(vs) - 1:
                if inside((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2):
                    j += 1; continue
                k = j
                while k + 1 < len(vs) - 1 and not inside((us[i] + us[i + 1]) / 2, (vs[k + 1] + vs[k + 2]) / 2):
                    k += 1
                a, b, c, d = us[i], us[i + 1], vs[j], vs[k + 1]
                self.grid(mat, np.array([[o + u * a + v * c, o + u * b + v * c], [o + u * a + v * d, o + u * b + v * d]]), dens, flip); j = k + 1
        return self

    def roll(self, mat, prof, z0, z1, dens=1.0, flip=False, closed=False):
        """An (x, y) outline drawn out from z0 to z1, unrolled flat on the light map."""
        p = np.asarray(prof, float); p = np.vstack([p, p[:1]]) if closed else p
        return self.grid(mat, np.stack([np.c_[p, np.full(len(p), z0)], np.c_[p, np.full(len(p), z1)]]), dens, flip)

    def box(self, mat, x0, x1, y0, y1, z0, z1, faces="xXYzZ", dens=1.0):
        """Faces: small letter for the low side, capital for the high side."""
        X, Y, Z = x1 - x0, y1 - y0, z1 - z0; Q = self.quad
        if "x" in faces: Q(mat, (x0, y0, z0), (0, 0, Z), (0, Y, 0), dens)
        if "X" in faces: Q(mat, (x1, y0, z1), (0, 0, -Z), (0, Y, 0), dens)
        if "z" in faces: Q(mat, (x1, y0, z0), (-X, 0, 0), (0, Y, 0), dens)
        if "Z" in faces: Q(mat, (x0, y0, z1), (X, 0, 0), (0, Y, 0), dens)
        if "Y" in faces: Q(mat, (x0, y1, z1), (X, 0, 0), (0, 0, -Z), dens)
        if "y" in faces: Q(mat, (x0, y0, z0), (X, 0, 0), (0, 0, Z), dens)
        return self

    def pack(self, pad=3):
        """Every piece laid flat at the same scale, tallest first, in rows."""
        S = []
        for m, P, d in self.ch:
            w = np.linalg.norm(np.diff(P, axis=1), axis=2).max(0).cumsum() if P.shape[1] > 1 else np.zeros(1); h = np.linalg.norm(np.diff(P, axis=0), axis=2).max(1).cumsum()
            S.append((np.r_[0, w] * d, np.r_[0, h] * d))
        def lay(k):
            box = [((s[0][-1] * k), (s[1][-1] * k)) for s in S]; turn = [b[1] > b[0] for b in box]; dim = [(max(b), min(b)) for b in box]
            o = sorted(range(len(S)), key=lambda i: -dim[i][1]); x = y = pad; rh = 0; at = {}
            # rows from the bottom, each filled as far as it will go
            left = list(o)
            while left:
                i = left[0]; rh = dim[i][1]; x = pad; row = []
                if y + rh + pad > self.px: return None
                for j in list(left):
                    w, h = dim[j]
                    if h <= rh + 1e-6 and x + w + pad <= self.px: at[j] = (x, y, turn[j]); x += w + 2 * pad; left.remove(j); row.append(j)
                if not row: return None
                y += rh + 2 * pad
            return at
        lo, hi = 1.0, 400.0
        for _ in range(40):
            k = (lo + hi) / 2
            if lay(k): lo = k
            else: hi = k
        at = lay(lo); self.uv = []
        for i, (su, sv) in enumerate(S):
            x, y, t = at[i]; U, W = np.meshgrid(su * lo, sv * lo); self.uv.append(np.stack([x + (W if t else U), y + (U if t else W)], -1) / self.px)
        self.k = lo; print(f"{self.name}: {len(S)} pieces, {100 / lo:.1f} cm to a texel"); return self

    def mesh(self, skip=()):
        """-> V, T, UV, mat index per triangle, normals per vertex"""
        V, T, U, M, N, o = [], [], [], [], [], 0; mats = sorted({c[0] for c in self.ch})
        for (m, P, d), uv in zip(self.ch, self.uv):
            if m in skip: continue
            r, c = P.shape[:2]; idx = np.arange(r * c).reshape(r, c) + o; q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
            du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
            V.append(P.reshape(-1, 3)); U.append(uv.reshape(-1, 2)); N.append(n.reshape(-1, 3)); T.append(np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])); M.append(np.full(len(q) * 2, mats.index(m))); o += r * c
        return np.vstack(V), np.vstack(T), np.vstack(U), np.concatenate(M), np.vstack(N), mats


def to_object(name, V, T, U, M, mats, N=None, col=None):
    me = bpy.data.meshes.new(name); V = B(np.asarray(V, float)); k = len(T)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(k * 3); me.loops.foreach_set("vertex_index", np.asarray(T, np.int32).ravel())
    me.polygons.add(k); me.polygons.foreach_set("loop_start", np.arange(0, k * 3, 3, dtype=np.int32))
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set("material_index", np.asarray(M, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(k, bool))
    if U is not None:
        l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.asarray(U)[np.asarray(T).reshape(-1)].astype(np.float32).ravel())
    if col is not None:
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.asarray(col, np.float32).ravel())
    me.update(calc_edges=True)
    if N is not None: me.normals_split_custom_set_from_vertices([tuple(n) for n in B(np.asarray(N, float))])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


# ---------------------------------------------------------------- light
def fresh(samples=128, bounces=6):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = False
    c.max_bounces = bounces; c.diffuse_bounces = bounces; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 8; s.render.bake.margin = 6; s.render.bake.use_clear = True; s.render.threads_mode = "AUTO"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0; return s


def surface(name, albedo, img=None, emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); d = nt.nodes.new("ShaderNodeBsdfDiffuse")
    d.inputs[0].default_value = (*([albedo] * 3 if np.isscalar(albedo) else albedo), 1); nt.links.new(d.outputs[0], out.inputs[0])
    if emit:
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = emit; a = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(d.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], out.inputs[0])
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.nodes.active = t
    return m


def area(at, size, power, look=(0, -1, 0), spread=180):
    """Rectangular lamp. power is what a square metre gives off, so that a long lamp is not dimmer than a short one."""
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = power * size[0] * size[1]; l.spread = math.radians(spread); o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o)
    a = B(np.array([at], float))[0]; d = B(np.array([look], float))[0]; o.location = a; from mathutils import Vector
    o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); return o


def spot(at, to, power, cone=50, blend=.8, r=.05):
    l = bpy.data.lights.new("s", "SPOT"); l.energy = power; l.spot_size = math.radians(cone); l.spot_blend = blend; l.shadow_soft_size = r; o = bpy.data.objects.new("s", l); bpy.context.scene.collection.objects.link(o)
    a, t = B(np.array([at, to], float)); o.location = a; from mathutils import Vector
    o.rotation_euler = Vector(t - a).to_track_quat("-Z", "Y").to_euler(); return o


def bake(ob, px, groups, albedo, res=1.0):
    """groups: list of functions that put their lamps up (and may return {material: emission}). -> float array (h, w, n)"""
    out = []; n = int(px * res)
    for g in groups:
        img = bpy.data.images.new("lm", n, n, float_buffer=True, alpha=False); img.colorspace_settings.name = "Non-Color"; had = set(bpy.data.objects); em = g() or {}
        for s in ob.data.materials: surface(s.name, em.get("albedo", {}).get(s.name, albedo.get(s.name, .7)), img, em.get(s.name))
        bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=6, use_clear=True)
        a = np.array(img.pixels[:], np.float32).reshape(n, n, -1)[..., :3].mean(-1); out.append(a)
        for o in set(bpy.data.objects) - had: bpy.data.objects.remove(o)
        bpy.data.images.remove(img)
    return np.stack(out, -1)


def smooth(A, uvs, px, s=1.0):
    """Takes the grain out, piece by piece, so that no light runs from one piece into its neighbour."""
    from scipy.ndimage import gaussian_filter
    out = A.copy(); n = A.shape[0]
    for uv in uvs:
        a, b = uv.reshape(-1, 2).min(0) * n, uv.reshape(-1, 2).max(0) * n; x0, y0 = np.maximum(np.floor(a).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(b).astype(int) + 2, n)
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        for c in range(A.shape[2]): out[y0:y1, x0:x1, c] = gaussian_filter(A[y0:y1, x0:x1, c], s, mode="nearest")
    return out


def clean(A, uvs, px):
    """The grain taken out by Open Image Denoise (pip install pyoidn), every piece on its own; without it, by smoothing."""
    try: import pyoidn as D
    except ImportError: return smooth(A, uvs, px, 1.6)
    out = smooth(A, uvs, px, .6).astype(np.float32); n = A.shape[0]
    with D.Device() as dev:
        dev.commit()
        for uv in uvs:
            a, b = uv.reshape(-1, 2).min(0) * n, uv.reshape(-1, 2).max(0) * n; x0, y0 = np.maximum(np.floor(a).astype(int), 0); x1, y1 = np.minimum(np.ceil(b).astype(int), n)
            if x1 - x0 < 15 or y1 - y0 < 15: # an edge or a frame: smoothed along its length
                from scipy.ndimage import gaussian_filter, distance_transform_edt
                lum = A[y0:y1, x0:x1].sum(2); hid = lum < .25 * np.median(lum); near = distance_transform_edt(hid, return_distances=False, return_indices=True) if hid.any() and not hid.all() else None; B = A[y0:y1, x0:x1] if near is None else A[y0:y1, x0:x1][near[0], near[1]] # what is buried in the next piece takes the light of what is not
                w = np.stack([gaussian_filter(B[..., c], (.7, 5) if x1 - x0 > y1 - y0 else (5, .7), mode="nearest") for c in range(A.shape[2])], -1)
                Y0, Y1, X0, X1 = max(y0 - 3, 0), min(y1 + 3, n), max(x0 - 3, 0), min(x1 + 3, n); out[Y0:Y1, X0:X1] = np.pad(w, ((y0 - Y0, Y1 - y1), (x0 - X0, X1 - x1), (0, 0)), mode="edge"); continue
            for c in range(A.shape[2]):
                p = np.pad(A[y0:y1, x0:x1, c], 24, mode="reflect" if min(x1 - x0, y1 - y0) > 26 else "edge").astype(np.float32); k = max(float(np.percentile(p, 99)), 1e-6); src = np.ascontiguousarray(np.repeat(p[..., None] / k, 3, 2)); dst = np.zeros_like(src)
                with D.Filter(dev, D.OIDN_FILTER_TYPE_RT_LIGHTMAP) as f: f.set_image("color", src, D.OIDN_FORMAT_FLOAT3); f.set_image("output", dst, D.OIDN_FORMAT_FLOAT3); f.commit(); f.execute()
                q = np.maximum(dst.mean(2) * k, 0); w = q[24:-24, 24:-24]; Y0, Y1, X0, X1 = max(y0 - 3, 0), min(y1 + 3, n), max(x0 - 3, 0), min(x1 + 3, n); e = np.pad(w, ((y0 - Y0, Y1 - y1), (x0 - X0, X1 - x1)), mode="edge"); out[Y0:Y1, X0:X1, c] = e; out[y0:y1, x0:x1, c] = w
    if dev is not None and out.min() < 0: out = np.maximum(out, 0)
    return out


def save_map(path, A, top):
    """Square root coded, three groups to a picture. top: what full white stands for, per group."""
    from PIL import Image
    n = A.shape[2]; A = np.sqrt(np.clip(A / np.asarray(top, np.float32), 0, 1)); A = (A * 255).round().astype(np.uint8)[::-1]
    if n < 3: A = np.concatenate([A, np.zeros((*A.shape[:2], 3 - n), np.uint8)], 2)
    Image.fromarray(A[..., :3]).save(path, lossless=True, method=6); print(os.path.basename(path), A.shape[1], os.path.getsize(path) // 1024, "KB")
