"""Dolcevia Sei Gusti: six flavours, six wheels, six cylinders. A working gelato van built to a rally budget."""
from kit.car import *
from kit import parts as pt

FX, MX, RX = 1.42, -.72, -1.46
META = dict(id="seigusti", len=4.62, w=1.92, h=3.02, mid=-.02, wb=2.51,
            axles=[dict(x=FX, y=.775, r=.315, w=.225, kit="F", steer=True), dict(x=MX, y=.775, r=.315, w=.245, kit="R"), dict(x=RX, y=.775, r=.315, w=.245, kit="R")],
            exhaust=[[-2.0, .93, .32], [-2.0, -.93, .32]], head=[[2.02, .60, .72]], tail=[[-2.28, .74, .86]], eye=[.92, .40, 1.62])


def wafer(p, n, hero):
    return p


def cone99(hero):
    """Soft serve cone, origin at the tip, z up."""
    n = 40 if hero else 14
    out = [lathe([(0, 0), (.03, .0), (.205, .50), (.225, .515), (.225, .60), (.205, .615), (.0, .615)], n, "z", "Cone")]
    if hero:  # waffle ribs
        for d in (1, -1):
            for k in range(10):
                pts = []
                for t in np.linspace(.06, .97, 16):
                    a = 2 * np.pi * k / 10 + d * 2.0 * t; r = .03 + .175 * t + .003
                    pts.append((r * math.cos(a), r * math.sin(a), .5 * t))
                out.append(tube(pts, .0075, 5, "Cone"))
        for k in range(24):
            a = 2 * np.pi * k / 24
            out.append(box(.226 * math.cos(a), .226 * math.sin(a), .558, .012, .012, .085, "Cone"))
    turns, N = 3.4, 120 if hero else 40  # the swirl
    P, R = [], []
    for t in np.linspace(0, 1, N):
        a = 2 * np.pi * turns * t; rr = .150 * (1 - t) ** .85
        P.append((rr * math.cos(a), rr * math.sin(a), .665 + .40 * t ** .95)); R.append(.098 * (1 - t) ** .72 + .008)
    out.append(tube(P, np.array(R), 14 if hero else 7, "Cream"))
    out.append(lathe([(0, .60), (.17, .60), (.15, .72), (.09, .88), (.0, .98)], n, "z", "Cream"))
    fl = bevel(box(0, 0, .22, .05, .05, .44, "Wood"), .008, 1).rot("y", 24).rot("z", 35).move(-.02, .06, .74)
    out.append(fl)
    if hero:
        for k in range(5):
            out.append(box(0, 0, .06 + .08 * k, .056, .056, .012, "Interior").rot("y", 24).rot("z", 35).move(-.02, .06, .74))
    return join(*out)


