"""Stillwald: lakefront, church, chalets, sawmill, two hairpins in the snow, under the railway, alp, timber bridge, sledge run, and home across the ice."""
import math
import numpy as np
from scipy.interpolate import RBFInterpolator
from kit.core import box
from tracks import common as C
from tracks.layouts import stillwald


def yaw(v):  # props face -y; heading so that -y points along v
    return math.atan2(v[1], v[0]) + math.pi / 2


# the lake, anticlockwise from the west: (x, y, steepness of the shore that starts here)
LAKE = [(-760, -560, .5), (-700, -760, .5), (-450, -930, .5), (-100, -1010, .5), (300, -1040, .5), (700, -960, .5), (950, -800, .5), (900, -640, .5), (760, -520, .5), (620, -462, .6), (532, -420, .6), (504, -380, .5), (486, -352, .5), (430, -330, .5), (350, -316, .5), (260, -312, .5), (180, -322, .5),
        (132, -342, .5), (112, -364, .5), (84, -374, .5), (56, -346, .6), (26, -308, 1.2), (-14, -284, 9), (-100, -276, 12), (-300, -278, 12), (-420, -286, 3), (-500, -296, .8), (-600, -322, .6), (-700, -400, .5)]
LAND = [(-560, -60, 32), (-640, 40, 66), (-620, -200, 15), (-560, -230, 9), (-720, -100, 74), (-610, 180, 82), (-580, 300, 112), (-560, 420, 138), (-400, 470, 128), (-250, 450, 118), (-112, 452, 102), (-104, 480, 113), (-60, 520, 124), (60, 500, 112), (200, 480, 116), (330, 420, 120), (450, 350, 122), (540, 240, 122), (660, 170, 122), (710, 40, 100), (770, -80, 82), (790, -220, 58), (770, -340, 42),
        (690, -430, 20), (620, -420, 7), (-900, 0, 150), (-900, 500, 240), (-400, 800, 270), (200, 850, 290), (700, 600, 250), (1000, 200, 220), (1050, -300, 150), (1050, -700, 80), (-850, -400, 60), (-900, -900, 80), (300, -1200, 70),
        (-380, -190, 7), (-300, -200, 6), (-300, -150, 11), (-200, -200, 6), (-200, -150, 12), (-100, -160, 12), (0, -190, 9), (100, -250, 8), (190, -262, 9), (190, -225, 10), (300, -250, 9), (400, -240, 14), (480, -260, 20), (540, -270, 22), (-380, -60, 20), (-300, 0, 27), (-200, 0, 30), (-390, 60, 26), (-400, 120, 30), (-300, 120, 37),
        (-150, 100, 50), (-60, 120, 66), (-62, 229, 107), (-44, 214, 112), (-26, 200, 108), (-14, 236, 103), (-84, 205, 84), (10, 190, 84), (0, 0, 36), (100, 0, 36), (200, -50, 30), (300, -80, 30), (380, -60, 40), (420, 20, 54), (300, 60, 50), (200, 100, 58), (100, 120, 64), (60, 250, 82), (120, 330, 87), (200, 310, 87), (20, 330, 87), (250, 215, 72),
        (300, 196, 56), (262, 160, 48), (210, 110, 43), (404, 282, 72), (440, 312, 84), (560, -80, 46), (590, -110, 40), (520, 40, 62), (560, -290, 17), (600, -240, 22)]
TIM, TIM2, DRK = (.26, .145, .075), (.19, .105, .055), (.10, .056, .032)
STO, STO2, SNOW = (.36, .35, .335), (.47, .455, .43), (.74, .79, .86)


class Shore:
    """Signed distance to the lake (positive on land) and the steepness of the bank."""

    def __init__(self, pts):
        self.p = np.array([q[:2] for q in pts], float); self.k = np.array([q[2] for q in pts], float)

    def __call__(self, x, y):
        q = np.c_[np.ravel(x), np.ravel(y)].astype(float); best = np.full(len(q), 1e18); k = np.zeros(len(q)); ins = np.zeros(len(q), bool); m = len(self.p)
        for i in range(m):
            a, b = self.p[i], self.p[(i + 1) % m]; e = b - a; t = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = ((q - a - t[:, None] * e) ** 2).sum(1); g = d < best
            best = np.where(g, d, best); k = np.where(g, self.k[i] * (1 - t) + self.k[(i + 1) % m] * t, k); c = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); ins ^= c & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
        return np.where(ins, -1, 1) * np.sqrt(best), k


def vnoise(x, y, G):
    """Value noise with its slope."""
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; u, v = f * f * (3 - 2 * f), g * g * (3 - 2 * g); du, dv = 6 * f * (1 - f), 6 * g * (1 - g)
    a, b, c, d = G[i % 64, j % 64], G[(i + 1) % 64, j % 64], G[i % 64, (j + 1) % 64], G[(i + 1) % 64, (j + 1) % 64]
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v, du * ((b - a) + (a - b - c + d) * v), dv * ((c - a) + (a - b - c + d) * u)


GN = np.random.default_rng(77).uniform(-1, 1, (64, 64))
HORNS = [(-3700, 60, 1640, 1500, .35), (-2500, 1900, 1050, 1500, 1.1), (1300, 3300, 1500, 1700, .2), (3600, 1200, 1350, 1900, .8), (2700, -2300, 1150, 1700, .5), (-600, -3700, 1300, 1900, .9), (-3000, -2200, 1250, 1700, .1)]


def alps(x, y):
    """The mountains. The tall one in the west is the Zeigerhorn; at ten to nine in December its shadow lies along the start line."""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x - 80, y + 40); e = np.clip((r - 620) / 2100, 0, 1); e = e * e * (3 - 2 * e)
    px, py = x / 1450 + 7.3, y / 1450 + 3.1; s = np.zeros(np.shape(x)); dx = np.zeros_like(s); dy = np.zeros_like(s); am = 1.
    for o in range(8):
        n, gx, gy = vnoise(px, py, GN); q = 1 - np.abs(n); sg = -np.sign(n); dx = dx + sg * gx * .55; dy = dy + sg * gy * .55; s = s + am * q * q / (1 + dx * dx + dy * dy); am *= .52; px, py = (px * .8 - py * .6) * 2.03 + 11.7, (px * .6 + py * .8) * 2.03 + 5.2
    h = e * (90 + 640 * s); rough = s
    for cx, cy, hz, R, a in HORNS:
        u, v = x - cx, y - cy; ca, sa = math.cos(a), math.sin(a); u, v = u * ca + v * sa, -u * sa + v * ca; d = .62 * np.maximum(np.abs(u), np.abs(v)) + .38 * np.hypot(u, v); t = np.clip(1 - d / R, 0, 1); h = np.maximum(h, h * .35 + hz * t ** 1.45 * (.80 + .28 * rough))
    return h


