"""Vaufagne: a river under white cliffs, a slate village, a mill bridge, a hill that nobody believes, seven hundred metres of beeches, a moor with its own weather, a slate quarry, and the stop of the 14."""
import math
import numpy as np
from scipy.interpolate import RBFInterpolator
from kit.core import box
from tracks import common as C
from tracks.layouts import vaufagne


def yaw(v):  # props face -y; heading so that -y points along v
    return math.atan2(v[1], v[0]) + math.pi / 2


LV = 2.2  # the river
RIVER = [(3600, 500), (2400, -60), (1700, -80), (1300, -40), (1060, -120), (930, -230), (850, -312), (750, -346), (620, -350), (470, -347), (300, -346), (100, -346), (-100, -346), (-300, -346), (-420, -358), (-530, -392), (-650, -396), (-745, -345), (-810, -245), (-920, -170), (-1100, -190), (-1350, -330), (-1800, -300), (-2500, -620), (-3600, -500)]
BROOK = [(140, 236, 97.), (20, 210, 87.), (-120, 176, 72.), (-250, 160, 56.), (-370, 170, 41.), (-460, 165, 29.), (-515, 130, 20.), (-542, 86, 14.6), (-553, 52, 11.2), (-557, 32, 10.4), (-558, 27, 3.4), (-558, 0, 3.1), (-562, -40, 2.9), (-575, -90, 2.7), (-600, -160, 2.6), (-610, -240, 2.4), (-606, -330, LV), (-606, -388, LV)]
LAND = [(-300, -215, 20), (-200, -215, 25), (-80, -215, 27), (40, -215, 28), (150, -215, 30), (260, -210, 29), (400, -190, 30), (520, -205, 26), (620, -215, 22), (700, -190, 20), (-340, -130, 22), (-200, -110, 44), (0, -110, 54), (-300, 0, 42), (-150, 20, 60), (0, 20, 68), (90, 20, 72), (90, -60, 68), (100, 90, 78), (-450, 30, 22), (-440, 90, 30), (-500, 60, 17), (-560, 130, 27), (-545, 200, 42), (-470, 240, 52), (-500, 330, 64), (-340, 240, 66), (-300, 90, 54), (-150, 250, 82), (0, 130, 82), (60, 300, 98), (180, 170, 88), (-380, 360, 76), (-200, 360, 86), (0, 370, 97), (120, 350, 103), (400, 200, 99), (550, 200, 107), (660, 210, 110), (500, 20, 82), (400, 30, 70), (620, -30, 72), (700, 0, 82), (560, -60, 52), (700, -70, 48), (400, -10, 60),
        (-300, 540, 88), (0, 560, 104), (200, 540, 110), (400, 430, 113), (600, 450, 116), (800, 430, 115), (940, 260, 110), (900, 90, 101), (860, -20, 74), (880, -110, 44), (870, -190, 24), (850, -260, 9), (780, -312, 6.6), (640, -326, 6.4), (500, -322, 6.4), (300, -322, 7.1), (100, -322, 7.1), (-100, -322, 7.1), (-300, -322, 7.1), (-440, -322, 6.8), (-520, -350, 6.2),
        (-500, -230, 11.5), (-480, -140, 15.5), (-540, -110, 9.5), (-560, -190, 7), (-660, -300, 6), (-660, -180, 9), (-680, -80, 16), (-720, 0, 34), (-720, 120, 60), (-700, 230, 78), (-720, 360, 90), (-640, 460, 86), (-480, 520, 86), (-330, -260, 9.6), (-250, -262, 9.4), (-100, -262, 9.2), (0, -262, 9), (120, -262, 9), (240, -262, 9.2), (330, -262, 9.4), (420, -232, 14)]
BM, BM2, OLD = (.052, .040, .032), (.17, .135, .10), (.30, .285, .26)
STO, STO2, LIME, SLA = (.36, .34, .31), (.45, .43, .39), (.60, .58, .53), (.115, .130, .155)


class Line:
    """A watercourse: distance to it, which bank, how high the water stands."""

    def __init__(self, pts, sub=1):
        from scipy.interpolate import make_interp_spline
        p = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; u = np.unique(np.concatenate([np.linspace(a, b, max(2, int((b - a) / 14))) for a, b in zip(t[:-1], t[1:])])); f = make_interp_spline(t, p[:, :2], 2); self.p = f(u) if sub else np.stack([np.interp(u, t, p[:, i]) for i in (0, 1)], 1); self.z = np.interp(u, t, p[:, 2]) if p.shape[1] > 2 else np.full(len(u), LV); self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        d = np.gradient(self.p, axis=0); self.t = d / np.linalg.norm(d, axis=1, keepdims=True); self.n = np.c_[-self.t[:, 1], self.t[:, 0]]

        a = np.arange(0, self.s[-1], 1.5); self.q = np.stack([np.interp(a, self.s, self.p[:, i]) for i in (0, 1)], 1); self.k = C.cKDTree(self.q); self.i = np.clip(np.searchsorted(self.s, a, "right") - 1, 0, len(self.p) - 2)

    def __call__(self, x, y):
        q = np.c_[np.ravel(x), np.ravel(y)].astype(float); _, h = self.k.query(q); i0 = self.i[h]; best = np.full(len(q), 1e18); z = np.zeros(len(q)); sd = np.zeros(len(q)); s = np.zeros(len(q))
        for o in (-1, 0, 1):
            i = np.clip(i0 + o, 0, len(self.p) - 2); a = self.p[i]; e = self.p[i + 1] - a; L2 = (e * e).sum(1); t = np.clip(((q - a) * e).sum(1) / L2, 0, 1); v = q - a - t[:, None] * e; d = (v ** 2).sum(1); g = d < best; best = np.where(g, d, best); z = np.where(g, self.z[i] * (1 - t) + self.z[i + 1] * t, z); sd = np.where(g, e[:, 0] * v[:, 1] - e[:, 1] * v[:, 0], sd); s = np.where(g, self.s[i] + t * np.sqrt(L2), s)
        return np.sqrt(best), np.sign(sd), z, s  # distance, +1 on the left bank (looking downstream), water level, metres along


sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
moor = lambda x, y: sm(1.16, .80, ((np.asarray(x, float) - 560) / 430) ** 2 + ((np.asarray(y, float) - 410) / 275) ** 2 + .16 * C.noise2(np.asarray(x, float), np.asarray(y, float), 71, 3, 110))
RW = 13.5
gap = lambda x: np.maximum.reduce([np.exp(-((x - 292) / 30.) ** 2), np.exp(-((x + 118) / 36.) ** 2), sm(600, 700, x), sm(-470, -570, x)])
crag = lambda x, y: 54 + 9 * np.sin(np.asarray(x) / 61. + .6) + 7 * np.sin(np.asarray(x) / 23. + 2.) + 9 * np.exp(-((np.asarray(x) - 20) / 120.) ** 2)  # height of the white cliffs above the water
POOLS = [(330, 330, 11), (372, 352, 8), (452, 356, 13), (440, 232, 9), (560, 296, 12), (610, 262, 9), (668, 280, 11), (520, 262, 7), (700, 400, 12), (590, 398, 10), (300, 400, 9)]


