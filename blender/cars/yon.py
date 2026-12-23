"""Kazehaya Yon '78: a farm pickup the size of a wardrobe. Engine behind the back axle, shrine gate behind the cab, 24 cabbages."""
from kit.car import *
from kit import parts as pt

WB = 1.90
FX, RX = .99, -.91
R_, W_ = .264, .150
DY = -.31
DK = .640   # deck height
META = dict(id="yon", len=3.30, w=1.42, h=1.86, mid=-.01, wb=WB,
            axles=[dict(x=FX, y=.600, r=R_, w=W_, kit="F", steer=True), dict(x=RX, y=.600, r=R_, w=W_, kit="R")],
            exhaust=[[-1.63, .36, .30]], head=[[1.60, .475, .735]], tail=[[-1.76, .53, .52]], eye=[.63, DY, 1.405], rhd=True, popup=False, hood=[1.50, 1.18])


def cabbage(r, hero, rng):
    """Stem down. A tight heart, and outer leaves that have been out in the weather."""
    if not hero:
        return sphere((0, 0, 0), r * 1.04, 8, "Cream", 1, 1, .92)
    out = [sphere((0, 0, .004), r * .97, 16, "Cream", 1, 1, .93)]
    a0 = rng.uniform(0, 6.28)
    for i in range(7):
        top = i < 3; az = a0 + i * 2.4 + rng.uniform(-.25, .25); half = 1.15 if top else 1.25; e1 = rng.uniform(1.05, 1.35) if top else rng.uniform(.25, .60)
        m, h = 9, 8; rings = []
        for u in np.linspace(-1, 1, m):
            o = []
            for t in np.linspace(0, 1, h):
                el = -1.35 + (e1 + 1.35) * t * (1 - .22 * u * u); w = half * math.sin(min(1.0, .25 + t * 1.1) * math.pi / 2) * (1 - .35 * t ** 4)
                lift = (.006 + .004 * i * .5) + (.028 if not top else .008) * t ** 5 + .0045 * math.sin(u * 9 + i) * t ** 2 + .0035 * math.exp(-(u * 6) ** 2)
                q = r + lift; A = az + u * w
                o.append((q * math.cos(el) * math.cos(A), q * math.cos(el) * math.sin(A), q * .94 * math.sin(el)))
            o = np.array(o); n = o / np.linalg.norm(o, axis=1, keepdims=True)
            rings.append(np.vstack([o, (o - n * .0035)[::-1]]))
        out.append(skin(rings, "Cream" if top and i != 1 else "Curtain"))
    return join(*out)


