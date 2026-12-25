"""Props for Bir Tharwan: date palms, lamps, display cars seen through glass, a majlis on the water, and a dhow that is longer than the door."""
import math
import bpy  # noqa: F401  (brings bmesh with it)
import numpy as np
from tracks.props import Prop
from kit.core import lathe, cyl, tube, sphere, box

STONE, PALE, BRONZE, GOLD, INK, WOOD, TEAK = (.62, .57, .49), (.80, .77, .71), (.20, .115, .050), (.62, .39, .13), (.02, .02, .024), (.16, .080, .035), (.27, .145, .062)
CLOTH, WINE = (.80, .74, .62), (.24, .030, .028)


def nakhl(h, seed, lo=False):
    """Date palm: a rough trunk, a full crown, fruit under it."""
    q = np.random.default_rng(seed); p = Prop(); lx = q.uniform(-.03, .03) * h; k = 5 if lo else 7; m = 4 if lo else 9; V, C = [], []
    for i in range(m + 1):
        f = i / m; r = (.30 - .07 * f) * (1.0 if i % 2 else 1.14) * (1.25 if i == 0 else 1)
        for a in range(k):
            t = a * 2 * math.pi / k + .3 * i; V.append((lx * f + r * math.cos(t), r * math.sin(t), h * f)); C.append(np.array((.23, .155, .085)) * (.8 + .35 * (i % 2)))
    T = [t for i in range(m) for a in range(k) for t in ((i * k + a, i * k + (a + 1) % k, (i + 1) * k + (a + 1) % k), (i * k + a, (i + 1) * k + (a + 1) % k, (i + 1) * k + a))]; p.raw("Matte", V, T, C)
    n = 11 if lo else 30
    for j in range(n):
        u = j * 2.399 + q.uniform(-.1, .1); f0 = j / n; el = 1.25 - 1.75 * f0; L = 3.7 * q.uniform(.88, 1.08); s = 3 if lo else 6; side = np.array((-math.sin(u), math.cos(u), 0)); V, C = [], []
        for i in range(s + 1):
            f = i / s; rr = L * f; x = rr * math.cos(el) * (1 - .10 * f); zz = rr * math.sin(el) - 1.25 * f * f * L * .42; c = np.array((lx + x * math.cos(u), x * math.sin(u), h + .15 + zz)); w = (.52 if lo else .44) * math.sin(math.pi * min(1, .16 + .80 * f)) + .02
            V += [c - side * w - (0, 0, w * .50), c + (0, 0, .05), c + side * w - (0, 0, w * .50)]; g = np.array((.075, .130, .055)) * (.55 + .65 * f) * q.uniform(.85, 1.15) * (1 - .25 * f0); C += [g * .7, g * 1.15, g * .7]
        p.raw("Frond", V, [t for i in range(s) for t in ((i * 3, i * 3 + 3, i * 3 + 4), (i * 3, i * 3 + 4, i * 3 + 1), (i * 3 + 1, i * 3 + 4, i * 3 + 5), (i * 3 + 1, i * 3 + 5, i * 3 + 2))], C)
    if not lo:
        for j in range(5):
            a = j * 1.257 + .4; p.part(sphere((lx + .55 * math.cos(a), .55 * math.sin(a), h - .55), .26, 6, sz=1.7), "Matte", (.33, .13, .025))
    return p


def shrub(seed, c, flower=None):
    q = np.random.default_rng(seed); p = Prop()
    for k in range(4):
        a = k * 1.7; r = q.uniform(.32, .52); s = sphere((.42 * math.cos(a), .42 * math.sin(a), r * .7), r, 7, sz=.85); s.V += q.normal(0, .035, s.V.shape); p.part(s, "Matte", np.array(c) * q.uniform(.8, 1.2))
        if flower is not None:
            for _ in range(5):
                b = q.uniform(0, 6.28); e = q.uniform(.3, 1.2); o = np.array((.42 * math.cos(a) + r * math.cos(b) * math.cos(e), .42 * math.sin(a) + r * math.sin(b) * math.cos(e), r * .7 + r * .85 * math.sin(e))); p.box(*o, .10, .10, .08, flower)
    return p


