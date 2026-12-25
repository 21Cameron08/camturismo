"""Scenery for Stillwald: trees under snow, chalets, church, grand hotel, mountain railway, cable car, things people do in the cold. Same rules as props.py.

Vertex colour of "Fir": r = how readily snow lies here, g = how light the needles are. The shader does the rest.
"""
import math
import numpy as np
from kit.core import *
from tracks.props import Prop, grandstand, rock, STEEL, WHITE, INK, GLASS
from tracks.coast_props import q4, side4

SNOW, SNOW2 = (.74, .79, .86), (.62, .69, .80)
TIMBER, DARK, PLASTER, STONE = (.235, .125, .062), (.105, .058, .032), (.80, .78, .72), (.36, .35, .34)
RED, GRN, BLU = (.52, .045, .035), (.045, .15, .085), (.06, .15, .30)


def tanne(h, r, layers, spikes, seed, plain=False):
    """A spruce that has been standing in the snow since November."""
    q = np.random.default_rng(seed); p = Prop(); a = np.linspace(0, 2 * np.pi, 6)[:-1]
    if not plain:
        p.raw("Bark", [(math.cos(t) * .19 * h / 15, math.sin(t) * .19 * h / 15, -.8) for t in a] + [(0, 0, h * .5)], [(i, (i + 1) % 5, 5) for i in range(5)], np.tile((.085, .060, .045), (6, 1)))
    lean = q.uniform(-.015, .015, 2)
    for k in range(layers):
        f = k / (layers - 1); z0 = h * (.075 + .86 * f ** .94); R = r * (1 - f) ** .74 + .14; dz = h * (.155 - .065 * f) * (1.8 if plain else 1); m = spikes * 2; ph = q.uniform(0, 6.28)
        an = ph + np.arange(m) * 2 * np.pi / m + q.normal(0, .06, m); tip = np.arange(m) % 2 == 0
        rad = np.where(tip, 1, .84 if plain else .60) * R * q.uniform(.80, 1.12, m); droop = np.where(tip, -.30, -.02) * R * q.uniform(.7, 1.3, m)
        V = np.vstack([[[lean[0] * z0, lean[1] * z0, z0 + dz * 1.05]], np.c_[rad * np.cos(an) + lean[0] * z0, rad * np.sin(an) + lean[1] * z0, z0 + droop]])
        load = q.uniform(.80, 1.12, m); C = np.zeros((m + 1, 3)); C[0] = (1.0, .35, f); C[1:, 0] = np.where(tip, .86 if plain else .92, .42 if plain else .30) * load; C[1:, 1] = np.where(tip, .85, .30); C[1:, 2] = f
        p.raw("Fir", V, [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)], np.clip(C, 0, 1))
    return p


def rime(h, r, seed, n=16, sub=1):
    """Birch and larch with every twig frosted."""
    import bmesh
    q = np.random.default_rng(seed); p = Prop(); p.part(tube([(0, 0, -.6), (.05 * h * q.uniform(-1, 1), 0, h * .5), (0, 0, h * .86)], .13 * h / 10, 4 if sub == 0 else 5), "Bark", (.20, .185, .175))
    if sub:
        for k in range(7):
            u = k * 2.4 + q.uniform(-.3, .3); z = h * (.34 + .07 * k); p.part(tube([(0, 0, z), (r * .62 * math.cos(u), r * .62 * math.sin(u), z + r * .55)], .045 * h / 10, 3), "Bark", (.23, .22, .215))
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
        s = r * q.uniform(.30, .46) * (1 if sub else 1.5); V = V * (1 + q.uniform(-.34, .34, (len(V), 1))) * s; f = (k + .5) / n; u = k * 2.4; d = r * ((.76 if k % 3 else .20) if sub else .46) * math.sin(math.pi * (.10 + .84 * f)); C = np.zeros((len(V), 3)); C[:, 0] = .62 + .25 * (V[:, 2] / s); C[:, 1] = .5; C[:, 2] = .4 + .5 * f
        p.raw("Rime", V + [d * math.cos(u), d * math.sin(u), h * (.32 + .62 * f)], T, np.clip(C, 0, 1))
    return p


def mound(seed, s=(1.2, 1.0, .62)):
    """Something small under the snow. Nobody has looked."""
    import bmesh
    q = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    V = V * (1 + .16 * np.sin(V[:, :1] * 3 + seed) + .10 * np.cos(V[:, 1:2] * 4 + seed)) * s; V[:, 2] = np.maximum(V[:, 2], -.2); p = Prop(); p.raw("Matte", V, T, np.array(SNOW) * (.86 + .14 * np.clip(V[:, 2:] / s[2], 0, 1)))
    for k in range(5):
        u = q.uniform(0, 6.28); p.part(tube([(.5 * math.cos(u), .5 * math.sin(u), .2), (.8 * math.cos(u), .8 * math.sin(u), s[2] + q.uniform(.25, .6))], .018, 3), "Bark", (.12, .07, .04))
    return p


def snowrock(seed, s):
    p = rock(seed, s, (.215, .22, .235)); g = p.g[0]; V, T, C = g[1], g[2], g[3].copy(); f = V[T]; n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    top = np.repeat(n[:, 2] > .52, 3); C[top] = SNOW; p.g[0] = (g[0], V, T, C, g[4]); return p


def slab(p, prof, axis, a, b, c=SNOW, mat="Matte"):
    return p.part(prism(np.array(prof), axis, a, b), mat, c)


