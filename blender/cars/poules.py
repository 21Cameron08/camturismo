"""Cocotte Deux Poules Sport '68: a casserole foundry's idea of a car. Lid roof with a knob, separate wings, two hens."""
from kit.car import *
from kit import parts as pt

WB = 2.38
FX, RX = 1.20, -1.18
META = dict(id="poules", len=3.72, w=1.60, h=1.50, mid=-.02, wb=WB,
            axles=[dict(x=FX, y=.665, r=.300, w=.165, kit="F", steer=True), dict(x=RX, y=.655, r=.300, w=.165, kit="R")],
            exhaust=[[-.62, .74, .20]], head=[[1.60, .50, .835]], tail=[[-1.86, .50, .62]], eye=[-.10, .28, 1.20], rhd=False, popup=False)


def hen(hero, mat, comb=1.0):
    """A sitting hen, facing +x, origin under the breast."""
    n = 18 if hero else 8
    p = [sphere((0, 0, .085), .10, n, mat, 1.25, .88, .85)]
    p.append(skin([ring3e(c, a, b, n) for c, a, b in (((.055, 0, .10), .062, .060), ((.085, 0, .165), .046, .044), ((.098, 0, .215), .033, .032), ((.104, 0, .245), .020, .020))], mat))
    p.append(sphere((.108, 0, .238), .034, n, mat, 1.1, .85, 1))
    p.append(cyl((.156, 0, .230), .013, .036, "x", 8, "Brass", .002))
    p.append(prism(rpoly([(.075, .255), (.070, .285, .008), (.092, .276), (.098, .300, .008), (.113, .282), (.126, .292, .006), (.135, .258)], 3) * np.array([1, 1]), "y", -.006, .006, "Caliper"))
    p.append(sphere((.136, 0, .203), .012, 8, "Caliper", .8, .6, 1.5))
    for s in (1, -1):
        p.append(sphere((.124, s * .027, .244), .0055, 6, "Gloss"))
        p.append(sphere((-.018, s * .078, .098), .068, n, mat, 1.25, .28, .72))
    p.append(prism(rpoly([(-.07, .09), (-.165, .215, .03), (-.205, .185, .03), (-.19, .13, .03), (-.10, .05)], 5), "y", -.026, .026, mat))
    return join(*p)


def ring3e(c, rx, ry, n):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[c[0] + rx * np.cos(a), c[1] + ry * np.sin(a), np.full(n, c[2])]