def planter():
    p = Prop(); p.part(lathe([(0, 0), (1.05, 0), (1.32, .55), (1.32, .66), (1.18, .66), (1.12, .52), (0, .52)], 16, "z"), "Matte", PALE); p.part(lathe([(1.325, .30), (1.345, .30), (1.36, .37), (1.33, .37)], 16, "z"), "Emit", (1., .62, .30)); return p


def fanous():
    """A standing lantern, eight-sided, pierced."""
    p = Prop(); p.box(0, 0, 0, .62, .62, .12, BRONZE); p.part(lathe([(0, .12), (.26, .12), (.34, .34), (.34, 1.05), (0, 1.05)], 8, "z"), "Emit", (1., .56, .22))
    for k in range(8):
        a = k * math.pi / 4; p.part(tube([(.27 * math.cos(a), .27 * math.sin(a), .12), (.355 * math.cos(a), .355 * math.sin(a), .34), (.355 * math.cos(a), .355 * math.sin(a), 1.05)], .022, 4), "Matte", BRONZE)
    p.part(lathe([(0, 1.05), (.42, 1.05), (.40, 1.12), (.16, 1.42), (.07, 1.50), (.07, 1.62), (0, 1.74)], 8, "z"), "Matte", GOLD); return p


def qandil():
    """The lamp over the road: a bronze blade that leans out and holds a bar of light. Reaches along -y."""
    p = Prop(); pts = [(0, 0, 0), (0, .08, 2.4), (0, .06, 4.2), (0, -.12, 5.2), (0, -.55, 6.1), (0, -1.25, 6.85), (0, -2.2, 7.35), (0, -3.3, 7.62), (0, -4.6, 7.75)]; m = len(pts) - 1; V = []
    for i, (x, y, z) in enumerate(pts):
        w = .20 - .13 * i / m; d = .44 - .32 * (i / m) ** .8; t = np.array(pts[min(i + 1, m)]) - np.array(pts[max(i - 1, 0)]); t = t / np.linalg.norm(t); o = np.array((0, t[2], -t[1])); c = np.array((x, y, z)); V += [c - (w / 2, 0, 0) - o * d / 2, c + (w / 2, 0, 0) - o * d / 2, c + (w / 2, 0, 0) + o * d / 2, c - (w / 2, 0, 0) + o * d / 2]
    T = [t for i in range(m) for a in range(4) for t in ((i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4), (i * 4 + a, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a))]; P = np.array(V)[np.array(T)].reshape(-1, 3); p.raw("Matte", P, np.arange(len(P)).reshape(-1, 3), np.tile(BRONZE, (len(P), 1)))
    p.box(0, 0, -.05, .7, .7, .14, INK); p.box(0, -4.0, 7.56, .34, 2.6, .10, INK); p.box(0, -4.0, 7.52, .24, 2.4, .045, (1., .90, .74), "Emit"); return p


