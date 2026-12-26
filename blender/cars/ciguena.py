"""Valdeoro Ciguena: a Spanish supercar carried eighty centimetres off the road, on gilded wheels as tall as a kitchen table."""
from scipy.spatial import Voronoi
from kit.car import *
from kit.trim import end_path
from kit import parts as pt

WB = 3.00
FX, RX = WB / 2, -WB / 2
R, W, RIM = .570, .320, .492
AZ, AR = .935, .565          # the arches are struck from a point far above the axles
Y = .882
# the trim of the windscreen pillars as the driver sees it, a little inside the skin, a strip along each window. The game draws it in the driver's view only
PILLAR = [[[0.734, 0.665, 1.512], [0.652, 0.652, 1.563], [0.574, 0.635, 1.611], [0.5, 0.614, 1.656], [0.432, 0.589, 1.697], [0.367, 0.56, 1.735], [0.308, 0.527, 1.77], [0.253, 0.49, 1.802], [0.202, 0.449, 1.83]], [[0.696, 0.679, 1.517], [0.625, 0.667, 1.563], [0.556, 0.65, 1.606], [0.489, 0.631, 1.648], [0.426, 0.607, 1.687], [0.365, 0.581, 1.725], [0.306, 0.55, 1.759], [0.25, 0.517, 1.792], [0.197, 0.48, 1.823]], [[0.662, 0.691, 1.519], [0.599, 0.68, 1.56], [0.538, 0.665, 1.6], [0.478, 0.647, 1.639], [0.42, 0.626, 1.676], [0.362, 0.602, 1.712], [0.306, 0.574, 1.747], [0.25, 0.542, 1.78], [0.196, 0.508, 1.812]]]
META = dict(id="ciguena", fine=True, len=4.62, w=2.10, h=1.92, mid=.07, wb=WB,
            axles=[dict(x=FX, y=Y, r=R, w=W, kit="F", steer=True), dict(x=RX, y=Y, r=R, w=W, kit="R")],
            exhaust=[[-2.26, .285, 1.135], [-2.26, -.285, 1.135]], head=[[2.05, .72, 1.32]], tail=[[-2.12, .70, 1.47]], eye=[.02, .35, 1.665], inside=[dict(m="Trim", r=0.02, p=[[x, s * y, z] for x, y, z in q]) for q in PILLAR for s in (1, -1)], hood=[1.02, 1.80])


# ---------------------------------------------------------------- small geometry of its own
def capsule(p, q, r, r2=None, n=10):
    """Slot with round ends between two points of a plane; r2: radius at the far end."""
    r2 = r if r2 is None else r2; p, q = np.array(p, float), np.array(q, float); t = math.atan2(*(q - p)[::-1]); a = np.linspace(-np.pi / 2, np.pi / 2, n)
    return np.vstack([q + r2 * np.c_[np.cos(a + t), np.sin(a + t)], p - r * np.c_[np.cos(a + t), np.sin(a + t)]])


def clip(P, a, n):
    """The part of convex polygon P on the side of the line through a that n points to."""
    out = []; d = (P - a) @ n
    for i in range(len(P)):
        p, q, u, v = P[i - 1], P[i], d[i - 1], d[i]
        if (u > 0) != (v > 0):
            out.append(p + (q - p) * u / (u - v))
        if v > 0:
            out.append(q)
    return np.array(out).reshape(-1, 2)


def shrink(P, w, by=None):
    """Convex polygon P pulled in by w along the edges of `by` (itself, if not given)."""
    B_ = P if by is None else by; s = 1 if area2(B_) > 0 else -1
    for i in range(len(B_)):
        p, q = B_[i - 1], B_[i]; e = q - p; l = np.linalg.norm(e)
        if l < 1e-6:
            continue
        n = np.array([-e[1], e[0]]) / l * s; P = clip(P, p + n * w, n)
        if len(P) < 3:
            return None
    return clean(P, 1e-4)


