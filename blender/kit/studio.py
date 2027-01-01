"""Blender-side assembly: parts -> objects with exact normals, materials, studio renders, glTF export."""
import math
import os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .core import MATS, MI, corner_normals, materials

# name: (rgb, metallic, roughness, coat, extra)
LOOK = {
    "Paint": ((.6, .02, .02), .0, .35, 1, {}), "Paint2": ((.02, .02, .025), 0, .35, 1, {}),
    "Trim": ((.018, .018, .02), 0, .55, 0, {}), "Gloss": ((.008, .008, .01), 0, .12, 1, {}),
    "Carbon": ((.025, .026, .03), .2, .3, 1, {}), "Chrome": ((.85, .85, .87), 1, .06, 0, {}),
    "Metal": ((.32, .33, .35), 1, .35, 0, {}), "Glass": ((.05, .07, .07), 0, .02, 0, {"alpha": .38}),
    "Lens": ((.9, .95, 1), 0, .02, 0, {"alpha": .14}), "RedLens": ((.45, .0, .0), 0, .08, 1, {"alpha": .8}),
    "Rubber": ((.012, .012, .013), 0, .8, 0, {}), "Rim": ((.62, .63, .65), 1, .25, 0, {}),
    "Rim2": ((.05, .05, .055), .8, .4, 0, {}), "Disc": ((.35, .34, .33), 1, .3, 0, {}),
    "Caliper": ((.7, .05, .02), 0, .3, 1, {}), "Head": ((1, .97, .9), 0, .2, 0, {"emit": 3}),
    "Tail": ((1, .02, .01), 0, .2, 0, {"emit": 2.2}), "Amber": ((1, .33, .02), 0, .25, 0, {"emit": .5}),
    "Drl": ((.85, .93, 1), 0, .2, 0, {"emit": 4}), "Interior": ((.022, .021, .022), 0, .75, 0, {}),
    "Seat": ((.10, .06, .035), 0, .6, 0, {}), "Gap": ((.002, .002, .002), 0, .9, 0, {}),
    "Liner": ((.008, .008, .008), 0, .95, 0, {}), "Plate": ((.9, .9, .88), 0, .4, 0, {}),
    "Accent": ((.8, .25, .02), 0, .35, 1, {}), "Wood": ((.16, .055, .02), 0, .3, 1, {}),
    "Cone": ((.62, .33, .11), 0, .6, 0, {}), "Cream": ((.93, .87, .74), 0, .35, .5, {}),
    "White": ((.88, .88, .86), 0, .3, 1, {}), "Glow": ((.35, .55, 1), 0, .3, 0, {"emit": 3}),
    "Skin": ((1, 0, 1), 0, .5, 0, {}), "Cut": ((0, 1, 1), 0, .5, 0, {}),
    "Suit": ((.12, .13, .16), 0, .8, 0, {}), "Helmet": ((.85, .85, .83), 0, .15, 1, {}),
    "Curtain": ((.16, .02, .05), 0, .85, 0, {}), "Brass": ((.75, .52, .2), 1, .2, 0, {}),
    "Reverse": ((.8, .8, .8), 0, .2, 0, {}), "Mesh": ((.012, .012, .013), .3, .5, 0, {}),
}


def setup_materials(over=None):
    look = dict(LOOK)
    for k, v in (over or {}).items():
        base = look[k]
        look[k] = (v, *base[1:]) if len(v) == 3 and np.isscalar(v[0]) else v
    for m, name in zip(materials(), MATS):
        rgb, met, rough, coat, ex = look[name]
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Metallic"].default_value = met
        b.inputs["Roughness"].default_value = rough
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = .03
        b.inputs["Alpha"].default_value = ex.get("alpha", 1)
        if ex.get("emit"):
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = ex["emit"]


