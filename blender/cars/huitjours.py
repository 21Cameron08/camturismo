"""Aubrecht Huit Jours '36: a watchmaker's grand tourer. Runs on a mainspring, shows its movement through a crystal bonnet, winds with a key."""
from kit.car import *
from kit import parts as pt
from cars.poules import wing_loft

WB = 2.80
FX, RX = 1.50, -1.30
KX, KZ = -2.46, .800      # the key: where it leaves the tail
ZP = .742                 # height of the main plate under the crystal
# the going train: name, x, y, height above the plate, radius, teeth, spokes, turns per wheel turn
TRAIN = [("barrel", .905, -.045, .020, .205, 72, 0, .10), ("centre", 1.180, .075, .052, .140, 60, 5, -.34), ("third", 1.335, -.085, .030, .105, 48, 5, .9), ("fourth", 1.480, .045, .062, .080, 40, 4, -2.2), ("escape", 1.590, -.070, .040, .056, 18, 4, 5.0)]
BAL = (1.725, .015, .062)
# the trim of the windscreen surround as the driver sees it, a little inside the skin. The game draws it in the driver's view only
PANE = [[0.601, 0.045, 1.004], [0.58, 0.024, 1.049], [0.549, 0.023, 1.104], [0.515, 0.023, 1.158], [0.48, 0.023, 1.211], [0.445, 0.022, 1.258], [0.389, 0.024, 1.269], [0.328, 0.025, 1.286], [0.267, 0.035, 1.302], [0.269, 0.091, 1.3], [0.286, 0.151, 1.293], [0.297, 0.214, 1.287], [0.295, 0.276, 1.279], [0.303, 0.332, 1.264], [0.352, 0.359, 1.235], [0.39, 0.389, 1.197], [0.415, 0.419, 1.149], [0.433, 0.455, 1.099], [0.458, 0.476, 1.046], [0.497, 0.468, 1.004], [0.532, 0.416, 1.001], [0.558, 0.358, 1.001], [0.577, 0.297, 1.002], [0.589, 0.235, 1.002], [0.596, 0.172, 1.002], [0.6, 0.108, 1.003], [0.601, 0.045, 1.004]]
META = dict(id="huitjours", len=4.98, w=1.86, h=1.42, mid=-.10, wb=WB,
            axles=[dict(x=FX, y=.735, r=.358, w=.175, kit="F", steer=True), dict(x=RX, y=.735, r=.358, w=.175, kit="R")],
            exhaust=[], head=[[2.20, .655, .66]], tail=[[-2.40, .70, .55]], eye=[-.36, .28, 1.165], inside=[dict(m="Interior", r=0.018, p=[[x, s * y, z] for x, y, z in PANE]) for s in (1, -1)], rhd=False, popup=False,
            spins=[dict(node="spin_key", pivot=[KX, 0, KZ], axis="x", kind="key", k=1.0)]
            + [dict(node="spin_" + n, pivot=[x, y, ZP + h], axis="z", kind="train", k=k) for n, x, y, h, r, t, s, k in TRAIN]
            + [dict(node="spin_balance", pivot=[BAL[0], BAL[1], ZP + BAL[2]], axis="z", kind="balance", k=1.0)])


def ell(cx, cy, rx, ry, n, p=1.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); f = lambda t: np.sign(t) * np.abs(t) ** p
    return np.c_[cx + rx * f(np.cos(a)), cy + ry * f(np.sin(a))]


