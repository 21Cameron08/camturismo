"""Porto Sannita: seafront, town gate, church square, three hairpins through the lemon terraces, viaduct, cliff gallery, lighthouse, beach."""
import math
import numpy as np
from scipy.interpolate import RBFInterpolator
from kit.core import box
from tracks import common as C
from tracks.layouts import sannita


def yaw(v):  # props face -y; heading so that -y points along v
    return math.atan2(v[1], v[0]) + math.pi / 2


# coastline, land on the left walking this way: (x, y, cliff steepness)
COAST = [(-900, 1700, 1.6), (-820, 1200, 1.8), (-700, 860, 2.0), (-620, 620, 2.2), (-545, 440, 2.6), (-480, 340, 3.2), (-424, 268, 4.0), (-407, 192, 4.6), (-415, 116, 4.8), (-403, 44, 4.8), (-417, -26, 4.6), (-464, -68, 4.2), (-492, -122, 3.6),
         (-548, -140, 3.4), (-620, -140, 3.0), (-690, -132, 2.0), (-752, -164, 2.4), (-800, -205, 2.0), (-822, -250, 1.5), (-800, -296, 1.5), (-744, -330, 1.8), (-690, -342, 1.8), (-630, -346, 1.8), (-575, -362, 1.2),
         (-525, -352, .30), (-470, -338, .12), (-400, -326, .12), (-345, -306, .20), (-318, -278, 6), (-300, -277, 12), (-100, -277, 12), (100, -277, 12), (290, -277, 12), (330, -282, 8), (380, -292, 3), (430, -286, 2),
         (500, -262, 1.8), (580, -240, 1.4), (680, -226, 1.4), (780, -214, 1.6), (900, -236, 1.8), (1040, -262, 1.8), (1200, -250, 1.6), (1420, -330, 1.8), (1700, -360, 1.6), (2300, -500, 1.6)]
LAND = [(-500, 430, 118), (-560, 640, 150), (-760, 900, 170), (-900, 1500, 260), (-380, 420, 128), (-260, 420, 130), (-300, 620, 205), (-80, 420, 122), (-80, 600, 190), (60, 480, 112), (170, 470, 88), (170, 620, 126), (180, 800, 190), (330, 470, 128), (430, 600, 200),
        (560, 460, 138), (760, 480, 165), (820, 330, 116), (800, 190, 82), (820, 60, 56), (800, -80, 30), (960, 260, 130), (1000, 20, 70), (1100, -140, 40), (1300, 100, 120), (1700, 0, 110), (1700, 600, 280), (1050, 600, 230), (0, 1000, 330), (-400, 1050, 320), (500, 1000, 350), (1000, 1100, 400),
        (0, 1600, 470), (900, 1600, 500), (1800, 1500, 430), (-290, 40, 97), (-265, 130, 92), (-300, -60, 80), (-215, 30, 72), (-325, -140, 47), (-245, -140, 34), (-170, -60, 26), (-170, 60, 44), (-150, 140, 62),
        (160, 270, 44), (115, 160, 29), (75, 60, 17), (45, -60, 8.5), (20, -150, 5), (-210, -215, 4.4), (-100, -205, 4.4), (0, -205, 4.0), (150, -205, 4.2), (290, -205, 4.0), (250, -100, 8), (150, -120, 7), (-80, -120, 9), (-100, -30, 18), (250, 0, 14), (320, 80, 24), (250, 120, 32), (300, 205, 60),
        (440, -100, 9), (520, -60, 14), (600, -40, 21), (520, -170, 6), (640, -150, 15), (-762, -238, 23), (-590, -232, 36), (-480, -325, 1), (-400, -314, 1.4), (-345, -295, 1.8)] + [(x, -275, 2.85) for x in range(-300, 320, 50)]
RED, BLU, CRE, STO, STO2 = (.60, .06, .05), (.05, .14, .36), (.80, .76, .67), (.47, .40, .30), (.56, .49, .38)


class Coast:
    """Signed distance to the shore (positive inland) and the steepness of the nearest cliff."""

    def __init__(self, pts):
        self.p = np.array([q[:2] for q in pts], float); self.k = np.array([q[2] for q in pts], float)
        self.poly = np.vstack([self.p, [(2300, 2600), (-900, 2600)]])

    def __call__(self, x, y):
        q = np.c_[np.ravel(x), np.ravel(y)].astype(float); best = np.full(len(q), 1e18); k = np.zeros(len(q))
        for i in range(len(self.p) - 1):
            a, b = self.p[i], self.p[i + 1]; e = b - a; t = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = ((q - a - t[:, None] * e) ** 2).sum(1); m = d < best
            best = np.where(m, d, best); k = np.where(m, self.k[i] * (1 - t) + self.k[i + 1] * t, k)
        ins = np.zeros(len(q), bool); P = self.poly
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; c = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
            if c.any():
                ins ^= c & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
        return np.where(ins, 1, -1) * np.sqrt(best), k