def build_object(name, parts, uvfn=None, ao=None):
    """parts -> one Blender object. ao: array per corner or None."""
    parts = [p for p in parts if len(p.T)]
    V = np.vstack([p.V for p in parts]); o = np.cumsum([0] + [len(p.V) for p in parts[:-1]])
    T = np.vstack([p.T + k for p, k in zip(parts, o)]); M = np.concatenate([p.M for p in parts])
    N = np.vstack([corner_normals(p) for p in parts])
    a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    ok = a > 1e-10
    T, M, N = T[ok], M[ok], N[ok]
    # split verts by (position, normal, material) so export is compact and normals are exact
    n = len(T)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(n * 3); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
    me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32))
    used = np.unique(M)
    mats = materials(); remap = np.zeros(len(MATS), int)
    for k, u in enumerate(used):
        me.materials.append(mats[u]); remap[u] = k
    me.polygons.foreach_set("material_index", remap[M].astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    if uvfn:
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", uvfn(V, T, M, N).astype(np.float32).ravel())
    if ao is not None:
        at = me.color_attributes.new("AO", "BYTE_COLOR", "CORNER")
        v = ao(V, T, N)
        c = np.ones((n * 3, 4), np.float32); c[:, :3] = v.reshape(-1, 1)
        at.data.foreach_set("color", c.ravel())
    me.update(calc_edges=True)
    me.normals_split_custom_set(N.reshape(-1, 3).astype(np.float32))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


class AO:
    """Ray-cast ambient occlusion against the whole assembled car plus the ground."""

    def __init__(self, parts, rays=28, dist=1.1, ground=True):
        parts = [p for p in parts if not p.deco]
        V = np.vstack([p.V for p in parts]); o = np.cumsum([0] + [len(p.V) for p in parts[:-1]])
        glass = [MI["Glass"], MI["Lens"], MI["RedLens"]]
        T = np.vstack([(p.T + k)[~np.isin(p.M, glass)] for p, k in zip(parts, o)])
        self.b = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(t) for t in T.tolist()])
        i = np.arange(rays) + .5
        ph = np.arccos(np.sqrt(1 - i / rays)); th = np.pi * (1 + 5 ** .5) * i
        self.d = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]
        self.dist, self.ground = dist, ground

    def __call__(self, V, T, N):
        P = V[T].reshape(-1, 3); n = N.reshape(-1, 3)
        key = np.c_[np.round(P * 500), np.round(n * 6)].astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        out = np.ones(len(first)); rc = self.b.ray_cast
        for k, i in enumerate(first):
            nn = n[i]; up = np.array([1., 0, 0]) if abs(nn[0]) < .8 else np.array([0, 1., 0])
            t = np.cross(nn, up); t /= np.linalg.norm(t); b = np.cross(nn, t)
            D = self.d[:, :1] * t + self.d[:, 1:2] * b + self.d[:, 2:] * nn
            o = P[i] + nn * .004; occ = 0.
            for d in D:
                h = rc(o, d, self.dist)
                if h[0] is not None:
                    occ += (1 - (h[3] / self.dist) ** 2 * .7) * min(1, h[3] / .03)  # trim lying on the skin must not leave dark teeth along it
                elif self.ground and d[2] < -.05:
                    g = -o[2] / d[2]
                    if g < self.dist * 1.5:
                        occ += .75 * (1 - g / (self.dist * 1.5))
            out[k] = 1 - occ / len(D)
        return out[inv.reshape(-1)] ** 1.1


# ---------------------------------------------------------------- studio
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def studio(wall=(.55, .57, .6), strength=.62, floor=(.22, .22, .225)):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*wall, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .35 * strength

    def area(loc, size, e, target=(0, 0, .5)):
        l = bpy.data.lights.new("a", "AREA"); l.energy = e * strength; l.shape = "RECTANGLE"
        l.size, l.size_y = size
        o = bpy.data.objects.new("a", l); o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    area((0, 0, 4.2), (5.5, 1.6), 420)
    area((1.5, 5, 2.6), (6, 1.2), 220)
    area((4, -5, 2.2), (5, 1.0), 260)
    area((-6, 0, 2.5), (3, 1.5), 160)
    me = bpy.data.meshes.new("floor"); me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*floor, 1); b.inputs["Roughness"].default_value = .28
    me.materials.append(m); o = bpy.data.objects.new("floor", me); sc.collection.objects.link(o)


