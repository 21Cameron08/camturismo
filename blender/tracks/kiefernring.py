"""Kiefernring: Vossberg's old forest test track. Kerbs, climbs, spruce walls, a plunge into the dip."""
import math
import numpy as np
from tracks import common as C
from tracks.layouts import kiefernring


def yaw(v):  # props face -y; heading so that -y points along v
    return math.atan2(v[1], v[0]) + math.pi / 2


def build():
    tr = kiefernring(); me = C.Mesh(); rng = np.random.default_rng(5); n = tr.n
    # widen the paddock side at the start
    S = lambda m: int(round(m / tr.ds)) % n
    inst = {}
    put = lambda name, x, y, z, a=0., s=1., t=1.: inst.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(a), 3), round(float(s), 3), round(float(t), 3)])

    def hills(x, y, d):
        f = np.clip((d - 8) / 160, 0, 1); f = f * f * (3 - 2 * f)
        g = np.clip((d - 60) / 420, 0, 1)
        base = C.noise2(x, y, 3, 4, 170) * 13 * f + (C.noise2(x, y, 11, 3, 420) * .5 + .75) * 78 * g ** 1.35
        # keep the paddock flat
        pad = np.exp(-(np.maximum(np.abs(x + 80) - 190, 0) / 40) ** 2) * np.exp(-(np.maximum(np.abs(y + 240) - 62, 0) / 26) ** 2)
        return base * (1 - pad)
    V, F, d, i, l = C.terrain(tr, hills, (-1050, -760, 1060, 900), 30)
    # ground colours: mown verge, forest floor, gravel traps outside braking zones, worn dirt at the edge
    w = tr.w[i]; out = np.abs(l) - w; lim = np.where(l > 0, tr.b[i, 0], tr.b[i, 1])
    nz = C.noise2(V[:, 0], V[:, 1], 21, 3, 26); nz2 = C.noise2(V[:, 0], V[:, 1], 22, 2, 7)
    mown = np.array([.115, .175, .048]); wild = np.array([.085, .118, .040]); floor = np.array([.085, .068, .042]); dirt = np.array([.22, .175, .115]); grav = np.array([.46, .42, .35])
    col = np.where((d < lim + 2)[:, None], mown, wild) * (1 + .22 * nz[:, None] + .10 * nz2[:, None])
    t = np.clip((d - lim - 3) / 14, 0, 1)[:, None] * np.clip(.65 + nz[:, None], 0, 1); col = col * (1 - t) + floor * (1 + .3 * nz2[:, None]) * t
    t = np.clip(1 - np.abs(out) / 2.2, 0, 1)[:, None] * np.clip(.35 + nz2[:, None], 0, .8) * (d < lim)[:, None]; col = col * (1 - t) + dirt * t
    k6 = C.psmooth(np.abs(tr.k), 4); braking = np.clip((k6[i] - 1 / 85) * 200, 0, 1)
    outside = (np.sign(l) != np.sign(C.psmooth(tr.k, 6)[i])); g = braking * outside * np.clip((out - 3.5) / 1.5, 0, 1) * np.clip((lim - np.abs(l) - .6) / 1.0, 0, 1)
    g = (g > .35)[:, None]; col = np.where(g, grav * (1 + .10 * nz2[:, None]), col)
    far = np.clip((d - 330) / 260, 0, 1)[:, None]; col = col * (1 - far) + np.array([.040, .068, .042]) * far
    me.add("Terrain", V, F, col)
    C.road(tr, me); C.kerb_mesh(tr, me, (.66, .05, .045), (.84, .84, .82))
    # white edge lines are drawn in the road shader. Armco both sides, two beams
    beam = [(.0, .28), (-.07, .33), (-.02, .40), (-.07, .47), (.0, .52), (.0, .60), (-.07, .65), (-.02, .72), (-.07, .79), (.0, .84)]
    for side, sg in ((0, 1), (1, -1)):
        off = sg * tr.b[:, side]
        C.strip(tr, me, "Rail", beam, side=sg, offset=off, colour=(.36, .37, .38))
        for a in range(0, n, 2):
            q = tr.at(a, np.array([off[a] + sg * .10]))[0]; z = tr.height(a, np.array([off[a]]))[0]
            put("post", q[0], q[1], z - .1, math.atan2(tr.t[a][1], tr.t[a][0]))
    zat = C.sampler(V, F)
    # tyre walls and catch fence outside heavy corners
    heavy = C.psmooth(np.abs(tr.k), 6) > 1 / 75
    for a, b in C.runs(heavy):
        ln = (b - a) % n; sgk = np.sign(C.psmooth(tr.k, 6)[(a + ln // 2) % n]); side = 1 if sgk > 0 else 0; sg = -1 if side == 1 else 1
        a2, b2 = (a - 2) % n, (b + 14) % n
        for j in range(a2, a2 + (b2 - a2) % n):
            for f in (0, .33, .66):
                jj = j % n; jn = (j + 1) % n
                off = (tr.b[jj, side] * (1 - f) + tr.b[jn, side] * f) - .55
                q = tr.at(jj, np.array([sg * off]))[0] * (1 - f) + tr.at(jn, np.array([sg * off]))[0] * f
                put("tyres", q[0], q[1], tr.height(jj, np.array([sg * off]))[0], rng.uniform(0, 6))
        C.strip(tr, me, "Fence", [(.35, .8), (.35, 3.9)], (a2, b2), side=sg, offset=sg * tr.b[:, side])
        for j in range(a2, a2 + (b2 - a2) % n, 2):
            jj = j % n; q = tr.at(jj, np.array([sg * (tr.b[jj, side] + .35)]))[0]; put("fpost", q[0], q[1], tr.height(jj, np.array([sg * tr.b[jj, side]]))[0])
        # marshal post beside the corner
        jj = (a - 6) % n; q = tr.at(jj, np.array([sg * (tr.b[jj, side] + 3.2)]))[0]; put("marshal", q[0], q[1], zat(*q) or tr.z[jj], yaw(-sg * tr.nl[jj]))
    # advertising boards along the rails
    def boards(a, b, side, gap=3, start=0):
        sg = 1 if side == 0 else -1; k = start
        for j in range(a, a + (b - a) % n, gap):
            i0, i1 = j % n, (j + 2) % n
            p0 = tr.at(i0, np.array([sg * (tr.b[i0, side] + .25)]))[0]; p1 = tr.at(i1, np.array([sg * (tr.b[i1, side] + .25)]))[0]
            z0, z1 = tr.height(i0, np.array([sg * tr.b[i0, side]]))[0], tr.height(i1, np.array([sg * tr.b[i1, side]]))[0]
            P = [(*p0, z0 + .92), (*p1, z1 + .92), (*p1, z1 + 1.95), (*p0, z0 + 1.95)]
            r = k % 8; u0, u1 = (0, 1) if sg > 0 else (1, 0)
            if sg < 0:
                P = [P[1], P[0], P[3], P[2]]; 
            me.add("Ads", P, [(0, 1, 2), (0, 2, 3)], None, [(0, r / 8), (1, r / 8), (1, (r + 1) / 8), (0, (r + 1) / 8)]); 
            B = [P[1], P[0], P[3], P[2]]; me.add("Dark", np.array(B) + np.array([0, 0, 0]), [(0, 1, 2), (0, 2, 3)], (.05, .05, .055)); k += 1
    boards(S(3080), S(330), 0); boards(S(3080), S(300), 1, start=3); boards(S(395), S(520), 1, start=1); boards(S(1010), S(1215), 1, start=5); boards(S(1430), S(1600), 1); boards(S(1890), S(2060), 1, start=2); boards(S(2640), S(2900), 1, start=4)
    # ---- start complex
    s0 = 0; T, N = tr.t[0], tr.nl[0]; P0 = tr.p[0]
    at = lambda a, b: P0 + T * a + N * b
    q = at(-6, tr.b[0, 0] + 4.5); put("pitbuilding", *q, tr.z[0] - .1, yaw(-N))
    for k in (-70, -30, 10, 50):
        q = at(k, -(tr.b[0, 1] + 3.0)); put("grandstand", *q, tr.z[S(k)] - .4, yaw(N))
        for r in range(10):
            for c in np.arange(-17, 17.2, .62):
                if rng.random() < .80:
                    loc = q - N * (r * .85 + .55) + T * c; put(f"person{rng.integers(6)}", loc[0], loc[1], tr.z[S(k)] - .4 + 1.6 + (r + 1) * .46 + .02, yaw(N), rng.uniform(.9, 1.08))
    C.strip(tr, me, "Fence", [(.35, .8), (.35, 4.4)], (S(3310), S(80)), side=-1, offset=-tr.b[:, 1])
    g = S(4); q = tr.p[g]; put("gantry", *q, tr.z[g], math.atan2(tr.t[g][1], tr.t[g][0]) + math.pi / 2)
    # second stand at the hairpin and one at Karussell, banked campsite people elsewhere
    for m, side in ((1115, 1), (2800, 1), (1500, 1)):
        j = S(m); sg = 1 if side == 0 else -1; q = tr.at(j, np.array([sg * (tr.b[j, side] + 5)]))[0]; z = tr.height(j, np.array([sg * tr.b[j, side]]))[0]
        a = yaw(-sg * tr.nl[j]); put("grandstand", *q, z - .8, a)
        for r in range(10):
            for c in np.arange(-17, 17.2, .7):
                if rng.random() < .72:
                    loc = q + sg * tr.nl[j] * (r * .85 + .55) + tr.t[j] * c; put(f"person{rng.integers(6)}", loc[0], loc[1], z - .8 + 1.6 + (r + 1) * .46 + .02, a, rng.uniform(.9, 1.08))
    # keep-out zones for trees
    blocks = [(at(-6, tr.b[0, 0] + 11), 44)] + [(at(k, -(tr.b[0, 1] + 9)), 24) for k in (-70, -30, 10, 50)]
    for m in (1115, 2800, 1500):
        j = S(m); blocks.append((tr.at(j, np.array([-(tr.b[j, 1] + 9)]))[0], 23))
    # campsite in the infield
    camp = np.array([140., 30.]); blocks.append((camp, 46))
    for k in range(26):
        a, r = rng.uniform(0, 6.28), 42 * math.sqrt(rng.random()); x, y = camp + r * np.array([math.cos(a), math.sin(a)]); z = zat(x, y)
        put(["tent0", "tent1", "tent2", "camper0", "camper1"][rng.integers(5)], x, y, (z or 0) - .05, rng.uniform(0, 6.28), rng.uniform(.9, 1.1))
    for (x, y, a) in ((60, -120, .4), (-300, 210, 2.0), (300, 60, 1.0), (-20, 470, 3.0), (640, 250, 4.3)):
        z = zat(x, y); put("cabin", x, y, z, a); blocks.append((np.array([x, y]), 11))
    # infield paddock vehicles
    for k in range(16):
        x, y = at(-60 + k * 7.5, tr.b[0, 0] + 27 + rng.uniform(-1, 1)); put(["camper0", "camper1", "tent0", "tent2"][k % 4], x, y, zat(x, y), yaw(-N) + rng.uniform(-.1, .1))
    # ---- the forest
    pts = []
    grid = {}
    cell = 4.2

    def ok(x, y, r):
        ci, cj = int(x // cell), int(y // cell); R = int(r // cell) + 1
        for a in range(ci - R, ci + R + 1):
            for b in range(cj - R, cj + R + 1):
                for (u, v, q) in grid.get((a, b), ()):
                    if (u - x) ** 2 + (v - y) ** 2 < max(r, q) ** 2:
                        return False
        return True
    cand = rng.uniform((-760, -470), (800, 660), (110000, 2)); dc, ic, lc = tr.nearest(cand)
    first = np.argsort(np.where(dc - tr.b[ic].max(1) < 62, 0, 1), kind="stable")  # a dense wall of trees along the road, thinning behind it
    cand, dc, ic, lc = cand[first], dc[first], ic[first], lc[first]
    limc = np.where(lc > 0, tr.b[ic, 0], tr.b[ic, 1]); dens = C.noise2(cand[:, 0], cand[:, 1], 31, 3, 90)
    cnt = 0
    for (x, y), dd, lm, de in zip(cand, dc, limc, dens):
        clear = dd - lm
        if clear < 3.6 or clear > 300:
            continue
        if any((x - b[0][0]) ** 2 + (y - b[0][1]) ** 2 < b[1] ** 2 for b in blocks):
            continue
        r = 3.1 + max(0, clear - 34) * .036 + max(0, -de - .12) * 7
        if clear < 9 and rng.random() < .35:
            continue
        if not ok(x, y, r):
            continue
        z = zat(x, y)
        if z is None:
            continue
        grid.setdefault((int(x // cell), int(y // cell)), []).append((x, y, r)); cnt += 1
        edge = clear < 16
        if edge and rng.random() < .30:
            put(["birch0", "birch1"][int(rng.random() < .35)], x, y, z - .1, rng.uniform(0, 6.28), rng.uniform(.75, 1.25), rng.uniform(.8, 1.2))
        else:
            put(f"spruce{rng.integers(3)}", x, y, z - .2, rng.uniform(0, 6.28), rng.uniform(.62, 1.15) * (.8 if edge else 1), rng.uniform(.75, 1.25))
        if cnt > 8600:
            break
    # understory
    cand = rng.uniform((-640, -330), (660, 520), (30000, 2)); dc, ic, lc = tr.nearest(cand); limc = np.where(lc > 0, tr.b[ic, 0], tr.b[ic, 1]); m = 0
    for (x, y), dd, lm in zip(cand, dc, limc):
        if 1.2 < dd - lm < 16 and not any((x - b[0][0]) ** 2 + (y - b[0][1]) ** 2 < (b[1] * .9) ** 2 for b in blocks):
            z = zat(x, y); r = rng.random()
            put("bush" if r < .78 else f"rock{rng.integers(3)}", x, y, z - .1, rng.uniform(0, 6.28), rng.uniform(.6, 1.6), rng.uniform(.7, 1.3)); m += 1
            if m > 1500:
                break
    # start line furniture for the game
    data = tr.json(name="Kiefernring", env="forest", inst=inst, sectors=[S(1040), S(2200)],
                   corners=[dict(name=nm, at=S(m)) for nm, m in (("Kohler", 400), ("Kuppe", 790), ("Eulennest", 1130), ("Förster-S", 1560), ("Mühlenbogen", 1950), ("Senke", 2420), ("Karussell", 2780))])
    C.save("kiefernring", tr, me, data, smooth=("Terrain", "Road", "Rail", "Kerb"))
    print({k: len(v) for k, v in inst.items()})
    print("lap estimate", tr.lap_time()[0])


if __name__ == "__main__":
    build()