def gable(p, w, y0, y1, z, rise, over=1.3, snow=.46, front=1.7, back=1.0, c=DARK):
    """Broad low roof, ridge along y, with a winter's snow on it and icicles along the eaves."""
    a = w / 2 + over; k = rise / (w / 2); e = z - k * over; n = 7; t = .20
    slab(p, [(-a, e), (0, z + rise), (a, e), (a, e + t), (0, z + rise + t), (-a, e + t)], "y", y0 - front, y1 + back, c)
    xs = np.linspace(-1, 1, 2 * n + 1); top = [(x * (a + .10), e + (1 - abs(x)) * (z + rise - e) + t + snow * (1 - abs(x) ** 9 * .75) + .10 * (1 - abs(x))) for x in xs]
    slab(p, [(-a - .10, e + t * .7)] + top + [(a + .10, e + t * .7), (0, z + rise + t * .8)], "y", y0 - front - .12, y1 + back + .12)


def icicles(p, w, y0, y1, z, rise, seed, over=1.3, front=1.7, back=1.0):
    q = np.random.default_rng(seed); a = w / 2 + over; e = z - rise / (w / 2) * over + .04
    for s in (-1, 1):
        for y in np.arange(y0 - front + .2, y1 + back, .42):
            h = q.uniform(.12, .75) ** 1.4; r = .035 + h * .03; x = s * (a + .02); p.raw("Matte", [(x - r, y - r, e), (x + r, y - r, e), (x, y + r, e), (x, y, e - h)], [(0, 3, 1), (1, 3, 2), (2, 3, 0)], np.tile((.66, .76, .86), (4, 1)))
    for u in np.linspace(-.96, .96, max(6, int(w))):  # along the front verge
        x = u * a; h = q.uniform(.1, .5); zz = e + (1 - abs(u)) * (z + rise - e); p.raw("Matte", [(x - .04, y0 - front, zz), (x + .04, y0 - front, zz), (x, y0 - front + .06, zz), (x, y0 - front, zz - h)], [(0, 3, 1), (1, 3, 2), (2, 3, 0)], np.tile((.66, .76, .86), (4, 1)))


def window(p, x, z, w, h, y, shut, lit, lo=False, back=False):
    s = 1 if back else -1
    if lo:
        q4(p, x - w * .95, x + w * .95, z, z + h, y, np.array(shut) * .8, back=back); q4(p, x - w * .5, x + w * .5, z, z + h, y + s * .03, lit, "Win", back=back); return
    q4(p, x - w * .5 - .07, x + w * .5 + .07, z - .09, z + h + .09, y + s * .02, (.80, .76, .66), back=back); q4(p, x - w * .5, x + w * .5, z, z + h, y + s * .035, lit, "Win", back=back)
    q4(p, x - .025, x + .025, z, z + h, y + s * .045, (.80, .76, .66), back=back); q4(p, x - w * .5, x + w * .5, z + h * .60, z + h * .60 + .045, y + s * .045, (.80, .76, .66), back=back)
    for d in (-1, 1):
        a, b = sorted((x + d * (w * .5 + .08), x + d * (w + .06))); q4(p, a, b, z - .04, z + h + .04, y + s * .05, shut, back=back)
        c = np.array((.80, .78, .70)) if sum(shut) < .5 else np.array(shut) * .5; m = (a + b) / 2; q4(p, m - .05, m + .05, z + h * .72, z + h * .72 + .12, y + s * .06, c, back=back)  # the little heart, seen from a moving car
    q4(p, x - w * .5 - .1, x + w * .5 + .1, z - .16, z - .02, y + s * .13, SNOW, back=back)


LITS = [(1, .72, .38), (1, .64, .30), (1, .80, .50), (.10, .10, .11), (.10, .10, .11)]