def dcar(kind):
    """A car as one sees it on the eighth floor: right in outline, right in stance, about two hundred triangles."""
    p = Prop(); L, W, H, belt, G, hood = {0: (4.45, 1.86, 1.20, .78, (-.95, -.35, .55, 1.10), .70), 1: (4.75, 1.80, 1.42, .92, (-1.55, -.75, .55, 1.15), .86), 2: (4.10, 1.70, 1.02, .74, (-.62, -.40, .22, .50), .68), 3: (4.95, 1.96, 1.78, 1.12, (-2.05, -1.70, .45, 1.10), 1.02)}[kind]
    xs = np.array((-.5, -.485, -.40, -.18, .10, .28, .42, .487, .5)) * L; top = (belt * .80, belt * .96, belt * 1.02, belt, belt * .98, hood, hood * .93, hood * .78, hood * .60); wd = (.80, .90, .97, 1., 1., .99, .95, .86, .74); V = []
    for x, t, w in zip(xs, top, wd):
        h = W / 2 * w; z0 = .20 + .05 * (abs(x) > L * .45); V += [(x, -h * .92, z0), (x, -h, z0 + (t - z0) * .45), (x, -h * .95, z0 + (t - z0) * .86), (x, -h * .78, t), (x, h * .78, t), (x, h * .95, z0 + (t - z0) * .86), (x, h, z0 + (t - z0) * .45), (x, h * .92, z0)]
    k = 8; T = [t for i in range(len(xs) - 1) for a in range(k) for t in ((i * k + a, i * k + (a + 1) % k, i * k + k + (a + 1) % k), (i * k + a, i * k + k + (a + 1) % k, i * k + k + a))]; T += [(0, a + 1, a) for a in range(1, k - 1)] + [((len(xs) - 1) * k, (len(xs) - 1) * k + a, (len(xs) - 1) * k + a + 1) for a in range(1, k - 1)]
    T = np.array(T)[:, ::-1]; P = np.array(V)[T].reshape(-1, 3); p.raw("Paint", P, np.arange(len(P)).reshape(-1, 3), np.ones((len(P), 3)))
    a, b, c, d = G; w = W / 2 * .80; r = w * .80; B = [(a, belt * .99, w), (b, H, r), (c, H, r), (d, belt * .95, w)]; V = [(x, s * y, z) for x, z, y in B for s in (-1, 1)]; gl = (.012, .014, .017)
    p.raw("Matte", np.array([V[i] for q in ((0, 2, 4, 0, 4, 6), (1, 5, 3, 1, 7, 5), (0, 1, 3, 0, 3, 2), (4, 5, 7, 4, 7, 6)) for i in q[::-1]]), np.arange(24).reshape(-1, 3)[:, ::-1], np.tile(gl, (24, 1))); p.raw("Paint", np.array([V[i] for i in (2, 3, 5, 2, 5, 4)]) + (0, 0, .012), [(0, 2, 1), (3, 5, 4)], np.ones((6, 3)))
    for x in (-L * .295, L * .305):
        for s in (-1, 1):
            p.part(cyl((x, s * (W / 2 - .12), .32), .325, .23, "y", 12), "Matte", (.016, .016, .017)); p.part(cyl((x, s * (W / 2 - .115), .32), .20, .235, "y", 8), "Matte", (.42, .43, .45))
    for s in (-1, 1):
        p.box(L * .487, s * W * .32, hood * .62, .05, W * .20, .09, (1., .92, .78), "Lit"); p.box(-L * .493, s * W * .32, belt * .66, .05, W * .22, .08, (.9, .02, .012), "Lit")
    return p


def parasol():
    p = Prop(); p.part(tube([(0, 0, 0), (0, 0, 2.7)], .035, 5), "Matte", BRONZE); a = np.arange(9) * math.pi / 4; R = [(2.1 * math.cos(t), 2.1 * math.sin(t), 2.35) for t in a]
    for i in range(8):
        P = [(0, 0, 2.85), R[i], R[i + 1]]; p.raw("Matte", P + [np.array(v) - (0, 0, .02) for v in P], [(0, 1, 2), (3, 5, 4)], np.tile(CLOTH, (6, 1)))
    p.part(cyl((0, 0, .72), .62, .04, "z", 10), "Matte", PALE); p.part(cyl((0, 0, .36), .05, .70, "z", 6), "Matte", BRONZE)
    for k in range(3):
        t = k * 2.09; p.box(1.05 * math.cos(t), 1.05 * math.sin(t), 0, .46, .46, .44, TEAK)
    return p