VIEWS = {
    "k34": ((6.4, 4.5, 1.75), (.04, 0, .80), 50), "k34r": ((-6.3, 4.4, 2.05), (-.08, 0, .80), 50), "k34R": ((6.2, -4.7, 1.7), (.04, 0, .80), 50), "k34q": ((-6.2, -4.6, 1.95), (-.08, 0, .80), 50), "kside": ((0, 15, 1.2), (.01, 0, .84), 78), "ksideR": ((0, -15, 1.2), (.01, 0, .84), 78), "kfr": ((12, 0, 1.3), (0, 0, .86), 92), "kbk": ((-12, 0, 1.4), (0, 0, .86), 92), "ktop": ((.0, .01, 11), (0, 0, .9), 74),
    "knose": ((4.3, 1.7, 1.15), (1.85, .22, .74), 62), "klamp": ((3.5, 1.9, 1.15), (1.88, .74, .88), 92), "ktail": ((-4.3, 1.7, 1.45), (-1.9, .25, .86), 62), "kname": ((-4.4, -.3, 1.25), (-2.1, 0, .92), 74), "karch": ((2.9, 3.6, .8), (1.15, .88, .58), 52), "kdoor": ((-.4, 5.0, 1.45), (-.35, .8, 1.00), 50), "krail": ((1.8, 2.9, 2.55), (-.35, .2, 1.50), 46), "kspoil": ((-4.2, 1.2, 2.25), (-1.75, 0, 1.45), 54), "kcab": ((1.9, -2.2, 2.0), (-.05, -.1, 1.15), 46), "kscreen": ((-.35, .02, 1.50), (.75, -.12, 1.12), 26), "kscreen2": ((2.9, .9, 2.15), (.75, 0, 1.25), 50), "kmir": ((2.3, 2.6, 1.55), (.70, .92, 1.16), 95), "kcowl": ((2.0, 1.7, 1.75), (.95, .62, 1.13), 75), "ksill": ((1.5, 3.4, .55), (.9, .85, .45), 60), "klow": ((4.6, 2.9, .35), (.3, .1, .60), 42),
    "v34": ((6.4, 4.5, 1.60), (.06, 0, .66), 50), "v34r": ((-6.3, 4.4, 1.90), (-.08, 0, .66), 50), "v34R": ((6.2, -4.7, 1.55), (.06, 0, .66), 50), "v34q": ((-6.2, -4.6, 1.80), (-.08, 0, .66), 50), "vside": ((0, 15, 1.0), (.01, 0, .70), 76), "vsideR": ((0, -15, 1.0), (.01, 0, .70), 76), "vfr": ((12, 0, 1.1), (0, 0, .70), 92), "vbk": ((-12, 0, 1.2), (0, 0, .70), 92), "vtop": ((.0, .01, 11), (0, 0, .7), 72),
    "vnose": ((4.5, 1.6, 1.05), (2.05, .20, .55), 62), "vlamp": ((3.7, 1.7, .95), (2.05, .70, .66), 105), "vtail": ((-4.5, 1.6, 1.30), (-2.1, .22, .78), 62), "vname": ((-4.4, .5, 1.25), (-2.3, .1, .90), 80), "varch": ((-3.0, 3.6, .55), (-1.33, .85, .45), 62), "vdoor": ((-.4, 5.0, 1.30), (-.20, .8, .95), 50), "vshelf": ((-3.3, .55, 1.62), (-1.52, .0, 1.06), 92), "vshelf2": ((-2.9, -.35, 1.28), (-1.52, .0, 1.06), 130), "vcab": ((1.9, -2.2, 1.95), (.05, -.1, 1.02), 46), "vcab2": ((-.35, 3.6, 1.75), (-.30, 0, 1.00), 46), "vmir": ((2.4, 2.6, 1.35), (.74, .92, 1.00), 95), "vlow": ((4.6, 2.9, .30), (.4, .1, .50), 42), "vcowl": ((2.3, 1.7, 1.65), (1.05, .55, 1.00), 75),
    "n34": ((5.1, 3.5, 1.75), (0, 0, .52), 45), "n34r": ((-5.0, 3.5, 1.9), (0, 0, .52), 45), "n34R": ((4.9, -3.7, 1.8), (0, 0, .52), 45), "nrR": ((-4.7, -3.8, 2.0), (0, 0, .52), 45), "nside": ((0, 12, 1.0), (0, 0, .58), 82), "nsideR": ((0, -12, 1.0), (0, 0, .58), 82), "nfront": ((10, 0, 1.0), (0, 0, .58), 90), "nback": ((-10, 0, 1.1), (0, 0, .58), 90), "ntop": ((.03, 0, 10), (.03, 0, .5), 80),
    "nnose": ((3.6, 1.35, 1.05), (1.20, .12, .48), 50), "ntail": ((-3.5, 1.5, 1.2), (-1.15, .06, .55), 50), "npit": ((-1.55, .95, 1.75), (-.10, -.02, .58), 34), "ndash": ((-.62, -.02, 1.02), (.32, .02, .66), 24), "nflank": ((.95, 3.2, .85), (.55, .5, .50), 52), "nrail": ((-2.2, -1.5, 1.45), (-.72, -.14, 1.02), 60),
    "b34": ((6.6, 4.6, 2.3), (-.05, 0, 1.02), 44), "b34r": ((-6.6, 4.5, 2.5), (-.10, 0, 1.02), 44), "b34R": ((6.4, -4.9, 2.2), (-.05, 0, 1.02), 44), "brR": ((-6.2, -5.0, 2.6), (-.10, 0, 1.02), 44), "bside": ((-.05, 15, 1.4), (-.05, 0, 1.08), 78), "bsideR": ((-.05, -15, 1.4), (-.05, 0, 1.08), 78), "bfront": ((12, 0, 1.4), (0, 0, 1.08), 82), "bback": ((-12, 0, 1.5), (0, 0, 1.08), 82), "btop": ((-.06, 0, 12), (-.05, 0, .8), 72),
    "bnose": ((4.6, 1.5, 1.35), (1.75, .10, .84), 52), "bspk": ((2.6, 1.9, 2.55), (.20, .20, 1.98), 56), "bmugs": ((-1.7, -3.4, 1.75), (-1.0, -.6, 1.55), 56), "bboard": ((-1.0, .15, 1.75), (.5, 0, 1.15), 28), "btail": ((-4.6, 1.5, 1.45), (-1.85, .02, .98), 52), "bflank": ((.9, 4.2, 1.15), (.65, .85, .90), 52), "bunder": ((4.2, 2.6, .35), (.4, 0, .60), 32),
    "tf": ((7.0, 5.0, 2.1), (.05, 0, .88), 44), "tr": ((-7.0, 4.8, 2.7), (-.12, 0, .88), 44), "ts": ((0, 15, 1.5), (-.06, 0, .90), 66), "tfr": ((12, 0, 1.4), (0, 0, .92), 72), "tbk": ((-12, 0, 1.7), (0, 0, .92), 72), "ttop": ((-.01, 0, 12), (-.1, 0, .8), 62),
    "tnose": ((4.9, 1.9, 1.45), (2.0, .15, .80), 48), "tbed": ((-4.7, 1.7, 2.7), (-1.55, 0, 1.0), 46), "tgate": ((-4.6, .9, 1.55), (-2.3, .1, .95), 46), "tdent": ((-3.6, 3.0, 1.45), (-2.05, .95, .92), 70), "tcab": ((2.6, 3.4, 2.1), (.35, .2, 1.30), 46), "trear": ((-3.4, -2.2, 2.2), (-.45, 0, 1.40), 48),
    "p34": ((7.6, 5.2, 2.5), (.10, 0, 1.36), 42), "p34r": ((-7.6, 5.0, 2.7), (-.05, 0, 1.36), 42), "pside": ((0, 15, 1.7), (.05, 0, 1.48), 58), "pfront": ((13, 0, 1.6), (0, 0, 1.50), 64), "pback": ((-13, 0, 1.7), (0, 0, 1.50), 64),
    "pref1": ((8.0, 6.6, 3.2), (.05, 0, 1.36), 46), "pref2": ((5.4, -10.6, 2.9), (.05, 0, 1.45), 56), "pnose": ((5.6, 2.3, 1.7), (2.0, .1, 1.18), 48), "pgun": ((2.6, 2.6, 3.7), (.05, 0, 2.62), 48), "pgunR": ((1.6, -3.2, 3.3), (.10, 0, 2.70), 50),
    "pbrow": ((2.9, .9, 2.9), (.80, 0, 2.18), 50), "pear": ((2.6, 2.7, 2.35), (.85, .8, 2.0), 60), "pstep": ((-4.6, 1.8, 1.3), (-2.5, .2, 1.05), 50), "parch": ((3.0, 5.4, 1.9), (1.4, .9, 1.05), 52),
    "pdoor": ((.6, 5.2, 2.0), (.05, .9, 1.50), 46), "pbed": ((-5.2, 2.6, 3.4), (-1.9, 0, 1.45), 46), "pwheel": ((3.9, 3.6, .9), (1.66, .9, .72), 50), "ptop": ((.0, .01, 12.5), (.05, 0, 1.4), 60), "punder": ((4.6, 2.6, .32), (.9, 0, .70), 34),
    "evalve": ((-3.6, .75, 1.35), (-2.40, .12, .88), 85), "ekr": ((-3.6, .95, 1.0), (-2.40, .50, .775), 120), "enose": ((3.7, .7, .85), (2.35, .10, .56), 80), "ewheel": ((2.3, 3.0, .75), (1.50, .9, .36), 62),
    "dtag": ((-.5, 3.4, .75), (-.138, .85, .56), 150), "dcheek": ((3.2, 2.6, 1.7), (1.05, .62, .98), 75), "dear": ((1.6, 3.4, 1.7), (-.05, .7, 1.12), 65), "dside": ((0, 15, 1.2), (0, 0, .95), 72), "dfront": ((12, 0, 1.3), (0, 0, .95), 85), "drear": ((-12, 0, 1.4), (0, 0, 1.05), 80), "dface": ((5.2, .95, 1.15), (1.9, .05, .85), 58), "dboot": ((-5.6, 1.1, 2.0), (-2.35, 0, 1.05), 50), "dpaw": ((-4.9, 1.5, .75), (-2.9, .6, .42), 75), "dcol": ((.5, 4.2, 1.0), (.05, .8, .85), 55), "dfoot": ((4.6, 2.4, .7), (2.45, .5, .45), 62), "dtyre": ((2.5, 3.6, .55), (1.92, .9, .38), 80), "dtop": ((0, -.01, 12), (0, 0, .8), 62), "dchase": ((-6.4, 0, 2.2), (0, 0, 1.1), 30),
    "hf": ((8.6, 5.6, 2.3), (0, 0, 1.25), 42), "hr": ((-8.4, 5.4, 2.5), (0, 0, 1.25), 42), "hs": ((0, 15, 1.6), (.1, 0, 1.42), 62), "hsr": ((0, -15, 1.6), (.1, 0, 1.42), 62), "hfr": ((12, 0, 1.6), (0, 0, 1.42), 62), "hbk": ((-12, 0, 1.6), (0, 0, 1.42), 62),
    "hporch": ((5.0, 1.9, 1.7), (1.4, 0, 1.15), 46), "hback": ((-5.0, 1.6, 1.5), (-2.0, 0, 1.05), 44), "hroof": ((3.2, -5.2, 4.3), (-.4, 0, 1.7), 48), "hen": ((3.9, -2.3, 1.5), (2.0, 0, .8), 50), "hwin": ((-.7, 4.6, 1.5), (-.7, .8, 1.35), 50),
    "nnose": ((4.0, 1.5, 1.0), (1.6, .05, .52), 50), "nvent": ((1.9, 3.0, .95), (.75, .7, .62), 60), "nshelf": ((-3.3, .9, 1.9), (-1.1, 0, .85), 55), "ncowl": ((2.0, 2.0, 1.9), (.3, 0, .95), 50),
    "ybed": ((-3.0, 1.9, 2.3), (-.65, 0, .85), 48), "ynose": ((3.9, 1.7, 1.35), (1.0, 0, .85), 42), "yback": ((-4.4, -1.5, 1.35), (-1.2, 0, .85), 45), "yside": ((-.2, 4.6, .9), (-.25, 0, .8), 40),
    "fanC": ((-3.6, .9, 1.05), (-2.0, .12, .68), 60), "canC": ((2.7, 2.1, 1.75), (.55, .25, .85), 50), "deckC": ((-3.1, 1.9, 2.1), (-1.35, .2, .8), 48), "noseC": ((4.1, 1.6, 1.15), (1.75, .15, .55), 48), "tailC": ((-4.6, 1.9, 1.75), (-1.75, .05, .75), 48), "flankC": ((.2, 4.4, 1.35), (-.15, .3, .70), 46),
    "sideR": ((0, -11, .75), (0, 0, .62), 62), "down": ((-.9, .9, 3.4), (-.30, 0, .7), 45), "sternR": ((-3.7, -1.5, 1.75), (-1.35, 0, .92), 45), "within": ((-1.9, 1.0, 1.55), (.2, .1, .80), 34),
    "f34": ((5.6, 4.3, 1.55), (0.1, 0, .48), 42), "r34": ((-5.6, 4.3, 1.9), (-.1, 0, .5), 42),
    "side": ((0, 11, .75), (0, 0, .62), 62), "front": ((9, 0, 1.0), (0, 0, .6), 70),
    "rear": ((-9, 0, 1.1), (0, 0, .6), 70), "f34L": ((7.4, 5.6, 2.2), (0, 0, .85), 42), "r34L": ((-8.2, 4.6, 2.2), (-.3, 0, .85), 42),
    "r34R": ((-6.6, -6.6, 2.2), (-.2, 0, 1.0), 42), "f34R": ((6.6, -6.2, 1.9), (0, 0, 1.1), 42), "sideL": ((0, 15, 1.0), (-.2, 0, .95), 62), "hatch": ((-1.6, -4.2, 1.9), (-.7, -.6, 1.4), 40), "top": ((-.01, 0, 11), (0, 0, 0), 60),
    "low": ((4.2, 2.3, .5), (.6, 0, .5), 35), "hi": ((4.4, 3.6, 3.4), (0, 0, .4), 40),
    "wheel": ((2.4, 2.6, .55), (1.2, .7, .4), 50), "nose": ((4.2, 1.2, .9), (1.7, 0, .55), 45),
    "back": ((-5.0, 1.3, 1.7), (-2.0, 0, 1.15), 50), "noseL": ((4.6, 2.2, 1.5), (1.5, .1, .8), 45), "wheelR": ((-2.6, 3.4, .7), (-1.2, .8, .45), 60),
    "rearseat": ((-1.5, 3.4, 1.7), (-.8, 0, 1.0), 62), "roof": ((2.2, 2.6, 3.0), (-.3, 0, 1.2), 48), "tailhi": ((-3.6, 1.5, 2.0), (-1.2, 0, 1.0), 45),
    "tail": ((-4.4, 1.6, 1.1), (-1.8, 0, .6), 45), "cabin": ((1.9, 2.4, 1.75), (0, 0, .85), 40), "move": ((1.75, .75, 1.95), (1.22, 0, .78), 42), "keyv": ((-4.6, 1.5, 1.35), (-2.35, 0, .70), 52), "script": ((2.6, 2.6, 1.3), (.9, .5, .80), 70), "clock": ((3.0, 2.6, .55), (1.5, .7, .42), 62), "dog": ((-3.5, 1.5, 1.45), (-1.75, .15, 1.0), 70), "grille": ((4.6, .5, .95), (2.3, .1, .62), 62), "lamp": ((3.6, 1.5, 1.0), (1.6, .35, .58), 60), "tub": ((-1.9, 1.7, 1.9), (-.05, 0, .65), 40), "badge": ((-3.4, .7, 1.1), (-1.8, 0, .6), 62),
}


def render(path, view, res=(960, 540), samples=40, scale=1.0, dz=0.0):
    sc = bpy.context.scene
    loc, tgt, lens = VIEWS[view] if isinstance(view, str) else view
    tgt = Vector(tgt) + Vector((0, 0, dz)); loc = tgt + (Vector(loc) + Vector((0, 0, dz)) - tgt) * scale
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c)
    o.location = loc; o.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o); sc.camera = o
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o)


def sheet(outdir, name, views, cols=2, **kw):
    from PIL import Image
    ims = []
    for v in views:
        p = os.path.join(outdir, f"_{name}_{v}.png"); render(p, v, **kw); ims.append(Image.open(p).convert("RGB"))
    w, h = ims[0].size; rows = math.ceil(len(ims) / cols)
    s = Image.new("RGB", (w * cols, h * rows))
    for i, im in enumerate(ims):
        s.paste(im, ((i % cols) * w, (i // cols) * h))
    out = os.path.join(outdir, f"{name}.jpg"); s.save(out, quality=90)
    return out
