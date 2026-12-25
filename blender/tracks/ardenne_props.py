"""Scenery for Vaufagne: slate and river stone, beeches in the third week of October, a mill, a ruin, a moor and what grows on it, a chip stand, the 14. Same rules as props.py.

Vertex colour of "Leaf": r = light, g = where in the autumn this branch has got to. The shader does the rest.
"""
import math
import numpy as np
from kit.core import *
from tracks.props import Prop, rock, STEEL, WHITE, INK, GLASS
from tracks.coast_props import q4, side4
from tracks.alpine_props import dial

SLATE, SLATE2 = (.095, .110, .135), (.125, .140, .165)
STONE, STONE2, LIME, BEAM, PLAS = (.335, .315, .285), (.27, .255, .235), (.56, .54, .49), (.050, .036, .028), (.80, .79, .74)
RED, GRN, BLU, OX = (.55, .045, .035), (.05, .13, .085), (.07, .15, .27), (.26, .035, .030)
LIT = [(1, .72, .38), (1, .66, .34), (.10, .11, .13), (.95, .78, .52), (.10, .11, .13)]


def ico(sub):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V, T


def hetre(h, r, seed, n=31, sub=1, base=.30, bark=(.30, .295, .275), limbs=8):
    """A beech: grey, smooth, straight for the first third, and then every leaf it can hold."""
    q = np.random.default_rng(seed); p = Prop(); s = h / 20; p.part(tube([(0, 0, -.8), (.04 * h * q.uniform(-1, 1), .02 * h * q.uniform(-1, 1), h * .32), (0, 0, h * .84)], .30 * s, 7 if sub else 4), "Bark" if sub else "Leaf", bark if sub else (bark[0], 0, 1))
    if sub:
        p.part(cyl((0, 0, -.2), .52 * s, 1.4, "z", 7, r2=.31 * s), "Bark", np.array(bark) * .9)
        for k in range(limbs):
            u = k * 2.4 + q.uniform(-.3, .3); z = h * (base + .045 * k); e = r * q.uniform(.55, .78); p.part(tube([(0, 0, z), (e * .5 * math.cos(u), e * .5 * math.sin(u), z + h * .085), (e * math.cos(u), e * math.sin(u), z + h * .125)], .085 * s, 3), "Bark", np.array(bark) * .85)
    V0, T0 = ico(1 if sub else 0)
    for k in range(n):
        f = (k + .5) / n; u = k * 2.399 + q.uniform(-.2, .2); ring = math.sin(math.pi * (.16 + .78 * f)) ** .8; d = r * ring * ((.82 if k % 4 else .25) if sub else .50); z = h * (base + .06 + (.90 - base) * f) - .10 * d
        g = r * q.uniform(.27, .43) * (1 if sub else 1.75) * (.75 + .4 * ring); V = V0 * (1 + q.uniform(-.33, .33, (len(V0), 1))) * g * (1, 1, .74); C = np.zeros((len(V), 3)); C[:, 0] = np.clip(.42 + .48 * V[:, 2] / g + .16 * f, .06, 1); C[:, 1] = q.uniform(0, 1); C[:, 2] = f
        p.raw("Leaf", V + (d * math.cos(u), d * math.sin(u), z), T0, C)
    return p


def bouleau(h, r, seed, lo=False):
    return hetre(h, r, seed, 6 if lo else 24, 0 if lo else 1, .24, (.62, .60, .56), 6)


def fern(h, r, base, bark=(.30, .295, .275)):
    """The same tree seen from the other side of the valley: three lumps and a stick, all one material. Blue at full marks bark."""
    p = Prop(); V0, T0 = ico(0); s = h / 20; a = np.arange(3) * 2.094; t = lambda z, w: np.c_[w * np.cos(a), w * np.sin(a), np.full(3, z)]; C = np.zeros((6, 3)); C[:, 0] = bark[0]; C[:, 2] = 1
    p.raw("Leaf", np.vstack([t(-.8, .42 * s), t(h * (base + .25), .26 * s)]), [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)], C)
    for k, (d, u, z, g) in enumerate(((.34, .4, .48, .74), (.36, 2.7, .62, .78), (.10, 4.6, .82, .62))):
        V = V0 * g * r * (1 + .22 * np.sin(np.arange(len(V0)) * (3.1 + k)))[:, None] * (1, 1, .16 * h / r / .74 * 1.25); C = np.zeros((len(V), 3)); C[:, 0] = np.clip(.44 + .46 * V[:, 2] / np.abs(V[:, 2]).max() + .12 * z, .06, 1); C[:, 1] = .2 + .3 * k; C[:, 2] = .2 + .25 * k
        p.raw("Leaf", V + (r * d * math.cos(u), r * d * math.sin(u), h * (base + (.96 - base) * (z - .30) / .62)), T0, C)
    return p


def solitaire(h, seed, lo=False):
    """The kind of tree a moor allows: one, and leaning away from the weather."""
    q = np.random.default_rng(seed); p = Prop(); top = np.array((h * .42, h * .05, h * .80)); p.part(tube([(0, 0, -.5), (h * .05, 0, h * .35), tuple(top)], .034 * h, 5), "Bark", (.17, .145, .12)); V0, T0 = ico(0 if lo else 1)
    for k in range(4 if lo else 11):
        f = k / (3 if lo else 10); c = np.array((h * (.10 + .75 * f), h * .20 * math.sin(k * 2.2), h * (.66 + .22 * math.sin(2.6 * f)))); g = h * q.uniform(.13, .20) * (1.4 if lo else 1); V = V0 * (1 + q.uniform(-.25, .25, (len(V0), 1))) * g * (1.35, 1, .55); C = np.zeros((len(V), 3)); C[:, 0] = np.clip(.40 + .45 * V[:, 2] / g, .05, 1); C[:, 1] = .15; p.raw("Leaf", V + c, T0, C)
        if not lo and k % 2:
            p.part(tube([tuple(top * (.45 + .05 * k)), tuple(c)], .010 * h, 3), "Bark", (.17, .145, .12))
    return p