def chalet(w, floors, seed, d=11.5, shut=GRN, plaster=1, lo=False, shop=False):
    """Gable to the front. A white ground floor, and above it wood that has been going brown since 1790."""
    q = np.random.default_rng(seed); p = Prop(); fh = 2.75; H = .6 + fh * floors; hx = w / 2; rise = w * .21; y1 = d
    p.box(0, d / 2, -7, w - .3, d - .3, 7.6 + fh * plaster, PLASTER); prof = [(-hx, .6 + fh * plaster), (hx, .6 + fh * plaster), (hx, H), (0, H + rise), (-hx, H)]
    slab(p, prof, "y", 0, d, (1, 1, 1), "Paint")
    if not lo:
        p.box(0, d / 2, -7, w + .1, d + .1, 7.35, STONE)
        for f in range(plaster, floors):
            p.box(0, -.04, .6 + fh * f - .08, w + .16, .12, .24, (.62, .62, .62), "Paint")
        for z in np.arange(.6 + fh * plaster + .5, H + rise - .5, .55):  # the logs
            x = hx if z < H else hx * (1 - (z - H) / rise)
            for s, yy in ((-1, -.012), (1, d + .012)):
                q4(p, -x + .05, x - .05, z, z + .035, yy, np.array(TIMBER) * .32, back=s > 0)
    n = max(2, int(round(w / 3.1))); xs = (np.arange(n) - (n - 1) / 2) * (w - 1.2) / n
    for f in range(floors):
        z = 1.35 + fh * f
        for i, x in enumerate(xs):
            if f == 0 and i == n // 2:
                q4(p, x - .60, x + .60, .55, 2.75, -.06, (.10, .05, .028)); q4(p, x - .32, x + .32, 1.7, 2.5, -.08, (1, .72, .38), "Win"); continue
            if shop and f == 0:
                q4(p, x - 1.25, x + 1.25, .95, 2.75, -.06, (1, .80, .50), "Win"); continue
            window(p, x, z, 1.05, 1.22, 0., shut, LITS[int(q.integers(0, 5))], lo); window(p, x, z, 1.05, 1.22, d, shut, LITS[int(q.integers(0, 5))], True, True)
        for s in (-1, 1):
            for y in (d * .30, d * .68):
                if f or q.random() < .5:
                    side4(p, y - .9, y + .9, z, z + 1.2, s * (hx + .03), s, np.array(shut) * .8); side4(p, y - .5, y + .5, z, z + 1.2, s * (hx + .06), s, LITS[int(q.integers(0, 5))], "Win")
    if w > 9:  # a window under the ridge
        window(p, 0, H + .15, .8, 1.0, 0., shut, LITS[int(q.integers(0, 5))], lo)
    gable(p, w, 0, d, H, rise, c=DARK)
    if lo:
        return p
    icicles(p, w, 0, d, H, rise, seed)
    for f in range(plaster, floors):  # balconies, each board cut by somebody with a long winter ahead
        z = .6 + fh * f; b = hx + (.7 if f == floors - 1 else .1); p.box(0, -.62, z - .14, b * 2, 1.25, .14, DARK); p.box(0, -1.20, z + .86, b * 2, .10, .10, DARK); p.box(0, -1.20, z + .96, b * 2 + .05, .20, .13, SNOW)
        m = int(b * 2 / .34)
        for k in range(m):
            p.box(-b + (k + .5) * b * 2 / m, -1.21, z, b * 2 / m * .66, .04, .86, (.80, .80, .80), "Paint")
        for x in (-b + .1, b - .1):
            p.box(x, -1.18, z, .14, .14, fh - .1 if f < floors - 1 else 1.5, DARK)
    for s in (-1, 1):  # brackets under the eaves, a wood pile against the wall
        p.part(tube([(s * hx, .3, H - 1.3), (s * (hx + 1.1), .3, H - .45)], .09, 4), "Matte", DARK); p.part(tube([(s * hx, d - .3, H - 1.3), (s * (hx + 1.1), d - .3, H - .45)], .09, 4), "Matte", DARK)
    s = 1 if seed % 2 else -1; p.box(s * (hx + .45), d * .55, -.2, .8, 4.2, 1.7, (.40, .27, .15)); p.box(s * (hx + .45), d * .55, 1.5, .95, 4.4, .22, SNOW)
    for k in range(18):
        p.part(cyl((s * (hx + .87), d * .55 - 1.9 + (k % 9) * .46, .3 + (k // 9) * .62), .20, .06, "x", 6), "Matte", (.52, .37, .21))
    x = q.uniform(.12, .22) * w * s; p.box(x, d * .55, H + .5, .8, .8, rise + 1.1, (.55, .52, .47)); p.box(x, d * .55, H + rise + 1.6, 1.0, 1.0, .12, STONE); p.box(x, d * .55, H + rise + 1.72, 1.0, 1.0, .30, SNOW)
    return p


def stadel(lo=False):
    """Hay barn on stone mushrooms, so that the mice can see it and not get in."""
    p = Prop(); w, d, z = 5.4, 5.6, 1.35
    for x in (-2.1, 2.1):
        for y in (.7, 4.9):
            p.box(x, y, -2, .34, .34, 2.95, DARK); p.part(cyl((x, y, 1.0), .52, .14, "z", 8), "Matte", STONE)
    slab(p, [(-w / 2, z), (w / 2, z), (w / 2, z + 3.0), (0, z + 4.2), (-w / 2, z + 3.0)], "y", 0, d, (.70, .70, .70), "Paint"); gable(p, w, 0, d, z + 3.0, 1.2, .8, .55, .9, .7)
    if not lo:
        for k in np.arange(z + .4, z + 3.6, .42):
            x = w / 2 if k < z + 3 else w / 2 * (1 - (k - z - 3) / 1.2); q4(p, -x, x, k, k + .05, -.012, np.array(DARK) * .6)
        q4(p, -.6, .6, z + .1, z + 1.9, -.03, np.array(DARK) * .8); icicles(p, w, 0, d, z + 3.0, 1.2, 9, .8, .9, .7)
    return p


def dial(p, x, y, z, r, ax="y", s=-1, hour=8, minute=57):
    """Clock face, ink on white, on a wall that faces s along the axis."""
    P = (lambda a, b, o: (x + a * -s * (1 if s < 0 else 1) if False else x + (a if s < 0 else -a), y + s * o, z + b)) if ax == "y" else (lambda a, b, o: (x + s * o, y + (a if s > 0 else -a), z + b))
    t = np.linspace(0, 2 * np.pi, 25)[:-1]
    for rr, c, o in ((r * 1.10, (.55, .38, .10), .03), (r, (.86, .85, .80), .06)):
        p.raw("Matte", [P(0, 0, o)] + [P(rr * math.cos(u), rr * math.sin(u), o) for u in t], [(0, 1 + k, 1 + (k + 1) % 24) for k in range(24)], np.tile(c, (25, 1)))

    def hand(a, l0, l1, w, o, c=(.03, .032, .04)):
        u = np.array((math.sin(a), math.cos(a))); v = np.array((u[1], -u[0])) * w; p.quad([P(*(u * l0 - v), o), P(*(u * l0 + v), o), P(*(u * l1 + v * .7), o), P(*(u * l1 - v * .7), o)], "Matte", c=c); p.quad([P(*(u * l0 + v), o), P(*(u * l0 - v), o), P(*(u * l1 - v * .7), o), P(*(u * l1 + v * .7), o)], "Matte", c=c)
    for k in range(12):
        hand(k * math.pi / 6, r * .80, r * .95, r * .035, .08)
    hand((hour + minute / 60) * math.pi / 6, -r * .12, r * .55, r * .05, .10); hand(minute * math.pi / 30, -r * .15, r * .84, r * .032, .11)


def kirche():
    """St. Agatha: white walls, one tower, four clocks. All four agree."""
    p = Prop(); W, D, H = 11., 21., 7.5; p.box(0, D / 2 + 4, -8, W, D, H + 8, PLASTER); gable(p, W, 4, D + 4, H, 5.6, .7, .42, .3, .6, (.13, .12, .12)); slab(p, [(-W / 2, H), (W / 2, H), (0, H + 5.6)], "y", 4.02, D + 3.98, PLASTER)
    for y in np.arange(7.5, D + 2, 4.2):
        for s in (-1, 1):
            side4(p, y - .55, y + .55, 2.4, 5.6, s * (W / 2 + .03), s, (.62, .58, .50)); side4(p, y - .38, y + .38, 2.6, 5.4, s * (W / 2 + .05), s, (1, .70, .36), "Win")
    T, h = 5.6, 21.; p.box(0, 2, -8, T, T, h + 8, PLASTER); p.box(0, 2, -8, T + .5, T + .5, 9.2, STONE)
    for z in (7.2, 14.0, h - .25):
        p.box(0, 2, z, T + .35, T + .35, .28, (.60, .56, .48))
    for ax, s in (("y", -1), ("y", 1), ("x", -1), ("x", 1)):
        x, y = (0, 2 + s * T / 2) if ax == "y" else (s * T / 2, 2); dial(p, x, y, 16.6, 1.85, ax, s)
        for o in (-1.1, 1.1):
            (q4(p, o - .5, o + .5, 18.9, 20.5, y + s * .03, (.05, .05, .06), back=s > 0) if ax == "y" else side4(p, y + o - .5, y + o + .5, 18.9, 20.5, x + s * .03, s, (.05, .05, .06)))
    n = 8; a = np.linspace(0, 2 * np.pi, n + 1)[:-1] + np.pi / 8  # the needle, with snow on the weather side
    ring = lambda r, z: [(r * math.cos(u), 2 + r * math.sin(u), z) for u in a]; R = [ring(4.35, h), ring(2.7, h + 2.6), ring(1.5, h + 8.5), ring(.05, h + 19.)]
    for i in range(3):
        for k in range(n):
            j = (k + 1) % n; c = np.array(SNOW) if math.sin((a[k] + a[k] + np.pi / 4) / 2) > .35 and i < 2 else np.array((.30, .055, .045)) * (1 + .1 * (k % 2)); p.raw("Matte", [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], [(0, 1, 2), (0, 2, 3)], np.tile(c, (4, 1)))
    p.raw("Matte", R[0] + [(0, 2, h)], [((k + 1) % n, k, n) for k in range(n)], np.tile((.3, .29, .27), (n + 1, 1))); p.part(sphere((0, 2, h + 19.1), .34, 8), "Matte", (.80, .55, .12)); p.box(0, 2, h + 19.3, .10, .10, 1.8, (.80, .55, .12)); p.box(0, 2, h + 20.3, .9, .10, .10, (.80, .55, .12))
    q4(p, -1.1, 1.1, .2, 3.4, 2 - T / 2 - .30, (.17, .085, .04)); q4(p, -.03, .03, .2, 3.4, 2 - T / 2 - .32, (.05, .03, .02))
    return p


def hotel():
    """Grand Hotel Zeigerhorn: 1887, 112 rooms, every one of them with the view."""
    p = Prop(); W, D, F, fh = 48., 15., 4, 3.5; H = 1.2 + F * fh; C1, C2 = (.80, .66, .44), (.86, .83, .75); hx = W / 2
    p.box(0, D / 2, -6, W, D, H + 6, C1); p.box(0, D / 2, -6, W + .3, D + .3, 7.2, STONE); p.box(0, D / 2, H, W + 1.2, D + 1.2, .5, C2)
    pr = [(-.4, H + .5), (D + .4, H + .5), (D - 2.6, H + 4.4), (2.6, H + 4.4)]; slab(p, pr, "x", -hx - .2, hx + .2, (.17, .19, .21)); slab(p, [(1.0, H + 2.55), (2.4, H + 4.55), (D - 2.4, H + 4.55), (D - 1.0, H + 2.55), (D - 2.3, H + 5.0), (2.3, H + 5.0)], "x", -hx - .25, hx + .25)
    for i in range(17):
        x = (i - 8) * 2.72
        for f in range(F):
            z = 1.2 + f * fh + .75; hh = 2.1 if f < 3 else 1.6
            if abs(i - 8) < 1 and f == 0:
                continue
            q4(p, x - .72, x + .72, z - .16, z + hh + .22, -.03, C2); q4(p, x - .52, x + .52, z, z + hh, -.05, LITS[(i * 7 + f * 5) % 5], "Win"); q4(p, x - .025, x + .025, z, z + hh, -.06, C2); q4(p, x - .52, x + .52, z, z + hh, D + .03, LITS[(i * 3 + f) % 5], "Win", back=True)
            if f in (1, 2) and i % 2 == 0:
                p.box(x, -.55, z - .32, 2.3, 1.1, .14, C2); p.box(x, -1.07, z + .62, 2.3, .06, .07, INK); p.box(x, -1.07, z + .69, 2.34, .14, .10, SNOW)
                for k in range(11):
                    p.box(x - 1.1 + k * .22, -1.07, z - .2, .025, .025, .85, INK)
        if i % 2 == 0:  # dormers
            p.box(x, 1.5, H + .5, 1.5, 2.2, 2.0, C2); q4(p, x - .5, x + .5, H + .9, H + 2.2, .38, (1, .72, .38), "Win"); slab(p, [(x - 1.0, H + 2.45), (x + 1.0, H + 2.45), (x, H + 3.35)], "y", .2, 3.4, SNOW)
    for s in (-1, 1):  # the turrets
        x = s * (hx - .5); p.part(cyl((x, 1.2, H / 2 - 1.5), 3.6, H + 6.5, "z", 14), "Matte", C2); z = H + 1.75; p.part(cyl((x, 1.2, z + .15), 3.95, .4, "z", 14), "Matte", (.60, .52, .38)); p.part(cyl((x, 1.2, z + 3.6), 3.9, 6.6, "z", 14, r2=.05), "Matte", (.17, .19, .21)); p.part(cyl((x, 1.2, z + 5.0), 2.55, 4.3, "z", 14, r2=.06), "Matte", SNOW); p.box(x, 1.2, z + 6.9, .08, .08, 2.6, INK); q4(p, x + .05, x + 1.5, z + 8.4, z + 9.3, 1.2, RED); q4(p, x + .05, x + 1.5, z + 8.4, z + 9.3, 1.21, RED, back=True)
        for f in range(F):
            for u in (-.75, 0, .75):
                a = -math.pi / 2 + u; c, sn = math.cos(a), math.sin(a); o = np.array((x + 3.64 * c, 1.2 + 3.64 * sn)); t = np.array((-sn, c)) * .48; z0 = 1.2 + f * fh + .75; p.quad([(*(o - t), z0), (*(o + t), z0), (*(o + t), z0 + 1.9), (*(o - t), z0 + 1.9)], "Win", c=LITS[(f + int(u * 4)) % 5])
    slab(p, [(-6.4, H + .4), (6.4, H + .4), (6.4, H + 1.4), (0, H + 5.6), (-6.4, H + 1.4)], "y", -.5, 2.5, C1); slab(p, [(-6.9, H + 1.3), (0, H + 5.9), (6.9, H + 1.3), (6.9, H + 1.75), (0, H + 6.4), (-6.9, H + 1.75)], "y", -.8, 2.8, SNOW); dial(p, 0, -.5, H + 2.5, 1.45)
    p.box(0, -2.4, 4.4, 9, 5.0, .3, C2); p.box(0, -2.4, 4.7, 9.2, 5.2, .42, SNOW)
    for x in (-4, -1.6, 1.6, 4):
        p.part(cyl((x, -4.5, 1.9), .22, 5.0, "z", 8), "Matte", C2)
    q4(p, -1.5, 1.5, .4, 3.6, -.12, (1, .78, .46), "Win"); q4(p, -.05, .05, .4, 3.6, -.14, DARK); p.box(0, -2.4, -2, 10, 5.6, 2.3, (.56, .54, .50)); return p


def sitz():
    """The grandstand, in timber, with a blanket on every seat."""
    p = grandstand(); old = {(.52, .52, .50): (.30, .185, .10), (.42, .44, .46): (.20, .115, .06), (.05, .11, .30): (.50, .045, .035), (.80, .80, .78): (.42, .29, .17), (.86, .86, .84): (.22, .125, .065)}
    g = []
    for m, V, T, C, U in p.g:
        k = tuple(np.round(C[0], 2)); g.append((m, V, T, np.tile(old.get(k, k), (len(V), 1)), U))
    p.g = g; H, D = 1.6 + 10 * .46 + 4.6, 10 * .85 + .3; slab(p, [(-1.75, H + .52), (-1.85, H + .80), (-1.5, H + 1.02), (D + .5, H + .34), (D + .9, H - .16)], "x", -18.8, 18.8); return p


def sagi():
    """The sawmill: open sides, one blade, a great deal of tomorrow's furniture."""
    p = Prop(); L, d = 22., 9.
    for x in np.linspace(-L / 2 + .3, L / 2 - .3, 6):
        for y in (.2, d - .2):
            p.box(x, y, -4, .36, .36, 8.4, TIMBER)
    p.box(0, d / 2, -4, L, d, 4.25, (.44, .33, .21)); p.box(-L / 2 + 3.4, d / 2, 0, 6.6, d - .6, 4.4, (.75, .75, .75), "Paint"); q4(p, -L / 2 + 1.2, -L / 2 + 5.4, .3, 3.2, .26, DARK)
    k = 3.0 / (d / 2); a = d / 2 + 1.0; m = d / 2; e = 4.4 - k; slab(p, [(m - a, e), (m, 7.4), (m + a, e), (m + a, e + .2), (m, 7.6), (m - a, e + .2)], "x", -L / 2 - 1, L / 2 + 1, DARK); slab(p, [(m - a - .1, e + .12), (m - a, e + .5), (m - 1, 7.55), (m, 8.15), (m + 1, 7.55), (m + a, e + .5), (m + a + .1, e + .12), (m, 7.5)], "x", -L / 2 - 1.1, L / 2 + 1.1)
    p.box(3, 4, .25, 9, 1.0, .85, (.28, .29, .30)); p.part(cyl((3, 4, 1.35), .85, .04, "y", 18), "Matte", (.60, .62, .64)); p.part(cyl((5.6, 4.0, 1.5), .38, 5.5, "x", 9), "Matte", (.46, .30, .17))
    for k_ in range(4):
        p.box(1 + k_ * 2.6, 7.6, .25, 2.2, 1.4, 1.1 + .3 * (k_ % 2), (.60, .44, .26))
    return p


def logs():
    p = Prop(); q = np.random.default_rng(3); n = 0
    for r, m in enumerate((7, 6, 5, 4)):
        for k in range(m):
            y = (k - (m - 1) / 2) * .74; ra = q.uniform(.31, .37); L = q.uniform(5.6, 6.2); p.part(cyl((q.uniform(-.2, .2), y, .36 + r * .64), ra, L, "x", 7), "Matte", np.array((.20, .125, .075)) * q.uniform(.8, 1.2)); n += 1
            for s in (-1, 1):
                p.part(cyl((s * (L / 2 + .01), y, .36 + r * .64), ra * .9, .03, "x", 7), "Matte", (.60, .43, .25))
    slab(p, [(-1.6, 2.45), (-1.2, 2.86), (0, 2.98), (1.2, 2.86), (1.6, 2.45)], "x", -2.9, 2.9); return p


def huette():
    """Hot wine, hot cheese, and a queue."""
    p = Prop(); p.box(0, 1.2, 0, 3.4, 2.4, 1.0, TIMBER); p.box(0, 2.3, 1.0, 3.4, .12, 1.3, TIMBER)
    for x in (-1.6, 1.6):
        p.box(x, .1, 1, .12, .12, 1.3, DARK); p.box(x, 1.25, 1.0, .12, 2.2, 1.3, TIMBER)
    q4(p, -1.5, 1.5, 1.05, 2.25, 2.2, (1, .74, .40), "Win"); p.box(0, -.12, 1.0, 3.6, .5, .07, (.46, .32, .19)); slab(p, [(-.75, 2.25), (2.7, 2.25), (2.7, 2.4), (1.0, 3.25), (-.75, 2.4)], "x", -1.95, 1.95, DARK); slab(p, [(-.85, 2.36), (1.0, 3.2), (2.8, 2.36), (2.7, 2.72), (1.0, 3.58), (-.75, 2.72)], "x", -2.05, 2.05)
    for k in range(9):
        p.box(-1.8 + k * .45, -.80, 2.12, .09, .09, .11, (1, .62, .24), "Emit")
    for x in (-.9, -.2, .7):
        p.part(cyl((x, .15, 1.2), .15, .26, "z", 8), "Matte", (.55, .30, .12))
    return p


def talstation():
    """Cable car station: concrete, glass, and a wheel that turns for reasons of its own."""
    p = Prop(); p.box(0, 5, -4, 13, 10, 4.6, STONE); p.box(-4.5, 5, .6, 4, 10, 6.4, PLASTER); q4(p, -6, -3, 1.4, 5.4, -.03, (1, .80, .52), "Win"); p.box(5.9, 5, .6, .7, 10, 6.4, PLASTER); p.box(2, 9.7, .6, 8, .5, 6.4, PLASTER); slab(p, [(-1.6, 7.6), (10.6, 6.9), (10.6, 7.2), (-1.6, 7.9)], "x", -7.2, 7.2, (.46, .07, .05)); slab(p, [(-1.7, 7.85), (10.7, 7.15), (10.6, 7.6), (-1.5, 8.35)], "x", -7.3, 7.3); p.part(cyl((2, 5.5, 6.4), 1.9, .25, "z", 20), "Matte", (.70, .55, .10)); return p


def mast(h=17.):
    p = Prop(); c = (.38, .40, .42); p.part(cyl((0, 0, h / 2 - 1), .46, h + 2, "z", 9, r2=.28), "Matte", c); p.box(0, 0, h - .1, .5, 5.6, .35, c); p.box(0, 0, h + .25, .54, 5.7, .22, SNOW)
    for s in (-1, 1):
        p.box(0, s * 2.5, h - .55, 2.4, .16, .28, (.62, .10, .06))
        for k in (-.9, -.3, .3, .9):
            p.part(cyl((k, s * 2.5, h - .70), .19, .12, "y", 8), "Matte", INK)
    return p


def gondel():
    """Hangs from z = 0. Seats six, or four and their skis."""
    p = Prop(); p.part(tube([(0, 0, .1), (0, 0, -1.2)], .055, 5), "Matte", (.4, .42, .44)); p.box(0, 0, -.05, .9, .16, .22, (.4, .42, .44)); p.part(bevel(box(0, 0, -2.25, 2.3, 1.9, 2.0), .28, 2), "Matte", (.62, .045, .035))
    for s in (-1, 1):
        q4(p, -.95, .95, -2.35, -1.55, s * .965, (.10, .13, .16), "Glassy", back=s > 0); side4(p, -.75, .75, -2.35, -1.55, s * 1.165, s, (.10, .13, .16), "Glassy")
    p.part(bevel(box(0, 0, -1.22, 2.1, 1.7, .16), .07, 2), "Matte", SNOW); q4(p, -.42, .42, -2.95, -2.55, -.97, (.86, .85, .80)); return p


def lok():
    """Runs on time. x is forwards, z = 0 is the rail."""
    p = Prop(); c, w = (.56, .040, .032), (.86, .83, .74); p.part(bevel(box(0, 0, 1.95, 13.4, 2.64, 2.5), .16, 2), "Matte", c); p.box(0, 0, .35, 12.6, 2.2, .55, INK); p.box(0, 0, 3.15, 12.4, 2.3, .28, (.55, .57, .58))
    for s in (-1, 1):
        q4(p, -6.5, 6.5, 1.15, 1.32, s * 1.335, w, back=s > 0)
        for x in (-5.4, 5.4):
            q4(p, x - .5, x + .5, 2.05, 2.85, s * 1.335, (1, .78, .5), "Win", back=s > 0)
        for x in (-2.7, -.9, .9, 2.7):
            q4(p, x - .6, x + .6, 1.75, 2.7, s * 1.335, (.30, .31, .32), back=s > 0)
            for k in range(5):
                q4(p, x - .55, x + .55, 1.82 + k * .18, 1.88 + k * .18, s * 1.345, INK, back=s > 0)
        side4(p, -1.05, 1.05, 2.0, 2.85, s * 6.72, s, (.08, .10, .12), "Glassy"); side4(p, -1.2, 1.2, 1.15, 1.32, s * 6.715, s, w)
        for y in (-.85, .85):
            p.part(sphere((s * 6.7, y, 1.0), .15, 7), "Emit", (1, .92, .72))
        p.box(s * 6.9, 0, .1, .5, 2.7, .75, (.70, .30, .04))  # the plough
    for x in (-4.6, -3.0, 3.0, 4.6):
        for s in (-1, 1):
            p.part(cyl((x, s * .85, .42), .44, .16, "y", 10), "Matte", (.10, .10, .11))
    p.part(tube([(-1.2, 0, 3.4), (.4, 0, 4.2), (-.7, 0, 5.0)], .05, 4), "Matte", INK); p.box(-.7, 0, 5.0, .16, 1.9, .06, INK); return p


def wagen():
    p = Prop(); c, w = (.56, .040, .032), (.86, .83, .74); p.part(bevel(box(0, 0, 1.95, 15.2, 2.60, 2.5), .16, 2), "Matte", c); p.box(0, 0, .45, 14.2, 2.0, .4, INK); p.box(0, 0, 3.16, 14.6, 2.3, .22, (.62, .65, .68))
    for s in (-1, 1):
        q4(p, -7.4, 7.4, 1.15, 1.32, s * 1.315, w, back=s > 0); q4(p, -7.4, 7.4, 2.82, 2.92, s * 1.315, w, back=s > 0)
        for k in range(8):
            x = (k - 3.5) * 1.72; q4(p, x - .66, x + .66, 1.72, 2.68, s * 1.325, (1, .80, .52), "Win", back=s > 0)
    for x in (-5.4, -4.0, 4.0, 5.4):
        for s in (-1, 1):
            p.part(cyl((x, s * .85, .38), .38, .16, "y", 9), "Matte", (.10, .10, .11))
    return p


def stake():
    p = Prop(); r = .035
    for k, c in enumerate(((.80, .20, .03), (.80, .80, .76), (.80, .20, .03), (.80, .80, .76), (.80, .20, .03))):
        p.part(cyl((0, 0, -.4 + (k + .5) * .62), r, .62, "z", 5), "Matte", c)
    return p


def laterne():
    """Iron post with a lamp that somebody still walks round and lights."""
    p = Prop(); p.part(tube([(0, 0, -.5), (0, 0, 3.5)], .055, 6), "Matte", INK); p.box(0, 0, 3.05, .7, .05, .05, INK); p.box(0, 0, 3.5, .30, .30, .06, INK); p.box(0, 0, 3.56, .24, .24, .40, (1, .66, .28), "Emit"); p.part(cyl((0, 0, 4.08), .26, .24, "z", 6, r2=.03), "Matte", INK); p.part(cyl((0, 0, 4.17), .24, .20, "z", 6, r2=.05), "Matte", SNOW); return p


def netz():
    """Blue and red safety net on poles, as used for people who are also going downhill quickly. 2.5 m along x."""
    p = Prop(); p.part(tube([(0, 0, -.4), (0, 0, 2.15)], .035, 5), "Matte", (.80, .50, .04)); return p


def polster():
    """Air cushion, a metre and a quarter along x, printed on the front by the track itself."""
    p = Prop(); p.part(bevel(box(0, 0, .56, 1.30, .74, 1.1), .16, 2), "Matte", (1, 1, 1)); p.box(0, .02, 1.05, 1.2, .55, .12, SNOW); return p


def snowman():
    """Marshal. Has not missed a flag since December."""
    p = Prop(); p.part(sphere((0, 0, .42), .52, 10), "Matte", SNOW); p.part(sphere((0, 0, 1.10), .38, 10), "Matte", SNOW); p.part(sphere((0, 0, 1.62), .26, 10), "Matte", SNOW); p.part(cyl((0, 0, 1.40), .29, .13, "z", 10, r2=.27), "Matte", (.80, .25, .03)); p.box(.12, -.34, .98, .13, .05, .42, (.80, .25, .03))
    p.part(cyl((0, 0, 1.84), .30, .04, "z", 10), "Matte", INK); p.part(cyl((0, 0, 1.98), .19, .28, "z", 10), "Matte", INK); p.part(cyl((0, -.36, 1.60), .045, .28, "y", 5, r2=.005).rot("x", 0), "Matte", (.80, .28, .04))
    for x in (-.09, .09):
        p.part(sphere((x, -.225, 1.70), .035, 5), "Matte", INK)
    p.part(tube([(.34, 0, 1.2), (.95, -.1, 1.65)], .025, 4), "Matte", DARK); p.part(tube([(-.34, 0, 1.2), (-.9, -.15, 1.0)], .025, 4), "Matte", DARK); p.part(tube([(.93, -.1, 1.2), (.98, -.1, 2.5)], .015, 4), "Matte", WHITE); q4(p, .98, 1.55, 2.05, 2.48, -.10, (.80, .62, .05)); q4(p, .98, 1.55, 2.05, 2.48, -.09, (.80, .62, .05), back=True); return p


def alphorn():
    p = Prop(); p.part(tube([(0, -.12, 1.42), (0, -1.6, .72), (0, -2.9, .16), (0, -3.25, .18), (0, -3.45, .42)], .045, 6), "Matte", (.56, .38, .20)); p.part(cyl((0, -3.52, .52), .10, .24, "z", 9, r2=.17), "Matte", (.56, .38, .20)); p.box(0, 0, 0, .34, .24, .82, INK); p.box(0, 0, .82, .44, .28, .62, (.50, .05, .04)); p.part(sphere((0, 0, 1.58), .14, 8), "Matte", (.55, .36, .26)); p.part(cyl((0, 0, 1.70), .17, .10, "z", 9), "Matte", INK); return p


def icehut():
    """For fishing. The stove is the point; the fish are the excuse."""
    p = Prop(); p.box(0, 0, .12, 2.0, 1.8, 1.9, (.05, .20, .22)); slab(p, [(-1.25, 1.95), (1.25, 1.95), (1.25, 2.05), (0, 2.6), (-1.25, 2.05)], "y", -1.15, 1.15, DARK); slab(p, [(-1.3, 2.05), (0, 2.58), (1.3, 2.05), (1.2, 2.32), (0, 2.88), (-1.2, 2.32)], "y", -1.2, 1.2); q4(p, -.4, .4, .2, 1.75, -.92, (.16, .09, .05)); q4(p, .5, .9, 1.0, 1.45, -.92, (1, .70, .36), "Win"); p.part(tube([(-.6, .4, 2.0), (-.6, .4, 3.2)], .07, 6), "Matte", INK)
    for y in (-.8, .8):
        p.box(0, y, 0, 2.7, .09, .12, DARK)
    return p


def curling(c):
    p = Prop(); p.part(lathe([(0, 0), (.13, .0), (.145, .05), (.13, .11), (0, .115)], 10, "z"), "Matte", (.34, .34, .35)); p.part(cyl((0, 0, .125), .10, .025, "z", 10), "Matte", c); p.part(tube([(-.05, 0, .13), (-.05, 0, .19), (.07, 0, .19)], .014, 4), "Matte", c); return p


def skier(c):
    p = Prop(); lean = .10; p.box(0, 0, .0, 1.75, .07, .02, (.75, .12, .06)); p.box(0, .24, .0, 1.75, .07, .02, (.75, .12, .06)); p.box(0, .12, .03, .30, .34, .62, INK); p.box(.10, .12, .62, .36, .44, .60, c); p.part(sphere((.20, .12, 1.36), .14, 8), "Matte", c); p.box(.32, .12, 1.33, .05, .20, .07, (.75, .45, .08))
    for y in (-.22, .46):
        p.part(tube([(.35, y, .95), (-.15, y - .05, .05)], .013, 4), "Matte", INK)
    return p


def props():
    P = {}
    for i, (h, r) in enumerate(((19., 3.0), (14.5, 2.6), (24., 3.4))):
        P[f"tanne{i}"] = tanne(h, r, 10, 8, 120 + i); P[f"tanne{i}_lo"] = tanne(h, r * .95, 6, 4, 140 + i, plain=True)
    P["rime0"] = rime(10.5, 3.0, 150); P["rime0_lo"] = rime(10.5, 3.1, 150, 7, 0); P["rime1"] = rime(7.5, 2.4, 151, 12); P["rime1_lo"] = rime(7.5, 2.5, 151, 6, 0)
    P["mound0"] = mound(1); P["mound1"] = mound(2, (1.9, 1.5, .8)); P["srock0"] = snowrock(1, (1.8, 1.4, 1.1)); P["srock1"] = snowrock(4, (2.9, 2.1, 1.9)); P["srock2"] = snowrock(8, (1.0, .9, .7))
    spec = [(10.4, 3, dict(shut=GRN)), (12.8, 3, dict(shut=RED, shop=True)), (8.6, 2, dict(shut=RED)), (11.4, 2, dict(shut=BLU)), (14.2, 4, dict(shut=GRN, shop=True))]
    for i, (w, f, k) in enumerate(spec):
        P[f"chalet{i}"] = chalet(w, f, 160 + i, **k); P[f"chalet{i}_lo"] = chalet(w, f, 160 + i, lo=True, **k)
    P["stadel"] = stadel(); P["stadel_lo"] = stadel(True); P["kirche"] = kirche(); P["hotel"] = hotel(); P["sitz"] = sitz(); P["sagi"] = sagi(); P["logs"] = logs(); P["huette"] = huette(); P["talstation"] = talstation(); P["mast"] = mast(); P["gondel"] = gondel(); P["lok"] = lok(); P["wagen"] = wagen()
    P["stake"] = stake(); P["laterne"] = laterne(); P["netz"] = netz(); P["polster"] = polster(); P["snowman"] = snowman(); P["alphorn"] = alphorn(); P["icehut"] = icehut(); P["stein0"] = curling((.62, .05, .04)); P["stein1"] = curling((.75, .55, .05))
    for i, c in enumerate(((.60, .05, .05), (.06, .20, .45), (.75, .50, .05))):
        P[f"skier{i}"] = skier(c)
    return P
