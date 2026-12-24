"""Yorugawa Loop: harbour boulevard, market corners, river hairpin, tunnel, elevated expressway. Always night, always just rained."""
import math
import numpy as np
from tracks import common as C
from tracks.layouts import yorugawa


def yaw(v):
    return math.atan2(v[1], v[0]) + math.pi / 2


CONC, DARK = (.30, .30, .31), (.09, .09, .10)
CY, MG, AM, WH, RD = (.10, .75, 1.0), (1.0, .10, .55), (1.0, .50, .10), (.95, .97, 1.0), (1.0, .06, .05)


def build():
    tr = yorugawa(); me = C.Mesh(); rng = np.random.default_rng(12); n = tr.n
    S = lambda m: int(round(m / tr.ds)) % n
    s_of = np.arange(n) * tr.ds
    inst = {}
    put = lambda name, x, y, z, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])
    # find where the road leaves the ground: north of the market until it lands by the bay
    up0 = S(1690); up1 = int(np.argmin(np.hypot(tr.p[:, 0] + 440, tr.p[:, 1] + 84)))
    elev = np.zeros(n, bool); elev[up0:up1] = True
    gz = tr.z.copy(); k = np.arange(up0, up1); gz[k] = np.interp(k, [up0, up0 + (up1 - up0) * .3, up0 + (up1 - up0) * .8, up1], [tr.z[up0], 4, 3, tr.z[up1]])
    gz = np.minimum(gz, tr.z); h = tr.z - gz
    T3 = C.cKDTree(tr.p[::3]); g3 = gz[::3]

    def ground(x, y):
        q = np.c_[np.ravel(x), np.ravel(y)]; d, i = T3.query(q, 30); w = 1 / (d ** 4 + 4); z = (g3[i] * w).sum(1) / w.sum(1)
        return z
    # ---- ground plate and bay
    x0, x1, y0, y1, st = -900, 860, -372, 760, 16
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1, st), np.arange(y0, y1 + 1, st), indexing="ij")
    P = np.stack([gx, gy, (ground(gx, gy) - .32).reshape(gx.shape)], -1)
    me.grid("Ground", P, np.broadcast_to((.05, .05, .055), P.shape), np.stack([gx, gy], -1))
    q = np.array([[(x0, y0, -4), (x0, y0, 1.72)], [(x1, y0, -4), (x1, y0, 1.72)]], float); me.grid("Matte", q, np.full((2, 2, 3), .16), flip=False)
    W = np.array([[(-2600, -2600, -.6), (-2600, y0, -.6)], [(2600, -2600, -.6), (2600, y0, -.6)]], float); me.grid("Water", W, np.full((2, 2, 3), .02), flip=False)
    # ---- road
    C.road(tr, me); C.kerb_mesh(tr, me, (.78, .10, .08), (.85, .85, .83), width=.9)
    # concrete gutter from the edge of the asphalt to the foot of the wall, with a joint every ten metres
    for side, sg in ((0, 1), (1, -1)):
        u = np.array([0, .22, 1]); D = tr.w[:, None] - .01 + (tr.b[:, side] + .02 - tr.w)[:, None] * u; ix = np.r_[np.arange(n), 0]
        P = np.array([[[*q, z] for q, z in zip(tr.at(i, sg * D[i]), tr.height(i, sg * D[i]))] for i in ix]); c = np.zeros(P.shape); c[:, 0] = (.09, .09, .095); c[:, 1:] = (.19, .19, .195); c[::4] *= .72; me.grid("Matte", P, c, flip=sg < 0)
    tun0, tun1 = S(1385), S(1535)
    intun = lambda i: tun0 <= i % n <= tun1

    def section(i):
        s = i % n * tr.ds
        return AM if s < 480 else CY if s < 760 else MG if s < 1385 else WH if s < 1560 else MG if s < 1690 else CY if s < 3050 else AM
    wall = [(-.035, -.05), (-.03, .12), (.0, .26), (.02, 1.0), (.26, 1.0), (.30, -.4)]
    for side, sg in ((0, 1), (1, -1)):
        off = sg * tr.b[:, side]
        C.strip(tr, me, "Matte", wall, side=sg, offset=off, colour=lambda i, p: np.where((np.arange(len(p)) % 6 < 3)[:, None], CONC, CONC) * (1.0 if (i // 4) % 2 else .92))
        C.strip(tr, me, "Emit", [(.0, .80), (.0, .86)], side=sg, offset=off - sg * .012, colour=lambda i, p: np.tile(np.array(section(i)) * (1 if (i % 4) < 3 else .0), (len(p), 1)))
        # handrail on the expressway, kerbside pavement elsewhere
        a = up0
        C.strip(tr, me, "Matte", [(.10, 1.0), (.08, 1.42), (.16, 1.46), (.20, 1.42), (.20, 1.0)], (up0, up1), side=sg, offset=off, colour=(.42, .44, .47))
        C.strip(tr, me, "Matte", [(.30, .14), (5.4, .16), (5.5, -1.4)], (up1, up0), side=sg, offset=off, colour=lambda i, p: np.array([(.17, .17, .175), (.15, .15, .155), (.08, .08, .08)]))
    # deck underside, pillars, ramp skirts
    rows = []
    for i in range(up0, up1 + 1):
        r = []
        for d, dz in ((tr.b[i, 0] + .30, -.35), (tr.b[i, 0] + .1, -1.3), (3.2, -2.0), (-3.2, -2.0), (-tr.b[i, 1] - .1, -1.3), (-tr.b[i, 1] - .30, -.35)):
            r.append([*tr.at(i, np.array([d]))[0], tr.z[i] + dz])
        rows.append(r)
    me.grid("Matte", np.array(rows), np.full((len(rows), 6, 3), .20), flip=True)
    for i in range(up0 + 4, up1 - 4, 13):
        if h[i] > 3.2:
            put("pillar", *tr.p[i], tr.z[i] - 2.0 - 16.3 + .3, math.atan2(tr.nl[i][1], tr.nl[i][0]))
    for sg, side in ((1, 0), (-1, 1)):
        rr = [[[*tr.at(i, np.array([sg * (tr.b[i, side] + .3)]))[0], tr.z[i] - .2], [*tr.at(i, np.array([sg * (tr.b[i, side] + .3)]))[0], gz[i] - 1]] for i in range(up0, up1 + 1) if h[i] < 4.2]
        # two ramps, split where the deck leaves the ground
        idx = [i for i in range(up0, up1 + 1) if h[i] < 4.2]; cutp = next(k for k in range(1, len(idx)) if idx[k] - idx[k - 1] > 1)
        for part in (rr[:cutp], rr[cutp:]):
            me.grid("Matte", np.array(part, float), np.full((len(part), 2, 3), .22), flip=sg > 0)
    # ---- tunnel
    rows = []; idx = list(range(tun0, tun1 + 1))
    for i in idx:
        bl, br = tr.b[i]; H = 5.6; r = []
        for d, z in ((bl + .02, .9), (bl + .02, H - 1.1), (bl - 1.4, H), (-br + 1.4, H), (-br - .02, H - 1.1), (-br - .02, .9)):
            r.append([*tr.at(i, np.array([d]))[0], tr.z[i] + z])
        rows.append(r)
    col = np.tile(np.array([(.50, .48, .42), (.50, .48, .42), (.16, .16, .16), (.16, .16, .16), (.50, .48, .42), (.50, .48, .42)]), (len(rows), 1, 1))
    me.grid("Matte", np.array(rows), col, flip=False)
    for sg in (1, -1):
        for i in range(tun0, tun1, 2):
            a, b = tr.at(i, np.array([sg * 3.4, sg * 3.95])), tr.at(i + 1, np.array([sg * 3.4, sg * 3.95])); z0, z1 = tr.z[i] + 5.57, tr.z[i + 1] + 5.57
            me.add("Emit", [(*a[0], z0), (*b[0], z1), (*b[1], z1), (*a[1], z0)], [(0, 1, 2), (0, 2, 3)], AM if i % 12 else CY)
    for i, d in ((tun0, -1), (tun1, 1)):  # portals
        bl, br = tr.b[i]; T, N, p = tr.t[i], tr.nl[i], tr.p[i]; z = tr.z[i]
        o = np.array([(-br - 7, -.5), (-br - .02, -.5), (-br - .02, 4.5), (-br + 1.4, 5.6), (bl - 1.4, 5.6), (bl + .02, 4.5), (bl + .02, -.5), (bl + 7, -.5), (bl + 7, 8.6), (-br - 7, 8.6)])
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        tri = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in o]]))
        V = np.array([[*(p + N * a), z + b] for a, b in o]); me.add("Matte", V, tri, (.20, .20, .21)); me.add("Matte", V, tri[:, ::-1], (.20, .20, .21))
        q = [(*(p + N * a + T * d * .06), z + b) for a, b in ((-br - .5, 5.95), (bl + .5, 5.95), (bl + .5, 6.12), (-br - .5, 6.12))]
        me.add("Emit", q, [(0, 1, 2), (0, 2, 3)], CY)
    # ---- chevron boards outside corners
    kk = C.psmooth(tr.k, 5)
    for a, b in C.runs(np.abs(kk) > 1 / 75):
        ln = (b - a) % n; sgk = np.sign(kk[(a + ln // 2) % n]); side = 1 if sgk > 0 else 0; sg = -1 if side == 1 else 1
        for j in range(a - 3, a + ln, 2):
            i0, i1 = j % n, (j + 2) % n
            if intun(i0):
                continue
            p0, p1 = tr.at(i0, np.array([sg * (tr.b[i0, side] + .12)]))[0], tr.at(i1, np.array([sg * (tr.b[i1, side] + .12)]))[0]; z0, z1 = tr.z[i0], tr.z[i1]
            Q = [(*p0, z0 + 1.05), (*p1, z1 + 1.05), (*p1, z1 + 1.95), (*p0, z0 + 1.95)]
            me.add("Arrow", Q, [(0, 1, 2), (0, 2, 3)], MG if tr.z[i0] < 9 else CY, [(0, 0), (2, 0), (2, 1), (0, 1)])
    # ---- lamps
    lights = []
    for i in range(0, n, 11):
        if intun(i) or intun(i + 4):
            if i % 22 == 0 and intun(i):
                lights.append([*np.round(tr.p[i], 1).tolist(), round(tr.z[i] + 5.2, 1), 2])
            continue
        el = elev[i]; side = (i // 11) % 2; sg = 1 if side == 0 else -1
        d = tr.b[i, side] + (.45 if el else 1.0); q = tr.at(i, np.array([sg * d]))[0]
        put("lamp1" if el else "lamp0", *q, tr.z[i] + (1.0 if el else .1), yaw(-sg * tr.nl[i])); e = tr.at(i, np.array([sg * (d - 2.5)]))[0]
        lights.append([round(e[0], 1), round(e[1], 1), round(tr.z[i] + (10.2 if el else 8.5), 1), 1 if el else 0])
    # ---- buildings: [x, y, z, yaw, w, d, h, style]
    B = []; boxes = []
    centers = tr.p; kd = C.cKDTree(tr.p)

    def clear_track(x, y, a, w, d, pad):
        ca, sa = math.cos(a), math.sin(a); m = max(2, int(max(w, d) / 5))
        for u in np.linspace(-.5, .5, m + 1):
            for v in np.linspace(-.5, .5, m + 1):
                q = (x + ca * u * w - sa * v * d, y + sa * u * w + ca * v * d); dd, i = kd.query(q)
                if dd < tr.b[i].max() + pad:
                    return False
        return True

    def overlap(x, y, a, w, d):
        def pts(b):
            c, s = math.cos(b[2]), math.sin(b[2]); return [(b[0] + c * u * b[3] / 2 - s * v * b[4] / 2, b[1] + s * u * b[3] / 2 + c * v * b[4] / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        me_ = (x, y, a, w, d); r = math.hypot(w, d) / 2
        for o in boxes:
            if math.hypot(o[0] - x, o[1] - y) > r + math.hypot(o[3], o[4]) / 2:
                continue
            A, Bp = pts(me_), pts(o); sep = False
            for ang in (a, a + math.pi / 2, o[2], o[2] + math.pi / 2):
                ax = (math.cos(ang), math.sin(ang)); pa = [p[0] * ax[0] + p[1] * ax[1] for p in A]; pb = [p[0] * ax[0] + p[1] * ax[1] for p in Bp]
                if max(pa) < min(pb) + .1 or max(pb) < min(pa) + .1:
                    sep = True; break
            if not sep:
                return True
        return False
    signs, shops = [], []

    def add_building(x, y, z, a, w, d, hh, style):
        boxes.append((x, y, a, w, d)); B.append([round(x, 1), round(y, 1), round(z, 1), round(a, 3), round(w, 1), round(d, 1), round(hh, 1), style])

    def frontage(i0, i1, side, setback=5.6, hmin=9, hmax=30):
        sg = 1 if side == 0 else -1; s = i0 * tr.ds
        while s < i1 * tr.ds:
            w = rng.uniform(9, 17); d = rng.uniform(10, 15); i = int((s + w / 2) / tr.ds) % n
            hh = rng.uniform(hmin, hmax) * (1.5 if rng.random() < .18 else 1); off = tr.b[i, side] + setback + d / 2
            q = tr.at(i, np.array([sg * off]))[0]; a = yaw(-sg * tr.nl[i])
            if clear_track(*q, a, w, d, 4.2) and not overlap(*q, a, w - .4, d):
                add_building(*q, gz[i] - 1.2, a, w - .3, d, hh, int(rng.integers(0, 6)))
                fc = tr.at(i, np.array([sg * (off - d / 2 - .06)]))[0]; z = tr.z[i]
                shops.append([round(fc[0], 2), round(fc[1], 2), round(z + .15, 2), round(a, 3), round(w - .6, 1), int(rng.integers(0, 8))])
                for _ in range(rng.integers(1, 3)):  # blade signs stand out from the face, read along the street
                    if hh > 9:
                        sh = min(rng.uniform(4.5, 8.5), hh - 4.6); t = rng.uniform(-.42, .42) * w; bq = fc + tr.t[i] * t - sg * tr.nl[i] * .75
                        signs.append([round(bq[0], 2), round(bq[1], 2), round(z + 4.6 + sh / 2 + rng.uniform(0, max(0, min(5, hh - sh - 5))), 2), round(math.atan2(tr.t[i][1], tr.t[i][0]) + math.pi / 2, 3), 1.25, round(sh, 1), int(rng.integers(0, 16)), 0])
                if rng.random() < .55:
                    sw = min(w - 1.5, 9); bq = fc - sg * tr.nl[i] * .12
                    signs.append([round(bq[0], 2), round(bq[1], 2), round(z + 4.3 + .8, 2), round(a, 3), round(sw, 1), 1.5, int(rng.integers(0, 16)), 1])
                if rng.random() < .5:
                    bq = fc + tr.t[i] * rng.uniform(-.4, .4) * w - sg * tr.nl[i] * .5; put(f"vend{rng.integers(3)}", *bq, z + .15, a)
                if rng.random() < .35 and hh > 14:
                    put("tank", *q, gz[i] - 1.2 + hh, rng.uniform(0, 6)) 
            s += w
    frontage(S(20), S(420), 0, hmin=12, hmax=34)
    frontage(S(470), S(1385), 0); frontage(S(470), S(1385), 1)
    frontage(S(1540), S(1745), 0); frontage(S(1540), S(1745), 1)
    frontage(S(3160), n - 2, 0, hmin=10, hmax=30); frontage(S(3160), S(3560), 1)
    # towers over and beside the tunnel
    for i in range(tun0 + 5, tun1 - 4, 11):
        q = tr.p[i]; a = math.atan2(tr.t[i][1], tr.t[i][0]); add_building(*q, tr.z[i] + 6.0, a, 25, 34, rng.uniform(14, 40), int(rng.integers(0, 6)))
    # second rows and skyline
    cand = rng.uniform((-860, -300), (820, 720), (5200, 2))
    for x, y in cand:
        d, i = kd.query((x, y))
        if d < 26 or d > 420:
            continue
        w, dd = rng.uniform(16, 32, 2); a = rng.choice([0, math.pi / 2]) + rng.normal(0, .02)
        core = math.exp(-((x - 60) ** 2 + (y - 40) ** 2) / 260 ** 2); lo = 14 + 26 * min(1, d / 120); hh = rng.uniform(lo, lo * 1.8 + 95 * core * rng.random() + 25)
        near_express = elev[i] and d < 60
        if near_express:
            hh = rng.uniform(12, 34)
        if clear_track(x, y, a, w, dd, 5.5) and not overlap(x, y, a, w + 5, dd + 5):
            add_building(x, y, ground(x, y)[0] - 1.5, a, w, dd, hh, int(rng.integers(0, 6)))
            if near_express and hh > 17 and rng.random() < .8:  # rooftop billboards facing the expressway
                v = tr.p[i] - np.array([x, y]); v /= np.linalg.norm(v)
                signs.append([round(x + v[0] * 4, 1), round(y + v[1] * 4, 1), round(ground(x, y)[0] - 1.5 + hh + 4.0, 1), round(yaw(v), 3), 13.0, 6.0, int(rng.integers(0, 16)), 2])
        if len(B) > 620:
            break
    # ---- harbour: cranes, stacks, quay stands
    for x in (-690, -590, 560, 660):
        put("crane", x, -440, -.6, 0 if x < 0 else 0)
        me.add("Matte", [(x - 45, -372, 1.72), (x + 45, -372, 1.72), (x + 45, -470, 1.72), (x - 45, -470, 1.72)], [(2, 1, 0), (3, 2, 0)], (.14, .14, .145))
        for u in range(26):
            put(f"cont{rng.integers(4)}", x + rng.choice([-32, -19, 19, 32]), -385 - rng.integers(0, 9) * 3.0 - 40 * (rng.random() < .3), 1.72 + 2.6 * rng.integers(0, 3), 0)
    base = lambda a, b: tr.p[0] + tr.t[0] * a + tr.nl[0] * b
    for k in (-75, -30, 15, 60):
        q = base(k, -(tr.b[0, 1] + 2.2)); put("grandstand", *q, tr.z[0] - .2, yaw(tr.nl[0]))
        for r in range(10):
            for c in np.arange(-17, 17.2, .66):
                if rng.random() < .82:
                    loc = q - tr.nl[0] * (r * .85 + .55) + tr.t[0] * c; put(f"person{rng.integers(6)}", *loc, tr.z[0] - .2 + 1.6 + (r + 1) * .46 + .02, yaw(tr.nl[0]), rng.uniform(.9, 1.08))
    # pavement crowds
    for a, b in ((S(700), S(1330)), (S(1560), S(1680)), (S(3200), S(3560))):
        for i in range(a, b):
            for side, sg in ((0, 1), (1, -1)):
                if rng.random() < .42:
                    q = tr.at(i, np.array([sg * (tr.b[i, side] + rng.uniform(.8, 2.0))]))[0] + rng.uniform(-1, 1, 2); put(f"person{rng.integers(6)}", *q, tr.z[i] + .16, yaw(-sg * tr.nl[i]), rng.uniform(1.5, 1.75))
    for i in list(range(S(500), S(1300), 9)) + list(range(S(3180), S(3560), 8)):
        if rng.random() < .5:
            side = rng.integers(2); sg = 1 if side == 0 else -1; q = tr.at(i, np.array([sg * (tr.b[i, side] + 3.4)]))[0]; put(f"kei{rng.integers(3)}", *q, tr.z[i] + .16, math.atan2(tr.t[i][1], tr.t[i][0]))
    # expressway: bridge towers and overhead boards
    for m in (2330, 2560):
        i = S(m); put("pylon", *tr.p[i], tr.z[i], math.atan2(tr.nl[i][1], tr.nl[i][0]))
    boards = []
    for m, k_ in ((1990, 0), (2150, 1), (2450, 2), (2720, 0), (2950, 1), (3120, 2)):
        i = S(m); p, T, N = tr.p[i], tr.t[i], tr.nl[i]; z = tr.z[i]
        for sg, side in ((1, 0), (-1, 1)):
            q = p + N * sg * (tr.b[i, side] + .3); me.add("Matte", *beam((*q, z + .5), (*q, z + 8.2), .22), (.30, .32, .34))
        a, b = p + N * (tr.b[i, 0] + .3), p - N * (tr.b[i, 1] + .3); me.add("Matte", *beam((*a, z + 8.0), (*b, z + 8.0), .20), (.30, .32, .34)); me.add("Matte", *beam((*a, z + 7.0), (*b, z + 7.0), .14), (.30, .32, .34))
        q = p - T * .3; boards.append([round(q[0], 2), round(q[1], 2), round(z + 7.4, 2), round(yaw(-T), 3), 9.0, 2.6, k_, 3])
    signs += boards
    i = S(4); put("gantry_city", *tr.p[i], tr.z[i], math.atan2(tr.t[i][1], tr.t[i][0]) + math.pi / 2)
    data = tr.json(name="Yorugawa Loop", env="city", inst=inst, sectors=[S(1385), S(2650)], buildings=B, signs=signs, shops=shops, lights=lights, tunnel=[tun0, tun1],
                   corners=[dict(name=nm, at=S(m)) for nm, m in (("Customs House", 430), ("Fish Market", 790), ("Lantern Corner", 990), ("River Hairpin", 1210), ("On-Ramp", 1960), ("Bay Descent", 2980), ("Last Ferry", 3480))])
    C.save("yorugawa", tr, me, data, smooth=("Road", "Ground", "Kerb"))
    print({k: len(v) for k, v in inst.items()}, "buildings", len(B), "signs", len(signs), "lights", len(lights), "elev", up0 * tr.ds, up1 * tr.ds)
    print("lap estimate", tr.lap_time()[0])


def beam(a, b, r):
    a, b = np.array(a, float), np.array(b, float); t = b - a; t /= np.linalg.norm(t); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(t, u)
    V = [p + r * (su * u + sv * v) for p in (a, b) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    T = []
    for k in range(4):
        j = (k + 1) % 4; T += [(k, j, j + 4), (k, j + 4, k + 4)]
    return V, T


if __name__ == "__main__":
    build()
