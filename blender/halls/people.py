"""The visitors. Six of them, dressed, in the rest pose; the game makes them walk (src/render/crowd.js).

python blender/halls/people.py   writes blender/_export/people.glb
Every garment is its own closed skin, so the edges between them stay sharp. Corner colours: alpha .5 is cloth that may be dyed another colour in the game.
First map: how much a corner follows a leg (0 left, 1 right, .5 neither) and how much of the bend of the knee. Second map: the same for arm and elbow.
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit.core import *
from kit.blob import soft, carve, egg, limb, nets, gaussian_filter
from halls import shell
from halls.furniture import shade

SKIN = [(.62, .38, .27), (.30, .165, .10), (.50, .30, .20), (.68, .44, .33), (.17, .090, .058), (.56, .35, .23)]
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def skin_of(f, lo, hi, h, keep):
    """Mirror-symmetrical about y = 0 unless f says otherwise."""
    lo, hi = np.array(lo, float), np.array(hi, float); X, Y, Z = np.meshgrid(*[np.arange(lo[i], hi[i] + h, h) for i in range(3)], indexing="ij"); F = gaussian_filter(f(X, Y, Z), .7); V, Q = nets(F, lo, h); T = np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    me = to_mesh(Part(V, T, "Skin")); ob = bpy.data.objects.new("b", me); bpy.context.scene.collection.objects.link(ob); md = ob.modifiers.new("d", "DECIMATE"); md.ratio = keep; ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh(); V, T, _ = from_mesh(m2); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    a, b, c = (V[T[:, i]] for i in range(3)); return Part(V, T[:, ::-1] if np.sum(np.cross(a, b) * c) < 0 else T, "Skin", ang=75)


class Person:
    """k: height against 1.76 m. Everything is given for that height."""
    def __init__(self, skin, k=1.0): self.g, self.skin, self.k = [], skin, k
    def wear(self, f, lo, hi, c, dye=False, h=.013, keep=.16, leg=0, arm=0): self.g.append((skin_of(f, lo, hi, h, keep * .62), c, dye, leg, arm)); return self

    def head(self, hair, style="short", hat=None):
        f = lambda X, Y, Z: soft(egg(X, Y, Z, (.012, 0, 1.655), (.092, .074, .112)), egg(X, Y, Z, (.045, 0, 1.600), (.052, .050, .052)), egg(X, Y, Z, (.103, 0, 1.640), (.016, .011, .020)), egg(X, np.abs(Y), Z, (.0, .078, 1.645), (.018, .010, .028)), limb(X, Y, Z, [(-.018, 0, 1.40), (.0, 0, 1.56)], [.056, .050]), k=.022); self.wear(f, (-.14, -.12, 1.36), (.14, .12, 1.80), self.skin, h=.010, keep=.20)
        def g(X, Y, Z):
            b = egg(X, Y, Z, (-.004, 0, 1.672), (.104, .088, .110)); face = egg(X, Y, Z, (.115, 0, 1.612), (.085, .070, .100))
            if style == "bob": b = soft(b, egg(X, Y, Z, (-.030, 0, 1.590), (.075, .088, .085)), k=.05)
            if style == "bun": b = soft(b, egg(X, Y, Z, (-.112, 0, 1.735), (.046, .046, .044)), k=.012)
            if style == "tail": b = soft(b, limb(X, Y, Z, [(-.09, 0, 1.70), (-.145, 0, 1.68), (-.150, 0, 1.58), (-.130, 0, 1.47)], [.030, .030, .028, .010]), k=.02)
            if style == "long": b = soft(b, egg(X, Y, Z, (-.050, 0, 1.55), (.060, .090, .150)), k=.05)
            return np.maximum(np.maximum(b, -face), (1.575 if style in ("short", "bun", "tail") else 1.40) - Z + (0 if style != "short" else -.02) + np.maximum(X, 0) * .55)
        self.wear(g, (-.20, -.13, 1.36), (.14, .13, 1.82), hair, h=.010, keep=.20)
        if hat: self.wear(lambda X, Y, Z: soft(np.maximum(egg(X, Y, Z, (-.002, 0, 1.70), (.110, .094, .115)), 1.70 - Z), np.maximum(egg(X, Y, Z, (.0, 0, 1.70), (.165, .150, .30)), np.abs(Z - 1.700) - .006), k=.012), (-.20, -.18, 1.66), (.20, .18, 1.84), hat, h=.010, keep=.18)
        return self

    def legs(self, c, shoe, wide=1.0, bare=False):
        f = lambda X, Y, Z: soft(egg(X, Y, Z, (-.005, 0, .985), (.118, .160, .115)), limb(X, np.abs(Y), Z, [(.0, .080, .92), (.012, .086, .70), (.008, .088, .50), (-.010, .090, .30), (-.012, .090, .095)], [.090, .076 * wide, .056 * wide, .051 * wide, .044 * wide]), k=.05); self.wear(f, (-.18, -.22, .06), (.18, .22, 1.12), self.skin if bare else c, h=.013, keep=.15, leg=1)
        b = lambda X, Y, Z: np.maximum(soft(egg(X, np.abs(Y), Z, (.050, .092, .038), (.130, .046, .046)), egg(X, np.abs(Y), Z, (-.030, .090, .070), (.055, .042, .060)), k=.03), .002 - Z); return self.wear(b, (-.12, -.16, -.02), (.21, .16, .15), shoe, h=.010, keep=.16, leg=1)

    ARM = [(-.010, .172, 1.425), (-.018, .222, 1.30), (-.022, .238, 1.13), (.004, .240, 1.00), (.026, .236, .885)]
    def top(self, c, r=1.0, hem=.93, dye=True, sleeve=1.0, belly=0, neck=True, arm=ARM):
        """r: how much room there is in it."""
        n = len(arm) if sleeve == 1 else 3
        def f(X, Y, Z):
            b = soft(egg(X, Y, Z, (.0, 0, 1.265), (.112 * r, .172 * r, .235)), egg(X, Y, Z, (.012 + belly * .5, 0, 1.06), (.108 * r + belly, .150 * r + belly * .5, .160)), limb(X, Y, Z, [(-.012, -.150, 1.430), (-.012, 0, 1.452), (-.012, .150, 1.430)], [.056 * r, .066 * r, .056 * r]), k=.07)
            b = np.maximum(b, hem - Z); b = soft(b, limb(X, np.abs(Y), Z, arm[:n], [.060 * r, .053 * r, .046 * r, .042 * r, .036 * r][:n]), k=.045); return np.maximum(b, -limb(X, Y, Z, [(-.012, 0, 1.48), (.004, 0, 1.62)], [.058, .075])) if neck else b
        self.wear(f, (-.24, -.32, .76), (.28, .32, 1.56), c, dye, h=.013, keep=.16, arm=1)
        w, e = np.array(arm[-1]), np.array(arm[-2]); d = (w - e) / np.linalg.norm(w - e); H = w + d * .055; T = w + d * .025 + np.array([.022, -.012, 0])
        fh = lambda X, Y, Z: soft(egg(X, np.abs(Y), Z, H, (.030, .020, .058)), limb(X, np.abs(Y), Z, [w - d * .03, w + d * .02], [.026, .024]), limb(X, np.abs(Y), Z, [T, T + d * .045 + np.array([.012, -.004, 0])], [.012, .009]), k=.018); self.wear(fh, (w[0] - .13, -.34, w[2] - .15), (w[0] + .13, .34, w[2] + .10), self.skin, h=.009, keep=.16, arm=1); return self

    def coat(self, c, hem=.52, flare=1.0, dye=True, waist=1.0):
        """From the waist down; goes with a top of the same colour."""
        def f(X, Y, Z): t = np.clip((1.10 - Z) / (1.10 - hem), 0, 1.4); a, b = .112 * waist + .062 * flare * t, .158 * waist + .070 * flare * t; q = np.sqrt((X / a) ** 2 + (Y / b) ** 2); return np.maximum(np.maximum((q - 1) * np.minimum(a, b), hem - Z), Z - 1.14)
        return self.wear(f, (-.30, -.34, hem - .04), (.30, .34, 1.18), c, dye, h=.014, keep=.13, leg=.8)

    def bag(self, c):
        f = lambda X, Y, Z: np.maximum(np.maximum(np.abs(X + .02) - .125, np.abs(Y - .235) - .038), np.abs(Z - .87) - .10) ; self.wear(f, (-.20, .16, .72), (.16, .31, 1.02), c, h=.011, keep=.08)
        g = lambda X, Y, Z: limb(X, Y, Z, [(.09, .225, .96), (.115, .14, 1.12), (.105, -.02, 1.33), (.03, -.125, 1.475), (-.08, -.09, 1.42), (-.125, .06, 1.20), (-.11, .225, .96)], [.011] * 7, squash=(1, 1, 1)); return self.wear(g, (-.18, -.20, .90), (.18, .28, 1.52), c, h=.009, keep=.14)

    def done(self):
        V, N, C, U, W = [], [], [], [], []
        for p, c, dye, leg, arm in self.g:
            n = corner_normals(p).reshape(-1, 3); v = p.V[p.T].reshape(-1, 3); y, z = v[:, 1], v[:, 2]; s = np.sign(y)
            wl = s * st(.99, .80, z) * leg if leg == 1 else np.clip(y / .16, -1, 1) * st(1.05, .55, z) * leg if leg else y * 0; kn = st(.56, .44, z) * (leg == 1)
            wa = s * st(.150, .215, np.abs(y) + np.maximum(0, 1.36 - z) * .10) * st(1.50, 1.42, z) if arm else y * 0; el = st(1.18, 1.08, z) * np.abs(wa)
            V.append(v); N.append(np.nan_to_num(n)); C.append(np.c_[np.tile(c, (len(v), 1)), np.full(len(v), .5 if dye else 1.0)]); U.append(np.c_[wl * .5 + .5, 1 - kn]); W.append(np.c_[wa * .5 + .5, 1 - el])  # the export turns the second one over
        return [np.vstack(q) for q in (V, N, C, U, W)]


NAVY, CHAR, STONE, TAN, DENIM, WHITE, RUST, SAGE = (.030, .042, .085), (.045, .045, .050), (.42, .38, .31), (.40, .255, .13), (.060, .095, .175), (.72, .70, .66), (.42, .12, .045), (.20, .25, .17)
def cast():
    A = Person.ARM; back = [(-.020, .172, 1.425), (-.050, .222, 1.29), (-.105, .215, 1.13), (-.150, .130, 1.01), (-.155, .045, .945)]; pocket = [(-.010, .172, 1.425), (-.040, .228, 1.30), (-.055, .245, 1.14), (.000, .225, 1.02), (.050, .180, .945)]
    return dict(
        coat=lambda: Person(SKIN[0]).legs(CHAR, (.02, .016, .014)).top(WHITE, 1.13).coat(WHITE, .50, 1.12, waist=1.2).head((.055, .035, .022), "short"),
        dress=lambda: Person(SKIN[1], .95).legs(CHAR, (.10, .02, .025), .78, bare=True).top(WHITE, .94, sleeve=1).coat(WHITE, .58, 1.35, waist=.98).head((.014, .011, .010), "bob"),
        jumper=lambda: Person(SKIN[3], 1.02).legs(DENIM, (.50, .48, .44)).top(WHITE, 1.05, arm=pocket).head((.30, .16, .06), "short"),
        child=lambda: Person(SKIN[2], .70).legs(NAVY, (.45, .04, .04), 1.1).top(WHITE, 1.08).head((.035, .022, .015), "tail"),
        elder=lambda: Person(SKIN[5], .97).legs(STONE, (.09, .045, .02), 1.08).top(WHITE, 1.10, belly=.030, arm=back).head((.60, .58, .55), "short", hat=TAN),
        bag=lambda: Person(SKIN[4], .98).legs(CHAR, (.03, .03, .03), .92).top(WHITE, 1.0).bag(TAN).head((.012, .010, .010), "bun"))


if __name__ == "__main__":
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, f in cast().items():
        p = f(); V, N, C, U, W = p.done(); T = np.arange(len(V)).reshape(-1, 3); A = shade(V, N, BVHTree.FromPolygons([Vector(v) for v in V], T.tolist()), 24, .8); C[:, :3] *= (.35 + .65 * np.clip(A * 1.15, 0, 1))[:, None]
        g = lambda q: np.c_[q[:, 1], q[:, 2], q[:, 0]]; ob = shell.to_object(name, g(V) * p.k, T, U, np.zeros(len(T), int), ["Cloth"], g(N), C); l = ob.data.uv_layers.new(name="Arm"); l.data.foreach_set("uv", W.astype(np.float32).ravel()); ob["k"] = p.k; print(f"{name}: {len(T)}", end="  ")
    print(); bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "blender", "_export", "people.glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