def gear(r, n, th, spokes, hero, mat="Brass", tooth=.011, saw=False):
    """A toothed wheel lying flat, centred at the origin."""
    n = n if hero else max(8, n // 4); o = []
    for i in range(n):
        a = 2 * np.pi * i / n; w = 2 * np.pi / n
        o += [((r - tooth) * math.cos(a), (r - tooth) * math.sin(a)), (r * math.cos(a + w * (.55 if saw else .28)), r * math.sin(a + w * (.55 if saw else .28)))]
        if not saw:
            o += [(r * math.cos(a + w * .52), r * math.sin(a + w * .52)), ((r - tooth) * math.cos(a + w * .80), (r - tooth) * math.sin(a + w * .80))]
    g = prism(np.array(o), "z", -th / 2, th / 2, mat)
    if spokes and hero:
        for i in range(spokes):
            a0 = 2 * np.pi * i / spokes; w = np.pi / spokes; r0, r1 = r * .30, r - tooth - r * .13; d = .009
            arc = [(r1 * math.cos(a0 + t), r1 * math.sin(a0 + t)) for t in np.linspace(-(w - d / r1 - .02), w - d / r1 - .02, 9)] + [(r0 * math.cos(a0 + t), r0 * math.sin(a0 + t)) for t in np.linspace(w - d / r0 - .10, -(w - d / r0 - .10), 4)]
            g = cut(g, prism(rpoly([(x, y, .006) for x, y in arc], 2), "z", -1, 1, mat))
    k = 20 if hero else 8
    return join(g, cyl((0, 0, th * .8), r * .17 + .004, th * 2.2, "z", k, mat), cyl((0, 0, th * 1.9 + .004), .0095, .010, "z", 12 if hero else 6, "Caliper"))


def spiral(r0, r1, turns, r, z, mat, hero, h=1.0):
    t = np.linspace(0, turns * 2 * np.pi, int(turns * (22 if hero else 9))); R = np.interp(t, [0, t[-1]], [r0, r1])
    return tube(np.c_[R * np.cos(t), R * np.sin(t), np.full(len(t), 0.)], r, 5 if hero else 3, mat).scale(1, 1, h).move(0, 0, z)


def key(hero):
    """The winding key, axis along x, seen from behind as a butterfly."""
    k = 40 if hero else 12; P = [lathe([(0, .03), (.040, .03), (.040, -.05), (.052, -.055), (.056, -.075), (.052, -.095), (.036, -.105), (.036, -.175), (.050, -.185), (.052, -.205), (.050, -.225), (.034, -.235), (0, -.235)], k, "x", "Brass")]
    for s in (1, -1):
        lobe = spline_poly([(s * y, z) for y, z in ((.018, .070), (.10, .115), (.23, .205), (.37, .195), (.425, .0), (.37, -.195), (.23, -.205), (.10, -.115), (.018, -.070))], 64 if hero else 20)
        hole = spline_poly([(s * y, z) for y, z in ((.150, .0), (.205, .100), (.305, .125), (.352, .0), (.305, -.125), (.205, -.100))], 44 if hero else 14)
        b = cut(prism(lobe, "x", -.222, -.188, "Brass"), prism(hole, "x", -1, 1, "Brass")); P.append(bevel(b, .009, 3, 40))
        if hero:
            P.append(tube([(-.224, y, z) for y, z in offset(hole, .018)], .0035, 5, "Accent", True))
    P.append(sphere((-.236, 0, 0), .030, 18 if hero else 8, "Caliper", .55, 1, 1))
    if hero:
        P.append(tube([(-.229, .040 * math.cos(a), .040 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)], .004, 6, "Brass", True))
    return join(*P)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.008, .018, .075), "Paint2": (.80, .74, .60), "Accent": (.03, .10, .55), "Caliper": (.55, .006, .035), "Seat": (.62, .50, .33), "Rim": (.75, .52, .20), "Metal": (.52, .53, .55), "Cream": (.88, .85, .76)}
    nu = (10, 70, 10) if hero else (3, 13, 3); ns, nc = (5, 6) if hero else (1, 2)
    # ---- hull: a drop of water going forwards
    zt = [(2.30, .800), (2.16, .900), (1.80, .955), (1.20, .985), (.60, 1.005), (.10, 1.000), (-.70, .985), (-1.30, .945), (-1.90, .850), (-2.48, .690)]
    W = [(2.30, .150), (2.00, .255), (1.50, .365), (1.00, .470), (.45, .605), (-.25, .690), (-.95, .675), (-1.60, .530), (-2.10, .345), (-2.48, .190)]
    w = lambda k: [(a, b * k) for a, b in W]; ln = lambda d: [(a, b - d) for a, b in zt]
    zb = [(2.30, .330), (1.8, .250), (-1.5, .250), (-2.48, .380)]
    B = Loft(2.30, -2.48, [dict(y=0, z=zt, r=.5), dict(y=w(.52), z=ln(.016), r=.5), dict(y=w(.90), z=ln(.095), r=.42), dict(y=w(1.0), z=ln(.32), r=.42), dict(y=w(.985), z=[(a, b + .15) for a, b in zb], r=.3), dict(y=w(.84), z=zb, r=.25), dict(y=0, z=zb, r=.1)],
             front=dict(d=.16, p=2.5, prof=[(.25, .06), (.45, .0), (.65, .012), (.82, .055), (.95, .15)], blend=.5), rear=dict(d=.26, p=2.4, prof=[(.3, .10), (.5, .0), (.7, .02), (.85, .10)], blend=.4), nu=nu, ns=ns, nc=nc)
    zr = [(.64, 1.285), (.44, 1.362), (.05, 1.412), (-.45, 1.415), (-.95, 1.345), (-1.50, 1.165), (-2.00, .940), (-2.42, .745)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    gw = lambda k, e=0: [(.64, .575 * k), (.2, .645 * k), (-.30, .672 * k), (-.95, (.655 - e) * k), (-1.60, (.505 - e) * k), (-2.10, (.320 - e * .5) * k), (-2.42, .165 * k)]
    G = Loft(.66, -2.42, [dict(y=0, z=zr, r=.5), dict(y=gw(.50, .02), z=lr(.014), r=.5), dict(y=gw(.78, .02), z=lr(.075), r=.42), dict(y=gw(.90, .01), z=[(a, max(b - .20, .74 + (b - .74) * .5)) for a, b in zr], r=.4),
                          dict(y=gw(1.0), z=[(.64, .955), (-.9, .945), (-1.6, .865), (-2.42, .70)], r=.25), dict(y=gw(.96), z=[(.64, .78), (-1.6, .72), (-2.42, .60)], r=.1), dict(y=0, z=[(.64, .78), (-1.6, .72), (-2.42, .60)], r=.1)],
             front=dict(d=.34, p=2.7, prof=[(.75, -.05), (.98, .0), (1.15, .10), (1.32, .215), (1.42, .30)]), rear=dict(d=.24, p=2.4, prof=[(.6, .0), (.9, .0), (1.4, .0)]), nu=(nu[0], 60 if hero else 9, nu[2]), ns=ns, nc=nc)
    vs = lambda s: rpoly([(s * .030, 1.020, .02), (s * .030, 1.335, .03), (s * .335, 1.300, .10), (s * .480, 1.100, .08), (s * .500, 1.020, .03)], 6)
    dw = spline_poly([(.355, 1.005), (.300, 1.130), (.130, 1.300), (-.170, 1.352), (-.420, 1.345), (-.475, 1.200), (-.480, 1.010), (-.200, .995), (.200, .995)], 60 if hero else 14)
    qw = spline_poly([(-.555, 1.020), (-.550, 1.200), (-.560, 1.320), (-.800, 1.292), (-1.080, 1.175), (-1.340, 1.030), (-1.100, .995), (-.780, 1.000)], 54 if hero else 13)
    rwz = lambda s: ell(-1.42, s * .150, .200, .085, 40 if hero else 10, .8)  # twin oval lights set in the falling roof
    door = rpoly([(.415, .335, .05), (.430, .97, .05), (.200, 1.300, .12), (-.140, 1.400, .10), (-.500, 1.395, .04), (-.520, .335, .05)], 6)
    extra = groove(door, .0065, "y", .30, 1.3) if hero else []
    glasshouse(c, G, [(vs(1), "x", .1, 1.2, True), (dw, "y", .30, 1.3, True), (qw, "y", .25, 1.3, True), (rwz(1), "z", .9, 1.6, True)], extra=extra, frame=.0125, frame_mat="Brass")
    # ---- the crystal and what is under it
    xo = lambda n: spline_poly([(1.880, 0), (1.840, .135), (1.620, .225), (1.250, .265), (.880, .310), (.660, .250), (.625, 0), (.660, -.250), (.880, -.310), (1.250, -.265), (1.620, -.225), (1.840, -.135)], n)
    ov = xo(84 if hero else 20)
    body = B.solid(0, "Paint")
    body = cut(body, bevel(box(-.42, 0, .86, 1.60, 1.12, 1.02, "Interior"), .05, 2), prism(ov, "z", ZP, 1.6, "Metal"))
    for x in (FX, RX):  # wheels turn into the hull a little
        a_ = prism(arch_outline(x, .358, .395, hero), "y", .40, 1.6, "Liner"); body = cut(body, a_, a_.flipy())
    if hero:
        low = prism(np.array([(-4, 0), (4, 0), (4, .985), (-4, .985)]), "y", -2, 2, "Gap"); body = cut(body, *[inter(g, low) for g in groove(door, .0065, "y", .40, 1.4)])
    c.add(B.sheet(-.003, prism(ov, "z", .8, 1.6), mat="Lens"))
    rimp = [(x, y, B.z_at(x, y) + .001) for x, y in offset(ov, .008)]
    c.add(tube(rimp, .0135, 10 if hero else 5, "Brass", True))
    if hero:
        for x, y in offset(ov, .040)[::7]:
            c.add(cyl((x, y, B.z_at(x, y) + .001), .0085, .006, "z", 12, "Accent"))
        st_ = [prism(np.array([(x0, -1), (x0 + .030, -1), (x0 + 1.03, 1), (x0 + 1.0, 1)]), "z", ZP, ZP + .0012, "Chrome") for x0 in np.arange(-.45, 2.4, .060)]
        pl = prism(offset(ov, -.004), "z", ZP - .01, ZP + .01); c.add(*[inter(q, pl).keep(slice(None)) for q in st_])
    dial = lambda x, y, r, n: [cyl((x, y, ZP + .004), r, .008, "z", 28 if hero else 10, "Brass")]
    for n, x, y, h, r, t, sp, k in TRAIN:
        g = gear(r, t, .012, sp, hero, tooth=.016 if n == "escape" else .010, saw=n == "escape", mat="Metal" if n == "escape" else "Brass")
        if n == "barrel":
            g = join(gear(r, t, .014, 0, hero), lathe([(.158, .0), (.172, .0), (.172, .042), (.158, .042)], 48 if hero else 14, "z", "Brass"), spiral(.034, .150, 8 if hero else 4, .0042, .026, "Accent", hero, 1.0), cyl((0, 0, .022), .024, .044, "z", 6, "Metal"))
        c.add(g.move(x, y, ZP + h), node="spin_" + n if hero else "body", pivot=(x, y, ZP + h) if hero else None)
    bx, by, bh = BAL; m = 56 if hero else 16
    bal = [lathe([(.104, -.007), (.117, -.007), (.117, .007), (.104, .007)], m, "z", "Brass"), spiral(.012, .062, 6 if hero else 3, .0016, .012, "Accent", hero), cyl((0, 0, .004), .010, .034, "z", 12, "Metal")]
    for i in range(3):
        a = 2 * np.pi * i / 3; bal.append(box(.054, 0, 0, .104, .010, .006, "Brass", 0).rot("z", math.degrees(a)))
    for i in range(12 if hero else 0):
        a = 2 * np.pi * (i + .5) / 12; bal.append(cyl((.123, 0, 0), .0055, .014, "x", 8, "Brass").rot("z", math.degrees(a)))
    c.add(join(*bal).move(bx, by, ZP + bh), node="spin_balance" if hero else "body", pivot=(bx, by, ZP + bh) if hero else None)
    # bridges, screws, jewels
    def bridge(o, z0, z1, scr, jew):
        out = [bevel(prism(o, "z", z0, z1, "Metal"), .004, 2)]
        for x, y in scr:
            out.append(cyl((x, y, z1 + .002), .0095, .006, "z", 14 if hero else 6, "Accent"))
            if hero:
                out.append(box(x, y, z1 + .0052, .016, .0022, .001, "Gap", 0).rot("z", 37 + 90 * x, (x, y, 0)))
        for x, y in jew:
            out += [lathe([(.010, 0), (.0165, 0), (.0165, .005), (.010, .005)], 20 if hero else 8, "z", "Brass").move(x, y, z1), sphere((x, y, z1 + .001), .0105, 12 if hero else 6, "Caliper", 1, 1, .5)]
        return out
    zz = ZP + .096
    c.add(*bridge(rpoly([(bx + .005, by - .024, .02), (bx + .025, by, .02), (bx + .005, by + .024, .02), (bx - .06, by + .030, .03), (bx - .115, by + .100, .03), (bx - .150, by + .190, .02), (bx - .215, by + .180, .02), (bx - .175, by + .070, .04), (bx - .090, by - .006, .03)], 5), zz, zz + .012, [(bx - .180, by + .160)], [(bx, by)]))
    c.add(box(bx - .182, by + .166, ZP + .048, .050, .040, .10, "Metal", 0))
    tx = {n: (x, y) for n, x, y, *_ in TRAIN}
    c.add(*bridge(rpoly([(tx["centre"][0] - .03, tx["centre"][1] + .10, .03), (tx["centre"][0] + .02, tx["centre"][1] - .02, .03), (tx["third"][0] - .03, tx["third"][1] - .02, .03), (tx["third"][0] - .06, tx["third"][1] - .100, .02), (tx["third"][0] + .03, tx["third"][1] - .110, .02), (tx["third"][0] + .035, tx["third"][1] + .015, .03),
                          (tx["fourth"][0] + .025, tx["fourth"][1] - .010, .03), (tx["fourth"][0] + .010, tx["fourth"][1] + .025, .03), (tx["third"][0] + .02, tx["third"][1] + .055, .03), (tx["centre"][0] + .05, tx["centre"][1] + .10, .03)], 5), zz - .006, zz + .006, [(tx["third"][0] - .015, tx["third"][1] - .085), (tx["centre"][0] + .01, tx["centre"][1] + .075)], [tx["centre"], tx["third"], tx["fourth"]]))
    if hero:
        c.add(text("AUBRECHT", .040, .001, "Gap", bold=.001).rot("x", -90).rot("z", -90).move(.700, .0, ZP + .003))
        for x, y in ((.70, .19), (.70, -.20), (1.10, -.20), (1.06, .225), (1.52, .165), (1.60, -.165)):
            c.add(cyl((x, y, ZP + .003), .013, .006, "z", 16, "Accent"), box(x, y, ZP + .0062, .022, .003, .001, "Gap", 0).rot("z", 60 * x * 3, (x, y, 0)))
    # ---- face: a waterfall of brass, a fluted crown for a filler cap
    gr = rpoly([(-.108, .400, .05), (-.150, .700, .08), (-.060, .858, .06), (.060, .858, .06), (.150, .700, .08), (.108, .400, .05)], 7)
    body = cut(body, B.pocket(prism(gr, "x", 1.7, 3), .05, "Trim", "Mesh"))
    c.add(tube([(B.x_at(y, z) + .001, y, z) for y, z in gr], .0105, 8 if hero else 5, "Brass", True))
    for y in np.linspace(-.120, .120, 13 if hero else 5):
        z1 = float(np.interp(abs(y), [0, .05, .13], [.850, .845, .735])); z0 = float(np.interp(abs(y), [0, .10, .13], [.405, .410, .560]))
        c.add(tube([(B.x_at(y, z) - .006 + .010 * (1 - abs(y) / .14), y, z) for z in np.linspace(z0, z1, 9 if hero else 3)], .0048, 6 if hero else 4, "Brass"))
    c.add(body)
    cz = B.z_at(2.045, 0); k = 24 if hero else 10
    fl = np.array([((.040 if i % 2 else .034) * math.cos(a), (.040 if i % 2 else .034) * math.sin(a)) for i, a in enumerate(np.linspace(0, 2 * np.pi, k * 2, endpoint=False))])
    c.add(join(cyl((0, 0, .006), .026, .03, "z", k, "Brass"), bevel(prism(fl, "z", .018, .058, "Brass"), .002, 1), sphere((0, 0, .058), .034, k, "Brass", 1, 1, .35), sphere((0, 0, .066), .012, 10 if hero else 6, "Caliper", 1, 1, .6)).rot("y", 14).move(2.045, 0, cz - .004))
    # ---- wings
    wn = (12, 60, 12) if hero else (3, 10, 3); m_ = 4 if hero else 2
    F = wing_loft(2.34, .20, [(2.34, .52), (2.24, .69), (1.98, .800), (1.62, .850), (1.25, .815), (.85, .640), (.50, .440), (.20, .330)], .275, .275, .30, .16, wn, m_, 5 if hero else 2)
    R = wing_loft(-.52, -2.56, [(-.52, .400), (-.70, .580), (-1.00, .770), (-1.35, .820), (-1.70, .755), (-2.10, .600), (-2.40, .480), (-2.56, .400)], .215, .285, .22, .34, wn, m_, 5 if hero else 2)
    fy, ry = .645, .705
    fw = cut(F.solid(0, "Paint2"), prism(arch_outline(FX, .358, .398, hero), "y", -.02, .6, "Liner")).move(0, fy, 0)
    rw_ = cut(R.solid(0, "Paint2"), prism(arch_outline(RX, .358, .398, hero), "y", -.6, .120, "Liner"), prism(arch_outline(RX, .285, .392, hero, -.30, .74), "y", -.2, .6, "Liner")).move(0, ry, 0)
    LX = max(F.x_at(.06, .585), F.x_at(.06, .672)) + .012; fw = cut(fw, cyl((LX + .16, fy, .672), .108, .40, "x", 44 if hero else 14, "Paint2"))
    for p in (fw, rw_):
        p.ang = 50; c.add2(p)
    for x, z, r, fl_, y, L in ((FX, .358, .398, 1, fy, F), (RX, .285, .392, .74, ry, R)):
        c.add2(tube([(x + r * math.cos(a), y + max(L.y_at(x + r * math.cos(a), max(z + r * math.sin(a) * fl_, .31)), .05) - .002, z + r * math.sin(a) * fl_) for a in np.linspace(.0, np.pi, 34 if hero else 11)], .0075, 6 if hero else 4, "Brass"))
    for L, y, x0, x1 in ((F, fy, 2.22, .32), (R, ry, -.62, -2.46)):  # a bright line down the crest of each wing
        c.add2(tube([(x, y, L.z_at(x, 0) + .0005) for x in np.linspace(x0, x1, 40 if hero else 10)], .0055, 6 if hero else 4, "Brass"))
    c.add2(bevel(prism(rpoly([(.42, .56, .02), (.42, .875, .06), (-.62, .875, .06), (-.62, .56, .02)], 5), "z", .262, .300, "Paint2"), .012, 2))
    for y in np.linspace(.70, .84, 5 if hero else 2):
        c.add2(tube([(.38, y, .302), (-.58, y, .302)], .005, 5 if hero else 3, "Brass"))
    # lamps let into the wing noses, amber jewels beneath
    n = 44 if hero else 14
    lamp = [lathe([(0, -.22), (.070, -.20), (.108, -.08), (.114, .010), (.104, .012), (.092, -.026), (0, -.040)], n, "x", "Paint2"), lathe([(.098, .002), (.1155, -.002), (.119, .014), (.112, .027), (.100, .022)], n, "x", "Brass"), lathe([(0, -.05), (.05, -.034), (.095, .002), (.092, -.002), (.045, -.040), (0, -.055)], n, "x", "Chrome"),
            cyl((-.024, 0, 0), .074, .004, "x", n, "Head"), sphere((-.010, 0, 0), .024, 12 if hero else 6, "Head"), sphere((.006, 0, 0), .099, 22 if hero else 8, "Lens", .32, 1, 1)]
    for s in (1, -1):
        c.add(join(*lamp).move(LX, s * fy, .672))
        ax = F.x_at(0, .490); c.add(lathe([(.020, -.02), (.030, -.02), (.031, .008), (.022, .012)], 20 if hero else 8, "x", "Brass").move(ax, s * fy, .490), lathe([(0, .018), (.014, .014), (.022, .0), (.020, -.02), (0, -.02)], 8, "x", "Amber").move(ax, s * fy, .490))
    # ---- bumpers: one thin blade each end
    blade = lambda pts, z: tube(np.c_[bsp(pts, 34 if hero else 10), np.full(34 if hero else 10, z)], .0165, 10 if hero else 5, "Brass").scale(1, 1, 1)
    c.add(blade([(2.16, -.92), (2.30, -.86), (2.40, -.55), (2.42, 0), (2.40, .55), (2.30, .86), (2.16, .92)], .375))
    for s in (1, -1):
        c.add(tube([(2.40, s * .30, .375), (2.20, s * .30, .375)], .012, 6, "Metal"), blade([(-2.36, s * .93), (-2.56, s * .88), (-2.62, s * .66), (-2.60, s * .44)], .400), tube([(-2.60, s * .60, .40), (-2.38, s * .60, .40)], .012, 6, "Metal"))
    # ---- the seam: two halves of the shell riveted along the back, as they were at the factory
    top = lambda x: max(G.z_at(x, 0) if x < .52 else 0, B.z_at(x, 0))
    xs = np.linspace(.40, -2.22, 64 if hero else 14); hh = .034
    ring = [[(x, -.0085, top(x) - .03), (x, -.0060, top(x) + hh * f), (x, .0060, top(x) + hh * f), (x, .0085, top(x) - .03)] for x, f in zip(xs, smooth(.0, .12, (.40 - xs)) * smooth(0, .25, xs + 2.24))]
    c.add(skin(ring, "Paint"))
    if hero:
        for x in np.linspace(.26, -2.02, 34):
            for s in (1, -1):
                c.add(sphere((x, s * .0078, top(x) + .018), .0075, 8, "Brass", 1, .55, 1))
    c.add(skin([[(G.x_at(0, z) - .02, -.013, z), (G.x_at(0, z) + .009, -.008, z), (G.x_at(0, z) + .009, .008, z), (G.x_at(0, z) - .02, .013, z)] for z in np.linspace(.995, 1.345, 12 if hero else 4)], "Brass"))
    # ---- tail: the key, its boss, rubies in claw settings, the plate
    k = 40 if hero else 14
    c.add(lathe([(.043, .14), (.118, .14), (.112, .020), (.094, -.006), (.076, .002), (.060, -.012), (.043, -.012)], k, "x", "Brass").move(KX + .010, 0, KZ))
    if hero:
        for i in range(8):
            a = 2 * np.pi * (i + .5) / 8; c.add(cyl((KX + .010, .099 * math.cos(a), KZ + .099 * math.sin(a)), .0075, .012, "x", 10, "Accent"))
    c.add(key(hero).move(KX, 0, KZ), node="spin_key", pivot=(KX, 0, KZ))
    for s in (1, -1):
        for z, r, mt in ((.545, .046, "Tail"), (.452, .026, "Amber")):
            x = min(R.x_at(.0, z - r * .9, False), R.x_at(.0, z, False)) - .004
            gem = lathe([(0, -.030), (r * .55, -.028), (r, -.006), (r * .92, .018), (0, .018)], 8, "x", mt); gem.ang = 5
            c.add(gem.rot("x", 22.5).move(x + .002, s * (ry + .0), z), lathe([(r * .96, -.004), (r * 1.22, -.002), (r * 1.28, .05), (r * 1.10, .22), (0, .26), (0, .02), (r * .96, .02)], 28 if hero else 10, "x", "Brass").move(x + .002, s * ry, z))
            if hero:
                for i in range(6):
                    a = 2 * np.pi * i / 6; c.add(sphere((x - .006, s * ry + r * 1.03 * math.cos(a), z + r * 1.03 * math.sin(a)), .0065, 8, "Brass"))
    xp = B.x_at(0, .505, False)
    c.add(bevel(box(xp - .012, 0, .492, .016, .42, .110, "Trim"), .003, 1), box(xp - .0215, 0, .492, .006, .395, .092, "Plate"), bevel(box(xp - .026, 0, .562, .035, .12, .018, "Brass"), .005, 1))
    # ---- trim: door handles like the pushers of a chronograph, mirrors, script
    if hero:
        for s in (1, -1):
            y = B.y_at(-.40, .885); c.add(cyl((-.40, s * (y + .010), .885), .011, .040, "y", 14, "Brass"), bevel(box(-.375, s * (y + .034), .885, .115, .014, .024, "Brass"), .006, 2))
        for s0, s1 in ((-.40, -.09), (.09, .40)):
            c.add(tube([(G.x_at(y, 1.045 + .02 * q) + .012, y, 1.045 + .02 * q) for q, y in enumerate(np.linspace(s0, s1, 7))], .0048, 6, "Brass"))
        X, Z = .93, .845; e = .04; dx = math.degrees(math.atan2(B.y_at(X + e, Z) - B.y_at(X - e, Z), 2 * e)); dz = math.degrees(math.atan2(B.y_at(X, Z + e) - B.y_at(X, Z - e), 2 * e)); y = B.y_at(X, Z) + .005
        t_ = text("Huit Jours", .066, .002, "Brass", bold=.0010)
        c.add(t_.rot("x", dz).rot("z", 180 + dx).move(X, y, Z), t_.rot("x", dz).rot("z", -dx).move(X, -y, Z))
    for s in (1, -1):
        mx, my = .46, s * .545; mz = G.z_at(mx, .40) * 0 + B.z_at(.46, .50)
        c.add(tube(bsp([(mx, my, mz - .02), (mx + .02, my + s * .06, mz + .06), (mx + .02, my + s * .15, mz + .115)], 9 if hero else 4), .006, 6 if hero else 4, "Brass"), lathe([(0, .034), (.028, .028), (.050, .006), (.055, -.012), (.050, -.016), (0, -.014)], 28 if hero else 10, "x", "Brass").move(mx + .02, my + s * .16, mz + .125))
    c.add(box(-.05, 0, .265, 3.3, .80, .05, "Liner"))
    # ---- cabin: cream leather, one large clock
    interior(c, -.32, .56, .52, seat_mat="Seat", w=.275, dash_x=.27, dash_z=.965, dash_len=.22)
    zc, xc = .905, .148; q = 40 if hero else 12
    c.add(cyl((xc, 0, zc), .078, .02, "x", q, "Brass"), cyl((xc - .006, 0, zc), .070, .016, "x", q, "Cream"))
    if hero:
        for i in range(12):
            a = 2 * np.pi * i / 12; c.add(box(0, 0, .058, .002, .004 if i % 3 else .008, .014, "Gap", 0).rot("x", math.degrees(a)).move(xc - .015, 0, zc))
        c.add(box(0, 0, .022, .002, .007, .044, "Accent", 0).rot("x", -58).move(xc - .0165, 0, zc), box(0, 0, .028, .002, .005, .058, "Accent", 0).rot("x", 62).move(xc - .018, 0, zc))
    # ---- wheels: enamel dials with blued hands
    c.wheels(dict(R=.358, W=.175, rim_r=.238, rim_kw=dict(style="disc", n=1, dish=.0, center=-.0, lip=.014, bolts=0, mat="Rim", barrel="Rim", hub="Brass"), tyre_kw=dict(letters=None)))
    n = 60 if hero else 20
    for t in "FR":
        for p in c.nodes["wheel_" + t]["parts"]:
            p.M[p.M == MI["Accent"]] = MI["Brass"]
        y0 = .0875
        P = [lathe([(0, y0 + .020), (.10, y0 + .017), (.190, y0 + .006), (.212, y0 - .006), (.205, y0 - .016), (0, y0 - .016)], n, "y", "Cream"), lathe([(.204, y0 - .012), (.226, y0 - .014), (.224, y0 + .004), (.210, y0 + .010), (.203, y0 + .004)], n, "y", "Brass"),
             lathe([(0, y0 + .046), (.014, y0 + .044), (.024, y0 + .034), (.026, y0 + .018), (0, y0 + .018)], 24 if hero else 10, "y", "Brass"), sphere((0, y0 + .046, 0), .011, 12 if hero else 6, "Caliper", 1, .6, 1),
             lathe([(.262, y0 + .0065), (.292, y0 + .0065), (.292, y0 - .006), (.262, y0 - .006)], n, "y", "Cream")]
        yd = lambda r: float(np.interp(r, [0, .10, .19, .212], [y0 + .020, y0 + .017, y0 + .006, y0 - .006]))
        for i in range(12):
            a = 90 - 30 * i
            if hero:
                num = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")[i]
                P.append(text(num, .046, .0010, "Gap", bold=.0012).scale(-1, -1, 1).move(0, 0, .152).rot("y", a - 90).move(0, yd(.150) + .0015, 0))
            else:
                P.append(box(0, 0, .155, .012, .003, .040, "Gap", 0).rot("y", a - 90).move(0, yd(.150) + .001, 0))
        if hero:
            P.append(tube([(.188 * math.cos(u), yd(.188) + .001, .188 * math.sin(u)) for u in np.linspace(0, 2 * np.pi, 72, endpoint=False)], .0012, 4, "Gap", True))
        hand = lambda L, w_: prism(rpoly([(-.010, -.030, .004), (-w_, L * .55, .01), (-w_ * 1.9, L * .72, .01), (0, L, .0), (w_ * 1.9, L * .72, .01), (w_, L * .55, .01), (.010, -.030, .004)], 3), "y", y0 + .026, y0 + .030, "Accent")
        P += [hand(.105, .007).rot("y", -55), hand(.165, .005).rot("y", 60).move(0, .004, 0)]
        c.add(*P, node="wheel_" + t)
    return c