def lattice(o, holes, axis, surf, th, mat, sg=1):
    """Pierced sheet that follows a surface. o, holes: outlines in (x, z) for axis y, (y, z) for axis x; surf(a, b): where its face lies; sg: which way it faces."""
    loops = [o if area2(o) > 0 else o[::-1]] + [h[::-1] if area2(h) > 0 else h for h in holes]; F = np.vstack(loops); n = len(F)
    tri = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in l] for l in loops])); a, b, c = F[tri[:, 0]], F[tri[:, 1]], F[tri[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); tri[s < 0] = tri[s < 0][:, ::-1]
    d = np.array([surf(*q) for q in F]); T = [tri]; k = 0
    for l in loops:
        i = np.arange(len(l)); j = (i + 1) % len(l); i, j = i + k, j + k; T += [np.c_[i, i + n, j + n], np.c_[i, j + n, j]]; k += len(l)
    T = np.vstack(T); e = d - sg * th
    V = np.vstack([np.c_[F[:, 0], d, F[:, 1]], np.c_[F[:, 0], e, F[:, 1]]]) if axis == "y" else np.vstack([np.c_[d, F], np.c_[e, F]])
    if (axis == "y") == (sg > 0):
        T = T[:, ::-1]
    return Part(V, T, mat, ang=30)


def honeycomb(o, r=.0165, w=.0032):
    """Hexagons that fit inside a convex outline."""
    o = np.array(o)[:, :2]; o = o if area2(o) > 0 else o[::-1]; lo, hi = o.min(0) - r, o.max(0) + r; out = []; dx, dy = 1.5 * r * 1.25, r * math.sqrt(3)
    for i in range(int((hi[0] - lo[0]) / dx) + 2):
        for j in range(int((hi[1] - lo[1]) / dy) + 2):
            c = lo + [i * dx, (j + (i % 2) * .5) * dy]; h = np.array([[c[0] + r * 1.25 * math.cos(t), c[1] + r * math.sin(t)] for t in np.arange(6) * math.pi / 3])
            h = shrink(h, w); h = shrink(h, w * 1.6, o) if h is not None else None
            if h is not None and len(h) > 2 and abs(area2(h)) > r * r * .30:
                out.append(h)
    return out


def ribbon(L, P, w, off=0.0, out=.0014, mat="Accent", side_=0):
    """A stripe of even width painted along a line on the skin; side_ shifts it sideways."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = L.normals_at(P)[0]; S = np.cross(N, T); S /= np.linalg.norm(S, axis=1, keepdims=True)
    top, low = [], []
    for u in (-.5, 0, .5):
        Q = P + S * (side_ + u * w); F = [L._bvh.find_nearest(tuple(q)) for q in Q]; X = np.array([f[0][:] for f in F]); M = L.normals_at(X)[0]; top.append(X + M * out); low.append(X - M * .004)
    p = skin([[a[i] for a in top] + [a[i] for a in low[::-1]] for i in range(len(P))], mat); p.deco = True; p.ang = 25
    return p


def helix(p, q, r, turns, wire, hero=True, mat="Rim"):
    """Coil spring from p to q."""
    p, q = np.array(p, float), np.array(q, float); ax = (q - p) / np.linalg.norm(q - p); u = np.cross(ax, [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u); n = int(turns * (14 if hero else 6))
    t = np.linspace(0, 1, n + 1)[:, None]; a = t * turns * 2 * np.pi
    return tube(p + (q - p) * t + r * (np.cos(a) * u + np.sin(a) * v), wire, 6 if hero else 3, mat)


# ---------------------------------------------------------------- wheels
def wheel(hero, front):
    """Fifteen thin spokes in a deep polished dish. Everything that can be gilded has been."""
    hw = W / 2; N = 80 if hero else 24; n = 15
    t = pt.tyre(R, W, RIM, hero, tread="road")
    dish = lathe([(RIM - .006, -hw * .86), (RIM + .006, -hw * .86), (RIM + .006, hw * .82), (RIM + .013, hw * .91), (RIM + .005, hw * .98), (RIM - .007, hw * .93), (RIM - .014, hw * .84), (RIM - .017, hw * .50), (RIM - .026, hw * .46), (RIM - .036, hw * .47), (RIM - .046, hw * .42), (RIM - .050, hw * .28), (RIM - .036, hw * .16), (RIM - .022, -hw * .6)], N, "y", "Rim")
    yf = Fn([(.05, hw * .60), (.14, hw * .56), (.28, hw * .38), (.40, hw * .42), (.46, hw * .50)]); wf = Fn([(.05, .0150), (.16, .0145), (.30, .0112), (.40, .0125), (.46, .0190)]); r0, r1 = .074, RIM - .034; sp = []
    for r in np.linspace(r0, r1, 9 if hero else 3):
        y, w = float(yf(r)), float(wf(r)); sp.append([(r, y + v, u * w) for u, v in ([(-1, -.034), (-1, -.010), (-.30, 0), (.30, 0), (1, -.010), (1, -.034)] if hero else [(-1.1, -.03), (0, 0), (1.1, -.03)])])
    s = skin(sp, "Rim"); s.ang = 30
    out = [t, dish] + [s.rot("y", 360 / n * i + 90) for i in range(n)]
    yh = hw * .60; k = 48 if hero else 14
    out.append(lathe([(0, yh - .07), (.092, yh - .07), (.096, yh - .012), (.090, yh + .004), (.084, yh + .004), (.080, yh - .001), (.066, yh - .001), (.062, yh + .008), (.056, yh + .008), (.053, yh + .003), (.030, yh + .006), (0, yh + .008)], k, "y", "Rim"))
    if hero:
        for i in range(24):  # a string of beads, then five feathers
            a = 2 * math.pi * i / 24; out.append(sphere((.073 * math.cos(a), yh + .001, .073 * math.sin(a)), .0062, 8, "Rim"))
        for i in range(5):
            f = prism(spline_poly([(.006, -.003), (.020, -.011), (.040, -.008), (.050, 0), (.040, .008), (.020, .011), (.006, .003)], 18), "y", yh, yh + .0115, "Brass"); out.append(bevel(f, .0015, 1).rot("y", 72 * i + 90))
        for i in range(n):  # one stud between every two spokes
            a = 2 * math.pi * (i + .5) / n; out.append(cyl(((RIM - .041) * math.cos(a), hw * .465, (RIM - .041) * math.sin(a)), .0062, .012, "y", 6, "Brass"))
    d, c = pt.brake(RIM, hero, .345, front); off = -hw * .10
    bell = lathe([(0, -.118), (.070, -.118), (.078, -.110), (.080, -.092), (.140, -.088), (.150, -.080), (.152, -.066), (.184, -.062), (.193, -.054), (.196, -.018), (0, -.018)], k, "y", "Rim")  # the inner side is gilded as well
    return join(*out, bell.move(0, off, 0), d.move(0, off, 0)), c.move(0, off, 0)


def legs(c, hero):
    """What carries it, and is meant to be looked at: boxed arms, a cross tube and two coil-overs a corner."""
    n = 24 if hero else 8
    for ax in (FX, RX):
        g = 1 if ax > 0 else -1
        c.add(cyl((ax, 0, .665), .056, .30, "y", n, "Chrome"), cyl((ax, 0, .665), .046, .37, "y", n, "Rim"), bevel(box(ax, 0, .765, .34, .30, .16, "Trim"), .02, 2), box(ax, 0, .82, .20, 1.10, .07, "Trim"))
        P, Q = (.170, .660), (.520, .505)
        for s in (1, -1):
            for dx in ((.115, -.115) if hero else (.0,)):  # lower wishbone, one bar in front of the other
                m = lambda o, a, b, t: prism(np.array(o) * [s, 1], "x", a, b, t)
                bar = m(capsule(P, Q, .036, .032), -.020 if hero else -.12, .020 if hero else .12, "Chrome")
                if hero:
                    e = np.array(Q) - P; p, q = np.array(P) + e * .20, np.array(P) + e * .80
                    bar = bevel(cut(bar, m(capsule(p, q, .0155), .010, .05, "Rim"), m(capsule(p, q, .0155), -.05, -.010, "Rim")), .003, 1)
                c.add(bar.move(ax + dx))
                for a, b in (P, Q) if hero else ():
                    c.add(cyl((ax + dx, s * a, b), .0235, .062, "x", n, "Rim"), cyl((ax + dx, s * a, b), .0125, .074, "x", 6, "Chrome"))
            c.add(tube([(ax, s * .10, .705), (ax, s * .46, .625), (ax, s * .74, .572)], .021, 12 if hero else 5, "Trim"))  # half shaft
            c.add(bevel(prism(rpoly([(ax - .085, .455, .03), (ax - .060, .74, .03), (ax + .060, .74, .03), (ax + .085, .455, .03)], 4), "y", s * .60 - .035, s * .60 + .035, "Metal"), .008, 2), cyl((ax, s * .67, .570), .085, .14, "y", n, "Metal"))
            c.add(tube([(ax + .02, s * .16, .845), (ax, s * .60, .715)], .0155, 10 if hero else 5, "Chrome"), tube([(ax - .06, s * .16, .845), (ax, s * .60, .715)], .0155, 10 if hero else 5, "Chrome"))
            # trailing arm to the sill
            A, B_ = (ax - g * .06, .510), (ax - g * .985, .742); bar = prism(capsule(A, B_, .030, .026), "y", -.018, .018, "Chrome")
            if hero:
                e = np.array(B_) - A; p, q = np.array(A) + e * .34, np.array(A) + e * .90; bar = bevel(cut(bar, prism(capsule(p, q, .0125), "y", .008, .05, "Rim"), prism(capsule(p, q, .0125), "y", -.05, -.008, "Rim")), .003, 1)
            c.add(bar.move(0, s * .545, 0))
            for a, b in (A, B_) if hero else ():
                c.add(cyl((a, s * .545, b), .021, .056, "y", n, "Rim"), cyl((a, s * .545, b), .011, .068, "y", 6, "Chrome"))
            # coil-overs
            for dx, r, w, y0 in ((.0, .058, .0115, .435), (-g * .140, .046, .0090, .435))[:2 if hero else 1]:
                p, q = np.array([ax + dx, s * y0, .535]), np.array([ax + dx * .9, s * (y0 + .260), 1.445]); at = lambda t: tuple(p + (q - p) * t)
                c.add(tube([at(0), at(.5), at(.97)], r * .36, n // 2, "Chrome"), tube([at(.0), at(.05), at(.105)], r * .66, n // 2, "Chrome"), tube([at(.10), at(.30), at(.54)], r * .62, n // 2, "Rim"), tube([at(.58), at(.72), at(.87)], r * .62, n // 2, "Rim"), tube([at(.86), at(.93), at(.99)], r * .74, n // 2, "Trim"))
                for a, b, t in ((.100, .118, "Rim"), (.55, .58, "Rim"), (.86, .885, "Trim")):
                    c.add(tube([at(a), at((a + b) / 2), at(b)], r * 1.16, n // 2, t))
                c.add(*([helix(at(.118), at(.55), r, 7, w, hero, "Rim"), helix(at(.58), at(.86), r, 5, w, hero, "Rim")] if hero else [tube([at(.11), at(.5), at(.86)], r, 6, "Rim")]))


def seat(x, y, z, hero):
    """Quilted shell, diamonds all the way up."""
    s = [pt.seat(x, y, z, "Seat", hero=hero)]
    if hero:
        def pad(o, u, v, nu, nv, du, dv, h):  # rows of small cushions on a plane
            o, u, v = (np.array(q, float) for q in (o, u, v)); w = np.cross(u, v); V, T = [], []
            for i in range(nv):
                for j in range(nu - (i % 2)):
                    m = o + u * (j - (nu - 1 - (i % 2)) / 2) * du + v * i * dv / 2; k = len(V); V += [m - u * du * .47, m - v * dv * .47, m + u * du * .47, m + v * dv * .47, m + w * h]; T += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
            return Part(np.array(V), np.array(T), "Seat", ang=0)
        a = np.array([-.215, 0, .235]); b = np.array([-.345, 0, .665]); v = (b - a) / np.linalg.norm(b - a); s.append(pad(a + v * .055, (0, 1, 0), v, 5, 10, .078, .078, .010).move(x + .004, y, z))
        a = np.array([-.10, 0, .218]); b = np.array([.27, 0, .243]); v = (b - a) / np.linalg.norm(b - a); s.append(pad(a + v * .03, (0, -1, 0), v, 5, 8, .078, .078, .010).move(x, y, z + .004))
    return join(*s)


def build(hero=True):
    c = Car(META, hero)
    gold = ((.86, .55, .13), 1, .13, .4, {})
    c.look = {"Paint": ((.30, .004, .012), .45, .24, 1, {}), "Rim": gold, "Rim2": gold, "Brass": ((.62, .34, .07), 1, .22, 0, {}), "Seat": (.66, .50, .30), "Interior": ((.60, .46, .28), 0, .55, 0, {}), "Accent": (.93, .52, .0), "Caliper": ((.05, .05, .055), .6, .35, .5, {})}
    nu = (24, 84, 16) if hero else (6, 18, 3); ns, nc = (3, 6) if hero else (1, 2); n = 40 if hero else 10
    # ---- body. Round wings over the wheels, one long hollow along the door
    zc = [(2.38, 1.165), (2.22, 1.265), (1.90, 1.375), (1.50, 1.470), (1.05, 1.545), (.6, 1.560), (-.6, 1.560), (-1.4, 1.560), (-1.9, 1.590), (-2.22, 1.600)]
    B = Loft(2.38, -2.22, [
        dict(y=0, z=zc, r=.5),
        dict(y=[(2.38, .20), (1.9, .27), (1.4, .36), (1.0, .50), (.5, .56), (-.6, .54), (-1.5, .46), (-2.22, .42)], z=[(a, b + .012) for a, b in zc], r=.20),
        dict(y=[(2.38, .40), (1.9, .50), (1.4, .565), (1.0, .640), (.5, .660), (-.6, .640), (-1.5, .590), (-2.22, .58)], z=[(2.38, 1.160), (2.20, 1.260), (1.90, 1.375), (1.50, 1.470), (1.05, 1.525), (.5, 1.505), (-.4, 1.545), (-1.0, 1.600), (-1.6, 1.620), (-2.22, 1.590)], r=.44),
        dict(y=[(2.38, .66), (1.9, .725), (1.46, .765), (1.0, .765), (.4, .765), (-.5, .765), (-1.4, .800), (-2.22, .78)], z=[(2.38, 1.175), (2.24, 1.350), (1.98, 1.525), (1.66, 1.668), (1.30, 1.652), (1.0, 1.612), (.65, 1.490), (.25, 1.500), (-.35, 1.610), (-.9, 1.712), (-1.4, 1.740), (-1.8, 1.695), (-2.22, 1.590)], r=.44),
        dict(y=[(2.38, .86), (1.9, .925), (1.46, .960), (1.0, .925), (.4, .885), (-.4, .905), (-1.0, .960), (-1.5, .985), (-2.22, .935)], z=[(2.38, 1.150), (2.22, 1.290), (1.93, 1.460), (1.58, 1.580), (1.15, 1.530), (.7, 1.405), (.25, 1.395), (-.35, 1.465), (-.95, 1.545), (-1.5, 1.590), (-2.22, 1.500)], r=.42),
        dict(y=[(2.38, .905), (1.9, .955), (1.46, .985), (1.0, .955), (.5, .925), (-.4, .945), (-1.0, .985), (-1.5, 1.005), (-2.22, .965)], z=[(2.38, 1.060), (1.9, 1.240), (1.4, 1.385), (.8, 1.330), (.4, 1.340), (-.4, 1.415), (-1.0, 1.450), (-1.6, 1.440), (-2.22, 1.360)], r=.13),
        dict(y=[(2.38, .895), (1.6, .975), (1.05, .945), (.7, .850), (.2, .822), (-.35, .850), (-.8, .955), (-1.5, 1.000), (-2.22, .955)], z=[(2.38, 1.000), (1.4, 1.150), (.5, 1.165), (-.4, 1.200), (-1.4, 1.220), (-2.22, 1.180)], r=.40),
        dict(y=[(2.38, .900), (1.6, .970), (.9, .950), (.2, .935), (-.6, .950), (-1.5, .985), (-2.22, .920)], z=[(2.38, .925), (1.4, .945), (0, .940), (-1.2, .965), (-2.22, 1.010)], r=.24),
        dict(y=[(2.38, .885), (1.4, .945), (0, .905), (-1.5, .945), (-2.22, .860)], z=[(2.38, .860), (1.4, .815), (0, .800), (-1.3, .805), (-2.22, .845)], r=.2),
        dict(y=0, z=[(2.38, .860), (1.4, .815), (0, .800), (-1.3, .805), (-2.22, .845)], r=.1)],
        front=dict(d=.60, p=2.7, prof=[(.80, .06), (.87, .0), (.93, .065), (1.03, .090), (1.10, .070), (1.14, -.005), (1.18, -.010), (1.25, .035), (1.40, .17), (1.65, .42)], blend=1.2),
        rear=dict(d=.26, p=4.0, prof=[(.86, .26), (.95, .19), (1.08, .085), (1.20, .015), (1.28, .0), (1.38, .02), (1.50, .055), (1.60, .025)], blend=.5),
        flares=[dict(x=x, z=AZ, r=AR + .004, a=.017, w=.085, zmax=1.56, box=.45) for x in (FX, RX)], nu=nu, ns=ns, nc=nc)
    # ---- roof: one line from the screen to the tail
    xf, xr = 1.08, -2.12; ffp = [(1.30, -.14), (1.50, -.02), (1.58, .10), (1.72, .37), (1.84, .64), (1.93, .92)]; ff = Fn(ffp); X_ = lambda x, z: float(xr + (x - xr) * (xf - xr) / (xf - float(ff(z)) - xr))
    line = [(.44, 1.835), (.28, 1.892), (.05, 1.920), (-.25, 1.920), (-.65, 1.882), (-1.10, 1.808), (-1.60, 1.712), (-2.00, 1.632), (-2.12, 1.604)]
    zr = [(X_(x, z), z) for x, z in line]; zr[0] = (xf, line[0][1]); lo = lambda f, base: [(a, base + (b - base) * f) for a, b in zr]
    G = Loft(xf, xr, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(xf, .30), (-.3, .31), (-1.2, .27), (xr, .24)], z=[(a, b - .004) for a, b in zr], r=.46),
        dict(y=[(xf, .565), (.1, .565), (-.6, .550), (-1.2, .490), (xr, .440)], z=lo(.86, 1.56), r=.40),
        dict(y=[(xf, .700), (.1, .700), (-.6, .690), (-1.2, .600), (xr, .520)], z=lo(.32, 1.56), r=.36),
        dict(y=[(xf, .765), (.1, .770), (-.55, .755), (-1.05, .600), (-1.5, .580), (xr, .520)], z=1.49, r=.2),
        dict(y=[(xf, .765), (.1, .770), (-.55, .755), (-1.05, .600), (-1.5, .580), (xr, .520)], z=1.40, r=.1), dict(y=0, z=1.40, r=.1)],
        front=dict(d=.62, p=2.3, prof=ffp), rear=dict(d=.10, p=5, prof=[(1.3, 0), (2.0, 0)]), nu=(nu[0] - 4 if hero else 8, 52 if hero else 12, 4 if hero else 3), ns=ns, nc=nc)
    ws = rpoly([(-.690, 1.540, .04), (-.535, 1.812, .06), (-.38, 1.846, .10), (.38, 1.846, .10), (.535, 1.812, .06), (.690, 1.540, .04)], 6)
    w1 = rpoly([(.655, 1.535, .02), (.240, 1.806, .12), (-.02, 1.838, .12), (-.440, 1.832, .03), (-.470, 1.560, .02)], 8)
    w2 = rpoly([(-.500, 1.560, .02), (-.472, 1.830, .03), (-.640, 1.802, .10), (-.905, 1.722, .025), (-.840, 1.560, .04)], 7)
    door = rpoly([(.880, .865, .05), (.905, 1.20, .10), (.800, 1.500, .05), (.700, 1.528), (.235, 1.850, .12), (-.02, 1.884, .10), (-.470, 1.876, .02), (-.500, 1.600, .02), (-.440, 1.420, .10), (-.300, .960, .12), (-.260, .865, .03)], 6)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((1.56, 1.800), (0, 1.60)))
    ex = [inter(g, above) for g in groove(door, .0055, "y", .40, 1.3)] if hero else []
    # the lid: two louvred wells and a gilded spine
    well = [np.array(rpoly([(-1.02, s * .085, .012), (-1.10, s * .355, .03), (-1.86, s * .300, .03), (-1.94, s * .070, .012)], 4)) for s in (1, -1)]
    ex += [G.pocket(prism(o, "z", 1.45, 2.1), .029, "Gloss", "Gap") for o in well]
    sh = glasshouse(c, G, [(ws, "x", .10, 1.8, False), (w1, "y", .40, 1.2, True), (w2, "y", .40, 1.2, True)], mat="Paint", extra=ex, frame=.013, frame_mat="Gloss")
    # the driver's knees: the floor of the cabin would cut the steering wheel in half, so it opens there. Only the floor is swapped, every other surface stays as it was
    fl = lambda p: p.V[p.T][:, :, 2].max(1) < 1.4355; a = cut(sh, prism(rpoly([(.14, .13, .06), (.14, .57, .06), (.585, .57, .06), (.585, .13, .06)], 5), "z", 1.36, 1.47, "Interior")); a = a.keep(fl(a)); b = sh.keep(~fl(sh))
    sh.V, sh.T, sh.M = np.vstack([b.V, a.V]), np.vstack([b.T, a.T + len(b.V)]), np.r_[b.M, a.M]
    for s, o in zip((1, -1), well):
        w_ = prism(o, "z", 1.45, 2.1, "Gloss")
        for k in range(7 if hero else 4):
            x = -1.085 - k * (.125 if hero else .22); z = G.z_at(x, s * .2); sl = box(x, s * .2, z - .011, .088 if hero else .15, .46, .008, "Gloss").rot("y", -22 if hero else -14, (x, 0, z - .012)); c.add(inter(inter(sl, w_), G.solid(.004, "Gloss")))
    sp = rpoly([(-.98, -.070, .02), (-.98, .070, .02), (-1.98, .052, .02), (-1.98, -.052, .02)], 4); up = lambda o: prism(o, "z", 1.45, 2.1)
    c.add(G.sheet(-.0015, up(sp), mat="Gloss"))
    for s in (1, -1):
        c.add(G.sheet(-.0028, up(np.array([(-1.0, s * .046), (-1.0, s * .056), (-1.965, s * .041), (-1.965, s * .032)])), mat="Rim"))
    # ---- body cuts
    body = arches(arches(arches(B.solid(0, "Paint"), hero, [(FX, .800, .560)], .46), hero, [(FX, AZ, AR)], .655), hero, [(RX, AZ, AR)], .60)  # high at the wing, lower where the wheel turns in under the bonnet
    body = cut(body, bevel(box(-.02, 0, 1.24, 1.72, 1.30, .60, "Interior"), .05, 2), inter(G.solid(.022, "Interior"), box(.18, 0, 1.693, 1.97, 1.7, .69, "Interior")), inter(G.solid(.030, "Liner"), box(-1.45, 0, 1.6, 1.24, 1.14, .7, "Liner")))
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(door, .006, "y", .70, 1.4)])
        body = cut(body, seam([(1.86, -.62), (2.06, -.40), (2.135, 0), (2.06, .40), (1.86, .62)], .006, "z", .9, 1.9, B))
        for s in (1, -1):
            body = cut(body, seam([(1.86, s * .62), (1.60, s * .640), (1.30, s * .660), (1.02, s * .665)], .0055, "z", .9, 1.9, B), seam([(-1.98, s * .585), (-1.70, s * .600), (-1.25, s * .640), (-.95, s * .700)], .005, "z", .9, 1.9, B))
    nose = lambda o, lo=1.2: prism(o, "x", lo, 3.2); tail = lambda o, hi=-1.4: prism(o, "x", -3.4, hi); mir = lambda o: np.array(o)[:, :2] * [-1, 1]; fx = lambda d: (lambda y, z: (B.x_at(y, z) or 2.2) - d); rx = lambda d: (lambda y, z: (B.x_at(y, z, False) or -2.1) + d)
    # ---- lamps: long wedges, low on the inside, one bright line along the bottom and round the corner
    hl = rpoly([(.405, 1.212, .012), (.62, 1.325, .10), (.80, 1.385, .06), (.945, 1.420, .012), (.905, 1.300, .02), (.835, 1.262, .03), (.62, 1.236, .06)], 6)
    ln = bsp([(.430, 1.219), (.62, 1.246), (.80, 1.266), (.870, 1.290), (.893, 1.318), (.915, 1.385)], 26 if hero else 9); ln = np.vstack([ln]); f1 = nose(stroke(ln, .015), 1.0)
    for s in (1, -1):
        m = (lambda p: p) if s > 0 else (lambda p: p.flipy())
        body = cut(body, m(B.pocket(nose(hl, 1.0), .040, "Gloss", "Gloss")))
        c.add(m(B.sheet(.010, f1, mat="Drl")))
        for y, z, r in ((.600, 1.283, .012), (.685, 1.312, .014), (.770, 1.338, .015), (.850, 1.362, .014)):  # four small projectors, each behind the last
            c.add(m(B.sheet(.020, nose(rect2(y, z, r), 1.0), mat="Head")), m(B.sheet(.016, nose(rect2(y, z, r + .005), 1.0), minus=[nose(rect2(y, z, r), .9)], mat="Chrome")))
        fang = rpoly([(.776, 1.220, .01), (.838, 1.244, .01), (.842, 1.180, .02), (.806, 1.005, .01), (.772, 1.090, .02)], 4)
        body = cut(body, m(B.pocket(nose(fang, 1.0), .016, "Gloss", "Gap")))
    # ---- mouths
    g0 = rpoly([(-.285, 1.085, .015), (-.225, .945, .015), (.225, .945, .015), (.285, 1.085, .015)], 3); g1 = rpoly([(.375, 1.088, .015), (.685, 1.108, .03), (.800, 1.010, .03), (.745, .945, .015), (.415, .945, .015)], 3)
    for o in (g0, g1, mir(g1)):
        body = cut(body, B.pocket(nose(o), .075, "Gloss", "Gap"))
        if hero:
            q = shrink(o if area2(o) > 0 else o[::-1], .003); c.add(lattice(q, honeycomb(q), "x", fx(.034), .012, "Trim"))
        else:
            c.add(B.sheet(.05, nose(o), mat="Mesh"))
    tr = bsp([(.302, 1.055), (.318, 1.01), (.352, .938), (.372, .922), (.46, .922)], 16); c.add2(plate_on(B, stroke(tr, .0085), .0045, "Rim"))
    # the lip
    P, M_ = end_path(B, .885, 2.02, True, 61 if hero else 17); t_ = np.linspace(-1, 1, len(P)); w_ = (.030 + .030 * np.abs(t_) ** 3) * np.clip((1 - np.abs(t_)) / .05, .15, 1); Q = P + M_ * w_[:, None]
    lipz = lambda z0, z1, k, mt: bevel(prism(np.vstack([P + M_ * (w_ * k)[:, None], [(2.01, P[-1, 1] + .05), (2.01, P[0, 1] - .05)]]), "z", z0, z1, mt), .006, 2)
    c.add(lipz(.868, .893, 1, "Paint"), lipz(.846, .868, .55, "Gloss"))
    if hero:
        z = 1.205; x = B.x_at(0, z); c.add(bevel(prism(rpoly([(-.017, z - .024, .006), (-.020, z + .018, .008), (.020, z + .018, .008), (.017, z - .024, .006), (0, z - .031, .008)], 3), "x", x - .02, x + .004, "Rim"), .0015, 1))  # badge
    # ---- flanks: a dark mouth behind the door, half closed by a gilded screen
    fl = rpoly([(-.515, 1.482, .02), (-1.040, 1.448, .06), (-.815, 1.000, .03), (-.395, .985, .015), (-.360, 1.075, .03)], 6); sd = lambda o: side(np.array(o)[:, :2], .55)
    body = cut(body, B.pocket(sd(fl), .125, "Gloss", "Gap"), B.pocket(sd(fl).flipy(), .125, "Gloss", "Gap"))
    TL, TR_, BR, BL = (np.array(q) for q in ((-.668, 1.466), (-1.022, 1.442), (-.812, 1.010), (-.412, .998)))
    def mp(u, v):  # unit square on to the screen, whose front edge is hollow
        a, b = BL + (TL - BL) * v, BR + (TR_ - BR) * v; return a + (b - a) * u + np.array([-.052 * math.sin(math.pi * v) * (1 - u), 0])
    edge = np.array([mp(u, v) for u, v in [(k / 8, 0) for k in range(8)] + [(1, k / 10) for k in range(10)] + [(1 - k / 8, 1) for k in range(8)] + [(0, 1 - k / 14) for k in range(14)]]); ys = lambda d: (lambda x, z: max(B.y_at(x, z), .80) - d)
    rng = np.random.default_rng(5); S_ = []; gap = .118 if hero else .25
    for _ in range(9000 if hero else 900):
        q = rng.random(2) * [1, 1.25]
        if all(np.hypot(*(q - o)) > gap for o in S_):
            S_.append(q)
    S_ = np.array(S_); mirr = np.vstack([S_, S_ * [-1, 1], S_ * [1, -1], [2, 0] + S_ * [-1, 1], [0, 2.5] + S_ * [1, -1]]); V_ = Voronoi(mirr); holes = []
    for i in range(len(S_)):
        q = V_.vertices[V_.regions[V_.point_region[i]]]; q = q[np.argsort(np.arctan2(*(q - q.mean(0)).T[::-1]))]; q = np.array([mp(a, b / 1.25) for a, b in q]); q = shrink(q if area2(q) > 0 else q[::-1], .0052)
        if q is not None and abs(area2(q)) > 1.2e-4:
            holes.append(rpoly([(*v, .016) for v in q], 3) if hero else q)
    c.add2(lattice(offset(edge, .003), holes, "y", ys(.012), .014, "Rim"))
    if hero:
        c.add2(tube(np.array([(x, ys(.006)(x, z), z) for x, z in edge]), .0068, 8, "Rim", True))
    # ---- tail
    TR = rpoly([(.400, 1.485, .012), (.925, 1.470, .02), (.945, 1.395, .02), (.880, 1.318, .03), (.505, 1.338, .03)], 4)
    for s in (1, -1):
        o = TR if s > 0 else mir(TR); body = cut(body, B.pocket(tail(o), .065, "Gloss", "Gap")); m = (lambda p: p) if s > 0 else (lambda p: p.flipy())
        if hero:
            q = shrink(np.array(o) if area2(o) > 0 else np.array(o)[::-1], .003); c.add(lattice(q, honeycomb(q, .0135, .0028), "x", rx(.036), .010, "Trim", -1))
        bar_ = lambda pts, w: tail(stroke(np.array(pts), w)); red = lambda sh, d=.006: m(B.sheet(d, sh, mat="Tail"))
        c.add(red(bar_([(.425, 1.4755), (.70, 1.4685), (.905, 1.4590)], .0125)), red(bar_([(.912, 1.4640), (.930, 1.415), (.900, 1.382)], .0125)), red(bar_([(.735, 1.4480), (.862, 1.4430), (.880, 1.4120), (.862, 1.3900)], .0085)))
        c.add(m(B.sheet(.008, bar_([(.60, 1.4500), (.715, 1.4470)], .0085), mat="Amber")), m(B.sheet(.012, bar_([(.545, 1.352), (.640, 1.347)], .012), mat="Reverse")))
    brk = rpoly([(-.30, 1.552, .006), (-.27, 1.580, .006), (.27, 1.580, .006), (.30, 1.552, .006)], 2); body = cut(body, B.pocket(tail(brk), .030, "Gloss", "Gloss")); q_ = B.sheet(.012, tail(rect2(0, 1.5665, .012, .235)), mat="Tail"); q_.T = q_.T[np.unique(np.sort(q_.T, 1), axis=0, return_index=True)[1]]; q_.M = q_.M[:len(q_.T)]; c.add(q_)
    c.add(box(B.x_at(0, 1.40, False) - .003, 0, 1.402, .012, .345, .098, "Plate"))
    # the black part: honeycomb above, blades below, edged in gold
    und = rpoly([(-.845, 1.095, .03), (-.760, 1.200, .05), (-.30, 1.232, .10), (.30, 1.232, .10), (.760, 1.200, .05), (.845, 1.095, .03), (.820, .70), (-.820, .70)], 5)
    body = cut(body, B.pocket(tail(und), .055, "Gloss", "Gap")); c.add(slab(B, tail(und), .052, .060, "Liner") if hero else None)
    mu = [rpoly([(.018, 1.030), (.018, 1.215), (.30, 1.222, .02), (.742, 1.186, .04), (.812, 1.092, .02), (.806, 1.040)], 3)]; mu.append(mir(mu[0]))
    for o in mu:
        if hero:
            q = np.array(o)[:, :2]; q = q if area2(q) > 0 else q[::-1]; c.add(lattice(q, honeycomb(q), "x", rx(.030), .010, "Trim", -1))
        else:
            c.add(B.sheet(.05, tail(o), mat="Mesh"))
    pl = [[(-.150, 1.098, .02), (.150, 1.098, .02), (.176, .872, .01), (-.176, .872, .01)], [(.392, 1.196, .02), (.578, 1.188, .02), (.622, 1.060, .03), (.846, 1.030, .015), (.800, .885, .02), (.402, .872, .01)]]
    pl = [rpoly(q, 5) for q in pl]; pl.append(mir(pl[1]))
    for o in pl:
        o = np.array(o); c.add(slab(B, tail(o), -.012, .080, "Gloss"), edge_(B, o, hero))
    c.add(prism(rpoly([(-1.60, .800), (-1.93, .872), (-1.93, .960), (-1.60, .900)], 2), "y", -.80, .80, "Trim"))
    for s in (1, -1):
        y, z = s * .285, 1.135
        c.add(pt.exhaust(-2.105, y, z, .074, .26, "Metal", hero), lathe([(.0605, -.128), (.066, -.140), (.0755, -.138), (.0790, -.120), (.0790, -.060), (.0745, -.056)], n, "x", "Chrome").move(-2.105, y, z))
        body = cut(body, cyl((-2.1, y, z), .084, .60, "x", n, "Gap"))
    # ---- the double line, from the lamp to the tail
    Lz = Fn([(1.90, 1.405), (1.80, 1.470), (1.62, 1.560), (1.42, 1.590), (1.15, 1.565), (.88, 1.485), (.62, 1.435), (.30, 1.455), (-.10, 1.505), (-.55, 1.578), (-1.05, 1.640), (-1.45, 1.672), (-1.75, 1.655), (-1.98, 1.580), (-2.08, 1.535)])
    xs = np.linspace(1.885, -2.055, 90 if hero else 18); pts = np.array([(x, B.y_at(x, float(Lz(x))), float(Lz(x))) for x in xs])
    for k in range(3):
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    cutg = [inter(g, below) for g in groove(door, .008, "y", .70, 1.4)][:1] if hero else []
    for o in (.0185, -.0185):
        r_ = ribbon(B, pts, .0215, side_=o, out=.0014 if hero else .0045); d_ = r_.deco
        for g in cutg:
            r_ = cut(r_, g.mat("Accent")); r_.deco = d_
        c.add2(r_)
    # ---- mirrors, wipers, handles, floor
    a, b = split(body, prism(np.array([(-3, .5), (3, .5), (3, .838), (1.9, .838), (-1.60, .838), (-3, .838)]), "y", -2, 2), to="Trim"); c.add(a, b)
    c.add2(mirror(hero))
    if hero:
        c.add(tube([(G.x_at(y, 1.548 + .012 * k) + .010, y, 1.548 + .012 * k) for k, y in enumerate(np.linspace(-.10, .48, 8))], .006, 6, "Trim"), tube([(G.x_at(y, 1.545 + .006 * k) + .010, y, 1.545 + .006 * k) for k, y in enumerate(np.linspace(-.52, .02, 8))], .006, 6, "Trim"))
        c.add2(B.sheet(-.0012, side(capsule((-.335, 1.375), (-.190, 1.362), .009), .6), mat="Gloss"))
        c.add(B.sheet(-.0010, prism(circle(-1.02, -.80, .046, 36), "z", 1.2, 1.9), minus=[prism(circle(-1.02, -.80, .040, 36), "z", 1.1, 2.0)], mat="Rim"))  # fuel
    c.add(box(0, 0, .775, 2.10, 1.02, .085, "Trim"), box(-.06, 0, .945, 1.70, 1.28, .05, "Interior"))
    legs(c, hero)
    # ---- cabin
    dz, dx = 1.440, .70
    c.add(seat(.03, .35, .855, hero), seat(.03, -.35, .855, hero))
    c.add(bevel(prism(rpoly([(dx - .10, dz - .24, .03), (dx - .13, dz - .02, .05), (dx, dz + .045, .06), (dx + .26, dz + .035, .02), (dx + .20, dz - .10, .02), (dx + .02, dz - .26, .02)], 5), "y", -.66, .66, "Interior"), .012, 2))
    c.add(bevel(prism(rpoly([(dx - .16, dz - .05, .02), (dx - .145, dz + .075, .03), (dx + .06, dz + .070, .04), (dx + .08, dz - .02, .01)], 3), "y", .35 - .17, .35 + .17, "Trim"), .008, 1), pt.steering(dx - .27, .35, dz - .035, hero=hero, mat="Trim"))
    c.add(bevel(box(.12, 0, 1.03, .95, .17, .20, "Interior"), .03, 2), bevel(box(.36, 0, 1.14, .30, .13, .03, "Gloss"), .01, 1), cyl((.34, 0, 1.175), .020, .07, "z", n, "Rim"))
    c.add(pt.driver(.07, .35, 1.035, hero), node="driver")
    for tag, fr in (("F", True), ("R", False)):
        w, k = wheel(hero, fr); c.add(w, node="wheel_" + tag); c.add(k, node="caliper_" + tag)
    return c


def rect2(y, z, r, hy=None):
    """Small upright box in (y, z), corners softened, leaning outwards as the lamps do."""
    h = hy or r; k = 0 if hy else .35
    return rpoly([(y - h - r * k, z - r, r * .3), (y - h + r * k, z + r, r * .3), (y + h + r * k, z + r, r * .3), (y + h - r * k, z - r, r * .3)], 2)


def edge_(B, o, hero):
    """Gold line round a blade of the diffuser."""
    if not hero:
        return None
    o = shrink_in(np.vstack([o, o[:1]]), .0055); P = np.array([(B.x_at(y, z, False) or -2.0, y, z) for y, z in o]); return ribbon(B, P, .0105, out=.0150, mat="Rim")


def shrink_in(o, d):
    """A closed run of points, evenly spaced and pulled in a little towards the middle."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, s[-1], 90); o = np.c_[np.interp(u, s, o[:, 0]), np.interp(u, s, o[:, 1])]
    e = np.roll(o[:-1], -1, 0) - np.roll(o[:-1], 1, 0); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); q = o[:-1] + np.c_[-e[:, 1], e[:, 0]] * d * (1 if area2(o[:-1]) > 0 else -1); return np.vstack([q, q[:1]])