def build():
    tr = stillwald(); me = C.Mesh(); rng = np.random.default_rng(8); n = tr.n; ds = tr.ds
    S = lambda m: int(round(m / ds)) % n
    near = lambda x, y: int(np.argmin(np.hypot(tr.p[:, 0] - x, tr.p[:, 1] - y)))
    inst = {}
    put = lambda name, x, y, z, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])
    lake = Shore(LAKE); span = lambda a, b: np.array([(a + j) % n for j in range((b - a) % n + 1)]); off = lambda j, u: tr.at(j, np.array([u]))[0]
    # ---- landmarks along the lap
    v0 = near(351, 239); vs = np.minimum((np.arange(n) - v0) % n, (v0 - np.arange(n)) % n) * ds; HB = 46.
    drop = 25 * np.clip(1 - (vs / 47) ** 2, 0, 1) ** 1.2; g0, g1 = (v0 - int(HB / ds)) % n, (v0 + int(HB / ds)) % n; bridge = np.zeros(n, bool); bridge[span(g0, g1)] = True
    sdt, _ = lake(tr.p[:, 0], tr.p[:, 1]); ice0, ice1 = C.runs(sdt < 0)[0]; onice = np.zeros(n, bool); onice[span(ice0, ice1)] = True
    town0, town1 = near(-60, -252), near(-500, 80); town = np.zeros(n, bool); town[span(town0, town1)] = True
    # the railway: an arc over the road, bays counted from the middle of the road
    RC, RR, ZD = np.array((80., 380.)), 205., 99.6; cross = min((j for j in range(near(-220, 344), near(-52, 366))), key=lambda j: abs(np.hypot(*(tr.p[j] - RC)) - RR)); ax = math.atan2(*(tr.p[cross] - RC)[::-1]); BAY = 20.; db = BAY / RR
    rail = lambda u, o=0.: RC + (RR + o) * np.array((math.cos(ax + u / RR), math.sin(ax + u / RR)))  # u metres from the crossing, positive to the south; o outwards
    for a, b, w in ((g0 - 2, g1 + 2, 1.15), (cross - 6, cross + 6, 1.7)):
        r = span(a % n, b % n); m = np.zeros(n); m[r] = 1; m = np.clip(C.psmooth(m, 4) * 1.15, 0, 1)[:, None]; tr.b = tr.b * (1 - m) + np.minimum(tr.b, tr.w[:, None] + w) * m
    tr.b[span(g0, g1)] = tr.w[span(g0, g1), None] + 1.15
    # ---- the land
    smp = np.arange(0, n, 6); L = np.array(LAND, float); X = np.vstack([np.c_[tr.p[smp], tr.z[smp] - drop[smp]], L]); rbf = RBFInterpolator(X[:, :2], X[:, 2], kernel="thin_plate_spline", smoothing=1.5)

    def natural(x, y):
        x, y = np.ravel(x).astype(float), np.ravel(y).astype(float); sd, _ = lake(x, y); z = np.maximum(rbf(np.c_[np.clip(x, -900, 1050), np.clip(y, -1100, 850)]), np.minimum(np.maximum(sd, 0) * .10, 3.0)); r = np.hypot(x - 80, y + 40); t = np.clip((r - 720) / 420, 0, 1); t = t * t * (3 - 2 * t)
        return np.where(sd < 0, 0, z * (1 - t) + (alps(x, y) + 40 * np.clip(sd / 300, 0, 1)) * t)

    def cap(x, y):
        sd, k = lake(x, y); return np.where(sd > 0, sd * k * (1 + .3 * C.noise2(x, y, 43, 2, 30)), 0)

    def hills(x, y, d):
        sd, _ = lake(x, y); f = np.clip((d - 12) / 90, 0, 1) * np.clip(sd / 90, 0, 1); return C.noise2(x, y, 3, 4, 120) * 9 * f + C.noise2(x, y, 5, 2, 26) * .7 * f
    up = np.zeros((n, 2)); own = np.zeros((n, 2)); fall = np.zeros((n, 2), bool)
    for side, sg in ((0, 1), (1, -1)):
        o = sg * tr.b[:, side]; own[:, side] = [tr.height(i, np.array([o[i]]))[0] for i in range(n)]; q = np.array([tr.at(i, np.array([o[i] + sg * 9]))[0] for i in range(n)]); dn = np.minimum(natural(q[:, 0], q[:, 1]), cap(q[:, 0], q[:, 1])) - own[:, side]
        up[:, side] = C.psmooth(np.where(town | onice | (drop > 1) | (dn < -.6), 0, np.clip((dn - .2) * .75, .55, 3.2)), 4); fall[:, side] = np.convolve(np.r_[dn[-4:], dn, dn[:4]] < -.3, np.ones(9), "valid") > 0
    ex = []
    for i in range(len(LAKE)):
        a, b = np.array(LAKE[i]), np.array(LAKE[(i + 1) % len(LAKE)]); e = b[:2] - a[:2]; ln = np.linalg.norm(e); nn = np.array((-e[1], e[0])) / ln * -1; far = min(a[1], b[1]) < -480; quay = min(a[2], b[2]) > 5
        for t in np.arange(0, 1, (30 if far else 14 if quay else 8) / ln):
            for o in ((-.3, .6, 3) if quay else (-14, 0, 14) if far else (-10, -3, -.2, 1.8, 4.5, 8, 13, 20)):
                ex.append(a[:2] + e * t + nn * o)
    gx, gy = np.meshgrid(np.arange(-600, 800, 15.), np.arange(-264, 500, 15.)); G = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-4.5, 4.5, (gx.size, 2)); dG, _, _ = tr.nearest(G); sG, _ = lake(G[:, 0], G[:, 1]); G = G[(dG > 34) & (sG > 24)]
    ex = np.array(ex); dE, iE, _ = tr.nearest(ex); ex = ex[dE > tr.b[iE].max(1) + 1.5]
    lip = np.array([tr.at(j, np.array([sg * (tr.b[j, side] + o)]))[0] for side, sg in ((0, 1), (1, -1)) for j in range(0, n, 2) for o in ((.12, .75) if up[j, side] > .2 else (-.15, .30, .75)) if drop[j] < .3 and not (town[j] and not fall[j, side])])
    V, F, d, i, l = C.terrain(tr, hills, (-1260, -1260, 1480, 1200), 50, extra=np.vstack([ex, G, lip]), natural=natural, cap=cap, drop=drop, up=up, blend=15); F = F[np.max([np.linalg.norm(V[F[:, a], :2] - V[F[:, (a + 1) % 3], :2], axis=1) for a in range(3)], 0) < 170]; zat = C.sampler(V, F); kd = C.cKDTree(tr.p)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], fn)
    nz = vn[:, 2] / np.maximum(np.linalg.norm(vn, axis=1), 1e-9); x, y, z = V.T; sd, _ = lake(x, y); lim = np.where(l > 0, tr.b[i, 0], tr.b[i, 1]); out = np.abs(l) - tr.w[i]
    # ---- helpers for one-off carpentry and masonry
    def bx(mat, x, y, z, sx, sy, sz, c, a=0., tilt=0.):
        q0 = box(0, 0, sz / 2, sx, sy, sz); q = (q0.rot("y", math.degrees(tilt)) if tilt else q0).rot("z", math.degrees(a)).move(x, y, z); f = q.V[q.T].reshape(-1, 3); me.add(mat, f, np.arange(len(f)).reshape(-1, 3), c, np.c_[(f[:, 0] * math.cos(a) + f[:, 1] * math.sin(a)), f[:, 2]])

    def beam(mat, a, b, w, h, c):
        """Timber from a to b, w wide across and h deep."""
        a, b = np.array(a, float), np.array(b, float); t = b - a; ln = np.linalg.norm(t); t /= ln; s = np.cross(t, (0, 0, 1)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-3 else np.array((1., 0, 0)); u = np.cross(s, t); P = []; UV = []
        for e0, e1 in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            p = [a + s * e0[0] * w / 2 + u * e0[1] * h / 2, b + s * e0[0] * w / 2 + u * e0[1] * h / 2, b + s * e1[0] * w / 2 + u * e1[1] * h / 2, a + s * e1[0] * w / 2 + u * e1[1] * h / 2]; P += p; UV += [(0, 0), (ln, 0), (ln, w), (0, w)]
        me.add(mat, P, [(4 * k + o0, 4 * k + o1, 4 * k + o2) for k in range(4) for o0, o1, o2 in ((0, 2, 1), (0, 3, 2))], c, UV)
        for e, fl in ((a, 0), (b, 1)):
            p = [e + s * q0 * w / 2 + u * q1 * h / 2 for q0, q1 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me.add(mat, p, [(0, 1, 2), (0, 2, 3)] if fl else [(0, 2, 1), (0, 3, 2)], np.array(c) * 1.25, [(0, 0)] * 4)

    def sgrid(P, c, flip=False, mat="Stone"):
        P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))]; v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1); lv = np.abs(np.diff(P[..., 2], axis=1)).max(1) if P.shape[1] == 2 else None
        if lv is not None and lv.mean() > .3 * v[:, 1].mean():
            v = P[..., 2]
        me.grid(mat, P, np.broadcast_to(np.asarray(c, float), P.shape), np.stack([np.broadcast_to(u[:, None], v.shape), v], -1), flip=flip)
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon

    def face(p, N, z0, o, c, mat="Stone"):
        """Flat outline (across, up) standing at p, seen from both sides."""
        tri = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in o]])); W = np.array([[*(np.asarray(p) + np.asarray(N) * a), z0 + b] for a, b in o]); me.add(mat, W, tri, c, o); me.add(mat, W, tri[:, ::-1], c, o)

    def along(a, b, side, step, o, fn_):
        sg = 1 if side == 0 else -1; s = a * ds; e = s + ((b - a) % n) * ds
        while s < e:
            f = s / ds; j = int(f) % n; k = (j + 1) % n; u = f - int(f); q = (1 - u) * off(j, sg * (tr.b[j, side] + o)) + u * off(k, sg * (tr.b[k, side] + o)); fn_(q, own[j, side] * (1 - u) + own[k, side] * u, math.atan2(tr.t[j][1], tr.t[j][0]), sg, j); s += step
    C.road(tr, me); C.kerb_mesh(tr, me, (.58, .05, .045), (.80, .82, .84))
    # ---- what the plough left: a wall of snow along both sides, lower in the village and on the lake
    lump = lambda s, k, sc: C.noise2(np.array([s]), np.array([k * 311.]), 90 + k, 3, sc)[0]
    for side, sg in ((0, 1), (1, -1)):
        for a, b in C.runs(~bridge):
            r = span(a, b); P = []; Cc = []
            for j in r:
                s = j * ds; h0 = .62 if town[j] else .55 if onice[j] else 1.12; h0 *= 1 + .34 * lump(s, side, 24) + .16 * lump(s, side + 2, 6); T = max(h0, up[j, side] + .22 + .22 * lump(s, side + 4, 11)); w = 1.0 if T < .8 else 1.4; push = .16 * max(0, lump(s, side + 6, 9)); B = tr.b[j, side]; row = []
                for u, v in ((-.03, -.30), (.05, .30 * T), (.17 + push, .66 * T), (.42 + push, .93 * T), (.85 + push * .5, T), (.85 + w * .5, T * 1.02), (.85 + w, T * .80)):
                    row.append((*off(j, sg * (B + u)), own[j, side] + v))
                q = off(j, sg * (B + 1.1 + w * 1.6)); zg = zat(*q); row.append((*q, min((zg if zg is not None else own[j, side]) - .25, own[j, side] + T * .6))); P.append(row); dirt = .55 if not onice[j] else .15
                Cc.append([(dirt, 0, 0), (dirt * .8, 0, 0), (dirt * .45, 0, 0), (.1, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)])
            me.grid("Bank", np.array(P), np.array(Cc), np.tile(np.stack([np.linspace(0, 1, 8), np.zeros(8)], -1), (len(r), 1, 1)), flip=sg < 0)
    for side in (0, 1):
        for a, b, st in ((near(-500, 80), g0 - 3, 20.), (g1 + 3, ice0, 20.), (ice0, ice1, 12.5)):
            along(a, b, side, st, .75, lambda q, z, an, sg, j: put("stake", *q, z + (.35 if onice[j] else .9 + .7 * up[j, side]), rng.uniform(0, 6), rng.uniform(.92, 1.08)))
    # ---- air cushions and net where people tend to arrive
    kk = C.psmooth(tr.k, 6); COL = {}
    for a, b in C.runs(np.abs(kk) > 1 / 92):
        ln = (b - a) % n; sgk = np.sign(kk[(a + ln // 2) % n]); side = 1 if sgk > 0 else 0; sg = 1 if side == 0 else -1; a2, b2 = (a + 3) % n, (b + 10) % n
        along(a2, b2, side, 1.30, -.42, lambda q, z, an, sg, j: put("polster", *q, z - .02, an + (0 if sg > 0 else math.pi) + rng.normal(0, .02), 1, rng.uniform(.92, 1.0)))
        if not town[a] and not onice[a]:
            r = span(a2, b2); h = lambda j: max(1.0, up[j, side] + .2); P = np.array([[[*off(j, sg * (tr.b[j, side] + .95)), own[j, side] + h(j) + v] for v in (-.1, 1.95)] for j in r]); me.grid("Net", P, None, None, flip=sg < 0)
            for j in r[::2]:
                put("netz", *off(j, sg * (tr.b[j, side] + 1.0)), own[j, side] + h(j) - .1)
        q = off((a - 5) % n, sg * (tr.b[(a - 5) % n, side] + 3.4)); z_ = zat(*q)
        if z_ is not None:
            put("snowman", *q, max(z_, own[(a - 5) % n, side]) + .25, yaw(-sg * tr.nl[(a - 5) % n] - tr.t[(a - 5) % n]), 1.15)
    # ---- the timber bridge
    r = span(g0, g1); H = 5.7; RI = 8.7; bo = lambda j, side: tr.b[j, side] + .30
    for side, sg in ((0, 1), (1, -1)):
        P = np.array([[[*off(j, sg * u), tr.height(j, np.array([sg * u]))[0] - .01] for u in np.linspace(tr.w[j] - .02, tr.b[j, side] + (.55 if bridge[j] else -.05), 3)] for j in span((g0 - 3) % n, (g1 + 3) % n)]); sgrid(P, TIM2, sg < 0, "Timber")  # boards, and a few more at each end where the snow has blown thin
        for lo, hi in ((-.45, .55), (.75, 1.10), (H - .30, H + .10)):  # long timbers
            P = np.array([[[*off(j, sg * (bo(j, side) + u)), own[j, side] + v] for u, v in ((-.10, lo), (-.10, hi), (.14, hi), (.14, lo), (-.10, lo))] for j in r]); sgrid(P, TIM, sg < 0, "Timber")
        P = np.array([[[*off(j, sg * (bo(j, side) + u)), own[j, side] + v] for u, v in ((.16, -1.6), (.16, 1.75), (.24, 1.75), (.24, -1.6), (.16, -1.6))] for j in r]); sgrid(P, DRK, sg < 0, "Timber")  # weatherboards
        for k, j in enumerate(r[::2]):
            e = off(j, sg * bo(j, side)); z0 = own[j, side]; beam("Timber", (*e, z0 - .3), (*e, z0 + H), .30, .30, TIM)
            j2 = r[min(2 * k + 2, len(r) - 1)]; e2 = off(j2, sg * bo(j2, side)); z2 = own[j2, side]
            if j2 != j:
                (beam("Timber", (*e, z0 + 1.1), (*e2, z2 + H - .3), .16, .24, TIM2) if k < len(r) // 4 else beam("Timber", (*e, z0 + H - .3), (*e2, z2 + 1.1), .16, .24, TIM2))
            f = off(j, sg * (bo(j, side) - 1.5)); beam("Timber", (*e, z0 + H - 1.5), (*f, z0 + H - .05), .20, .20, TIM2)
    for k, j in enumerate(r[::2]):  # ties, rafters, a lamp in every second frame
        a, b = off(j, bo(j, 0) + .5), off(j, -bo(j, 1) - .5); z_ = tr.z[j]; m_ = (a + b) / 2; beam("Timber", (*a, z_ + H), (*b, z_ + H), .26, .32, TIM); beam("Timber", (*(a + tr.nl[j] * .7), z_ + H - .1), (*m_, z_ + RI), .18, .22, TIM2); beam("Timber", (*(b - tr.nl[j] * .7), z_ + H - .1), (*m_, z_ + RI), .18, .22, TIM2); beam("Timber", (*m_, z_ + H), (*m_, z_ + RI), .20, .20, TIM)
        if k % 2 == 1:
            beam("Matte", (*m_, z_ + H - .1), (*m_, z_ + H - .75), .03, .03, (.03, .03, .03)); bx("Glow", *m_, z_ + H - 1.05, .24, .24, .32, (1, .66, .30), math.atan2(*tr.t[j][::-1]))
    prof = lambda j, dz, ov: [(*off(j, bo(j, 0) + ov), tr.z[j] + H - .45 + dz), (*((off(j, bo(j, 0)) + off(j, -bo(j, 1))) / 2), tr.z[j] + RI + dz), (*off(j, -bo(j, 1) - ov), tr.z[j] + H - .45 + dz)]
    rr = np.r_[[(g0 - 1) % n], r, [(g1 + 1) % n]]; P = np.array([prof(j, .10, 1.5) for j in rr]); sgrid(P, DRK, False, "Timber"); sgrid(P, DRK, True, "Timber")
    P = np.array([[(*(off(j, (bo(j, 0) + 1.65) * f) if f > 0 else off(j, (bo(j, 1) + 1.65) * f)), tr.z[j] + (H - .45) + (RI - H + .45) * (1 - abs(f)) + .14 + .55 * (1 - abs(f) ** 7) + .10 * lump(j * ds, 7, 12)) for f in (1, .985, .9, .6, .3, 0, -.3, -.6, -.9, -.985, -1)] for j in rr]); me.grid("Bank", P, np.zeros(P.shape), np.ones(P.shape[:2] + (2,)), flip=False)
    for j, s_ in ((g0, -1), (g1, 1)):  # gables: boards above the opening, the year it was last on fire
        a, b = bo(j, 0), -bo(j, 1); p = tr.p[j] + tr.t[j] * s_ * 1.2; m_ = (a + b) / 2; face(p, tr.nl[j], tr.z[j], [(b - 1.4, H - .5), (b + .3, H - .5), (b + 1.8, H - .1), (a - 1.8, H - .1), (a - .3, H - .5), (a + 1.4, H - .5), (m_, RI + .1)], TIM2, "Timber")
        for sg, side in ((1, 0), (-1, 1)):
            e = tr.p[j] + tr.t[j] * s_ * 1.2 + tr.nl[j] * sg * (tr.b[j, side] + .45); bx("Stone", *e, tr.z[j] - 9, 1.5, 1.1, 10.6, STO, math.atan2(*tr.t[j][::-1])); bx("Bank", *e, tr.z[j] + 1.6, 1.6, 1.2, .3, (0, 0, 0), math.atan2(*tr.t[j][::-1])); beam("Timber", (*e, tr.z[j] + 1.6), (*e, tr.z[j] + H), .34, .34, TIM)
    for f in (-15., 15.):  # stone piers in the gorge
        j = (v0 + int(f / ds)) % n; bx("Stone", *tr.p[j], tr.z[j] - 34, 3.0, 2 * tr.w[j] + 2.2, 32.4, STO, math.atan2(*tr.t[j][::-1])); bx("Stone", *tr.p[j], tr.z[j] - 1.9, 3.8, 2 * tr.w[j] + 3.4, .7, STO2, math.atan2(*tr.t[j][::-1]))
    for u in np.linspace(-.8, .8, 5):  # beams under the deck
        P = np.array([[[*off(j, u * tr.w[j] + a), tr.z[j] - v] for a, v in ((-.2, .30), (-.2, 1.2), (.2, 1.2), (.2, .30))] for j in r]); sgrid(P, DRK, True, "Timber")
    P = np.array([[[*off(j, u), tr.z[j] - .30] for u in (tr.b[j, 0] + .5, -tr.b[j, 1] - .5)] for j in r]); sgrid(P, DRK, True, "Timber")
    # ---- the railway viaduct
    nl_, nr_ = 6, 6; us0, us1 = -(nl_ + .5) * BAY, (nr_ + .5) * BAY; W2 = 2.5; rows = []; rad = BAY / 2 - 1.55; SPR = 1.5
    for k in range(-nl_, nr_ + 1):
        c0 = k * BAY
        for q_ in [-BAY / 2, -rad - 1e-3] + list(-rad * np.cos(np.linspace(0, math.pi, 15))) + [rad + 1e-3, BAY / 2]:
            u = c0 + q_; pr = abs(q_) > rad; dep = SPR + rad - math.sqrt(max(rad * rad - q_ * q_, 0)); g_ = zat(*rail(u)); zb = min((g_ if g_ is not None else 60) - 4, ZD - dep) if pr else ZD - dep; bat = .035 * max(0, ZD - 9 - zb)
            rows.append([(*rail(u, W2), ZD), (*rail(u, W2 + (bat if pr else 0)), zb), (*rail(u, -W2 - (bat if pr else 0)), zb), (*rail(u, -W2), ZD)])
    A = np.array(rows); c = np.zeros(A.shape); c[:] = STO2; c[:, 1:3] = STO
    for a, b in ((0, 1), (1, 2), (2, 3)):
        sgrid(A[:, [a, b]], c[:, [a, b]], True); sgrid(A[:, [a, b]], c[:, [a, b]] * .8, False)
    uu = np.arange(us0 - 6, us1 + 6.1, 2.); P = np.array([[(*rail(u, o), ZD + v) for o, v in ((-W2 - .35, -.5), (-W2 - .35, .95), (-W2 - .02, .95), (-W2 - .02, .12), (W2 + .02, .12), (W2 + .02, .95), (W2 + .35, .95), (W2 + .35, -.5), (-W2 - .35, -.5))] for u in uu]); c = np.zeros(P.shape); c[:] = STO2; sgrid(P, c, False); sgrid(P, c, True)
    for o0, o1 in ((-W2 - .40, -W2 + .03), (W2 - .03, W2 + .40)):  # snow along the parapets
        P = np.array([[(*rail(u, o), ZD + v) for o, v in ((o0, .94), (o0 + .06, 1.12), (o1 - .06, 1.12), (o1, .94))] for u in uu]); me.grid("Bank", P, np.zeros(P.shape), np.ones(P.shape[:2] + (2,)), flip=True); me.grid("Bank", P, np.zeros(P.shape), np.ones(P.shape[:2] + (2,)), flip=False)
    P = np.array([[(*rail(u, o), ZD + v) for o, v in ((-W2 + .02, .30), (-1.1, .17), (0, .15), (1.1, .17), (W2 - .02, .30))] for u in uu]); me.grid("Bank", P, np.full(P.shape, (.2, 0, 0)), np.ones(P.shape[:2] + (2,)), flip=True); me.grid("Bank", P, np.full(P.shape, (.2, 0, 0)), np.ones(P.shape[:2] + (2,)), flip=False)
    for o in (-.5, .5):
        P = np.array([[(*rail(u, o + e), ZD + .30 + v) for e, v in ((-.05, -.12), (-.05, .02), (.05, .02), (.05, -.12))] for u in uu]); me.grid("Matte", P, np.full(P.shape, (.20, .16, .14)), None, flip=True); me.grid("Matte", P, np.full(P.shape, (.20, .16, .14)), None, flip=False)
    for u, s_ in ((us0 - 6, -1), (us1 + 6, 1)):  # tunnel mouths
        p = rail(u); N = (rail(u, 1) - rail(u)); T = (rail(u + 1) - rail(u)) * s_; t = np.linspace(0, math.pi, 13); ar = [(-2.35 * math.cos(q), 2.9 + 2.35 * math.sin(q)) for q in t]; W = 7.5
        face(p, N, ZD, [(-W, -9), (-2.35, -9)] + ar + [(2.35, -9), (W, -9), (W, 6.4), (3.4, 8.2), (-3.4, 8.2), (-W, 6.4)], STO2); face(p + T * 2.2, N, ZD, [(-2.6, -1), (2.6, -1), (2.6, 5.6), (-2.6, 5.6)], (.012, .012, .014), "Matte")
        for a, b in zip(ar[:-1], ar[1:]):
            m_ = np.array((0, 2.9)); a, b = np.array(a), np.array(b); a2, b2 = m_ + (a - m_) * 1.22, m_ + (b - m_) * 1.22; g = p - T * .12; q = [(*(g + N * w_[0]), ZD + w_[1]) for w_ in (a, b, b2, a2)]; me.add("Stone", q, [(0, 1, 2), (0, 2, 3)], (.58, .56, .52), [(0, 0)] * 4); me.add("Stone", q[::-1], [(0, 1, 2), (0, 2, 3)], (.58, .56, .52), [(0, 0)] * 4)
        P = np.array([[(*(p + T * v + N * w_), ZD + h) for v, h in ((-.5, .0), (-.45, .45), (1.4, .5))] for w_, _ in ((-W, 0), (W, 0))]); P[:, :, 2] += 6.3; me.grid("Bank", P, np.zeros(P.shape), np.ones(P.shape[:2] + (2,))); me.grid("Bank", P, np.zeros(P.shape), np.ones(P.shape[:2] + (2,)), flip=True)
    # ---- the cable car: valley station behind the promenade, mountain station on the alp
    c0, c1 = np.array((-236., -178.)), np.array((118., 338.)); cd = (c1 - c0) / np.linalg.norm(c1 - c0); CL = np.linalg.norm(c1 - c0); cn = np.array((-cd[1], cd[0])); ca = math.atan2(cd[1], cd[0]); boxes = []
    zs = [zat(*c0) + .2, zat(*c1) + .2]; put("talstation", *(c0 - cd * 1.5), zs[0], yaw(cd)); put("talstation", *(c1 + cd * 1.5), zs[1], yaw(-cd)); boxes += [(*(c0 - cd * 1.5), yaw(cd), 15, 13), (*(c1 + cd * 1.5), yaw(-cd), 15, 13)]
    sup = [(0., zs[0] + 6.6)]
    for f in (.13, .30, .48, .66, .85):
        q = c0 + cd * CL * f; z_ = zat(*q); put("mast", *q, z_ - .3, ca, 1.12); sup.append((f * CL, z_ + 17 * 1.12 + .1)); boxes.append((q[0], q[1] - 1, 0, 3, 3))
    sup.append((CL, zs[1] + 6.6)); cable = []
    for (u0, z0), (u1, z1) in zip(sup[:-1], sup[1:]):
        for f in np.linspace(0, 1, 9)[:-1]:
            cable.append((u0 + (u1 - u0) * f, z0 + (z1 - z0) * f - 4 * f * (1 - f) * (u1 - u0) * .022))
    cable.append(sup[-1]); cb = np.array(cable)
    for sg in (-1, 1):
        for dz in (0,):
            P = np.array([[(*(c0 + cd * u + cn * sg * 2.8 * w_), z_ + h) for w_, h in ((.988, 0), (1.012, 0), (1, .05), (.988, 0))] for u, z_ in cb]); me.grid("Matte", P, np.full(P.shape, .05), None, flip=False); me.grid("Matte", P, np.full(P.shape, .05), None, flip=True)
    # ---- buildings
    CW = [10.4, 12.8, 8.6, 11.4, 14.2]; CD = 11.5; SHOP = {1, 4}

    def clear(x, y, a, w, dd, pad):
        ca_, sa_ = math.cos(a), math.sin(a)
        for u in np.linspace(-.5, .5, 4):
            for v in np.linspace(0, 1, 4):
                q = (x + ca_ * u * w - sa_ * v * dd, y + sa_ * u * w + ca_ * v * dd); e, j = kd.query(q)
                if e < tr.b[j].max() + pad:
                    return False
                if abs((np.array(q) - c0) @ cn) < 7 and -4 < (np.array(q) - c0) @ cd < CL and w < 40:
                    return False
        return True

    def pts(b):
        c, s = math.cos(b[2]), math.sin(b[2]); return [(b[0] + c * u * b[3] / 2 - s * v * b[4], b[1] + s * u * b[3] / 2 + c * v * b[4]) for u, v in ((-1, 0), (1, 0), (1, 1), (-1, 1))]

    def overlap(b):
        for o in boxes:
            if math.hypot(o[0] - b[0], o[1] - b[1]) > max(b[3], b[4]) + max(o[3], o[4]) + 2:
                continue
            A, B = pts(b), pts(o); sep = False
            for ang in (b[2], b[2] + math.pi / 2, o[2], o[2] + math.pi / 2):
                a_ = (math.cos(ang), math.sin(ang)); pa = [p[0] * a_[0] + p[1] * a_[1] for p in A]; pb = [p[0] * a_[0] + p[1] * a_[1] for p in B]
                if max(pa) < min(pb) + .05 or max(pb) < min(pa) + .05:
                    sep = True; break
            if not sep:
                return True
        return False
    at = lambda a, b: tr.p[0] + tr.t[0] * a + tr.nl[0] * b
    ch = np.array((-541., -216.)); cha = yaw((.98, -.12)); zc = zat(*ch) + .1; put("kirche", *ch, zc, cha); boxes.append((*ch, cha, 13, 28))
    ho = np.array((205., -236.)); hoa = yaw((-.10, -1)); zh = zat(*ho) + .3; put("hotel", *ho, zh, hoa); boxes.append((*(ho - np.array((0, 7))), hoa, 52, 24))
    stands = []
    for k in (-66, -26):  # the stands are behind the promenade side, so that the lake stays in view
        q = at(k, -(tr.b[0, 1] + 2.6)); zq = tr.z[0] - .3; put("sitz", *q, zq, yaw(tr.nl[0])); boxes.append((*q, yaw(tr.nl[0]), 38, 11)); stands.append((q, zq, tr.nl[0], tr.t[0]))
        for r_ in range(10):
            for c in np.arange(-17, 17.2, .62):
                if rng.random() < .84:
                    loc = q - tr.nl[0] * (r_ * .85 + .55) + tr.t[0] * c; put(f"person{rng.integers(6)}", *loc, zq + 1.6 + (r_ + 1) * .46 + .02, yaw(tr.nl[0]), rng.uniform(.9, 1.08))
    j = near(-420, 193); q = off(j, -(tr.b[j, 1] + 5.)); sa_ = yaw(tr.nl[j]); put("sagi", *q, own[j, 1] + .5, sa_); boxes.append((*q, sa_, 25, 11))
    for k in range(5):
        jj = near(-420 + 26 + k * 9, 194); q = off(jj, -(tr.b[jj, 1] + 4.2)); put("logs", *q, own[jj, 1] + .25, math.atan2(*tr.t[jj][::-1]) + rng.normal(0, .05)); boxes.append((*q, 0, 7, 5))
    nh = [0]

    def house(k, x, y, z, a):
        put(f"chalet{k}", x, y, z, a, 1, rng.uniform(.80, 1.12)); boxes.append((x, y, a, CW[k] + 2.0, CD + 1)); nh[0] += 1

    def frontage(a, b, side, setback, gap, skip=0.):
        sg = 1 if side == 0 else -1; s = a * ds; e = s + ((b - a) % n) * ds; last = -1
        while s < e:
            k = int(rng.integers(0, 5)); k = (k + 1) % 5 if k == last else k; last = k; w = CW[k] + 2.6; j = int((s + w / 2) / ds) % n; an = yaw(-sg * tr.nl[j]) + rng.normal(0, .05); q = off(j, sg * (tr.b[j, side] + setback + rng.uniform(0, 1.6)))
            if rng.random() >= skip and clear(*q, an, w, CD, setback * .5) and not overlap((*q, an, w, CD)):
                zq = zat(*q); house(k, *q, max(own[j, side] - 1.2, min(zq, own[j, side] + 2.0)) + .05, an); s += w + gap * rng.random()
            else:
                s += 2.5
    frontage(near(-140, -250), near(-392, -248), 1, 9.0, 5.0); frontage(near(-484, -186), near(-470, 24), 0, 5.0, 4.); frontage(near(-482, -160), near(-440, -30), 1, 4.6, 4.0); frontage(near(-440, -10), near(-505, 90), 1, 5.0, 5.0, .1); frontage(near(-480, 40), near(-500, 130), 0, 5.0, 7., .1)
    # the village climbs behind the front row
    cand = rng.uniform((-620, -225), (-60, 70), (6000, 2)); order = np.argsort(cand[:, 1] * .4 + np.abs(cand[:, 0] + 420) * .35 + rng.uniform(0, 26, len(cand))); cnt = 0
    for o in order:
        x_, y_ = cand[o]; z_ = zat(x_, y_); zb = zat(x_, y_ + 11)
        if z_ is None or zb is None or abs(zb - z_) > 7 or rng.random() > .5 * math.exp(-((x_ + 440) / 210) ** 2 - ((y_ + 130) / 110) ** 2) + .02:
            continue
        k = int(rng.integers(0, 5)); a = rng.normal(0, .22) + rng.choice([0, 0, 0, math.pi / 2, -math.pi / 2])
        if clear(x_, y_, a, CW[k] + 2, CD, 5) and not overlap((x_, y_, a, CW[k] + 6, CD + 5)):
            house(k, x_, y_, min(z_, zb) + .3, a); cnt += 1
        if cnt > 44:
            break
    for x_, y_ in ((300, -208), (372, -196), (120, -160), (60, -210), (260, -150), (20, 300), (180, 330), (240, 296), (560, -60), (480, 60), (-330, 70), (620, -60), (-640, -330)):  # farms and people who like it quieter
        z_ = zat(x_, y_); a = rng.normal(0, .3)
        if z_ is not None and clear(x_, y_, a, 12, CD, 5) and not overlap((x_, y_, a, 14, 13)):
            house(int(rng.choice([0, 2, 3])), x_, y_, min(z_, zat(x_, y_ + 10) or z_) + .3, a)
    for x_, y_ in ((-24, 336), (76, 336), (150, 446), (20, 440), (250, 420), (-90, 60), (150, 40), (330, -30), (-260, -90), (640, 60), (440, -10), (720, -140)):
        z_ = zat(x_, y_); a = rng.uniform(-.6, .6)
        if z_ is not None and clear(x_, y_, a, 7, 7, 3) and not overlap((x_, y_, a, 8, 8)):
            put("stadel", x_, y_, z_ + .1, a); boxes.append((x_, y_, a, 8, 8))
    # ---- snow, slush, ice, painted woods for the far slopes
    n1 = C.noise2(x, y, 21, 3, 30); n2 = C.noise2(x, y, 22, 2, 8); col = np.tile(np.array(SNOW), (len(V), 1)) * (1 + .035 * n1[:, None])
    vg = np.clip(1 - np.maximum(out - .2, 0) / 3.4, 0, 1) * (d < lim + .3) * (.62 + .7 * n2) * np.where(sdt[i] < 0, .15, 1); vg = np.maximum(vg, .5 * town[i] * (d < lim + 9) * (.6 + n2)); vg = np.clip(vg, 0, 1)[:, None]; col = col * (1 - vg) + np.array((.40, .385, .37)) * vg
    icy = np.clip(-sd / 3, 0, 1); wood = np.clip((d - 170) / 160, 0, 1) * np.clip(sd / 40, 0, 1) * np.clip(.75 + 1.6 * C.noise2(x, y, 31, 3, 190), 0, 1) * np.clip((560 - z) / 160, 0, 1) * np.clip((nz - .45) * 5, 0, 1)
    me.add("Terrain", V, F, col, np.c_[icy, wood])
    # ---- mountains out to the horizon, tucked a little under the edge of the near ground
    th = np.linspace(0, 2 * np.pi, 361); ro = np.r_[np.linspace(900, 1700, 10), np.geomspace(1760, 7200, 44)]; X_ = 80 + ro[:, None] * np.cos(th); Y_ = -40 + ro[:, None] * np.sin(th); Z_ = natural(X_, Y_).reshape(X_.shape)
    inside = (X_ > -1230) & (X_ < 1450) & (Y_ > -1230) & (Y_ < 1170); Z_ = np.where(inside, np.minimum(Z_, natural(X_, Y_).reshape(X_.shape)) - 26, Z_ - 1.); w_ = np.clip(.62 + 1.6 * C.noise2(X_, Y_, 31, 3, 190) + .5 * C.noise2(X_, Y_, 32, 3, 60), 0, 1) * np.clip((560 - Z_) / 160, 0, 1); P = np.stack([X_, Y_, Z_], -1); me.grid("Peaks", P, np.full(P.shape, 1.) * SNOW, np.stack([np.zeros_like(w_), w_], -1))
    # ---- people, stalls, lanterns
    g = S(4); put("gantry", *tr.p[g], tr.z[g], math.atan2(tr.t[g][1], tr.t[g][0]) + math.pi / 2)

    def crowd(a, b, side, lo, hi, p):
        sg = 1 if side == 0 else -1
        for j in span(a, b):
            for _ in range(3):
                if rng.random() < p:
                    q = off(j, sg * (tr.b[j, side] + rng.uniform(lo, hi))) + rng.uniform(-1, 1, 2); z_ = zat(*q)
                    if z_ is not None and kd.query(q)[0] > tr.b[j, side] + 1.9 and not any(math.hypot(q[0] - b_[0], q[1] - b_[1]) < 4 for b_ in boxes):
                        put(f"person{rng.integers(6)}", *q, z_ + .02, yaw(-sg * tr.nl[j]) + rng.normal(0, .4), rng.uniform(1.5, 1.75))
    crowd(near(-60, -252), near(-400, -247), 0, 2.4, 6., .30); crowd(near(-110, -250), near(-400, -247), 1, 2.4, 6., .34); crowd(near(-456, -230), near(-440, -26), 0, 2.2, 4.6, .34); crowd(near(-484, -186), near(-440, -26), 1, 2.2, 4.4, .30); crowd(near(-440, -26), near(-500, 100), 0, 2.2, 4.4, .18)
    for (x0, y0), (x1, y1), side, p in (((-240, 192), (-215, 256), 1, .5), ((-470, 300), (-450, 366), 0, .5), ((-40, 368), (180, 396), 1, .42), ((0, 380), (120, 404), 0, .25), ((556, 80), (570, 0), 0, .4), ((470, -70), (470, -130), 1, .4), ((672, -240), (650, -320), 0, .35), ((440, -380), (180, -380), 1, .20), ((110, -362), (40, -290), 1, .4)):
        crowd(near(x0, y0), near(x1, y1), side, 2.3, 6.5, p)
    for k, a in enumerate(np.arange(24, 130, 5.6)):  # the market
        q = at(a, -(tr.b[S(a), 1] + 4.4 + .5 * (k % 2)))
        if not overlap((*q, yaw(tr.nl[0]), 4, 3)) and kd.query(q)[0] > 14:
            put("huette", *q, zat(*q) + .02, yaw(tr.nl[0]) + rng.normal(0, .04)); boxes.append((*q, yaw(tr.nl[0]), 4, 3))
    along(near(-40, -254), near(-400, -247), 0, 15., 6.2, lambda q, z, an, sg, j: put("laterne", *q, zat(*q), an)); along(near(-420, -245), near(-500, 80), 0, 17., 2.7, lambda q, z, an, sg, j: put("laterne", *q, (zat(*q) or z), an)); along(near(-470, -120), near(-470, 24), 1, 17., 2.7, lambda q, z, an, sg, j: put("laterne", *q, (zat(*q) or z), an)); along(near(110, -364), near(-30, -256), 0, 14., 2.8, lambda q, z, an, sg, j: put("laterne", *q, (zat(*q) or z), an))
    for q, a in (((64, 372), 0), ((72, 371.5), .1), ((80, 372), -.1)):  # the horns are longer than the players
        put("alphorn", *q, zat(*q), yaw((-.2, 1)) + a)
    for q, a in (((96, 369), .2), ((104, 371), 0), ((-14, 356), .1)):
        put("huette", *q, zat(*q) + .05, yaw((-.1, 1)) + a); boxes.append((*q, 0, 4, 4))
    # ---- on the ice
    for k in range(26):
        a, r_ = rng.uniform(0, 6.28), 95 * math.sqrt(rng.random()); q = np.array((-240., -420.)) + r_ * np.array((math.cos(a) * 1.8, math.sin(a) * .8))
        if lake(*q)[0][0] < -14 and kd.query(q)[0] > 40 and not overlap((*q, 0, 5, 5)):
            put("icehut", *q, .02, rng.uniform(0, 6.28), rng.uniform(.95, 1.15)); boxes.append((*q, 0, 5, 5)); put(f"person{rng.integers(6)}", q[0] + 2.2, q[1] - 1.0, .02, rng.uniform(0, 6.28), 1.6)
    for k in range(3):  # curling, three sheets, no hurry
        c_ = np.array((250. + k * 6.5, -338.))
        for _ in range(9):
            q = c_ + rng.normal(0, 1, 2) * (1.1, 3.2) + (0, rng.choice([-13, 13])); put(f"stein{rng.integers(2)}", *q, .03, rng.uniform(0, 6))
        for y_ in (-18, -5, 6, 17):
            put(f"person{rng.integers(6)}", c_[0] + rng.uniform(-2, 2), c_[1] + y_, .02, rng.uniform(0, 6.28), 1.6)
    for k in range(34):
        q = rng.uniform((-380, -345), (-40, -292)); put(f"person{rng.integers(6)}", *q, .02, rng.uniform(0, 6.28), rng.uniform(1.2, 1.7)) if lake(*q)[0][0] < -8 else None
    for k in range(46):  # skiers on the hotel slope and the alp
        q = rng.uniform((40, -150), (320, 180)) if k < 30 else rng.uniform((-20, 300), (230, 350)); z_ = zat(*q)
        if z_ is not None and kd.query(q)[0] > 26:
            put(f"skier{rng.integers(3)}", *q, z_ + .02, rng.uniform(-2.2, -.9), rng.uniform(1.1, 1.25))
    for r_ in range(6):  # racks that hold the avalanche back
        for k in range(9):
            q = np.array((742. + r_ * 17, -300. + k * 15 + (r_ % 2) * 7)); z_ = zat(*q)
            if z_ is None or kd.query(q)[0] < 26:
                continue
            for e in (-1, 1):
                beam("Timber", (q[0] + 1.6, q[1] + e * 4.6, z_ - 1), (q[0], q[1] + e * 4.6, z_ + 3.2), .22, .22, TIM2)
            for v in (.5, 1.1, 1.7, 2.3, 2.9):
                beam("Timber", (q[0] + 1.2 - v * .38, q[1] - 5.2, z_ + v), (q[0] + 1.2 - v * .38, q[1] + 5.2, z_ + v), .14, .22, TIM)
    # ---- printed boards along the snow
    def boards(a, b, side, gap=3, start=0, h0=.22, hh=.80):
        sg = 1 if side == 0 else -1; k = start
        for j in range(a, a + (b - a) % n, gap):
            i0, i1 = j % n, (j + 2) % n; e = [off(q, sg * (tr.b[q, side] - .06)) for q in (i0, i1)]; z0, z1 = own[i0, side], own[i1, side]; P = [(*e[0], z0 + h0), (*e[1], z1 + h0), (*e[1], z1 + h0 + hh), (*e[0], z0 + h0 + hh)]; r_ = k % 8; P = [P[1], P[0], P[3], P[2]] if sg < 0 else P
            me.add("Ads", P, [(0, 1, 2), (0, 2, 3)], None, [(0, r_ / 8), (1, r_ / 8), (1, (r_ + 1) / 8), (0, (r_ + 1) / 8)]); k += 1
    boards(near(-20, -254), near(-330, -250), 0); boards(near(-20, -254), near(-120, -250), 1, 3, 4); boards(near(-420, 190), near(-300, 192), 0, 4, 2); boards(near(40, 394), near(200, 388), 0, 4, 5); boards(near(420, -380), near(200, -380), 0, 5, 3); boards(near(560, -168), near(640, -186), 0, 4, 1)
    # ---- the forest
    grid = {}; cell = 4.2

    def free(x, y, r):
        ci, cj = int(x // cell), int(y // cell); R = int(r // cell) + 1
        for a in range(ci - R, ci + R + 1):
            for b in range(cj - R, cj + R + 1):
                for (u, v, q) in grid.get((a, b), ()):
                    if (u - x) ** 2 + (v - y) ** 2 < max(r, q) ** 2:
                        return False
        return True
    BX = np.array([(b[0] - math.sin(b[2]) * b[4] / 2, b[1] + math.cos(b[2]) * b[4] / 2, math.hypot(b[3], b[4]) / 2) for b in boxes]); rl_ = np.array([rail(u) for u in np.arange(us0 - 4, us1 + 5, 3.)]); RK = C.cKDTree(rl_)
    cand = rng.uniform((-900, -470), (1000, 720), (190000, 2)); dc, ic, lc = tr.nearest(cand); first = np.argsort(np.where(dc - tr.b[ic].max(1) < 58, 0, 1), kind="stable"); cand, dc, ic, lc = cand[first], dc[first], ic[first], lc[first]
    limc = np.where(lc > 0, tr.b[ic, 0], tr.b[ic, 1]); sdc, _ = lake(cand[:, 0], cand[:, 1]); den = C.noise2(cand[:, 0], cand[:, 1], 51, 3, 90); tv = C.cKDTree(V[:, :2]); _, iv = tv.query(cand); nzc = nz[iv]; lawn = lambda x, y: max(math.exp(-(((x - 90) / 170) ** 2 + ((y - 352) / 62) ** 2) ** 2), math.exp(-(((x - 180) / 120) ** 2 + ((y + 150) / 130) ** 2) ** 2), .9 * math.exp(-(((x - 30) / 60) ** 2 + ((y - 60) / 130) ** 2) ** 2))
    cnt = 0; low = 0
    for (x_, y_), dd, lm, s_, de, nn, ci_, la in zip(cand, dc, limc, sdc, den, nzc, ic, lc):
        cl = dd - lm
        if cl < 3.4 or cl > 360 or s_ < 5 or nn < .50 or (drop[ci_] > .5 and dd < lm + 5) or abs((x_ - c0[0]) * cn[0] + (y_ - c0[1]) * cn[1]) < 7.5 and -12 < (x_ - c0[0]) * cd[0] + (y_ - c0[1]) * cd[1] < CL + 10:
            continue
        if rng.random() < lawn(x_, y_) * 1.25 or (town[ci_] and cl < 34 and rng.random() < .72) or (BX.size and (np.hypot(BX[:, 0] - x_, BX[:, 1] - y_) < BX[:, 2] * .86 + 2.2).any()) or RK.query((x_, y_))[0] < 7:
            continue
        r_ = 3.5 + max(0, cl - 30) * .052 + max(0, -de - .16) * 8
        if not free(x_, y_, r_):
            continue
        z_ = zat(x_, y_)
        if z_ is None:
            continue
        if cl < 9 and rng.random() < .40:
            if low < 900 and cl > 3.8 and rng.random() < .55:
                put(f"mound{rng.integers(2)}" if rng.random() < .72 else f"srock{rng.integers(3)}", x_, y_, z_ - .12, rng.uniform(0, 6.28), rng.uniform(.7, 1.4), rng.uniform(.94, 1.0)); low += 1; grid.setdefault((int(x_ // cell), int(y_ // cell)), []).append((x_, y_, 2.6))
            continue
        grid.setdefault((int(x_ // cell), int(y_ // cell)), []).append((x_, y_, r_)); cnt += 1; edge = cl < 15
        if (edge and rng.random() < .16) or (s_ < 30 and rng.random() < .30):
            put(f"rime{int(rng.random() < .4)}", x_, y_, z_ - .15, rng.uniform(0, 6.28), rng.uniform(.75, 1.2), rng.uniform(.9, 1.08))
        else:
            put(f"tanne{rng.choice([0, 0, 1, 1, 2])}", x_, y_, z_ - .2, rng.uniform(0, 6.28), rng.uniform(.58, 1.12) * (.82 if edge else 1), rng.uniform(.78, 1.22))
        if cnt > 10400:
            break
    r_ = np.arange(us0 - 24, us1 + 24.1, 4.)
    data = tr.json(name="Stillwald", env="alpine", inst=inst, sectors=[S(1290), S(2480)], gallery=[int(g0), int(g1)], ice=[int(ice0), int(ice1)], bell=[round(float(ch[0]), 1), round(float(zc + 19), 1), round(float(-ch[1]), 1)],
                   rail=[[round(float(v), 2) for v in (*rail(u), ZD + .32)] for u in r_], cable=[[round(float(v), 2) for v in (*(c0 + cd * u), z_)] for u, z_ in cb],
                   corners=[dict(name=nm, at=near(*p)) for nm, p in (("Kirchplatz", (-476, -205)), ("Sägerei", (-500, 135)), ("Erste Kehre", (-194, 222)), ("Zweite Kehre", (-480, 334)), ("Viadukt", (-136, 344)), ("Alp Stille", (128, 404)), ("Holzbrücke", (330, 265)), ("Schlittelweg", (580, 44)), ("Murmeltier", (458, -88)), ("Lawinenzug", (668, -220)), ("Das Eis", (424, -380)), ("Bootshaus", (66, -318)))])
    C.save("stillwald", tr, me, data, smooth=("Terrain", "Road", "Kerb", "Bank", "Peaks"))
    print({k: len(v) for k, v in sorted(inst.items())}); print("chalets", nh[0], "trees", cnt, "lap estimate", round(tr.lap_time()[0], 1)); print("bridge", g0 * ds, g1 * ds, "ice", ice0 * ds, ice1 * ds, "rail crosses", cross * ds, "clearance", ZD - tr.z[cross])
    return tr


if __name__ == "__main__":
    build()