def majlis():
    """A room for sitting in, on the lake: a platform, eight posts, a tent roof, cushions all round."""
    p = Prop(); p.part(lathe([(0, -.9), (6.6, -.9), (6.9, .45), (6.9, .62), (0, .62)], 8, "z"), "Matte", PALE); p.part(lathe([(6.915, .30), (6.94, .30), (6.94, .38), (6.915, .38)], 8, "z"), "Emit", (1., .62, .28))
    for k in range(8):
        a = (k + .5) * math.pi / 4; x, y = 5.7 * math.cos(a), 5.7 * math.sin(a); p.part(cyl((x, y, 2.3), .12, 3.4, "z", 8), "Matte", GOLD); p.part(cyl((x, y, 3.9), .26, .3, "z", 8, r2=.10), "Matte", GOLD)
    m = 32; V = []; prof = [(7.6, 3.72), (6.2, 4.05), (4.2, 4.75), (2.2, 6.0), (.8, 7.7), (.10, 9.3)]
    for r, h in prof:
        for i in range(m):
            a = i * 2 * math.pi / m; f = 1 + .05 * math.cos(a * 8) * min(1, r / 5); V.append((r * f * math.cos(a), r * f * math.sin(a), h + .16 * math.cos(a * 8 + math.pi) * min(1, r / 5)))
    T = [t for j in range(5) for i in range(m) for t in ((j * m + i, j * m + (i + 1) % m, j * m + m + (i + 1) % m), (j * m + i, j * m + m + (i + 1) % m, j * m + m + i))]; T = T + [t[::-1] for t in T]; P = np.array(V)[np.array(T)].reshape(-1, 3); col = np.repeat(np.array([CLOTH if (t[0] % m) // 2 % 2 else (.70, .56, .36) for t in T]), 3, 0); p.raw("Matte", P, np.arange(len(P)).reshape(-1, 3), col)
    p.part(sphere((0, 0, 9.6), .26, 10), "Matte", GOLD); p.part(tube([(0, 0, 9.6), (0, 0, 11.0)], .035, 5), "Matte", GOLD)
    for k in range(7):
        a = (k + 1.) * math.pi / 4; c = np.array((4.6 * math.cos(a), 4.6 * math.sin(a))); b = box(0, 0, .84, 1.1, 3.2, .42); b.V[:, :2] = b.V[:, :2] @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)))); p.part(b.move(c[0], c[1], 0), "Matte", WINE); b = box(.62, 0, 1.18, .22, 3.2, .55); b.V[:, :2] = b.V[:, :2] @ np.array(((math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)))); p.part(b.move(c[0], c[1], 0), "Matte", (.55, .40, .20))
    p.part(cyl((0, 0, .80), 1.5, .34, "z", 12), "Matte", TEAK); p.part(lathe([(0, .97), (.16, .97), (.24, 1.10), (.11, 1.36), (.13, 1.46), (0, 1.62)], 10, "z"), "Matte", GOLD); p.part(sphere((0, 0, 4.2), .55, 10), "Emit", (1., .66, .32)); return p


def diwan():
    """Three long seats round a low table. The coffee is on its way."""
    p = Prop(); S = ((0, 2.35, 6.6, .95, 0), (-3.55, .1, .95, 3.4, 1), (3.55, .1, .95, 3.4, 1))
    for x, y, w, d, side in S:
        p.box(x, y, 0, w, d, .16, TEAK); p.box(x, y, .16, w - .06, d - .06, .26, (1, 1, 1), "Paint"); sx, sy = (np.sign(x) * (w / 2 - .12), 0) if side else (0, d / 2 - .12); p.box(x + sx, y + sy, .42, .24 if side else w - .06, d - .06 if side else .24, .36, (1, 1, 1), "Paint")
        for k in range(3 if side else 5):
            f = (k + .5) / (3 if side else 5) - .5; p.box(x + (sx * .55 if side else f * w), y + (f * d if side else sy * .55), .43, .16 if side else .5, .5 if side else .16, .36, ((.62, .40, .13), CLOTH)[k % 2])
    p.box(0, 0, 0, 2.3, 1.1, .34, TEAK); p.box(0, 0, .34, 2.4, 1.2, .05, GOLD); p.part(lathe([(0, .39), (.10, .39), (.15, .48), (.07, .64), (.085, .70), (0, .80)], 8, "z"), "Matte", GOLD)
    for k in range(4):
        p.box(-.7 + .42 * k, .32 * (-1) ** k, .39, .09, .09, .07, PALE)
    p.part(lathe([(0, 0), (.16, 0), (.05, .06), (.03, 1.5), (0, 1.5)], 6, "z").move(-3.6, 2.4, 0), "Matte", BRONZE); p.part(sphere((-3.6, 2.4, 1.72), .24, 8), "Emit", (1., .66, .34)); return p