def tuft(seed, n=30, h=.80, r=.46, c=(.47, .335, .15)):
    """Purple moor grass, which is only purple in July."""
    q = np.random.default_rng(seed); p = Prop()
    for k in range(n):
        u = q.uniform(0, 6.28); a = q.uniform(.1, 1) * r; e = a + h * q.uniform(.25, .60); z = h * q.uniform(.6, 1.1); w = q.uniform(.012, .026); s = np.array((-math.sin(u), math.cos(u), 0)) * w; b = np.array((a * .4 * math.cos(u), a * .4 * math.sin(u), -.08)); m = np.array((a * .9 * math.cos(u), a * .9 * math.sin(u), z * .72)); t = np.array((e * math.cos(u), e * math.sin(u), z)); k0 = q.uniform(.75, 1.25); lo_, hi = np.array(c) * (.45, .52, .5) * k0, np.array(c) * k0
        p.raw("Grass", [b - s, b + s, m + s * .8, m - s * .8, t], [(0, 1, 2), (0, 2, 3), (3, 2, 4)], [lo_, lo_, hi, hi, hi * 1.25])
    return p


def fougere(seed):
    """Bracken, rust-coloured, up to the knee of a horse."""
    q = np.random.default_rng(seed); p = Prop()
    for k in range(11):
        u = k * 2.4 + q.uniform(-.2, .2); L = q.uniform(.7, 1.15); H = q.uniform(.45, .85); d = np.array((math.cos(u), math.sin(u), 0)); s = np.array((-d[1], d[0], 0)); c = np.array((.30, .125, .035)) * q.uniform(.7, 1.25)
        P = [np.array((0, 0, -.05)), d * L * .45 + s * .20 + (0, 0, H), d * L * .45 - s * .20 + (0, 0, H), d * L + (0, 0, H * .62)]; p.raw("Grass", P, [(0, 1, 2), (1, 3, 2)], [c * .5, c, c * .9, c * 1.25])
    return p


def bruyere(seed):
    q = np.random.default_rng(seed); p = Prop(); V0, T0 = ico(1)
    for k in range(3):
        g = q.uniform(.30, .55); V = V0 * (1 + q.uniform(-.3, .3, (len(V0), 1))) * g * (1.15, 1.15, .72); V[:, 2] = np.maximum(V[:, 2], -.12); c = np.array((.145, .080, .085) if k else (.085, .095, .040)); p.raw("Shrub", V + (q.uniform(-.5, .5), q.uniform(-.5, .5), .10), T0, c * (.6 + .7 * np.clip(V[:, 2:] / g + .3, 0, 1)))
    return p


def roof(p, w, y0, y1, H, rise, over=.45, hip=1.3, cut=.58, c=SLATE):
    """Slate, half-hipped: the gable stops short so that the wind has less to hold."""
    hx = w / 2 + .32; ym = (y0 + y1) / 2; e0, e1 = y0 - over, y1 + over; drop = rise * over / (ym - y0); f = lambda k: (e0 + (ym - e0) * k, e1 + (ym - e1) * k)
    pts = [(s * hx, y, H - drop) for s in (-1, 1) for y in (e0, e1)] + [(s * hx, y, H - drop + (rise + drop) * cut) for s in (-1, 1) for y in f(cut)] + [(s * (hx - hip), ym, H + rise) for s in (-1, 1)]
    p.part(hull(np.array(pts)), "Tile", c); p.box(0, ym, H + rise - .06, 2 * (hx - hip) + .2, .28, .16, np.array(c) * .8)


def pane(p, x, z, w, h, y, lit, lo=False, back=False, sill=None):
    s = 1 if back else -1; q4(p, x - w / 2 - .13, x + w / 2 + .13, z - .13, z + h + .15, y + s * .035, LIME, back=back); q4(p, x - w / 2, x + w / 2, z, z + h, y + s * .055, lit, "Win", back=back)
    if lo or back:
        return
    q4(p, x - .035, x + .035, z, z + h, y - .075, PLAS); q4(p, x - w / 2, x + w / 2, z + h * .62, z + h * .62 + .06, y - .075, PLAS); p.box(x, y - .10, z - .22, w + .4, .26, .11, LIME)
    if sill is not None:
        p.box(x, y - .22, z - .11, w + .1, .24, .20, (.09, .075, .06))
        for k in range(5):
            p.part(sphere((x + (k - 2) * w * .22, y - .24, z + .14), .15, 5, sz=.8), "Matte", np.array(sill) * (.7 + .15 * (k % 3)))


def frame(p, x0, x1, z0, z1, y, xs, back=False):
    """Oak, painted black once a generation: posts, rails, and a cross where there is no window."""
    s = 1 if back else -1; o = y + s * .05
    for z in (z0, (z0 + z1) / 2 - .35, z1 - .16):
        q4(p, x0, x1, z, z + .16, o, BEAM, back=back)
    m = max(4, int(round((x1 - x0) / 1.05))); X = np.linspace(x0 + .08, x1 - .08, m + 1)
    for x in X:
        if all(abs(x - v) > .62 for v in xs):
            q4(p, x - .08, x + .08, z0, z1, o, BEAM, back=back)
    for a, b in ((X[0], X[1]), (X[-1], X[-2])):
        t = np.array((b - a, z1 - z0)); t = t / np.linalg.norm(t); n = np.array((-t[1], t[0])) * .08; P = [(a + n[0], o, z0 + n[1]), (a - n[0], o, z0 - n[1]), (b - n[0], o, z1 - n[1]), (b + n[0], o, z1 + n[1])]; p.raw("Matte", P + P, [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)], np.tile(BEAM, (8, 1)))