def bell(hero):
    """The firm's first product: a bicycle bell, dome up, thumb lever to the right."""
    n = 32 if hero else 10
    return join(lathe([(0, .036), (.018, .034), (.034, .022), (.040, .002), (.0425, -.004), (.040, -.004), (.032, .016), (.016, .028), (0, .030)], n, "z", "Chrome"),
                cyl((0, 0, -.006), .034, .010, "z", n, "Metal"), cyl((0, 0, .037), .006, .008, "z", 12, "Brass"),
                tube([(0, -.030, -.004), (.006, -.054, -.002), (.004, -.066, .004)], .0045, 6, "Chrome"))


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.40, .56, .43), "Paint2": (.80, .78, .70), "Rim": ((.80, .78, .70), 0, .35, 1, {}), "Accent": (.70, .075, .02), "Cream": (.42, .56, .22), "Curtain": (.13, .26, .075), "Cone": (.52, .36, .18), "Seat": (.09, .10, .11), "Interior": (.085, .085, .08)}
    rng = np.random.default_rng(24)
    nu = (12, 44, 6) if hero else (4, 8, 2); ns, nc = (5, 6) if hero else (1, 2)
    # ---- cab: a soft box standing on the front wheels
    B = Loft(1.60, .175, [
        dict(y=0, z=[(1.6, .990), (.17, 1.000)], r=.5),
        dict(y=[(1.6, .42), (.17, .46)], z=[(1.6, .988), (.17, .998)], r=.45),
        dict(y=[(1.6, .625), (1.0, .655), (.17, .660)], z=[(1.6, .965), (.17, .978)], r=.30),
        dict(y=[(1.6, .668), (1.0, .696), (.17, .700)], z=[(1.6, .860), (.17, .875)], r=.35),
        dict(y=[(1.6, .672), (1.0, .702), (.17, .704)], z=.60, r=.35),
        dict(y=[(1.6, .660), (1.0, .690), (.17, .692)], z=.40, r=.30),
        dict(y=[(1.6, .60), (.17, .640)], z=[(1.6, .325), (.17, .325)], r=.2),
        dict(y=0, z=.325, r=.1)],
        front=dict(d=.150, p=3.5, prof=[(.30, .045), (.42, .012), (.60, .0), (.80, .012), (.92, .034), (1.0, .060)], blend=.45),
        rear=dict(d=.035, p=7, prof=[(.3, 0), (1.0, 0)], blend=.1), nu=nu, ns=ns, nc=nc)
    zr = [(1.55, 1.700), (1.30, 1.735), (.9, 1.760), (.5, 1.765), (.17, 1.750)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(1.555, .180, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.55, .36), (.17, .40)], z=lr(.004), r=.5),
        dict(y=[(1.55, .520), (.17, .560)], z=lr(.030), r=.38),
        dict(y=[(1.55, .570), (.17, .608)], z=lr(.110), r=.35),
        dict(y=[(1.55, .640), (.9, .668), (.17, .672)], z=.970, r=.2),
        dict(y=[(1.55, .640), (.9, .668), (.17, .672)], z=.80, r=.1), dict(y=0, z=.80, r=.1)],
        front=dict(d=.150, p=3.3, prof=[(.8, -.02), (.97, .012), (1.2, .070), (1.55, .185), (1.72, .262), (1.77, .31)]),
        rear=dict(d=.05, p=6, prof=[(.8, .0), (1.77, .012)]), nu=(nu[0], 26 if hero else 6, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.585, 1.035, .07), (-.500, 1.630, .09), (.500, 1.630, .09), (.585, 1.035, .07)], 6)
    dw = rpoly([(1.300, 1.035, .06), (1.155, 1.600, .08), (.360, 1.620, .07), (.330, 1.035, .06)], 6)
    rw = rpoly([(-.500, 1.120, .05), (-.470, 1.590, .06), (.470, 1.590, .06), (.500, 1.120, .05)], 5)
    door = rpoly([(1.360, .62, .05), (1.372, 1.00, .02), (1.205, 1.668, .09), (.310, 1.690, .06), (.268, 1.00), (.262, .385, .03), (.560, .385, .06), (.690, .575, .16), (1.0, .640, .20)], 6)
    lo_, hi_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((0, 1.02), (.975, 2.2)))
    extra = [inter(g, hi_) for g in groove(door, .0065, "y", .40, 1.3)] if hero else []
    sh = glasshouse(c, G, [(ws, "x", .9, 1.9, False), (dw, "y", .4, 1.3, True), (rw, "x", 0, .4, False)], extra=extra, frame=.017)
    c.nodes["body"]["parts"].remove(sh)  # cream roof above the gutter
    c.add(*split(sh, prism(np.array([(-1, 1.688), (.21, 1.685), (.5, 1.694), (.9, 1.688), (1.30, 1.660), (2, 1.660), (2, 3), (-1, 3)]), "y", -2, 2)))
    body = arches(B.solid(0, "Paint"), hero, [(FX, R_, .318)], inner=.42)
    body = cut(body, bevel(box(.845, 0, .90, 1.19, 1.24, .56, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(door, .0065, "y", .60, 1.3)])
        for s in (1, -1):  # one pressed line along the flank, so the panel does not drum
            body = cut(body, inter(tube([(1.45, s * (B.y_at(1.45, .800) + .004), .800), (.9, s * (B.y_at(.9, .806) + .004), .806), (.20, s * (B.y_at(.20, .812) + .004), .812)], .0085, 8, "Paint"), box(.8, 0, .8, 1.30, 3, .3, "Paint")))
    # face: a dark band with round lamps at either end, so it always looks mildly surprised
    band = rpoly([(-.300, .690, .03), (-.300, .780, .03), (.300, .780, .03), (.300, .690, .03)], 5)
    body = cut(body, B.pocket(prism(band, "x", 1.3, 2), .016, "Trim", "Trim"))
    n = 40 if hero else 14
    lx = B.x_at(.475, .735)
    for s in (1, -1):
        body = cut(body, cyl((lx, s * .475, .735), .099, .16, "x", n, "Trim"))
    c.add(body)
    lamp = join(lathe([(0, -.075), (.080, -.065), (.098, -.03), (.1035, .010), (.098, .022), (.088, .018), (.082, -.012), (0, -.028)], n, "x", "Chrome"),
                cyl((-.010, 0, 0), .078, .006, "x", n, "Head"), sphere((.002, 0, 0), .086, 22 if hero else 8, "Lens", .30, 1, 1))
    for s in (1, -1):
        c.add(lamp.rot("z", s * 5).move(lx + .008, s * .475, .735))
        ind = prism(rpoly([(s * .400, .548, .018), (s * .400, .600, .018), (s * .595, .600, .018), (s * .595, .548, .018)], 4), "x", 1.2, 2)
        c.add(B.sheet(-.010, ind, mat="Amber"), B.sheet(-.007, prism(rpoly([(s * .392, .540, .022), (s * .392, .608, .022), (s * .603, .608, .022), (s * .603, .540, .022)], 4), "x", 1.2, 2), minus=[ind], mat="Trim"))
    if hero:
        c.add(text("KAZEHAYA", .062, .004, "White", bold=.0035).rot("z", 90).move(B.x_at(0, .735) - .013, 0, .735))
        for k in range(4):  # breathing slots, low in the middle
            z = .500 + k * .024; c.add(B.sheet(-.001, prism(rpoly([(-.20, z, .005), (-.20, z + .011, .005), (.20, z + .011, .005), (.20, z, .005)], 3), "x", 1.2, 2), mat="Gap"))
        x0 = B.x_at(0, .875); c.add(cyl((x0 + .001, 0, .875), .040, .010, "x", 32, "Chrome"), cyl((x0 + .004, 0, .875), .033, .010, "x", 32, "Accent"), prism(rpoly([(-.018, .862, .002), (-.016, .874, .004), (-.008, .892, .006), (.008, .892, .006), (.016, .874, .004), (.018, .862, .002)], 4), "x", x0 + .008, x0 + .011, "White"), sphere((x0 + .009, 0, .858), .0045, 8, "White"))
    # bumper: a cream plank, bent once
    bx = [(B.x_at(y, .42) + .034, y) for y in np.linspace(-.63, .63, 17 if hero else 7)]
    bo = rpoly([(1.322, -.655), (1.322, -.716, .01), (1.425, -.714, .035), *bx, (1.425, .714, .035), (1.322, .716, .01), (1.322, .655)], 6)
    bm = bevel(prism(bo, "z", .350, .470, "Paint2"), .016, 3); c.add(bm)
    c.add(bevel(box(B.x_at(0, .41) + .036, 0, .410, .012, .36, .105, "Plate"), .002, 1))
    # ---- the deck and its three gates
    c.add(bevel(box(-.735, 0, DK - .022, 1.76, 1.36, .044, "Trim"), .006, 1))
    if hero:
        c.add(*[box(-.735, y, DK + .004, 1.68, .034, .008, "Trim", 0) for y in np.linspace(-.56, .56, 11)])

    def gate(L_, h, m="Paint", k=3):
        """Pressed panel in the x-z plane, outer face +y at y=0, foot at z=0."""
        p = bevel(prism(rpoly([(-L_ / 2, 0, .012), (-L_ / 2, h, .018), (L_ / 2, h, .018), (L_ / 2, 0, .012)], 4), "y", -.026, 0, m), .005, 2)
        if hero:
            w = (L_ - .10) / k
            for i in range(k):
                a = -L_ / 2 + .05 + i * w; o = rpoly([(a + .022, .060, .03), (a + .022, h - .055, .03), (a + w - .022, h - .055, .03), (a + w - .022, .060, .03)], 5)
                p = cut(p, bevel(prism(o, "y", -.007, .1, m), .004, 1))
        return p
    H = .292
    for s in (1, -1):
        g = gate(1.70, H).move(-.735, .700, DK - .012); c.add(g if s > 0 else g.flipy())
        for x in (-.10, -.735, -1.37):  # hinges below, rope hooks under those
            c.add(bevel(box(x, s * .703, DK - .010, .085, .020, .050, "Trim"), .006, 1), cyl((x, s * .712, DK - .020), .011, .11, "x", 12 if hero else 6, "Metal"))
            if hero:
                c.add(tube(bsp([(x + .17, s * .690, DK - .03), (x + .17, s * .712, DK - .055), (x + .17, s * .728, DK - .045), (x + .17, s * .730, DK - .02)], 10), .006, 6, "Metal"))
    rg = gate(1.345, H, k=1).rot("z", 90).move(-1.603, 0, DK - .012); c.add(rg)
    xg = -1.603
    for s in (1, -1):  # corner posts and over-centre latches
        c.add(bevel(box(-1.590, s * .688, DK + .140, .034, .034, .305, "Trim"), .006, 1), bevel(box(.128, s * .688, DK + .140, .034, .030, .305, "Trim"), .006, 1))
        if hero:
            c.add(bevel(box(-1.530, s * .712, DK + .205, .110, .012, .030, "Metal"), .004, 1), tube(bsp([(-1.49, s * .716, DK + .205), (-1.47, s * .735, DK + .200), (-1.44, s * .738, DK + .150)], 9), .007, 7, "Metal"), bevel(box(xg - .010, s * .610, DK + .205, .012, .09, .026, "Metal"), .004, 1))
    if hero:
        c.add(text("KAZEHAYA", .118, .003, "Accent", bold=.004).rot("z", -90).move(xg + .006, 0, DK + .137))
    # ---- under the deck: rails, tank, tool box, the engine hung out at the back
    c.add2(bevel(box(-.70, .36, .545, 1.86, .075, .11, "Trim"), .008, 1))
    for x in (-.20, -.72, -1.25):
        c.add(box(x, 0, .565, .07, 1.30, .05, "Trim"))
    c.add(bevel(box(-.21, .555, .475, .50, .24, .20, "Trim"), .03, 3), cyl((-.02, .682, .50), .034, .03, "y", 24 if hero else 8, "Metal"))
    c.add(bevel(box(-.24, -.555, .480, .42, .24, .19, "Metal"), .012, 2))
    if hero:
        c.add(bevel(box(-.24, -.678, .515, .36, .008, .085, "Trim"), .003, 1), cyl((-.24, -.686, .515), .012, .02, "y", 12, "Chrome"))
    k = 24 if hero else 9  # mudguards over the back wheels
    for s in (1, -1):
        rr = .318; a_ = np.linspace(-.12, np.pi + .12, k); ring = [np.array([(RX + (rr + e) * math.cos(t), y, R_ + (rr + e) * .98 * math.sin(t)) for e, y in ((0, s * .50), (.008, s * .50), (.008, s * .690), (0, s * .690))]) for t in a_]
        c.add(skin(ring, "Trim"))
        for x in (FX - .39, RX - .355):
            c.add(box(x, s * .600, .262, .008, .175, .185, "Rubber", 0))
    ap = bevel(box(-1.585, 0, .500, .030, 1.36, .150, "Paint"), .010, 2); c.add(ap)
    c.add(bevel(box(-1.625, 0, .392, .050, 1.30, .058, "Paint2"), .012, 2), *[box(-1.60, s * .40, .43, .03, .05, .09, "Trim", 0) for s in (1, -1)])
    for s in (1, -1):  # tail lamps: three small rounds a side, all from the same box
        for y, m in ((.590, "Tail"), (.488, "Amber"), (.386, "Reverse")):
            c.add(cyl((-1.602, s * y, .500), .047, .020, "x", 28 if hero else 10, "Chrome"), sphere((-1.608, s * y, .500), .040, 16 if hero else 8, m, .42, 1, 1))
    c.add(bevel(box(-1.606, 0, .500, .014, .42, .112, "Trim"), .003, 1), box(-1.615, 0, .500, .006, .36, .105, "Plate"))
    c.add(bevel(box(-1.33, .03, .400, .40, .52, .24, "Metal"), .03, 2))  # engine: a twin, lying down
    if hero:
        for x in np.linspace(-1.50, -1.16, 9):
            c.add(box(x, .03, .400, .008, .56, .26, "Metal", 0))
        fan = lathe([(.030, -.05), (.115, -.05), (.128, -.03), (.128, .03), (.115, .05), (.030, .05)], 32, "x", "Accent").move(-1.40, -.36, .42); c.add(fan)  # the rice-dryer fan
        c.add(tube(bsp([(-1.40, -.36, .54), (-1.38, -.25, .565), (-1.36, -.08, .545), (-1.35, .0, .50)], 14), .030, 12, "Rubber"))
    c.add(tube(bsp([(-1.18, .20, .33), (-1.30, .34, .295), (-1.50, .36, .295), (-1.64, .36, .300)], 14 if hero else 5), .024, 10 if hero else 5, "Metal"), pt.exhaust(-1.650, .36, .300, .027, .06, "Chrome", hero))
    # ---- the gate behind the cab. The trade word for this frame is torii. Kazehaya looked it up.
    tx, tz = .075, 1.700; m = 14 if hero else 6
    for s in (1, -1):
        c.add(tube([(tx, s * .600, DK - .02), (tx, s * .590, 1.2), (tx, s * .575, tz)], .0215, m, "Accent"), cyl((tx, s * .600, DK + .035), .030, .08, "z", m, "Gap"))
    bar = lambda z, half, up, h, d, mt: skin([rpoly([(-d, -h, .004), (-d * 1.12, h, .004), (d * 1.12, h, .004), (d, -h, .004)], 2) @ np.array([[1, 0, 0], [0, 0, 1]]) + np.array([tx, y, z + up * abs(y / half) ** 3]) for y in np.linspace(-half, half, 23 if hero else 7)], mt)
    c.add(bar(tz + .018, .672, .028, .020, .030, "Accent"), bar(tz + .046, .700, .034, .0095, .040, "Gap"), bar(1.520, .622, 0, .017, .019, "Accent"))
    c.add(bevel(box(tx, 0, 1.612, .022, .050, .150, "Accent"), .004, 1))
    for z in (.82, 1.00, 1.18, 1.36):  # the bars that keep a shifting load out of the driver's neck
        c.add(tube([(tx, -.594, z), (tx, 0, z), (tx, .594, z)], .0095, 8 if hero else 4, "Accent"))
    c.add(bell(hero).scale(1.9, 1.9, 1.9).move(tx - .012, .30, 1.405), tube([(tx, .30, 1.51), (tx - .006, .30, 1.49), (tx - .012, .30, 1.475)], .007, 6, "Metal"))
    # ---- the load: four crates of six
    def crate(cx, cy, L_, Wd, h=.215):
        z0 = DK + .012; t = .013; out = []
        for z in (z0 + .034, z0 + .108, z0 + .182):
            for sx in (1, -1):
                out.append(box(cx + sx * L_ / 2, cy, z, t, Wd, .056, "Cone", 0))
            for sy in (1, -1):
                out.append(box(cx, cy + sy * Wd / 2, z, L_ - t, t, .056, "Cone", 0))
        for sx in (1, -1):
            for sy in (1, -1):
                out.append(box(cx + sx * (L_ / 2 - .022), cy + sy * (Wd / 2 - .022), z0 + h / 2, .030, .030, h, "Wood", 0))
        out.append(box(cx, cy, z0 + .008, L_ - .01, Wd - .01, .012, "Cone", 0))
        return [bevel(p, .003, 1) if hero else p for p in out]
    for ix, cx in enumerate((-.265, -.755)):
        for cy in (.325, -.325):
            c.add(*crate(cx, cy, .455, .620))
            for i in range(2):
                for j in range(3):
                    r = .099 + .006 * rng.random(); c.add(cabbage(r, hero, rng).rot("x", rng.uniform(-16, 16)).rot("y", rng.uniform(-16, 16)).move(cx + (i - .5) * .212, cy + (j - 1) * .196, DK + .165 + rng.uniform(-.004, .010)))
    if hero:
        rope = lambda y: tube(bsp([(tx - .005, y, 1.00), (-.10, y, .935), (-.265, y + .012, .925), (-.51, y - .01, .905), (-.755, y + .01, .925), (-1.00, y, .86), (-1.12, y, .70), (-1.20, y, DK + .02)], 30), .0065, 7, "Paint2")
        c.add(rope(.12), rope(-.13))
    # at the back: a pair of boots, a hoe, and a folded sack
    for s, yaw in ((1, 5), (-1, -9)) if hero else ():
        q = lambda a, b, z, r1, r2: np.c_[a + r1 * np.cos(np.linspace(0, 2 * np.pi, 20, endpoint=False)), b + r2 * np.sin(np.linspace(0, 2 * np.pi, 20, endpoint=False)), np.full(20, z)]
        shaft = skin([q(0, 0, .02, .045, .040), q(0, 0, .09, .044, .040), q(.0, 0, .17, .050, .046), q(.002, 0, .27, .058, .052), q(.002, 0, .275, .050, .044), q(0, 0, .18, .042, .038)], "White")
        foot = skin([q(.055, 0, .000, .105, .044), q(.055, 0, .020, .108, .047), q(.050, 0, .055, .092, .042), q(.030, 0, .085, .060, .036)], "White")
        sole = skin([q(.055, 0, -.004, .108, .046), q(.055, 0, .010, .111, .050)], "Accent")
        c.add(join(shaft, foot, sole).rot("z", 180 + yaw).move(-1.335, -.44 + s * .062, DK + .014))
    c.add(tube([(-1.545, .52, DK + .02), (-.80, .612, DK + .285), (-.02, .640, DK + .37)], .0125, 8 if hero else 5, "Wood"), bevel(box(-1.535, .505, DK + .065, .016, .150, .110, "Metal"), .004, 1).rot("x", -8, (-1.53, .505, DK + .05)))
    if hero:
        c.add(*[bevel(box(-1.34, .16, DK + .022 + .024 * i, .30 - .01 * i, .42 - .012 * i, .022, "Seat"), .009, 2).rot("z", 3 * i - 3, (-1.34, .16, 0)) for i in range(3)])
    # ---- cab hardware: mirrors on long arms, handles, wipers, aerial, steps
    for s in (1, -1):
        A = [(1.360, s * .672, .985), (1.430, s * .770, 1.120), (1.430, s * .795, 1.200)]
        c.add(tube(bsp(A, 10 if hero else 4), .0085, 8 if hero else 5, "Trim"), tube(bsp([(1.225, s * .610, 1.480), (1.38, s * .755, 1.455), (1.430, s * .795, 1.390)], 10 if hero else 4), .0075, 8 if hero else 5, "Trim"))
        c.add(pt.mirror_stalk(1.425, s * .800, 1.295, .035, .135, .215, None, "Trim", hero, .015))
        if hero:
            y = B.y_at(.40, .905); c.add(bevel(box(.415, s * (y + .003), .905, .135, .010, .052, "Trim"), .004, 1), bevel(box(.415, s * (y + .014), .909, .110, .018, .022, "Chrome"), .006, 2))
    if hero:
        for y0, y1 in ((-.46, .02), (.06, .52)):
            c.add(tube([(G.x_at(y, 1.050 + .024 * k_) + .011, y, 1.050 + .024 * k_) for k_, y in enumerate(np.linspace(y0, y1, 7))], .0055, 6, "Trim"), cyl((G.x_at(y0, 1.02) + .010, y0, 1.024), .013, .03, "x", 12, "Trim"))
        c.add(tube([(1.32, .600, 1.55), (1.22, .612, 1.85), (1.10, .62, 2.10)], .003, 5, "Chrome"))
        for s in (1, -1):  # rain gutter
            c.add(tube(bsp([(1.300, s * G.y_at(1.300, 1.655), 1.662), (.9, s * G.y_at(.9, 1.68), 1.690), (.5, s * G.y_at(.5, 1.69), 1.697), (.21, s * G.y_at(.21, 1.68), 1.685)], 16), .0065, 6, "Paint2"))
    interior(c, .665, .80, .600, rhd=True, seat_mat="Seat", w=.31, dash_x=1.235, dash_z=1.075, dash_len=.15)
    if hero:  # a charm on the mirror, a clock on the dash
        c.add(bevel(box(1.150, 0, 1.560, .020, .150, .045, "Trim"), .006, 1), tube([(1.145, 0, 1.54), (1.145, 0, 1.47)], .0018, 4, "Accent"), bevel(box(1.145, 0, 1.445, .008, .032, .048, "Accent"), .003, 1))
    c.add(box(.60, 0, .345, .9, .84, .06, "Liner"))
    wk = dict(rim_r=.156, rim_kw=dict(style="round", n=8, dish=.022, center=-.018, lip=.012, bolts=4, spoke_w=1.05, mat="Rim", barrel="Rim", hub="Chrome"), tyre_kw=dict(letters=None))
    c.wheels(dict(R=R_, W=W_, **wk))
    for t in "FR":
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