def horn_speaker(hero):
    n = 28 if hero else 10
    return join(lathe([(.02, -.10), (.035, -.10), (.045, -.02), (.075, .06), (.135, .12), (.128, .125), (.066, .065), (.02, .0)], n, "x", "Cream"), cyl((-.13, 0, 0), .05, .08, "x", n // 2, "Metal"), cyl((-.02, 0, -.09), .014, .14, "z", 8, "Metal"))


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.42, .74, .56), "Paint2": (.93, .87, .74), "Accent": (.72, .035, .13), "Seat": (.45, .03, .08)}
    nu = (16, 70, 10) if hero else (6, 20, 4); ns, nc = (5, 6) if hero else (2, 2)
    B = Loft(2.14, -2.28, [
        dict(y=0, z=[(2.14, .98), (2.0, 1.05), (1.7, 1.085), (-2.28, 1.10)], r=.5),
        dict(y=[(2.14, .5), (-2.28, .5)], z=[(2.14, .975), (2.0, 1.045), (1.7, 1.08), (-2.28, 1.095)], r=.5),
        dict(y=[(2.14, .84), (1.2, .865), (-2.28, .855)], z=[(2.14, .95), (2.0, 1.02), (1.7, 1.06), (-2.28, 1.08)], r=.30),
        dict(y=[(2.14, .885), (1.2, .905), (-2.28, .89)], z=[(2.14, .86), (1.7, .96), (-2.28, .98)], r=.25),
        dict(y=[(2.14, .895), (1.2, .915), (-2.28, .90)], z=.58, r=.4),
        dict(y=[(2.14, .87), (1.2, .895), (-2.28, .88)], z=[(2.14, .30), (-1, .30), (-2.28, .34)], r=.35),
        dict(y=[(2.14, .80), (1.2, .83), (-2.28, .80)], z=[(2.14, .20), (0, .20), (-1.6, .21), (-2.28, .29)], r=.25),
        dict(y=0, z=[(2.14, .20), (0, .20), (-1.6, .21), (-2.28, .29)], r=.1)],
        front=dict(d=.42, p=2.9, prof=[(.15, .06), (.3, .0), (.6, .0), (.85, .03), (1.05, .10)], blend=.8),
        rear=dict(d=.16, p=5, prof=[(.2, .05), (.4, .0), (1.1, .0)], blend=.4),
        nu=nu, ns=ns, nc=nc)
    zr = [(1.98, 1.86), (1.8, 1.98), (1.3, 2.07), (0, 2.10), (-1.8, 2.09), (-2.26, 2.02)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(2.02, -2.27, [
        dict(y=0, z=zr, r=.5), dict(y=[(2.02, .5), (-2.27, .5)], z=lr(.012), r=.5),
        dict(y=[(2.02, .74), (1, .775), (-2.27, .77)], z=lr(.055), r=.36),
        dict(y=[(2.02, .80), (1, .835), (-2.27, .83)], z=lr(.21), r=.3),
        dict(y=[(2.02, .865), (1, .888), (-2.27, .875)], z=1.06, r=.2),
        dict(y=[(2.02, .865), (1, .888), (-2.27, .875)], z=.9, r=.1), dict(y=0, z=.9, r=.1)],
        front=dict(d=.42, p=2.8, prof=[(.9, -.04), (1.06, .02), (1.4, .17), (1.8, .38), (2.1, .55)], blend=1.6),
        rear=dict(d=.16, p=5, prof=[(.9, 0), (1.1, .0), (2.1, .05)], blend=.4), nu=nu, ns=ns, nc=nc)
    # ---- glass: wide split screen, doors, serving hatch (right), oval port (left), rear pair
    w1 = rpoly([(.018, 1.17, .02), (.018, 1.80, .02), (.68, 1.775, .10), (.80, 1.17, .08)], 6)
    fd = rpoly([(1.52, 1.16, .05), (1.28, 1.765, .08), (.58, 1.80, .05), (.56, 1.16, .05)], 6)
    rr_ = rpoly([(.10, 1.25, .05), (.10, 1.74, .05), (.66, 1.74, .08), (.66, 1.25, .08)], 5)
    ov = spline_poly([(-.55, 1.30), (-.55, 1.80), (-1.60, 1.80), (-1.60, 1.30)], 36 if hero else 12)
    hatch = rpoly([(.26, 1.20, .04), (.26, 1.84, .04), (-1.72, 1.84, .04), (-1.72, 1.20, .04)], 4)
    wins = [(w1, "x", .8, 2.4, True), (fd, "y", .6, 1.3, True), (rr_, "x", -3, -1.9, True), (ov, "y", .6, 1.3, False)]
    extra = [prism(hatch, "y", -1.3, -.6, "Chrome")]
    if hero:
        extra += groove(rpoly([(1.64, 1.1), (1.34, 1.81, .08), (.53, 1.845, .05), (.51, .95), (1.64, .95)], 5), .006, "y", .68, 1.3)
    glasshouse(c, G, wins, mat="Paint2", extra=extra, frame=.018, frame_mat="Chrome", inner="Cream")
    # ---- lower body
    body = arches(B.solid(0, "Paint"), hero, [(x, .315, .365) for x in (FX, MX, RX)], .52)
    body = cut(body, bevel(box(1.02, 0, 1.0, 1.35, 1.58, 1.0, "Interior"), .05, 2), box(-.98, 0, 1.05, 2.35, 1.62, .62, "Cream"))
    if hero:
        door = rpoly([(1.60, .60, .12), (1.62, 1.2), (.52, 1.2), (.52, .32, .05), (1.02, .32, .05)], 6)
        below = prism(np.array([(-3, 0), (3, 0), (3, 1.12), (-3, 1.12)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, below) for g in groove(door, .007, "y", .78, 1.4)])
        body = cut(body, ring_prism(rpoly([(-.74, .38, .04), (-.74, 1.4), (.74, 1.4), (.74, .38, .04)], 4), .007, "x", -4, -2.2, "Gap"), prism(np.array([(-.003, .38), (.003, .38), (.003, 1.4), (-.003, 1.4)]), "x", -4, -2.2, "Gap"))
    ml = (MX + RX) / 2
    c.add2(*[flare(B, x, .315, .365, .055, .115, .225, hero, box=.8, low="Accent", zlow=.298, xlim=lm) for x, lm in ((FX, (-9, 9)), (MX, (ml, 9)), (RX, (-9, ml)))])
    # face
    gr = prism(rpoly([(-.36, .42, .05), (-.40, .60, .07), (.40, .60, .07), (.36, .42, .05)], 6), "x", 1.5, 3)
    lo = prism(rpoly([(-.62, .235, .03), (-.62, .345, .04), (.62, .345, .04), (.62, .235, .03)], 5), "x", 1.5, 3)
    body = cut(body, B.pocket(gr, .06, "Chrome", "Mesh"), B.pocket(lo, .09, "Trim", "Mesh"))
    for k in range(4 if hero else 2):
        z = .455 + k * (.036 if hero else .07)
        c.add(B.sheet(.02, prism(np.array([(-.36, z), (.36, z), (.36, z + .010), (-.36, z + .010)]), "x", 1.5, 3), mat="Chrome"))
    # cream chevron dropping into the nose, band round the waist
    v = prism(rpoly([(-1.2, 1.3), (-1.2, .866), (-.78, .866, .1), (-.42, .80, .1), (0, .635, .08), (.42, .80, .1), (.78, .866, .1), (1.2, .866), (1.2, 1.3)], 6), "x", 1.30, 3)
    c.add(*split_multi(body, [(v, "Paint2"), (prism(np.array([(1.302, .868), (-3, .905), (-3, 1.4), (1.302, 1.4)]), "y", -2, 2), "Paint2"),
                              (prism(np.array([(-3, .1), (3, .1), (3, .285), (-3, .31)]), "y", -2, 2), "Accent")]))
    c.add2(B.sheet(-.005, side(np.array([(1.42, .856), (1.42, .874), (-2.12, .911), (-2.12, .893)]), .5), mat="Chrome"))
    cv = np.array([(.0, .628), (.42, .794), (.72, .866), (.86, .866), (1.0, .866), (1.2, .866)])
    c.add2(B.sheet(-.005, prism(stroke(bsp(cv, 20), .018), "x", 1.42, 3), mat="Chrome"))
    for s in (1, -1):
        x = B.x_at(.60, .72); yaw = s * 14
        L = join(cyl((-.03, 0, 0), .125, .10, "x", 40 if hero else 14, "Chrome", .118), cyl((.022, 0, 0), .102, .012, "x", 36 if hero else 14, "Head"), sphere((.024, 0, 0), .102, 24 if hero else 10, "Lens", .30, 1, 1))
        if hero:  # little chrome eyebrow
            L = join(L, inter(lathe([(.120, -.03), (.134, -.03), (.134, .065), (.120, .065)], 40, "x", "Chrome"), box(0, 0, .16, .4, .4, .24, "Chrome")))
        c.add(L.rot("z", yaw).move(x + .01, s * .60, .72))
        x2 = B.x_at(.70, .53)
        c.add(cyl((x2 + .005, s * .70, .53), .04, .03, "x", 20 if hero else 8, "Amber").rot("z", yaw, (x2, s * .70, .53)))
    c.add(lathe([(0, .0), (.075, .0), (.07, .012), (0, .02)], 32 if hero else 12, "x", "Accent").move(B.x_at(0, .72) - .002, 0, .715), text("6", .11, .004, "Chrome").rot("z", 90).move(B.x_at(0, .72) + .022, 0, .715))
    # serious hardware: splitter, sills, diffuser
    c.add(bevel(prism(rpoly([(2.26, -.35, .3), (2.02, -.88, .16), (1.80, -.97, .03), (1.80, .97, .03), (2.02, .88, .16), (2.26, .35, .3)], 8), "z", .145, .180, "Trim"), .008, 2))
    c.add2(bevel(prism(rpoly([(1.0, .84), (.96, .985, .03), (-.28, .985, .03), (-.32, .84)], 4), "z", .15, .19, "Trim"), .008, 2))
    c.add(prism(rpoly([(-1.86, .15), (-2.36, .30), (-2.36, .33), (-1.86, .19)], 1), "y", -.76, .76, "Trim"))
    for y in np.linspace(-.66, .66, 5):
        c.add(prism(rpoly([(-1.90, .14), (-2.42, .15, .03), (-2.42, .33), (-1.90, .18)], 3), "y", y - .008, y + .008, "Trim"))
    # side pipes, three a side: one per cylinder
    for s in (1, -1):
        for k in range(3):
            z = .285 + k * .0; x0 = -1.94 - .10 * k
            c.add(pt.exhaust(0, 0, 0, .030, .16, "Chrome", hero).rot("z", s * -62).move(-1.93 - .085 * k, s * .905, .30))
    # rear lamps, plate, badge
    for s in (1, -1):
        for z, m in ((.92, "Tail"), (.80, "Amber"), (.68, "Tail")):
            c.add(cyl((-2.283, s * .80, z), .046, .03, "x", 28 if hero else 10, "Chrome"), sphere((-2.297, s * .80, z), .040, 18 if hero else 8, m, .4, 1, 1))
    c.add(box(-2.287, 0, .56, .012, .42, .11, "Plate"))
    c.add(text("DOLCEVIA", .10, .004, "Accent").rot("z", -90).move(-2.286, 0, .97))
    # ---- serving hatch: awning, counter, tubs, menu
    aw = []
    ns_ = 13
    for i in range(ns_):
        x0, x1 = .30 - (2.06 / ns_) * i, .30 - (2.06 / ns_) * (i + 1)
        pr = bsp([(-.80, 1.90), (-1.02, 1.93), (-1.30, 1.84), (-1.52, 1.68)], 8)
        up = np.vstack([pr, (pr + np.array([0, -.014]))[::-1]])
        aw.append(prism(up, "x", x1, x0, "Accent" if i % 2 == 0 else "White"))
        if hero:
            sc = circle((x0 + x1) / 2, 1.68, (x0 - x1) / 2, 10, 180, 360); aw.append(prism(sc, "y", -1.525, -1.512, "Accent" if i % 2 == 0 else "White"))
    c.add(*aw)
    for x in (.24, -1.70):
        c.add(tube([(x, -.86, 1.62), (x, -1.48, 1.69)], .010, 6, "Chrome"))
    c.add(bevel(box(-.73, -.98, 1.175, 2.02, .34, .035, "Chrome"), .010, 2))
    flav = ["Paint", "Accent", "Cream", "Wood", "Cone", "Curtain"]
    for i, f in enumerate(flav):
        x = .06 - i * .31
        c.add(bevel(box(x, -.66, 1.20, .27, .24, .10, "Metal"), .01, 1), sphere((x, -.66, 1.245), .125, 16 if hero else 7, f, 1, .9, .62))
    c.add(box(-.73, .10, 1.45, 1.9, .02, .70, "Cream"))
    if hero:
        c.add(text("SEI GUSTI", .20, .004, "Accent").move(-.73, .085, 1.62), text("pistacchio  lampone  fior di latte", .072, .002, "Interior").move(-.73, .085, 1.46), text("cioccolato  nocciola  turbo", .072, .002, "Interior").move(-.73, .085, 1.36))
        for k in range(7):  # stacked cones on the counter
            c.add(cyl((-1.55, -.98, 1.23 + k * .028), .03, .05, "z", 12, "Cone", .042))
    ya, yb = G.y_at(.02, 1.36), G.y_at(.02, 1.60); lean = math.degrees(math.atan2(ya - yb, .24))
    c.add(text("Sei Gusti", .25, .004, "Accent").rot("z", 180).rot("x", lean).move(.0, (ya + yb) / 2 + .001, 1.48))
    # ---- roof: sign, speakers, cone, wafer wing
    for s in (1, -1):
        sg = bevel(prism(rpoly([(.30, 2.05), (.26, 2.32, .06), (-1.56, 2.32, .06), (-1.60, 2.05)], 5), "y", s * .60 - .035, s * .60 + .035, "Cream"), .012, 2)
        t = text("GELATO DA CORSA", .165, .006, "Accent", bold=.003)
        c.add(sg, (t.rot("z", 180) if s > 0 else t).move(-.65, s * .638, 2.185))
    for s in (1, -1):
        c.add(horn_speaker(hero).rot("z", s * 12).move(1.30, s * .46, 2.17))
    c.add(cone99(hero).scale(.98, .98, .92).rot("y", 6).move(.80, 0, 2.02), lathe([(0, -.02), (.16, -.02), (.12, .07), (.07, .10), (0, .10)], 28 if hero else 12, "z", "Chrome").move(.80, 0, 2.06))
    wf = skin([[(-1.86 + dx, y, 2.36 + dz) for dx, dz in ((.0, .012), (-.36, .085), (-.36, .055), (.0, -.018))] for y in (-.86, .86)], "Cone"); c.add(bevel(wf, .006, 1))
    if hero:  # wafer grid
        for y in np.linspace(-.80, .80, 15):
            c.add(tube([(-1.865, y, 2.375), (-2.215, y, 2.446)], .007, 5, "Cone"))
        for t in np.linspace(.08, .92, 5):
            c.add(tube([(-1.86 - .36 * t, -.85, 2.374 + .073 * t), (-1.86 - .36 * t, .85, 2.374 + .073 * t)], .007, 5, "Cone"))
    for s in (1, -1):
        c.add(bevel(prism(rpoly([(-1.78, 2.22, .02), (-1.80, 2.44, .03), (-2.26, 2.52, .03), (-2.26, 2.26, .03)], 4), "y", s * .87 - .008, s * .87 + .008, "Accent"), .003, 1))
        c.add(tube([(-1.95, s * .42, 2.05), (-1.98, s * .42, 2.37)], .018, 8, "Chrome"))
    # mirrors, bumper, wipers, handles
    c.add2(pt.mirror_stalk(1.70, 1.06, 1.36, .06, .15, .22, (1.52, .86, 1.24), "Chrome", hero, .028))
    if hero:
        for s0, s1 in ((-.62, -.06), (.06, .62)):
            c.add(tube([(G.x_at(y, 1.18 + .02 * k) + .012, y, 1.18 + .02 * k) for k, y in enumerate(np.linspace(s0, s1, 7))], .006, 6, "Trim"))
        c.add2(bevel(box(.66, .915, .80, .14, .025, .03, "Chrome"), .008, 2))
    c.add(box(-.1, 0, .23, 3.6, 1.3, .06, "Liner"))
    interior(c, .88, .92, .66, seat_mat="Seat", w=.40, dash_x=1.50, dash_z=1.16, dash_len=.30)
    k = dict(rim_r=.195, rim_kw=dict(style="round", n=10, dish=.03, center=.0, lip=.012, bolts=0, mat="Paint2", cap="Chrome", spoke_w=.85), tyre_kw=dict(letters=None))
    c.wheels(dict(R=.315, W=.225, **k), dict(R=.315, W=.245, **k))
    for tag, W in (("F", .225), ("R", .245)):
        c.add(lathe([(0, W / 2 + .018), (.05, W / 2 + .012), (.078, W / 2 - .01), (.07, W / 2 - .03), (0, W / 2 - .02)], 32 if hero else 12, "y", "Chrome"), node="wheel_" + tag)
    return c