def maison(w, floors, seed, d=9.4, kind="colomb", lo=False, shop=False, door=OX, sill=RED):
    """Eaves to the street. River stone below, and above it plaster in black timber, or more stone, or slate hung like fish scales."""
    q = np.random.default_rng(seed); p = Prop(); fh = 2.8; H = .5 + fh * floors; hx = w / 2; rise = d * .52; z1 = .5 + fh
    p.box(0, d / 2, -7, w, d, 7 + z1, STONE, "Rock")
    if floors > 1:
        if kind == "stone":
            p.box(0, d / 2, z1, w, d, H - z1, STONE, "Rock")
        elif kind == "slate":
            p.box(0, d / 2, z1, w + .16, d + .16, H - z1, SLATE2, "Tile")
        else:
            p.box(0, d / 2, z1, w + .12, d + .12, H - z1, (1, 1, 1), "Paint")
    g = [(.12, H - .1), (d - .12, H - .1), (d - d * .29, H + rise * .58 - .22), (d * .29, H + rise * .58 - .22)]; p.part(prism(np.array(g), "x", -hx, hx), {"stone": "Rock", "slate": "Tile"}.get(kind, "Paint"), {"stone": STONE, "slate": SLATE2}.get(kind, (1, 1, 1)))
    n = max(2, int(round(w / 2.7))); xs = (np.arange(n) - (n - 1) / 2) * (w - .8) / n; off = -.08 if floors > 1 and kind != "stone" else 0
    for f in range(floors):
        z = 1.35 + fh * f; y = off if f else 0
        for i, x in enumerate(xs):
            lit = LIT[int(q.integers(0, 5))]
            if f == 0 and i == n // 2:
                q4(p, x - .66, x + .66, .40, 2.75, -.03, LIME); q4(p, x - .50, x + .50, .42, 2.55, -.05, door); q4(p, x - .22, x + .22, 1.65, 2.35, -.07, (1, .72, .38), "Win"); continue
            if shop and f == 0:
                q4(p, x - 1.15, x + 1.15, .75, 2.75, -.03, BEAM); q4(p, x - 1.02, x + 1.02, .88, 2.60, -.05, (1, .80, .52), "Win"); continue
            pane(p, x, z, .92, 1.25, y, lit, lo, False, sill if f and kind != "slate" else None)
        for x in xs[::1 if not lo else 2]:
            pane(p, x, z, .92, 1.25, d - y, LIT[int(q.integers(0, 5))], True, True)
        for s in (-1, 1):
            for yy in (d * .30, d * .68):
                if f:
                    side4(p, yy - .55, yy + .55, z - .1, z + 1.35, s * (hx + .10), s, LIME); side4(p, yy - .43, yy + .43, z, z + 1.25, s * (hx + .12), s, LIT[int(q.integers(0, 5))], "Win")
    if kind == "colomb":
        for f in range(1, floors):
            if not lo or f == 1:
                frame(p, -hx, hx, .5 + fh * f, .5 + fh * (f + 1), off, xs if not lo else xs); frame(p, -hx, hx, .5 + fh * f, .5 + fh * (f + 1), d - off, xs, True)
        for s in (-1, 1):  # the gable ends
            for z in (z1 + .02, H - .1):
                side4(p, 0, d, z, z + .17, s * (hx + .085), s, BEAM)
            for yy in np.linspace(.1, d - .1, 7 if not lo else 4):
                side4(p, yy - .08, yy + .08, z1, H + max(0, rise * .5 * (1 - abs(yy - d / 2) / (d / 2) * 1.5)), s * (hx + .085), s, BEAM)
    roof(p, w, 0, d, H, rise)
    m = 0 if lo else (1 if w < 10 else 2)
    for k in range(m):  # dormers
        x = (k - (m - 1) / 2) * w * .42; z = H + rise * .18; p.part(prism(np.array([(-.75, z - .2), (.75, z - .2), (.75, z + 1.15), (0, z + 1.85), (-.75, z + 1.15)]), "y", .35, d * .42).move(x, 0, 0), "Tile", SLATE2); q4(p, x - .48, x + .48, z + .05, z + 1.05, .32, LIME); q4(p, x - .38, x + .38, z + .14, z + .97, .30, LIT[int(q.integers(0, 5))], "Win")
    for s in ((-1, 1) if w > 11 else (1 if seed % 2 else -1,)):
        x = s * (hx - 1.0); p.box(x, d / 2, H + rise * .4, .95, .75, rise * .6 + 1.25, (.30, .135, .095) if seed % 3 else STONE2, "Rock"); p.box(x, d / 2, H + rise + 1.25, 1.1, .9, .12, LIME)
    if shop and not lo:  # an awning, and something chalked on a board
        for k in range(8):
            a, b = -hx * .92 + k * w * .115, -hx * .92 + (k + 1) * w * .115; P = [(a, -.05, 3.15), (b, -.05, 3.15), (b, -1.5, 2.65), (a, -1.5, 2.65)]; c = (door, PLAS)[k % 2]; p.raw("Matte", P + P, [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)], np.tile(c, (8, 1)))
        p.box(hx * .55, -1.6, 0, .6, .08, 1.0, INK)
    return p


