"""Car assembly: nodes, LODs, UVs, AO, export and review renders.

Usage: python blender/build.py <car> [--review] [--views a,b] [--fast]
Each car module defines META (dict) and build(hero: bool) -> Car.
"""
import json
import os
import sys
import numpy as np
import bpy
from .core import *
from . import studio as st

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAR_UV = 2.6  # metres half extent covered by the livery atlas on each axis (length 5.2 -> scaled per car)


class Car:
    def __init__(self, meta, hero=True):
        self.meta, self.hero = meta, hero
        CFG["low"] = not hero
        self.nodes = {}     # name -> dict(parts, pivot)
        self.look = {}

    def add(self, *parts, node="body", pivot=None):
        n = self.nodes.setdefault(node, dict(parts=[], pivot=(0, 0, 0)))
        if pivot is not None:
            n["pivot"] = pivot
        n["parts"] += [p for p in parts if p is not None and len(p.T)]
        return self

    def add2(self, *parts, node="body"):
        for p in parts:
            self.add(p, p.flipy(), node=node)
        return self

    # wheels: node wheel_F / wheel_R are at the origin, outer face +y. Game instances them.
    def wheels(self, kwF, kwR=None):
        from . import parts as pt
        for tag, kw, fr in (("F", kwF, True), ("R", kwR or kwF, False)):
            w, c = pt.wheel(hero=self.hero, front=fr, **kw)
            self.add(w, node="wheel_" + tag); self.add(c, node="caliper_" + tag)

    def uv(self, V, T, M, N):
        """Livery atlas. Left side: u 0..1, v .75..1 | right side v .5.. .75 | top v .25...5 (y scaled) | front/rear v 0..25."""
        L = self.meta["len"] / 2 + .05; H = self.meta["h"] + .02; W = self.meta["w"] / 2 + .05
        mid = self.meta.get("mid", 0.0)
        P = V[T]; fn = N.mean(1); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        ax = np.argmax(np.abs(fn) * np.array([.8, 1.0, 1.05]), axis=1)
        x = (P[..., 0] - mid) / (2 * L) + .5; y = P[..., 1] / (2 * W) + .5; z = P[..., 2] / H
        uv = np.zeros(P.shape[:2] + (2,))
        s = fn[:, 1] > 0
        a = (ax == 1) & s; uv[a, :, 0] = 1 - x[a]; uv[a, :, 1] = .75 + .25 * z[a]
        a = (ax == 1) & ~s; uv[a, :, 0] = x[a]; uv[a, :, 1] = .5 + .25 * z[a]
        a = ax == 2; uv[a, :, 0] = x[a]; uv[a, :, 1] = .25 + .25 * y[a]
        a = ax == 0; f = fn[:, 0] > 0
        g = a & f; uv[g, :, 0] = .5 * y[g]; uv[g, :, 1] = .25 * z[g]
        g = a & ~f; uv[g, :, 0] = 1 - .5 * y[g]; uv[g, :, 1] = .25 * z[g]
        uv = np.clip(uv, 0, 1)
        uv[~np.isin(M, [MI["Paint"], MI["Paint2"], MI["Plate"]])] = 0
        k = M == MI["Plate"]
        if k.any():
            q = P[k]; y0, y1, z0, z1 = q[..., 1].min(), q[..., 1].max(), q[..., 2].min(), q[..., 2].max()
            uv[k, :, 0] = 1 - (q[..., 1] - y0) / (y1 - y0); uv[k, :, 1] = (q[..., 2] - z0) / (z1 - z0)
        return uv.reshape(-1, 2)

    def assembled(self):
        """All parts in place (for AO and review)."""
        out = []
        for name, n in self.nodes.items():
            if name.startswith(("wheel_", "caliper_")):
                ax = [a for a in self.meta["axles"] if a["kit"] == name[-1]]
                for a in ax:
                    for p in n["parts"]:
                        q = p.move(a["x"], a["y"], a["r"]); q.ang = p.ang; out.append((name, q))
                        q = p.scale(1, -1, 1).move(a["x"], -a["y"], a["r"]); q.ang = p.ang; out.append((name, q))
            else:
                out += [(name, p) for p in n["parts"]]
        return out

    def tris(self):
        return sum(len(p.T) for _, p in self.assembled())


def review(car, outdir, name, views, **kw):
    st.setup_materials(car.look); st.studio(**kw.pop("studio", {}))
    parts = [p for _, p in car.assembled()]
    st.build_object("car", parts)
    return st.sheet(outdir, name, views, **kw)