def build():
    tr = vaufagne(); me = C.Mesh(); rng = np.random.default_rng(14); n = tr.n; ds = tr.ds; riv, bro = Line(RIVER), Line(BROOK, 0)
    near = lambda x, y: int(np.argmin(np.hypot(tr.p[:, 0] - x, tr.p[:, 1] - y))); S = lambda m: int(round(m / ds)) % n; span = lambda a, b: np.array([(a + j) % n for j in range((b - a) % n + 1)]); off = lambda j, u: tr.at(j, np.array([u]))[0]
    inst = {}; put = lambda name, x, y, z, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])
    win = lambda a, b, r=8: C.psmooth(np.isin(np.arange(n), span(a, b)).astype(float), r)
    # ---- where things are along the lap
    t1, st0, st1, br, clb, all0, all1, mo0, mo1 = near(-430, -270), near(-418, -205), near(-470, -52), near(-562, -40), near(-642, 30), near(-560, 390), near(130, 443), near(180, 432), near(770, 140)
    q0, q1, r0, r1, bus = near(250, 42), near(200, -72), near(700, -286), near(500, -262), near(438, -262); vs = np.minimum((np.arange(n) - br) % n, (br - np.arange(n)) % n) * ds; town = np.zeros(n, bool); town[span(near(-60, -300), near(-505, -44))] = True; quay = np.zeros(n, bool); quay[span(near(376, -303), near(-370, -298))] = True
    drop = (tr.z - 1.6) * np.clip(1 - (vs / 11.5) ** 4, 0, 1); deck = vs < 13
    lo = np.zeros((n, 2)); stw = win(st0, st1, 5); lo[:, 0] = lo[:, 1] = stw * 2.4; b = np.minimum(tr.b, np.maximum(tr.b - lo, tr.w[:, None] + 1.9)); w_ = win((br - 8) % n, (br + 8) % n, 4)[:, None]; b = b * (1 - w_) + (tr.w[:, None] + 1.35) * w_; tr.b = b
    game_b = tr.b.copy(); wall = np.zeros((n, 2)); wall[:, 1] = win(r0, r1, 9); wall[:, 1] = np.maximum(wall[:, 1], win(q0, near(166, -58), 6)); tr.b = game_b + 2.6 * (wall > .04)  # rock to one side: the ground steps up a little behind the barrier
    quarry = win((q0 - 14) % n, (q1 + 10) % n, 10)
    # ---- the land
    smp = np.arange(0, n, 6); L = np.array(LAND, float); X = np.vstack([np.c_[tr.p[smp], tr.z[smp] - .5 * drop[smp]], L]); rbf = RBFInterpolator(X[:, :2], X[:, 2], kernel="thin_plate_spline", smoothing=2.)

    def natural(x, y):
        x, y = np.ravel(x).astype(float), np.ravel(y).astype(float); dr, sd, _, _ = riv(x, y); dr = dr - RW; hi = 113 + 24 * C.noise2(x, y, 61, 3, 900) + 9 * C.noise2(x, y, 62, 3, 280); far = LV + 3 + (hi - LV - 3) * sm(24, 260 + 80 * C.noise2(x, y, 63, 2, 500), dr)
        z = rbf(np.c_[np.clip(x, -800, 1000), np.clip(y, -420, 600)]); r = np.hypot((x - 90) / 1.22, y - 40); t = sm(560, 800, r); z = z * (1 - t) + far * t
        g = np.clip(gap(x), 0, 1); W = 6.5 + 130 * g ** 1.5; H = LV + 1 + (crag(x, y) * (1 - .35 * g) + np.clip(dr - W, 0, 200) * .16) * sm(.62 * (1 - sm(0, .287, g)), 1 + .25 * (1 - sm(0, .287, g)), (dr - 1.5) / W); so = H * (1 - t) + far * t  # the far bank
        return np.where(sd > 0, so, z) if riv.t[len(riv.t) // 2][0] < 0 else z

    def cap(x, y):
        dr, sd, _, _ = riv(x, y); dr = dr - RW; k = np.where((np.ravel(x) > -400) & (np.ravel(x) < 345), 14., .75); c = np.where(sd > 0, 1e3, LV + dr * k); c = np.where(dr < 0, np.maximum(LV + dr * .9, LV - 1.6), c); db, _, zb, _ = bro(x, y); rav = np.where(np.ravel(y) > 24, 1.15, .55); return np.minimum(c, np.maximum(zb - .7, zb - .7 + (db - 2.3) * rav))
    PO = [(x, y, r, float(natural(x, y)[0]) + .6 - .30) for x, y, r in POOLS if C.cKDTree(tr.p).query((x, y))[0] > r + 15]

    def hills(x, y, d):
        dr, _, _, _ = riv(x, y); f = np.clip((d - 14) / 90, 0, 1) * np.clip((dr - 30) / 60, 0, 1); m = moor(x, y); h = (C.noise2(x, y, 3, 4, 130) * 8 * (1 - .8 * m) + C.noise2(x, y, 5, 2, 24) * (.6 + .3 * m)) * f
        for px, py, r, _ in PO:
            h = h * (1 - np.exp(-((x - px) ** 2 + (y - py) ** 2) / (r * 1.5) ** 2)) - 1.15 * sm(1.25, .7, np.hypot(x - px, (y - py) * 1.3) / r * (1 + .25 * C.noise2(x, y, 81, 2, 9)))
        return h
    up = np.zeros((n, 2)); own = np.zeros((n, 2))
    for side, sg in ((0, 1), (1, -1)):
        own[:, side] = [tr.height(i, np.array([sg * tr.b[i, side]]))[0] for i in range(n)]; q = np.array([off(i, sg * (tr.b[i, side] + 8)) for i in range(n)]); dn = np.minimum(natural(q[:, 0], q[:, 1]), cap(q[:, 0], q[:, 1])) - own[:, side]
        up[:, side] = C.psmooth(np.where(town | quay | deck | (dn < 0), 0, np.clip(dn * .35, 0, 1.6)), 5)
    HW = np.zeros((n, 2)); s_ = np.arange(n) * ds; HW[:, 1] = np.maximum(win(r0, r1, 7) * (15 + 5 * np.sin(s_ / 19.) + 2.5 * np.sin(s_ / 7.)), win(q0, near(166, -58), 5) * (11.5 + 2.5 * np.sin(s_ / 11.))); up = np.maximum(up * (wall < .04), HW)
    ex = []
    for ln, step, offs in ((riv, 9, (-RW - 11, -RW - 5, -RW - 1.2, -RW - .2, -RW + 1.4, -6, 6, RW - .2, RW + 1.2, RW + 5.2, RW + 9.8, RW + 14, RW + 22)), (bro, 5, (-9, -5.2, -2.6, -1.4, 1.4, 2.6, 5.2, 9))):
        for a in np.arange(0, ln.s[-1], step):
            c = np.array([np.interp(a, ln.s, ln.p[:, i]) for i in (0, 1)]); nn = np.array([np.interp(a, ln.s, ln.n[:, i]) for i in (0, 1)])
            if -900 < c[0] < 1000 and abs(c[1]) < 460:
                ex += [c + nn * o for o in offs]
    for px, py, r, _ in PO:
        ex += [np.array((px + r * k * math.cos(a), py + r * k * math.sin(a) / 1.3)) for k in (.35, .75, 1., 1.3, 1.7) for a in np.linspace(0, 6.28, 15)[:-1]]
    gx, gy = np.meshgrid(np.arange(-760, 940, 14.), np.arange(-330, 560, 14.)); G = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-4, 4, (gx.size, 2)); dG, _, _ = tr.nearest(G); G = G[(dG > 34) & (riv(G[:, 0], G[:, 1])[0] > RW + 16) & (bro(G[:, 0], G[:, 1])[0] > 11)]
    ex = np.array(ex); dE, iE, _ = tr.nearest(ex); ex = ex[dE > tr.b[iE].max(1) + 1.5]
    ex = ex[np.unique(np.round(ex / 1.1).astype(int), axis=0, return_index=True)[1]]
    lip = np.array([off(j, sg * (tr.b[j, side] + o)) for side, sg in ((0, 1), (1, -1)) for j in range(0, n, 2) for o in ((1.9, 2.8) if HW[j, side] > .3 else (.12, .75) if up[j, side] > .2 else (.4,)) if drop[j] < .3])
    V, F, d, i, l = C.terrain(tr, hills, (-1050, -900, 1250, 900), 50, extra=np.vstack([ex, G, lip]), natural=natural, cap=cap, drop=drop, up=up, blend=16, lip=np.where(HW > .3, 2.3, .45))
    F = F[np.max([np.linalg.norm(V[F[:, a], :2] - V[F[:, (a + 1) % 3], :2], axis=1) for a in range(3)], 0) < 170]; zat = C.sampler(V, F); kd = C.cKDTree(tr.p); tb = tr.b.copy(); tr.b = game_b
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], fn)
    nz = vn[:, 2] / np.maximum(np.linalg.norm(vn, axis=1), 1e-9); x, y, z = V.T; lim = np.where(l > 0, tb[i, 0], tb[i, 1]); out = np.abs(l) - tr.w[i]; own = np.stack([[tr.height(i_, np.array([sg * tr.b[i_, side]]))[0] for i_ in range(n)] for side, sg in ((0, 1), (1, -1))], 1)
    # ---- helpers for one-off masonry and carpentry
    def bx(mat, x, y, z, sx, sy, sz, c, a=0.):
        q = box(0, 0, sz / 2, sx, sy, sz).rot("z", math.degrees(a)).move(x, y, z); f = q.V[q.T].reshape(-1, 3); me.add(mat, f, np.arange(len(f)).reshape(-1, 3), c, np.c_[(f[:, 0] * math.cos(a) + f[:, 1] * math.sin(a)), f[:, 2]])

    def sgrid(P, c, flip=False, mat="Stone", both=False):
        P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))]; v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
        for f in ((False, True) if both else (flip,)):
            me.grid(mat, P, np.broadcast_to(np.asarray(c, float), P.shape), np.stack([np.broadcast_to(u[:, None], v.shape), v], -1), flip=f)

    def along(a, b, side, step, o, fn_):
        sg = 1 if side == 0 else -1; s = a * ds; e = s + ((b - a) % n) * ds
        while s < e:
            f = s / ds; j = int(f) % n; k = (j + 1) % n; u = f - int(f); q = (1 - u) * off(j, sg * (tr.b[j, side] + o)) + u * off(k, sg * (tr.b[k, side] + o)); fn_(q, own[j, side] * (1 - u) + own[k, side] * u, math.atan2(tr.t[j][1], tr.t[j][0]), sg, j); s += step
    C.kerb_mesh(tr, me, (.50, .045, .035), (.80, .58, .07))
    # ---- the road; blue channel: how far into the moor's own weather
    rain = np.clip(win(S(1860), S(3230), 16), 0, 1); C.road(tr, me); g = me.m["Road"]; m_ = len(g["C"][-1]) // (n + 1); g["C"][-1] = g["C"][-1].copy(); g["C"][-1][:, 2] = np.repeat(np.r_[rain, rain[:1]], m_)
    # ---- rock faces: [foot, outward normal, bottom, top, depth to the top edge]
    def cliff(ft, N, z0, z1, dep, c, seed, amp=1., stepz=2.0, fold=1., dive=0.):  # dive: metres the face sinks back into the hill, so that it ends in grass and not in an edge
        m = len(ft); K = max(6, int(np.max(z1 - z0) / stepz)); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ft, axis=0), axis=1))]; v = np.linspace(0, 1, K + 1); P = np.zeros((m, K + 2, 3)); dive = np.broadcast_to(np.asarray(dive, float), (m,)); UV = np.zeros((m, K + 2, 2)); q = np.random.default_rng(seed); taper = np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / 4)
        zz = z0[:, None] + (z1 - z0)[:, None] * v; U = np.repeat(u[:, None], K + 1, 1); nb = lambda a, b, s, o, sc: C.noise2(a.ravel(), b.ravel(), s, o, sc).reshape(a.shape)
        ang = .5 * fold * np.sin(U / 47. + seed); bed = zz * np.cos(ang) + U * np.sin(ang); ledge = (np.abs(((bed / 4.6 + .35 * nb(U, zz * 1.3, seed + 3, 2, 18)) % 1) - .5) * 2) ** 2.2
        disp = (1.9 * nb(U, zz * .22, seed, 3, 21) + .75 * nb(U, zz, seed + 1, 3, 6.5) + 1.15 * (ledge - .4)) * amp * taper[:, None] * np.minimum(1, v * 5 + .25)
        o = -dep[:, None] * v ** 1.35 + np.minimum(disp, .22 * amp + dep[:, None] * v) - dive[:, None]; XY = ft[:, None, :] + N[:, None, :] * o[..., None]; P[:, :K + 1, :2] = XY; P[:, :K + 1, 2] = zz; P[:, K + 1, :2] = ft - N * (dep[:, None] + dive[:, None] + 3.2); P[:, K + 1, 2] = z1 - .5; P[:, 0, 2] -= 1.5; UV[..., 0] = u[:, None]; UV[..., 1] = P[..., 2]
        shade = np.ones((m, K + 2, 3)) * c; shade[:, :K + 1] *= (.90 + .16 * nb(U, zz, seed + 5, 2, 30))[..., None]; r0_, r1_ = P[:-1, 1], P[1:, 1]; T = r1_ - r0_; side = (np.cross(np.c_[T, ], np.tile((0, 0, 1.), (m - 1, 1)))[:, :2] * N[:-1]).sum(); me.grid("Cliff", P, shade, UV, flip=side < 0); return P
    ledges = []
    a = np.arange(0, riv.s[-1], 2.2); P0 = np.stack([np.interp(a, riv.s, riv.p[:, k]) for k in (0, 1)], 1); NN = np.stack([np.interp(a, riv.s, riv.n[:, k]) for k in (0, 1)], 1); NN /= np.linalg.norm(NN, axis=1, keepdims=True); W = 6.5 + 130 * np.clip(gap(P0[:, 0]), 0, 1) ** 1.5; gg = np.clip(gap(P0[:, 0]), 0, 1); on = (gg < .33) & (np.abs(P0[:, 1]) < 420)
    for a0, b0 in C.runs(on):
        r = np.arange(a0, b0 + 1); ft = P0[r] + NN[r] * (RW + 1.6); tp = P0[r] + NN[r] * (RW + 4.8 + W[r])[:, None]; z1 = np.array([zat(*p) or LV + 40 for p in tp]) + .35; ledges.append(cliff(ft, -NN[r], np.full(len(r), LV - .3), z1, np.minimum(W[r], 14) * .92, LIME, 5 + a0 % 7, 1.25, 2.3, dive=13 * sm(.10, .33, gg[r]))); print("cliff", ft[0].round(), ft[-1].round(), z1.max())
    for (a0, b0), c, sd_, am in (((S(near(712, -282) * ds), r1), LIME, 11, .8), (((q0 - 2) % n, near(168, -62)), SLA, 23, .7)):
        r = np.array([j for j in span(a0, b0) if HW[j, 1] > .8]); ft = np.array([off(j, -(tb[j, 1] - .55)) for j in r]); N = tr.nl[r]; top = np.array([off(j, -(tb[j, 1] + 3.5)) for j in r]); z1 = np.array([zat(*p) or 20 for p in top]) + .3; cliff(ft, N, own[r, 1] - .3, z1, np.full(len(r), 1.6), c, sd_, am, 1.5, 1.6 if c is SLA else 1.)
    fx = np.linspace(-15, 15, 16); r = np.stack([-557.5 + fx, 29.5 + .012 * fx ** 2 + 1.1 * np.sin(fx * .7)], 1); cliff(r, np.tile((0., -1.), (16, 1)), np.full(16, 2.4), np.array([(zat(px, py + 3.4) or 10) for px, py in r]) + .2, np.full(16, 2.2), np.array(LIME) * .72, 41, .55, 1.2)
    # ---- water: colour r = white water, g = how shallow
    def water(ln, a0, b0, hw, foam, step=6., nn=7):
        a = np.arange(a0, b0 + step, step); c = np.stack([np.interp(a, ln.s, ln.p[:, k]) for k in (0, 1)], 1); N = np.stack([np.interp(a, ln.s, ln.n[:, k]) for k in (0, 1)], 1); z_ = np.interp(a, ln.s, ln.z); u = np.linspace(-1, 1, nn); P = np.zeros((len(a), nn, 3)); P[:, :, :2] = c[:, None] + N[:, None] * (u[None, :, None] * hw); P[:, :, 2] = z_[:, None]; col = np.zeros(P.shape); col[..., 0] = np.clip(foam(a, z_)[:, None], 0, 1); col[..., 1] = np.abs(u) ** 3; me.grid("Water", P, col, np.stack([np.broadcast_to(u * hw, P.shape[:2]), np.broadcast_to(a[:, None], P.shape[:2])], -1), flip=False); return a, c
    k0 = [riv(px, py)[3][0] for px, py in ((1250, -60), (-1150, -200))]; water(riv, k0[0], k0[1], RW + 1.0, lambda a, z_: np.exp(-((a - riv(-250, -346)[3][0]) / 9) ** 2) * .55 + np.exp(-((a - riv(560, -350)[3][0]) / 40) ** 2) * .42, 8., 9)
    water(riv, 0, k0[0], RW + 6, lambda a, z_: a * 0, 40., 3); water(riv, k0[1], riv.s[-1], RW + 6, lambda a, z_: a * 0, 40., 3)
    fall = bro(-557.5, 29)[3][0]; water(bro, 700 if False else bro(-420, 170)[3][0], bro.s[-1] - 12, 2.7, lambda a, z_: np.clip(np.abs(np.gradient(z_, a)) * 2.2, .10, 1) + 1.1 * np.exp(-((a - fall - 5) / 6) ** 2), 1.5, 5)
    for px, py, r, zp in PO:
        a = np.linspace(0, 2 * np.pi, 25)[:-1]; me.add("Water", np.vstack([[[px, py, zp]], np.c_[px + 1.45 * r * np.cos(a), py + 1.45 * r / 1.3 * np.sin(a), np.full(24, zp)]]), [(0, k + 1, (k + 1) % 24 + 1) for k in range(24)], (0, .30, 1), np.zeros((25, 2)))
    # ---- the mill bridge: one arch, river stone
    r = span((br - 6) % n, (br + 6) % n)
    for side, sg in ((0, 1), (1, -1)):
        P = []; uu = np.linspace(-13.5, 13.5, 37)
        for u in uu:
            f = br + u / ds; j = int(math.floor(f)) % n; k = (j + 1) % n; w1 = f - math.floor(f); o = lambda j: off(j, sg * (tr.b[j, side] + .42)); q = o(j) * (1 - w1) + o(k) * w1; zt = own[j, side] * (1 - w1) + own[k, side] * w1; ar = 2.0 + (3.9 * math.sqrt(max(0, 1 - (u / 6.6) ** 2)) if abs(u) < 6.6 else -2); P.append([(*q, ar), (*q, max(zt + .06, ar + .5))])
        sgrid(P, STO, both=True)
    P = []
    for u in np.linspace(-6.58, 6.58, 19):
        f = br + u / ds; j = int(math.floor(f)) % n; k = (j + 1) % n; w1 = f - math.floor(f); a_, b_ = [off(j, e(j)) * (1 - w1) + off(k, e(k)) * w1 for e in (lambda j: tr.b[j, 0] + .42, lambda j: -tr.b[j, 1] - .42)]; za = 2.0 + 3.9 * math.sqrt(max(0, 1 - (u / 6.6) ** 2)); P.append([(*a_, za), (*b_, za)])
    sgrid(P, np.array(STO) * .7, both=True)
    P = np.array([[(*off(j, u), tr.height(j, np.array([u]))[0] - .015) for u in np.r_[np.linspace(tr.b[j, 0] + .4, tr.w[j] - .02, 2), np.linspace(-tr.w[j] + .02, -tr.b[j, 1] - .4, 2)]] for j in span((br - 7) % n, (br + 7) % n)]); sgrid(P[:, :2], STO2, both=True); sgrid(P[:, 2:], STO2, both=True)
    # ---- barriers: stone where there are houses and water, steel in the woods, old timber on the moor
    kind = np.full((n, 2), 1); kind[town | quay | deck] = 0; kind[span(near(-505, -44), near(-628, 0))] = 0; mm = moor(tr.p[:, 0], tr.p[:, 1]) > .5; kind[mm] = 2; kind[span(near(376, -303), near(-60, -300)), :] = 0; kind[span(r1, near(376, -303)), 0] = 0
    prof = np.array([(.04, -.5), (.04, .80), (-.03, .80), (-.03, .95), (.50, .95), (.50, .80), (.42, .80), (.42, -1.4)]); rail = np.array([(.0, .34), (-.07, .41), (0, .50), (-.07, .60), (-.02, .69), (.06, .69), (.06, .34), (0, .34)])
    ring = lambda j, side, pr: [(*off(j, (1 if side == 0 else -1) * (tr.b[j, side] + a)), own[j, side] + v) for a, v in pr]
    for side, sg in ((0, 1), (1, -1)):
        for a, b_ in C.runs(kind[:, side] == 0):
            sgrid([ring(j, side, prof) for j in span(a, (b_ + 1) % n)], np.array([STO, STO, SLA, SLA, SLA, SLA, STO, STO]) * 1.05, sg < 0)
        for a, b_ in C.runs(kind[:, side] == 1):
            for dz in (0, .42):
                P = np.array([ring(j, side, rail + (0, dz - .12)) for j in span(a, (b_ + 1) % n)]); me.grid("Rail", P, np.full(P.shape, .56), None, flip=sg < 0)
            along(a, b_, side, 2.5, .14, lambda q, z_, an, sg, j: put("post", *q, z_ + .05, an, 1.05))
        for a, b_ in C.runs(kind[:, side] == 2):
            for h0 in (.36, .74):
                P = [ring(j, side, [(0, h0), (0, h0 + .17), (.07, h0 + .17), (.07, h0), (0, h0)]) for j in span(a, (b_ + 1) % n)]; sgrid(P, OLD, sg < 0, "Timber")
            along(a, b_, side, 2.5, .13, lambda q, z_, an, sg, j: bx("Timber", *q, z_ - .5, .15, .12, 1.52, np.array(OLD) * .85, an))
    # ---- the quay
    X_ = np.arange(-404, 350, 6.); zq = np.array([(zat(v, -331.6) or 7.) for v in X_]); zq = np.convolve(np.pad(zq, 3, "edge"), np.ones(7) / 7, "valid"); sgrid([[(v, -332.9, LV - 1.8), (v, -332.7, z_ + .02)] for v, z_ in zip(X_, zq)], STO, both=True); sgrid([[(v, -333.05, z_ - .12), (v, -333.05, z_ + .14), (v, -331.5, z_ + .14), (v, -331.5, z_ - .3)] for v, z_ in zip(X_, zq)], STO2, both=True)
    for v in np.arange(-390, 345, 15.):
        put("lampe", v, -330.6, np.interp(v, X_, zq))
    # ---- buildings
    MW = [9.4, 11.6, 8.2, 10.4, 13.2, 9.0]; MD = 9.4; boxes = []; brp = np.array([bro.p[k] for k in range(0, len(bro.p))]); bk = C.cKDTree(brp); rk = C.cKDTree(riv.p)

    def clear(x, y, a, w, dd, pad):
        ca, sa = math.cos(a), math.sin(a)
        for u in np.linspace(-.5, .5, 4):
            for v in np.linspace(0, 1, 4):
                q = (x + ca * u * w - sa * v * dd, y + sa * u * w + ca * v * dd); e, j = kd.query(q)
                if e < tr.b[j].max() + pad or bk.query(q)[0] < 7 or riv(*q)[0][0] < RW + 4:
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

    def set_(name, x, y, a, w, dd, dz=0., s=1.):
        put(name, x, y, (zat(x, y) or 0) + dz, a, s); boxes.append((x, y, a, w, dd))
    set_("eglise", -472, -246, yaw((1, -.28)), 12, 27, .3); set_("lavoir", -397, -254, .3, 8, 6, .02); set_("moulin", -541.5, -23, .06, 15, 10, .25); a = .06; put("roue", -541.5 - 9.25 * math.cos(a) - 6.6 * math.sin(a), -23 - 9.25 * math.sin(a) + 6.6 * math.cos(a), 5.9, a)
    set_("chateau", 36, -392, math.pi, 50, 32, -.6); set_("baraque", 832, 226, yaw((-1, -.10)), 40, 12, .3); set_("signal", 838, 276, 1.2, 7, 7, .1); set_("dolmen", 296, 236, .4, 8, 6, .0); set_("croix", 196, 462, .1, 3, 3, .1); set_("halle", 196, -281, 0, 62, 15, .1)
    j = near(438, -262); q = off(j, -(tr.b[j, 1] + 2.2)); an = yaw(tr.nl[j]); set_("abribus", *q, an, 7, 3, .02); q = off(near(476, -260), -(tr.b[near(476, -260), 1] + 3.4)); put("bus", *q, zat(*q) + .02, math.atan2(*tr.t[near(476, -260)][::-1])); boxes.append((*(q - (0, 1.5)), 0, 11, 4))
    stands = []
    for v in (118, 78, 38, -2):
        q = (v, -300 + tr.b[near(v, -300), 1] + 2.4); put("grandstand", *q, 7.7, 0.); boxes.append((*q, 0, 38, 11)); stands.append(q)
        for r_ in range(10):
            for c in np.arange(-17, 17.2, .62):
                if rng.random() < .80:
                    put(f"person{rng.integers(6)}", q[0] + c, q[1] + r_ * .85 + .55, 7.7 + 1.6 + (r_ + 1) * .46 + .02, 0, rng.uniform(.9, 1.08))
    nh = [0]

    def house(k, x, y, z, a):
        put(f"maison{k}", x, y, z, a, 1, rng.uniform(.86, 1.10)); boxes.append((x, y, a, MW[k] + 1.2, MD + 1)); nh[0] += 1

    def frontage(a, b, side, setback, gap_, skip=0.):
        sg = 1 if side == 0 else -1; s = a * ds; e = s + ((b - a) % n) * ds; last = -1
        while s < e:
            k = int(rng.integers(0, 6)); k = (k + 1) % 6 if k == last else k; last = k; w = MW[k] + 1.2; j = int((s + w / 2) / ds) % n; an = yaw(-sg * tr.nl[j]) + rng.normal(0, .035); q = off(j, sg * (tr.b[j, side] + setback + rng.uniform(0, 1.2)))
            if rng.random() >= skip and clear(*q, an, w, MD, setback * .5) and not overlap((*q, an, w, MD)):
                zq_ = zat(*q); house(k, *q, max(own[j, side] - 1.0, min(zq_, own[j, side] + 2.0)) + .05, an); s += w + gap_ * rng.random()
            else:
                s += 2.5
    frontage(near(-36, -300), near(-385, -298), 1, 8.5, 2.0); frontage(near(-428, -284), near(-508, -44), 0, 3.4, 1.6); frontage(near(-420, -214), near(-500, -46), 1, 2.6, 1.2); frontage(near(-620, -14), near(-642, 40), 0, 5, 6)
    cand = rng.uniform((-560, -262), (-60, 20), (7000, 2)); order = np.argsort(np.hypot(cand[:, 0] + 390, (cand[:, 1] + 170) * 1.25) + rng.uniform(0, 30, len(cand))); cnt = 0
    for o in order:
        x_, y_ = cand[o]; z_, zb = zat(x_, y_), zat(x_, y_ + 9)
        if z_ is None or zb is None or abs(zb - z_) > 5.5 or rng.random() > .55 * math.exp(-((x_ + 360) / 170) ** 2 - ((y_ + 170) / 95) ** 2) + .015:
            continue
        k = int(rng.integers(0, 6)); a = rng.normal(0, .25) + rng.choice([0, 0, math.pi / 2, -math.pi / 2, math.pi])
        if clear(x_, y_, a, MW[k] + 2, MD, 4) and not overlap((x_, y_, a, MW[k] + 5, MD + 4)):
            house(k, x_, y_, min(z_, zb) + .3, a); cnt += 1
        if cnt > 42:
            break
    for x_, y_, a in ((700, -330, 2.6), (560, 160, .2), (-120, 392, 2.9), (60, 392, 3.2), (900, 60, 1.2), (-700, -120, 1.6), (-690, -200, 1.4), (640, -200, 0), (-180, 520, 0), (330, -8, .1)):  # farms
        if clear(x_, y_, a, 12, 10, 6) and not overlap((x_, y_, a, 14, 12)):
            house(int(rng.choice([0, 3, 5])), x_, y_, min(zat(x_, y_), zat(x_ - 9 * math.sin(a), y_ + 9 * math.cos(a)) or 1e9) + .3, a)
    for v, k in ((-60, 0), (-92, 1), (-268, 0)):
        set_(f"friterie{k}", v, -318.5, math.pi, 7, 4, .02)
    set_("friterie0", 806, 316, yaw((-1, .2)), 7, 4, .05); set_("friterie1", -640 - 22, 34, yaw((1, 0)), 7, 4, .1)
    # ---- colour of the ground: meadow, beech litter, moor, slate, paving; far off, whole woods are painted on
    n1 = C.noise2(x, y, 21, 3, 34); n2 = C.noise2(x, y, 22, 2, 8); m = moor(x, y); MEAD = lambda x, y: np.maximum(np.exp(-(((x + 90) / 200) ** 2 + ((y - 366) / 52) ** 2) ** 2), np.exp(-(((x - 610) / 90) ** 2 + ((y + 200) / 46) ** 2) ** 2)); meadow = np.maximum(MEAD(x, y), np.where(y < 32, sm(56, 40, np.hypot(x + 562, y - 2)), 0)); dr, sd, _, _ = riv(x, y)
    grass, litter, gold, heath, slat = np.array((.095, .118, .034)), np.array((.205, .098, .036)), np.array((.335, .225, .085)), np.array((.135, .088, .060)), np.array((.115, .125, .140))
    wd = np.clip((d - lim - 3) / 9, 0, 1) * (1 - m) * (1 - meadow) * np.clip(.85 + 1.2 * n1, 0, 1) * np.clip((dr - 22) / 8, 0, 1); wd = np.where((x > -480) & (x < 380) & (y < -205), wd * .25, wd); col = grass * (1 + .20 * n1 + .15 * n2)[:, None]; col = col * (1 - wd[:, None]) + litter * (1 + .25 * n2)[:, None] * wd[:, None]
    hm = np.clip(.30 + 1.9 * C.noise2(x, y, 23, 3, 44), 0, 1)[:, None]; col = col * (1 - m[:, None]) + (gold * (1 - hm) + heath * hm) * (1 + .2 * n2)[:, None] * m[:, None]; Q = np.clip(quarry[i] * (d < lim + 34) * 1.2 - .1 * n2, 0, 1)[:, None] * np.clip(((l < 0) | (d < lim + 26)), 0, 1)[:, None]; col = col * (1 - Q) + slat * (1 + .3 * n2)[:, None] * Q
    pav = np.zeros(len(V)); pav[(town[i]) & (d < lim + 15)] = 1; pav[(quay[i]) & (d < lim + 21)] = 1; pav[(sd > 0) | (dr < RW)] = 0; pav[np.hypot(x + 400, y + 258) < 30] = 1; pav[np.hypot(x - 812, y - 236) < 26] = .8; col = col * (1 - pav[:, None]) + np.array((.235, .225, .205)) * (1 + .12 * n2)[:, None] * pav[:, None]
    bed = np.clip((RW + 2.5 - dr) / 3, 0, 1)[:, None]; col = col * (1 - bed) + np.array((.115, .095, .060)) * bed; far_ = np.clip((d - 190) / 150, 0, 1) * (1 - m) * np.clip((dr - 40) / 40, 0, 1) * np.clip(.80 + 1.7 * C.noise2(x, y, 31, 3, 230), 0, 1); me.add("Terrain", V, F, np.clip(col, 0, 1), np.c_[far_, pav])
    # ---- hills out to the horizon, tucked a little under the edge of the near ground
    th = np.linspace(0, 2 * np.pi, 289); ro = np.r_[np.linspace(700, 1500, 14), np.geomspace(1580, 6400, 34)]; X_ = 90 + ro[:, None] * np.cos(th); Y_ = ro[:, None] * np.sin(th); Z_ = natural(X_, Y_).reshape(X_.shape); inside = (X_ > -1000) & (X_ < 1200) & (Y_ > -850) & (Y_ < 850); Z_ = np.where(inside, Z_ - 34, Z_ - 1.5); w_ = np.clip(.60 + 1.9 * C.noise2(X_, Y_, 31, 3, 230) + .4 * C.noise2(X_, Y_, 32, 3, 70), 0, 1); P = np.stack([X_, Y_, Z_], -1); me.grid("Hills", P, np.full(P.shape, 1.) * grass * 1.15, np.stack([w_, np.zeros_like(w_)], -1))
    # ---- boardwalks over the wet ground, posts for when it cannot be seen
    def walk(W):
        W = np.array(W, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; a = np.arange(0, s[-1], 1.6); c = np.stack([np.interp(a, s, W[:, k]) for k in (0, 1)], 1); c = np.stack([np.convolve(np.pad(c[:, k], 5, "edge"), np.ones(11) / 11, "valid") for k in (0, 1)], 1); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.c_[-t[:, 1], t[:, 0]]; z_ = np.array([zat(*p) or 0 for p in c]); z_ = np.convolve(np.pad(z_, 4, "edge"), np.ones(9) / 9, "valid") + .42
        P = np.array([[(*(p + n_ * o), h + v) for o, v in ((-.62, -.14), (-.62, 0), (.62, 0), (.62, -.14))] for p, n_, h in zip(c, N, z_)]); sgrid(P, np.array(OLD) * .95, both=True, mat="Timber")
        for k in range(0, len(c), 2):
            for o in (-.52, .52):
                q = c[k] + N[k] * o; bx("Timber", *q, z_[k] - 1.5, .11, .11, 1.42, BM2)
        for k in range(6, len(c), 18):
            if rng.random() < .6:
                put(f"person{rng.integers(6)}", *(c[k] + N[k] * rng.uniform(-.3, .3)), z_[k] + .02, rng.uniform(0, 6.28), rng.uniform(1.5, 1.75))
        return c
    WK = np.vstack([walk([(286, 420), (330, 372), (372, 330), (420, 312), (470, 340), (512, 372), (600, 392), (700, 384), (800, 330)]), walk([(400, 236), (460, 246), (530, 282), (600, 290), (668, 256), (712, 200)])]); wkk = C.cKDTree(WK)
    for k in range(60):
        q = rng.uniform((200, 180), (960, 640)); z_ = zat(*q)
        if moor(*q) > .6 and z_ and kd.query(q)[0] > 14:
            put("poteau", *q, z_, rng.uniform(0, 6)) if k % 3 else put("roche0", *q, z_ - .2, rng.uniform(0, 6), rng.uniform(.5, 1.0))
    # ---- people
    g = S(4); put("gantry", *tr.p[g], tr.z[g], math.atan2(tr.t[g][1], tr.t[g][0]) + math.pi / 2)

    def crowd(a, b, side, lo, hi, p):
        sg = 1 if side == 0 else -1
        for j in span(a, b):
            for _ in range(3):
                if rng.random() < p:
                    q = off(j, sg * (tr.b[j, side] + rng.uniform(lo, hi))) + rng.uniform(-1, 1, 2); z_ = zat(*q)
                    if z_ is not None and kd.query(q)[0] > tr.b[j, side] + 1.2 and bk.query(q)[0] > 5 and riv(*q)[0][0] > RW + 1 and not overlap((*q, 0, 1.2, 1.2)):
                        put(f"person{rng.integers(6)}", *q, z_ + .02, yaw(-sg * tr.nl[j]) + rng.normal(0, .4), rng.uniform(1.5, 1.75))
    for (x0, y0), (x1, y1), side, lo_, hi, p in (((330, -303), (-380, -298), 0, 1.4, 16, .24), ((-30, -300), (-385, -298), 1, 1.2, 7, .26), ((-430, -270), (-480, -48), 0, 1.0, 3.0, .24), ((-416, -205), (-480, -48), 1, .9, 2.4, .22), ((-520, -43), (-600, -28), 0, 1.4, 9, .30), ((-634, 10), (-600, 150), 0, 1.6, 8, .42), ((-600, 160), (-614, 290), 1, 1.6, 6, .22), ((-560, 390), (-460, 428), 0, 1.6, 6, .25), ((215, 420), (260, 340), 0, 1.6, 7, .30), ((700, 330), (786, 200), 0, 1.6, 9, .40), ((240, 40), (190, -70), 0, 1.5, 5, .30), ((720, -118), (790, -200), 0, 1.6, 7, .22), ((520, -264), (400, -303), 0, 1.4, 8, .45), ((470, -260), (400, -303), 1, 1.4, 5, .35)):
        crowd(near(x0, y0), near(x1, y1), side, lo_, hi, p)
    for v, k in ((-60, 0), (-92, 0), (-268, 0)):  # the queue
        for q in range(9):
            put(f"person{rng.integers(6)}", v + rng.normal(-1 + .5 * (q % 3), .5), -316.2 + .75 * (q // 3) + rng.normal(0, .1), zat(v, -316) + .02, rng.uniform(-.5, .5), rng.uniform(1.5, 1.72))
    for k in range(17):
        v = 330 - k * 41 + rng.uniform(-12, 12); q = (v, -346 + rng.uniform(-8, 7)); put(f"kayak{rng.integers(2)}", *q, LV + .02, math.pi + rng.normal(0, .35), rng.uniform(.95, 1.1))
    for k in range(9):
        put(f"kayak{2 if k % 3 else 1}", 330 - k * 1.3 - (k // 5) * 40, -329.2, zat(330, -329) + .1, math.pi / 2 + rng.normal(0, .04))
    for k, v in enumerate(np.arange(214, -60, -21)):
        put(f"drapeau{k % 2}", v, -300 + tr.b[near(v, -300), 1] + 1.7, 7.75, 0)
    along(near(-440, -235), near(-500, -46), 0, 19., 1.1, lambda q, z_, an, sg, j: put("lampe", *q, zat(*q) or z_, an))
    # ---- printed boards
    def boards(a, b, side, gap_=3, start=0):
        sg = 1 if side == 0 else -1; k = start
        for j in range(a, a + (b - a) % n, gap_):
            i0, i1 = j % n, (j + 2) % n; e = [off(q, sg * (tr.b[q, side] - .11)) for q in (i0, i1)]; z0, z1 = own[i0, side], own[i1, side]; P = [(*e[0], z0 + .10), (*e[1], z1 + .10), (*e[1], z1 + .88), (*e[0], z0 + .88)]; r_ = k % 8; P = [P[1], P[0], P[3], P[2]] if sg < 0 else P; me.add("Ads", P, [(0, 1, 2), (0, 2, 3)], None, [(0, r_ / 8), (1, r_ / 8), (1, (r_ + 1) / 8), (0, (r_ + 1) / 8)]); k += 1
    boards(near(330, -303), near(-300, -299), 0, 3); boards(near(160, -300), near(-30, -300), 1, 3, 4); boards(near(-634, 12), near(-606, 130), 0, 4, 2); boards(near(-400, 434), near(-200, 444), 1, 5, 1); boards(near(700, 332), near(782, 240), 0, 4, 5); boards(near(210, 34), near(152, -30), 1, 3, 3) if False else None; boards(near(640, -288), near(520, -266), 0, 4, 6)
    P = np.array([[(*off(j, -(tr.b[j, 1] + .45)), own[j, 1] + v) for v in (.95, 3.4)] for j in span(near(140, -300), near(-30, -300))]); me.grid("Fence", P, None, None, flip=True); along(near(140, -300), near(-30, -300), 1, 5., .5, lambda q, z_, an, sg, j: put("fpost", *q, z_))
    # tyres where people tend to arrive
    kk = C.psmooth(tr.k, 6)
    for a, b_ in C.runs(np.abs(kk) > 1 / 84):
        ln_ = (b_ - a) % n; sgk = np.sign(kk[(a + ln_ // 2) % n]); side = 1 if sgk > 0 else 0
        if not town[(a + ln_ // 2) % n] or side == 0 and (a + ln_ // 2) % n < st0:
            along((a + 2) % n, (b_ + 8) % n, side, 1.35, -.40, lambda q, z_, an, sg, j: put("tyres", *q, z_ - .02, an + rng.normal(0, .04)))
    # ---- woods
    grid = {}; cell = 4.2

    def free(x, y, r):
        ci, cj = int(x // cell), int(y // cell); R = int(r // cell) + 1
        for a in range(ci - R, ci + R + 1):
            for b in range(cj - R, cj + R + 1):
                for (u, v, q) in grid.get((a, b), ()):
                    if (u - x) ** 2 + (v - y) ** 2 < max(r, q) ** 2:
                        return False
        return True
    mark = lambda x, y, r: grid.setdefault((int(x // cell), int(y // cell)), []).append((x, y, r)); BX = np.array([(b[0] - math.sin(b[2]) * b[4] / 2, b[1] + math.cos(b[2]) * b[4] / 2, math.hypot(b[3], b[4]) / 2) for b in boxes])
    for side in (0, 1):  # the avenue, planted 1811, both sides, one missing
        along(all0, all1, side, 10.5, 2.5, lambda q, z_, an, sg, j: (put(f"hetre{rng.choice([0, 2, 2])}", *q, (zat(*q) or z_) - .1, rng.uniform(0, 6.28), rng.uniform(.88, 1.06), 1), mark(*q, 8.)))
    along(near(840, 250), near(840, 251), 0, 9, 9, lambda *a: None)
    for k in range(9):
        q = np.array((858. + .4 * k, 190. + 6 * k)); z_ = zat(*q); put("haie", *q, z_ - .1, math.pi / 2 + .06); mark(*q, 5.)
    cand = rng.uniform((-1000, -700), (1180, 800), (210000, 2)); dc, ic, lc = tr.nearest(cand); first = np.argsort(np.where(dc - tr.b[ic].max(1) < 62, 0, 1), kind="stable"); cand, dc, ic, lc = cand[first], dc[first], ic[first], lc[first]; limc = np.where(lc > 0, tb[ic, 0], tb[ic, 1]); drc, sdc, _, _ = riv(cand[:, 0], cand[:, 1]); dbc = bro(cand[:, 0], cand[:, 1])[0]; den = C.noise2(cand[:, 0], cand[:, 1], 51, 3, 90); dark = C.noise2(cand[:, 0], cand[:, 1], 52, 2, 170); _, iv = C.cKDTree(V[:, :2]).query(cand); nzc = nz[iv]; mc = moor(cand[:, 0], cand[:, 1]); mdc = MEAD(cand[:, 0], cand[:, 1]); cnt = 0; low = {}

    def small(name, cap_, x_, y_, z_, s0, s1, r=1.1):
        if low.get(name, 0) < cap_:
            put(name, x_, y_, z_, rng.uniform(0, 6.28), rng.uniform(s0, s1), rng.uniform(.8, 1.15)); low[name] = low.get(name, 0) + 1; mark(x_, y_, r)
    va, vb = off(int(br), 0), np.array((-557.5, 26.)); seg = lambda x, y: (lambda p, e: float(np.linalg.norm(p - e * np.clip(p @ e / (e @ e), 0, 1))))(np.array((x, y)) - va, vb - va)  # nothing grows between the bridge and the fall
    for (x_, y_), dd, lm, dr_, sd_, db_, de, dk, nn, m_, md in zip(cand, dc, limc, drc, sdc, dbc, den, dark, nzc, mc, mdc):
        cl = dd - lm; tn = -480 < x_ < 372 and -335 < y_ < -200
        if cl < 1.2 or cl > 420 or dr_ < RW + (9 if sd_ > 0 else 3) or db_ < 4 or cnt > 9800 or (sd_ > 0 and dr_ < RW + 22 and gap(x_) < .35):
            continue
        if m_ > .45 and sd_ < 0:  # the moor
            if math.hypot((x_ - 832) / 1.25, y_ - 226) < 21 or any(math.hypot(x_ - px, y_ - py) < r * 1.3 for px, py, r, _ in PO) or wkk.query((x_, y_))[0] < 1.3 or (BX.size and (np.hypot(BX[:, 0] - x_, BX[:, 1] - y_) < BX[:, 2]).any()):
                continue
            u = rng.random()
            if cl < 60 and free(x_, y_, 1.0):
                small(f"molinie{rng.integers(2)}", 9000, x_, y_, zat(x_, y_), .75, 1.35, 1.0) if u < .80 else small("bruyere", 1300, x_, y_, zat(x_, y_), .8, 1.7, 1.2)
            elif cl > 9 and u < .035 * (1 + 3 * max(0, de)) and free(x_, y_, 9):
                k = rng.random(); put("solitaire" if k < .14 else f"bouleau{int(k < .6)}" if k < .80 else f"spruce{rng.choice([0, 2])}", x_, y_, zat(x_, y_) - .15, rng.uniform(-.5, .5) if k < .14 else rng.uniform(0, 6.28), rng.uniform(.5, .95), 1); mark(x_, y_, 9); cnt += 1
            continue
        if (tn and rng.random() < .93) or (md > .3 and rng.random() < .985) or nn < .48 or (BX.size and (np.hypot(BX[:, 0] - x_, BX[:, 1] - y_) < BX[:, 2] * .86 + 2.4).any()):
            continue
        if cl < 5.5:
            if rng.random() < .10 and free(x_, y_, 1.3) and not town[kd.query((x_, y_))[1]]:
                small("fougere", 1500, x_, y_, zat(x_, y_), .8, 1.3)
            continue
        r_ = 5.2 + max(0, cl - 26) * .050 + max(0, -de - .18) * 9; spr = (dk > .26 or (nn < .72 and rng.random() < .10)) and not tn and math.hypot(x_ + 520, y_ - 20) > 235  # beech and birch around the mill; the plantations start higher up
        if not free(x_, y_, r_ * (.72 if spr else 1)):
            if cl < 24 and rng.random() < .05 and free(x_, y_, 1.6):
                small("fougere" if rng.random() < .85 else f"roche{rng.integers(3)}", 1500, x_, y_, zat(x_, y_) - .03, .8, 1.4)
            continue
        z_ = zat(x_, y_)
        if z_ is None or seg(x_, y_) < 12 or (y_ < 27 and math.hypot(x_ + 562, y_ - 2) < 46):
            continue
        mark(x_, y_, r_ * (.72 if spr else 1)); cnt += 1; edge = cl < 13
        if spr:
            put(f"spruce{rng.choice([0, 1, 1, 2])}", x_, y_, z_ - .2, rng.uniform(0, 6.28), rng.uniform(.75, 1.2), rng.uniform(.8, 1.15))
        else:
            put(f"bouleau{rng.integers(2)}" if edge and rng.random() < .30 or m_ > .15 and rng.random() < .5 else f"hetre{rng.choice([0, 1, 1, 2])}", x_, y_, z_ - .2, rng.uniform(0, 6.28), rng.uniform(.62, 1.05) * (.85 if edge else 1), 1)
    J = span(S(2070), S(2960)); M = 15000; j_ = rng.choice(J, M); sg_ = rng.choice([1, -1], M); o_ = 1.2 + 62 * rng.random(M) ** 1.7  # moor grass, thickest where one drives past it
    for j, sg, o in zip(j_, sg_, o_):
        q = off(int(j), sg * (tb[j, 0 if sg > 0 else 1] + o)); z_ = zat(*q)
        if z_ is None or moor(*q) < .45 or math.hypot((q[0] - 832) / 1.25, q[1] - 226) < 21 or riv(*q)[1][0] > 0 or kd.query(q)[0] < tb[j].min() + 1.0 or any(math.hypot(q[0] - px, q[1] - py) < r * 1.25 for px, py, r, _ in PO) or wkk.query(q)[0] < 1.3 or C.noise2(q[:1], q[1:], 55, 2, 13)[0] < -.12 + .2 * rng.random():
            continue
        u = rng.random(); small(f"molinie{rng.integers(2)}", 9000, *q, z_, .7, 1.45, 1.0) if u < .86 else small("bruyere", 1900, *q, z_, .7, 1.6, 1.2)
    for dx, dy, k, sc in ((-7.2, -.4, 2, 1.9), (-5.0, -2.2, 0, 1.2), (6.6, -.2, 1, 1.9), (4.6, -2.6, 2, 1.0), (-9.6, 1.6, 0, 2.1), (9.4, 1.2, 2, 2.2), (3.4, -5.4, 0, .8), (-3.6, -6.0, 1, .8)):  # the fall comes down between these
        q = (-557.5 + dx, 28.2 + dy); put(f"roche{k}", *q, (zat(*q) or 5) - .25, rng.uniform(0, 6.28), sc, 1.25)
    for P in ledges:  # whatever has found a hold on the cliff
        for _ in range(len(P) // 2):
            a, k = rng.integers(1, len(P) - 1), rng.integers(3, P.shape[1] - 2); put(f"bouleau1" if rng.random() < .6 else "bruyere", *P[a, k], rng.uniform(0, 6.28), rng.uniform(.35, .8)) if P[a, k + 1, 2] - P[a, k, 2] < 3 else None
    for k in range(70):  # slate left over, all of it squared by hand
        q = np.array((205., -18.)) + rng.normal(0, 1, 2) * (34, 17); e, j = kd.query(q); put(f"ardoise{rng.integers(2)}", *q, zat(*q) - .1, rng.uniform(0, 6.28), rng.uniform(.5, 1.3), rng.uniform(.8, 1.2)) if e > tr.b[j].max() + 2 else None
    for k in range(46):
        q = rng.uniform((-280, 335), (110, 415)) if k < 30 else rng.uniform((530, -235), (690, -165)); e, j = kd.query(q)
        if e > 24 and not overlap((*q, 0, 4, 4)) and MEAD(*q) > .35:
            put(f"vache{int(rng.random() < .35)}", *q, zat(*q), rng.uniform(0, 6.28), rng.uniform(.95, 1.12))
    for p in ((620, 40), (470, 128), (360, -44), (590, -112), (-420, 400), (-640, 250)):
        j = near(*p); q = off(j, tr.b[j, 0] + 4.5); put("bois", *q, zat(*q), math.atan2(*tr.t[j][::-1]))
    for k in range(26):
        q = np.array((-557., 14.)) + rng.normal(0, 1, 2) * (7, 9); put(f"roche{rng.integers(3)}", *q, zat(*q) - .15, rng.uniform(0, 6.28), rng.uniform(.4, .95)) if kd.query(q)[0] > 12 else None
    ch = inst["eglise"][0]; wh = inst["roue"][0]
    data = tr.json(name="Vaufagne", env="ardenne", inst=inst, sectors=[S(1330), S(3020)], rain=[int(S(1860)), int(S(3230))], woods=[round(float(v), 1) for v in (all0 * ds, all1 * ds, 3150, 3480, 3760, 4140)], pave=[int((t1 + 12) % n), int(near(-440, -66))], bell=[ch[0], round(ch[2] + 15, 1), -ch[1]], fall=[-557.5, 4.0, -22.0], river=[[round(float(p[0]), 1), round(float(-p[1]), 1), round(float(z), 1)] for l in (riv, bro) for p, z in list(zip(l.p, l.z))[::max(1, len(l.p) // 45)]], rock=[[int(S(4240)), int(S(4600))], [int(S(3500)), int(S(3700))]], moorAt=[560, 112, -410],
                   corners=[dict(name=nm, at=near(*p)) for nm, p in (("La Fontaine", (-432, -266)), ("Rue des Ardoises", (-400, -160)), ("Pont du Moulin", (-562, -40)), ("Les Vêpres", (-634, 90)), ("L'Allée", (-340, 440)), ("La Fagne", (222, 418)), ("Le Dolmen", (310, 276)), ("La Baraque", (782, 220)), ("Les Chevreuils", (470, 108)), ("La Carrière", (150, -20)), ("Le Gué", (790, -190)), ("Blanche Roche", (600, -280)), ("L'Abribus", (438, -268)))])
    C.save("vaufagne", tr, me, data, smooth=("Terrain", "Road", "Kerb", "Hills"))
    print({k: len(v) for k, v in sorted(inst.items())}); print("houses", nh[0], "trees", cnt, "lap estimate", round(tr.lap_time()[0], 1), "bridge", br * ds, "avenue", all0 * ds, all1 * ds, "moor", mo0 * ds, mo1 * ds, "pools", len(PO))
    return tr


if __name__ == "__main__":
    build()