def eglise():
    """Saint-Hadelin: a square tower and a steeple with a twist in it. The carpenter said it was the wind; the wind has not commented."""
    p = Prop(); W, D, H = 10., 20., 7.; p.box(0, D / 2 + 5, -8, W, D, H + 8, STONE, "Rock"); roof(p, W, 0, W, 0, 0.01) if False else None
    p.part(prism(np.array([(-W / 2 - .5, H - .3), (W / 2 + .5, H - .3), (0, H + 6.4)]), "y", 4.6, D + 5.4), "Tile", SLATE)
    for y in np.arange(8.2, D + 4, 4.0):
        for s in (-1, 1):
            side4(p, y - .75, y + .75, 1.9, 5.7, s * (W / 2 + .03), s, LIME); side4(p, y - .52, y + .52, 2.1, 5.5, s * (W / 2 + .06), s, (1, .62, .30), "Win"); p.box(s * (W / 2 + .45), y + 2.0, -5, .95, .75, 10.2, STONE2, "Rock")
    T, h = 5.8, 17.5; p.box(0, 2.6, -8, T, T, h + 8, STONE, "Rock"); p.box(0, 2.6, -8, T + .5, T + .5, 9.4, STONE2, "Rock")
    for z in (6.4, 12.4, h - .2):
        p.box(0, 2.6, z, T + .3, T + .3, .26, LIME)
    for ax, s in (("y", -1), ("y", 1), ("x", -1), ("x", 1)):
        x, y = (0, 2.6 + s * T / 2) if ax == "y" else (s * T / 2, 2.6); dial(p, x, y, 10.6, 1.35, ax, s)
        for o in (-1.0, 1.0):
            for k in range(4):
                z = 13.6 + k * .7; (q4(p, o - .55, o + .55, z, z + .34, y + s * .04, (.045, .05, .06), back=s > 0) if ax == "y" else side4(p, y + o - .55, y + o + .55, z, z + .34, x + s * .04, s, (.045, .05, .06)))
    n = 8; rows = []  # the twist: every ring turned a little further than the last
    for r, z, tw in ((4.25, 0, 0), (3.0, 1.6, .05), (2.35, 3.4, .16), (1.95, 6.0, .34), (1.45, 9.4, .60), (.85, 13.4, .92), (.06, 18.2, 1.25)):
        rows.append([(r * math.cos(k * 2 * math.pi / n + math.pi / 8 + tw), 2.6 + r * math.sin(k * 2 * math.pi / n + math.pi / 8 + tw), h + z) for k in range(n)])
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(n):
            j = (k + 1) % n; p.raw("Tile", [a[k], a[j], b[j], b[k]], [(0, 1, 2), (0, 2, 3)], np.tile(np.array(SLATE) * (1 + .16 * (k % 2)), (4, 1)))
    p.raw("Tile", rows[0] + [(0, 2.6, h)], [((k + 1) % n, k, n) for k in range(n)], np.tile(SLATE, (n + 1, 1))); p.part(sphere((0, 2.6, h + 18.3), .30, 8), "Matte", (.80, .55, .12)); p.box(0, 2.6, h + 18.5, .09, .09, 1.7, (.80, .55, .12)); p.box(0, 2.6, h + 19.4, .85, .09, .09, (.80, .55, .12)); p.box(.35, 2.6, h + 20.2, .75, .05, .36, (.80, .55, .12))
    q4(p, -1.15, 1.15, -.1, 3.3, 2.6 - T / 2 - .28, LIME); q4(p, -.95, .95, -.1, 3.05, 2.6 - T / 2 - .30, OX); q4(p, -.03, .03, -.1, 3.05, 2.6 - T / 2 - .32, INK); return p


def moulin():
    """The mill. It has ground nothing since 1961 and turns every day."""
    p = maison(13.5, 3, 21, 9.4, "stone", door=GRN); p.box(-7.6, 4.2, -7, 1.7, 8.0, 7.6, STONE2, "Rock"); p.box(-10.6, 4.2, -7, .9, 8.0, 7.2, STONE2, "Rock"); p.box(-7.7, 4.2, 1.5, 2.2, .34, .34, BEAM); p.box(0, -.9, 3.0, 3.4, 1.9, .14, SLATE)
    P = [(-9.95, 9.5, 4.2), (-8.55, 9.5, 4.2), (-8.55, 4.9, 4.2), (-9.95, 4.9, 4.2)]
    for x in (-9.95, -8.55):
        p.box(x, 8.4, 3.9, .12, 7.5, .62, BEAM)
    p.box(-9.25, 8.4, 3.9, 1.4, 7.5, .1, BEAM); p.box(-9.25, 8.4, 4.05, 1.3, 7.4, .20, (.42, .50, .50)); return p