def saqr():
    """A falcon, on a perch, watching. It has its own seat number."""
    p = Prop(); B, W_ = (.17, .105, .060), (.70, .62, .50); p.part(lathe([(0, 0), (.20, 0), (.20, .03), (.035, .06), (.030, .86), (.13, .92), (.13, 1.02), (0, 1.02)], 8, "z"), "Matte", GOLD)
    b = sphere((0, 0, 0), .115, 8, sz=1.75); b.V[:, 0] += b.V[:, 2] * .22; p.part(b.move(0, 0, 1.23), "Matte", B); b = sphere((.07, 0, 1.21), .088, 7, sz=1.6); p.part(b, "Matte", W_); p.part(sphere((.065, 0, 1.47), .068, 7), "Matte", B); p.box(.135, 0, 1.445, .045, .022, .03, (.10, .09, .08)); p.box(-.13, 0, .93, .05, .09, .22, B)
    for s in (-1, 1):
        p.box(-.03, s * .108, 1.10, .15, .028, .28, np.array(B) * .75); p.box(.115, s * .035, 1.475, .02, .016, .02, (.9, .62, .1))
    return p


def dhow(L=31., B=7.4):
    """Thirty-one metres. The largest door in the building is fourteen."""
    p = Prop(); m, k = 22, 9; V, C = [], []
    for i in range(m + 1):
        f = i / m; x = (f - .5) * L; bow = max(0, (f - .62) / .38); st = max(0, (.16 - f) / .16); half = B / 2 * (1 - .30 * st) * (1 - bow ** 2.1) ** .75 + .06; sheer = 1.75 + 3.5 * bow ** 2.0 + 1.9 * st + .35 * (f < .20); keel = -1.3 + 4.4 * bow ** 2.6 + .5 * st; x += 2.2 * bow
        for j in range(k):
            a = j / (k - 1); y = half * math.sin(a * math.pi / 2) ** .62; V.append((x, y, keel + (sheer - keel) * a ** 1.55)); C.append(np.array(TEAK) * (.72 + .10 * (j % 2) + .25 * a) if a < .92 else np.array(PALE) * .9)
    T = [t for i in range(m) for j in range(k - 1) for t in ((i * k + j, i * k + k + j, i * k + k + j + 1), (i * k + j, i * k + k + j + 1, i * k + j + 1))]
    for s in (-1, 1):
        W = np.array(V) * (1, s, 1); T_ = np.array(T) if s < 0 else np.array(T)[:, ::-1]; p.raw("Matte", W, T_, C); I = W * (1, .93, 1) + (0, 0, 0); p.raw("Matte", I, T_[:, ::-1], np.array(C) * .55)
    e = [V[i * k + k - 1] for i in range(m + 1)]; dk = [(x, y * .94, 1.05 + (.95 if i < 5 else 0) + max(0, zz - 3.) * .6) for i, (x, y, zz) in enumerate(e)]; W = np.array([(x, s * y, zz) for x, y, zz in dk for s in (-1, 1)]); p.raw("Matte", W, [t for i in range(m) for t in ((i * 2, i * 2 + 2, i * 2 + 3), (i * 2, i * 2 + 3, i * 2 + 1))], np.tile(np.array(TEAK) * 1.25, (len(W), 1)))
    stn = [V[j] for j in range(k)]; W = np.array([(x - .02, s * y, zz) for x, y, zz in stn for s in (-1, 1)]); T = [t for j in range(k - 1) for t in ((j * 2, j * 2 + 2, j * 2 + 3), (j * 2, j * 2 + 3, j * 2 + 1))]; p.raw("Matte", W, T, np.tile(np.array(TEAK) * .9, (len(W), 1))); p.raw("Matte", W, [t[::-1] for t in T], np.tile(np.array(TEAK) * .9, (len(W), 1)))
    for s in (-1, 1):
        p.part(tube([(x, s * y, zz + .06) for x, y, zz in e], .085, 5), "Matte", GOLD)
        for y in np.arange(-1.6, 1.7, .8) if s > 0 else ():
            p.box(-L / 2 - .06, y, .95, .05, .46, .62, (1., .62, .30), "Lit")
    p.part(tube([(1.5, 0, 0), (3.2, 0, 15.6)], .20, 8), "Matte", WOOD); p.part(tube([(-9.5, 0, 6.4), (2.9, .35, 13.4), (13.0, 0, 18.2)], .13, 6), "Matte", WOOD); p.part(tube([(-8., 0, 1.), (-7.2, 0, 10.8)], .14, 7), "Matte", WOOD); p.part(tube([(-13.4, 0, 5.2), (-7.2, .3, 9.6), (-2.6, 0, 12.4)], .09, 6), "Matte", WOOD)
    for a, b in (((13.0, 0, 18.2), (13.6, 0, 5.2)), ((-9.5, 0, 6.4), (-9.0, 2.2, 3.4)), ((3.2, 0, 15.6), (-3., 3.3, 1.8)), ((3.2, 0, 15.6), (-3., -3.3, 1.8)), ((-2.6, 0, 12.4), (1.6, 0, 1.6))):
        p.part(tube([a, b], .025, 3), "Matte", (.45, .36, .22))
    for a, b in (((-9.5, 0, 6.4), (13.0, 0, 18.2)), ((-13.4, 0, 5.2), (-2.6, 0, 12.4))):  # sails, furled: there is no wind in here. It has been discussed
        P = [np.array(a) * (1 - f) + np.array(b) * f - (0, 0, .26 + .10 * math.sin(f * 21)) for f in np.linspace(.03, .97, 14)]; p.part(tube(P, .19, 6), "Matte", CLOTH)
    p.box(-L * .40, 0, 2.0, 5.0, 5.2, 1.9, np.array(TEAK) * .9); p.box(-L * .40, 0, 3.9, 5.6, 5.8, .16, PALE)
    for x in np.arange(-L * .40 - 2.1, -L * .40 + 2.2, .85):
        for s in (-1, 1):
            p.box(x, s * 2.61, 2.7, .42, .04, .7, (1., .64, .32), "Lit")
    return p


def props():
    P = {}
    for i, h in enumerate((8.2, 6.6, 9.8)):
        P[f"nakhl{i}"] = nakhl(h, 60 + i); P[f"nakhl{i}_lo"] = nakhl(h, 60 + i, True)
    P["shrub0"] = shrub(1, (.045, .105, .032)); P["shrub1"] = shrub(2, (.060, .110, .040), (.72, .06, .22)); P["shrub2"] = shrub(3, (.050, .10, .045), (.82, .70, .52))
    P["planter"] = planter(); P["fanous"] = fanous(); P["qandil"] = qandil(); P["parasol"] = parasol(); P["majlis"] = majlis(); P["diwan"] = diwan(); P["saqr"] = saqr(); P["dhow"] = dhow()
    for i in range(4):
        P[f"dcar{i}"] = dcar(i)
    return P