def slab(B, shape, d0, d1, mat):
    """The layer of the body between two depths, inside a shape."""
    return inter(cut(B.solid(d0, mat), B.solid(d1, mat)), shape.mat(mat))


def plate_on(B, o, t, mat):
    return slab(B, prism(o, "x", 1.4, 3.2), -t, .010, mat)


def mirror(hero):
    """A drop on a stalk, sliced flat at the back for the glass."""
    x, y, z = .590, 1.015, 1.655; k = 28 if hero else 10
    b = sphere((0, 0, 0), 1, k, "Paint", .190, .122, .062); f = b.V[:, 0] > 0; b.V[f, 2] *= 1 - .35 * (b.V[f, 0] / .19); b.V[:, 2] -= .030 * np.clip(b.V[:, 0] / .19, 0, 1) ** 2; b = cut(b.move(x, y, z), box(x - .185, y, z, .20, .5, .5, "Gloss"))
    g = lathe([(0, -.004), (1, -.004), (1, .004), (0, .004)], k, "x", "Chrome").scale(1, .098, .047).move(x - .087, y, z)
    leg = bevel(prism(rpoly([(y - .215, 1.500, .01), (y - .070, z - .030, .02), (y + .010, z - .040, .01), (y - .130, 1.480, .01)], 3), "x", x - .035, x + .040, "Gloss"), .010, 2)
    return join(b, g, leg)