def roue():
    """The wheel, axle along x, centre at the origin."""
    p = Prop(); R = 3.1; n = 16
    for x in (-.62, .62):
        for k in range(n):
            a, b = k * 2 * math.pi / n, (k + 1) * 2 * math.pi / n
            for r in (R, R * .80):
                p.part(tube([(x, r * math.cos(a), r * math.sin(a)), (x, r * math.cos(b), r * math.sin(b))], .075, 4), "Matte", (.13, .095, .065))
        for k in range(8):
            a = k * math.pi / 4; p.part(tube([(x, 0, 0), (x, R * math.cos(a), R * math.sin(a))], .085, 4), "Matte", (.16, .115, .08))
    for k in range(n):
        a = k * 2 * math.pi / n; c, s = math.cos(a), math.sin(a); u = np.array((0, c, s)); v = np.array((0, -s, c)); P = []
        for x in (-.60, .60):
            P += [np.array((x, 0, 0)) + u * R * .80 - v * .05, np.array((x, 0, 0)) + u * (R + .12) + v * .42, np.array((x, 0, 0)) + u * (R + .12) + v * .34, np.array((x, 0, 0)) + u * R * .80 - v * .13]
        p.raw("Matte", P, [(0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (1, 2, 6), (1, 6, 5), (0, 4, 7), (0, 7, 3), (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)], np.tile((.15, .13, .08), (8, 1)))
    p.part(cyl((0, 0, 0), .24, 2.6, "x", 8), "Matte", (.10, .08, .06)); return p


def chateau():
    """What is left of the castle of the lords of Vaufagne, who charged a toll on the river and are not missed."""
    q = np.random.default_rng(31); p = Prop()

    def tower(x, y, r, h, gap):
        n = 18; W = []
        for k in range(n + 1):
            a = k * 2 * math.pi / n; e = h * (1 - .62 * max(0, math.cos(a - gap)) ** 1.6) + q.uniform(-.8, .8) * (k % n > 0); W.append((x + r * math.cos(a), y + r * math.sin(a), e, x + (r - 1.3) * math.cos(a), y + (r - 1.3) * math.sin(a)))
        W[-1] = W[0]
        for a, b in zip(W[:-1], W[1:]):
            V = [(a[0], a[1], -9), (b[0], b[1], -9), (b[0], b[1], b[2]), (a[0], a[1], a[2]), (a[3], a[4], -9), (b[3], b[4], -9), (b[3], b[4], b[2] - .2), (a[3], a[4], a[2] - .2)]; p.raw("Rock", V, [(0, 1, 2), (0, 2, 3), (5, 4, 7), (5, 7, 6), (3, 2, 6), (3, 6, 7)], np.tile(np.array(STONE) * 1.12, (8, 1)))
        for k in range(3):
            a = gap + math.pi + (k - 1) * .9; z = h * (.35 + .2 * k); c = np.array((x + (r + .03) * math.cos(a), y + (r + .03) * math.sin(a))); t = np.array((-math.sin(a), math.cos(a))) * .22; p.raw("Matte", [(*(c - t), z), (*(c + t), z), (*(c + t), z + 1.6), (*(c - t), z + 1.6)], [(0, 1, 2), (0, 2, 3)], np.tile((.03, .03, .03), (4, 1)))

    def wall(a, b, h):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); m = max(2, int(L / 2.2)); t = (b - a) / L; o = np.array((-t[1], t[0])) * .8; hs = [h * q.uniform(.55, 1.05) if k % 5 else h * q.uniform(.25, .6) for k in range(m)]
        for k, hh in enumerate(hs):
            e, f = a + t * L * k / m, a + t * L * (k + 1) / m; V = [(*(e - o), -9), (*(f - o), -9), (*(f - o), hh), (*(e - o), hh), (*(e + o), -9), (*(f + o), -9), (*(f + o), hh), (*(e + o), hh)]; p.raw("Rock", V, [(0, 1, 2), (0, 2, 3), (5, 4, 7), (5, 7, 6), (3, 2, 6), (3, 6, 7), (1, 5, 6), (1, 6, 2), (4, 0, 3), (4, 3, 7)], np.tile(np.array(STONE) * 1.05, (8, 1)))
    tower(-17, 2, 5.2, 19, 2.4); tower(15, 0, 4.4, 13, .6); tower(4, 19, 4.0, 9, 1.4); wall((-13, 0), (11, -2), 9); wall((-16, 7), (1, 18), 7); wall((15, 4), (8, 18), 6)
    p.box(-1, -1, -2, 3.4, 2.2, 5.0, (.03, .03, .035)); p.part(tube([(-17, 2, 8), (-17, 2, 25)], .07, 5), "Matte", STEEL)
    for k, c in enumerate(((.02, .02, .02), (.85, .62, .03), (.62, .03, .04))):
        p.box(-17 + .55 + k * .85, 2, 23, .85, .05, 1.75, c)
    return p


def baraque():
    """The Baraque: eleven rooms, one stove, no view on two hundred days of the year. Faces -y."""
    p = maison(24, 2, 44, 11., "stone", door=GRN, sill=None); p.box(-15.6, 5.5, -6, 7.5, 9, 9.2, STONE, "Rock"); q = Prop(); roof(q, 7.5, 1, 10, 3.2, 3.4, hip=1.0); p.g += [(m, V + (-15.6, 0, 0), T, C, U) for m, V, T, C, U in q.g]
    for x in (-17.4, -13.8):
        pane(p, x, 1.1, 1.3, 1.3, 1, (1, .72, .38))
    p.box(3.6, -1.3, 2.9, 4.4, 2.6, .16, SLATE)
    for x in (1.7, 5.5):
        p.box(x, -2.4, 0, .18, .18, 2.9, BEAM)
    p.part(text("BARAQUE", 1.15, .05, bold=.02).move(-6.0, -.12, 3.30), "Matte", INK); return p


def signal():
    """Six metres of steps up to the highest point in the province. From the top one can see the steps."""
    p = Prop(); p.box(0, 0, -3, 5.4, 5.4, 9.4, STONE, "Rock"); p.box(0, 0, 6.4, 5.9, 5.9, .3, LIME)
    for k in range(18):
        p.box(-3.5, -4.8 + k * .52, -1, 1.5, .54, 1.2 + k * .345, STONE2, "Rock")
    for x in (-2.75, 2.75):
        for y in np.linspace(-2.75, 2.75, 5):
            p.box(x, y, 6.7, .09, .09, 1.1, INK); p.box(y, x, 6.7, .09, .09, 1.1, INK)
    for z in (7.2, 7.75):
        for s in (-1, 1):
            p.box(s * 2.75, 0, z, .06, 5.5, .06, INK); p.box(0, s * 2.75, z, 5.5, .06, .06, INK)
    p.part(cyl((0, 0, 7.1), .55, .9, "z", 10), "Matte", LIME); p.part(cyl((0, 0, 7.6), .75, .10, "z", 14), "Matte", (.45, .30, .12)); return p


