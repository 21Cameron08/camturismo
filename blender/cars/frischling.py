"""Vossberg Frischling 16S '83: a three-door hatchback, and the only Vossberg ever to pass its own inspection."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.40
FX, RX = 1.22, -1.18
R = .290
META = dict(id="frischling", len=3.88, w=1.68, h=1.40, mid=.06, wb=WB,
            axles=[dict(x=FX, y=.710, r=R, w=.185, kit="F", steer=True), dict(x=RX, y=.710, r=R, w=.185, kit="R")],
            exhaust=[[-1.87, .42, .235]], head=[[1.93, .565, .625]], tail=[[-1.82, .64, .680]], eye=[-.10, .34, 1.12], rhd=False, popup=False)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.55, .012, .010), "Paint2": (.030, .030, .034), "Seat": (.12, .12, .125), "Accent": (.86, .30, .02), "Cone": (.30, .16, .07), "Rim": (.62, .63, .65)}
    nu = (10, 72, 10) if hero else (3, 18, 3); ns, nc = (5, 6) if hero else (1, 2)
    zt = [(1.93, .748), (1.82, .785), (1.45, .826), (.95, .866), (.62, .888), (-.9, .905), (-1.81, .905)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(1.93, -1.81, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.93, .52), (-1.81, .55)], z=ln(.004), r=.4),
        dict(y=[(1.93, .742), (1.0, .765), (-1.0, .770), (-1.81, .752)], z=ln(.022), r=.18),
        dict(y=[(1.93, .790), (1.0, .812), (-1.0, .818), (-1.81, .798)], z=ln(.105), r=.20),
        dict(y=[(1.93, .796), (1.0, .820), (-1.0, .826), (-1.81, .804)], z=.58, r=.35),
        dict(y=[(1.93, .780), (1.0, .806), (-1.0, .812), (-1.81, .790)], z=[(1.93, .34), (-1.81, .35)], r=.3),
        dict(y=[(1.93, .72), (1.0, .765), (-1.0, .770), (-1.81, .73)], z=[(1.93, .215), (0, .205), (-1.2, .215), (-1.81, .265)], r=.2),
        dict(y=0, z=[(1.93, .215), (0, .205), (-1.2, .215), (-1.81, .265)], r=.1)],
        front=dict(d=.15, p=5.6, prof=[(.18, .06), (.34, .0), (.60, .004), (.72, .020), (.80, .070)], blend=.45),
        rear=dict(d=.17, p=5.6, prof=[(.2, .07), (.38, .0), (.62, .004), (.82, .030), (.95, .060)], blend=.4), nu=nu, ns=ns, nc=nc)
    zr = [(.50, 1.352), (.30, 1.374), (.0, 1.388), (-.6, 1.388), (-1.10, 1.362), (-1.50, 1.318), (-1.78, 1.272)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.88, -1.785, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.88, .43), (-1.785, .43)], z=lr(.007), r=.45),
        dict(y=[(.88, .560), (-.4, .585), (-1.785, .565)], z=lr(.030), r=.28),
        dict(y=[(.88, .598), (-.4, .628), (-1.785, .605)], z=lr(.100), r=.26),
        dict(y=[(.88, .738), (-.4, .764), (-1.785, .735)], z=.870, r=.2),
        dict(y=[(.88, .738), (-.4, .764), (-1.785, .735)], z=.68, r=.1), dict(y=0, z=.68, r=.1)],
        front=dict(d=.15, p=4.6, prof=[(.66, -.12), (.89, .02), (1.05, .165), (1.34, .455), (1.42, .54)]),
        rear=dict(d=.16, p=5.2, prof=[(.66, .0), (.90, .0), (1.05, .085), (1.30, .285), (1.42, .40)]),
        nu=(nu[0], 40 if hero else 9, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.655, .930, .05), (-.548, 1.292, .07), (.548, 1.292, .07), (.655, .930, .05)], 5)
    rw = rpoly([(-.590, .965, .06), (-.510, 1.240, .07), (.510, 1.240, .07), (.590, .965, .06)], 5)
    w1 = rpoly([(.600, .930, .03), (.262, 1.304, .05), (-.376, 1.318, .025), (-.390, .930, .025)], 5)
    w2 = rpoly([(-.470, .930, .025), (-.451, 1.318, .025), (-.965, 1.284, .08), (-1.085, .930, .06)], 5)
    d1 = rpoly([(.660, .28, .04), (.690, .84, .02), (.668, .895), (.290, 1.330, .06), (-.412, 1.343, .02), (-.430, .28, .04)], 5)
    tg = rpoly([(-.600, .560, .035), (-.635, .895, .02), (-.560, 1.292, .06), (.560, 1.292, .06), (.635, .895, .02), (.600, .560, .035)], 5)
    hi_, lo_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.880, 2), (0, .903)))
    extra = []
    if hero:
        extra = [inter(g, hi_) for g in groove(d1, .0065, "y", .5, 1.3)] + [ring_prism(tg, .007, "x", -3, -1.25, "Gap")]
    glasshouse(c, G, [(ws, "x", .30, 1.8, False), (rw, "x", -3, -1.25, False), (w1, "y", .45, 1.3, True), (w2, "y", .45, 1.3, True)], extra=extra, frame=.015)
    q = prism(np.array([(-.392, .934), (-.377, 1.322), (-.448, 1.322), (-.468, .934)]), "y", .45, 1.3); g = G.sheet(-.0012, q, mat="Trim"); c.add2(g)
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, .338), (RX, R, .338)], inner=.47)
    body = cut(body, bevel(box(-.54, 0, .85, 2.42, 1.38, 1.02, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(d1, .007, "y", .70, 1.4)])
        body = cut(body, inter(ring_prism(rpoly([(2.6, -.735), (.925, -.745, .03), (.925, .745, .03), (2.6, .735)], 4), .007, "z", .66, 1.3, "Gap"), prism(np.array([(.5, .755), (3, .755), (3, 2), (.5, 2)]), "y", -2, 2, "Gap")))
        body = cut(body, inter(ring_prism(tg, .007, "x", -3, -1.7, "Gap"), lo_))
        for k in range(7):  # the air for the heater
            y = -.30 + k * .10; body = cut(body, B.pocket(prism(rpoly([(.945, y - .036, .006), (.970, y - .036, .006), (.970, y + .036, .006), (.945, y + .036, .006)], 3), "z", .7, 1.2), .012, "Gap", "Gap"))
    # face: one black band from wing to wing, two lamps, two spots, a line round it in forestry orange
    go = rect(-.716, .716, .530, .722, .014); body = cut(body, panel_x(B, go, .046, "Trim", "Mesh"))
    c.add(on_x(B, offset(go, .013), -.0035, "Accent", minus=offset(go, .003)))
    xg = lambda y, z: B.x_at(y, z)
    for z in (.560, .592, .660, .692):
        c.add(tube([(xg(y, z) - .020, y, z) for y in np.linspace(-.70, .70, 13 if hero else 5)], .0062, 5 if hero else 3, "Trim"))
    c.add(tube([(xg(y, .626) - .016, y, .626) for y in np.linspace(-.70, .70, 13 if hero else 5)], .0045, 5 if hero else 3, "Accent"))
    for s in (1, -1):
        L = round_lamp(.080, hero, "Chrome", "Head", .30, .010, .05); c.add(L.move(xg(.565, .626) - .004, s * .565, .626))
        L = round_lamp(.062, hero, "Trim", "Head", .26, .009, .05); c.add(L.move(xg(.385, .626) - .006, s * .385, .626))
    # the badge: a boar's tusk in a ring
    c.add(lathe([(.030, -.004), (.038, -.004), (.038, .004), (.030, .004)], 32 if hero else 10, "x", "Chrome").move(xg(0, .626) - .006, 0, .626))
    if hero:
        c.add(prism(rpoly([(-.018, .612, .003), (-.006, .611, .004), (.010, .621, .006), (.017, .645, .002), (.004, .634, .006), (-.018, .628, .004)], 4), "x", xg(0, .626) - .010, xg(0, .626) - .002, "Chrome"))
        c.add(text("16S", .046, .002, "Accent", bold=.003).rot("z", 90).move(xg(.20, .575) - .010, .235, .576))
    # bumpers, chin, sill, arches: all in the same patient black
    pf, pr = end_path(B, .46, .92 + .80, True, 45 if hero else 13), end_path(B, .47, -1.62, False, 45 if hero else 13)
    c.add(band(pf, bar_section(.360, .505, .058, r=.022, n=4), "Trim", .012), band(pf, [(.0585, .428), (.0605, .428), (.0605, .436), (.0585, .436)], "Accent", .012))
    c.add(band(pr, bar_section(.370, .515, .058, r=.022, n=4), "Trim", .012), band(pr, [(.0585, .438), (.0605, .438), (.0605, .446), (.0585, .446)], "Accent", .012))
    pc = end_path(B, .28, 1.70, True, 45 if hero else 13)
    c.add(band(pc, rpoly([(-.03, .315), (.012, .315, .006), (.034, .170, .008), (.020, .160, .006), (-.03, .200)], 3), "Trim", .014))
    if hero:
        sl = rect(-.44, .44, .250, .318, .012); body = cut(body, panel_x(B, sl, .05, "Trim", "Mesh"))
    for s in (1, -1):  # indicators in the bumper
        P, N = pf; i = int(np.argmin(np.hypot(P[:, 1] - s * .62, P[:, 0] - 3))); c.add(bevel(box(0, 0, 0, .012, .150, .044, "Amber"), .004, 1).rot("z", math.degrees(math.atan2(N[i, 1], N[i, 0]))).move(P[i, 0] + N[i, 0] * .064, P[i, 1] + N[i, 1] * .064, .398))
    for x, lim in ((FX, (.85, 1.75)), (RX, (-1.72, -.8))):
        f = flare(B, x, R, .338, .022, .040, .225, hero, box=.5, lip=.010, mat="Trim", depth=.05, xlim=(x - .39, x + .39)); c.add2(f)
    c.add2(bevel(prism(rpoly([(.86, .205, .01), (.86, .300, .01), (-.82, .300, .01), (-.82, .205, .01)], 2), "y", .74, .826, "Trim"), .008, 2))
    for a, b in ((.836, -.796),):
        c.add2(flank(B, a, b, rpoly([(-.01, .440), (.015, .440, .006), (.015, .505, .006), (-.01, .505)], 3), .47, "Trim", 20, hero), flank(B, a, b, [(.0148, .469), (.0165, .469), (.0165, .476), (.0148, .476)], .47, "Accent", 20, hero))
    # tail
    for s in (1, -1):
        o = rect(.462, .95, .600, .752, .014, s)
        body = cut(body, B.pocket(inter(prism(o, "x", -3, -1.4), prism(np.array([(-3, 0), (-1.715, 0), (-1.715, 2), (-3, 2)]), "y", -2, 2)), .012, "Trim", "Trim"))
        clip = lambda e: prism(np.array([(-3, 0), (-1.720 - e, 0), (-1.720 - e, 2), (-3, 2)]), "y", -2, 2)
        for y0, y1, z0, z1, m in ((.470, .588, .608, .744, "Tail"), (.594, .95, .680, .744, "Amber"), (.594, .690, .608, .674, "Reverse"), (.696, .95, .608, .674, "Tail")):
            c.add(B.sheet(.002, prism(rect(y0, y1, z0, z1, .005, s), "x", -3, -1.4), clip(.004), mat=m))
        c.add(B.sheet(-.0012, prism(rect(.588, .594, .608, .744, .001, s), "x", -3, -1.4), clip(.004), mat="Trim"))
    pk = rect(-.300, .300, .590, .738, .02); body = cut(body, panel_x(B, pk, .022, "Paint", "Paint", False))
    c.add(body)
    xr = B.x_at(0, .66, False)
    c.add(plate(xr + .012, .656)); c.add(bevel(box(xr + .002, 0, .752, .034, .34, .020, "Trim"), .006, 1))
    c.add(script(B, "VOSSBERG", .050, .455, .812, bold=.003), script(B, "Frischling", .046, -.330, .812), script(B, "16S", .050, -.545, .813, mat="Accent", bold=.003))
    # a small black spoiler over the back window, door handles, wipers, aerial, exhaust, mirrors
    rs = [[(G.x_at(y, 1.286, False) + dx, y, 1.286 + dz) for dx, dz in ((.045, .014), (-.020, .012), (-.066, .004), (-.068, -.008), (-.015, -.016), (.020, -.020))] for y in np.linspace(-.52, .52, 15 if hero else 5)]
    c.add(skin(rs, "Trim"))
    if hero:
        c.add2(handle(B, -.315, .800, .125, .024, "Trim"))
        c.add(*wipers(G, .945, ((-.56, -.04), (.00, .52)))); xw = lambda y, z: G.x_at(y, z, False) - .012
        c.add(tube([(xw(0, .95), 0, .950), (xw(.2, .985), .20, .985), (xw(.40, .99), .40, .992)], .0056, 6, "Trim"), cyl((xw(0, .95) + .004, 0, .946), .018, .03, "x", 14, "Trim"), cyl((B.x_at(0, .580, False) - .004, 0, .772), .013, .016, "x", 16, "Chrome"))
        for y0 in (-.56, .00):
            c.add(tube([(.930, y0, .884), (G.x_at(y0 + .15, .965) + .014, y0 + .15, .968)], .006, 6, "Trim"))
    c.add(tube([(.30, 0, G.z_at(.12, 0) - .004), (.12, 0, G.z_at(.12, 0) - .004), (-.12, 0, G.z_at(.12, 0) + .34)][1:], .0035, 5, "Trim"), cyl((.12, 0, G.z_at(.12, 0) + .004), .016, .016, "z", 12 if hero else 6, "Trim"))
    c.add2(pt.mirror_stalk(.505, .885, .990, .105, .185, .115, (.50, .745, .945), "Trim", hero, .022))
    c.add(tailpipe(-1.81, .42, .240, .025, .15, "Metal", hero), tailpipe(-1.81, .355, .240, .025, .15, "Metal", hero), box(-.03, 0, .232, 3.1, 1.22, .06, "Liner"))
    if hero:  # fuel flap, right side
        fl = ring_prism(rect(-1.63, -1.49, .705, .840, .02), .005, "y", -1.4, -.6, "Gap"); c.nodes["body"]["parts"][c.nodes["body"]["parts"].index(body)] = cut(body, fl)
    # ---- cabin, with the gear knob
    interior(c, -.10, .53, .66, seat_mat="Seat", w=.34, dash_x=.52, dash_z=.900, dash_len=.30)
    c.add(rear_seat(-.86, .60, .60, back=.44, heads=(.33, -.33), hero=hero), box(-1.45, 0, .845, .44, 1.22, .022, "Interior"))
    c.add(tube([(.22, .02, .52), (.17, .02, .70)], .007, 6, "Metal"))
    c.add(sphere((.165, .02, .728), .026, 16 if hero else 6, "Cone", 1, 1, 1.35))
    if hero:
        for k in range(5):
            r_ = .027 * math.sin(math.pi * (k + 1.1) / 6.4) + .003; c.add(lathe([(r_ - .004, -.003), (r_ + .004, .0), (r_ - .003, .004)], 14, "z", "Wood").move(.165, .02, .700 + k * .013))
    c.wheels(dict(R=R, W=.185, rim_r=.190, rim_kw=dict(style="round", n=9, dish=.020, center=-.002, lip=.014, bolts=4, mat="Rim", barrel="Rim2", spoke_w=1.15), tyre_kw=dict(letters=None)))
    return c
