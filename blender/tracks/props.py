"""Instanced scenery, modelled once. Exported to props.glb; every node is one material-grouped mesh with vertex colour."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit.core import *

rng = np.random.default_rng(7)


class Prop:
    """List of (material, Part/arrays, colour)."""

    def __init__(self):
        self.g = []

    def part(self, p, mat="Matte", c=(.5, .5, .5)):
        n = p.fnormals(); V = p.V[p.T].reshape(-1, 3)
        self.g.append((mat, V, np.arange(len(V)).reshape(-1, 3), np.tile(c, (len(V), 1)).astype(float), np.zeros((len(V), 2)))); return self

    def raw(self, mat, V, T, C, UV=None):
        self.g.append((mat, np.asarray(V, float), np.asarray(T, int), np.asarray(C, float), np.zeros((len(V), 2)) if UV is None else np.asarray(UV, float))); return self

    def box(self, x, y, z, sx, sy, sz, c, mat="Matte"):
        """z is the bottom."""
        return self.part(box(x, y, z + sz / 2, sx, sy, sz), mat, c)

    def quad(self, P, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1)), c=(1, 1, 1)):
        return self.raw(mat, P, [(0, 1, 2), (0, 2, 3)], np.tile(c, (4, 1)), uv)

    def tris(self):
        return sum(len(g[2]) for g in self.g)


def spruce(h, r, layers, spikes, seed, trunk=(.10, .065, .045), plain=False):
    q = np.random.default_rng(seed); p = Prop()
    a = np.linspace(0, 2 * np.pi, 6)[:-1]
    V = [(math.cos(t) * .16 * h / 15, math.sin(t) * .16 * h / 15, -.6) for t in a] + [(0, 0, h * .55)]
    p.raw("Bark", V, [(i, (i + 1) % 5, 5) for i in range(5)], np.tile(trunk, (6, 1)))
    lean = q.uniform(-.02, .02, 2)
    for k in range(layers):
        f = k / (layers - 1 if layers > 1 else 1)
        z0 = h * (.10 + .84 * f ** .92); R = r * (1 - f) ** .82 + .16; dz = h * (.17 - .07 * f) * (1.9 if plain else 1)
        m = spikes; ph = q.uniform(0, 6.28); an = ph + np.arange(m * 2) * np.pi / m + q.normal(0, .05, m * 2)
        rad = np.where(np.arange(m * 2) % 2 == 0, 1, .80 if plain else .56) * R * q.uniform(.82, 1.12, m * 2)
        droop = np.where(np.arange(m * 2) % 2 == 0, -.13, .10) * R * q.uniform(.6, 1.3, m * 2)
        top = np.array([[lean[0] * z0, lean[1] * z0, z0 + dz * 1.05]])
        out = np.c_[rad * np.cos(an) + lean[0] * z0, rad * np.sin(an) + lean[1] * z0, z0 + droop]
        V = np.vstack([top, out]); T = [(0, 1 + i, 1 + (i + 1) % (2 * m)) for i in range(2 * m)]
        dark, tip = np.array([.012, .035, .022]), np.array([.060, .125, .055]) * (1 + .35 * f)
        C = np.vstack([dark[None] * (.7 + f), np.where((np.arange(m * 2) % 2 == 0)[:, None], tip * q.uniform(.8, 1.2, (m * 2, 1)), dark * 1.5)])
        p.raw("Foliage", V, T, C)
    return p


def leafy(h, r, seed, col=(.10, .16, .045), n=9, sub=1):
    q = np.random.default_rng(seed); p = Prop()
    a = np.linspace(0, 2 * np.pi, 6)[:-1]
    V = [(math.cos(t) * .15, math.sin(t) * .15, -.5) for t in a] + [(0, 0, h * .8)]
    p.raw("Bark", V, [(i, (i + 1) % 5, 5) for i in range(5)], np.tile((.35, .33, .30), (6, 1)))
    import bmesh, bpy
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
        s = r * q.uniform(.30, .50) * (1.35 if n < 6 else 1); V = V * (1 + q.uniform(-.30, .30, (len(V), 1))) * s * [1, 1, .85]
        t = q.uniform(0, 6.28); f = (k + .5) / n; d = r * q.uniform(.15, .75) * math.sin(math.pi * (.12 + .80 * f)); c = np.array([d * math.cos(t), d * math.sin(t), h * (.30 + .64 * f)])
        sh = np.clip((V[:, 2] / s + 1) / 2, 0, 1)[:, None]
        p.raw("Foliage", V + c, T, np.array(col) * (.35 + .9 * sh) * q.uniform(.8, 1.2))
    return p


def rock(seed, s=(1.6, 1.2, .9), col=(.30, .29, .27)):
    import bmesh
    q = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    for _ in range(7):  # chop planes for a fractured look
        n = q.normal(size=3); n /= np.linalg.norm(n); d = q.uniform(.55, .85); e = V @ n - d; V = V - np.outer(np.maximum(e, 0), n)
    V = V * s; f = V[T].reshape(-1, 3); n = np.cross(f[1::3] - f[::3], f[2::3] - f[::3]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    c = np.array(col) * (.75 + .35 * np.clip(n[:, 2:], 0, 1)) + np.array([-.06, .01, -.08]) * np.clip(n[:, 2:] - .6, 0, 1) * 1.2
    p = Prop(); p.raw("Matte", f, np.arange(len(f)).reshape(-1, 3), np.repeat(c, 3, 0)); return p


CON, STEEL, WHITE, INK, RED, GLASS = (.52, .52, .50), (.42, .44, .46), (.86, .86, .84), (.03, .032, .036), (.62, .05, .05), (.05, .08, .10)


def grandstand(n=10, bays=6, bay=6.0):
    """Faces -y (towards the track), front edge at y=0, length along x."""
    p = Prop(); L = bays * bay; hx = L / 2
    prof = [(0, 0), (0, 1.6)]
    for i in range(n):
        prof += [(i * .85, 1.6 + i * .46), (i * .85, 1.6 + (i + 1) * .46), ((i + 1) * .85, 1.6 + (i + 1) * .46)]
    prof += [(n * .85 + .3, 1.6 + n * .46), (n * .85 + .3, 0)]
    q = prism(clean(np.array(prof)), "x", -hx, hx); p.part(q, "Matte", CON)
    for i in range(n):  # bench rows, alternating museum blue and white blocks
        for b in range(bays):
            c = (.05, .11, .30) if (b + i // 5) % 2 else (.80, .80, .78)
            p.box(-hx + bay * (b + .5), i * .85 + .58, 1.6 + (i + 1) * .46, bay * .94, .34, .16, c)
    H = 1.6 + n * .46 + 4.6; D = n * .85 + .3
    for b in range(bays + 1):
        x = -hx + b * bay
        p.box(x, D - .1, 0, .28, .28, H - .2, STEEL); p.part(tube([(x, D - .1, H - 1.9), (x, D * .5, H - .3), (x, -.6, H + .25)], .09, 5), "Matte", STEEL)
    roof = prism(np.array([(-1.6, H + .35), (-1.6, H + .55), (D + .8, H - .15), (D + .8, H - .35)]), "x", -hx - .6, hx + .6); p.part(roof, "Matte", WHITE)
    p.box(0, -1.62, H + .18, L + 1.2, .06, .52, (.05, .11, .30))
    p.box(0, -.05, 1.6, L, .06, 1.0, STEEL)
    return p


def pitbuilding(bays=9, bay=7.0):
    """Two storeys, faces -y. Garages below, long gallery window above (it is a museum circuit, after all)."""
    p = Prop(); L = bays * bay; hx = L / 2
    p.box(0, 6, 0, L, 12, 4.4, WHITE)
    for b in range(bays):
        x = -hx + bay * (b + .5)
        p.box(x, -.02, 0, bay * .80, .10, 3.6, (.07, .075, .08)); p.box(x, -.06, 3.65, bay * .80, .06, .35, [(.05, .11, .30), (.60, .05, .05), (.75, .52, .05), (.04, .22, .12)][b % 4])
        p.quad([(x - bay * .38, -.075, .05), (x + bay * .38, -.075, .05), (x + bay * .38, -.075, 3.3), (x - bay * .38, -.075, 3.3)], "Lit", c=(1, .93, .8))
    p.box(0, 5.2, 4.4, L + 3, 14.5, .4, CON)
    p.box(0, 7.0, 4.8, L - 4, 8.6, 3.5, GLASS, "Glassy")
    for b in range(bays * 2 - 1):
        p.box(-hx + 2 + (L - 4) * b / (bays * 2 - 2), 2.62, 4.8, .14, .14, 3.5, WHITE)
    p.box(0, 6.2, 8.3, L + 1, 13.5, .5, WHITE); p.box(0, -1.95, 4.8, L + 3, .08, 1.0, STEEL)
    p.box(hx - 6, 7, 8.8, 7, 7, 5.5, WHITE); p.box(hx - 6, 7, 11.2, 7.3, 7.3, 2.0, GLASS, "Glassy"); p.box(hx - 6, 7, 14.3, 8, 8, .4, WHITE)
    return p


def gantry(span=30.0, h=7.2, mode="forest"):
    """Start gantry across x."""
    p = Prop(); hx = span / 2
    for s in (-1, 1):
        p.box(s * hx, 0, 0, .8, 1.2, h + 1.6, WHITE if mode == "forest" else (.10, .10, .12))
    p.box(0, 0, h, span, 1.0, 1.9, INK)
    for s in (-1, 1):
        y = s * .52
        P = [(-hx * .86, y, h + .15), (hx * .86, y, h + .15), (hx * .86, y, h + 1.75), (-hx * .86, y, h + 1.75)]
        p.quad(P if s < 0 else [P[1], P[0], P[3], P[2]], "Banner")
    for k in range(5):
        p.box((k - 2) * .75, -.62, h - .62, .55, .16, .55, INK); 
    return p


def person(c, seed=0):
    p = Prop(); p.part(lathe([(0, .0), (.16, .05), (.20, .45), (.17, .62), (0, .66)], 5, "z"), "Crowd", c)
    p.part(sphere((0, 0, .78), .115, 6), "Crowd", (.55, .38, .28)); return p


def tyres():
    p = Prop()
    for k in range(3):
        p.part(lathe([(.18, .02), (.31, .0), (.33, .06), (.33, .20), (.31, .27), (.18, .25)], 9, "z").move(0, 0, k * .27), "Matte", (.035, .035, .037) if k != 1 else (.75, .75, .73))
    return p


def marshal():
    p = Prop(); p.box(0, 0, 0, 2.4, 1.8, 1.1, (.70, .28, .03)); p.box(0, .6, 1.1, 2.4, .1, 1.3, WHITE); p.box(0, 0, 2.4, 2.8, 2.2, .12, (.70, .28, .03))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(sx * 1.15, sy * .85, 1.1, .08, .08, 1.3, WHITE)
    return p


def tent(c):
    p = Prop(); V = [(-2, -2, 2.1), (2, -2, 2.1), (2, 2, 2.1), (-2, 2, 2.1), (0, 0, 3.3)]
    p.raw("Matte", np.array(V)[[0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4]], np.arange(12).reshape(-1, 3), np.tile(c, (12, 1)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box(sx * 1.95, sy * 1.95, 0, .07, .07, 2.1, STEEL)
    p.box(0, 0, 0, 2.6, .8, .85, WHITE); return p


def camper(c):
    p = Prop(); p.part(bevel(box(0, 0, 1.45, 5.2, 2.1, 2.0), .22, 2), "Matte", WHITE); p.box(0, 0, .55, 5.24, 2.12, .55, c)
    p.box(1.8, 0, 1.55, 1.7, 2.13, .6, GLASS); p.box(-1.0, 0, 1.6, 1.4, 2.13, .5, GLASS)
    for x in (-1.6, 1.6):
        for s in (-1, 1):
            p.part(cyl((x, s * .95, .36), .36, .24, "y", 10), "Matte", (.03, .03, .03))
    return p


def cabin():
    p = Prop(); p.box(0, 0, -.5, 7, 5.5, 3.6, (.20, .11, .06)); p.box(0, 0, -.8, 7.4, 5.9, .9, CON)
    p.part(prism(np.array([(-3.6, 2.9), (3.6, 2.9), (0, 5.8)]), "x", -4.1, 4.1), "Matte", (.11, .10, .10))
    p.quad([(-1.8, -2.77, 1.1), (-.6, -2.77, 1.1), (-.6, -2.77, 2.2), (-1.8, -2.77, 2.2)], "Lit", c=(1, .8, .5)); p.quad([(1.0, -2.77, 1.1), (2.2, -2.77, 1.1), (2.2, -2.77, 2.2), (1.0, -2.77, 2.2)], "Lit", c=(1, .8, .5))
    p.box(2.2, 1, 4.2, .8, .8, 2.2, (.26, .16, .13)); return p


# ---- city
def streetlamp(col=(1, .62, .25)):
    p = Prop(); p.part(tube([(0, 0, 0), (0, 0, 7.6), (0, -.5, 8.5), (0, -2.4, 8.9)], .075, 5), "Matte", (.10, .11, .12)); p.box(0, -2.4, 8.78, .34, 1.1, .12, (.10, .11, .12))
    p.box(0, -2.4, 8.73, .26, .95, .06, col, "Emit"); return p


def expresslamp():
    p = Prop(); p.part(tube([(0, 0, 0), (0, 0, 9.5), (0, -.3, 10.2), (0, -3.0, 10.4)], .08, 5), "Matte", (.14, .15, .17)); p.box(0, -2.7, 10.24, .30, 1.4, .06, (.75, .9, 1), "Emit"); return p


def vending(c):
    p = Prop(); p.box(0, 0, 0, 1.0, .75, 1.85, c); p.quad([(-.42, -.385, .85), (.42, -.385, .85), (.42, -.385, 1.72), (-.42, -.385, 1.72)], "Emit", c=(.9, .97, 1))
    for r in range(3):
        for k in range(5):
            p.box(-.32 + .16 * k, -.40, .93 + r * .26, .08, .03, .17, [(.7, .1, .1), (.1, .3, .7), (.1, .5, .2), (.8, .6, .1)][(r * 2 + k) % 4])
    p.box(0, -.39, .25, .7, .02, .25, INK); return p


def pillar(h=16):
    p = Prop(); p.box(0, 0, -2, 2.6, 1.8, h + .6, (.30, .30, .31)); p.part(prism(np.array([(-7.5, h - 1.2), (7.5, h - 1.2), (9.6, h - .1), (9.6, h + .3), (-9.6, h + .3), (-9.6, h - .1)]), "y", -1.1, 1.1), "Matte", (.30, .30, .31)); return p


def container(c):
    p = Prop(); p.box(0, 0, 0, 12.0, 2.45, 2.6, c)
    for k in range(24):
        for s in (-1, 1):
            p.box(-5.75 + k * .5, s * 1.24, .12, .22, .06, 2.36, tuple(np.array(c) * .75))
    return p


def crane():
    p = Prop(); c = (.55, .10, .06)
    for x in (-9, 9):
        for y in (-7, 7):
            p.box(x, y, 0, 1.2, 1.2, 34, c)
        p.box(x, 0, 14, 1.0, 14, 1.2, c); p.box(x, 0, 33, 1.2, 15, 1.6, c)
    for y in (-7, 7):
        p.box(0, y, 33, 18, 1.2, 1.6, c)
    p.box(0, -16, 35, 3, 74, 2.0, c); p.box(0, 2, 37, 2, 2, 16, c); p.box(0, 14, 36, 6, 7, 4, (.6, .6, .58))
    p.part(tube([(0, 2, 53), (0, -26, 44), (0, -50, 37)], .22, 4), "Matte", c); p.part(tube([(0, 2, 53), (0, 10, 45), (0, 18, 37)], .22, 4), "Matte", c)
    for y in (-52, -30, -8, 19):
        p.box(0, y, 37, .6, .6, .4, (1, .12, .08), "Emit")
    return p


def watertank():
    p = Prop()
    p.part(cyl((0, 0, 3.2), 1.5, 2.8, "z", 12), "Matte", (.24, .22, .2)); p.part(cyl((0, 0, 4.9), 1.6, .7, "z", 12, r2=.1), "Matte", (.18, .17, .16))
    for a in range(4):
        p.box(1.0 * math.cos(a * 1.571 + .78), 1.0 * math.sin(a * 1.571 + .78), 0, .14, .14, 1.9, STEEL)
    return p


def kei(c):
    p = Prop(); p.part(bevel(box(0, 0, 1.12, 3.3, 1.45, 1.35), .16, 2), "Matte", c); p.box(.95, 0, 1.18, 1.0, 1.47, .5, GLASS); p.box(-.55, 0, 1.18, 1.5, 1.47, .5, GLASS)
    p.box(1.62, 0, 1.2, .06, 1.2, .5, GLASS)
    for x in (-1.05, 1.05):
        for s in (-1, 1):
            p.part(cyl((x, s * .64, .28), .28, .18, "y", 10), "Matte", (.03, .03, .03))
    for s in (-1, 1):
        p.box(-1.66, s * .58, .75, .03, .16, .22, (.5, .02, .02), "Emit")
    return p


def pylon(h=62):
    """Cable stayed bridge tower straddling the expressway (x across, y along)."""
    p = Prop(); c = (.72, .74, .76)
    for s in (-1, 1):
        p.part(skin([[(s * 12.5 + a, b, -20) for a, b in ((-1.3, -1.6), (1.3, -1.6), (1.3, 1.6), (-1.3, 1.6))], [(s * 12.0 + a, b, 8) for a, b in ((-1.1, -1.4), (1.1, -1.4), (1.1, 1.4), (-1.1, 1.4))], [(s * 3.0 + a, b, h) for a, b in ((-.8, -1.1), (.8, -1.1), (.8, 1.1), (-.8, 1.1))]]), "Matte", c)
    p.box(0, 0, h - 6, 7, 2, 5.5, c); p.box(0, 0, -3.2, 25, 2.4, 2.0, c); p.box(0, 0, h + .2, .5, .5, .6, (1, .1, .06), "Emit")
    for s in (-1, 1):
        for d in (-1, 1):
            for k in range(7):
                p.part(tube([(s * 3.2, d * .6, h - 2 - k * 2.6), (s * 10.6, d * (24 + (6 - k) * 13), .4)], .07, 3), "Matte", (.85, .87, .9))
    return p


def props():
    P = {}
    for i, (h, r) in enumerate(((17, 3.0), (13.5, 2.6), (21, 3.3))):
        P[f"spruce{i}"] = spruce(h, r, 9, 7, 20 + i); P[f"spruce{i}_lo"] = spruce(h, r * .90, 5, 3, 40 + i, plain=True)
    P["birch0"] = leafy(11.5, 2.5, 3, n=20); P["birch0_lo"] = leafy(11.5, 2.7, 3, n=7, sub=0)
    P["birch1"] = leafy(9.5, 2.2, 5, (.24, .16, .03), n=17); P["birch1_lo"] = leafy(9.5, 2.4, 5, (.24, .16, .03), n=6, sub=0)
    P["bush"] = leafy(.9, 1.0, 9, (.055, .10, .03), n=4)
    P["rock0"] = rock(1); P["rock1"] = rock(4, (2.6, 1.9, 1.5)); P["rock2"] = rock(8, (.9, .8, .5))
    P["grandstand"] = grandstand(); P["pitbuilding"] = pitbuilding(); P["gantry"] = gantry(); P["gantry_city"] = gantry(24, 7.4, "city")
    for i, c in enumerate(((.70, .06, .06), (.85, .85, .82), (.05, .12, .35), (.80, .55, .05), (.06, .25, .14), (.05, .05, .06))):
        P[f"person{i}"] = person(c)
    P["tyres"] = tyres(); P["marshal"] = marshal(); P["tent0"] = tent((.86, .86, .83)); P["tent1"] = tent((.60, .06, .06)); P["tent2"] = tent((.06, .13, .33))
    P["camper0"] = camper((.75, .45, .08)); P["camper1"] = camper((.10, .30, .28)); P["cabin"] = cabin()
    P["lamp0"] = streetlamp(); P["lamp1"] = expresslamp()
    P["vend0"] = vending((.62, .05, .05)); P["vend1"] = vending((.06, .16, .45)); P["vend2"] = vending((.80, .80, .78))
    P["pillar"] = pillar(); P["cont0"] = container((.50, .10, .06)); P["cont1"] = container((.06, .20, .34)); P["cont2"] = container((.10, .28, .16)); P["cont3"] = container((.50, .36, .08))
    P["crane"] = crane(); P["tank"] = watertank(); P["kei0"] = kei((.72, .72, .70)); P["kei1"] = kei((.25, .42, .52)); P["kei2"] = kei((.55, .50, .30)); P["pylon"] = pylon()
    return P


def export(path, P=None):
    import bpy
    P = P or props(); bpy.ops.wm.read_factory_settings(use_empty=True)
    tot = 0
    for name, p in P.items():
        mats = sorted({g[0] for g in p.g}); V, T, C, U, M, o = [], [], [], [], [], 0
        for m, v, t, c, u in p.g:
            V.append(v); T.append(t + o); C.append(c); U.append(u); M.append(np.full(len(t), mats.index(m))); o += len(v)
        V, T, C, U, M = np.vstack(V), np.vstack(T), np.vstack(C), np.vstack(U), np.concatenate(M)
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        k = len(T); me.loops.add(k * 3); me.loops.foreach_set("vertex_index", T.astype(np.int32).ravel())
        me.polygons.add(k); me.polygons.foreach_set("loop_start", np.arange(0, k * 3, 3, dtype=np.int32))
        for m in mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set("material_index", M.astype(np.int32)); me.polygons.foreach_set("use_smooth", np.zeros(k, bool))
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
        uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", U[T.reshape(-1)].astype(np.float32).ravel())
        me.update(calc_edges=True); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); tot += k
        print(name, k, end=" | ")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
    print("\ntotal", tot, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    os.makedirs(os.path.join(ROOT, "blender", "_export"), exist_ok=True)
    want = sys.argv[1:] or ["coast", "alpine", "plex", "ardenne", "town"]
    if len(sys.argv) < 2:
        export(os.path.join(ROOT, "blender", "_export", "props.glb"))
    if "coast" in want:
        from tracks import coast_props
        export(os.path.join(ROOT, "blender", "_export", "props_coast.glb"), coast_props.props())
    if "alpine" in want:
        from tracks import alpine_props
        export(os.path.join(ROOT, "blender", "_export", "props_alpine.glb"), alpine_props.props())
    if "plex" in want:
        from tracks import plex_props
        export(os.path.join(ROOT, "blender", "_export", "props_plex.glb"), plex_props.props())
    if "ardenne" in want:
        from tracks import ardenne_props
        export(os.path.join(ROOT, "blender", "_export", "props_ardenne.glb"), ardenne_props.props())
    if "town" in want:
        from tracks import town_props
        export(os.path.join(ROOT, "blender", "_export", "props_town.glb"), town_props.props())