def halle():
    """The old goods station, which is now where the cars are kept. Faces -y, 58 m."""
    p = Prop(); L, D, H = 58., 13., 6.2; p.box(0, D / 2, -3, L, D, H + 3, STONE, "Rock"); p.part(prism(np.array([(-3.4, H - .55), (-3.4, H - .30), (D / 2, H + 4.6), (D + .7, H + .1), (D + .7, H - .2)]), "x", -L / 2 - .7, L / 2 + .7), "Tile", SLATE)
    n = 9
    for k in range(n):
        x = (k - (n - 1) / 2) * 6.2; a = np.linspace(0, math.pi, 9); o = [(x - 2.15, 0), (x + 2.15, 0)] + [(x + 2.15 * math.cos(u), 3.0 + 1.7 * math.sin(u)) for u in a]
        for g, c, y in ((1.10, LIME, -.04), (1, (.030, .032, .036), -.07)):
            P = [((u - x) * g + x, y, v * (g if v > 0 else 1)) for u, v in o]; p.raw("Matte", P, [(0, i, i + 1) for i in range(1, len(P) - 1)], np.tile(c, (len(P), 1)))
        c = [(1, .80, .52), (.10, .11, .13), (1, .74, .44)][k % 3]; q4(p, x - 1.9, x + 1.9, 2.7, 3.2, -.10, c, "Win"); p.box(x + 3.1, -3.0, -1, .20, .20, H + .5, BEAM); p.part(tube([(x + 3.1, -3.0, H - 1.7), (x + 3.1, -1.2, H - .1)], .07, 4), "Matte", BEAM)
        if k % 2:
            p.box(x, 1.8, H + 1.2, 2.2, 2.4, 1.9, SLATE2, "Tile"); q4(p, x - .8, x + .8, H + 1.7, H + 2.8, .58, (1, .78, .48), "Win")
    t = text("VAUFAGNE", 1.25, .06, bold=.02).move(0, -3.5, H + .55); p.box(0, -3.42, H - .2, 9.6, .08, 1.5, (.055, .085, .16)); p.part(t, "Matte", PLAS); p.part(cyl((0, -.35, 5.15), .62, .22, "y", 16), "Matte", INK); p.part(cyl((0, -.47, 5.15), .54, .03, "y", 16), "Matte", PLAS); p.box(0, -.50, 5.15, .05, .02, .42, INK); p.box(.13, -.50, 5.12, .26, .02, .05, INK); return p


def lavoir():
    """The spring, under a roof of its own. It tastes of iron and is said to be good for something."""
    p = Prop(); p.box(0, 0, -1.5, 6.4, 4.2, 1.95, LIME, "Rock"); p.box(0, 0, .30, 5.6, 3.4, .20, (.035, .060, .055)); p.box(0, 0, .45, .9, .9, 1.35, LIME, "Rock"); p.part(sphere((0, 0, 2.05), .42, 10), "Matte", LIME)
    for s in (-1, 1):
        p.part(tube([(s * .45, 0, 1.4), (s * .9, 0, 1.45), (s * 1.05, 0, 1.1)], .06, 6), "Matte", (.32, .20, .07)); p.part(tube([(s * 1.05, 0, 1.1), (s * 1.12, 0, .45)], .045, 5), "Matte", (.60, .70, .72))
        for y in (-1.9, 1.9):
            p.box(s * 3.0, y, .3, .26, .26, 2.9, BEAM)
    q = Prop(); roof(q, 6.6, -2.1, 2.1, 3.2, 1.7, .5, 1.6, .3); p.g += q.g
    for k in range(12):
        u = k * math.pi / 6; p.part(sphere((3.5 * math.cos(u), 2.4 * math.sin(u), .55), .26, 5), "Matte", np.array(RED if k % 3 else (.80, .62, .70)) * .9)
    return p


def abribus():
    """The stop. Two sides, a bench, a timetable. Faces -y."""
    p = Prop(); p.box(0, 1.6, -1, 4.4, .16, 3.5, STONE, "Rock")
    for s in (-1, 1):
        p.box(s * 2.15, .9, -1, .16, 1.5, 3.5, STONE, "Rock")
    p.part(prism(np.array([(-.5, 2.45), (-.5, 2.58), (2.0, 3.35), (2.0, 3.2)]), "x", -2.6, 2.6), "Tile", SLATE); p.box(0, 1.3, .1, 3.6, .42, .08, (.33, .19, .09)); p.box(0, 1.3, -.4, 3.2, .1, .5, INK); q4(p, 1.0, 1.7, 1.2, 2.1, 1.50, PLAS); p.box(-3.2, -.1, 0, .09, .09, 3.1, INK); p.part(cyl((-3.2, -.16, 3.0), .42, .06, "y", 18), "Matte", (.78, .56, .04)); p.part(text("14", .50, .03, bold=.02).move(-3.2, -.23, 3.0), "Matte", INK); return p


def bus():
    """The 14. Cream over oxblood, built 1958, four minutes early. Length along x, door side -y."""
    p = Prop(); L, W, H = 9.6, 2.4, 2.75; side = rpoly([(-L / 2, .55, .35), (L / 2, .55, .35), (L / 2 + .02, 1.5, .5), (L / 2 - .35, H + .35, .9), (-L / 2 + .30, H + .35, .8)], 5); p.part(prism(clean(side), "y", -W / 2, W / 2), "Matte", (.80, .72, .53)); p.box(0, 0, .50, L + .03, W + .04, .72, OX); p.box(0, 0, 1.22, L + .04, W + .06, .06, (.60, .60, .58)); p.box(0, 0, H + .30, L * .70, W * .7, .10, (.80, .72, .53))
    for k in range(7):
        for y, b in ((-W / 2 - .015, False), (W / 2 + .015, True)):
            x = -3.85 + k * 1.18; q4(p, x - .50, x + .50, 1.52, 2.45, y, (.98, .82, .55) if k % 3 else (.10, .11, .13), "Win", back=b)
    q4(p, 4.05, 4.55, .62, 2.5, -W / 2 - .03, (.10, .11, .13), "Win")
    for s, x in ((1, L / 2 - .10), (-1, -L / 2 + .06)):
        side4(p, -.98, .98, 1.55, 2.45, x + s * .12, s, (.10, .11, .13), "Win"); side4(p, -.42, .42, 2.56, 2.90, x + s * .02, s, INK)
        for y in (-.8, .8):
            p.part(cyl((x + s * .14, y, .95), .14, .06, "x", 10), "Matte", (.85, .83, .74) if s > 0 else (.5, .04, .03))
    p.part(text("14", .34, .03, bold=.015).rot("z", 90).move(L / 2 + .01, 0, 2.70), "Matte", (.95, .80, .35))
    for x in (-3.0, 3.1):
        for y in (-W / 2 + .12, W / 2 - .12):
            p.part(cyl((x, y, .46), .46, .28, "y", 14), "Matte", INK); p.part(cyl((x, y + math.copysign(.10, y), .46), .24, .12, "y", 10), "Matte", (.62, .60, .55))
    return p