def wing_loft(xf, xr, z, half, zb, df, dr, nu, ns, nc):
    lo = lambda d: [(a, max(b - d, zb + .02)) for a, b in z]
    return Loft(xf, xr, [dict(y=0, z=z, r=.5), dict(y=half * .66, z=lo(.012), r=.5), dict(y=half * .97, z=lo(.085), r=.45),
                         dict(y=half, z=[(a, zb + (b - zb) * .42) for a, b in z], r=.4), dict(y=half * .96, z=zb, r=.12), dict(y=0, z=zb, r=.1)],
                front=dict(d=df, p=2.3, prof=[(zb, .02), (.5, .0), (.7, .03), (.8, .06)], blend=.3), rear=dict(d=dr, p=2.6, prof=[(zb, .0), (.8, .0)], blend=.2), nu=nu, ns=ns, nc=nc)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.72, .10, .015), "Paint2": (.86, .78, .60), "Rim": (.86, .78, .60), "Seat": (.30, .07, .03), "Accent": (.86, .78, .60)}
    nu = (12, 56, 12) if hero else (5, 14, 5); ns, nc = (5, 6) if hero else (2, 2)
    # ---- the pot: narrow bonnet that swells into the cabin
    zt = [(1.64, .845), (1.50, .905), (1.15, .965), (.75, 1.005), (.4, 1.01), (-.6, .985), (-1.4, .955), (-1.84, .90)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(1.64, -1.84, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.64, .20), (1.1, .26), (.7, .36), (.3, .44), (-1.2, .44), (-1.84, .34)], z=ln(.010), r=.5),
        dict(y=[(1.64, .29), (1.1, .39), (.75, .52), (.45, .625), (-.4, .665), (-1.2, .655), (-1.84, .52)], z=[(1.64, .77), (1.1, .87), (.6, .93), (-.6, .925), (-1.4, .90), (-1.84, .85)], r=.34),
        dict(y=[(1.64, .315), (1.1, .42), (.75, .55), (.45, .655), (-.4, .695), (-1.2, .685), (-1.84, .555)], z=.66, r=.4),
        dict(y=[(1.64, .30), (1.1, .41), (.75, .54), (.45, .64), (-.4, .68), (-1.2, .67), (-1.84, .54)], z=[(1.64, .42), (1.0, .32), (-1.0, .32), (-1.84, .42)], r=.3),
        dict(y=[(1.64, .25), (1.1, .36), (.45, .58), (-1.2, .61), (-1.84, .48)], z=[(1.64, .34), (1.0, .235), (-1.0, .235), (-1.84, .345)], r=.2),
        dict(y=0, z=[(1.64, .34), (1.0, .235), (-1.0, .235), (-1.84, .345)], r=.1)],
        front=dict(d=.20, p=2.7, prof=[(.3, .06), (.45, .02), (.6, .0), (.75, .02), (.9, .10)], blend=.4),
        rear=dict(d=.26, p=2.9, prof=[(.3, .10), (.45, .03), (.65, .0), (.9, .04)], blend=.45), nu=nu, ns=ns, nc=nc)
    # ---- the lid: one arc from windscreen to number plate
    zr = [(.70, 1.30), (.50, 1.385), (.15, 1.455), (-.35, 1.475), (-.95, 1.44), (-1.45, 1.36), (-1.80, 1.26)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.72, -1.80, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.72, .36), (-.5, .40), (-1.80, .32)], z=lr(.012), r=.5),
        dict(y=[(.72, .53), (-.5, .565), (-1.80, .46)], z=lr(.055), r=.34),
        dict(y=[(.72, .565), (-.5, .605), (-1.80, .50)], z=lr(.15), r=.3),
        dict(y=[(.72, .600), (.3, .645), (-.5, .668), (-1.2, .648), (-1.80, .53)], z=.965, r=.2),
        dict(y=[(.72, .600), (.3, .645), (-.5, .668), (-1.2, .648), (-1.80, .53)], z=.80, r=.1), dict(y=0, z=.80, r=.1)],
        front=dict(d=.10, p=4.4, prof=[(.8, -.05), (.98, .0), (1.2, .15), (1.38, .28), (1.48, .36)]),
        rear=dict(d=.24, p=2.8, prof=[(.8, -.02), (.95, .0), (1.08, .09), (1.2, .24), (1.32, .46), (1.42, .72), (1.48, .95)]),
        nu=(nu[0], 40 if hero else 11, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.545, 1.025, .05), (-.502, 1.258, .08), (-.34, 1.332, .16), (.34, 1.332, .16), (.502, 1.258, .08), (.545, 1.025, .05)], 5)
    rw = rpoly([(-.36, 1.10, .06), (-.31, 1.315, .07), (.31, 1.315, .07), (.36, 1.10, .06)], 5)
    w1 = rpoly([(.475, 1.005, .04), (.245, 1.315, .07), (-.245, 1.345, .03), (-.255, 1.005, .03)], 5)
    w2 = rpoly([(-.315, 1.005, .03), (-.305, 1.345, .03), (-.70, 1.325, .09), (-.90, 1.17, .08), (-.93, 1.005, .03)], 5)
    w3 = rpoly([(-.985, 1.005, .025), (-.965, 1.155, .05), (-1.10, 1.11, .06), (-1.27, 1.005, .03)], 5)
    extra = []
    if hero:
        d1 = rpoly([(.60, .80), (.545, 1.01, .02), (.27, 1.352, .05), (-.265, 1.382, .02), (-.285, .80)], 5); d2 = rpoly([(-.285, .80), (-.265, 1.382, .02), (-.72, 1.355, .09), (-.94, 1.18, .08), (-.955, .80)], 5)
        extra = groove(d1, .006, "y", .5, 1.3) + groove(d2, .006, "y", .5, 1.3)
    glasshouse(c, G, [(ws, "x", .36, 1.6, False), (rw, "x", -2.6, -.9, False), (w1, "y", .45, 1.3, True), (w2, "y", .45, 1.3, True), (w3, "y", .45, 1.3, True)], extra=extra, frame=.013, frame_mat="Chrome")
    # enamel lid: raised bead, inner panel in the second colour, brass knob
    oval = lambda k, m=0: np.array([(-.40 + (.80 + m) * math.copysign(abs(math.cos(a)) ** k, math.cos(a)), (.435 + m) * math.copysign(abs(math.sin(a)) ** k, math.sin(a))) for a in np.linspace(0, 2 * np.pi, 72 if hero else 22, endpoint=False)])
    c.add(G.sheet(-.0025, prism(oval(.62), "z", 1.2, 1.7), mat="Paint2"))
    P = [(x, y, G.z_at(x, y)) for x, y in oval(.62)]
    c.add(tube(P, .012, 8 if hero else 5, "Paint", closed=True))
    if hero:
        c.add(tube([(x, y, G.z_at(x, y)) for x, y in (np.array([-.40, 0]) + (oval(.75) - np.array([-.40, 0])) * np.array([.36, .52]))], .006, 6, "Paint2", closed=True))
    zk = G.z_at(-.40, 0)
    c.add(lathe([(0, -.01), (.040, -.01), (.040, .004), (.017, .010), (.014, .026), (.040, .036), (.047, .048), (.040, .060), (.014, .066), (0, .067)], 32 if hero else 12, "z", "Brass").scale(1.4, 1.4, 1.4).move(-.40, 0, zk))
    # ---- lower body openings
    body = B.solid(0, "Paint")
    body = cut(body, bevel(box(-.42, 0, .84, 1.84, 1.18, .96, "Interior"), .05, 2))
    for x in (FX, RX):
        a = prism(arch_outline(x, .30, .335, hero), "y", .46, 1.6, "Liner"); body = cut(body, a, a.flipy())
    if hero:
        low = prism(np.array([(-4, 0), (4, 0), (4, 1.0), (-4, 1.0)]), "y", -2, 2, "Gap")
        f1 = rpoly([(.60, .32, .03), (.60, 1.2), (-.285, 1.2), (-.285, .32, .03)], 4); f2 = rpoly([(-.285, .32, .03), (-.285, 1.2), (-.955, 1.2), (-.955, .62, .12), (-.80, .32, .06)], 5)
        body = cut(body, *[inter(g, low) for g in groove(f1, .007, "y", .5, 1.4) + groove(f2, .007, "y", .5, 1.4)])
        body = cut(body, seam([(.66, .8), (.66, -.8)], .007, "z", .6, 1.4, B))
        boot = ring_prism(rpoly([(-.40, .47, .05), (-.40, .91, .10), (.40, .91, .10), (.40, .47, .05)], 5), .007, "x", -3, -1.5, "Gap"); body = cut(body, boot)
        for k in range(6):  # cooling louvres on the bonnet flanks
            x = 1.02 - k * .062; o = rpoly([(x, .705, .012), (x + .022, .85, .012), (x + .047, .85, .012), (x + .025, .705, .012)], 3); g = side(o, .2, 1.0)
            body = cut(body, B.pocket(g, .02, "Gap", "Gap"), B.pocket(g.flipy(), .02, "Gap", "Gap"))
    gr = rpoly([(-.215, .455, .06), (-.205, .74, .10), (0, .845, .16), (.205, .74, .10), (.215, .455, .06)], 6)
    grP = prism(gr, "x", 1.2, 3); body = cut(body, B.pocket(grP, .05, "Trim", "Mesh"))
    c.add(body)
    c.add(B.sheet(-.004, prism(offset(gr, .016), "x", 1.2, 3), minus=[prism(gr, "x", 1.0, 3.2)], mat="Chrome"))
    for z in np.linspace(.50, .78, 8 if hero else 5):
        ys = np.linspace(-1, 1, 9 if hero else 3) * (.205 if z < .72 else .205 - (z - .72) * 1.4)
        c.add(tube([(B.x_at(y, z) - .010, y, z) for y in ys], .0062, 6 if hero else 4, "Chrome"))
    hx = B.x_at(0, .66) + .008  # the badge: a hen in profile, standing on a flame
    if hero:
        c.add(cyl((hx, 0, .665), .052, .012, "x", 32, "Brass"), cyl((hx + .003, 0, .665), .045, .012, "x", 32, "Paint"))
        h_ = rpoly([(-.030, .000, .004), (-.034, .022, .006), (-.018, .010, .008), (.006, .010, .008), (.014, .026, .005), (.024, .022, .004), (.018, .008, .006), (.012, -.016, .010), (-.012, -.020, .010)], 3)
        c.add(prism(h_ + np.array([.004, .665]), "x", hx + .006, hx + .012, "Brass"))
    # pressed ribs along the bonnet
    for y in (np.linspace(-.24, .24, 7) if hero else (-.16, 0, .16)):
        c.add(tube([(x, y * (1 - .28 * smooth(.9, 1.55, x)), B.z_at(x, y * (1 - .28 * smooth(.9, 1.55, x))) - .001) for x in np.linspace(.74, 1.46 - abs(y) * .35, 18 if hero else 5)], .0085, 6 if hero else 4, "Paint"))
    if hero:  # leather bonnet strap
        c.add(B.sheet(-.006, prism(np.array([(1.12, -.6), (1.155, -.6), (1.155, .6), (1.12, .6)]), "z", .78, 1.4), mat="Seat"))
        for s in (1, -1):
            c.add(bevel(box(1.1375, s * .405, .79, .05, .012, .04, "Brass"), .004, 1))
    # ---- separate wings, as cast
    wn = (10, 34, 10) if hero else (4, 9, 4)
    F = wing_loft(1.70, .50, [(1.70, .50), (1.60, .625), (1.38, .735), (1.16, .755), (.92, .69), (.70, .56), (.50, .42)], .172, .27, .24, .12, wn, 4 if hero else 2, 5 if hero else 2)
    R = wing_loft(-.70, -1.70, [(-.70, .50), (-.84, .645), (-1.05, .735), (-1.28, .735), (-1.50, .66), (-1.70, .50)], .150, .27, .16, .16, wn, 4 if hero else 2, 5 if hero else 2)
    fy, ry = .628, .640
    af = prism(arch_outline(FX, .30, .335, hero), "y", -.6, .6, "Liner"); fw = cut(F.solid(0, "Paint"), af).move(0, fy, 0)
    ari = prism(arch_outline(RX, .30, .335, hero), "y", -.6, .118, "Liner"); aro = prism(arch_outline(RX, .235, .325, hero, -.35, .80), "y", -.2, .6, "Liner")
    rwg = cut(R.solid(0, "Paint"), ari, aro).move(0, ry, 0)
    for p in (fw, rwg):
        p.ang = 50; c.add2(p)
    # rolled wing edges
    for x, z, r, fl, y, L in ((FX, .30, .335, 1, fy, F), (RX, .235, .325, .80, ry, R)):
        pts = []
        for a in np.linspace(-.02, np.pi + .02, 28 if hero else 9):
            px, pz = x + r * math.cos(a), z + r * math.sin(a) * fl; pts.append((px, y + max(L.y_at(px, max(pz, .30)), .05) - .002, pz))
        c.add2(tube(pts, .0075, 6 if hero else 4, "Paint"))
    # ---- lamps on their bar, bumpers, spots
    c.add(tube([(1.395, -.50, .80), (1.40, 0, .80), (1.395, .50, .80)], .017, 10 if hero else 5, "Chrome"))
    n = 36 if hero else 12
    lamp = [lathe([(0, -.13), (.035, -.125), (.072, -.09), (.093, -.03), (.096, .02), (.088, .025), (.080, -.02), (0, -.03)], n, "x", "Paint"), lathe([(.084, .014), (.100, .012), (.103, .028), (.090, .040), (.084, .036)], n, "x", "Chrome"), cyl((.014, 0, 0), .085, .008, "x", n, "Head"), sphere((.018, 0, 0), .086, 20 if hero else 8, "Lens", .30, 1, 1)]
    for s in (1, -1):
        c.add(join(*lamp).move(1.475, s * .495, .835), tube([(1.40, s * .495, .80), (1.43, s * .495, .78), (1.44, s * .495, .76)], .013, 6, "Chrome"))
        sp = join(lathe([(0, -.06), (.045, -.05), (.060, -.01), (.062, .02), (.052, .022), (0, .0)], n, "x", "Chrome"), cyl((.014, 0, 0), .054, .008, "x", n, "Amber"), sphere((.016, 0, 0), .054, 16 if hero else 8, "Lens", .3, 1, 1))
        c.add(sp.move(1.80, s * .20, .475), box(1.79, s * .20, .395, .02, .02, .07, "Metal", 0))
        wx, k = 1.40, 16 if hero else 8  # torpedo side lamps on the wing crests
        c.add(lathe([(0, -.075), (.012, -.062), (.022, -.028), (.026, .010), (.022, .014), (0, .008)], k, "x", "Chrome").move(wx, s * fy, F.z_at(wx, 0) + .020), sphere((wx + .010, s * fy, F.z_at(wx, 0) + .020), .021, k, "Amber", 1.2, 1, 1))
    bar = lambda x0, z, w, cur, sg: tube(bsp([(x0 - sg * cur, -w, z), (x0 - sg * cur * .25, -w * .82, z), (x0, -w * .4, z), (x0, w * .4, z), (x0 - sg * cur * .25, w * .82, z), (x0 - sg * cur, w, z)], 24 if hero else 8), .023, 10 if hero else 5, "Chrome")
    c.add(bar(1.775, .365, .74, .16, 1), bar(-1.905, .40, .70, .16, -1))
    for s in (1, -1):
        for x, z in ((1.785, .365), (-1.915, .40)):
            c.add(bevel(prism(rpoly([(-.022, -.075, .02), (-.022, .085, .02), (.022, .085, .02), (.022, -.075, .02)], 4), "x", x - .022, x + .024, "Chrome").move(0, s * .34, z), .008, 2), tube([(x, s * .34, z), (x - .12 * np.sign(x), s * .32, z), (x - .26 * np.sign(x), s * .30, z)], .014, 6, "Trim"))
    # ---- tail: round lamps, plate, egg certificate
    for s in (1, -1):
        for y, z, m, r in ((.475, .665, "Tail", .046), (.475, .555, "Amber", .032)):
            x = B.x_at(y, z, False)
            c.add(cyl((x - .004, s * y, z), r + .010, .035, "x", n // 2 * 2, "Chrome"), sphere((x - .020, s * y, z), r, 18 if hero else 8, m, .45, 1, 1))
    xp = B.x_at(0, .60, False)
    c.add(box(xp - .010, 0, .60, .012, .46, .105, "Plate"), bevel(box(xp - .02, 0, .675, .04, .14, .022, "Chrome"), .006, 1))
    if hero:
        c.add(text("COCOTTE", .045, .003, "Chrome", bold=.004).rot("z", -90).move(B.x_at(.16, .745, False) - .004, .20, .745))
        c.add(text("2P SPORT", .036, .003, "Chrome", bold=.003).rot("z", -90).move(B.x_at(-.16, .745, False) - .004, -.21, .745))
        for x in (.16, -.72):  # door handles
            c.add2(bevel(box(x, B.y_at(x, .90) + .014, .885, .11, .018, .022, "Chrome"), .006, 2))
        for s0, s1 in ((-.40, -.02), (.04, .42)):
            c.add(tube([(G.x_at(y, 1.02 + .016 * k) + .010, y, 1.02 + .016 * k) for k, y in enumerate(np.linspace(s0, s1, 7))], .005, 6, "Chrome"))
    c.add2(pt.mirror_stalk(.50, .775, 1.02, .05, .13, .09, (.52, .62, .96), "Chrome", hero, .022))
    # sill, exhaust along the left flank, underbody
    c.add2(bevel(box(-.24, .665, .285, .86, .05, .035, "Trim"), .010, 2))
    c.add(tube(bsp([(.50, .50, .20), (.30, .66, .20), (-.30, .70, .20), (-.55, .73, .20), (-.66, .76, .20)], 16 if hero else 6), .024, 10 if hero else 6, "Metal"), pt.exhaust(-.66, .755, .20, .028, .10, "Chrome", hero).rot("z", -14, (-.66, .755, 0)))
    c.add(box(-.05, 0, .245, 2.9, .92, .05, "Liner"))
    # ---- cabin, passengers
    interior(c, -.06, .60, .56, seat_mat="Seat", w=.27, dash_x=.44, dash_z=.985, dash_len=.18)
    c.add(bevel(box(-.93, 0, .72, .42, 1.10, .12, "Seat"), .04, 3), bevel(box(-1.20, 0, .90, .10, 1.10, .36, "Seat").rot("y", -14, (-1.20, 0, .72)), .035, 3))
    for s, m in ((1, "Cone"), (-1, "Cream")):
        c.add(hen(hero, m).rot("z", s * 14).scale(1.12, 1.12, 1.12).move(-.90, s * .27, .83))
        k = 26 if hero else 10
        c.add(lathe([(.135, -.03), (.175, .06), (.190, .07), (.176, .078), (.160, .062), (.125, -.02), (0, -.02), (0, -.03)], k, "z", "Wood").scale(1, .92, 1).move(-.90, s * .27, .805))
    wk = dict(rim_r=.192, rim_kw=dict(style="round", n=10, dish=.026, center=-.004, lip=.014, bolts=0, mat="Rim", spoke_w=.62), tyre_kw=dict(letters=None))
    c.wheels(dict(R=.300, W=.165, **wk))
    for t in "FR":
        c.add(lathe([(0, .090), (.035, .087), (.070, .074), (.092, .050), (.088, .044), (0, .044)], 36 if hero else 12, "y", "Chrome"), node="wheel_" + t)
    return c
