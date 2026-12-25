"""Vossberg Ueberlaeufer '76: a wide-arched turbo coupe with its engine on the wrong side of the back axle."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.272
FX, RX = 1.136, -1.136
RF, RR = .306, .326
YF, YR = .785, .775          # wheel centres
AF, AR = .334, .354          # arch radii
META = dict(id="uberlaufer", len=4.32, w=1.88, h=1.26, mid=-.055, wb=WB, fine=True,
            axles=[dict(x=FX, y=YF, r=RF, w=.265, kit="F", steer=True), dict(x=RX, y=YR, r=RR, w=.330, kit="R")],
            exhaust=[[-2.20, .34, .235]], head=[[1.80, .600, .640]], tail=[[-2.10, .56, .610]], eye=[-.20, .36, 1.010])


def plan(x0, d, w, p=2.7, n=61):
    """Bumper line in plan, left end first, with outward normals."""
    t = np.linspace(-1, 1, n); t = np.sign(t) * (1 - (1 - np.abs(t)) ** 1.7); y = -t * w
    P = np.c_[x0 + d * (1 - np.abs(t) ** p) ** (1 / p), y]
    D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.c_[-D[:, 1], D[:, 0]]
    return P, N * (1 if d > 0 else -1)


def mesh_centre(r, y, th, n, hero):
    """Two layers of thin crossed spokes between a hub and a bolted ring, outer face at y."""
    st = 2 * math.pi / n; r0, r1 = r * .30, r * .93; out = []; w0, w1 = .0068, .0050
    dish = lambda q: y - .020 * (1 - q / r)
    for i in range(n):
        for s in (1, -1):
            a0 = i * st; a1 = a0 + s * st * 1.0; p, q = np.array([r0 * math.cos(a0), r0 * math.sin(a0)]), np.array([r1 * math.cos(a1), r1 * math.sin(a1)])
            m = 5 if hero else 2; ring = []
            for t in np.linspace(0, 1, m):
                c = p + (q - p) * t; d = (q - p) / np.linalg.norm(q - p); e = np.array([-d[1], d[0]]); w = w0 + (w1 - w0) * t; yy = dish(np.linalg.norm(c)); k = .0015 * s
                sec = [(-w, -th), (-w, -.004), (-w * .45, 0), (w * .45, 0), (w, -.004), (w, -th)] if hero else [(-w, -th), (-w * .6, 0), (w * .6, 0), (w, -th)]
                ring.append([(c[0] + e[0] * u, yy + v + k, c[1] + e[1] * u) for u, v in sec])
            out.append(skin(ring, "Rim"))
    N = 48 if hero else 16
    out.append(lathe([(r1 - .008, y - th - .004), (r + .004, y - th - .004), (r + .004, y - .001), (r1 - .004, y + .001), (r1 - .008, y - .004)], N, "y", "Rim"))
    out.append(lathe([(0, y - .055), (r0 + .012, y - .055), (r0 + .010, y - .020), (r0 * .82, y - .012), (0, y - .012)], N, "y", "Rim"))
    if hero:
        for i in range(n * 2):
            a = (i + .5) * st / 2; out.append(cyl((r * .985 * math.cos(a), y + .001, r * .985 * math.sin(a)), .0040, .006, "y", 6, "Metal"))
    out += [cyl((0, y - .004, 0), .030, .024, "y", 6, "Metal"), cyl((0, y + .010, 0), .021, .016, "y", 20 if hero else 8, "Trim")]
    return join(*out)


def wheel(R, W, hero, front):
    """Three-piece racing wheel: a deep polished dish with a small gold middle."""
    rim_r = .219; hw = W / 2; N = 72 if hero else 20; deep = .060 if front else .096; rc = .150
    t = pt.tyre(R, W, rim_r, hero, letters="GUTENTAG|ELSTER", tread="slick", ink="Cream")
    y1 = hw * .93 - deep
    dish = lathe([(rim_r - .006, -hw * .86), (rim_r + .006, -hw * .86), (rim_r + .006, hw * .84), (rim_r + .011, hw * .92), (rim_r + .003, hw * .96), (rim_r - .007, hw * .90), (rim_r - .012, hw * .70), (rim_r - .020, y1 + .022), (rc + .010, y1), (rc - .004, y1 - .004), (rc - .004, y1 - .020), (rim_r - .026, y1 - .006), (rim_r - .018, -hw * .6)], N, "y", "Rim2")
    d, c = pt.brake(rim_r, hero, .165, front); off = y1 - .075
    return join(t, dish, mesh_centre(rc, y1 + .010, .020, 16 if hero else 10, hero), d.move(0, off, 0)), c.move(0, off, 0)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.86, .86, .84), 0, .28, 1, {}), "Paint2": ((.016, .016, .018), 0, .45, .3, {}), "Rim": ((.62, .40, .10), .9, .30, .3, {}), "Rim2": ((.78, .78, .80), 1, .16, 0, {}), "Seat": (.016, .016, .018), "Accent": (.72, .03, .02), "Cream": (.85, .55, .03), "Caliper": (.10, .10, .11)}
    nu = (26, 104, 20) if hero else (8, 24, 6); ns, nc = (5, 7) if hero else (2, 2); n = 40 if hero else 12
    # ---- body without its bumpers: two round wings with a low bonnet let down between them
    zt = [(1.955, .560), (1.82, .605), (1.55, .672), (1.136, .757), (.80, .822), (.55, .862), (0, .882), (-.9, .898), (-1.38, .902), (-1.62, .840), (-1.88, .745), (-2.08, .678)]
    B = Loft(1.955, -2.08, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.955, .395), (1.75, .425), (1.4, .462), (.9, .535), (.5, .590), (-.9, .580), (-1.5, .520), (-2.08, .46)], z=[(a, b - .010) for a, b in zt], r=.34),
        dict(y=[(1.955, .490), (1.75, .498), (1.3, .530), (.8, .605), (.4, .645), (-.6, .660), (-1.3, .625), (-1.8, .585), (-2.08, .55)], z=[(1.955, .580), (1.915, .715), (1.77, .780), (1.4, .796), (1.0, .826), (.6, .868), (.2, .884), (-.7, .886), (-1.3, .868), (-1.7, .790), (-2.08, .688)], r=.46),
        dict(y=[(1.955, .700), (1.75, .712), (1.3, .722), (.8, .742), (.2, .758), (-.7, .766), (-1.3, .762), (-1.8, .735), (-2.08, .69)], z=[(1.955, .575), (1.915, .705), (1.77, .768), (1.4, .782), (1.0, .806), (.6, .838), (.2, .850), (-.7, .850), (-1.3, .832), (-1.7, .760), (-2.08, .674)], r=.46),
        dict(y=[(1.955, .765), (1.7, .790), (1.2, .806), (.3, .812), (-.7, .816), (-1.3, .818), (-1.8, .790), (-2.08, .745)], z=[(1.955, .50), (1.2, .575), (-1.2, .600), (-2.08, .540)], r=.46),
        dict(y=[(1.955, .73), (1.7, .782), (1.2, .800), (0, .806), (-1.3, .812), (-2.08, .745)], z=[(1.955, .33), (0, .345), (-2.08, .40)], r=.4),
        dict(y=[(1.955, .68), (0, .772), (-2.08, .70)], z=[(1.955, .17), (0, .178), (-1.2, .20), (-2.08, .33)], r=.25),
        dict(y=0, z=[(1.955, .15), (0, .150), (-1.2, .17), (-2.08, .32)], r=.1)],
        front=dict(d=.34, p=3.3, prof=[(.15, .10), (.40, .03), (.54, .0), (.60, .012), (.70, .052), (.80, .105)], blend=.42),
        rear=dict(d=.36, p=3.0, prof=[(.30, .06), (.50, .01), (.60, .0), (.67, .004), (.80, .06)], blend=.45), nu=nu, ns=ns, nc=nc)
    # ---- roof: one curve from the screen to the engine lid
    xf, xr = .665, -1.64; ffp = [(.70, -.12), (.86, .0), (.98, .175), (1.09, .345), (1.18, .490), (1.26, .64)]; ff = Fn(ffp)
    line = [(.150, 1.190), (.03, 1.222), (-.14, 1.246), (-.35, 1.250), (-.58, 1.222), (-.84, 1.142), (-1.10, 1.036), (-1.38, .910), (-1.64, .796)]
    X_ = lambda x, z: float(xr + (x - xr) * (xf - xr) / (xf - float(ff(z)) - xr))
    zr = [(X_(x, z), z) for x, z in line]; zr[0] = (xf, line[0][1]); lr = lambda d, e=0: [(a, max(b - d, .74 + e)) for a, b in zr]
    G = Loft(xf, xr, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(xf, .24), (-.3, .26), (-1.0, .22), (xr, .16)], z=[(a, b - .003) for a, b in zr], r=.5),
        dict(y=[(xf, .470), (0, .500), (-.6, .490), (-1.1, .440), (xr, .400)], z=lr(.030), r=.44),
        dict(y=[(xf, .590), (0, .612), (-.6, .606), (-1.1, .560), (xr, .490)], z=[(a, .84 + (b - .84) * .70) for a, b in zr], r=.40),
        dict(y=[(xf, .712), (0, .716), (-.6, .714), (-1.1, .680), (xr, .560)], z=.850, r=.2),
        dict(y=[(xf, .712), (0, .716), (-.6, .714), (-1.1, .680), (xr, .560)], z=.66, r=.1), dict(y=0, z=.66, r=.1)],
        front=dict(d=.34, p=2.5, prof=ffp), rear=dict(d=.40, p=2.6, prof=[(.60, .0), (1.3, .0)]), nu=(nu[0] - 8 if hero else 6, 60 if hero else 14, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.628, .888, .07), (-.482, 1.172, .08), (.482, 1.172, .08), (.628, .888, .07)], 7)
    w1 = rpoly([(.425, .894, .03), (.100, 1.122, .07), (-.505, 1.150, .025), (-.530, .902, .02)], 7)
    w2 = rpoly([(-.578, .904, .02), (-.556, 1.146, .02), (-.770, 1.100, .10), (-1.070, .940, .06), (-1.040, .908, .03)], 7)
    hg = rpoly([(-.815, -.425, .08), (-.815, .425, .08), (-1.335, .465, .10), (-1.335, -.465, .10)], 7)
    wins = [(ws, "x", -.12, 1.9, False), (hg, "z", .85, 1.6, False), (w1, "y", .40, 1.3, True), (w2, "y", .40, 1.3, True)]
    door = rpoly([(.470, .235, .05), (.500, .560, .10), (.500, .850, .03), (.475, .868), (.105, 1.168, .08), (-.522, 1.205, .03), (-.552, .800), (-.590, .520, .14), (-.530, .235, .05)], 6)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.850, 1.135), (0, .876)))
    ex = [inter(g, above) for g in groove(door, .0055, "y", .42, 1.3)] if hero else ()
    c.add2(G.sheet(-.001, side(np.array([(.128, .885), (.150, .885), (.168, 1.20), (.146, 1.20)]), .4, 1.3), side(offset(w1, .004), .3, 1.4), mat="Trim"))  # quarter light
    glasshouse(c, G, wins, frame=.015, frame_mat="Trim", extra=ex)
    # ---- body cuts
    body = arches(B.solid(0, "Paint"), hero, [(FX, RF, AF), (RX, RR, AR)], inner=.40)
    body = cut(body, prism(rpoly([(-1.350, -.49, .06), (-1.350, .49, .06), (-1.12, .60, .10), (.20, .66, .10), (.52, .44, .16), (.52, -.44, .16), (.20, -.66, .10), (-1.12, -.60, .10)], 5), "z", .30, 1.32, "Interior"), inter(G.solid(.030, "Interior"), box(1.0, 0, .9, 2.2, 2.0, .8, "Interior")))
    hood = rpoly([(2.20, -.340, .01), (1.86, -.358, .10), (1.72, -.392, .06), (1.40, -.440, .10), (.90, -.520, .10), (.640, -.560, .05), (.640, .560, .05), (.90, .520, .10), (1.40, .440, .10), (1.72, .392, .06), (1.86, .358, .10), (2.20, .340, .01)], 6)
    lid = rpoly([(-1.395, -.470, .06), (-1.395, .470, .06), (-1.70, .480, .08), (-2.030, .455, .05), (-2.030, -.455, .05), (-1.70, -.480, .08)], 6)
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(door, .0055, "y", .62, 1.4)], ring_prism(hood, .0055, "z", .45, 1.3, "Gap"), ring_prism(circle(1.560, 0, .070, 40), .0032, "z", .45, 1.3, "Gap"), inter(ring_prism(lid, .0055, "z", .66, 1.3, "Gap"), box(-1.0, 0, 1, 1.70, 2, 1, "Gap")))
    # ---- lamps: a round glass at the end of each wing, leaning back
    LC, LR, LA = np.array([1.822, .602, .642]), .094, 24
    for s in (1, -1):
        neck = cyl((-.085, 0, 0), .142, .170, "x", n, "Paint", r2=LR + .015).rot("y", -LA + 8).move(LC[0], s * LC[1], LC[2]); body = union(body, neck)
        body = cut(body, cyl((.30, 0, 0), LR + .012, .60, "x", n, "Paint").rot("y", -LA).move(LC[0], s * LC[1], LC[2]), cyl((-.02, 0, 0), LR + .004, .06, "x", n, "Trim").rot("y", -LA).move(LC[0], s * LC[1], LC[2]))
        c.add(round_lamp(LR, hero, "Chrome", "Head", .30, .011, .03).rot("y", -LA).move(LC[0] + .004, s * LC[1], LC[2]))
    # ---- arches, bolted on
    for (x, z, r, w, to, lim) in ((FX, RF, AF, .150, .912, (-9, 1.66)), (RX, RR, AR, .165, .938, (-1.76, 9))):
        c.add2(flare(B, x, z, r, .10, w, .155, hero, box=.55, lip=.014, xlim=lim, to=to, zb2=None if x > 0 else z - .02))
        if hero:  # the bolts, which are not hidden from anybody
            a_ = [t for t in np.radians(np.linspace(4, 176, 17)) if lim[0] < x + (r + w - .012) * math.cos(t) < lim[1]]
            for t in a_:
                px, pz = x + (r + w - .012) * math.cos(t), z + (r + w - .012) * math.sin(t)
                if pz < .80:
                    c.add2(cyl((px, B.y_at(px, pz) + .004, pz), .0065, .010, "y", 8, "Metal"))
    # ---- front bumper and chin
    P = plan(1.585, .505, .880, 2.75, 61 if hero else 17)
    prof = [(-.10, .500), (-.020, .503), (-.004, .496), (0, .482), (0, .350), (-.008, .344), (-.008, .336), (0, .330), (.004, .150), (.020, .108), (.016, .092), (-.10, .092)]
    F = band(P, prof, "Paint", 0)
    box_ = lambda y0, y1, z0, z1, r, s=1: prism(rect(y0, y1, z0, z1, r, s, 5), "x", 1.2, 3, "Liner")
    F = cut(F, box_(-.350, .350, .130, .316, .018), *[box_(.540, .735, .130, .316, .018, s) for s in (1, -1)], *[cyl((2.0, s * .447, .223), .048, 1.2, "x", n, "Liner") for s in (1, -1)], *[cyl((float(np.interp(.447, P[0][::-1, 1], P[0][::-1, 0])) - .012, s * .447, .223), .049, .056, "x", n, "Paint", r2=.074) for s in (1, -1)])
    F0 = band(P, [(-.150, .498), (-.150, .512), (-.060, .514), (-.055, .498)], "Trim"); c.add(F0)  # the rubber between the bonnet and the bumper
    F = cut(F, *[prism(rpoly([(1.20, .338), (1.715, .338), (1.715, .60), (1.20, .60)], 2), "y", *sorted((s * .5, s * 1.2)), "Paint") for s in (1, -1)])
    st_ = band((P[0], P[1]), bar_section(.392, .448, .006, -.004, .006, 2), "Trim"); st_ = cut(st_, *[prism(np.array([(1.0, .3), (1.72, .3), (1.72, .6), (1.0, .6)]), "y", *sorted((s * .5, s * 1.2)), "Trim") for s in (1, -1)])
    c.add(F, st_, band(P, [(-.074, .10), (-.068, .10), (-.068, .335), (-.074, .335)], "Mesh"))
    am = band(P, bar_section(.396, .444, .0085, -.002, .005, 2), "Amber"); c.add(*[inter(am, box(1.9, s * .640, .42, .8, .175, .2, "Amber")) for s in (1, -1)])
    for x0, x1, zz in ((1.600, 1.712, (.352, .494)), (-1.790, -1.665, (.392, .528))):  # rubber concertinas
        for k in range(6 if hero else 1):
            m = 6 if hero else 1; a, b = x0 + (x1 - x0) * k / m, x0 + (x1 - x0) * (k + 1) / m
            Q = P if x0 > 0 else None; y = np.interp((a + b) / 2, *(lambda q: (q[:, 0][np.argsort(q[:, 0])], q[:, 1][np.argsort(q[:, 0])]))(P[0][P[0][:, 1] > .4])) if x0 > 0 else .872
            c.add2(bevel(box((a + b) / 2, y - .055, sum(zz) / 2, (b - a) * .86, .10, zz[1] - zz[0], "Trim"), .006, 1))
    # ---- tail: lamps round both corners and a red panel between them with the name on it
    TZ = (.560, .652); to = rect(-.80, .80, *TZ, .010); body = cut(body, panel_x(B, to, .016, "Trim", "Trim", False, 1.72))
    seg = lambda y0, y1, m, d=.002: [on_x(B, rect(y0, y1, TZ[0] + .006, TZ[1] - .006, .006, s), d, m, False, 1.72) for s in (1, -1)]
    c.add(on_x(B, rect(-.352, .352, TZ[0] + .006, TZ[1] - .006, .006), .002, "RedLens", False, 1.72), *seg(.360, .500, "Tail"), *seg(.506, .580, "Reverse"), *seg(.586, .690, "Tail"), *seg(.696, .80, "Amber"))
    # ---- rear bumper with two rubber horns
    P2 = plan(-1.700, -.505, .872, 2.9, 61 if hero else 17)
    R = band(P2, [(-.10, .532), (-.016, .536), (-.003, .528), (0, .514), (0, .398), (-.006, .384), (-.10, .380)], "Paint"); R = cut(R, *[prism(np.array([(-1.60, .3), (-1.785, .3), (-1.785, .6), (-1.60, .6)]), "y", *sorted((s * .5, s * 1.2)), "Paint") for s in (1, -1)])
    sr = band(P2, bar_section(.440, .480, .006, -.004, .006, 2), "Trim"); sr = cut(sr, *[prism(np.array([(-1.60, .3), (-1.79, .3), (-1.79, .6), (-1.60, .6)]), "y", *sorted((s * .5, s * 1.2)), "Trim") for s in (1, -1)])
    c.add(R, sr)
    xb = lambda y: float(np.interp(y, P2[0][::-1, 1], P2[0][::-1, 0]))
    for s in (1, -1):
        c.add(bevel(prism(rpoly([(xb(.43) + .03, .350, .01), (xb(.43) - .040, .362, .02), (xb(.43) - .048, .500, .02), (xb(.43) - .020, .556, .02), (xb(.43) + .06, .560, .01)], 4), "y", *sorted((s * .385, s * .475)), "Trim"), .010, 2))
        c.add(box(xb(.43) - .046, s * .43, .455, .006, .05, .035, "RedLens"))
    # what hangs out underneath: the engine, which is why the car is like this
    c.add(bevel(box(-1.86, 0, .345, .46, .86, .17, "Metal"), .03, 2), cyl((-2.06, .10, .300), .070, .30, "y", n, "Metal"), cyl((-2.085, -.200, .315), .078, .085, "y", n, "Brass"), cyl((-2.085, -.262, .315), .050, .05, "y", n, "Metal"))
    c.add(pt.exhaust(-2.150, .34, .235, .048, .22, "Metal", hero), tube(bsp([(-2.06, .34, .235), (-1.95, .34, .235), (-1.90, .22, .26), (-1.98, .02, .29)], 12 if hero else 5), .042, 12 if hero else 6, "Metal"))
    if hero:
        for s in (1, -1):
            for k in range(3):
                c.add(tube(bsp([(-1.72 - k * .10, s * .44, .33), (-1.74 - k * .10, s * .52, .26), (-1.82 - k * .06, s * .46, .215), (-1.95, s * .26, .235)], 10), .019, 8, "Metal"))
            c.add(cyl((-2.02, s * .33, .335), .030, .12, "x", 14, "Trim"))
    # ---- the tail: a white plinth and a black rubber rim
    m = 37 if hero else 11; ys = np.linspace(-1, 1, m); rows = []; rim = []
    for u in ys:
        k = 1 - abs(u) ** 5; f = abs(u); up = .030 * f ** 4
        yt, yb = u * .675, u * (.500 - .02 * f); xl = -1.470 - .10 * f ** 3; zl = B.z_at(xl, yb) - .012; xm = -2.078 + .045 * f ** 3
        xb_ = -2.022 + .09 * f ** 3; zb = B.z_at(xb_, yb) - .012
        rows.append([(xl, yb, zl), (-1.72, u * .580, .842 + up * .5), (-1.92, u * .645, .872 + up * .8), (xm, yt, .888 + up), (xm - .006, yt, .866 + up), (-2.062 + .050 * f ** 3, u * .630, .835 + up * .6), (-2.044 + .065 * f ** 3, u * .560, .765), (xb_, yb, zb)])
        # rim: runs round the back edge, thick, turned up
        rim.append([(xm + .060, u * .690, .884 + up), (xm + .050, u * .695, .902 + up * 1.2), (xm - .040, u * .705, .908 + up * 1.35), (xm - .088, u * .708, .930 + up * 1.6), (xm - .100, u * .708, .924 + up * 1.6), (xm - .092, u * .706, .892 + up * 1.3), (xm - .030, u * .690, .868 + up)])
    c.add(skin(rows, "Paint"), skin(rim, "Trim"))
    zl = B.z_at(-1.570, .480) - .012; way = bsp([(-2.040, .688, .922), (-1.92, .650, .897), (-1.72, .584, .858), (-1.62, .520, .5 * (zl + .858)), (-1.555, .472, zl + .004)], 16 if hero else 6)
    for s in (1, -1):  # the rim goes on along both sides until it meets the lid
        L_ = []
        for k, (x, y, z) in enumerate(way):
            t = k / (len(way) - 1); w, h = .018 - .008 * t, .020 - .008 * t
            L_.append([(x, s * (y - w), z - h), (x, s * (y + w), z - h * .8), (x, s * (y + w), z + h * .8), (x, s * (y - w), z + h)])
        c.add(skin(L_, "Trim"))
    gr = np.array([(-1.60, -.33), (-1.60, .33), (-1.96, .38), (-1.96, -.38)])
    c.add(*grille(gr, hero))
    # ---- number plate light, badge, pins, filler, handles, wipers, strip
    c.add2(flank(B, RX + AR + .12, FX - AF - .10, [(-.01, .205), (.016, .208), (.020, .222), (.016, .236), (-.01, .240)], .222, "Trim", 20, hero))
    c.add2(flank(B, RX + AR + .02, FX - AF - .01, [(-.05, .150), (.006, .150), (.010, .165), (.004, .196), (-.05, .200)], .20, "Paint", 20, hero))
    if hero:
        for s in (1, -1):
            z = B.z_at(1.815, s * .300); c.add(join(cyl((0, 0, .002), .019, .006, "z", 20, "Chrome"), cyl((0, 0, .007), .006, .014, "z", 10, "Metal")).rot("y", 17).move(1.815, s * .300, z))
        z = B.z_at(1.775, 0); v = prism(rpoly([(-.026, .040), (-.026, .025), (.018, 0), (-.026, -.025), (-.026, -.040), (.036, -.008), (.036, .008)], 1), "z", 0, .006, "Brass"); c.add(v.rot("y", 17).move(1.775, 0, z))  # the tusked V
        c.add(B.sheet(-.0015, prism(circle(1.40, -.315, .034, 28) * [1, 1], "z", .5, 1.2), mat="Trim"))
        c.add(B.sheet(-.0015, prism(rpoly([(.650, -.27), (.666, -.27), (.666, .27), (.650, .27)], 1), "z", .5, 1.2), mat="Gap"))  # the slot the cabin breathes through
        z = B.z_at(.975, .330); c.add(tube(np.array([(.975 + .036 * math.cos(t), .330 + .050 * math.sin(t), z + .006 + .010 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 22)]), .0022, 6, "Chrome"), cyl((.935, .330, z + .004), .010, .012, "z", 12, "Accent"))  # pull to stop everything
        c.add(box(float(np.interp(.285, P[0][::-1, 1], P[0][::-1, 0])) - .030, .285, .508, .030, .085, .014, "Accent", .003))
        c.add(script(B, "VOSSBERG", .066, 0, .604, bold=.0032, mat="Trim", depth=.0015).move(-.0025))
        c.add2(bevel(box(-.44, B.y_at(-.44, .742) + .016, .742, .130, .012, .022, "Trim"), .005, 2), box(-.44, B.y_at(-.44, .742) + .001, .742, .10, .006, .034, "Gloss"))
        c.add(*wipers(G, .902, ((-.52, -.02), (.02, .52))))
    # banner across the top of the screen
    c.add(G.sheet(-.0012, prism(rpoly([(-.60, 1.108), (-.60, 1.30), (.60, 1.30), (.60, 1.108)], 1), "x", .05, 1.5), prism(offset(ws, -.004), "x", -.1, 1.9), mat="Paint2"))
    q = 24 if hero else 9; mir = lathe([(0, -.078), (.024, -.070), (.046, -.046), (.062, -.010), (.068, .024), (.066, .032), (.060, .030), (.058, .024), (0, .024)], q, "x", "Trim").scale(-1, 1.16, 1)
    c.add2(join(mir, cyl((-.0255, 0, 0), .057, .003, "x", q, "Chrome").scale(1, 1.16, 1)).rot("z", -8).move(.395, .790, .968), tube(bsp([(.400, .788, .915), (.408, .760, .890), (.440, .722, .872), (.452, .700, .862)], 8 if hero else 4), .013, 8 if hero else 5, "Trim"))
    # ---- cabin
    interior(c, -.42, .420, .54, seat_mat="Seat", w=.35, dash_x=.22, dash_z=.850, dash_len=.36)
    cage = lambda *p: tube(np.array(p, float), .019, 10 if hero else 5, "Metal")
    for s in (1, -1):
        c.add(cage(*bsp([(-.62, s * .58, .30), (-.62, s * .60, .80), (-.63, s * .53, 1.10), (-.63, s * .30, 1.150), (-.63, 0, 1.150)], 16 if hero else 6)), cage((-.63, s * .49, 1.09), (-1.22, s * .44, .74)), cage((-.62, s * .58, .52), (.34, s * .60, .42)))
        c.add(cage(*bsp([(-.63, s * .51, 1.10), (-.20, s * .52, 1.135), (.06, s * .52, 1.105), (.30, s * .57, .93), (.38, s * .58, .60)], 14 if hero else 5)))
    c.add(cage((-.63, .48, 1.08), (-.62, -.54, .48)))
    c.add(tube([(-.02, 0, .42), (-.05, 0, .56), (-.07, 0, .62)], .008, 7, "Metal"), sphere((-.072, 0, .640), .024, 14 if hero else 6, "White"))
    if hero:
        for k, (y, r) in enumerate(((.515, .036), (.425, .040), (.335, .048), (.245, .040), (.160, .034))):
            c.add(cyl((.086, y, .872), r, .03, "x", 28, "Trim"), cyl((.070, y, .872), r - .004, .002, "x", 28, "Gloss"), lathe([(r - .005, -.0165), (r + .001, -.0165), (r + .001, -.010), (r - .005, -.010)], 28, "x", "Chrome").move(.086, y, .872))
            q = [-128 + 256 * t / 8 for t in range(9)]  # figures from seven o'clock round to five
            for t, a in enumerate(q):
                c.add(box(.0685, 0, r * .74, .001, .0016 if t % 2 else .0028, r * .20, "Accent" if k == 2 and t > 6 else "White", 0).rot("x", a).move(0, y, .872))
            c.add(box(.0675, 0, r * .30, .001, .0026, r * .92, "Amber", 0).rot("x", (-128, -40, -100, 20, -60)[k]).move(0, y, .872), cyl((.067, y, .872), .0045, .003, "x", 12, "Trim"))
        for y in (.24, .46):  # belts
            c.add(bevel(box(-.640, y, .86, .012, .050, .30, "Accent"), .003, 1).rot("y", -16, (-.64, y, .72)))
    for tag, R_, W_, fr in (("F", RF, .265, True), ("R", RR, .330, False)):
        w, k = wheel(R_, W_, hero, fr); c.add(w, node="wheel_" + tag); c.add(k, node="caliper_" + tag)
    c.add(body)
    return c


def grille(o, hero):
    """Air for the engine, on top of the tail."""
    x0, x1 = o[0, 0], o[2, 0]; zf = lambda x: float(np.interp(-x, [1.47, 1.72, 1.92, 2.07], [.80, .842, .872, .888])) + .0015; out = []
    k = 11 if hero else 4
    base = skin([[(x, -.33 - .05 * t, zf(x) - .004), (x, .33 + .05 * t, zf(x) - .004), (x, .33 + .05 * t, zf(x) + .001), (x, -.33 - .05 * t, zf(x) + .001)] for t, x in ((t, x0 + (x1 - x0) * t) for t in np.linspace(0, 1, 6))], "Gap"); out.append(base)
    for i in range(k):
        t = (i + .5) / k; x = x0 + (x1 - x0) * t; out.append(box(x, 0, zf(x) + .003, abs(x1 - x0) / k * .45, .66 + .10 * t, .006, "Trim", 0))
    return out