def friterie(c=(.72, .50, .06)):
    """Twice in beef dripping, the second time hotter. Faces -y."""
    p = Prop(); p.box(0, 1.15, .45, 5.2, 2.3, 2.2, PLAS); p.box(0, 1.15, .45, 5.24, 2.34, .5, c); p.box(0, 1.15, 2.65, 5.4, 2.5, .12, (.6, .6, .58)); q4(p, -2.1, 1.6, 1.25, 2.4, -.02, (1, .82, .50), "Win"); p.box(-.25, -.22, 1.15, 3.9, .44, .07, STEEL)
    for k in range(10):
        a, b = -2.4 + k * .43, -2.4 + (k + 1) * .43; P = [(a, -.02, 2.62), (b, -.02, 2.62), (b, -1.35, 2.25), (a, -1.35, 2.25)]; p.raw("Matte", P + P, [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)], np.tile((RED, PLAS)[k % 2], (8, 1)))
    p.box(0, .3, 2.75, 3.6, .10, .85, RED); p.part(text("FRITES", .74, .04, bold=.02).move(0, .23, 3.17), "Matte", (.95, .82, .30)); p.part(cyl((2.0, 1.4, 3.1), .14, 1.0, "z", 8), "Matte", STEEL)
    for x in (-1.5, 1.5):
        p.part(cyl((x, .3, .36), .36, .2, "y", 12), "Matte", INK)
    return p


def dolmen():
    """Four stones, five thousand years, one of the better corners."""
    p = Prop()
    for k, (x, y, s, r) in enumerate(((-1.7, 0, (.65, 1.1, 1.7), 0), (1.6, .2, (.6, 1.2, 1.75), 1), (0, 1.5, (1.2, .5, 1.65), 2), (0, .4, (2.9, 2.0, .55), 3))):
        g = rock(60 + r, s, (.40, .385, .36)).g[0]; p.g.append((g[0], g[1] + (x, y, 2.35 if k == 3 else .7), g[2], g[3], g[4]))
    return p


def vache(c=(.80, .79, .77), spot=(.13, .15, .19)):
    """Blanc-bleu. All of it is muscle. She has never been to a gymnasium."""
    p = Prop(); S = lambda x, y, z, r, k, sx=1, sy=1, sz=1: p.part(sphere((x, y, z), r, 8, sx=sx, sy=sy, sz=sz), "Matte", k); S(0, 0, 1.05, .58, c, 1.7, .85, .85); S(-.75, -.22, 1.08, .50, c); S(-.75, .22, 1.08, .50, c); S(.70, 0, 1.10, .50, c, 1, .95, 1.05); S(.10, .30, 1.25, .30, spot, 1.3, .8, .9); S(-.5, -.42, 1.25, .26, spot); S(1.22, 0, 1.28, .30, c, 1.3, .8, .9); S(1.60, 0, 1.12, .21, spot, 1.35, .85, .85)
    for x in (-.85, .70):
        for y in (-.27, .27):
            p.box(x, y, 0, .19, .19, .80, c)
    p.part(tube([(-1.22, 0, 1.35), (-1.36, 0, .6)], .035, 4), "Matte", c); p.box(1.30, -.30, 1.42, .08, .26, .12, spot); p.box(1.30, .30, 1.42, .08, .26, .12, spot); return p


def kayak(c):
    p = Prop(); n = 9; X = np.linspace(-1, 1, n); w = .34 * np.sqrt(np.maximum(1 - X ** 2, 0)); zt = .28 + .16 * X ** 4
    R = [[(x * 2.2, -b, z), (x * 2.2, 0, -.06), (x * 2.2, b, z), (x * 2.2, 0, z + .09)] for x, b, z in zip(X, w, zt)]
    for a, b in zip(R[:-1], R[1:]):
        for k in range(4):
            j = (k + 1) % 4; p.raw("Boat", [a[k], b[k], b[j], a[j]], [(0, 2, 1), (0, 3, 2)], np.tile(np.array(c) * (1 if k < 2 else 1.15), (4, 1)))
    p.g.append(("Boat", *[g for g in Prop().box(0, 0, .30, .9, .42, .09, INK).g[0][1:]])); return p


def rower(c, v):
    p = kayak(c); b = Prop(); b.box(-.1, 0, .30, .30, .42, .62, v); b.part(sphere((-.1, 0, 1.12), .14, 7), "Matte", (.45, .28, .19)); b.part(sphere((-.1, 0, 1.17), .15, 7, sz=.8), "Matte", v); b.part(tube([(.25, -1.05, .85), (.25, 1.05, .55)], .02, 4), "Matte", INK); p.g += [("Boat", *g[1:]) for g in b.g]; return p


def lampe():
    p = Prop(); p.part(cyl((0, 0, .25), .16, .5, "z", 8), "Matte", (.05, .07, .06)); p.part(cyl((0, 0, 1.9), .055, 3.4, "z", 6), "Matte", (.05, .07, .06)); p.part(cyl((0, 0, 3.85), .20, .46, "z", 6, r2=.13), "Emit", (1, .74, .42)); p.part(cyl((0, 0, 4.16), .26, .16, "z", 6, r2=.04), "Matte", (.05, .07, .06)); return p