def build(fast=False):
    tr = sannita(); me = C.Mesh(); rng = np.random.default_rng(6); n = tr.n; ds = tr.ds
    S = lambda m: int(round(m / ds)) % n
    near = lambda x, y: int(np.argmin(np.hypot(tr.p[:, 0] - x, tr.p[:, 1] - y)))
    inst = {}
    put = lambda name, x, y, z, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])
    coast = Coast(COAST)
    span = lambda a, b: np.array([(a + j) % n for j in range((b - a) % n + 1)])
    # ---- landmarks along the lap
    v0 = near(164, 368); vs = np.minimum((np.arange(n) - v0) % n, (v0 - np.arange(n)) % n) * ds
    drop = 33 * np.clip(1 - (vs / 118) ** 2, 0, 1) ** 1.25; via0, via1 = (v0 - int(104 / ds)) % n, (v0 + int(104 / ds)) % n
    g0, g1 = near(-383, 112), near(-385, -34); gal = np.zeros(n, bool); gal[span(g0, g1)] = True
    town0, town1 = near(-330, -250), near(520, 78); town = np.zeros(n, bool); town[span(town0, town1)] = True
    sea0, sea1 = near(-330, -250), near(318, -249); front = np.zeros(n, bool); front[span(sea0, sea1)] = True
    gate = near(367, -112)
    # road furniture hugs the road on the viaduct, in the gallery and under the gate
    for a, b, w in ((via0, via1, 1.3), (g0 - 3, g1 + 3, 1.7), (gate - 3, gate + 3, 1.5)):
        r = span(a % n, b % n); m = np.zeros(n); m[r] = 1; m = C.psmooth(m, 5)[:, None]; tr.b = tr.b * (1 - m) + (tr.w[:, None] + w) * m
    tr.b[span(g0, g1)] = tr.w[span(g0, g1), None] + 1.7; tr.b[span(via0, via1)] = tr.w[span(via0, via1), None] + 1.3
    # late brakers all leave the road at the same few bends round the lighthouse, so there is more verge there
    for s0, s1, side, w in ((3066, 3118, 0, 3.2), (3246, 3300, 0, 3.0), (3336, 3408, 1, 3.4), (3842, 3872, 0, 1.4)):
        m = np.zeros(n); m[span(S(s0), S(s1))] = 1; tr.b[:, side] += w * C.psmooth(m, 5)
    # ---- the land
    smp = np.arange(0, n, 6); L = np.array(LAND, float); X = np.vstack([np.c_[tr.p[smp], tr.z[smp] - drop[smp]], L])
    rbf = RBFInterpolator(X[:, :2], X[:, 2], kernel="thin_plate_spline", smoothing=2.0)

    def natural(x, y):
        x, y = np.clip(np.ravel(x), -1000, 1900), np.clip(np.ravel(y), -400, 1700); sd, _ = coast(x, y); return np.maximum(rbf(np.c_[x, y]), np.where(sd > 0, np.minimum(sd * .11, 3.0), -30))

    def cap(x, y):
        sd, k = coast(x, y); rough = np.clip(k - .5, 0, 1) * (k < 5); sd = sd + C.noise2(x, y, 41, 3, 46) * np.where(k > 3, 4.5, 7) * rough
        up = 1.0 * rough + sd * k * (1 + .25 * C.noise2(x, y, 43, 2, 30) * rough); return np.where(sd > 0, up, np.maximum(sd * .55 - .6, -14))

    def hills(x, y, d):
        f = np.clip((d - 14) / 110, 0, 1); return C.noise2(x, y, 3, 4, 130) * 15 * f * np.clip((y + 60) / 200, .10, 1) + C.noise2(x, y, 9, 4, 420) * 60 * np.clip((y - 520) / 500, 0, 1)
    # bank height behind the barrier from how the hillside crosses the road
    up = np.zeros((n, 2)); own = np.zeros((n, 2)); fall = np.zeros((n, 2), bool)
    for side, sg in ((0, 1), (1, -1)):
        o = sg * tr.b[:, side]; own[:, side] = [tr.height(i, np.array([o[i]]))[0] for i in range(n)]
        q = np.array([tr.at(i, np.array([o[i] + sg * 9]))[0] for i in range(n)]); dn = np.minimum(natural(q[:, 0], q[:, 1]), cap(q[:, 0], q[:, 1])) - own[:, side]
        up[:, side] = C.psmooth(np.where(town | (drop > 1), 0, np.clip((dn - .4) * .75, 0, 3.0)), 5)
        fall[:, side] = np.convolve(np.r_[dn[-4:], dn, dn[:4]] < -.3, np.ones(9), 'valid') > 0
    up[gal, 0] = 7.0; up[np.array([(g0 - 1) % n, (g1 + 1) % n]), 0] = 5.5; up[gal, 1] = 0
    ex = []
    for a, b in zip(COAST[:-1], COAST[1:]):
        a, b = np.array(a), np.array(b); e = b[:2] - a[:2]; ln = np.linalg.norm(e); nn = np.array((-e[1], e[0])) / ln; far = abs(a[0]) > 850 or a[1] > 500 or b[0] > 900; quay = min(a[2], b[2]) > 5
        for t in np.arange(0, 1, (26 if far else 20 if quay else 6.5) / ln):
            for o in ((-.5, .5, 4) if quay else (-26, -10, -2, 3, 9, 16, 24, 33) if far else (-16, -6, -1, 2, 4.5, 7.5, 11, 15, 20, 27)):
                ex.append(a[:2] + e * t + nn * o + (0 if quay else rng.normal(0, .8, 2)))
    gx, gy = np.meshgrid(np.arange(-500, 860, 15.), np.arange(-262, 520, 15.)); G = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-4.5, 4.5, (gx.size, 2)); dG, _, _ = tr.nearest(G); sG, _ = coast(G[:, 0], G[:, 1]); G = G[(dG > 34) & (sG > 34)]
    ex = np.array(ex); dE, iE, _ = tr.nearest(ex); ex = ex[dE > tr.b[iE].max(1) + 1.5]
    bank = np.array([tr.at(j, np.array([sg * (tr.b[j, side] + o)]))[0] for side, sg in ((0, 1), (1, -1)) for j in range(n) if up[j, side] > .2 and (j % 2 == 0 or up[j, side] > 5) for o in ((.30, .62) if up[j, side] > 5 else (.12, .75))])
    # where the land falls away outside the wall it falls outside, not between the road and the wall
    edge = np.array([tr.at(j, np.array([sg * (tr.b[j, side] + o)]))[0] for side, sg in ((0, 1), (1, -1)) for j in range(0, n, 2) if up[j, side] <= .2 and fall[j, side] and not town[j] and drop[j] < .3 for o in (-.15, .30, .62)])
    land = lambda *more: C.terrain(tr, hills, (-1900, -700, 2100, 1700), 54, extra=np.vstack([ex, G, bank, *more]), natural=natural, cap=cap, drop=drop, up=up, blend=15)
    V, F, *_ = land(); sd, _ = coast(V[:, 0], V[:, 1]); zat, znew = C.sampler(V, F[~((sd[F] < -45).all(1))]), None
    mac, dry, rock, sand, pave, grav = map(np.array, ((.075, .098, .036), (.27, .205, .085), (.42, .36, .285), (.66, .53, .345), (.34, .305, .25), (.36, .31, .235)))
    m = lambda c, c2, t: c * (1 - np.clip(t, 0, 1)[:, None]) + c2 * np.clip(t, 0, 1)[:, None]
    C.road(tr, me); C.kerb_mesh(tr, me, (.60, .10, .05), (.86, .84, .78))
    # sea: a grid that knows how far away the shore is
    xs = np.r_[np.linspace(-5200, -1000, 9), np.arange(-940, 1300, 20.), np.linspace(1360, 5200, 9)]; ys = np.r_[np.linspace(-5200, -900, 9), np.arange(-840, 760, 20.), np.linspace(820, 1900, 5)]
    gx, gy = np.meshgrid(xs, ys, indexing="ij"); sw, _ = coast(gx, gy); sw = sw.reshape(gx.shape); P = np.stack([gx, gy, np.zeros_like(gx)], -1); I = np.arange(gx.size).reshape(gx.shape)
    q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); q = q[(sw.ravel()[q] < 34).any(1)]
    me.add("Water", P.reshape(-1, 3), np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), None, np.c_[np.clip(-sw.ravel(), -40, 400) / 100, np.zeros(gx.size)])
    # ---- helpers for one-off masonry
    def bx(mat, x, y, z, sx, sy, sz, c, a=0.):
        q0 = box(0, 0, sz / 2, sx, sy, sz); g = q0.V[q0.T]; nn = np.abs(np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])).argmax(1); uv = np.concatenate([g[k][:, [(1, 2), (0, 2), (0, 1)][nn[k]]] for k in range(len(g))]) + (x * math.cos(a) + y * math.sin(a), z)
        q = q0.rot("z", math.degrees(a)).move(x, y, z); f = q.V[q.T].reshape(-1, 3); me.add(mat, f, np.arange(len(f)).reshape(-1, 3), c, uv)

    def sgrid(P, c, flip=False, su=None):
        """Stone surface with (metres along, metres across) coordinates."""
        P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))] if su is None else np.asarray(su); v = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1); lv = np.abs(np.diff(P[..., 2], axis=1)).max(1) if P.shape[1] == 2 else None
        if lv is not None and lv.mean() > .3 * v[:, 1].mean():
            v = P[..., 2]
        me.grid("Stone", P, c, np.stack([np.broadcast_to(u[:, None], v.shape), v], -1), flip=flip)

    def quad(mat, P, c=(1, 1, 1), uv=None, both=False):
        me.add(mat, P, [(0, 1, 2), (0, 2, 3)], c, uv)
        if both:
            me.add(mat, [P[1], P[0], P[3], P[2]], [(0, 1, 2), (0, 2, 3)], c, None if uv is None else [uv[1], uv[0], uv[3], uv[2]])
    # quay wall and coping
    for a in np.arange(-318, 330, 9.):
        bx("Stone", a + 4.5, -277.2, -4, 9, .9, 6.75, STO); bx("Matte", a + 4.5, -277.1, 2.72, 8.94, 1.3, .22, (.62, .58, .50))
        if int(a) % 2 == 0:
            put("bitta", a + 4.5, -276.9, 2.94)
    # ---- walls beside the mountain road: parapet towards the drop, retaining wall against the hill
    for side, sg in ((0, 1), (1, -1)):
        o = tr.b[:, side]; h = .72 + np.where(up[:, side] > .25, up[:, side] + .25, 0); h = np.where(gal, .72, h); on = ~town & (drop < 1.2) & ~(gal & (side == 0))
        for a, b in C.runs(on):
            r = span(a, b); prof = lambda hh, dn: [(0, -.35), (.03, hh), (-.05, hh), (-.05, hh + .13), (.52, hh + .13), (.52, hh), (.50, -dn)]
            P = np.array([[[*tr.at(j, np.array([sg * (o[j] + u)]))[0], own[j, side] + v] for u, v in prof(h[j], 3.2 if h[j] < 1.2 else .5)] for j in r]); Cc = np.zeros(P.shape); Cc[:] = STO; Cc[:, 2:6] = STO2
            sgrid(P, Cc, sg < 0)
    # ---- seafront and town: balustrade towards the sea, crowd barriers elsewhere, straw bales where people tend to arrive
    def along(a, b, side, step, off, fn):
        sg = 1 if side == 0 else -1; s = a * ds; e = s + ((b - a) % n) * ds
        while s < e:
            f = s / ds; j = int(f) % n; k = (j + 1) % n; u = f - int(f); q = (1 - u) * tr.at(j, np.array([sg * (tr.b[j, side] + off)]))[0] + u * tr.at(k, np.array([sg * (tr.b[k, side] + off)]))[0]
            fn(q, own[j, side] * (1 - u) + own[k, side] * u, math.atan2(tr.t[j][1], tr.t[j][0]), sg, j); s += step
    along(sea0, sea1, 1, 2.5, .25, lambda q, z, a, sg, j: put("balus", *q, z, a))
    along(town0, gate - 4, 0, 2.42, .2, lambda q, z, a, sg, j: put("transenna", *q, z, a)); along(sea1, gate - 4, 1, 2.42, .2, lambda q, z, a, sg, j: put("transenna", *q, z, a))
    for sd_ in (0, 1):
        along(gate + 4, town1, sd_, 2.42, .2, lambda q, z, a, sg, j: put("transenna", *q, z, a))
    kk = C.psmooth(tr.k, 6)
    for a, b in C.runs(np.abs(kk) > 1 / 70):
        ln = (b - a) % n; sgk = np.sign(kk[(a + ln // 2) % n]); side = 1 if sgk > 0 else 0
        def stack(q, z, ang, sg, j):
            for r in range(2 if not town[j] else 3):
                put("bale", *(q + rng.normal(0, .02, 2)), z + r * .5, ang + rng.normal(0, .04), 1, rng.uniform(.85, 1.15))
        along((a + 2) % n, (b + 9) % n, side, 1.08, -.38, stack)
        j = (a - 5) % n; sg = 1 if side == 0 else -1
    # ---- viaduct: seven stone arches
    r = span(via0, via1); off = lambda j, u: tr.at(j, np.array([u]))[0]
    e0, e1 = v0 - int(115 / ds), v0 + int(115 / ds); s0, s1 = v0 - int(121 / ds), v0 + int(121 / ds)
    for sg, side in ((1, 0), (-1, 1)):  # shoulder and parapet run on from solid ground to solid ground, with an abutment under each end
        P = np.array([[[*off(j, sg * u), tr.height(j, np.array([sg * u]))[0] - .008] for u in np.linspace(tr.w[j] - .02, tr.b[j, side] + .02, 3)] for j in span(s0 % n, s1 % n)]); sgrid(P, np.full(P.shape, 1.) * (.36, .33, .28), sg < 0)
        for a, b in ((e0, via0 + 1), (via1 - 1, e1)):
            P = np.array([[[*off(j, sg * (tr.b[j, side] + .38)), tr.z[j] - v] for v in (.8, 1.6 + drop[j] + 2.5)] for j in span(a % n, b % n)]); c = np.zeros(P.shape); c[:] = STO; c[:, 1] = np.array(STO) * .82; sgrid(P, c, sg > 0)
    r = span(e0 % n, e1 % n)
    for sg, side in ((1, 0), (-1, 1)):
        P = np.array([[[*off(j, sg * (tr.b[j, side] + u)), tr.z[j] + v] for u, v in ((0, -.06), (0, .85), (-.06, .85), (-.06, 1.0), (.50, 1.0), (.50, .85), (.45, .85), (.45, -.55), (.65, -.55), (.65, -.9), (.35, -.9))] for j in r]); c = np.zeros(P.shape); c[:] = STO2; c[:, 0] = (.36, .33, .28); c[:, 2:6] = CRE; sgrid(P, c, sg < 0)
    tot = ((via1 - via0) % n) * ds; nb = 9; bay = tot / nb; rad = bay / 2 - 1.5; rows = []
    gz = lambda j, u: (lambda q: natural(q[:1], q[1:])[0])(off(j, u))
    for k in range(nb):
        c0 = (k + .5) * bay; us = [-bay / 2, -rad - 1e-3] + list(-rad * np.cos(np.linspace(0, math.pi, 15))) + [rad + 1e-3, bay / 2]
        for q_, u in enumerate(us):
            s = c0 + u; f = s / ds; j0 = (via0 + int(f)) % n; j1 = (j0 + 1) % n; t = f - int(f); pr = abs(u) > rad; dep = 2.2 + rad - math.sqrt(max(rad * rad - u * u, 0)); rr = []
            for sg, side in ((1, 0), (-1, 1)):
                e = [off(jj, sg * (tr.b[jj, side] + .38)) for jj in (j0, j1)]; p = e[0] * (1 - t) + e[1] * t; zt = tr.z[j0] * (1 - t) + tr.z[j1] * t; zb = zt - drop[j0] - 5 if pr else zt - dep; rr.append((p, zt - .8, min(zb, zt - 1.6)))
            rows.append(rr)
    A = np.array([[(*a[0], a[1]), (*a[0], a[2]), (*b[0], b[2]), (*b[0], b[1])] for a, b in rows]); c = np.zeros(A.shape); c[:] = STO; c[:, 1:3] = np.array(STO) * .82
    for a, b, fl in ((0, 1, True), (1, 2, True), (2, 3, True)):
        sgrid(A[:, [a, b]], c[:, [a, b]], fl)
    # ---- the gallery: rock on the left, pillars and sea on the right
    r = span(g0, g1); H = 6.4; roof = (.38, .33, .265)
    P = np.array([[[*off(j, u), tr.z[j] + v] for u, v in ((tr.b[j, 0] - .06, -.3), (tr.b[j, 0] - .06, 4.3), (tr.b[j, 0] - 1.0, 5.8), (tr.b[j, 0] - 3.2, H), (-tr.b[j, 1] - .35, H))] for j in r]); sgrid(P, np.tile(np.array([STO, STO, np.array(STO) * .8, np.array(STO) * .7, np.array(STO) * .7]), (len(r), 1, 1)))
    P = np.array([[[*off(j, u), tr.z[j] + v] for u, v in ((-tr.b[j, 1] - 1.35, H - .1), (-tr.b[j, 1] - 1.45, H + .9), (-tr.b[j, 1] + 2, H + 1.3), (tr.b[j, 0] + .4, H + 1.9), (tr.b[j, 0] + 6, H + 2.2))] for j in r]); sgrid(P, np.tile(np.array([STO2, STO2, roof, roof, roof]), (len(r), 1, 1)))
    tot = ((g1 - g0) % n) * ds; nb = int(tot / 8.5); bay = tot / nb; rad = bay / 2 - .75; rows = []
    for k in range(nb):
        us = [-bay / 2, -rad - 1e-3] + list(-rad * np.cos(np.linspace(0, math.pi, 13))) + [rad + 1e-3, bay / 2]
        for u in us:
            f = ((k + .5) * bay + u) / ds; j0 = (g0 + int(f)) % n; j1 = (j0 + 1) % n; t = f - int(f); pr = abs(u) > rad; zb = -.6 if pr else H - .5 - (rad - math.sqrt(max(rad * rad - u * u, 0))) * .72
            e = [[off(jj, -(tr.b[jj, 1] + v)) for jj in (j0, j1)] for v in (.42, 1.35)]; zt = tr.z[j0] * (1 - t) + tr.z[j1] * t; rows.append([(*(e[0][0] * (1 - t) + e[0][1] * t), zt + H + .05), (*(e[0][0] * (1 - t) + e[0][1] * t), zt + zb), (*(e[1][0] * (1 - t) + e[1][1] * t), zt + zb), (*(e[1][0] * (1 - t) + e[1][1] * t), zt + H + .05)])
    A = np.array(rows); c = np.zeros(A.shape); c[:] = STO2; c[:, 1:3] = STO; sgrid(A[:, 0:2], c[:, 0:2], True); sgrid(A[:, 1:3], c[:, 1:3], True); sgrid(A[:, 2:4], c[:, 2:4], True)
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    def face(j, o, c, mat="Stone", sh=0.):
        T, N, p = tr.t[j], tr.nl[j], tr.p[j] + tr.t[j] * sh; tri = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in o]])); W = np.array([[*(p + N * a), tr.z[j] + b] for a, b in o]); me.add(mat, W, tri, c, o); me.add(mat, W, tri[:, ::-1], c, o)
    for j, sh in ((g0, -.4), (g1, .4)):  # portals
        bl, br = tr.b[j]; face(j, [(-br - 1.5, -.6), (-br - .3, -.6), (-br - .3, 4.2), (-br + 1.4, H - .5), (bl - 3, H - .5), (bl - 1, 5.4), (bl + .05, 4.0), (bl + .05, -.6), (bl + 7, -.6), (bl + 7, H + 3.2), (bl, H + 2.6), (-br - 1.5, H + 1.6)], STO2, sh=sh)
    # ---- Porta Marina: the town gate
    j = gate; bl, br = tr.b[j]; T, N, z0 = tr.t[j], tr.nl[j], tr.z[j]; t = np.linspace(0, math.pi, 13); arch = [(-math.cos(u) * (bl + br) / 2 + (bl - br) / 2, 4.2 + 2.9 * math.sin(u)) for u in t]; W = 4.2; TOP = 13.5; och = (.62, .40, .24)
    for sh in (-2.6, 2.6):
        o = [(-br - W, -1.5), (-br, -1.5)] + arch + [(bl, -1.5), (bl + W, -1.5), (bl + W, TOP), (-br - W, TOP)]; face(j, o, och, sh=sh)
        for u0, u1 in zip(arch[:-1], arch[1:]):  # voussoirs
            m_ = np.array([(bl - br) / 2, 4.2]); a, b = np.array(u0), np.array(u1); a2, b2 = m_ + (a - m_) * 1.10, m_ + (b - m_) * 1.10; g = T * (sh + math.copysign(.12, sh)); quad("Stone", [(*(tr.p[j] + g + N * q[0]), z0 + q[1]) for q in (a, b, b2, a2)], CRE, both=True)
    ring = [(-br, -1.5)] + arch + [(bl, -1.5)]; P = np.array([[(*(tr.p[j] + T * sh + N * a), z0 + b) for a, b in ring] for sh in (-2.6, 2.6)]); sgrid(P, np.full(P.shape, .34) * [1.1, .95, .78], True)
    P = np.array([[(*(tr.p[j] + T * sh + N * a), z0 + b) for a, b in ((-br - W, -1.5), (-br - W, TOP), (bl + W, TOP), (bl + W, -1.5))] for sh in (-2.6, 2.6)]); sgrid(P, np.full(P.shape, 1.) * och, True)
    A = math.atan2(N[1], N[0])
    for u in np.arange(-br - W + .7, bl + W, 1.9):
        for sh in (-2.3, 2.3):
            q = tr.p[j] + N * u + T * sh; bx("Stone", *q, z0 + TOP - .05, 1.05, .6, 1.25, och, A)
    for sh, e in ((-2.72, -1), (2.72, 1)):  # painted crest over the arch
        q = tr.p[j] + T * sh; quad("Matte", [(*(q + N * a * -e), z0 + b) for a, b in ((-1.1, 8.3), (1.1, 8.3), (1.1, 11.2), (-1.1, 11.2))], (.80, .74, .60), both=True); q = q + T * .05 * e; quad("Matte", [(*(q + N * a * -e), z0 + b) for a, b in ((-.75, 8.8), (0, 8.8), (0, 10.8), (-.75, 10.8))], BLU, both=True); quad("Matte", [(*(q + N * a * -e), z0 + b) for a, b in ((0, 8.8), (.75, 8.8), (.75, 10.8), (0, 10.8))], RED, both=True)
    # ---- buildings
    boxes = []; kd = C.cKDTree(tr.p); W_ = [8.4, 10.8, 12.6, 6.8, 13.2, 9.4, 8.6]; FL = [4, 3, 5, 5, 2, 3, 4]; SHOP = {0, 2, 5}

    def clear(x, y, a, w, dd, pad):
        ca, sa = math.cos(a), math.sin(a)
        for u in np.linspace(-.5, .5, 4):
            for v in np.linspace(0, 1, 4):
                q = (x + ca * u * w - sa * v * dd, y + sa * u * w + ca * v * dd); e, j = kd.query(q)
                if e < tr.b[j].max() + pad:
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
                ax = (math.cos(ang), math.sin(ang)); pa = [p[0] * ax[0] + p[1] * ax[1] for p in A]; pb = [p[0] * ax[0] + p[1] * ax[1] for p in B]
                if max(pa) < min(pb) + .05 or max(pb) < min(pa) + .05:
                    sep = True; break
            if not sep:
                return True
        return False
    j0 = tr.p[0]; at = lambda a, b: j0 + tr.t[0] * a + tr.nl[0] * b
    q = at(8, tr.b[0, 0] + 8); put("municipio", *q, 3.0, yaw(-tr.nl[0])); boxes.append((*q, yaw(-tr.nl[0]), 44, 16))
    ch = (356.5, 15.); ca = yaw((.30, -.95)); zc = tr.z[near(384, -8)] + .3; put("church", *ch, zc, ca); boxes.append((*ch, ca, 17, 30)); cb = (341.5, 9.5); put("campanile", *cb, zc, ca); boxes.append((cb[0], cb[1] - 3, ca, 7, 7))
    kshop = [0]

    def house(k, x, y, z, a, sign=False, t=None):
        put(f"casa{k}", x, y, z, a, 1, rng.uniform(.88, 1.08) if t is None else t); boxes.append((x, y, a, W_[k] - .25, 10))
        if sign and k in SHOP:
            c, s = math.cos(a), math.sin(a); w_ = min(W_[k] - 1.4, 6.6); r = kshop[0] % 12; kshop[0] += 1; f = lambda u, v, zz: (x + c * u - s * v, y + s * u + c * v, zz)
            quad("Shops", [f(-w_ / 2, -.17, z + 3.32), f(w_ / 2, -.17, z + 3.32), f(w_ / 2, -.17, z + 3.32 + w_ / 7), f(-w_ / 2, -.17, z + 3.32 + w_ / 7)], uv=[(0, r / 13), (1, r / 13), (1, (r + 1) / 13), (0, (r + 1) / 13)])

    def frontage(a, b, side, setback, gap=.0, skip=0.):
        sg = 1 if side == 0 else -1; s = a * ds; e = s + ((b - a) % n) * ds; last = -1
        while s < e:
            k = int(rng.integers(0, 7)); k = (k + 1) % 7 if k == last else k; last = k; w = W_[k]; j = int((s + w / 2) / ds) % n; an = yaw(-sg * tr.nl[j]); q = tr.at(j, np.array([sg * (tr.b[j, side] + setback)]))[0]
            if rng.random() >= skip and clear(*q, an, w, 10, setback * .55) and not overlap((*q, an, w - .3, 10)):
                house(k, *q, own[j, side] + .05, an, True); s += w + gap * rng.random()
            else:
                s += 2.0
    frontage(near(-296, -250), near(306, -249), 0, 6.5); frontage(near(362, -226), gate - 5, 1, 2.6); frontage(near(348, -240), near(372, -206), 1, 3.0); frontage(near(371, -190), gate - 5, 0, 2.6)
    frontage(gate + 5, near(366, -34), 0, 2.6); frontage(gate + 5, near(640, 74), 1, 2.8, .4); frontage(near(425, 0), near(600, 74), 0, 2.8, .5, .02)
    # the town climbs the hill behind the seafront; everybody wants to see the water
    cand = rng.uniform((-300, -232), (760, 118), (9000, 2)); order = np.argsort(cand[:, 1] + rng.uniform(0, 14, len(cand))); sc, _ = coast(cand[:, 0], cand[:, 1]); cnt = 0
    for o in order:
        x, y = cand[o]
        if sc[o] < 16 or (x > 560 and (y > 40 or rng.random() < .75)):
            continue
        z = zat(x, y); zb = zat(x, y + 9)
        if z is None or zb is None or z > 62 or abs(zb - z) > 6.0:
            continue
        core = math.exp(-((x - 150) / 300) ** 2 - ((y + 160) / 105) ** 2)
        if rng.random() > .16 + core * 1.2:
            continue
        k = int(rng.integers(0, 7)); a = .16 * C.noise2(np.array([x]), np.array([y]), 61, 1, 90)[0] + rng.choice([0, 0, 0, math.pi / 2, -math.pi / 2])
        if clear(x, y, a, W_[k], 10, 5.0) and not overlap((x, y, a, W_[k] + (0 if core > .5 else 3), 10 + (3.2 if core > .5 else 7))):
            house(k, x, y, min(z, zb) + .3, a); cnt += 1
        if cnt > 330:
            break
    for x, y in ((600, 185), (560, 178), (500, 176), (520, 252), (585, 268), (330, 215), (250, 250), (-60, 330), (-160, 300), (760, 200), (770, 320), (460, 330), (-330, 330), (840, 60), (980, -40), (1010, 40), (1060, -10)):  # farmhouses
        z = zat(x, y)
        if z is not None and clear(x, y, 0, 13, 10, 5) and not overlap((x, y, 0, 13, 10)):
            house(int(rng.choice([1, 4, 5])), x, y, min(z, zat(x, y + 9) or z) + .2, rng.normal(0, .2))
    for k in range(26):  # another village along the coast, for the far view
        x, y = rng.uniform(1120, 1330), rng.uniform(-215, -60); z = zat(x, y)
        if z is not None and z > 3 and not overlap((x, y, 0, 14, 12)):
            house(int(rng.integers(0, 7)), x, y, z - .5, rng.normal(0, .12))
    q = (-290, 40); put("torre", *q, zat(*q), 0, 1.25); boxes.append((q[0], q[1] - 6, 0, 13, 13)); q = (-776, -246); put("lighthouse", *q, zat(*q) - .3, .5); boxes.append((q[0], q[1] - 7, 0, 22, 14))
    # ---- paving, sand and verges, now that the houses are down
    x, y, z = V.T
    # the finished ground is the one drawn; the plain one stays behind for the planting, so that work on the verges does not reshuffle the hillsides
    for V, F, d, i, l in (land(edge), land()):
        sd, _ = coast(V[:, 0], V[:, 1])
        cx = V[F]; keep = ~((sd[F] < -45).all(1)); F = F[keep]
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V)
        for k in range(3):
            np.add.at(vn, F[:, k], fn)
        nz = vn[:, 2] / np.maximum(np.linalg.norm(vn, axis=1), 1e-9)
        w = tr.w[i]; out = np.abs(l) - w; lim = np.where(l > 0, tr.b[i, 0], tr.b[i, 1]); x, y, z = V.T
        n1 = C.noise2(x, y, 21, 3, 30); n2 = C.noise2(x, y, 22, 2, 8); n3 = C.noise2(x, y, 24, 3, 120)
        col = m(np.tile(mac, (len(V), 1)), dry, .42 + 1.3 * n1 + .5 * n3) * (1 + .15 * n2[:, None])
        terr = np.clip((.94 - nz) * 14, 0, 1) * np.clip((nz - .74) * 12, 0, 1) * np.clip(.65 + 2.4 * C.noise2(x, y, 33, 2, 150), 0, 1) * (y > -40) * (y < 480) * (x > -330) * (x < 860) * (sd > 60) * (d > lim + 2)
        col = m(col, np.array((.135, .150, .055)), terr * .75)
        rk = np.clip((.80 - nz) * 5, 0, 1); col = m(col, rock * (1 + .22 * n2[:, None]), rk)
        HB = np.array([(b[0] - math.sin(b[2]) * b[4] / 2, b[1] + math.cos(b[2]) * b[4] / 2) for b in boxes if b[0] < 640 and b[1] < 110]); hd, _ = C.cKDTree(HB).query(np.c_[x, y]); hd2 = C.cKDTree(HB).query(np.c_[x, y], 4)[0][:, 3]
        pv = np.clip((15 - hd) / 5 + .5 * n1, 0, 1) * (hd2 < 34) * (sd > .3) * (z < 60); pv = np.maximum(pv, (town[i] & (d < lim + 6)) * 1.0); pv = np.where((y < -232) & (y > -278) & (x > -322) & (x < 345) & (sd > .3), 1, pv); pv = np.where((np.abs(y + 275) < 3) & (x > -322) & (x < 335), 1, pv); col = m(col, pave * (1 + .10 * n2[:, None]), pv)
        sa = np.clip((3.4 - z) / 1.2, 0, 1) * np.clip((nz - .9) * 14, 0, 1) * (x < -322) * (x > -600) * (y < -270); col = m(col, sand, sa)
        vg = np.clip(1 - np.maximum(out - .4, 0) / 4, 0, 1) * ~town[i] * (d < lim + 1); col = m(col, grav * (1 + .2 * n2[:, None]), vg * (.75 + n2))
        col = m(col, np.array((.10, .12, .055)), np.clip((d - 420) / 400, 0, .7)); terr = terr * (pv < .3)
        if znew is None:
            znew = C.sampler(V, F); me.add("Terrain", V, F, col, np.c_[terr, np.where(sa > .4, 0., np.where(pv > .5, 1., .5))])  # v = ground kind: 0 sand, .5 nature, 1 paving
    # ---- start line
    for k in (-74, -36):
        q = at(k, -(tr.b[0, 1] + 1.9)); put("grandstand", *q, 2.75, yaw(tr.nl[0])); boxes.append((*q, yaw(tr.nl[0]), 37, 10))
        for r in range(10):
            for c in np.arange(-17, 17.2, .62):
                if rng.random() < .84:
                    loc = q - tr.nl[0] * (r * .85 + .55) + tr.t[0] * c; put(f"person{rng.integers(6)}", *loc, 2.75 + 1.6 + (r + 1) * .46 + .02, yaw(tr.nl[0]), rng.uniform(.9, 1.08))
    g = S(4); put("gantry", *tr.p[g], tr.z[g], math.atan2(tr.t[g][1], tr.t[g][0]) + math.pi / 2)

    def crowd(a, b, side, lo, hi, p, zf=None):
        sg = 1 if side == 0 else -1
        for j in span(a, b):
            for _ in range(3):
                if rng.random() < p:
                    q = tr.at(j, np.array([sg * (tr.b[j, side] + rng.uniform(lo, hi))]))[0] + rng.uniform(-1, 1, 2); z = zat(*q)
                    if z is not None and kd.query(q)[0] > tr.b[j, side] + .5:
                        put(f"person{rng.integers(6)}", *q, z + .02, yaw(-sg * tr.nl[j]) + rng.normal(0, .4), rng.uniform(1.5, 1.75))
    crowd(near(-250, -250), near(300, -249), 0, .7, 2.6, .26); crowd(near(20, -250), near(290, -249), 1, .7, 3.2, .20); crowd(near(-300, -250), near(-215, -250), 1, .7, 3, .15)
    crowd(near(330, -245), gate - 4, 1, .7, 2.0, .42); crowd(near(330, -245), gate - 4, 0, .7, 1.8, .24); crowd(gate + 4, near(480, 60), 0, .7, 2.0, .36); crowd(gate + 4, near(480, 60), 1, .7, 1.9, .3)
    for (x0, y0), (x1, y1), side in (((660, 76), (690, 146), 1), ((470, 138), (440, 206), 0), ((660, 240), (660, 312), 1), ((-60, 240), (-130, 232), 1), ((-690, -200), (-700, -270), 1)):
        a, b = near(x0, y0), near(x1, y1); crowd(a, b, side, 1.2, 5, .40)
    # advertising along the barriers, printed cloth
    def boards(a, b, side, gap=3, start=0, h0=.30, hh=.85):
        sg = 1 if side == 0 else -1; k = start
        for j in range(a, a + (b - a) % n, gap):
            i0, i1 = j % n, (j + 2) % n; e = [tr.at(q, np.array([sg * (tr.b[q, side] - .02)]))[0] for q in (i0, i1)]; z0, z1 = own[i0, side], own[i1, side]; P = [(*e[0], z0 + h0), (*e[1], z1 + h0), (*e[1], z1 + h0 + hh), (*e[0], z0 + h0 + hh)]; r = k % 8
            if sg < 0:
                P = [P[1], P[0], P[3], P[2]]
            me.add("Ads", P, [(0, 1, 2), (0, 2, 3)], None, [(0, r / 8), (1, r / 8), (1, (r + 1) / 8), (0, (r + 1) / 8)]); k += 1
    boards(near(-190, -250), near(70, -250), 0); boards(near(130, -250), near(250, -250), 0, 6, 3); boards(near(368, -190), gate - 5, 1, 4, 5); boards(near(520, 78), near(640, 74), 1, 4, 1, .1, .7); boards(near(-622, -286), near(-540, -306), 1, 3, 2, .06, .7); boards(near(-20, 260), near(-150, 236), 1, 4, 4, .08, .7)
    # bunting across the town streets
    PAL = ((.60, .06, .05), (.85, .82, .74), (.05, .30, .16), (.80, .55, .08), (.06, .18, .42), (.27, .62, .46))
    for jb in list(range(near(362, -226), gate - 3, 7)) + list(range(gate + 5, near(366, -40), 6)) + list(range(near(470, 46), near(560, 76), 8)):
        jb %= n; a, b = off(jb, tr.b[jb, 0] + 2.5), off(jb, -tr.b[jb, 1] - 2.5); z = tr.z[jb] + 8.4; m_ = 26
        for u in range(m_):
            f0, f1 = u / m_, (u + .8) / m_; s0, s1 = [z - 1.5 * 4 * f * (1 - f) for f in (f0, f1)]; p0, p1 = a + (b - a) * f0, a + (b - a) * f1; pm = (p0 + p1) / 2; c = np.array(PAL[(u + jb) % 6]); V_ = [(*p0, s0), (*p1, s1), (*pm, (s0 + s1) / 2 - .52)]; me.add("Matte", V_, [(0, 1, 2)], c); me.add("Matte", V_, [(2, 1, 0)], c * .8)
    # town name boards, the way Italy does them: hello, and goodbye crossed out
    for jx, row, dr in ((near(-352, -250), 10, 1), (near(596, 74), 11, 1)):
        q = tr.at(jx, np.array([-(tr.b[jx, 1] + 1.2)]))[0]; T_ = -tr.t[jx]; N_ = np.array((-T_[1], T_[0])); z = own[jx, 1] + 1.3; e = [q + N_ * 1.5, q - N_ * 1.5]; e = e[::-1]
        r = 0 if row == 10 else 1; quad("Shops", [(*e[0], z), (*e[1], z), (*e[1], z + 1.0), (*e[0], z + 1.0)], uv=[(r / 2, 12 / 13), ((r + 1) / 2, 12 / 13), ((r + 1) / 2, 1), (r / 2, 1)]); quad("Matte", [(*(e[1] + tr.t[jx] * .04), z), (*(e[0] + tr.t[jx] * .04), z), (*(e[0] + tr.t[jx] * .04), z + 1), (*(e[1] + tr.t[jx] * .04), z + 1)], (.45, .46, .47))
        for u in e:
            bx("Matte", *(u + tr.t[jx] * .1), z - 1.6, .07, .07, 2.7, (.45, .46, .47))
    # ---- harbour: pontoons, boats, breakwater
    for k, x in enumerate((60, 118, 176, 234)):
        bx("Matte", x, -308, .25, 2.2, 60, .35, (.36, .28, .20))
        for u in range(9):
            for s in (-1, 1):
                if rng.random() < .86:
                    y = -285 - u * 6.2
                    if u < 5 and k % 2 == 0:
                        put(f"gozzo{rng.integers(4)}", x + s * 4.4, y, 0, (0 if s > 0 else math.pi) + rng.normal(0, .06), rng.uniform(.9, 1.15))
                    elif u % 2 == 0:
                        put(f"yacht{rng.integers(2)}", x + s * 8.0, y - 1, 0, (0 if s > 0 else math.pi) + rng.normal(0, .03), rng.uniform(.8, 1.15))
        for u in range(8):
            bx("Matte", x + 1.0, -282 - u * 7.5, -3, .28, .28, 4.4, (.25, .19, .14))
    for x, y, a in ((-250, -284, 0), (-60, -286, math.pi), (10, -284.5, 0), (300, -345, 2.6)):
        put("launch", x, y, 0, a, 1.0)
    for k in range(16):
        x, y = rng.uniform(-300, 40), rng.uniform(-350, -292)
        if y > -291 or x > -340:
            put(f"gozzo{rng.integers(4)}", x, y - 8, 0, rng.uniform(0, 6.28), rng.uniform(.9, 1.1))
    for k in range(34):
        a, r = rng.uniform(3.3, 6.1), rng.uniform(430, 1500); x, y = 0 + r * math.cos(a), -120 + r * math.sin(a) * .9; s_, _ = coast(np.array([x]), np.array([y]))
        if s_[0] < -60 and not (-20 < x < 460 and y > -470):
            put(f"yacht{rng.integers(2)}", x, y, 0, rng.uniform(0, 6.28), rng.uniform(1, 1.6))
    mole = np.array([(420, -290), (424, -340), (400, -390), (340, -418), (250, -426), (150, -424)], float); sg_ = np.linalg.norm(np.diff(mole, axis=0), axis=1); cum = np.r_[0, np.cumsum(sg_)]
    for s in np.arange(0, cum[-1], 6.0):
        e = [np.array([np.interp(u, cum, mole[:, k]) for k in (0, 1)]) for u in (s, min(s + 6.2, cum[-1]))]; c_ = (e[0] + e[1]) / 2; a = math.atan2(*(e[1] - e[0])[::-1]); bx("Matte", *c_, -3, 6.4, 5.4, 5.1, (.46, .43, .37), a); bx("Matte", *(c_ + np.array((math.sin(a), -math.cos(a))) * 2.4), 2.1, 6.4, .7, 1.3, (.50, .47, .41), a)
        for _ in range(5):
            o_ = rng.uniform(3.2, 9.5); q = c_ + np.array((math.sin(a), -math.cos(a))) * o_ + rng.normal(0, 1, 2); put(f"rock{rng.integers(2)}", *q, max(-.4, 1.7 - (o_ - 3) * .34), rng.uniform(0, 6.28), rng.uniform(1.0, 1.7), rng.uniform(.9, 1.4))
    put("beacon", 150, -424, 2.1)
    # ---- the beach with no shop (there is now a cart)
    for x in np.arange(-505, -340, 3.6):
        for r, y in enumerate(np.arange(-334, -296, 4.2)):
            s_, _ = coast(np.array([x]), np.array([y])); e, jj = kd.query((x, y))
            if 6 < s_[0] < 34 and e > tr.b[jj].max() + 3.5 and rng.random() < .93:
                z = zat(x, y); c = int((x + 505) // 26) % 3; put(f"ombra{c}", x, y, z, rng.uniform(0, 1), rng.uniform(.95, 1.05)); put(f"lettino{c % 2}", x - .95, y - .5, z, -1.57 + rng.normal(0, .06)); put(f"lettino{c % 2}", x + .95, y - .5, z, -1.57 + rng.normal(0, .06))
                if rng.random() < .45:
                    put(f"person{rng.integers(6)}", x + rng.uniform(-1.5, 1.5), y - 1.6, z, rng.uniform(0, 6), rng.uniform(1.3, 1.7))
    q = np.array((-404., -276.)); put("cart", *q, zat(*q), yaw((0, 1)) + .3); boxes.append((*q, 0, 4, 4))
    for k in range(9):
        put(f"person{rng.integers(6)}", q[0] + 1.6 + k * .75, q[1] + 1.2 + rng.normal(0, .15), zat(q[0] + 2 + k * .75, q[1] + 1.2), 1.57, rng.uniform(1.4, 1.75))
    # ---- sea stacks and boulders
    def stack_(x, y, r, h, seed):
        import bmesh
        q = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); W = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
        for _ in range(16):
            nn = q.normal(size=3) * [1, 1, .55]; nn /= np.linalg.norm(nn); e = W @ nn - q.uniform(.55, .86); W = W - np.outer(np.maximum(e, 0), nn)
        W = W * (1 + .05 * C.noise2(W[:, 0] * 40 + W[:, 2] * 13, W[:, 1] * 40 + W[:, 2] * 29, seed, 3, 12)[:, None]) * [r, r * q.uniform(.7, 1), h] + [x, y, h * .30]
        f = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]); vv = np.zeros_like(W)
        for k in range(3):
            np.add.at(vv, T[:, k], f)
        up_ = vv[:, 2] / np.maximum(np.linalg.norm(vv, axis=1), 1e-9); c = rock * np.ones((len(W), 1)); t = np.clip((up_ - .72) * 6, 0, 1)[:, None] * (W[:, 2:] > h * .55); c = c * (1 - t) + mac * 1.3 * t; me.add("Terrain", W, T, c, np.zeros((len(W), 2)))
    def isle(x, y, r, h, seed):
        a = np.linspace(0, 2 * np.pi, 49)[:-1]; ro = np.array([0, .2, .4, .58, .74, .86, .94, .985, 1.0, 1.02]); q = np.random.default_rng(seed); sh = 1 + .22 * np.sin(a * 2 + seed) + .10 * np.sin(a * 5 + seed * 2) + .05 * np.sin(a * 11 + seed)
        X_ = x + r * 1.5 * (ro[:, None] * sh) * np.cos(a); Y_ = y + r * .8 * (ro[:, None] * sh) * np.sin(a); f = np.clip(1 - ro ** 2.4, 0, 1)[:, None] ** .8; Z_ = h * (.30 * (ro < 1)[:, None] + .70 * f * (1 + .55 * C.noise2(X_, Y_, seed, 3, r * .7))) - 4 * (ro >= 1)[:, None]
        P = np.stack([X_, Y_, Z_], -1); P = np.concatenate([P, P[:, :1]], 1); c = np.zeros(P.shape); c[:] = mac * 1.25; c[-4:] = rock; me.grid("Terrain", P, c, np.zeros(P.shape[:2] + (2,)), flip=True)
    for q in ((-1500, -1500, 230, 130, 3), (-1050, -1750, 90, 46, 4), (1700, -1500, 300, 170, 5), (2500, -1100, 260, 120, 6)):
        isle(*q)
    for k, (x, y, r, h) in enumerate(((-520, 40, 15, 34), (-556, 78, 9, 19), (-500, 96, 6, 10), (-930, -300, 22, 30), (-968, -262, 10, 13), (-640, -420, 9, 11), (-617, -404, 5, 6), (560, -330, 10, 13), (590, -348, 6, 7), (980, -360, 26, 44))):
        stack_(x, y, r, h, 300 + k)
    for a, b in zip(COAST[4:-6], COAST[5:-5]):
        if .9 < min(a[2], b[2]) < 5:
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            for t in np.arange(0, 1, 4.6 / ln):
                q = np.array(a[:2]) * (1 - t) + np.array(b[:2]) * t + rng.normal(-1, 3.4, 2); put(f"rock{rng.integers(2)}", *q, rng.uniform(-.5, .4), rng.uniform(0, 6.28), rng.uniform(.9, 3.0), rng.uniform(1.1, 1.6))
    # ---- green things
    grid = {}; cell = 4.2

    def free(x, y, r):
        ci, cj = int(x // cell), int(y // cell); R = int(r // cell) + 1
        for a in range(ci - R, ci + R + 1):
            for b in range(cj - R, cj + R + 1):
                for (u, v, q) in grid.get((a, b), ()):
                    if (u - x) ** 2 + (v - y) ** 2 < max(r, q) ** 2:
                        return False
        return True
    BX = np.array([(b[0] - math.sin(b[2]) * b[4] / 2, b[1] + math.cos(b[2]) * b[4] / 2, math.hypot(b[3], b[4]) / 2) for b in boxes])
    built = lambda x, y, pad: bool((np.hypot(BX[:, 0] - x, BX[:, 1] - y) < BX[:, 2] * .82 + pad).any())

    def plant(name, x, y, r, s=1., t=1., pad=1., sink=.12):
        if built(x, y, pad) or not free(x, y, r):
            return False
        z = zat(x, y)
        if z is None or z < .8:
            return False
        grid.setdefault((int(x // cell), int(y // cell)), []).append((x, y, r)); put(name, x, y, z - sink, rng.uniform(0, 6.28), s, t); return True
    for k, x in enumerate(np.arange(-300, 300, 13.)):  # palms on the promenade, lanterns between them
        for y, o in ((-268.5, 0), (-236.2, 6.5)):
            q = (x + o, y); (plant("palm0", *q, 2, rng.uniform(.8, 1.12), 1, .2) if (k % 2 or y < -260) else None)
        put("lantern", x + 6.5, -262.6, 2.95, 0) if not built(x + 6.5, -262.6, 0) else None
    for k in range(40):  # cafes
        x = rng.uniform(-280, 290); q = (x, -250 + 10.6 + rng.uniform(3.2, 4.6))
        if not built(*q, -1) and free(*q, 3.4):
            grid.setdefault((int(q[0] // cell), int(q[1] // cell)), []).append((*q, 3.4)); put("cafe", *q, 3.0, rng.uniform(0, 6))
    fz = RBFInterpolator(V[::1][:, :2], nz, neighbors=8) if False else None
    tv = C.cKDTree(V[:, :2]); val = lambda x, y, a: a[tv.query((x, y))[1]]
    rows = ((near(-560, -174), near(-660, -186), 0, "cypress"), (near(-622, -286), near(-540, -306), 0, "cypress"), (near(-90, 230), near(-240, 264), 1, "cypress"), (near(600, 74), near(640, 74), 0, "cypress"))
    for a, b, side, nm in rows:
        along(a, b, side, 9., 2.6, lambda q, z, an, sg, j: plant(f"{nm}{rng.integers(2)}", *q, 2, rng.uniform(.8, 1.1), 1, .5))
    cand = rng.uniform((-840, -345), (900, 700), (90000, 2)); dc, ic, lc = tr.nearest(cand); first = np.argsort(np.where(dc < 90, 0, np.where(dc < 200, 1, 2)), kind="stable"); cand, dc, ic, lc = cand[first], dc[first], ic[first], lc[first]
    limc = np.where(lc > 0, tr.b[ic, 0], tr.b[ic, 1]); sdc, kc = coast(cand[:, 0], cand[:, 1]); den = C.noise2(cand[:, 0], cand[:, 1], 51, 3, 80); kind = C.noise2(cand[:, 0], cand[:, 1], 52, 2, 130); _, iv = tv.query(cand); nzc, tc, pvc = nz[iv], terr[iv], pv[iv]
    cnt = {}
    for (x, y), dd, lm, s_, de, ki, nn, te, pp, ci_ in zip(cand, dc, limc, sdc, den, kind, nzc, tc, pvc, ic):
        cl = dd - lm
        if cl < 2.6 or s_ < 9 or (-560 < x < -322 and s_ < 36 and y < -270) or nn < .60 or cl > 420 or (drop[ci_] > .5 and dd < lm + 7):
            continue
        if pp > .4:
            if y > -225 and rng.random() < .10:
                plant(("cypress1", "lemon", "oleander", "pine1")[rng.integers(4)], x, y, 5, rng.uniform(.7, 1), 1, 1.2)
            continue
        if te > .35:
            nm = "lemon" if ki > -.05 else "olive"; ok = plant(nm, x, y, 4.3 + max(0, cl - 120) * .02, rng.uniform(.8, 1.15), rng.uniform(.85, 1.2), 1.5)
        elif cl < 9 and rng.random() < .5:
            ok = plant(("oleander", "agave", "macchia", "macchia")[rng.integers(4)], x, y, 2.4, rng.uniform(.8, 1.4), rng.uniform(.85, 1.2), .6); nm = "low"
        elif de > .12 and cl > 5 and s_ > 13:
            nm = "cypress" if rng.random() < .07 else "pine" if ki > -.12 else "olive"; ok = plant(nm if nm == "olive" else f"{nm}{rng.integers(2)}", x, y, (7.6 if nm == "pine" else 5.4) + max(0, cl - 80) * .02, rng.uniform(.75, 1.2), rng.uniform(.85, 1.15), 2.5)
        else:
            nm = "macchia"; ok = plant(nm, x, y, 3.6 + max(0, cl - 40) * .035, rng.uniform(.9, 2.3), rng.uniform(.75, 1.25), .8) if cnt.get(nm, 0) < 3200 else False
        cnt[nm] = cnt.get(nm, 0) + bool(ok)
        if sum(cnt.values()) > 7600:
            break
    for k in range(16):  # gulls: x, y, z is the middle of the circle, scale the size
        put("gull", *((rng.uniform(-300, 420), rng.uniform(-420, -260)) if k < 9 else (rng.uniform(-820, -480), rng.uniform(-340, 120))), rng.uniform(16, 42) + (0 if k < 9 else 30), rng.uniform(0, 6.28), rng.uniform(1.1, 1.5))
    # what can be heard from the road: how far the water is and on which side, and where the bells hang
    j8 = np.arange(0, n, 8); sj, _ = coast(tr.p[j8, 0], tr.p[j8, 1]); sl, _ = coast(tr.p[j8, 0] + tr.nl[j8, 0] * 9, tr.p[j8, 1] + tr.nl[j8, 1] * 9); shore = [[round(float(a), 1), round(float((a - b) / 9), 2)] for a, b in zip(sj, sl)]
    for v in (v for k, v in inst.items() if k != "bale"):  # then everything that stood on the ground is set down on the finished ground
        for q in v:
            z0, z1 = zat(q[0], q[1]), znew(q[0], q[1])
            if z0 is not None and z1 is not None and abs(q[2] - z0) < .16 and abs(z1 - z0) > .02:
                q[2] = round(q[2] + z1 - z0, 2)
    data = tr.json(name="Porto Sannita", env="coast", inst=inst, shore=shore, bell=[round(float(cb[0]), 1), round(float(zc + 22), 1), round(float(-cb[1]), 1)], sectors=[S(1040), S(2560)], gallery=[int(g0), int(g1)],
                   corners=[dict(name=nm, at=near(*p)) for nm, p in (("Porta Marina", (366, -220)), ("San Gelasio", (384, -10)), ("Limonaia", (712, 114)), ("Curva della Nonna", (420, 174)), ("Terzo Tornante", (694, 280)), ("Viadotto", (164, 368)), ("Belvedere", (-112, 226)), ("La Galleria", (-374, 60)), ("Il Faro", (-712, -245)), ("Spiaggia", (-530, -306)))])
    tr.b = tr.b - .06  # cars stop at the face of the coping stones, which overhang the walls
    C.save("sannita", tr, me, data, smooth=("Terrain", "Road", "Kerb"))
    print({k: len(v) for k, v in sorted(inst.items())}); print("houses", sum(len(v) for k, v in inst.items() if k.startswith("casa")), "plants", cnt, "lap estimate", round(tr.lap_time()[0], 1))
    print("gallery", g0 * ds, g1 * ds, "viaduct", via0 * ds, via1 * ds, "gate", gate * ds, "clear seaward min", min(coast(*tr.at(j, np.array([-(tr.b[j, 1])]))[0])[0][0] for j in range(0, n, 5)))
    return tr


if __name__ == "__main__":
    build()