def export(car, path, ao_rays=26):
    """One glTF: nodes body, wheel_F, ... in game axes (x left, y up, z forward)."""
    allp = [p for _, p in car.assembled()]
    ao = st.AO(allp, rays=ao_rays)
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o)
    st.setup_materials(car.look)
    obs = []
    for name, n in car.nodes.items():
        if name.startswith(("wheel_", "caliper_")):
            a = [a for a in car.meta["axles"] if a["kit"] == name[-1]][0]
            off = np.array([a["x"], a["y"], a["r"]])
        else:
            off = np.zeros(3)
        fn = lambda V, T, N, off=off: ao(V + off, T, N)
        ob = st.build_object(name, n["parts"], car.uv, fn)
        pv = np.array(n["pivot"], float)
        me = ob.data
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3) - pv
        # design (x fwd, y left, z up) -> blender front -Y: (y, -x, z)
        nn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3)
        co = np.c_[co[:, 1], -co[:, 0], co[:, 2]].astype(np.float32); nn = np.c_[nn[:, 1], -nn[:, 0], nn[:, 2]].astype(np.float32)
        me.vertices.foreach_set("co", co.ravel()); me.update(); me.normals_split_custom_set(nn)
        ob.location = (pv[1], -pv[0], pv[2])
        obs.append(ob)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT",
                              export_animations=False, export_skins=False, export_morph=False)
    return path


def interior(car, x, z, half, rhd=False, seat_mat="Seat", bucket=True, dash_x=None, dash_z=None, drv=True, two=True, w=None, dash_len=.4):
    """Seats, dash, wheel, driver. x,z = driver hip point."""
    from . import parts as pt
    h = car.hero
    s = -1 if rhd else 1
    w = w or half * .5
    car.add(pt.seat(x, s * w, z - .18, seat_mat, hero=h))
    if two:
        car.add(pt.seat(x, -s * w, z - .18, seat_mat, hero=h))
    dx = dash_x if dash_x is not None else x + .72; dz = dash_z if dash_z is not None else z + .42
    d = bevel(prism(rpoly([(dx - .10, dz - .22, .03), (dx - .12, dz - .02, .05), (dx + .02, dz + .03, .05), (dx + dash_len, dz - .02, .02), (dx + dash_len, dz - .3, .02)], 4), "y", -half, half, "Interior"), .01, 2)
    car.add(d)
    b = bevel(prism(rpoly([(dx - .10, dz + .0, .02), (dx - .09, dz + .075, .03), (dx + .08, dz + .06, .03), (dx + .1, dz, .01)], 3), "y", s * w - .17, s * w + .17, "Interior"), .008, 1)
    car.add(b, pt.steering(dx - .24, s * w, dz - .03, hero=h))
    if drv:
        car.add(pt.driver(x + .04, s * w, z, h), node="driver")
    return car


# ---------------------------------------------------------------- recurring body operations
def side(o, lo=.5, hi=1.6, m="Cut"):
    return prism(o, "y", lo, hi, m)


def arch_outline(x, z, r, hero=True, a0=-.35, flat=1.0):
    return rpoly([(x + r * np.cos(a), z + r * np.sin(a) * flat) for a in np.linspace(a0, np.pi - a0, 36 if hero else 13)], 1)


def arches(body, hero, spec, inner=.42):
    for x, z, r in spec:
        a = prism(arch_outline(x, z, r, hero), "y", inner, 1.6, "Liner"); body = cut(body, a, a.flipy())
    return body


def split(body, region, frm="Paint", to="Paint2"):
    """Repaint the part of `frm` skin inside region."""
    r = region.mat("Cut")
    a, b = cut(body, r), inter(body, r)
    a, b = a.keep(a.M != MI["Cut"]), b.keep(b.M != MI["Cut"])
    b.M[b.M == MI[frm]] = MI[to]
    return a, b


def glasshouse(c, G, wins, th=.035, mat="Paint", frame=.018, frame_mat="Trim", extra=(), inner="Interior", glass="Glass", depth=.007, wall="Trim"):
    """wins: list of (outline, axis, lo, hi, mirror)."""
    sh = cut(G.solid(0, mat), G.solid(th, inner))
    for o, ax, lo, hi, mir in wins:
        w = prism(o, ax, lo, hi, wall)
        sh = cut(sh, w, *([w.flipy()] if mir else []))
        g = G.sheet(depth, prism(o, ax, lo, hi), mat=glass)
        f = G.sheet(-.0015, prism(offset(o, frame), ax, lo, hi), minus=[prism(offset(o, -.004), ax, lo, hi)], mat=frame_mat) if frame else None
        for p in (g, f):
            if p is not None:
                c.add(p, *( [p.flipy()] if mir else []))
    for e in extra:
        sh = cut(sh, e)
    c.add(sh)
    return sh


def groove(o, w, axis, lo, hi, both_sides=True):
    g = ring_prism(o, w, axis, lo, hi, "Gap")
    return [g, g.flipy()] if both_sides else [g]


def seam(path, w, axis, lo, hi, L, depth=.016):
    """Shallow panel seam following the surface of loft L."""
    return cut(prism(stroke(path, w), axis, lo, hi, "Gap"), L.solid(depth, "Gap"))


def split_multi(body, regions, frm="Paint"):
    """regions: [(prism, material)] applied in order; pieces stay manifold until the end."""
    out = []
    for r, to in regions:
        r = r.mat("Cut"); b = inter(body, r); body = cut(body, r)
        b = b.keep(b.M != MI["Cut"]); b.M[b.M == MI[frm]] = MI[to]; out.append(b)
    out.append(body.keep(body.M != MI["Cut"]))
    return out