def drapeau(cs):
    p = Prop(); p.part(cyl((0, 0, 3.4), .05, 7.6, "z", 6), "Matte", (.75, .75, .74))
    for k, c in enumerate(cs):
        p.box(.42 + k * .62, 0, 5.4, .62, .04, 1.55, c)
    return p


def haie(L=6., H=4.6, seed=3, lo=False):
    """A beech hedge as tall as a house, to keep the west out of the kitchen."""
    q = np.random.default_rng(seed); p = Prop(); V0, T0 = ico(0 if lo else 1)
    for k in range(5 if lo else 16):
        x = -L / 2 + L * ((k % (5 if lo else 8)) + .5) / (5 if lo else 8); z = H * (.5 if lo else .28 + .46 * (k // 8)); V = V0 * (1 + q.uniform(-.16, .16, (len(V0), 1))) * ((L / 8, .75, H * .55) if lo else (L / 9, .72, H * .30)); C = np.zeros((len(V), 3)); C[:, 0] = np.clip(.45 + .4 * V[:, 2] / H * 2, 0, 1); C[:, 1] = .75; p.raw("Leaf", V + (x, 0, z), T0, C)
    return p


def bois():
    """Beech, one metre, two winters old. Priced by the stère and by who is asking."""
    p = Prop()
    for k in range(4):
        for j in range(11 - (k % 2)):
            p.part(cyl((-2.2 + j * .43 + (k % 2) * .21, 0, .21 + k * .37), .205, 1.05, "y", 6), "Bark", np.array((.34, .31, .27)) * (1 + .12 * ((j * 7 + k * 3) % 5 - 2))); p.part(cyl((-2.2 + j * .43 + (k % 2) * .21, -.54, .21 + k * .37), .18, .02, "y", 6), "Matte", (.55, .40, .24))
    for s in (-1, 1):
        p.box(s * 2.55, 0, -.4, .12, .12, 2.3, BEAM)
    return p


def poteau():
    """Marks the path when there is no path to be seen."""
    p = Prop(); p.part(cyl((0, 0, .7), .09, 2.4, "z", 6), "Bark", (.24, .20, .16)); p.box(0, 0, 1.62, .20, .20, .16, (.80, .78, .72)); p.box(0, 0, 1.46, .20, .20, .16, RED); return p


def croix():
    p = Prop(); p.box(0, 0, -.5, 1.3, 1.3, 1.0, STONE2, "Rock"); p.box(0, 0, .5, .28, .24, 3.1, (.30, .29, .27)); p.box(0, 0, 2.6, 1.55, .24, .28, (.30, .29, .27)); p.box(0, -.13, 1.35, .52, .03, .62, (.52, .50, .46)); return p


def props():
    P = {}
    for i, (h, r, b) in enumerate(((21., 5.4, .30), (17., 4.6, .24), (24., 5.0, .40))):
        P[f"hetre{i}"] = hetre(h, r, 210 + i, 24, 1, b); P[f"hetre{i}_lo"] = hetre(h, r * 1.02, 220 + i, 8, 0, b); P.update({f"hetre{i}_far": fern(h, r, b)} if i == 1 else {})
    for i, (h, r) in enumerate(((9.5, 2.2), (6.8, 1.8))):
        P[f"bouleau{i}"] = bouleau(h, r, 230 + i); P[f"bouleau{i}_lo"] = bouleau(h, r * 1.05, 230 + i, True)
    P["solitaire"] = solitaire(7.5, 240); P["solitaire_lo"] = solitaire(7.5, 240, True); P["haie"] = haie(); P["haie_lo"] = haie(lo=True)
    P["molinie0"] = tuft(250); P["molinie1"] = tuft(251, 13, 1.15, .5, (.56, .40, .16)); P["fougere"] = fougere(252); P["bruyere"] = bruyere(253)
    P["roche0"] = rock(1, (1.7, 1.3, 1.0), (.47, .46, .43)); P["roche1"] = rock(4, (2.8, 2.0, 1.8), (.45, .44, .41)); P["roche2"] = rock(8, (.9, .8, .55), (.42, .41, .39)); P["ardoise0"] = rock(12, (1.6, 1.2, .7), (.13, .15, .18)); P["ardoise1"] = rock(15, (2.6, 1.6, 1.1), (.12, .14, .17))
    spec = [(9.4, 2, "colomb", dict(door=GRN)), (11.6, 3, "colomb", dict(shop=True)), (8.2, 3, "slate", dict(door=BLU)), (10.4, 2, "stone", dict(door=OX)), (13.2, 3, "stone", dict(shop=True, door=GRN)), (9.0, 3, "colomb", dict(door=BLU, sill=(.78, .60, .68)))]
    for i, (w, f, k, o) in enumerate(spec):
        P[f"maison{i}"] = maison(w, f, 260 + i, kind=k, **o); P[f"maison{i}_lo"] = maison(w, f, 260 + i, kind=k, lo=True, **o)
    for n, f in dict(eglise=eglise, moulin=moulin, roue=roue, chateau=chateau, baraque=baraque, signal=signal, halle=halle, lavoir=lavoir, abribus=abribus, bus=bus, dolmen=dolmen, vache0=vache, lampe=lampe, bois=bois, poteau=poteau, croix=croix, friterie0=friterie).items():
        P[n] = f()
    P["friterie1"] = friterie(BLU); P["vache1"] = vache((.30, .33, .38), (.80, .79, .77)); P["kayak0"] = rower((.70, .06, .04), (.80, .62, .05)); P["kayak1"] = rower((.82, .58, .04), (.05, .20, .45)); P["kayak2"] = kayak((.06, .30, .55)); P["drapeau0"] = drapeau(((.02, .02, .02), (.85, .62, .03), (.62, .03, .04))); P["drapeau1"] = drapeau(((.055, .085, .16), (.80, .79, .75), (.055, .085, .16)))
    return P
