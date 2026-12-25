"""Presque: once round the block. A straight that ends in the sun, a monument to a man who was nearly right, the elevated railway, two crooked bridges, a wharf, an alley, a brewery. Two kilometres, and somebody lives along every metre of it."""
import math
import numpy as np
from kit.core import box
from tracks import common as C
from tracks import town_props as P
from tracks.layouts import presque, presque_ground, DIV, MKT, QUAY, BREW, OFF, RIVX, RIVW

LW, LH, WL, RW0, RW1 = P.LW, P.LH, -5.4, RIVX - RIVW, RIVX + RIVW
CONC, WALK, TAR, STO, RED = (.40, .39, .365), (.285, .275, .255), (.060, .060, .062), (.30, .28, .25), (.250, .050, .038)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def yaw(v):  # props face -y; heading so that -y points along v
    return math.atan2(v[1], v[0]) + math.pi / 2


def build():
    tr = presque(); me = C.Mesh(); rng = np.random.default_rng(1673); n = tr.n; ds = tr.ds; S = lambda m: int(round(m / ds)) % n; kd = C.cKDTree(tr.p); SP = P.specs()
    near = lambda x, y: int(np.argmin(np.hypot(tr.p[:, 0] - x, tr.p[:, 1] - y))); span = lambda a, b: np.array([(a + j) % n for j in range((b - a) % n + 1)]); off = lambda j, u: tr.at(j, np.array([u]))[0]; X, Y = tr.p.T
    inst = {}; put = lambda name, x, y, z, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])
    river = (X > RW0) & (X < RW1); al0, al1 = near(QUAY + 14, 178), near(BREW - 16, 178)

    def Z(x, y):  # the ground: the street plan, and near the race road whatever the race road does
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d, i = kd.query(np.c_[x.ravel(), y.ravel()]); t = sm(12.8, 14.6, d).reshape(x.shape); return tr.z[i].reshape(x.shape) * (1 - t) + presque_ground(x, y) * t
    z1 = lambda x, y: float(Z(np.array([x]), np.array([y]))[0])

    def bx(mat, x, y, z, sx, sy, sz, c, a=0.):
        q = box(0, 0, sz / 2, sx, sy, sz).rot("z", math.degrees(a)).move(x, y, z); f = q.V[q.T].reshape(-1, 3); me.add(mat, f, np.arange(len(f)).reshape(-1, 3), c)

    def bar(a, b, r, c, mat="Steel", r2=None):
        a, b = np.array(a, float), np.array(b, float); t = b - a; t /= np.linalg.norm(t); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(t, u); r2 = r if r2 is None else r2
        V = [p + r * su * u + r2 * sv * v for p in (a, b) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = [q for k in range(4) for j in ((k + 1) % 4,) for q in ((k, j, j + 4), (k, j + 4, k + 4))]; V = np.array(V)[np.array(T)].reshape(-1, 3); me.add(mat, V, np.arange(len(V)).reshape(-1, 3), c)
    # ---- the ground, in two halves with a river between them, and the lake
    fine = lambda a, b, s: list(np.arange(a, b, s)); ys = sorted(fine(-1100, -160, 60) + fine(-160, 380, 7) + fine(380, 880, 40) + [880, 167.9, 168.1, 317., 322.])
    for xs in (sorted(fine(-1700, -580, 80) + fine(-580, RW0, 7) + [RW0]), sorted([RW1] + fine(RW1 + 3, 420, 6) + fine(420, 1700, 80) + [1700])):
        gx, gy = np.meshgrid(xs, ys, indexing="ij"); z = Z(gx, gy); d, _ = kd.query(np.c_[gx.ravel(), gy.ravel()]); z = z - .34 * (d.reshape(gx.shape) < 13.6); me.grid("Ground", np.stack([gx, gy, z], -1), np.broadcast_to(TAR, gx.shape + (3,)))
    me.grid("Water", np.array([[(-2600, -1100, WL), (-2600, 2600, WL)], [(2600, -1100, WL), (2600, 2600, WL)]], float), np.ones((2, 2, 3)), flip=False)
    # ---- road, kerbs, gutter, barrier
    C.road(tr, me); C.kerb_mesh(tr, me, (.40, .055, .040), (.70, .67, .58), width=.9)
    ix = np.r_[np.arange(n), 0]; alley = np.zeros(n, bool); alley[span(al0, al1)] = True
    for side, sg in ((0, 1), (1, -1)):
        D = tr.w[:, None] - .01 + (tr.b[:, side] + .02 - tr.w)[:, None] * np.array([0, .30, 1]); Q = np.array([[[*q, z] for q, z in zip(tr.at(i, sg * D[i]), tr.height(i, sg * D[i]))] for i in ix]); c = np.zeros(Q.shape); c[:, 0] = (.10, .10, .10); c[:, 1:] = (.21, .205, .195); c[::2] *= .93; c[river[ix]] = (.12, .115, .11); c[alley[ix]] = (.150, .085, .062); me.grid("Apron", Q, c, flip=sg < 0)
        o = sg * tr.b[:, side]; jersey = [(-.03, -.06), (-.03, .07), (.09, .30), (.16, .86), (.32, .86), (.40, .30), (.54, .07), (.54, -.5)]
        C.strip(tr, me, "Matte", jersey, side=sg, offset=o, colour=lambda i, p: np.tile(np.array(CONC) * (.90 + .10 * ((i // 2) % 3 == 0)), (len(p), 1)))
    # ---- pavements beside the race road
    F = np.full((n, 2), 12.6); F = np.maximum(F, tr.b + 2.6); R = 1 / np.maximum(np.abs(tr.k), 1e-6)
    for side, sg in ((0, 1), (1, -1)):
        F[:, side] = np.where(tr.k * sg > 1 / 60, np.minimum(F[:, side], np.maximum(R - 1.2, tr.b[:, side] + .5)), F[:, side])
    wh = (np.abs(X - QUAY) < 8) & (Y > 196) & (Y < 316); F[wh, 1] = X[wh] - RW1 - .2; F[river] = tr.b[river] + 3.1; F0 = F.copy()
    for side, sg in ((0, 1), (1, -1)):
        rows = []
        for i in ix:
            q = tr.at(i, sg * np.array([tr.b[i, side] + .36, (tr.b[i, side] + F[i, side]) / 2, F[i, side], F[i, side] + .02])); z = tr.height(i, np.array([sg * tr.b[i, side]]))[0]; rows.append([(*q[0], z + .15), (*q[1], z + .16), (*q[2], z + .15), (*q[3], z - (.35 if river[i] else 1.6))])
        for a, b in zip(range(n), range(1, n + 1)):
            if abs(F[a, side] - F[b % n, side]) > 1.5:  # where the bridge begins
                rows[b][2:] = [tuple(v) for v in rows[b][2:]]
        c = np.broadcast_to(WALK, (len(rows), 4, 3)).copy(); c[river[ix]] = (.19, .175, .155); me.grid("Walk", np.array(rows, float), c, flip=sg < 0)
    # ---- blocks: raised pavement round everything that is not a street. [x0, y0, x1, y1] of the building line, and how much pavement each side has
    SL = []

    def slab(x0, y0, x1, y1, e=(0, 0, 0, 0)):
        x0, y0, x1, y1 = x0 - e[0], y0 - e[1], x1 + e[2], y1 + e[3]; SL.append((x0, y0, x1, y1)); u, v = np.linspace(x0, x1, max(2, int((x1 - x0) / 9)) + 1), np.linspace(y0, y1, max(2, int((y1 - y0) / 9)) + 1); gx, gy = np.meshgrid(u, v, indexing="ij"); z = Z(gx, gy) + .15; me.grid("Walk", np.stack([gx, gy, z], -1), np.broadcast_to(WALK, gx.shape + (3,)))
        for E, f in ((np.stack([gx[0], gy[0], z[0]], -1), False), (np.stack([gx[-1], gy[-1], z[-1]], -1), True), (np.stack([gx[:, 0], gy[:, 0], z[:, 0]], -1), True), (np.stack([gx[:, -1], gy[:, -1], z[:, -1]], -1), False)):
            w = np.stack([E, E - (0, 0, .6)], 1); me.grid("Walk", w, np.broadcast_to((.36, .35, .33), w.shape), flip=f)
    c1, c2, c3, c4 = (-419.4, -309.4), (-290.6, -174.4), (-155.6, -23.4), (-4.6, 32.6); rA, rB, rN, rS = (12.6, 147.6), (166.4, 302.4), (327.6, 449.6), (-134.6, -12.6); wW = (-554.6, -444.6)
    for (x0, x1), l, r in ((c1, 0, 4), (c2, 4, 4), (c3, 4, 4), (c4, 4, 2.2)):
        for (y0, y1), a, b in ((rA, 0, 4), (rB, 4, 0), (rN, 0, 4), (rS, 4, 0)):
            slab(x0, y0, x1, y1, (l if (y0, y1) not in ((rN, rS)) or l else 4, a, r, b))
    for (y0, y1) in (rA, rB, rN, rS):
        slab(*np.array((wW[0], y0, wW[1], y1)), (4, 4, 0 if y0 > 0 and y1 < 310 else 4, 4))
    slab(114.2, 185.4, 249.4, 326.4, (0, 0, 0, 0)); slab(100., 36.6, 249.4, 170.6, (8, 0, 0, 0)); slab(114.2, 351.6, 249.4, 470, (0, 0, 4, 4)); slab(100, -110, 249.4, 11.4, (8, 4, 4, 0)); slab(274.6, 33.4, 420, 326, (0, 4, 4, 4)); slab(274.6, -110, 420, 14.6, (4, 4, 4, 4)); slab(271.4, 351.6, 420, 470, (4, 4, 4, 4))
    CIR = (DIV, 157.); a = np.linspace(0, 2 * np.pi, 41); r_ = np.array((.2, 7., 14.6, 14.62)); gx, gy = CIR[0] + r_[None] * np.cos(a)[:, None], CIR[1] + r_[None] * np.sin(a)[:, None]; zc = z1(*CIR); zz = Z(gx, gy) * 0 + zc + .16; zz[:, 3] -= .7; me.grid("Walk", np.stack([gx, gy, zz], -1), np.broadcast_to((.33, .315, .285), gx.shape + (3,)), flip=False); put("founder", *CIR, zc + .16, 0)
    # ---- river walls, steps in the ground, the lower street
    yy = np.r_[np.arange(-1100, -40, 60), np.arange(-40, 380, 4.), np.arange(380, 881, 40)]
    for x, s in ((RW0, 1), (RW1, -1)):
        d, i = kd.query(np.c_[np.full(len(yy), x), yy]); low = (s < 0) & (yy > 180) & (yy < 322); t = np.where(d < 14.2, tr.z[i] - 1.0, presque_ground(np.full(len(yy), x + (6 if s < 0 else -6)), yy) + .18); t = np.where(low, tr.z[i] + .15, t)
        w = np.stack([np.c_[np.full(len(yy), x), yy, np.full(len(yy), -9.)], np.c_[np.full(len(yy), x), yy, t], np.c_[np.full(len(yy), x - s * .9), yy, t], np.c_[np.full(len(yy), x - s * 3.4), yy, t]], 1); me.grid("Stone", w, np.broadcast_to(STO, w.shape), flip=s > 0)
        for a_, b_ in zip(range(len(yy) - 1), range(1, len(yy))):
            if yy[a_] > -120 and yy[b_] < 420 and d[a_] > 15 and d[b_] > 15 or low[a_] and low[b_]:
                p, q = (x - s * .35, yy[a_], t[a_]), (x - s * .35, yy[b_], t[b_]); bar((p[0], p[1], p[2] + .55), (q[0], q[1], q[2] + .55), .025, P.IRON); bar((p[0], p[1], p[2] + 1.05), (q[0], q[1], q[2] + 1.05), .035, P.IRON); bar(p, (p[0], p[1], p[2] + 1.05), .03, P.IRON)
    yy = np.arange(184, 327, 4.); lo_ = np.array([tr.z[near(QUAY, y)] for y in yy]); w = np.stack([np.c_[np.full(len(yy), 113.9), yy, lo_ - .6], np.c_[np.full(len(yy), 113.9), yy, np.maximum(lo_, 0) + 1.0], np.c_[np.full(len(yy), 114.4), yy, np.maximum(lo_, 0) + 1.0], np.c_[np.full(len(yy), 114.4), yy, np.full(len(yy), -.2)]], 1); me.grid("Stone", w, np.broadcast_to(STO, w.shape), flip=True)
    # ---- two bascule bridges, neither of which is straight. A steel deck one can see the river through
    BR = []
    for a, b in C.runs(river):
        idx = [(a - 1 + j) % n for j in range((b - a) % n + 3)]; m = len(idx); u = np.linspace(-1, 1, m); BR.append([int(a), int(b)]); rows = []
        for i in idx:
            rows.append([[*q, tr.z[i] - .30] for q in tr.at(i, np.array([tr.b[i, 0] + 3.1, -tr.b[i, 1] - 3.1]))])
        me.grid("Steel", np.array(rows, float), np.full((m, 2, 3), .045), flip=True)
        for side, sg in ((0, 1), (1, -1)):
            for o, up_, dn in ((.78, 1, 1), (3.0, 0, .55)):
                Q = [off(i, sg * (tr.b[i, side] + o)) for i in idx]; z = tr.z[idx]
                if up_:
                    top_ = z + 1.15 + 1.75 * np.abs(u) ** 1.3; bot = z - 1.0 - 2.9 * np.abs(u) ** 2.2
                    for k in range(m - 1):
                        bar((*Q[k], top_[k]), (*Q[k + 1], top_[k + 1]), .17, RED, r2=.13); bar((*Q[k], z[k] - .15), (*Q[k + 1], z[k + 1] - .15), .16, RED, r2=.22); bar((*Q[k], bot[k]), (*Q[k + 1], bot[k + 1]), .20, RED, r2=.14)
                    for k in range(0, m, 2):
                        bar((*Q[k], bot[k]), (*Q[k], top_[k]), .11, RED); j = min(k + 2, m - 1)
                        if j > k:
                            mid = u[k] + u[j] < 0; bar((*Q[k if mid else j], top_[k if mid else j]), (*Q[j if mid else k], z[j if mid else k] - .1), .07, RED); bar((*Q[k if mid else j], z[k if mid else j] - .3), (*Q[j if mid else k], bot[j if mid else k]), .08, RED)
                else:
                    for k in range(m - 1):
                        for h in (.18, .62, 1.12):
                            bar((*Q[k], z[k] + .1 + h), (*Q[k + 1], z[k + 1] + .1 + h), .035 if h > 1 else .022, RED)
                        bar((*Q[k], z[k] - .1), (*Q[k], z[k] + 1.24), .04, RED); bar((*Q[k], z[k] - .12), (*Q[k + 1], z[k + 1] - .12), .10, RED, r2=.2)
        for k in range(1, m - 1, 2):  # floor beams
            i = idx[k]; bar((*off(i, tr.b[i, 0] + 3), tr.z[i] - .55), (*off(i, -tr.b[i, 1] - 3), tr.z[i] - .55), .12, np.array(RED) * .8, r2=.24)
        for x, s in ((RW0, -1), (RW1, 1)):  # the pits with the counterweights
            y = float(np.interp(x, *(lambda o: (X[idx][o], Y[idx][o]))(np.argsort(X[idx])))); i = near(x, y); bx("Stone", x - s * .6, y, -9, 5.4, 27, 9 + tr.z[i] - 1.0, STO); T = tr.t[i]
            for side, sg in ((0, 1), (1, -1)):
                if (s > 0) == (side == 0):
                    q = off(near(x + s * 3.2, y), sg * (tr.b[i, side] + 5.8)); put("tender", *q, tr.z[i] + .1, yaw(-T))
    for yb in (-250, 560):  # two more, further off, up because somebody is always waiting
        for x, s in ((RW0, 1), (RW1, -1)):
            bx("Stone", x - s * 2, yb, -9, 9, 20, 9.4, STO)
            for w_ in (-7, 7):
                bar((x, yb + w_, 1.2), (x + s * 16, yb + w_, 23), .5, RED, r2=.9); bar((x, yb + w_, 4.2), (x + s * 13, yb + w_, 23.5), .3, RED)
            bar((x + s * 1, yb, 1.4), (x + s * 16.5, yb, 23), 6.8, (.09, .085, .08), r2=.15)
    # ---- the elevated: along Market Street, round the corner at River Street, and away to the lake
    rc, xc = 26., -40.; seg = [np.array((x, MKT)) for x in np.r_[np.arange(-1000, -520, 30.), np.arange(-520, xc, 5.)]] + [np.array((xc + rc * math.sin(t), MKT + rc - rc * math.cos(t))) for t in np.linspace(0, math.pi / 2, 22)] + [np.array((xc + rc, y)) for y in np.r_[np.arange(MKT + rc + 5, 480, 5.), np.arange(480, 861, 30.)]]
    E = np.array(seg); es = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; et = np.gradient(E, es, axis=0); et /= np.linalg.norm(et, axis=1, keepdims=True); en = np.c_[-et[:, 1], et[:, 0]]; ez = presque_ground(E[:, 0], E[:, 1]); ez = np.convolve(np.pad(ez, 6, "edge"), np.ones(13) / 13, "valid")
    ef = lambda s: (np.array([np.interp(s, es, E[:, 0]), np.interp(s, es, E[:, 1])]), (lambda t: t / np.linalg.norm(t))(np.array([np.interp(s, es, et[:, 0]), np.interp(s, es, et[:, 1])])), float(np.interp(s, es, ez))); sx = lambda x: x + 1000.; send = sx(xc)

    def sweep(u0, u1, h0, h1, c, s0=0., s1=1e9, mat="Steel"):
        k = np.flatnonzero((es >= s0 - .01) & (es <= s1 + .01)); q = np.array([[(*(E[i] + en[i] * a), ez[i] + h) for a, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1), (u0, h0))] for i in k]); f = [q[:, j:j + 2] for j in range(4)]
        for g in f:
            me.grid(mat, g, np.broadcast_to(c, g.shape), flip=True)
    LG = P.LGRN; wd = np.array((.115, .085, .062))
    for u in (-3.15, -1.25, 1.25, 3.15):
        sweep(u - .035, u + .035, LH - .95, LH, LG); sweep(u - .18, u + .18, LH - .97, LH - .91, LG)
    for u in (-2.92, -1.48, 1.48, 2.92):
        sweep(u - .04, u + .04, LH + .20, LH + .34, (.30, .27, .25))
    for s in (-1, 1):
        sweep(*sorted((s * 3.46, s * 3.57)), LH + .20, LH + .33, (.42, .40, .38)); sweep(*sorted((s * 3.70, s * 4.55)), LH + .12, LH + .18, wd * 1.25)
        for h in (.55, 1.05):
            sweep(*sorted((s * 4.50, s * 4.54)), LH + .12 + h, LH + .16 + h, LG)
    dA, dB = sx(-520), es[-1] - 380; sweep(-3.8, 3.8, LH, LH + .18, wd * .6, 0, dA); sweep(-3.8, 3.8, LH, LH + .18, wd * .6, dB, 1e9); s = dA; k = 0
    while s < dB:  # sleepers, one by one: the light comes down between them
        p, t, z = ef(s); m = np.array((-t[1], t[0])); c = wd * (.75 + .5 * ((k * 7) % 5) / 5); w_ = 3.95 if k % 4 == 1 else 3.6; h = .12; V = [(*(p + m * a + t * b), z + LH + e) for e in (0, .19) for a, b in ((-w_, -h), (w_, -h), (w_, h), (-w_, h))]; me.add("Steel", V, [(0, 2, 3), (0, 1, 2), (4, 6, 5), (4, 7, 6), (0, 5, 1), (0, 4, 5), (2, 7, 3), (2, 6, 7)], c); s += .62; k += 1
        if k % 8 == 0:
            for sg in (-1, 1):
                bar((*(p + m * sg * 4.52), z + LH - .1), (*(p + m * sg * 4.52), z + LH + 1.2), .03, LG)
    ST = sx(-232); bents = []; COL = []; cand = np.r_[np.arange(20, sx(-460), 24), np.arange(sx(-457), send, 1.0), np.arange(send, es[-1], 1.0)]; last = -99; LB = []
    for s in cand:
        p, t, z = ef(s); m = np.array((-t[1], t[0])); ok = True
        for sg in (-1, 1):
            q = p + m * sg * LW / 2; d, i = kd.query(q); ok &= d > tr.b[i].max() + .92; ok &= not (RW0 - 1 < q[0] < RW1)
        if ok and s - last >= 14.6:
            bents.append(s); last = s; COL += [p + m * sg * LW / 2 for sg in (-1, 1)]; put("lbent", *p, z, math.atan2(-t[0], t[1]))
            if s > dA and s < dB:
                LB += [[*(p + m * sg * 5.4), z + 4.7] for sg in (-1, 1)]
    for a_, b_ in zip(bents, bents[1:]):
        if b_ - a_ > 24 and b_ > dA:  # a long way without a leg to stand on
            for sg in (-1, 1):
                sweep(*sorted((sg * 4.62, sg * 4.80)), LH - .95, LH + 1.35, LG, a_, b_); sweep(*sorted((sg * 4.52, sg * 4.90)), LH + 1.33, LH + 1.42, LG, a_, b_); sweep(*sorted((sg * 4.52, sg * 4.90)), LH - 1.0, LH - .92, LG, a_, b_)
    ck_ = C.cKDTree(np.array(COL)); clr = lambda q, r=.8: ck_.query(q)[0] > r
    p, t, z = ef(ST); put("lstop", *p, z, math.atan2(-t[0], t[1]))
    # ---- houses
    H = []; boxes = []; xy = lambda a, u, v: (math.cos(a) * u - math.sin(a) * v, math.sin(a) * u + math.cos(a) * v)

    def rect(x, y, a, w, d):
        q = np.array([np.add((x, y), xy(a, u, v)) for u in (-w / 2, w / 2) for v in (0, d)]); return (*q.min(0), *q.max(0))

    def free(r, pad=2.3, gap=.05):
        if any(r[0] < b[2] - gap and r[2] > b[0] + gap and r[1] < b[3] - gap and r[3] > b[1] + gap for b in boxes):
            return False
        if r[0] < RW1 + 1.5 and r[2] > RW0 - 1.5:
            return False
        u, v = np.meshgrid(np.linspace(r[0], r[2], 6), np.linspace(r[1], r[3], 6)); d, i = kd.query(np.c_[u.ravel(), v.ravel()]); return bool((d > tr.b[i].max(1) + pad).all())

    def house(name, x, y, v, tint=None, force=False, pad=2.3):
        s = SP[name]; a = yaw(v); r = rect(x, y, a, s["w"], s["d"])
        if not force and not free(r, pad):
            return False
        e = np.array(xy(a, 1, 0)); z = min(z1(x + e[0] * u + v[0] * 1.2, y + e[1] * u + v[1] * 1.2) for u in (-s["w"] / 2 + .4, 0, s["w"] / 2 - .4)) + .14; boxes.append((*r, name)); H.append(dict(n=name, x=x, y=y, z=z, a=a, r=r, H=s["H"])); put(name, x, y, z, a, 1, float(rng.integers(0, 12)) if tint is None else tint); return True
    ZN = dict(nine=dict(office0=3, office1=1.1, loft0=2.2, row1=2.2, row0=2, row2=1), div=dict(row1=3, row0=3, row2=2, flat0=3, loft0=.7), mkt=dict(row0=3, row1=3, row2=3, loft0=1.2, loft1=.8, flat0=.7), wharf=dict(loft1=3, loft0=1.6, back0=1.4), alley=dict(back0=5, loft1=1.2), brew=dict(row1=2.5, row0=2.5, row2=2.5, flat0=1.6, loft1=1), side=dict(flat0=3, row1=2.4, row0=2, back0=1, loft1=1), back=dict(flat0=3, loft1=2, loft0=2, back0=2))

    def fill(p0, p1, v, zone, limit=dict(office1=1)):
        """Houses shoulder to shoulder from p0 to p1. Tries a number of streets and keeps the one with the fewest gaps."""
        p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); t = (p1 - p0) / L; names = list(ZN[zone]); pad = dict(wharf=.9, alley=.75).get(zone, 2.3); wt = np.array([ZN[zone][k] for k in names], float); wt /= wt.sum(); best = (-1, []); wmin = min(SP[k]["w"] for k in names)
        for _ in range(14):
            s, out, cov, prev, used = 0., [], 0., None, {}
            while s + wmin <= L + .01:
                done = False
                for k in rng.choice(len(names), len(names), replace=False, p=wt):
                    nm = names[k]; w = SP[nm]["w"]
                    if s + w > L + .01 or nm == prev and rng.random() < .8 or used.get(nm, 0) >= limit.get(nm, 99):
                        continue
                    q = p0 + t * (s + w / 2)
                    if free(rect(*q, yaw(v), w, SP[nm]["d"]), pad):
                        out.append((nm, *q)); used[nm] = used.get(nm, 0) + 1; s += w + (0 if rng.random() < .86 else 1.4); cov += w; prev = nm; done = True; break
                s += 0 if done else 1.0
            if cov > best[0]:
                best = (cov, out)
        for nm, x, y in best[1]:
            house(nm, x, y, v, pad=pad)
    N_, S_, E_, W_ = (0, 1), (0, -1), (1, 0), (-1, 0)
    house("cinema", -232, 12.6, S_, force=True); house("garage", -338, 12.6, S_, force=True); house("hotel", 32.4 - 1.4, -27, E_, 3., force=True); house("bank", -389, 183, W_, force=True); house("office0", -389, 131.5, W_, force=True); house("brew", 274.6, 98, W_, 6., force=True); house("diner", 190, 11.4, N_, force=True); house("office1", -31.4, -12.6, N_, force=True); house("office1", -298.5 + 16, 12.6, S_, force=True); house("diner", -106, 327.6 + 2, S_, force=True)
    lots = [(-133, -30, -96, -12.6), (174, -12, 206, 11.4), (-118, 327.6, -94, 352), (276, 122, 316, 150)]; keep = len(boxes); boxes += [(*l, "lot") for l in lots]; put("stack0", 292, 136, z1(292, 136), 0, 1, 6.)
    for a_, b_, v, zn in (((c1[0], 12.6), (c1[1], 12.6), S_, "nine"), ((c2[0], 12.6), (c2[1], 12.6), S_, "nine"), ((c3[0], 12.6), (c3[1], 12.6), S_, "nine"), ((c1[0], -12.6), (c1[1], -12.6), N_, "nine"), ((c2[0], -12.6), (c2[1], -12.6), N_, "nine"), ((c3[0], -12.6), (c3[1], -12.6), N_, "nine"),
                          ((-419.4, 14), (-419.4, 112), W_, "div"), ((-419.4, 203), (-419.4, 301), W_, "div"), ((-444.6, 12.6), (-444.6, 120), E_, "div"), ((-444.6, 194), (-444.6, 302.4), E_, "div"), ((-444.6, -120), (-444.6, -12.6), E_, "div"), ((-444.6, 327.6), (-444.6, 449), E_, "div"), ((-419.4, 327.6), (-419.4, 449), W_, "div"), ((-419.4, -120), (-419.4, -12.6), W_, "div"), ((-455, 167), (-455, 193), E_, "div"), ((-455, 121), (-455, 147), E_, "div"),
                          ((c1[0], 302.4), (c1[1], 302.4), N_, "mkt"), ((c2[0], 302.4), (c2[1], 302.4), N_, "mkt"), ((c3[0], 302.4), (c3[1], 302.4), N_, "mkt"), ((c1[0], 327.6), (c1[1], 327.6), S_, "mkt"), ((c2[0], 327.6), (c2[1], 327.6), S_, "mkt"), ((c3[0], 327.6), (-27.5, 327.6), S_, "mkt"), ((-4.6, 302.4), (18, 302.4), N_, "mkt"), ((-1, 327.6), (14, 327.6), S_, "mkt"),
                          ((114.0, 189), (114.0, 322), W_, "wharf"), ((117, 185.4), (249.4, 185.4), S_, "alley"), ((104, 170.6), (249.4, 170.6), N_, "alley"), ((249.4, 38), (249.4, 170), E_, "brew"), ((274.6, 152), (274.6, 326), W_, "brew"), ((274.6, 34), (274.6, 80), W_, "brew"), ((249.4, 190), (249.4, 320), E_, "side"),
                          ((118, 36.6), (249.4, 36.6), S_, "nine"), ((116, 11.4), (249.4, 11.4), N_, "brew"), ((274.6, -100), (274.6, 14), W_, "brew"), ((249.4, -100), (249.4, 11.4), E_, "brew"), ((114.2, 326.4), (249.4, 326.4), N_, "side"), ((114.2, 351.6), (249.4, 351.6), S_, "side"), ((274.6, 33.4), (420, 33.4), S_, "side"), ((274.6, 14.6), (420, 14.6), N_, "side"), ((100, 40), (100, 168), W_, "side"), ((101, -100), (101, 8), W_, "side"),
                          ((26, 24), (26, 146), E_, "back"), ((26, 168), (26, 292), E_, "back"), ((26, -130), (26, -40), E_, "back"), ((26, 345), (26, 448), E_, "back")):
        fill(a_, b_, v, zn)
    for cx, l, r in ((-300, -309.4, -290.6), (-165, -174.4, -155.6), (-14, -23.4, -4.6)):
        for (y0, y1) in (rA, rB, rS, rN):
            wide = 3.6 if cx == -14 and y0 > 320 else 0; fill((l - wide, y0), (l - wide, y1), E_, "side"); fill((r + wide, y0), (r + wide, y1), W_, "side")
    for (x0, x1) in (wW, c1, c2, c3, c4):
        fill((x0, 147.6), (x1, 147.6), N_, "side"); fill((x0, 166.4), (x1, 166.4), S_, "side"); fill((x0, 449.6), (x1, 449.6), N_, "back"); fill((x0, -134.6), (x1, -134.6), S_, "back")
    for y, v in ((12.6, S_), (-12.6, N_), (302.4, N_), (327.6, S_)):
        fill((wW[0], y), (wW[1], y), v, "div")
    # ---- everything behind: boxes with windows. [x, y, z, w, d, h, style]
    B = []

    def bld(x, y, w, d, h, st, chk=True, z0=None):
        r = (x - w / 2, y - d / 2, x + w / 2, y + d / 2)
        if chk and not free(r, 9, -1.0):
            return False
        z = float(presque_ground(x, y)) - 2 if z0 is None else z0; B.append([round(float(v), 1) for v in (x, y, z, w, d, h + (2 if z0 is None else 0))] + [int(st)]); boxes.append((*r, "bld")) if chk else None; return True

    def tower(x, y, w, d, h, st, tiers=2):
        if not bld(x, y, w, d, h * (.62 if tiers else 1), st):
            return False
        z = B[-1][2] + B[-1][5]
        for k in range(tiers):
            w, d = w * .74, d * .74; hh = h * (.26 if k == 0 else .14); bld(x, y, w, d, hh, st, False, round(z, 1)); z += hh
        return True
    tower(-84, -82, 34, 34, 148, 1, 3); tower(-226, -92, 30, 32, 104, 2, 2); tower(-352, -96, 36, 30, 72, 3, 0); tower(-40, -112, 28, 28, 88, 1, 2); tower(-128, -118, 26, 24, 66, 0, 1)
    core = lambda x, y: math.exp(-((x + 150) ** 2 + (y + 190) ** 2) / 300 ** 2)
    for (x0, x1) in ((-1240, -1115), (-1105, -980), (-970, -844), (-826, -709), (-689, -574), wW, c1, c2, c3, c4, (100, 249), (275, 420), (436, 560), (578, 700), (720, 850), (870, 1010)):
        for (y0, y1) in ((-890, -750), (-735, -600), (-585, -450), (-435, -302), (-283, -153), rS, rA, rB, rN, (468, 600), (620, 750), (766, 872)):
            for _ in range(90 if -560 < x0 < 430 and -300 < y0 < 480 else 26):
                w, d = rng.uniform(13, 34, 2); x, y = rng.uniform(x0 + w / 2, max(x0 + w / 2 + .1, x1 - w / 2)), rng.uniform(y0 + d / 2, max(y0 + d / 2 + .1, y1 - d / 2)); c = core(x, y); e, _ = kd.query((x, y)); lim = 11 + 26 * sm(20, 90, e) if e < 90 else 60
                h = rng.uniform(9, 24) + (rng.random() ** 2.2) * 130 * c; h = h if c > .35 and y < -30 else min(h, lim); st = 0 if h < 26 and rng.random() < .75 else int(rng.integers(0, 5))
                (tower(x, y, w, d, h, st) if h > 55 and st in (1, 2) else bld(x, y, w, d, h, st if h > 26 else (0 if st in (3,) else st)))
    # ---- what hangs on the houses: shop boards, blades of light, old paint, hoardings. [x, y, z, yaw, w, h, which, kind]
    signs = []; sign = lambda x, y, z, a, w, h, k, kind: signs.append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(w), 2), round(float(h), 2), int(k), int(kind)]); loc = lambda h, u, v: np.add((h["x"], h["y"]), xy(h["a"], u, v)); cnt = [0] * 5; tall = lambda x, y: max([h["z"] + h["H"] for h in H if h["r"][0] < x < h["r"][2] and h["r"][1] < y < h["r"][3]] or [-9])
    for h in H:
        s = SP[h["n"]]; q = loc(h, 0, 0); e, ei = kd.query(q); see = e < 150
        if s["fascia"] and see:
            x, z, w, hh, o = s["fascia"]; k = dict(cinema=20, hotel=21, bank=22, garage=23, diner=24, brew=25).get(h["n"]); cnt[0] += 1; sign(*loc(h, x, -o - .02), h["z"] + z, h["a"], w, hh, cnt[0] * 7 % 20 if k is None else k, 0)
        if s["blade"] and e < 60 and (rng.random() < .62 or h["n"] in ("cinema", "garage", "hotel")):
            x, z, hh = s["blade"]; w = min(1.7, max(.95, hh / 4.6)); k = dict(cinema=12, garage=13, hotel=14).get(h["n"]); cnt[1] += 1; q = loc(h, x, -.45 - w / 2); sign(*q, h["z"] + z + hh / 2, h["a"] + math.pi / 2, w, hh, cnt[1] * 5 % 12 if k is None else k, 1)
        if h["n"] in ("row0", "row2", "cinema", "back0") and e < 130:
            for sg in (-1, 1):
                o = loc(h, sg * (s["w"] / 2 + 1.2), s["d"] * .42); base = max(tall(*o) - h["z"], .8); room = h["H"] - .7 - base
                if room > 4.2:
                    hh = min(room - .3, 9.5); w = min(s["d"] - 2.5, hh * 1.5); hh = w / 1.5; cnt[2] += 1; v = np.array(xy(h["a"], sg, 0)); sign(*loc(h, sg * (s["w"] / 2 + .03), 1.2 + w / 2), h["z"] + h["H"] - .6 - hh / 2, yaw(v), w, hh, cnt[2] % 8, 2)
        if s["roof"]:
            zr = h["z"] + h["H"]; u = rng.random()
            if h["n"] in ("row2", "row0", "loft1") and e < 26 and u < .34 and h["H"] < 24 and s["w"] > 7:
                T = tr.t[ei]; o = h["y"] - tr.p[ei][1], 0; f = -T * .86 - np.array(((q - tr.p[ei]) / max(e, 1))) * .5; a = yaw(f); c = loc(h, 0, s["d"] * .5); put("board", *c, zr, a, .82); cnt[3] += 1; g = np.add(c, xy(a, 0, .085 * .82)); sign(*g, zr + 4.1 * .82, a, 10.9 * .82, 4.76 * .82, cnt[3] % 8, 3)
            elif h["n"] in ("loft0", "loft1", "office0", "back0") and u < .75:
                put("wtank", *loc(h, rng.uniform(-.2, .2) * s["w"], s["d"] * rng.uniform(.45, .7)), zr, rng.uniform(0, 1.5), rng.uniform(.8, 1.1))
            else:
                put("pent", *loc(h, rng.uniform(-.15, .15) * s["w"], s["d"] * rng.uniform(.5, .7)), zr, h["a"], .78 if s["w"] < 9 else 1, 1.)
    h = next(q for q in H if q["n"] == "hotel"); sign(*loc(h, 0, 2.82), h["z"] + h["H"] + 2.95, h["a"], 13.2, 4.6, 0, 4); h = next(q for q in H if q["n"] == "brew"); sign(*loc(h, -12.74, -.36), h["z"] + 13.4, h["a"], 4.4, 14.6, 1, 4); sign(294.05 - 4.1, 136, z1(292, 136) + 30, yaw(W_), 1.9, 19, 2, 4)
    # ---- lamps
    lights = []; add = lambda x, y, z, k=0: lights.append([round(float(x), 1), round(float(y), 1), round(float(z), 1), k]); under = (np.abs(Y - MKT) < 4) & (X < -18)
    for j, i in enumerate(range(3, n, 11)):
        side = j % 2; sg = 1 if side == 0 else -1
        if under[i] or alley[i]:
            continue
        o = tr.b[i, side] + (1.55 if river[i] else 1.15); q = off(i, sg * o); put("lampost", *q, tr.z[i] + .15, yaw(-sg * tr.nl[i])); add(*off(i, sg * (o - 2.1)), tr.z[i] + 7.0)
    for q in LB:
        add(*q, 1)
    for i in range(al0 + 3, al1 - 2, 8):
        side = (i // 8) % 2; sg = 1 if side == 0 else -1; q = off(i, sg * (tr.b[i, side] + .9)); add(*q, tr.z[i] + 4.2, 1); bx("Emit", *off(i, sg * (tr.b[i, side] + 1.2)), tr.z[i] + 4.3, .3, .3, .2, (1, .70, .36))
    side_streets = [(0, x, y0, y1) for x in (-300, -165, -14) for y0, y1 in ((-280, -14), (14, 147), (167, 301), (329, 600))] + [(1, y, x0, x1) for y in (157,) for x0, x1 in ((-398, -309), (-291, -174), (-156, -23), (-5, 32))] + [(1, y, x0, x1) for y in (0, 315) for x0, x1 in ((-1000, -447),)] + [(1, 157, -1000, -452), (0, DIV, 329, 860), (0, DIV, -700, -14), (0, BREW, -520, 8), (0, BREW, 194, 440), (1, OFF, 278, 700), (1, 339, 130, 600)]
    for ax, c, a_, b_ in side_streets:
        for k, s in enumerate(np.arange(a_ + 8, b_ - 4, 31)):
            sg = 1 if k % 2 else -1; q = np.array((c + sg * 6.4, s) if ax == 0 else (s, c + sg * 6.4)); e, _ = kd.query(q)
            if e < 14 or e > 330 or ax == 1 and c == MKT:
                continue
            v = np.array((-sg, 0) if ax == 0 else (0, -sg)); put("lampost", *q, z1(*q) + .15, yaw(v)); add(*(q + v * 2.1), z1(*q) + 7.0)
        for sg in (-1, 1):  # cars, where cars are allowed today
            s = a_ + rng.uniform(1, 6)
            while s < b_ - 6:
                q = np.array((c + sg * 4.15, s + 2.7) if ax == 0 else (s + 2.7, c + sg * 4.15)); e, i = kd.query(q); inel = ax == 1 and c == MKT or ax == 0 and c == -14 and s > 330
                if e > tr.b[i].max() + 5.5 and e < 210 and not inel:
                    u = rng.random()
                    if u < .80:
                        k = int(rng.choice(5, p=(.36, .20, .20, .16, .08))); put(f"auto{k}", *q, z1(*q), (math.pi / 2 if ax == 0 else 0) + (0 if (sg > 0) == (ax == 0) else math.pi) + rng.normal(0, .015), 1, float(rng.integers(0, 14)))
                    elif u < .88 and e < 70:
                        for g in (-1.2, 1.1):
                            w_ = q + np.array((0, g) if ax == 0 else (g, 0)); put("chair", *w_, z1(*w_), rng.uniform(0, 6.28))
                s += rng.uniform(6.0, 7.2)
    put("citybus", -300 + 1.9, 30, z1(-300, 30), -math.pi / 2); put("citybus", -165 - 1.9, 286, z1(-165, 286), math.pi / 2); put("citybus", BREW - 1.8, -9, z1(BREW, -9), math.pi / 2); [put("auto4", x, 157 - 1.9, z1(x, 157), 0) for x in (32 - 14, 32 - 21)]
    # ---- street furniture, steam
    steam = []; every = lambda step, lo, hi: [int(i) % n for i in np.arange(lo, hi, step / ds)]
    for j, i in enumerate(range(0, n, 3)):
        for side, sg in ((0, 1), (1, -1)):
            if river[i] or alley[i] or F[i, side] - tr.b[i, side] < 2.4:
                continue
            q = off(i, sg * (tr.b[i, side] + rng.uniform(1.0, 1.5))); u = rng.random(); a = yaw(-sg * tr.nl[i]); z = tr.z[i] + .15
            if not clr(q, 1.0):
                continue
            if u < .30:
                put("meter", *q, z, a)
            elif u < .37:
                put("hydrant", *q, z, a)
            elif u < .43:
                put("bin", *q, z, a)
            elif u < .47:
                put("mailbox", *off(i, sg * (F[i, side] - 1.6)), z, a)
            elif u < .52:
                put("news", *off(i, sg * (F[i, side] - 1.4)), z, a)
    for i in range(al0 + 2, al1 - 2, 3):
        for side, sg in ((0, 1), (1, -1)):
            if rng.random() < .5:
                q = off(i, sg * (tr.b[i, side] + 1.15)); a = yaw(-sg * tr.nl[i]); put(rng.choice(["skip", "crates", "kegs", "bin", "bin"]), *q, tr.z[i] + .12, a, .8)
    for i in every(17, near(-419, 30), near(DIV, 110)) + every(17, near(DIV, 205), near(DIV, 296)) + every(19, near(BREW, 155), near(BREW, 50)):
        for side, sg in ((0, 1), (1, -1)):
            if F[i, side] > 12:
                q = off(i, sg * 11.0); put(f"tree{rng.integers(2)}", *q, tr.z[i] + .13, rng.uniform(0, 6.28), rng.uniform(.85, 1.1))
    for q in [(DIV + 12.2 * math.cos(t), 157 + 12.2 * math.sin(t)) for t in np.arange(8) * math.pi / 4 + .39] + [(-402, 157 + d) for d in (-34, -26, 26, 34)]:
        e, i = kd.query(q); put("tree1", *q, z1(*q) + .1, rng.uniform(0, 6), .8) if e > tr.b[i].max() + 1.5 else None
    for x, y, s in ((-300, 19, 1), (-165, -17, 1), (-14, 20, 1.1), (-300, 297, 1), (-165, 332, 1), (-14, 294, 1), (DIV, -16, 1), (BREW, 200, 1), (BREW + 2, 5, 1), (-410, 157, .9), (-165, 100, .8), (-300, -60, .9)):
        e, i = kd.query((x, y)); put("plume", x, y, z1(x, y), 0) if e > tr.b[i].max() + 1 else None; steam.append([x, y, round(z1(x, y) + 2.5, 1), s])
    for m, o, s in ((near(-250, 0), 2.6, .7), (near(-60, 0), -3.0, .7), (near(DIV, 80), 2.8, .6), (near(-120, MKT), -2.8, .8), (near(-350, MKT), 3., .7), (near(QUAY, 230), 3.0, .7), (near(170, 178), -3.6, .9), (near(225, 178), 3.6, .9), (near(BREW, 130), -3.2, .8), (near(200, OFF), 3., .7)):
        q = off(m, o); steam.append([round(float(q[0]), 1), round(float(q[1]), 1), round(float(tr.z[m]) + .1, 1), s])
    for x, y in ((-300, 0), (-165, 0), (-14, 0), (-300, MKT), (-165, MKT)):  # signals, all of them at flashing amber
        i = near(x, y); T, N = tr.t[i], tr.nl[i]
        for sg, side in ((1, 0), (-1, 1)):
            q = off((i - int(8 * sg / ds)) % n, sg * (tr.b[i, side] + .8)); put("signal", *q, tr.z[i] + .1, math.atan2(-sg * N[1], -sg * N[0])) if y == 0 else None
    # ---- people
    kin = np.zeros(n); kin[span(near(-10, 0), near(-240, 0))] = .95; kin[span(near(-360, 0), near(DIV, 60))] = .8; kin[span(near(DIV, 100), near(DIV, 215))] = .95; kin[span(near(DIV, 260), near(-280, MKT))] = .6; kin[river] = .8; kin[span(near(18, MKT), near(QUAY, 250))] = np.maximum(kin[span(near(18, MKT), near(QUAY, 250))], .55); kin[span(near(240, 178), near(BREW, 40))] = .7; kin[span(near(BREW, 40), near(120, OFF))] = .6; kin = np.maximum(kin, .22); kin[alley] = 0
    for i in range(n):
        for side, sg in ((0, 1), (1, -1)):
            for _ in range(3):
                if rng.random() < kin[i] * .58 and F[i, side] - tr.b[i, side] > 1.8:
                    q = off(i, sg * (tr.b[i, side] + (.95 if river[i] else .75) + abs(rng.normal(0, .8)) * (.7 if river[i] else 1))) + rng.uniform(-.9, .9) * tr.t[i]; put(f"person{rng.integers(6)}", *q, tr.z[i] + .16, yaw(-sg * tr.nl[i]) + rng.normal(0, .3), rng.uniform(1.62, 1.86)) if clr(q) else None
    for k in range(64):
        t = rng.uniform(1.9, 4.4); r = rng.uniform(9, 13.6); q = np.array(CIR) + (r * math.cos(t), r * math.sin(t)); put(f"person{rng.integers(6)}", *q, zc + .16, rng.uniform(0, 6.28), rng.uniform(1.62, 1.86))
    sq = (-114.5, -14.2); put("stand", *sq, z1(*sq) + .15, yaw(N_))
    for r in range(7):
        for c in np.arange(-10.6, 10.7, .62):
            if rng.random() < .86:
                put(f"person{rng.integers(6)}", sq[0] + c, sq[1] - .6 - r * .82, z1(*sq) + .15 + .80 + r * .42, yaw(N_), rng.uniform(1.6, 1.8))
    put("board", -114.5, -27, z1(-114, -27), yaw(N_), 1.); sign(-114.5, -26.92, z1(-114, -27) + 4.1, yaw(N_), 10.9, 4.76, 6, 3)
    p, t, z = ef(ST)
    for _ in range(46):
        sg = rng.choice((-1, 1)); q = p + t * rng.uniform(-21, 21) + np.array((-t[1], t[0])) * sg * rng.uniform(4.9, 6.6); put(f"person{rng.integers(6)}", *q, z + LH + 1.08, rng.uniform(0, 6.28), rng.uniform(1.62, 1.86))
    # ---- chevrons on the outside of the corners
    kk = C.psmooth(tr.k, 4)
    for a, b in C.runs(np.abs(kk) > 1 / 42):
        ln = (b - a) % n; sgk = np.sign(kk[(a + ln // 2) % n]); side = 1 if sgk > 0 else 0; sg = -1 if side == 1 else 1
        for j in range(a - 1, a + ln + 1, 2):
            i0, i1 = j % n, (j + 2) % n
            if river[i0] or river[i1]:
                continue
            p0, p1 = off(i0, sg * (tr.b[i0, side] + .22)), off(i1, sg * (tr.b[i1, side] + .22)); Q = [(*p0, tr.z[i0] + .98), (*p1, tr.z[i1] + .98), (*p1, tr.z[i1] + 1.86), (*p0, tr.z[i0] + 1.86)]; u = 0 if (sg > 0) else 1; me.add("Arrow", Q, [(0, 1, 2), (0, 2, 3)] if sg < 0 else [(2, 1, 0), (3, 2, 0)], (1, 1, 1), [(0, 0), (2, 0), (2, 1), (0, 1)]); bar((*p0, tr.z[i0] + .8), (*p0, tr.z[i0] + 1.9), .04, (.3, .3, .3))
    # ---- on the water, and at the far ends of the streets
    put("tug", 52, 262, WL + .5, 1.62); put("barge", 53.5, 226, WL + .4, 1.60); put("tug", 74, 88, WL + .5, -1.5); put("barge", 72, -70, WL + .4, 1.55); put("laker", -330, 1180, WL, .12); put("furnace", 205, -640, 0, .10); put("furnace", 640, -560, 0, -.35)
    i = S(1); put("gantry", *tr.p[i], tr.z[i], math.atan2(tr.t[i][1], tr.t[i][0]) + math.pi / 2)
    cross = [float(near(x + s * 8.4, y) * ds) for x in (-300, -165, -14) for y in (0, MKT) for s in (-1, 1)] + [float(near(DIV, 100) * ds), float(near(DIV, 214) * ds), float(near(120, OFF) * ds)]
    path = [[round(float(a), 2), round(float(b), 2), round(float(c) + LH, 2)] for (a, b), c in zip(E, ez)]
    hx, hy = np.arange(-820, 581, 10.), np.arange(-400, 701, 10.); gx, gy = np.meshgrid(hx, hy); hz = Z(gx, gy); hz = np.where((gx > RW0) & (gx < RW1), WL, hz)
    data = tr.json(name="Presque", env="town", inst=inst, sectors=[near(DIV, 290), near(QUAY + 20, 178)], signs=signs, buildings=B, lights=lights, steam=steam, el=path, stop=round(float(ST), 1), bridges=BR, alley=[int(al0), int(al1)], cross=[round(c, 1) for c in cross], under=[int(near(-412, MKT)), int(near(-30, MKT))], hgt=dict(x=-820, y=-400, d=10, n=len(hx), m=len(hy), z=[int(round(v * 10)) for v in hz.ravel()]), block={k: [round(float(v['H']), 1), v['w'], v['d']] for k, v in SP.items()},
                   corners=[dict(name=nm, at=near(*p)) for nm, p in (("Ninth & Division", (DIV + 6, 6)), ("The Founder", (DIV + 24, 157)), ("Market", (DIV + 6, MKT - 6)), ("River Street", (-14, MKT)), ("Upper Bridge", (60, 329)), ("The Ramp", (QUAY - 3, MKT + OFF - 6)), ("Lower Wharf", (QUAY + 5, 182)), ("The Alley", (190, 178)), ("Kestenbaum's", (BREW - 5, 173)), ("Ninth & Brewery", (BREW - 6, OFF + 5)), ("Lower Bridge", (62, 10)))])
    C.save("presque", tr, me, data, smooth=("Road", "Kerb"))
    print({k: len(v) for k, v in sorted(inst.items())}); print("houses", len(H), "boxes", len(B), "signs", cnt, len(signs), "lights", len(lights), "bents", len(bents), "steam", len(steam), "bridges", BR, "L", tr.L, "lap", round(tr.lap_time()[0], 1))
    from PIL import Image, ImageDraw
    k = 2.0; im = Image.new("RGB", (1960, 1300), (236, 234, 228)); d = ImageDraw.Draw(im); q = lambda x, y: ((x + 590) * k, 1300 - (y + 150) * k); d.rectangle([*q(RW0, 900), *q(RW1, -900)], fill=(150, 180, 200))
    for s in SL:
        d.rectangle([*q(s[0], s[3]), *q(s[2], s[1])], fill=(214, 210, 200))
    for b in B:
        d.rectangle([*q(b[0] - b[3] / 2, b[1] + b[4] / 2), *q(b[0] + b[3] / 2, b[1] - b[4] / 2)], fill=(176, 172, 168), outline=(120, 120, 120))
    cc = dict(row0=(170, 90, 70), row1=(150, 80, 60), row2=(190, 110, 80), flat0=(200, 190, 160), loft0=(130, 60, 50), loft1=(110, 50, 45), office0=(230, 220, 180), office1=(180, 175, 160), back0=(120, 90, 80))
    for h in H:
        r = h["r"]; d.rectangle([*q(r[0], r[3]), *q(r[2], r[1])], fill=cc.get(h["n"], (60, 110, 160)), outline=(40, 30, 30))
    for i in range(n):
        j = (i + 1) % n; d.line([q(*tr.p[i]), q(*tr.p[j])], fill=(60, 60, 64), width=int(tr.w[i] * 2 * k)); [d.line([q(*off(i, sg * tr.b[i, sd])), q(*off(j, sg * tr.b[j, sd]))], fill=(230, 60, 40)) for sd, sg in ((0, 1), (1, -1))]
    d.line([q(*p) for p in E], fill=(40, 120, 80), width=3); [d.ellipse([q(v[0], v[1])[0] - 2, q(v[0], v[1])[1] - 2, q(v[0], v[1])[0] + 2, q(v[0], v[1])[1] + 2], fill=(20, 20, 200)) for v in inst["person0"]]; im.save("/tmp/claude-0/s/460216704899/scratchpad/pq/city.png") if __import__("os").path.isdir("/tmp/claude-0/s/460216704899/scratchpad/pq") else None
    return tr


if __name__ == "__main__":
    build()
