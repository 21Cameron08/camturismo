"""Hemvik Lagom 2.3 T '92: a family estate designed around a wardrobe. Spirit level in the grille, elkhound in the back."""
from kit.car import *
from kit import parts as pt

WB = 2.76
FX, RX = 1.48, -1.28
META = dict(id="lagom", len=4.84, w=1.78, h=1.52, mid=0, wb=WB,
            axles=[dict(x=FX, y=.755, r=.318, w=.205, kit="F", steer=True), dict(x=RX, y=.755, r=.318, w=.205, kit="R")],
            exhaust=[[-2.42, .52, .27]], head=[[2.40, .63, .70]], tail=[[-2.40, .74, .78]], eye=[.02, .37, 1.17], rhd=False, popup=False)


def dog(hero):
    """A grey elkhound, sitting, facing +x. Origin on the floor under the rump. She is not an ornament; she is on the option list."""
    n = 22 if hero else 9
    e = lambda c, a, b, d: (np.array(c), a, b, d)
    def ring(c, rx, ry, tilt):
        a = np.linspace(0, 2 * np.pi, n, endpoint=False); p = np.c_[rx * np.cos(a), ry * np.sin(a), np.zeros(n)]
        t = math.radians(tilt); return np.c_[p[:, 0] * math.cos(t), p[:, 1], -p[:, 0] * math.sin(t)] + np.array(c)
    P = [skin([ring(*q) for q in (((-.03, 0, .02), .07, .06, 0), ((-.01, 0, .06), .15, .125, 0), ((.01, 0, .15), .165, .135, 8), ((.06, 0, .26), .14, .115, 22), ((.105, 0, .35), .118, .10, 28), ((.130, 0, .43), .098, .090, 24), ((.142, 0, .50), .082, .080, 14), ((.146, 0, .545), .060, .062, 8))], "Cone")]
    P.append(sphere((.178, 0, .315), .085, n, "Cream", .72, .92, 1.45))  # chest
    P.append(sphere((.128, 0, .455), .100, n, "Cone", .98, 1.0, .80))  # ruff
    P.append(sphere((.162, 0, .578), .084, n, "Cone", 1.06, 1.0, .92))
    aa = np.linspace(0, 2 * np.pi, n, endpoint=False)
    P.append(skin([np.c_[np.full(n, x), r * .92 * np.cos(aa), z + r * np.sin(aa)] for x, r, z in ((.185, .064, .562), (.232, .049, .552), (.272, .036, .546), (.290, .024, .545))], "Cream"))
    P.append(sphere((.290, 0, .557), .0155, 10 if hero else 6, "Gloss"))
    for s in (1, -1):
        ear = [[(.140 + dx * k - .010 * (1 - k), s * (.050 + dy * k + .010 * (1 - k)), z) for dx, dy in ((.016, -.034), (.022, .0), (.012, .036), (-.018, .030), (-.024, .0), (-.014, -.028))] for z, k in ((.615, 1.0), (.652, .84), (.688, .52), (.712, .14))]
        P.append(skin(ear, "Cone"))
        P.append(sphere((.232, s * .037, .594), .0095, 8, "Gloss"))
        P.append(sphere((.128, s * .078, .300), .070, n, "Cone", .95, .72, 1.35))
        P.append(tube(bsp([(.138, s * .080, .28), (.166, s * .078, .19), (.178, s * .074, .09), (.182, s * .072, .02)], 9 if hero else 4), [.050, .046, .040, .036, .032, .029, .027, .026, .026] if hero else .036, n // 2, "Cream"))
        P.append(sphere((.200, s * .072, .024), .034, n // 2 * 2, "Cream", 1.4, .9, .62))
        P.append(sphere((.035, s * .105, .090), .098, n, "Cone", 1.22, .62, .95)); P.append(sphere((.130, s * .125, .024), .034, n // 2 * 2, "Cream", 1.7, .9, .66))
    tail = bsp([(-.13, 0, .09), (-.215, 0, .10), (-.262, .005, .19), (-.235, .012, .285), (-.150, .020, .295), (-.128, .026, .225), (-.175, .030, .205)], 22 if hero else 7)
    P.append(tube(tail, np.interp(np.linspace(0, 1, len(tail)), [0, .3, .7, 1], [.030, .042, .038, .014]), 12 if hero else 5, "Cream"))
    P.append(lathe([(.0, -.013), (.093, -.013), (.093, .013), (.0, .013)], n, "z", "Curtain").rot("y", 24).move(.136, 0, .492))
    return join(*P)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.76, .55, .20), "Paint2": (.030, .030, .034), "Seat": (.16, .15, .14), "Accent": (.62, .80, .10), "Cone": (.17, .165, .16), "Cream": (.50, .48, .44), "Curtain": (.45, .03, .03), "Rim": (.55, .56, .58)}
    nu = (10, 84, 10) if hero else (3, 20, 3); ns, nc = (5, 6) if hero else (1, 2)
    zt = [(2.40, .815), (2.30, .845), (1.9, .885), (1.4, .915), (.95, .945), (.6, .955), (-1.5, .960), (-2.42, .955)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(2.40, -2.40, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.40, .56), (-2.42, .56)], z=ln(.003), r=.4),
        dict(y=[(2.40, .79), (1, .812), (-1, .815), (-2.42, .80)], z=ln(.018), r=.16),
        dict(y=[(2.40, .832), (1, .858), (-1, .862), (-2.42, .840)], z=ln(.090), r=.18),
        dict(y=[(2.40, .838), (1, .866), (-1, .870), (-2.42, .846)], z=.60, r=.35),
        dict(y=[(2.40, .832), (1, .860), (-1, .862), (-2.42, .838)], z=[(2.40, .33), (-1, .32), (-2.42, .36)], r=.3),
        dict(y=[(2.40, .78), (1, .812), (-1, .815), (-2.42, .77)], z=[(2.40, .215), (0, .205), (-1.4, .215), (-2.42, .285)], r=.2),
        dict(y=0, z=[(2.40, .215), (0, .205), (-1.4, .215), (-2.42, .285)], r=.1)],
        front=dict(d=.15, p=6.5, prof=[(.15, .05), (.32, .0), (.60, .015), (.72, .03), (.84, .085)], blend=.5),
        rear=dict(d=.12, p=7.5, prof=[(.2, .07), (.38, .0), (.60, .0), (.80, .006), (1.0, .02)], blend=.4), nu=nu, ns=ns, nc=nc)
    zr = [(.52, 1.385), (.35, 1.425), (0, 1.450), (-1.0, 1.462), (-1.9, 1.450), (-2.32, 1.425)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.98, -2.385, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.98, .46), (-2.385, .48)], z=lr(.006), r=.45),
        dict(y=[(.98, .605), (-.4, .628), (-2.385, .620)], z=lr(.026), r=.26),
        dict(y=[(.98, .640), (-.4, .668), (-2.385, .662)], z=lr(.090), r=.26),
        dict(y=[(.98, .782), (-.4, .806), (-2.385, .792)], z=.925, r=.2),
        dict(y=[(.98, .782), (-.4, .806), (-2.385, .792)], z=.72, r=.1), dict(y=0, z=.72, r=.1)],
        front=dict(d=.16, p=4.6, prof=[(.7, -.12), (.94, .02), (1.10, .16), (1.40, .46), (1.48, .55)]),
        rear=dict(d=.13, p=6, prof=[(.7, .0), (.96, .0), (1.10, .035), (1.42, .165), (1.48, .20)]),
        nu=(nu[0], 40 if hero else 9, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.700, .985, .05), (-.585, 1.375, .06), (.585, 1.375, .06), (.700, .985, .05)], 5)
    rw = rpoly([(-.600, 1.010, .05), (-.545, 1.350, .05), (.545, 1.350, .05), (.600, 1.010, .05)], 5)
    w1 = rpoly([(.660, .985, .03), (.315, 1.365, .05), (-.400, 1.380, .025), (-.415, .985, .025)], 5)
    w2 = rpoly([(-.490, .985, .025), (-.475, 1.380, .025), (-1.240, 1.378, .025), (-1.275, .985, .025)], 5)
    w3 = rpoly([(-1.350, .985, .025), (-1.315, 1.376, .025), (-2.075, 1.360, .05), (-2.165, .985, .05)], 5)
    d1 = rpoly([(.735, .27, .04), (.755, .90, .02), (.735, .955), (.345, 1.412, .06), (-.440, 1.425, .02), (-.455, .27, .04)], 5)
    d2 = rpoly([(-.455, .27, .04), (-.440, 1.425, .02), (-1.275, 1.422, .02), (-1.315, .955), (-1.315, .90, .03), (-1.02, .62, .20), (-.93, .27, .06)], 5)
    tg = rpoly([(-.655, .56, .04), (-.675, .955, .02), (-.590, 1.402, .05), (.590, 1.402, .05), (.675, .955, .02), (.655, .56, .04)], 5)
    hi_, lo_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.935, 2), (0, .958)))
    extra = []
    if hero:
        extra = [inter(g, hi_) for g in groove(d1, .006, "y", .5, 1.3) + groove(d2, .006, "y", .5, 1.3)] + [ring_prism(tg, .007, "x", -3, -1.9, "Gap")]
    glasshouse(c, G, [(ws, "x", .3, 1.8, False), (rw, "x", -3, -1.8, False), (w1, "y", .45, 1.3, True), (w2, "y", .45, 1.3, True), (w3, "y", .45, 1.3, True)], extra=extra, frame=.016)
    for a, b in ((-.4075, -.4825), (-1.2575, -1.3325)):  # blacked-out pillars between the side glass
        q = prism(np.array([(a + .0, .990), (a + .012, 1.376), (b + .012, 1.376), (b, .990)]), "y", .45, 1.3); g = G.sheet(-.0012, q, mat="Trim"); c.add(g, g.flipy())
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, .318, .372), (RX, .318, .372)], inner=.50)
    body = cut(body, bevel(box(-.72, 0, .90, 3.0, 1.46, 1.06, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(d1, .0065, "y", .74, 1.4) + groove(d2, .0065, "y", .74, 1.4)])
        body = cut(body, inter(ring_prism(rpoly([(2.6, -.775), (.985, -.785, .03), (.985, .785, .03), (2.6, .775)], 4), .0065, "z", .70, 1.3, "Gap"), prism(np.array([(.5, .795), (3, .795), (3, 2), (.5, 2)]), "y", -2, 2, "Gap")))
        body = cut(body, inter(ring_prism(tg, .007, "x", -3, -2.2, "Gap"), lo_))
    # face: upright grille with a spirit level, square lamps with their own wipers
    gp = prism(rpoly([(-.400, .605, .012), (-.400, .785, .012), (.400, .785, .012), (.400, .605, .012)], 3), "x", 1.9, 3)
    lampq = lambda s: prism(rpoly([(s * .440, .612, .012), (s * .440, .778, .012), (s * .720, .778, .012), (s * .720, .612, .012)], 3), "x", 1.9, 3)
    ind = lambda s: prism(rpoly([(s * .732, .612, .008), (s * .732, .775, .008), (s * .95, .775, .008), (s * .95, .612, .008)], 3), "x", 2.13, 3)
    body = cut(body, B.pocket(gp, .055, "Trim", "Mesh"), *[B.pocket(lampq(s), .045, "Trim", "Chrome") for s in (1, -1)], *[B.pocket(ind(s), .014, "Trim", "Chrome") for s in (1, -1)])
    for s in (1, -1):
        c.add(B.sheet(.022, lampq(s), mat="Head"), B.sheet(.003, lampq(s), mat="Lens"), B.sheet(.002, ind(s), mat="Amber"))
        if hero:
            x = B.x_at(.58, .60) + .004
            c.add(tube([(x, s * .690, .606), (x + .008, s * .60, .660), (x + .006, s * .470, .735)], .0042, 6, "Trim"), tube([(x + .006, s * .665, .640), (x + .010, s * .565, .690), (x + .006, s * .465, .740)], .0055, 5, "Rubber"), cyl((x - .004, s * .692, .604), .012, .03, "x", 12, "Trim"))
    frame = lambda q, w, m, d=-.006: B.sheet(d, prism(offset(q, w), "x", 1.9, 3), minus=[prism(q, "x", 1.8, 3.1)], mat=m)
    c.add(frame(rpoly([(-.400, .605, .012), (-.400, .785, .012), (.400, .785, .012), (.400, .605, .012)], 3), .013, "Chrome"))
    for y in np.linspace(-.375, .375, 26 if hero else 7):
        c.add(box(B.x_at(y, .695) - .022, y, .695, .018, .0045, .176, "Trim", 0))
    for z in (.650, .740) if hero else ():
        c.add(tube([(B.x_at(y, z) - .014, y, z) for y in np.linspace(-.39, .39, 9)], .003, 4, "Trim"))
    xg = B.x_at(0, .695)
    c.add(bevel(box(xg - .004, 0, .695, .022, .800, .034, "Chrome"), .004, 1), bevel(box(xg + .008, 0, .695, .012, .220, .044, "Chrome"), .005, 1))
    if hero:  # the vial: a bubble between two lines
        c.add(cyl((xg + .012, 0, .695), .0135, .176, "y", 20, "Accent"), sphere((xg + .0185, .004, .699), .0125, 14, "White", .5, 1.55, .62),
              *[lathe([(.0132, -.0012), (.0148, -.0012), (.0148, .0012), (.0132, .0012)], 20, "y", "Gap").move(xg + .012, y, .695) for y in (-.027, .027)])
    # bumpers: impact black with a bright line, following the body in plan
    def bumper(fr, z0, z1, xa):
        sg = 1 if fr else -1; xs = np.linspace(0, .86, 9)
        out = [(B.x_at(y, .46, fr) + sg * .062, y) for y in np.linspace(-.70, .70, 15 if hero else 5)]
        o = rpoly([(xa, -.80), (xa, -.905, .015), (sg * 2.16, -.915, .10), (sg * 2.405, -.86, .10), *[(x, y) for x, y in out], (sg * 2.405, .86, .10), (sg * 2.16, .915, .10), (xa, .905, .015), (xa, .80)], 6)
        m = bevel(prism(o, "z", z0, z1, "Trim"), .018, 3); l = prism(offset(o, .003), "z", z1 - .062, z1 - .046, "Chrome"); return m, l
    for fr, z0, z1, xa in ((True, .345, .525, 1.90), (False, .355, .535, -1.71)):
        m, l = bumper(fr, z0, z1, xa); c.add(m, l)
    sl = prism(rpoly([(-.52, .240, .01), (-.52, .325, .01), (.52, .325, .01), (.52, .240, .01)], 3), "x", 1.9, 3); body = cut(body, B.pocket(sl, .06, "Trim", "Mesh"))
    for s in (1, -1):
        fg = prism(rpoly([(s * .585, .240, .01), (s * .585, .325, .01), (s * .740, .325, .01), (s * .740, .240, .01)], 3), "x", 1.9, 3); body = cut(body, B.pocket(fg, .045, "Trim", "Chrome")); c.add(B.sheet(.012, fg, mat="Head"), B.sheet(.002, fg, mat="Lens"))
    # tail: lamps climb the pillars
    tl = lambda s, z0, z1, y0=.700, y1=.95: prism(rpoly([(s * y0, z0, .008), (s * y0, z1, .008), (s * y1, z1, .008), (s * y1, z0, .008)], 3), "x", -3, -2.29)
    for s in (1, -1):
        body = cut(body, B.pocket(tl(s, .575, .935), .012, "Trim", "Trim"))
        for z0, z1, m in ((.815, .930, "Tail"), (.735, .808, "Amber"), (.660, .728, "Reverse"), (.580, .653, "Tail")):
            c.add(B.sheet(.001, tl(s, z0, z1), mat=m))
        uo = rpoly([(s * .690, .985, .008), (s * .612, 1.350, .012), (s * .70, 1.350, .01), (s * .85, .985, .008)], 3)
        slant = lambda e: prism(np.array([(-3, .9), (-2.300 + e, .9), (-2.190 + e, 1.42), (-3, 1.42)]), "y", -1, 1)  # stops just round the corner, parallel to the glass
        c.add(G.sheet(-.002, prism(uo, "x", -3, -2), slant(0), mat="Tail"), G.sheet(-.001, prism(offset(uo, .008), "x", -3, -2), slant(.008), minus=[inter(prism(uo, "x", -3.1, -1.9), slant(0))], mat="Trim"))
    c.add(body)
    xr = B.x_at(0, .70, False)
    c.add(bevel(box(xr - .004, 0, .705, .016, .62, .145, "Trim"), .003, 1), box(xr - .0135, 0, .700, .006, .52, .112, "Plate"), bevel(box(xr - .016, 0, .790, .030, .60, .026, "Chrome"), .006, 1))
    if hero:
        c.add(text("HEMVIK", .062, .002, "Chrome", bold=.0025).rot("z", -90).move(B.x_at(.46, .880, False) - .002, .43, .880), text("Lagom 2.3 T", .056, .002, "Chrome", bold=.0018).rot("z", -90).move(B.x_at(-.43, .880, False) - .002, -.42, .880))
        xw = lambda z: G.x_at(0, z, False) - .010
        c.add(cyl((xw(1.0) - .004, .0, .992), .020, .035, "x", 16, "Trim"), tube([(xw(1.0), 0, .992), (xw(1.08) - .006, .16, 1.075), (xw(1.12) - .002, .30, 1.115)], .0055, 6, "Trim"), tube([(xw(1.045), .06, 1.045), (xw(1.12), .27, 1.112), (xw(1.17), .50, 1.170)], .0055, 5, "Rubber"))
        for x in (-.355, -1.165):  # handles
            for s in (1, -1):
                y = B.y_at(x, .850); c.add(bevel(box(x, s * (y + .004), .850, .185, .012, .058, "Trim"), .004, 1), bevel(box(x, s * (y + .016), .856, .165, .020, .026, "Trim"), .007, 2))
        for s0, s1, x_ in ((-.60, -.02, .0), (.02, .60, .0)):
            c.add(tube([(G.x_at(y, 1.002 + .020 * k) + .012, y, 1.002 + .020 * k) for k, y in enumerate(np.linspace(s0, s1, 8))], .0058, 6, "Trim"))
        for y0 in (-.60, .02):
            c.add(tube([(B.x_at(0, .5) * 0 + .985, y0, .962), (G.x_at(y0 + .16, 1.03) + .016, y0 + .16, 1.03)], .006, 6, "Trim"))
    # rub strips, arch lips, sills
    for a, b in ((1.075, -.878), (1.90, 1.875), (-1.71, -1.69)):
        if a - b < .1:
            continue
        xs = np.linspace(a, b, 20 if hero else 5); st_ = lambda z0, z1, d, m: skin([[(x, B.y_at(x, .47) - .012, z0), (x, B.y_at(x, .47) + d, z0 + .006), (x, B.y_at(x, .47) + d, z1 - .006), (x, B.y_at(x, .47) - .012, z1)] for x in xs], m)
        c.add2(st_(.435, .505, .016, "Trim"), st_(.464, .476, .0185, "Chrome"))
    c.add2(*[tube([(x + .3745 * math.cos(t), B.y_at(x + .3745 * math.cos(t), max(.318 + .3745 * math.sin(t), .33)) + .0005, .318 + .3745 * math.sin(t)) for t in np.linspace(.02, np.pi - .02, 40 if hero else 12)], .0085, 6 if hero else 4, "Trim") for x in (FX, RX)])
    c.add2(bevel(prism(rpoly([(1.05, .225, .01), (1.05, .285, .01), (-.86, .285, .01), (-.86, .225, .01)], 2), "y", .78, .868, "Trim"), .006, 1))
    for x in (FX - .455, RX - .455):
        c.add2(box(x, .752, .270, .010, .190, .190, "Rubber", 0))
    # roof rails, aerial, tow ball wearing its tennis ball
    for s in (1, -1):
        rz = lambda x: G.z_at(x, .555)
        c.add(tube(bsp([(.02, s * .572, rz(.02) - .004), (-.03, s * .570, rz(-.03) + .040), (-.16, s * .568, rz(-.16) + .055), (-1.0, s * .570, rz(-1.0) + .055), (-1.86, s * .566, rz(-1.86) + .055), (-1.98, s * .566, rz(-1.98) + .040), (-2.04, s * .566, rz(-2.04) - .004)], 40 if hero else 9), .0125, 10 if hero else 5, "Trim"))
        for x in (-.68, -1.32):
            c.add(bevel(box(x, s * .570, rz(x) + .026, .075, .026, .062, "Trim"), .008, 2))
    c.add(tube([(-2.05, 0, G.z_at(-2.05, 0) - .005), (-2.20, 0, G.z_at(-2.05, 0) + .20)], .0035, 5, "Trim"), cyl((-2.055, 0, G.z_at(-2.05, 0) + .006), .018, .018, "z", 14 if hero else 6, "Trim"))
    c.add(tube(bsp([(-2.20, 0, .27), (-2.42, 0, .265), (-2.545, 0, .285), (-2.560, 0, .355), (-2.560, 0, .385)], 14 if hero else 6), .017, 10 if hero else 5, "Trim"), sphere((-2.560, 0, .415), .034, 20 if hero else 8, "Accent"))
    if hero:
        c.add(tube([(-2.560 + .0345 * math.cos(t) * math.cos(.55 * math.sin(2 * t)), .0345 * math.sin(t) * math.cos(.55 * math.sin(2 * t)), .415 + .0345 * math.sin(.55 * math.sin(2 * t))) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)], .0016, 5, "White", True))
    c.add2(pt.mirror_stalk(.615, .905, 1.035, .115, .205, .125, (.60, .79, .985), "Paint", hero, .024))
    c.add(pt.exhaust(-2.36, .52, .262, .028, .16, "Metal", hero), box(-.1, 0, .235, 4.0, 1.25, .06, "Liner"))
    # ---- cabin: two seats, a bench, a guard, a dog
    interior(c, -.02, .56, .70, seat_mat="Seat", w=.37, dash_x=.62, dash_z=.955, dash_len=.30)
    bench = [bevel(box(-.97, 0, .60, .50, 1.30, .17, "Seat"), .045, 3), bevel(box(-1.235, 0, .87, .14, 1.30, .56, "Seat").rot("y", -12, (-1.22, 0, .62)), .045, 3)]
    c.add(*bench, *[bevel(box(-1.295, y, 1.185, .085, .23, .15, "Seat"), .03, 3) for y in (.42, 0, -.42)])
    c.add(box(-1.86, 0, .640, 1.00, 1.36, .030, "Interior"))
    gz = np.linspace(.70, 1.385, 9 if hero else 4)
    for z in gz:
        w = float(np.interp(z, [.70, .95, 1.40], [.70, .70, .575])); c.add(tube([(-1.415, -w, z), (-1.415, 0, z), (-1.415, w, z)], .0042, 5 if hero else 3, "Trim"))
    for y in np.linspace(-.56, .56, 9 if hero else 3):
        c.add(tube([(-1.415, y, .66), (-1.415, y, 1.392)], .0042, 5 if hero else 3, "Trim"))
    c.add(dog(hero).scale(1.02, 1.02, 1.02).rot("z", 158).move(-1.80, .16, .655))
    c.wheels(dict(R=.318, W=.205, rim_r=.212, rim_kw=dict(style="twin", n=6, dish=.030, center=-.004, lip=.016, bolts=5, mat="Rim", barrel="Rim"), tyre_kw=dict(letters=None)))
    for t in "FR":
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
