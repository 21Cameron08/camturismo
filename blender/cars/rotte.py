"""Vossberg Rotte '19: a four-door saloon with a diesel engine, for people who have to be in Kassel by nine.
Rotte is the word for a family of wild boar on the move. Seen from the front it has tusks. From behind it is five lights in a row, one large and four getting smaller."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.85
FX, RX = 1.52, -1.33
R = .333
SHELF = (-1.545, .0)     # the nodding piglet: x of its neck, y
META = dict(id="rotte", fine=True, len=4.74, w=1.86, h=1.44, mid=0, wb=WB,
            axles=[dict(x=FX, y=.790, r=R, w=.225, kit="F", steer=True), dict(x=RX, y=.795, r=R, w=.225, kit="R")],
            exhaust=[[-2.25, .60, .300], [-2.25, .51, .300]], head=[[2.12, .66, .655]], tail=[[-2.25, .66, .880]], eye=[.07, .37, 1.155], hood=[1.16, 1.115],
            spins=[dict(node="spin_nod", pivot=[SHELF[0], SHELF[1], 1.0], axis="y", kind="nod")])


def tusk(s, t=.0150, n=26):
    """The white line in a headlamp: along the bottom, and then up, as a tusk does. Thick at the root, thin at the end."""
    p = bsp([(.452, .6520), (.600, .6530), (.730, .6590), (.832, .6740), (.884, .7060), (.902, .7560)], n); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); q = np.c_[-d[:, 1], d[:, 0]]
    w = t * np.linspace(1, .42, n)[:, None] / 2; o = np.vstack([p + q * w, (p - q * w)[::-1]]); return o * np.array([s, 1])


def family(s):
    """Tail lamps: the sow on the outside, then four young in line behind her, each a little smaller."""
    out = []; y = .822
    for w, h in ((.098, .068), (.056, .050), (.049, .043), (.042, .036), (.035, .030)):
        k = .010; zc = .894 - (.068 - h) * .5; out.append(rpoly([(s * (y - w - k), zc - h / 2, .007), (s * (y - w + k), zc + h / 2, .007), (s * (y + k), zc + h / 2, .007), (s * (y - k), zc - h / 2, .007)], 3)); y -= w + .018
    return out


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.235, .25, .265), .45, .28, 1, {}), "Paint2": ((.235, .25, .265), .45, .28, 1, {}), "Seat": (.085, .088, .094), "Accent": (.80, .22, .012), "Rim": ((.60, .61, .63), 1, .24, 0, {}), "Rim2": (.030, .030, .034), "Trim": (.020, .020, .022), "Wood": ((.145, .070, .030), 0, .6, 0, {}), "Cream": ((.62, .47, .28), 0, .6, 0, {})}
    nu = (22, 88, 18) if hero else (7, 21, 5); ns, nc = (5, 7) if hero else (2, 2); N = 44 if hero else 14
    def folds(P):  # two folds in the bonnet that run together towards the grille, and an edge pressed out of the boot lid
        x, y, z = P[..., 0], np.abs(P[..., 1]), P[..., 2]; at = .340 + .170 * smooth(2.30, 1.15, x)
        P[..., 2] += .0075 * np.exp(-((y - at) / .038) ** 2) * smooth(1.06, 1.36, x) * (1 - smooth(2.02, 2.28, x)) * (z > .7)
        P[..., 2] += .017 * smooth(-2.06, -2.33, x) ** 1.5 * smooth(1.00, 1.05, z) * (1 - smooth(.56, .74, y)); return P
    zt = [(2.37, .742), (2.28, .788), (2.06, .848), (1.70, .906), (1.35, .950), (1.05, .980), (.40, .985), (-.90, 1.000), (-1.50, 1.040), (-1.90, 1.068), (-2.20, 1.078), (-2.37, 1.070)]
    B = Loft(2.37, -2.37, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.37, .36), (1.5, .43), (0, .48), (-2.37, .44)], z=[(a, b - .005) for a, b in zt], r=.46),
        dict(y=[(2.37, .620), (2.02, .725), (1.52, .782), (.95, .800), (-.60, .812), (-1.33, .808), (-1.95, .760), (-2.37, .665)], z=[(2.37, .712), (2.02, .822), (1.52, .902), (1.00, .942), (.20, .950), (-.60, .958), (-1.33, .990), (-1.95, 1.042), (-2.37, 1.052)], r=.34),
        dict(y=[(2.37, .772), (2.00, .872), (1.52, .912), (.80, .900), (0, .897), (-.70, .902), (-1.33, .926), (-1.95, .892), (-2.37, .782)], z=[(2.37, .640), (1.52, .805), (.50, .838), (-.50, .856), (-1.33, .885), (-2.37, .925)], r=.20),
        dict(y=[(2.37, .788), (1.98, .886), (1.52, .906), (.60, .872), (-.50, .874), (-1.33, .914), (-1.95, .896), (-2.37, .806)], z=[(2.37, .485), (1.52, .580), (0, .590), (-1.33, .625), (-2.37, .665)], r=.46),
        dict(y=[(2.37, .776), (1.98, .880), (1.52, .910), (0, .908), (-1.33, .918), (-1.95, .886), (-2.37, .790)], z=[(2.37, .315), (0, .300), (-2.37, .410)], r=.24),
        dict(y=[(2.37, .690), (1.50, .845), (0, .862), (-1.33, .855), (-2.37, .705)], z=[(2.37, .172), (0, .160), (-1.40, .172), (-2.37, .285)], r=.2),
        dict(y=0, z=[(2.37, .172), (0, .160), (-1.40, .172), (-2.37, .285)], r=.1)],
        front=dict(d=.56, p=2.75, prof=[(.15, .07), (.27, .012), (.42, .0), (.58, .005), (.69, .030), (.77, .085), (.84, .16)], blend=.80),
        rear=dict(d=.38, p=3.0, prof=[(.26, .150), (.40, .026), (.50, .006), (.60, .008), (.655, .030), (.74, .022), (.90, .0), (1.02, .000), (1.075, .012), (1.10, .03)], blend=.55),
        flares=[dict(x=FX, z=R, r=.378, a=.010, w=.120, zmax=.86, box=0), dict(x=RX, z=R, r=.378, a=.011, w=.130, zmax=.92, box=0)], nu=nu, ns=ns, nc=nc, warp=folds)
    # ---- the upper half
    xf, xr = 1.235, -1.895
    ffp = [(.80, -.18), (.968, .0), (1.08, .215), (1.20, .450), (1.31, .675), (1.38, .835), (1.45, 1.02)]; frp = [(.80, .0), (1.035, .0), (1.13, .168), (1.25, .402), (1.35, .640), (1.45, .92)]
    ff, fr = Fn(ffp), Fn(frp)
    rl = [(.46, 1.344), (.20, 1.398), (-.14, 1.428), (-.52, 1.432), (-.90, 1.406), (-1.20, 1.352)]
    X_ = lambda x, z: float(xr + (x - (xr + float(fr(z)))) * (xf - xr) / ((xf - float(ff(z))) - (xr + float(fr(z)))))
    zr = [(X_(x, z), z) for x, z in rl]; lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(xf, xr, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(xf, .36), (-.2, .40), (xr, .36)], z=lr(.008), r=.46),
        dict(y=[(xf, .535), (-.2, .578), (-1.0, .560), (xr, .505)], z=lr(.036), r=.36),
        dict(y=[(xf, .594), (-.2, .640), (-1.0, .622), (xr, .565)], z=lr(.110), r=.32),
        dict(y=[(xf, .790), (-.2, .808), (-1.0, .800), (xr, .715)], z=.950, r=.2),
        dict(y=[(xf, .790), (-.2, .808), (-1.0, .800), (xr, .715)], z=.78, r=.1), dict(y=0, z=.78, r=.1)],
        front=dict(d=.36, p=2.9, prof=ffp), rear=dict(d=.32, p=3.0, prof=frp),
        nu=(nu[0] - 4 if hero else 6, 54 if hero else 13, nu[2] - 4 if hero else 4), ns=ns, nc=nc)
    ws = rpoly([(-.700, .985, .07), (-.535, 1.322, .09), (.535, 1.322, .09), (.700, .985, .07)], 7)
    rw = rpoly([(-.610, 1.060, .08), (-.500, 1.322, .09), (.500, 1.322, .09), (.610, 1.060, .08)], 7)
    w1 = rpoly([(.800, .980, .03), (.290, 1.284, .15), (-.262, 1.356, .02), (-.286, .988, .02)], 8)
    w2 = rpoly([(-.352, .990, .02), (-.330, 1.358, .02), (-.800, 1.320, .12), (-1.225, 1.120, .035), (-1.130, 1.010, .05)], 8)
    d1 = rpoly([(.905, .24, .07), (.960, .62, .10), (.905, .935, .05), (.285, 1.322, .16), (-.010, 1.374, .30), (-.296, 1.3855, .02), (-.318, .24, .05)], 7)
    d2 = rpoly([(-.318, .24, .05), (-.296, 1.3855, .02), (-.560, 1.381, .30), (-.815, 1.350, .13), (-1.295, 1.118, .05), (-1.215, .945, .07), (-.975, .700, .15), (-.870, .24, .07)], 7)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.940, 2), (0, .962)))
    ex = [inter(g, above) for g in groove(d1, .0052, "y", .44, 1.3) + groove(d2, .0052, "y", .44, 1.3)] if hero else ()
    # no floor at the height of the windows, and no lid behind them: one can see down to the cushions
    glasshouse(c, G, [(ws, "x", -.1, 2.1, False), (rw, "x", -3, -1.0, False), (w1, "y", .44, 1.3, True), (w2, "y", .44, 1.3, True)], mat="Paint", extra=[*ex, box(-.20, 0, .80, 2.34, 1.42, .14, "Interior")], frame=.011, frame_mat="Gloss", wall="Gloss", depth=.005)
    q = prism(np.array([(-.282, .983), (-.258, 1.366), (-.334, 1.366), (-.356, .983)]), "y", .44, 1.3); c.add2(G.sheet(-.0012, q, mat="Gloss"))
    # a bright line over the side windows and down behind them, in one piece
    ar = bsp([(.835, .968), (.560, 1.142), (.255, 1.305), (-.060, 1.366), (-.330, 1.378), (-.640, 1.361), (-.900, 1.312), (-1.080, 1.225), (-1.248, 1.126)], 60 if hero else 16)
    c.add2(G.sheet(-.0025, prism(stroke([tuple(p) for p in ar], .0095), "y", .40, 1.3), mat="Chrome"))
    # ---- body
    AR = .374; body = arches(B.solid(0, "Paint"), hero, [(FX, R, AR), (RX, R, AR)], inner=.50)
    body = cut(body, bevel(box(-.19, 0, .94, 2.36, 1.46, 1.12, "Interior"), .05, 2), inter(G.solid(.030, "Interior"), box(-1.20, 0, 1.01, 1.6, 1.6, .44, "Interior")))
    # the cabin is cut down past the tops of the rear wheels: a housing over each of them closes it again
    hs = inter(cut(prism(arch_outline(RX, R, AR + .016, hero), "y", .482, .84, "Interior"), prism(arch_outline(RX, R, AR, hero), "y", .500, 1.6, "Liner")), box(-.19, 0, .94, 2.40, 1.50, 1.16, "Interior")); c.add(hs, hs.flipy())
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(d1, .0056, "y", .70, 1.4) + groove(d2, .0056, "y", .70, 1.4)])
        for s in (1, -1):  # bonnet: along the top of the wings and down to the grille
            body = cut(body, seam(bsp([(1.10, s * .756), (1.50, s * .738), (1.85, s * .682), (2.08, s * .590), (2.20, s * .500), (2.34, s * .430)], 50), .0056, "z", .700, 1.4, B, .014))
        # boot lid: along the top of the wings, down inside the lamps, and along the bumper
        bl = ring_prism(rpoly([(-.520, 1.6), (-.520, .705, .05), (.520, .705, .05), (.520, 1.6)], 5), .0056, "x", -3, -2.0, "Gap")
        body = cut(body, cut(bl, B.solid(.014, "Gap"), prism(np.array([(-3, 1.040), (3, 1.040), (3, 3), (-3, 3)]), "x", -4, 0)))
        for s in (1, -1):
            body = cut(body, seam(bsp([(-1.700, s * .640), (-1.95, s * .622), (-2.12, s * .575), (-2.24, s * .520), (-2.30, s * .520), (-2.45, s * .520)], 40), .0056, "z", .98, 1.4, B, .014))
        fl = ring_prism(rpoly([(-1.800, .800, .035), (-1.800, .930, .035), (-1.655, .930, .035), (-1.655, .800, .035)], 5), .0050, "y", -1.4, -.6, "Gap"); body = cut(body, cut(fl, B.solid(.012, "Gap")))
    # ---- nose. As on the Frischling: one dark band from wing to wing, with the lamps in it
    lo = lambda s, e=0: offset(rpoly([(s * .432, .632, .012), (s * .432, .738, .012), (s * .700, .770, .05), (s * .960, .806, .02), (s * .960, .690, .02), (s * .740, .636, .06)], 6), e)
    cl = lambda e=0: prism(np.array([(1.930 - e, 0), (4, 0), (4, 2), (1.800 - e, 2)]), "y", -2, 2)
    for s in (1, -1):
        w = lambda e=0: inter(prism(lo(s, e), "x", 1, 4), cl(e)); body = cut(body, B.pocket(w(), .052, "Gloss", "Trim"))
        c.add(B.sheet(.0012, prism(lo(s), "x", 1, 4), cl(), mat="Glass"))
        for y, z in ((.520, .703), (.640, .712)):  # two main beams behind square lenses
            x = B.x_at(y, z); a_ = math.degrees(math.atan2(B.x_at(y - .03, z) - B.x_at(y + .03, z), .06)) * .7
            m = join(bevel(box(-.034, 0, 0, .046, .078, .054, "Rim2"), .010, 2), bevel(box(-.0095, 0, 0, .006, .058, .036, "Head"), .007, 2)); c.add(m.rot("z", s * a_).move(x - .010, s * y, z))
        c.add(B.sheet(.0065, prism(tusk(s), "x", 1, 4), inter(prism(np.array([(s * .440, .640), (s * .440, .730), (s * .700, .761), (s * .950, .796), (s * .950, .696), (s * .742, .644)]), "x", .9, 4.1), cl(-.022)), mat="Drl"))
        am = rpoly([(s * .705, .735, .004), (s * .705, .743, .004), (s * .860, .7635, .004), (s * .860, .7555, .004)], 2); c.add(B.sheet(.0065, prism(am, "x", 1, 4), cl(-.030), mat="Amber"))
    gr = rpoly([(-.432, .738, .012), (.432, .738, .012), (.432, .632, .015), (.372, .520, .035), (-.372, .520, .035), (-.432, .632, .015)], 5)
    body = cut(body, panel_x(B, gr, .055, "Gloss", "Mesh"))
    for z, h in ((.556, .386), (.592, .406), (.628, .426), (.664, .428), (.700, .428)):
        c.add(skin([[(B.x_at(y, z) - .008 - d, y, z + q) for d, q in ((.030, -.0095), (.004, -.0070), (.0, .0), (.004, .0070), (.030, .0095))] for y in np.linspace(-h, h, 21 if hero else 5)], "Gloss"))
    # and the line in forestry orange under it, which has been there since 1983
    c.add(B.sheet(-.0026, prism(stroke([(-.436, .630), (-.420, .590), (-.378, .5145), (.378, .5145), (.420, .590), (.436, .630)], .0070), "x", 1, 4), mat="Accent"))
    # the badge: two tusks in a ring
    zb = .630; xb = B.x_at(0, zb); c.add(cyl((xb - .010, 0, zb), .050, .016, "x", N, "Gloss"), lathe([(.0455, -.010), (.0545, -.010), (.0545, .003), (.0520, .006), (.0480, .006), (.0455, .003)], N, "x", "Chrome").move(xb, 0, zb))
    if hero:
        for s in (1, -1):
            tk = np.array([(.006, -.020), (.016, -.0235), (.027, -.016), (.0315, -.001), (.0285, .018), (.0235, .024), (.0245, .006), (.019, -.006), (.008, -.010)]) * np.array([s, 1]) + np.array([0, zb]); c.add(bevel(prism(rpoly([(*p, .003) for p in tk], 3), "x", xb - .004, xb + .0045, "Chrome"), .0015, 2))
    c.add(plate(B.x_at(0, .446) + .010, .444, True, .52, .108, "Gloss"))
    mo = rpoly([(-.560, .330, .03), (.560, .330, .03), (.650, .212, .025), (-.650, .212, .025)], 5); body = cut(body, panel_x(B, mo, .060, "Trim", "Mesh"))
    for z in (.244, .274, .304):
        h = np.interp(z, [.212, .330], [.640, .552]); c.add(tube([(B.x_at(y, z) - .020, y, z) for y in np.linspace(-h, h, 17 if hero else 5)], .0055, 6 if hero else 3, "Trim"))
    for s in (1, -1):  # an upright slot at each corner, which leads air round the wheel
        o = rpoly([(s * .778, .258, .015), (s * .738, .420, .03), (s * .775, .488, .03), (s * .838, .512, .03), (s * .850, .300, .025)], 5); body = cut(body, panel_x(B, o, .042, "Gloss", "Gap")); c.add(on_x(B, offset(o, .004), -.0015, "Gloss", minus=offset(o, -.003)))
    # ---- tail
    tl = lambda s, e=0: offset(rpoly([(s * .400, .838, .012), (s * .400, .928, .012), (s * .960, .942, .02), (s * .960, .836, .02)], 5), e)
    tc = lambda e=0: prism(np.array([(-4, 0), (-2.055 - e, 0), (-1.990 - e, 2), (-4, 2)]), "y", -2, 2)
    for s in (1, -1):
        body = cut(body, B.pocket(inter(prism(tl(s), "x", -4, -1), tc()), .022, "Gloss", "Gloss"))
        c.add(B.sheet(.0010, prism(tl(s, -.0015), "x", -4, -1), tc(.002), mat="RedLens"))
        for o in family(s):
            c.add(B.sheet(-.0006, prism(o, "x", -4, -1), tc(.010), mat="Tail"))
        for a0, a1, m in ((.412, .560, "Reverse"), (.690, .900, "Amber")):  # a thin line along the foot of the lamp
            c.add(B.sheet(-.0004, prism(rect(a0, a1, .8425, .8515, .002, s), "x", -4, -1), tc(.010), mat=m))
    body = cut(body, bevel(box(-2.30, .555, .255, .62, .225, .176, "Trim"), .030, 3))  # room for the exhaust
    pk = rect(-.300, .300, .720, .850, .03); body = cut(body, panel_x(B, pk, .024, "Paint", "Paint", False)); c.add(plate(B.x_at(0, .785, False) + .014, .783, False, .52, .108, "Gloss"))
    c.add(bevel(box(B.x_at(0, .862, False) - .002, 0, .8635, .022, .580, .014, "Chrome"), .004, 1))
    if hero:
        c.add(script(B, "VOSSBERG", .044, 0, .958, bold=.0016, res=5), script(B, "Rotte", .046, .320, .958, bold=.0008, res=5), script(B, "20 D", .040, -.330, .960, bold=.0010, res=4))
    c.add(body)
    # bumper: dark below at the back, a dark lip in front, and the sill under the windscreen where the wipers live
    parts = c.nodes["body"]["parts"]; i = [k for k, p in enumerate(parts) if p is body][0]
    low = prism(np.array([(3, -.1), (3, .200), (1.95, .212), (1.95, .190), (1.0, .205), (-.90, .205), (-1.70, .330), (-1.95, .452), (-3, .462), (-3, -.1)]), "y", -2, 2)
    cow = inter(prism(rpoly([(1.222, 0), (1.214, .30), (1.170, .540), (1.090, .735, .02), (.68, .735), (.68, -.735), (1.090, -.735, .02), (1.170, -.540), (1.214, -.30)], 4), "z", .90, 1.20), B.solid(-.1))
    parts[i:i + 1] = split_multi(body, [(low, "Trim"), (cow, "Trim")])
    for s in (1, -1):
        rf = rpoly([(s * .560, .492, .008), (s * .560, .516, .008), (s * .800, .524, .008), (s * .800, .500, .008)], 3); c.add(on_x(B, rf, -.0015, "RedLens", False))
    di = rpoly([(-.380, .318, .02), (-.440, .405, .015), (.440, .405, .015), (.380, .318, .02)], 4); c.add(on_x(B, di, -.004, "Gloss", False))
    for y in (.60, .51):
        c.add(tailpipe(-2.165, y, .300, .032, .12, "Chrome", hero, .5))
    # ---- handles, mirrors, wipers, fin
    if hero:
        for x, z in ((-.150, .868), (-.985, .890)):
            y = B.y_at(x, z); c.add2(bevel(box(x, y + .013, z, .190, .020, .028, "Paint"), .009, 3), box(x + .01, y + .001, z - .004, .125, .008, .044, "Trim", 0))
        xw = lambda y, z: G.x_at(y, z) + .011
        for a_, b_ in ((.60, .00), (.02, -.56)):
            c.add(tube([(xw(y, .988 + .013 * k / 8), y, .988 + .013 * k / 8) for k, y in enumerate(np.linspace(a_, b_, 9))], .0056, 6, "Trim"))
    m = pt.mirror_stalk(.735, .955, 1.030, .115, .190, .118, None, "Paint", hero, .040); ind = bevel(box(.7940, .985, 1.022, .010, .105, .009, "Amber"), .003, 1)
    c.add2(m, ind, bevel(prism(rpoly([(.790, .945, .01), (.700, .945, .01), (.708, .982, .01), (.775, .982, .01)], 3), "y", .790, .930, "Gloss"), .010, 2), bevel(box(.738, .895, .978, .070, .070, .036, "Trim"), .014, 2))
    fin = [(-1.000, -.02), (-1.000, .003), (-1.070, .030), (-1.125, .054), (-1.148, .056), (-1.160, .042), (-1.168, -.02)]
    c.add(bevel(prism(rpoly([(*p, .004) for p in fin], 2), "y", -.013, .013, "Paint").move(0, 0, G.z_at(-1.08, 0)), .008, 3))
    c.add(box(-.02, 0, .195, 3.50, 1.34, .05, "Liner"))
    # ---- cabin
    interior(c, .05, .585, .70, seat_mat="Seat", w=.37, dash_x=.800, dash_z=.955, dash_len=.32)
    hw = prism(arch_outline(RX, R, AR + .024, hero), "y", .472, 1.0, "Seat")
    c.add(rear_seat(-.800, .630, .64, back=.46, heads=(.36, 0, -.36), hero=hero, off=(hw, hw.flipy())))
    zs = .990; c.add(box(-1.46, 0, zs - .011, .62, 1.24, .020, "Interior"))
    c.add(bevel(box(.735, -.02, 1.040, .016, .300, .115, "Gloss"), .006, 2))
    c.add(tube([(.300, 0, .600), (.285, 0, .690)], .010, 8 if hero else 5, "Metal"), sphere((.283, 0, .715), .026, 14 if hero else 6, "Wood", 1, 1, 1.25))  # the gear lever is a pine cone, as it was in 1983
    # ---- the piglet on the shelf behind the back seat. It looks out of the back window. The head hangs in a ring, as it does in a nodding dog
    n_ = 20 if hero else 8; x0, y0 = SHELF; zn = zs + .078; META["spins"][0]["pivot"] = [x0, y0, round(zn, 4)]
    k = lambda p: p.scale(1.12, 1.12, 1.12)
    bd = [sphere((.066, 0, .050), .034, n_, "Wood", 1.75, 1, 1.02), *[cyl((.066 + a, b, .010), .0085, .036, "z", 10 if hero else 5, "Wood") for a in (-.036, .036) for b in (-.019, .019)]]
    bd += [tube([(.122, 0, .058), (.130, 0, .050), (.131, .003, .038)], .0026, 5, "Wood"), cyl((.066, 0, -.006), .050, .004, "z", n_, "Trim").scale(1.3, 1, 1).move(-.020, 0, 0)]
    for a in (-.62, 0, .62):  # striped along the back, as all of them are for the first six months
        bd.append(tube([(.066 + 1.745 * .0343 * math.cos(t), .0345 * math.sin(t) * math.sin(a), .050 + .0352 * math.sin(t) * math.cos(a)) for t in np.linspace(.42, math.pi - .42, 13 if hero else 5)], .0036, 6 if hero else 4, "Cream"))
    c.add(k(join(*bd)).move(x0, y0, zs + .004))
    hd = [sphere((-.018, 0, .006), .0285, n_, "Wood", 1.18, .96, .98), lathe([(0, -.052), (.0150, -.052), (.0165, -.049), (.0170, -.024), (.0240, .0), (0, .0)], n_, "x", "Wood").move(-.016, 0, -.004), cyl((-.0700, 0, -.004), .0150, .005, "x", n_, "Rubber")]
    for s in (1, -1):
        hd += [sphere((-.038, s * .0185, .0185), .0046, 8 if hero else 5, "Gloss"), bevel(prism(rpoly([(-.002, .022, .003), (.010, .052, .004), (.020, .022, .003)], 3), "y", s * .016 - .003, s * .016 + .003, "Wood"), .0015, 1).rot("x", s * -22, (0, s * .016, .022))]
    for s in (1, 0, -1):
        hd.append(tube([(-.018 + .0340 * math.cos(t), s * .0115 * math.sin(t), .006 + .0285 * math.sin(t)) for t in np.linspace(.55, 2.15, 9 if hero else 4)], .0030, 5, "Cream"))
    c.add(k(join(*hd)).move(x0, y0, zn), node="spin_nod", pivot=(x0, y0, zn))
    rk = dict(style="twin", n=5, dish=.018, center=-.004, lip=.009, bolts=5, mat="Rim", barrel="Rim2", spoke_w=1, cap="Gloss")
    c.wheels(dict(R=R, W=.225, rim_r=.236, rim_kw=rk, tyre_kw=dict(letters=None)))
    return sober(c)
