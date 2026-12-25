"""Tremblay-Ross Pardon '94: an armoured pickup that asks avalanches to come down, and apologises first."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 3.30
FX, RX = 1.66, -1.64
R, W = .49, .34
TURN = (-.35, 0, 2.43)  # the ring on the roof
META = dict(id="pardon", len=5.90, w=2.40, h=3.06, mid=.06, wb=WB,
            axles=[dict(x=FX, y=.945, r=R, w=W, kit="F", steer=True), dict(x=RX, y=.945, r=R, w=W, kit="R")],
            exhaust=[[-2.52, -.70, .74]], head=[[2.52, .66, 1.20]], tail=[[-2.62, .84, 1.36]], eye=[.38, .36, 1.985], rhd=False, popup=False, hood=[1.10, 2.55], fine=True,
            spins=[dict(node="spin_gun", pivot=list(TURN), axis="z", kind="aim", k=.55, muzzle=[1.42, 0, 2.93])])

# the flank, as heights and half widths: sill, crease, belt, edge of the roof, roof
FZ, FY = [.40, .80, 1.36, 1.70, 2.24, 2.38], [.95, 1.00, 1.08, 1.02, .82, .68]
Y = lambda z: float(np.interp(z, FZ, FY))


def flat(p, a=9):
    p.ang = a
    return p


def sym(P):
    return [q for x, y, z in P for q in ((x, y, z), (x, -y, z))]


def ring(h):
    """Half a section, bottom centre to top centre, to a closed ring."""
    return [np.array(p, float) for p in h] + [np.array([x, -y, z], float) for x, y, z in h[::-1] if y > 1e-6]


def flank(d):
    """Everything between the floor and the roof, d outside the skin: for plates that lie on it."""
    sec = lambda x: ring([(x, 0, .3), *[(x, y + d, z) for y, z in zip(FY, FZ)], (x, 0, 2.5)])
    return flat(skin([sec(-2.7), sec(1.6)], "Paint"))


def lay(o, h, mat="Paint", hole=None, ch=None, lo=0.0):
    """A stamped plate on the left flank, h proud, with a chamfer all round."""
    p = prism(o, "y", .55, 1.4, mat)
    if hole is not None:
        p = cut(p, prism(hole, "y", .5, 1.5, mat))
    p = cut(inter(p, flank(h).mat(mat)), flank(lo - .012).mat(mat)); ch = h * .8 if ch is None else ch
    return flat(bevel(p, ch, 1, 25) if ch else p)


def rivets(P, r=.0085, h=.006, mat="Paint", hero=True):
    """Dome heads on the left flank at (x, z)."""
    if not hero:
        return join()
    out = []
    for x, z in P:
        i = int(np.searchsorted(FZ, z)); a = math.atan2(FY[i - 1] - FY[i], FZ[i] - FZ[i - 1])
        out.append(cyl((0, 0, 0), r, h, "y", 6, mat, r * .55).rot("x", math.degrees(a)).move(x, Y(z) + h * .4, z))
    return join(*out)


def along(pts, step):
    """Points at an even pitch along an open polyline."""
    P = np.asarray(pts, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(round(u[-1] / step)) + 1); t = np.linspace(0, u[-1], n)
    return np.c_[[np.interp(t, u, P[:, k]) for k in range(P.shape[1])]].T


def bent(P, r, seg=6):
    """Tube path with round corners: r is the bending radius."""
    P = [np.array(p, float) for p in P]; out = [P[0]]
    for a, p, b in zip(P[:-2], P[1:-1], P[2:]):
        da, db = a - p, b - p; la, lb = np.linalg.norm(da), np.linalg.norm(db); da, db = da / la, db / lb; half = math.acos(np.clip(da @ db, -1, 1)) / 2; t = min(r / math.tan(half), la * .45, lb * .45)
        A, B = p + da * t, p + db * t; k = 2 if CFG["low"] else seg; out += [A * (1 - s) ** 2 + 2 * p * s * (1 - s) + B * s * s for s in np.linspace(0, 1, k + 1)]
    return np.array(out + [P[-1]])


def frame(o, u, v):
    """Map plane coordinates (a, b, height) to space."""
    o, u, v = (np.array(q, float) for q in (o, u, v)); u /= np.linalg.norm(u); v /= np.linalg.norm(v); n = np.cross(u, v)
    return lambda a, b, h=0: o + a * u + b * v + h * n


def studs(F, a0, a1, b0, b1, na, nb, h, mat="Mesh", lean=.32, gap=.10):
    """Armour that turns a stone: rows of pointed scales, each row half a step along."""
    out = []; da, db = (a1 - a0) / na, (b1 - b0) / nb
    for j in range(nb):
        for i in range(na + j % 2):
            a = a0 + (i + .5 - .5 * (j % 2)) * da; b = b0 + (j + .5) * db; l, r = max(a0, a - da * (.5 - gap / 2)), min(a1, a + da * (.5 - gap / 2)); q = db * (.5 - gap / 2)
            out.append(hull([F(l, b - q), F(r, b - q), F(r, b + q), F(l, b + q), F(l * .8 + r * .2, b - q * lean, h), F(l * .2 + r * .8, b - q * lean, h)], mat))
    return join(*out) if out else join()


def tread(F, a0, a1, b0, b1, p=.052, h=.0045, mat="Paint2"):
    """Chequer plate: raised lozenges, every other one turned."""
    out = []; na, nb = int((a1 - a0) / p), int((b1 - b0) / p)
    for i in range(na):
        for j in range(nb):
            a, b = a0 + (i + .5) * (a1 - a0) / na, b0 + (j + .5) * (b1 - b0) / nb; t = math.radians(45 if (i + j) % 2 else -45); c, s = math.cos(t), math.sin(t); l, w = p * .46, p * .15
            q = [(a + l * c, b + l * s), (a - w * s, b + w * c), (a - l * c, b - l * s), (a + w * s, b - w * c)]
            out.append(hull([F(*k) for k in q] + [F(a + l * .55 * c, b + l * .55 * s, h), F(a - l * .55 * c, b - l * .55 * s, h)], mat))
    return join(*out) if out else join()


def arch(x0, A, C, ya, o, hero, lip=.075):
    """A trapezoid arch in flat plates: slope, face, lip and lining along its path. Outer and inner outline, half width of the body at each fold, half width of the arch at the first corner."""
    on = lambda p, q, r, x, z: (lambda n: p[1] - (n[0] * (x - p[0]) + n[2] * (z - p[2])) / n[1])(np.cross(np.subtract(q, p), np.subtract(r, p)))  # where a plane stands at (x, z)
    D = [np.array([a[0] - c[0], a[1] - c[1]]) for a, c in zip(A, C)]; D = [d / np.linalg.norm(d) for d in D]
    P = [(x0 + a[0], y, a[1]) for a, y in zip(A, ya)]; E = [(x0 + c[0] + d[0] * lip, c[1] + d[1] * lip) for c, d in zip(C, D)]; I = [(x0 + c[0], c[1]) for c in C]; B, F = [None] * 4, [None] * 4
    B[1] = (E[1][0], o, E[1][1]); F[1] = (I[1][0], o + .004, I[1][1])
    for k, m in ((2, 1), (3, 2), (0, 1)):  # every plate is flat, so each fold follows from the last
        B[k] = (E[k][0], on(P[m], P[k], B[m], *E[k]), E[k][1]); F[k] = (I[k][0], on(B[m], B[k], F[m], *I[k]), I[k][1])
    rows = []
    for p, b, f, d in zip(P, B, F, D):
        w = lambda q, a, y: (q[0] + d[0] * a, q[1] + y, q[2] + d[1] * a)
        rows.append([w(p, 0, -.08), w(p, .004, .010), w(b, .012, -.002), w(b, -.008, 0), w(f, .012, 0), w(f, 0, -.010), w(f, 0, -.050), w(f, .030, -.055), (f[0] + d[0] * .035, min(p[1] - .16, .885), f[2] + d[1] * .035), (f[0] + d[0] * .075, min(p[1] - .16, .885), f[2] + d[1] * .075)])
    out = [flat(skin(rows, "Paint2"), 7)]
    if hero:
        M = along([[(u + 1.3 * v) / 2.3 for u, v in zip(b, f)] for b, f in zip(B, F)], .125)[1:-1]; out += [cyl((x, y + .003, z), .0085, .010, "y", 6, "Paint2", .0055) for x, y, z in M]
    return join(*out)


def shackle(hero, s=1.0, mat="Metal"):
    """Bow shackle hanging from the origin, seen from the front."""
    n = 8 if hero else 5; t = np.linspace(math.radians(-38), math.radians(218), 15 if hero else 6)
    return join(tube([(0, .036 * s * math.cos(-a), -.060 * s + .042 * s * math.sin(-a)) for a in t], .0105 * s, n, mat), cyl((0, 0, -.022 * s), .0125 * s, .098 * s, "y", 10 if hero else 5, mat), cyl((0, .054 * s, -.022 * s), .020 * s, .014 * s, "y", 6, mat))


def wheel(hero):
    """Cross-country tyre on a stepped steel wheel with a clamped outer ring."""
    q = 1.72; t = pt.tyre(R / q, W / q, .300 / q, hero, tread="mud").scale(q, q, q); n = 72 if hero else 20; hw = W / 2
    b = lathe([(.296, -.146), (.310, -.150), (.312, -.128), (.286, -.110), (.286, .110), (.300, .125), (.306, .146), (.296, .150), (.272, .132), (.268, .0), (.274, -.12)], n, "y", "Rim2")
    f = lathe([(.0, .036), (.108, .036), (.114, .048), (.150, .040), (.158, .050), (.196, .056), (.203, .084), (.226, .089), (.232, .124), (.262, .130), (.268, .150), (.291, .156), (.303, .148), (.306, .130), (.280, .110), (.225, .064), (.150, .014), (.0, .010)], n, "y", "Rim")
    f.ang = 30; out = [t, b, f]
    if hero:
        out += [cyl((.247 * math.cos(a), .1275, .247 * math.sin(a)), .0072, .010, "y", 6, "Metal") for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
        out += [cyl((.176 * math.cos(a), .0525, .176 * math.sin(a)), .0085, .008, "y", 8, "Gap") for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
        out += [join(cyl((.088 * math.cos(a), .046, .088 * math.sin(a)), .0125, .030, "y", 6, "Metal"), cyl((.088 * math.cos(a), .064, .088 * math.sin(a)), .006, .012, "y", 6, "Metal")) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
        out += [bevel(box(.074 * math.cos(a) * 0, 0, 0, .030, .020, .014, "Rim"), .003, 1).move(.054, .064, 0).rot("y", -math.degrees(a)) for a in np.linspace(0, 2 * np.pi, 5, endpoint=False)]
    out.append(lathe([(0, .030), (.062, .030), (.060, .070), (.046, .088), (.022, .094), (0, .094)], 28 if hero else 8, "y", "Rim"))
    out.append(lathe([(0, .090), (.017, .090), (.016, .101), (0, .103)], 16 if hero else 5, "y", "Metal"))
    d, k = pt.brake(.262, hero, .205, True); return join(*out, d.move(0, -.055, 0)), k.move(0, -.055, 0)


def gun(hero):
    """The voice: a noise-maker on a ring. It says only one thing, and has never been loaded with another."""
    n = 28 if hero else 8; nt = 9 if hero else 5; x0, _, z0 = TURN; P = []; T = "Trim"
    bx = lambda x0, x1, y0, y1, z0, z1, m=T, r=.008: flat(bevel(box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, m), r, 1), 20)
    # turntable, hatch lid behind, arm in front
    P.append(lathe([(0, z0 + .002), (.445, z0 + .002), (.452, z0 + .010), (.452, z0 + .026), (.440, z0 + .034), (0, z0 + .034)], 56 if hero else 14, "z", T).move(x0, 0, 0))
    P.append(lathe([(0, .034), (.330, .034), (.350, .042), (.350, .084), (.338, .096), (.306, .096), (.298, .086), (0, .086)], 52 if hero else 12, "z", T).move(x0 - .085, 0, z0))
    if hero:
        P += [cyl((x0 + .400 * math.cos(a), .400 * math.sin(a), z0 + .038), .011, .012, "z", 6, "Metal") for a in np.radians(np.arange(-52, 60, 13))]
        for a in (62, 118, 242, 298):  # clamps of the lid
            P.append(bx(-.022, .022, .328, .372, .040, .108, T, .006).rot("z", a).move(x0 - .085, 0, z0))
        P.append(tube(bent([(x0 - .28, -.07, z0 + .088), (x0 - .28, -.07, z0 + .125), (x0 - .28, .07, z0 + .125), (x0 - .28, .07, z0 + .088)], .02, 4), .009, 8, "Metal"))
    P.append(flat(bevel(hull(sym([(-.06, .13, z0 + .03), (.17, .13, z0 + .03), (.21, .09, z0 + .085), (.21, .085, 2.60), (.02, .085, 2.60), (-.06, .12, z0 + .09)]), T), .006, 1), 20))
    P.append(cyl((.115, 0, 2.60), .105, .05, "z", n, T))
    P.append(bx(-.02, .26, -.13, .13, 2.615, 2.655))
    for s in (1, -1):  # cradle cheeks
        P.append(flat(bevel(prism(rpoly([(-.02, 2.64), (.25, 2.64), (.20, 2.90, .03), (.05, 2.90, .03)], 3), "y", *sorted((s * .066, s * .082)), T), .003, 1), 20))
    P.append(cyl((.125, 0, 2.862), .024, .25, "y", 14 if hero else 6, "Metal"))
    # the box on the left, with the lid, the belt and the round lamp in front
    P += [bx(-.13, .36, .100, .330, 2.590, 2.868), bx(-.14, .37, .092, .338, 2.868, 2.886, T, .005)]
    if hero:
        P += [bx(-.05, .28, .330, .338, 2.63, 2.83, T, .003), bx(.09, .14, .336, .346, 2.835, 2.88, "Metal", .003), tube(bent([(.06, .336, 2.66), (.06, .366, 2.66), (.17, .366, 2.66), (.17, .336, 2.66)], .015, 4), .007, 7, "Metal")]
        P.append(text("BLANKS / À BLANC", .034, .0008, "White", bold=.0006).rot("z", 180).move(.115, .3395, 2.735))
    P += [bx(.375, .535, .115, .305, 2.560, 2.835, T, .014), lathe([(0, -.03), (.050, -.03), (.052, .006), (.044, .010), (.040, -.004), (0, -.004)], n, "x", T).move(.543, .235, 2.770), sphere((.539, .235, 2.770), .041, 16 if hero else 6, "Lens", .42), cyl((.537, .235, 2.770), .036, .004, "x", n, "Drl")]
    P += [lathe([(0, -.02), (.028, -.02), (.030, .006), (.024, .009), (.021, -.002), (0, -.002)], n, "x", T).move(.543, .165, 2.655), cyl((.541, .165, 2.655), .021, .004, "x", n, "Gloss")]
    # sights and motors on the right
    P += [bx(-.04, .24, -.315, -.110, 2.585, 2.850, T, .012), bx(.26, .36, -.270, -.120, 2.60, 2.79, T, .010)]
    for z, r in ((2.775, .040), (2.665, .052)):
        P += [lathe([(0, -.03), (r + .010, -.03), (r + .012, .006), (r + .004, .010), (r, -.004), (0, -.004)], n, "x", T).move(.250, -.215, z), sphere((.246, -.215, z), r, 14 if hero else 6, "Gloss", .30)]
    P += [cyl((-.185, -.190, 2.790), .066, .27, "x", n, T), cyl((-.325, -.190, 2.790), .056, .014, "x", n, "Metal"), lathe([(.066, -.012), (.074, -.012), (.074, .012), (.066, .012)], n, "x", T).move(-.10, -.190, 2.790)]
    if hero:
        P += [tube(bsp([(-.10, -.24, 2.72), (-.17, -.26, 2.62), (-.15, -.20, 2.50), (-.04, -.12, 2.475)], 16), .011, 8, "Rubber"), tube(bsp([(-.12, .20, 2.62), (-.20, .18, 2.60), (-.20, .10, 2.52), (-.06, .06, 2.48)], 16), .009, 8, "Rubber")]
    # receiver, top cover, jacket, barrel, bell
    P += [bx(-.27, .37, -.050, .050, 2.862, 2.985, "Rim2", .006), flat(bevel(hull(sym([(-.18, .046, 2.985), (.33, .046, 2.985), (.31, .040, 3.012), (.10, .040, 3.022), (-.16, .040, 3.010)]), "Rim2"), .003, 1), 20), bx(-.02, .16, .046, .135, 2.880, 2.925, "Rim2", .006), bx(.00, .14, -.130, -.046, 2.890, 2.930, "Rim2", .006)]
    P.append(lathe([(0, .35), (.046, .35), (.046, .395), (.038, .40), (.038, .655), (.044, .660), (.044, .690), (.030, .700), (0, .700)], n, "x", "Rim2").move(0, 0, 2.925))
    P.append(lathe([(0, .68), (.026, .68), (.0245, .90), (.0205, 1.28), (.0205, 1.30), (.029, 1.305), (.031, 1.385), (.027, 1.395), (.017, 1.395), (.016, 1.34), (0, 1.34)], 20 if hero else 6, "x", "Rim2").move(0, 0, 2.925))
    P.append(lathe([(.0315, 1.318), (.0335, 1.322), (.0335, 1.366), (.0315, 1.370), (.028, 1.36), (.028, 1.33)], 20 if hero else 6, "x", "Accent").move(0, 0, 2.925))
    P.append(tube(bent([(.20, 0, 3.010), (.20, 0, 3.052), (.02, 0, 3.052), (.02, 0, 3.012)], .02, 4), .0085, nt, "Rim2"))
    if hero:
        for k in range(5):
            for a in range(0, 360, 60):
                P.append(cyl((.43 + k * .046, 0, .0365), .0085, .006, "z", 8, "Gap").rot("x", a + 30 * (k % 2)).move(0, 0, 2.925))
        P += [bx(.34, .36, -.010, .010, 3.005, 3.045, "Rim2", .003), bx(-.10, -.07, -.022, .022, 3.010, 3.034, "Rim2", .003)]
        P += [bx(.02 + .031 * k, .044 + .031 * k, .060, .128, 2.924, 2.934, "Brass", .002) for k in range(4)]
    # grips and back plate
    P += [bx(-.300, -.268, -.062, .062, 2.850, 2.990, "Rim2", .005)]
    for s in (1, -1):
        P.append(tube(bent([(-.29, s * .050, 2.975), (-.375, s * .058, 2.975), (-.375, s * .058, 2.865), (-.29, s * .050, 2.865)], .02, 4), .0115, nt, "Rim2"))
    return join(*P) if False else P


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.022, .023, .024), .1, .60, 0, {}), "Paint2": ((.020, .021, .022), .1, .62, 0, {}), "Trim": ((.012, .012, .013), .2, .52, 0, {}), "Mesh": ((.014, .014, .015), .3, .48, 0, {}), "Rim": ((.016, .016, .017), .4, .48, 0, {}),
              "Rim2": ((.013, .013, .014), .5, .42, 0, {}), "Metal": ((.11, .112, .118), .9, .42, 0, {}), "Seat": (.040, .042, .036), "Accent": (.022, .022, .024), "Glass": ((.018, .050, .058), 0, .02, 0, {"alpha": .62})}
    n = 40 if hero else 12; nt = 12 if hero else 5
    # ------------------------------------------------------------ the armour, one plane at a time
    main = flat(skin([ring([(-2.50, 0, .92), (-2.50, .86, .92), (-2.56, .975, .965), (-2.635, 1.045, 1.37), (-2.575, .985, 1.715), (-2.575, 0, 1.715)]),
                      ring([(-1.62, 0, .80), (-1.62, .90, .80), (-1.62, 1.00, .80), (-1.62, 1.08, 1.36), (-1.62, 1.02, 1.70), (-1.62, 0, 1.70)]),
                      ring([(1.00, 0, .80), (1.00, .90, .80), (1.02, 1.00, .80), (1.04, 1.08, 1.36), (1.02, 1.02, 1.70), (1.165, 0, 1.70)])], "Paint"))
    cab = hull(sym([(1.16, .80, 1.695), (1.02, 1.02, 1.695), (.66, .82, 2.24), (.78, .631, 2.24), (.62, .56, 2.38), (.53, .68, 2.38), (-1.07, .68, 2.38), (-1.16, .82, 2.24), (-1.625, 1.02, 1.695), (1.26, .855, 1.55), (1.02, 1.03, 1.55), (-1.625, 1.03, 1.55)]))
    clip = flat(skin([ring([(.98, 0, .84), (.98, .72, .84), (.98, .98, .84), (.98, 1.070, 1.33), (.98, 1.040, 1.59), (.98, .62, 1.725), (.98, 0, 1.725)]),
                      ring([(2.10, 0, .96), (2.10, .72, .96), (2.10, .985, .98), (2.14, 1.062, 1.22), (2.16, 1.015, 1.405), (2.16, .54, 1.580), (2.16, 0, 1.580)]),
                      ring([(2.50, 0, 1.00), (2.50, .60, 1.00), (2.59, .775, 1.03), (2.585, .800, 1.215), (2.515, .755, 1.385), (2.445, .54, 1.500), (2.445, 0, 1.500)])], "Paint"))
    G0, G1, V1 = (2.705, 1.030), (2.565, 1.520), (2.080, 1.672)  # the grille leans back, then the louvres, then the bonnet
    nose = hull(sym([(G0[0], .47, G0[1]), (G1[0], .47, G1[1]), (V1[0], .465, V1[1]), (1.62, .52, 1.728), (1.06, .655, 1.775), (1.06, .655, 1.30), (2.30, .47, 1.00)]))
    body = union(main, cab, clip, nose)
    # ---- what is hollow: the cell for four people, the bed, the four wells
    cell = flat(skin([ring([(-1.40, 0, 1.0), (-1.40, .90, 1.0), (-1.40, .985, 1.36), (-1.40, .925, 1.70), (-1.06, .745, 2.19), (-1.02, .55, 2.305), (-1.02, 0, 2.305)]),
                      ring([(.98, 0, 1.0), (.98, .90, 1.0), (.97, .985, 1.36), (.94, .925, 1.70), (.60, .745, 2.19), (.58, .52, 2.300), (.62, 0, 2.300)])], "Interior"))
    bed = flat(bevel(box(-2.110, 0, 2.17, .830, 1.76, 1.90, "Trim"), .02, 1))
    body = cut(body, cell, bed)
    FC, RC = [(-.65, .76), (-.24, 1.18), (.40, 1.155), (.735, .985)], [(.65, .76), (.24, 1.18), (-.34, 1.18), (-.62, .90)]
    for x0, C, y0 in ((FX, FC, .50), (RX, RC, .60)):
        o = np.array([(x0 + a * 1.045, .49 + (b - .49) * 1.06) for a, b in C]); o = np.vstack([[(o[0][0] - (o[1][0] - o[0][0]) * .6, .30)], o, [(o[-1][0] + .06 * np.sign(o[-1][0] - x0), .30)]])
        w = prism(o, "y", y0, 1.5, "Liner"); body = cut(body, w, w.flipy())
    # ------------------------------------------------------------ openings
    WF = rpoly([(.885, 1.765, .02), (.655, 2.105, .02), (.200, 2.105, .02), (.200, 1.850, .02)], 3)
    WR = rpoly([(-.080, 1.795, .02), (-.080, 2.105, .02), (-.690, 2.105, .02), (-.755, 1.880, .02)], 3)
    WS = rpoly([(-.735, 1.805, .03), (-.590, 2.170, .03), (.590, 2.170, .03), (.735, 1.805, .03)], 3)
    WB_ = rpoly([(-.42, 1.90, .02), (-.42, 2.09, .02), (.42, 2.09, .02), (.42, 1.90, .02)], 3)
    for o in (WF, WR):
        w = prism(o, "y", .5, 1.4, "Trim"); body = cut(body, w, w.flipy())
    body = cut(body, prism(WS, "x", .30, 1.6, "Trim"), prism(WB_, "x", -1.7, -.9, "Trim"))
    # glass, two fingers thick and the colour of a bottle
    sh = lambda d: hull(sym([(1.16 + d, .80, 1.695), (1.02, 1.02 + d, 1.695), (.66, .82 + d, 2.24), (.78 + d, .631, 2.24), (-1.16 - d, .82 + d, 2.24), (-1.625 - d, 1.02 + d, 1.695)]), "Glass")
    gl = sh(-.016)
    for o, ax, lo, hi, k, s in ((WF, "y", .5, 1.4, 1, 1), (WR, "y", .5, 1.4, 1, 1), (WS, "x", .30, 1.6, 0, 1), (WB_, "x", -1.7, -.9, 0, -1)):
        g = inter(prism(o, ax, lo, hi, "Glass"), gl); g = g.keep(g.fnormals()[:, k] * s > .35); g.ang = 9; (c.add2 if ax == "y" else c.add)(g)
    # ---- gaps round the doors, and the shut line of the bonnet
    FD = [(.800, .845), (1.000, 1.110), (1.000, 1.690), (.668, 2.200), (.075, 2.200), (.075, .845)]
    RD = [(.030, .845), (.030, 2.200), (-.830, 2.200), (-.830, 1.020), (-.800, .845)]
    core = flank(-.022).mat("Gap")
    if hero:
        for o in (FD, RD):
            g = cut(ring_prism(np.array(o), .012, "y", .55, 1.4), core); body = cut(body, g, g.flipy())
        for s in (1, -1):
            body = cut(body, hull([(1.22, s * .690, 1.80), (1.22, s * .702, 1.80), (1.22, s * .702, 1.665), (1.22, s * .690, 1.665), (2.46, s * .500, 1.60), (2.46, s * .512, 1.60), (2.46, s * .512, 1.468), (2.46, s * .500, 1.468)], "Gap"))
    # ---- headlamps, deep in their own embrasures
    for s in (1, -1):
        pk = hull([(2.75, s * .520, 1.050), (2.75, s * .520, 1.375), (2.75, s * .985, 1.050), (2.75, s * .960, 1.330), (2.385, s * .560, 1.085), (2.385, s * .560, 1.310), (2.385, s * .800, 1.095), (2.385, s * .790, 1.300)], "Trim"); body = cut(body, pk)
    body = flat(body); c.add(*split_multi(body, []))
    for s in (1, -1):
        c.add(round_lamp(.080, hero, "Metal", "Head", .30, .010, .05).move(2.420, s * .655, 1.200), cyl((2.366, s * .655, 1.200), .102, .05, "x", n, "Trim"), cyl((2.402, s * .775, 1.255), .026, .05, "x", 18 if hero else 6, "Trim"), sphere((2.427, s * .775, 1.255), .021, 12 if hero else 6, "Amber", .5))
    # ------------------------------------------------------------ plates and frames on the doors
    BO = -.016
    for o, inner, rv in ((FD, WF, 1), (RD, WR, 1)):
        o = np.array(o); c.add2(lay(offset(o, BO), .018, hole=offset(o, BO - .052), ch=.012))
        c.add2(lay(offset(inner, .058), .024, hole=offset(inner, .004)))
        c.add2(rivets(along(np.vstack([offset(o, BO - .068), offset(o, BO - .068)[:1]]), .115), hero=hero), rivets(along(np.vstack([offset(inner, .031), offset(inner, .031)[:1]]), .12), .0075, .046, hero=hero))
    up1, up2 = rpoly([(.925, 1.405), (.925, 1.640), (.905, 1.665), (.150, 1.742), (.150, 1.405)], 1), rpoly([(-.045, 1.405), (-.045, 1.695), (-.755, 1.775), (-.755, 1.405)], 1)
    lo1, lo2 = [(.915, 1.310), (.150, 1.310), (.150, .985), (.560, .915), (.780, .985), (.915, 1.135)], [(-.045, 1.310), (-.755, 1.310), (-.755, 1.060), (-.560, .930), (-.045, .985)]
    for o in (up1, up2, lo1, lo2):
        c.add2(lay(np.array(o), .017, ch=.015))
    for x in (.215, -.690):  # latch in a slot
        o = rect(x - .030, x + .030, 1.470, 1.610, .006); c.add2(lay(offset(o, .012), .025, hole=o, ch=.005), lay(o, .0175, "Gap", ch=0))
        c.add2(bevel(box(x + .006, Y(1.54) + .021, 1.540, .022, .014, .100, "Metal"), .004, 1).rot("x", 10, (x, Y(1.54), 1.54)))
    if hero:  # hinges stand out at the front of each door
        for x in (1.004, .053):
            for z in (1.02, 1.60) if x < .5 else (1.22, 1.62):
                c.add2(cyl((x, Y(z) + .012, z), .016, .085, "z", 12, "Paint"), cyl((x, Y(z) + .012, z), .009, .100, "z", 8, "Metal"))
    # blank plate behind the doors, where a third window was considered and declined
    BP = rpoly([(-.890, 1.735), (-.890, 2.165), (-1.075, 2.165), (-1.440, 1.735)], 1); c.add2(lay(BP, .014, hole=offset(BP, -.036)), lay(offset(BP, -.050), .010))
    c.add2(rivets(along(np.vstack([offset(BP, -.018), offset(BP, -.018)[:1]]), .115), .0075, .034, hero=hero))
    c.add2(rivets([(x, 1.665) for x in np.arange(-2.44, -.92, .125)] + [(-.865, z) for z in np.arange(1.0, 1.66, .11)] + [(x, 2.215) for x in np.arange(-1.08, .62, .11)] + [(.053, z) for z in np.arange(1.10, 1.56, .115)], hero=hero))
    # ---- bed: a handle in a slot, the rail, the lining
    o = rect(-2.455, -2.215, 1.530, 1.600, .02); g = lambda x, z: Y(z) - .030 * np.clip((-1.62 - x) / .95, 0, 1)
    c.add2(tube(bent([(-2.23, g(-2.23, 1.565) - .01, 1.565), (-2.23, g(-2.23, 1.565) + .040, 1.565), (-2.44, g(-2.44, 1.565) + .040, 1.565), (-2.44, g(-2.44, 1.565) - .01, 1.565)], .025), .0135, nt, "Trim"))
    c.add(box(-2.110, 0, 1.232, .820, 1.74, .024, "Trim", 0), tread(frame((-2.52, -.86, 1.244), (1, 0, 0), (0, 1, 0)), .02, .80, .03, 1.69, .075, .005, "Trim") if hero else None)
    # ------------------------------------------------------------ arches
    FA, RA = [(-.865, .765), (-.315, 1.440), (.445, 1.350), (.895, 1.060)], [(.865, .765), (.325, 1.440), (-.385, 1.430), (-.800, 1.010)]
    c.add2(arch(FX, FA, FC, [.985, 1.050, 1.030, .900], 1.190, hero), arch(RX, RA, RC, [.985, 1.055, 1.045, .985], 1.190, hero))
    # ---- sill: a step wide enough for a boot with a snowshoe on it
    c.add2(flat(bevel(hull([(.86, .78, .660), (.86, .78, .800), (.86, 1.035, .800), (.86, 1.075, .765), (.86, 1.060, .690), (.86, 1.020, .660), (-.82, .78, .660), (-.82, .78, .800), (-.82, 1.035, .800), (-.82, 1.075, .765), (-.82, 1.060, .690), (-.82, 1.020, .660)], "Paint"), .008, 1)))
    c.add2(flat(bevel(hull([(x, y, z) for x in (.80, -.76) for y, z in ((1.00, .815), (1.030, .815), (1.030, .790), (.98, .790))], "Paint"), .004, 1)))
    # ------------------------------------------------------------ nose: studs, louvres, bonnet
    F = frame((G0[0], 0, G0[1]), (0, 1, 0), (G1[0] - G0[0], 0, G1[1] - G0[1])); hg = math.hypot(G1[0] - G0[0], G1[1] - G0[1]); V = frame((G1[0], 0, G1[1]), (0, 1, 0), (V1[0] - G1[0], 0, V1[1] - G1[1])); hv = math.hypot(V1[0] - G1[0], V1[1] - G1[1])
    slab = lambda P, a0, a1, b0, b1, h, m, h0=-.01: flat(bevel(hull([P(a, b, q) for a in (a0, a1) for b in (b0, b1) for q in (h0, h)], m), .006, 1))
    c.add(slab(F, -.425, .425, .035, hg - .025, .004, "Gap"), slab(V, -.425, .425, .045, hv - .075, .004, "Gap"))
    c.add(studs(F, -.415, .415, .045, hg - .035, 9 if hero else 5, 7 if hero else 4, .042), studs(V, -.415, .415, .055, hv - .085, 9 if hero else 5, 5 if hero else 3, .034, lean=.62))
    for P, h in ((F, hg), (V, hv)):
        for s in (1, -1):
            c.add(slab(P, s * .428, s * .468, .010, h - .010, .020, "Paint"))
        c.add(slab(P, -.468, .468, .006, .036, .018, "Paint"))
    c.add(slab(F, -.468, .468, hg - .030, hg - .002, .018, "Paint"), slab(V, -.468, .468, hv - .074, hv - .006, .020, "Paint"))
    H = lambda x: float(np.interp(x, [1.06, 1.62, V1[0]], [1.775, 1.728, V1[1]]))  # the raised middle of the bonnet
    c.add(hull(sym([(1.20, .43, H(1.20) - .01), (1.99, .28, H(1.99) - .01), (1.62, .36, H(1.62) - .01), (1.24, .385, H(1.24) + .024), (1.60, .325, H(1.60) + .026), (1.93, .250, H(1.93) + .022)])))
    if hero:
        for s in (1, -1):
            for k in range(6):  # louvres that let the heat out and keep the weather in
                x = 1.32 + k * .070; z = H(x) + .024; c.add(hull([(x, s * .07, z - .004), (x + .046, s * .07, z - .004), (x, s * .27, z - .004), (x + .046, s * .27, z - .004), (x + .004, s * .08, z + .017), (x + .004, s * .26, z + .017)], "Paint"), box(x - .003, s * .17, z + .006, .004, .17, .012, "Gap", 0))
    hs = lambda x, y: float(np.interp(y, [np.interp(x, [.98, 2.16], [.62, .54]), np.interp(x, [.98, 2.16], [1.040, 1.015])], [np.interp(x, [.98, 2.16], [1.725, 1.580]), np.interp(x, [.98, 2.16], [1.590, 1.405])]))
    for x in (1.345, 1.835):  # grab handles, two a side, so four people can stop it sliding while it is dug out
        for s in (1, -1):
            y = s * .800; a, b = x - .150, x + .150; za, zb = hs(a, .8), hs(b, .8); c.add(tube(bent([(a, y, za - .01), (a, y + s * .012, za + .052), (b, y + s * .012, zb + .052), (b, y, zb - .01)], .035), .0155, nt, "Trim"))
            c.add(*[flat(bevel(hull([(q + i * .040, s * (.8 + j * .030), hs(q + i * .040, .8 + j * .030) + k) for i in (-1, 1) for j in (-1, 1) for k in (-.006, .006)], "Trim"), .003, 1)) for q in (a - .010, b + .010)])
    # ---- over the windscreen: a brow with six clear lamps in it
    br = frame((.78, 0, 2.24), (0, 1, 0), (-.16, 0, .14)); c.add(slab(br, -.50, .50, .035, .180, .012, "Trim"))
    for y in (-.405, -.245, -.085, .085, .245, .405):
        c.add(slab(br, y - .062, y + .062, .070, .145, .020, "Drl", 0), None)
        if hero:
            c.add(slab(br, y - .070, y + .070, .056, .066, .030, "Trim", 0), slab(br, y - .070, y + .070, .149, .159, .030, "Trim", 0))
    wf = frame((1.16, 0, 1.695), (0, 1, 0), (-.38, 0, .545)); T0 = lambda o: np.array([(y, (z - 1.695) / math.cos(math.atan2(.38, .545))) for y, z in o]); w1, w0 = T0(offset(WS, .040)), T0(offset(WS, .002))
    fr = cut(prism(w1, "z", -.012, .018, "Paint"), prism(w0, "z", -.1, .1, "Paint")); fr = bevel(fr, .010, 1, 25); fr.V = np.array([wf(a, b, h) for a, b, h in fr.V]); c.add(flat(fr))
    bf = frame((-1.16, 0, 2.24), (0, -1, 0), (.465, 0, .545)); TB = lambda o: np.array([(-y, (z - 2.24) / math.cos(math.atan2(.465, .545))) for y, z in o])
    fr = cut(prism(TB(offset(WB_, .045)), "z", -.012, .016, "Paint"), prism(TB(offset(WB_, .002)), "z", -.1, .1, "Paint")); fr = bevel(fr, .009, 1, 25); fr.V = np.array([bf(a, b, h) for a, b, h in fr.V]); c.add(flat(fr))
    for s in (1, -1):
        c.add(flat(bevel(hull([bf(s * a, b, h) for a, b in ((.56, -.06), (.62, -.06), (.70, -.60), (.76, -.60)) for h in (-.01, .012)], "Paint"), .008, 1)))
    if hero:
        for y0, s in ((-.30, 1), (.34, 1)):  # wipers
            c.add(tube([wf(y0, .075, .02), wf(y0 + .02, .10, .035), wf(y0 + .12, .32, .026)], .007, 7, "Trim"), tube([wf(y0 - .12, .16, .014), wf(y0 + .12, .32, .017), wf(y0 + .30, .44, .014)], .0055, 6, "Rubber"), cyl(tuple(wf(y0, .075, .01)), .016, .03, "x", 12, "Trim"))
    for s in (1, -1):  # ears at the pillars and one eye on the roof: it is flown in, when the road is under the snow
        e = cut(prism(rpoly([(-.03, -.050), (-.03, .050), (.060, .040, .04), (.060, -.040, .04)], 5), "y", -.011, .011, "Trim"), cyl((.026, 0, 0), .020, .1, "y", 18 if hero else 8, "Trim")); c.add(flat(bevel(e, .003, 1, 50), 20).rot("x", 90).rot("y", -20).rot("z", 40 * s).move(.845, s * .800, 2.045))
    ey = lambda: flat(bevel(cut(prism(rpoly([(-.115, -.01), (.115, -.01), (.040, .125, .045), (-.040, .125, .045)], 5), "y", -.013, .013, "Paint"), cyl((0, 0, .078), .026, .1, "y", 20 if hero else 8, "Paint")), .003, 1, 50), 20)
    c.add(ey().move(-.965, .34, 2.38), ey().move(-.965, -.34, 2.38))
    # ------------------------------------------------------------ tubes: from the bumper to the bed without letting go
    for s in (1, -1):
        c.add(tube(bent([(2.800, s * .505, .930), (2.795, s * .505, 1.080), (2.620, s * .505, 1.600), (.660, s * .690, 2.432), (-1.095, s * .705, 2.432), (-1.700, s * .930, 1.815), (-2.520, s * .905, 1.815), (-2.545, s * .905, 1.700)], .10), .0325, nt + 4 if hero else 6, "Trim"))
        for p in ((.545, .688, 2.388), (-.36, .697, 2.388), (-1.02, .703, 2.388), (-1.85, .925, 1.745), (-2.30, .912, 1.745)):
            c.add(cyl((p[0], s * p[1], p[2] + .008), .020, .075, "z", 10 if hero else 5, "Trim"), cyl((p[0], s * p[1], p[2] - .004 if p[2] > 2 else p[2] - .030), .036, .014, "z", 14 if hero else 6, "Trim"))
        # rail along the edge of the roof
        yr = lambda z: Y(z); c.add(tube(bent([(.340, s * (Y(2.255) - .01), 2.255), (.340, s * (Y(2.255) + .062), 2.285), (-.985, s * (Y(2.255) + .062), 2.285), (-.985, s * (Y(2.255) - .01), 2.255)], .045), .0190, nt, "Trim"))
        c.add(tube([(-.32, s * (Y(2.255) - .02), 2.250), (-.32, s * (Y(2.255) + .062), 2.285)], .012, 8 if hero else 5, "Trim"))
    for z, t in ((1.170, .029), (1.560, .029)):
        x = float(np.interp(z, [1.080, 1.600], [2.795, 2.620])); c.add(tube([(x, -.505, z), (x, 0, z), (x, .505, z)], t, nt + 2, "Trim"))
    # ------------------------------------------------------------ front bumper, winch, hooks
    c.add(flat(bevel(hull(sym([(2.66, .500, .985), (2.900, .500, .955), (2.925, .490, .860), (2.880, .470, .715), (2.66, .470, .690)]), "Paint2"), .010, 1)).__class__(*(lambda p: (p.V, p.T, p.M))(cut(flat(bevel(hull(sym([(2.60, .500, .985), (2.900, .500, .955), (2.925, .490, .860), (2.880, .470, .715), (2.60, .470, .690)]), "Paint2"), .010, 1)), box(2.86, 0, .925, .260, .560, .150, "Gap"), box(2.95, 0, .800, .10, .340, .060, "Gap"))), ang=9))
    c.add(cyl((2.835, 0, .915), .030, .55, "y", 16 if hero else 8, "Metal"))
    if hero:  # cable on the drum
        c.add(tube([(2.835 + .044 * math.cos(t), -.150 + .300 * t / (28 * math.pi), .915 + .044 * math.sin(t)) for t in np.linspace(0, 28 * math.pi, 14 * 16)], .0105, 6, "Metal"))
        c.add(*[cyl((2.835, y, .915), .066, .012, "y", 24, "Trim") for y in (-.172, .172)], flat(bevel(box(2.835, .230, .918, .13, .090, .125, "Trim"), .012, 2), 25), flat(bevel(box(2.835, -.230, .918, .12, .080, .115, "Trim"), .010, 2), 25))
        c.add(tube(bsp([(2.880, .05, .915), (2.925, .02, .875), (2.945, 0, .815), (2.985, -.01, .790)], 12), .009, 7, "Metal"))
    c.add(flat(bevel(box(2.928, 0, .800, .022, .400, .095, "Trim"), .006, 1), 20), cyl((2.944, 0, .818), .012, .26, "y", 10 if hero else 5, "Metal"), cyl((2.944, 0, .782), .012, .26, "y", 10 if hero else 5, "Metal"))
    c.add(tube(bsp([(2.960, -.01, .800), (2.995, -.010, .790), (3.000, -.010, .735), (2.965, -.010, .722), (2.955, -.010, .748)], 12 if hero else 5), .0105, nt, "Metal"))
    for s in (1, -1):
        c.add(flat(bevel(hull([(2.89, s * q, z) for q in (.375, .415) for z in (.80, .905)] + [(2.975, s * q, z) for q in (.375, .415) for z in (.825, .880)], "Paint2"), .005, 1)), shackle(hero, 1.25).move(2.968, s * .395, .880))
        c.add(flat(bevel(hull([(2.84, s * q, z) for q in (.360, .400) for z in (.700, .760)] + [(2.935, s * q, z) for q in (.360, .400) for z in (.700, .740)], "Paint2"), .005, 1)))
        # wings of the bumper, plated so they can be stood on
        a, b = (2.895, .505), (2.640, 1.080); w = [(a[0], s * a[1], .960), (a[0] + .010, s * a[1], .860), (a[0] - .030, s * a[1], .730), (b[0], s * b[1], .950), (b[0] + .010, s * b[1], .870), (b[0] - .060, s * b[1], .775), (2.60, s * .505, .960), (2.60, s * .505, .73), (2.46, s * 1.060, .950), (2.46, s * 1.050, .790)]
        c.add(flat(bevel(hull(w, "Paint2"), .008, 1)))
        if hero:
            d = np.array([b[0] - a[0], s * (b[1] - a[1]), 0]); l = np.linalg.norm(d); P = frame((a[0] + .012, s * a[1], .860), d, (-.012, 0, .10)) if s > 0 else frame((b[0] + .010, s * b[1], .872), -d, (-.012, 0, .10))
            Q = frame((a[0] + .004, s * a[1], .742), d, (.040, 0, .122)) if s > 0 else frame((b[0] - .050, s * b[1], .785), -d, (.050, 0, .092)); c.add(tread(P, .05, l - .05, .008, .085, .045), tread(Q, .05, l - .05, .010, .100, .045))
            c.add(tread(frame((2.60, s * .52 if s > 0 else -1.02, .958), (1, 0, 0), (0, 1, 0)), .02, .13, .02, .47, .05, .004) if False else None)
        c.add(cyl((2.735, s * .955, .905), .030, .03, "x", 18 if hero else 6, "Trim").rot("z", 24 * s, (2.735, s * .955, .905)), sphere((2.752, s * .962, .905), .024, 12 if hero else 6, "Amber", .5))
    # belly plate under the nose
    c.add(flat(bevel(hull(sym([(2.84, .430, .700), (2.84, .430, .680), (2.250, .360, .430), (2.250, .360, .455), (1.98, .340, .430), (1.98, .340, .455)]), "Trim"), .004, 1)))
    # ------------------------------------------------------------ tail
    TG = rpoly([(-.80, 1.110, .02), (-.80, 1.680, .02), (.80, 1.680, .02), (.80, 1.110, .02)], 2); tx = lambda z: float(np.interp(z, [.965, 1.37, 1.715], [-2.56, -2.635, -2.575]))
    tp = lambda y0, y1, z0, z1, h, m="Paint", e=.012: flat(hull([(tx(z) + .012, y, z) for y in (y0, y1) for z in (z0, z1)] + [(tx(z) - h, y, z) for y in (y0 + e, y1 - e) for z in (z0 + e, z1 - e)], m))
    for q in ((-.80, .80, 1.625, 1.690), (-.80, .80, 1.110, 1.165), (-.80, -.740, 1.165, 1.365), (.740, .80, 1.165, 1.365), (-.80, -.740, 1.375, 1.625), (.740, .80, 1.375, 1.625)):
        c.add(tp(*q, .016))
    c.add(tp(-.70, .70, 1.400, 1.600, .010), tp(-.70, -.06 - .24, 1.190, 1.345, .010), tp(.30, .70, 1.190, 1.345, .010))
    c.add(plate(0, 0, False, .42, .125, "Trim").rot("y", 10).move(tx(1.265) - .006, 0, 1.265))
    c.add(flat(bevel(box(tx(1.53) - .020, 0, 1.655, .030, .16, .030, "Metal"), .005, 1), 20))
    for s in (1, -1):
        c.add(flat(bevel(cut(hull([(tx(z) + .02, s * y, z) for y in (.825, 1.015) for z in (1.130, 1.560)] + [(tx(z) - .030, s * y, z) for y in (.840, .985) for z in (1.150, 1.540)], "Paint2"), *[cyl((-2.68, s * .910, z), .058, .12, "x", 24 if hero else 8, "Trim") for z in (1.440, 1.250)]), .004, 1, 50)))
        for z, m, r in ((1.440, "Tail", .048), (1.250, "Amber", .040)):
            c.add(cyl((tx(z) - .008, s * .910, z), .056, .02, "x", 24 if hero else 8, "Trim"), sphere((tx(z) - .014, s * .910, z), r, 18 if hero else 7, m, .42))
        # steps, with something to grip in front of a boot
        w = [(-2.52, s * .30, .930), (-2.52, s * .30, 1.075), (-2.52, s * 1.020, 1.075), (-2.52, s * 1.010, .930), (-2.860, s * .30, 1.075), (-2.885, s * .30, 1.045), (-2.840, s * .30, .930), (-2.800, s * 1.055, 1.075), (-2.825, s * 1.060, 1.045), (-2.780, s * 1.030, .930)]
        c.add(flat(bevel(hull(w, "Paint2"), .007, 1)))
        if hero:
            y0 = .33 if s > 0 else -1.03; c.add(tread(frame((-2.815, y0, 1.075), (1, 0, 0), (0, 1, 0)), .0, .19, .0, .70, .052))
            a, b = np.array([-2.840, s * .30, .930]), np.array([-2.780, s * 1.030, .930]); a, b = (b, a) if s > 0 else (a, b)
            P = frame(a, b - a, (-.044, 0, .115)); c.add(tread(P, .03, .70, .010, .110, .050))
        c.add(flat(bevel(hull([(-2.52, s * q, z) for q in (.205, .245) for z in (.88, 1.04)] + [(-2.755, s * q, z) for q in (.205, .245) for z in (.925, 1.00)], "Paint2"), .005, 1)), shackle(hero, 1.25).move(-2.735, s * .225, .990))
        c.add(tube(bsp([(-2.60, s * .52, .935), (-2.63, s * .52, .895), (-2.665, s * .52, .850), (-2.640, s * .52, .815), (-2.605, s * .52, .835)], 11 if hero else 5), .012, nt, "Metal"))
    c.add(flat(bevel(box(-2.50, 0, .960, .16, .60, .100, "Paint2"), .008, 1)), cyl((-2.66, 0, .955), .030, .20, "x", 16 if hero else 7, "Metal"), tube([(-2.745 - .034 * math.cos(t), 0, .955 + .034 * math.sin(t)) for t in np.linspace(math.radians(-150), math.radians(150), 14 if hero else 6)], .012, nt, "Metal"), sphere((tx(1.05) - .010, 0, 1.045), .020, 10 if hero else 6, "Reverse", .5))
    # ------------------------------------------------------------ below: rails, axles, springs, shafts, tank
    c.add2(box(.03, .360, .700, 5.05, .090, .150, "Trim", 0), cyl((2.44, .390, .860), .03, .28, "x", 8, "Trim"))
    for x in (2.36, 1.10, .2, -.85, -2.30):
        c.add(box(x, 0, .700, .080, .72, .100, "Trim", 0))
    for x, d in ((FX, 1), (RX, -1)):
        yd = -.10 if d > 0 else 0
        c.add(tube([(x, -.80, R), (x, 0, R), (x, .80, R)], .048, nt, "Trim"), sphere((x, yd, R), .155, 20 if hero else 8, "Trim", .95, .80, 1), lathe([(0, -.15), (.110, -.15), (.128, -.135), (.128, -.115), (.05, -.10), (0, -.10)], 20 if hero else 8, "x", "Trim").scale(d, 1, 1).move(x, yd, R))
        c.add(tube([(x - d * .15, yd, R + .02), (x - d * .7, yd * .6, .60), (0.02 + d * .20, 0, .64)], .034, nt, "Metal"))
        for s in (1, -1):
            c.add(cyl((x, s * .755, R), .135, .07, "y", 20 if hero else 8, "Trim"), cyl((x, s * .60, R + .075), .060, .03, "z", 14 if hero else 6, "Trim"))
            if hero:
                h0, h1 = R + .085, .945; t = np.linspace(0, 1, 100); c.add(tube([(x + .068 * math.cos(q * 11 * math.pi), s * .570 + .068 * math.sin(q * 11 * math.pi), h0 + (h1 - h0) * q) for q in t], .0115, 6, "Metal"))
            else:
                c.add(cyl((x, s * .570, .76), .070, .37, "z", 7, "Trim"))
            c.add(tube([(x - d * .16, s * .640, R - .02), (x - d * .20, s * .600, 1.02)], .034, nt, "Trim"), tube([(x - d * .185, s * .615, .78), (x - d * .20, s * .600, 1.02)], .026, nt, "Metal"))
            c.add(tube([(x, s * .480, R - .06), (x - d * .45, s * .430, .52), (x - d * .86, s * .390, .66)], .032, nt, "Trim"))
    c.add(tube([(FX + .26, -.66, R), (FX + .26, 0, R), (FX + .26, .66, R)], .020, nt, "Metal"), flat(bevel(box(.05, 0, .640, .42, .46, .22, "Trim"), .03, 2), 25), flat(bevel(box(-.55, -.60, .690, .60, .34, .24, "Trim"), .02, 1)), flat(bevel(box(.10, .62, .700, .80, .30, .20, "Trim"), .02, 1)))
    c.add(tube(bent([(.30, -.30, .62), (-.70, -.30, .60), (-1.05, -.52, .66), (-1.15, -.66, .92), (-2.10, -.70, .92), (-2.25, -.70, .74), (-2.55, -.72, .72)], .12), .034, nt, "Metal"), cyl((-2.553, -.72, .72), .027, .008, "x", 14 if hero else 6, "Gap"))
    # ------------------------------------------------------------ roof: ring, hatch, voice
    x0, _, z0 = TURN; c.add(lathe([(0, 2.372), (.500, 2.372), (.500, 2.398), (.478, 2.412), (.478, z0 - .004), (.455, z0), (0, z0)], 60 if hero else 14, "z", "Trim").move(x0, 0, 0))
    if hero:
        c.add(*[cyl((x0 + .490 * math.cos(a), .490 * math.sin(a), 2.402), .010, .014, "z", 6, "Metal") for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)])
        for s in (1, -1):  # seams of the roof
            c.add(flat(bevel(box(-.27, s * .575, 2.381, 1.50, .030, .010, "Paint"), .003, 1)))
        c.add(*[cyl((x, s * .575, 2.387), .0075, .006, "z", 6, "Paint", .004) for x in np.arange(-.98, .48, .115) for s in (1, -1)])
    c.add(tube([(-.90, -.52, 2.375), (-.90, -.52, 2.46)], .016, 8 if hero else 5, "Trim"), tube([(-.90, -.52, 2.44), (-.905, -.52, 2.70), (-.925, -.52, 3.00)], [.0045, .0035, .002], 5, "Trim"))
    c.add(flat(bevel(hull([(.30, y, 2.378) for y in (-.56, -.38)] + [(.10, y, 2.378) for y in (-.56, -.38)] + [(.33, y, 2.435) for y in (-.575, -.365)] + [(.33, y, 2.50) for y in (-.575, -.365)] + [(.12, y, 2.48) for y in (-.52, -.42)], "Trim"), .006, 1)), hull([(.332, y, z) for y in (-.560, -.380) for z in (2.447, 2.489)] + [(.328, y, z) for y in (-.560, -.380) for z in (2.447, 2.489)], "Gap"))  # the loudspeaker, which always goes first
    c.add(*gun(hero), node="spin_gun", pivot=TURN)
    # ------------------------------------------------------------ inside, as far as the windows allow
    d = flat(bevel(prism(rpoly([(.74, 1.30), (.70, 1.58, .03), (.78, 1.70, .04), (1.12, 1.72), (1.12, 1.30)], 3), "y", -.86, .86, "Interior"), .008, 1), 25); c.add(d, pt.steering(.60, .46, 1.60, .195, 32, hero, "Trim"))
    for y in (.38, .54):
        c.add(join(cyl((0, 0, 0), .050, .012, "x", 24 if hero else 8, "Metal"), cyl((-.004, 0, 0), .044, .008, "x", 24 if hero else 8, "Gloss")).move(.704, y, 1.625))
    c.add(box(-.20, 0, 1.02, 2.20, 1.72, .03, "Trim", 0), flat(bevel(box(.30, 0, 1.16, 1.0, .34, .28, "Interior"), .02, 1)))
    if hero:
        c.add(flat(bevel(box(.70, 0, 1.52, .05, .34, .20, "Trim"), .008, 1)), *[bevel(box(.672, -.12 + .06 * k, 1.555, .012, .030, .040, "Metal"), .004, 1) for k in range(5)], tube([(.28, -.02, 1.28), (.27, -.02, 1.44)], .010, 8, "Metal"), sphere((.27, -.02, 1.46), .026, 12, "Trim"))
        c.add(tube(bsp([(.71, -.30, 1.66), (.66, -.30, 1.60), (.67, -.28, 1.50), (.70, -.26, 1.46)], 12), .008, 6, "Rubber"), bevel(box(.690, -.30, 1.685, .040, .050, .075, "Trim"), .010, 2))  # the microphone
    for x, ys in ((.40, (.46, -.46)), (-.62, (.46, -.46))):
        for y in ys:
            c.add(pt.seat(x - .02, y, 1.105, "Seat", .96, hero=hero))
    c.add(pt.driver(.42, .46, 1.300, hero), node="driver")
    # ------------------------------------------------------------ what it says on it
    if hero:
        t = text("TREMBLAY-ROSS", .088, .003, "Metal", bold=.002).rot("z", -90); t.V[:, 0] += [tx(z + 1.525) - .010 for z in t.V[:, 2]]; c.add(t.move(0, 0, 1.525))
        t = text("PARDON", .066, .003, "Metal", bold=.002).rot("z", -90); c.add(t.move(tx(1.268) - .012, .50, 1.268))
        t = text("4 × 4", .054, .003, "Metal", bold=.002).rot("z", -90); c.add(t.move(tx(1.268) - .012, -.50, 1.268))
        for s in (1, -1):
            t = text("DANGER   DANGER", .030, .0010, "White", bold=.0008); t = t.rot("z", 180) if s > 0 else t; t.V[:, 1] += s * (1.060 + (t.V[:, 2] + .727 - .690) * .2 + .001); c.add(t.move(-.35, 0, .727))
    w, k = wheel(hero)
    for tag in "FR":
        c.add(w, node="wheel_" + tag); c.add(k, node="caliper_" + tag)
    return sober(c)
