"""Kazehaya San '22: a compact hybrid crossover, five doors, five seats. The most ordinary car of its day, on purpose.
San is three, and every lamp on it is drawn as three strokes, one above the other, the way the number is written."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.68
FX, RX = 1.40, -1.28
R = .370
META = dict(id="san", fine=True, len=4.48, w=1.86, h=1.71, mid=0, wb=WB,
            axles=[dict(x=FX, y=.788, r=R, w=.232, kit="F", steer=True), dict(x=RX, y=.792, r=R, w=.232, kit="R")],
            exhaust=[], head=[[2.05, .62, .890]], tail=[[-2.17, .66, 1.015]], eye=[.03, -.37, 1.345], rhd=True, hood=[1.06, 1.275])


def san(y, z, w, h, t):
    """Three strokes: one, two, three. The middle one is the shortest and the last is the longest."""
    return [rect(y - w * k / 2, y + w * k / 2, z + d * h - t / 2, z + d * h + t / 2, t * .3) for k, d in ((.84, 1), (.70, 0), (1, -1))]


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.155, .20, .175), .25, .30, 1, {}), "Paint2": ((.012, .012, .014), 0, .12, 1, {}), "Seat": (.11, .11, .115), "Accent": (.55, .02, .03), "Rim": ((.62, .63, .65), 1, .22, 0, {}), "Rim2": (.03, .03, .034), "Trim": (.022, .022, .024)}
    nu = (20, 86, 18) if hero else (7, 20, 5); ns, nc = (5, 7) if hero else (2, 2); N = 40 if hero else 12
    def ridge(P):  # two long folds in the bonnet, from the screen to the outer ends of the grille
        x, y, z = P[..., 0], np.abs(P[..., 1]), P[..., 2]; at = .430 + .115 * smooth(2.15, 1.05, x)
        P[..., 2] += .0095 * np.exp(-((y - at) / .046) ** 2) * smooth(1.00, 1.30, x) * (1 - smooth(1.90, 2.14, x)) * (z > .9); return P
    zt = [(2.24, .945), (2.16, .988), (1.98, 1.030), (1.60, 1.080), (1.20, 1.120), (.95, 1.136), (.40, 1.130), (-1.20, 1.140), (-1.70, 1.150), (-1.95, 1.180), (-2.24, 1.215)]
    B = Loft(2.24, -2.24, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.24, .36), (1.40, .46), (0, .50), (-2.24, .46)], z=[(a, b - .005) for a, b in zt], r=.46),
        dict(y=[(2.24, .64), (1.88, .750), (1.40, .806), (.90, .814), (-1.20, .826), (-1.70, .800), (-2.24, .690)], z=[(2.24, .915), (1.88, 1.014), (1.40, 1.070), (.90, 1.094), (-.60, 1.098), (-1.30, 1.112), (-1.75, 1.132), (-2.24, 1.205)], r=.34),
        dict(y=[(2.24, .792), (1.88, .890), (1.40, .926), (.70, .912), (0, .906), (-.70, .912), (-1.28, .936), (-1.88, .908), (-2.24, .806)], z=[(2.24, .830), (1.40, .945), (.40, .975), (-.60, .990), (-1.28, 1.020), (-2.24, 1.024)], r=.24),
        dict(y=[(2.24, .806), (1.88, .900), (1.40, .912), (.60, .880), (-.50, .882), (-1.28, .922), (-1.88, .910), (-2.24, .824)], z=[(2.24, .620), (1.40, .70), (0, .715), (-1.28, .755), (-2.24, .755)], r=.48),
        dict(y=[(2.24, .800), (1.88, .894), (1.40, .924), (0, .920), (-1.28, .928), (-1.88, .902), (-2.24, .818)], z=[(2.24, .420), (0, .415), (-2.24, .485)], r=.22),
        dict(y=[(2.24, .700), (1.40, .850), (0, .872), (-1.28, .860), (-2.24, .720)], z=[(2.24, .240), (0, .216), (-1.40, .225), (-2.24, .330)], r=.2),
        dict(y=0, z=[(2.24, .240), (0, .216), (-1.40, .225), (-2.24, .330)], r=.1)],
        front=dict(d=.48, p=2.8, prof=[(.21, .075), (.33, .014), (.50, .0), (.70, .004), (.85, .026), (.94, .075), (1.01, .14)], blend=.72),
        rear=dict(d=.34, p=3.1, prof=[(.29, .13), (.43, .020), (.58, .0), (.74, .006), (.92, .018), (1.05, .038), (1.13, .068), (1.20, .120)], blend=.52),
        flares=[dict(x=FX, z=R, r=.410, a=.010, w=.120, zmax=.94, box=0), dict(x=RX, z=R, r=.410, a=.010, w=.130, zmax=.99, box=0)], nu=nu, ns=ns, nc=nc, warp=ridge)
    # ---- the upper half
    xf, xr = 1.14, -2.175
    ffp = [(.93, -.20), (1.09, .0), (1.23, .212), (1.39, .462), (1.53, .700), (1.61, .865), (1.71, 1.10)]; frp = [(.93, .0), (1.13, .0), (1.27, .066), (1.45, .182), (1.58, .284), (1.71, .40)]
    ff, fr = Fn(ffp), Fn(frp)
    rl = [(.44, 1.530), (.22, 1.608), (-.14, 1.666), (-.58, 1.682), (-1.10, 1.668), (-1.52, 1.632), (-1.82, 1.586)]
    X_ = lambda x, z: float(xr + (x - (xr + float(fr(z)))) * (xf - xr) / ((xf - float(ff(z))) - (xr + float(fr(z)))))
    zr = [(X_(x, z), z) for x, z in rl]; lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(xf, xr, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(xf, .38), (-.2, .42), (xr, .40)], z=lr(.008), r=.46),
        dict(y=[(xf, .548), (-.2, .600), (-1.2, .596), (xr, .556)], z=lr(.034), r=.36),
        dict(y=[(xf, .612), (-.2, .668), (-1.2, .664), (xr, .622)], z=lr(.112), r=.32),
        dict(y=[(xf, .806), (-.2, .826), (-1.2, .826), (xr, .770)], z=1.092, r=.2),
        dict(y=[(xf, .806), (-.2, .826), (-1.2, .826), (xr, .770)], z=.89, r=.1), dict(y=0, z=.89, r=.1)],
        front=dict(d=.34, p=3.0, prof=ffp), rear=dict(d=.24, p=3.8, prof=frp),
        nu=(nu[0] - 4 if hero else 5, 52 if hero else 12, nu[2] - 4 if hero else 4), ns=ns, nc=nc)
    ws = rpoly([(-.705, 1.142, .07), (-.560, 1.542, .09), (.560, 1.542, .09), (.705, 1.142, .07)], 6)
    rw = rpoly([(-.620, 1.195, .07), (-.530, 1.525, .07), (.530, 1.525, .07), (.620, 1.195, .07)], 6)
    w1 = rpoly([(.780, 1.140, .03), (.245, 1.500, .16), (-.310, 1.562, .02), (-.332, 1.150, .02)], 7)
    w2 = rpoly([(-.396, 1.152, .02), (-.374, 1.564, .02), (-1.130, 1.542, .03), (-1.180, 1.168, .03)], 7)
    w3 = rpoly([(-1.236, 1.170, .02), (-1.186, 1.540, .02), (-1.400, 1.518, .08), (-1.720, 1.285, .05), (-1.640, 1.222, .05)], 7)
    d1 = rpoly([(.872, .25, .07), (.925, .68, .10), (.870, 1.094, .04), (.238, 1.536, .17), (-.342, 1.596, .02), (-.364, .25, .05)], 7)
    d2 = rpoly([(-.364, .25, .05), (-.342, 1.596, .02), (-1.162, 1.576, .05), (-1.226, 1.110, .05), (-1.240, .930, .08), (-.950, .715, .15), (-.860, .25, .07)], 7)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((1.087, 2), (0, 1.117)))
    ex = [inter(g, above) for g in groove(d1, .0055, "y", .45, 1.3) + groove(d2, .0055, "y", .45, 1.3)] if hero else ()
    # no floor at the height of the windows: one can see down to the cushions
    glasshouse(c, G, [(ws, "x", -.1, 2.0, False), (rw, "x", -3, -1.4, False), (w1, "y", .45, 1.3, True), (w2, "y", .45, 1.3, True), (w3, "y", .45, 1.3, True)], mat="Paint", extra=[*ex, box(-.39, 0, .91, 2.30, 1.40, .14, "Interior")], frame=.012, frame_mat="Gloss", wall="Gloss", depth=.005)
    for a, b, e, f in ((-.332, -.310, -.396, -.374), (-1.180, -1.130, -1.236, -1.186)):  # the posts between the side windows are dark
        q = prism(np.array([(a + .004, 1.144), (b + .004, 1.570), (f - .004, 1.570), (e - .004, 1.144)]), "y", .45, 1.3); c.add2(G.sheet(-.0012, q, mat="Gloss"))
    # the roof can be had in a second colour: a skin from the top of the screen to the spoiler
    shell = c.nodes["body"]["parts"]; k_ = max((k for k, p in enumerate(shell)), key=lambda k: np.ptp(shell[k].V[:, 0]) * np.ptp(shell[k].V[:, 2]))
    a, b = split(shell[k_], inter(prism(np.array([(1.2, 1.545), (.245, 1.541), (-.342, 1.599), (-1.162, 1.579), (-1.440, 1.550), (-1.86, 1.505), (-2.3, 1.48), (-2.3, 2), (1.2, 2)]), "y", -2, 2), box(-.6, 0, 1.63, 4, 3, .9)), to="Paint2"); shell[k_:k_ + 1] = [a, b]
    # a bright line under the side windows
    st_ = [(.810, 1.126), (.30, 1.1325), (-.35, 1.1375), (-1.15, 1.1535), (-1.42, 1.1740), (-1.640, 1.2080)]
    c.add2(G.sheet(-.0022, prism(stroke([tuple(p) for p in bsp(st_, 40 if hero else 10)], .009), "y", .45, 1.3), mat="Chrome"))
    # ---- body
    AR = .406; body = arches(B.solid(0, "Paint"), hero, [(FX, R, AR), (RX, R, AR)], inner=.50)
    body = cut(body, bevel(box(-.36, 0, 1.06, 2.46, 1.48, 1.16, "Interior"), .05, 2), inter(G.solid(.032, "Interior"), box(-1.18, 0, 1.15, 1.9, 1.7, .5, "Interior")))
    # the cabin is cut down past the tops of the rear wheels: a housing over each of them closes it again, or one could look up through the arch at the back seat
    hs = inter(cut(prism(arch_outline(RX, R, AR + .016, hero), "y", .482, .86, "Interior"), prism(arch_outline(RX, R, AR, hero), "y", .500, 1.6, "Liner")), box(-.36, 0, 1.06, 2.50, 1.52, 1.20, "Interior")); c.add(hs, hs.flipy())
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(d1, .0058, "y", .70, 1.4) + groove(d2, .0058, "y", .70, 1.4)])
        # bonnet: along the top of the wings and down to the grille
        for s in (1, -1):
            body = cut(body, seam(bsp([(1.00, s * .776), (1.40, s * .750), (1.78, s * .676), (2.02, s * .570), (2.13, s * .505), (2.28, s * .470)], 50), .0058, "z", .935, 1.4, B, .014))
        # tailgate: down beside the plate and along the top of the bumper
        tg = ring_prism(rpoly([(-.735, 1.6), (-.735, .660, .07), (.735, .660, .07), (.735, 1.6)], 5), .0060, "x", -3, -1.9, "Gap")
        body = cut(body, cut(tg, B.solid(.014, "Gap"), prism(np.array([(-3, 1.15), (3, 1.15), (3, 3), (-3, 3)]), "x", -4, 0)))
        fl = ring_prism(rpoly([(-1.790, .865, .04), (-1.790, 1.005, .04), (-1.640, 1.005, .04), (-1.640, .865, .04)], 5), .005, "y", .6, 1.4, "Gap"); body = cut(body, cut(fl, B.solid(.012, "Gap")))
    # ---- nose. Lamps and grille in one line: the grille joins them
    lo = lambda s, e=0: offset(rpoly([(s * .470, .832, .012), (s * .470, .934, .012), (s * .700, .956, .05), (s * .950, .994, .02), (s * .950, .900, .02), (s * .720, .838, .06)], 6), e)
    cl = lambda e=0: prism(np.array([(1.800 - e, 0), (4, 0), (4, 2), (1.690 - e, 2)]), "y", -2, 2)
    for s in (1, -1):
        w = lambda e=0: inter(prism(lo(s, e), "x", 1, 4), cl(e)); body = cut(body, B.pocket(w(), .050, "Gloss", "Trim"))
        c.add(B.sheet(.0012, prism(lo(s), "x", 1, 4), cl(), mat="Glass"))
        for y, z in ((.535, .882), (.628, .889)):  # two square main beams
            x = B.x_at(y, z); a_ = math.degrees(math.atan2(B.x_at(y - .03, z) - B.x_at(y + .03, z), .06)) * .7
            m = join(bevel(box(-.034, 0, 0, .046, .074, .060, "Rim2"), .010, 2), bevel(box(-.0095, 0, 0, .006, .056, .042, "Head"), .008, 2)); c.add(m.rot("z", s * a_).move(x - .010, s * y, z))
        # three strokes that go round the corner
        for z0, z1, y0 in ((.944, .9530, .735), (.9155, .9245, .772), (.887, .896, .720)):
            q = np.array([(s * y0, z0 - .010), (s * 1.0, z0 + .022), (s * 1.0, z1 + .022), (s * y0, z1 - .010)]); c.add(B.sheet(.0060, prism(q, "x", 1, 4), inter(prism(np.array([(s * .480, .842), (s * .480, .924), (s * .700, .945), (s * .938, .982), (s * .938, .909), (s * .722, .848)]), "x", .9, 4.1), cl(-.036)), mat="Drl"))
    gr = rpoly([(-.470, .926, .012), (.470, .926, .012), (.470, .835, .02), (.400, .695, .04), (-.400, .695, .04), (-.470, .835, .02)], 5)
    body = cut(body, panel_x(B, gr, .055, "Gloss", "Mesh"))
    for z, h in ((.742, .436), (.808, .458), (.874, .468)):
        c.add(skin([[(B.x_at(y, z) - .006 - d, y, z + q) for d, q in ((.030, -.013), (.004, -.010), (.0, .0), (.004, .010), (.030, .013))] for y in np.linspace(-h, h, 21 if hero else 5)], "Gloss"))
    # the maker's mark, a bicycle bell from above: the rim, the nut, the thumb lever
    zb = .811; xb = B.x_at(0, zb); bell = [lathe([(0, .016), (.016, .0150), (.032, .0105), (.043, .002), (.0485, -.009), (.0500, -.012), (.0500, -.018), (.0440, -.018), (0, -.018)], N, "x", "Chrome"), cyl((.0165, 0, 0), .0105, .007, "x", 18 if hero else 8, "Accent")]
    bell.append(bevel(box(-.012, 0, .056, .008, .016, .026, "Chrome"), .003, 2).rot("x", 118)); c.add(join(*bell).scale(1.18, 1.18, 1.18).move(xb + .010, 0, zb))
    c.add(plate(B.x_at(0, .620) + .010, .618, True, .44, .108, "Trim"))
    mo = rpoly([(-.500, .532, .03), (.500, .532, .03), (.640, .325, .03), (-.640, .325, .03)], 5); body = cut(body, panel_x(B, mo, .060, "Trim", "Mesh"))
    for z in (.379, .429, .479):
        h = np.interp(z, [.325, .532], [.625, .490]); c.add(tube([(B.x_at(y, z) - .020, y, z) for y in np.linspace(-h, h, 17 if hero else 5)], .0062, 6 if hero else 3, "Trim"))
    for s in (1, -1):  # a dark corner each side, with a fog lamp in it
        o = rpoly([(s * .705, .420, .02), (s * .660, .600, .03), (s * .805, .655, .04), (s * .842, .462, .03)], 5); body = cut(body, panel_x(B, o, .034, "Gloss", "Trim"))
        x = B.x_at(.750, .515); a_ = math.degrees(math.atan2(B.x_at(.720, .515) - B.x_at(.780, .515), .06)) * .8
        c.add(join(bevel(box(-.020, 0, 0, .030, .096, .040, "Gloss"), .008, 2), bevel(box(-.0035, 0, 0, .006, .078, .022, "Lens"), .004, 1), box(-.006, 0, 0, .004, .070, .016, "Reverse")).rot("z", s * a_).move(x - .010, s * .750, .515))
    sk = rpoly([(-.430, .308, .02), (.430, .308, .02), (.375, .258, .012), (-.375, .258, .012)], 4); c.add(on_x(B, sk, -.005, "Metal"))
    # ---- tail. The same three strokes, in red, either side of the maker's name
    tl = lambda s, e=0: offset(rpoly([(s * .400, .930, .012), (s * .400, 1.040, .012), (s * .960, 1.056, .02), (s * .960, .950, .02)], 5), e)
    tc = lambda e=0: prism(np.array([(-4, 0), (-1.940 - e, 0), (-1.865 - e, 2), (-4, 2)]), "y", -2, 2)
    for s in (1, -1):
        body = cut(body, B.pocket(inter(prism(tl(s), "x", -4, -1), tc()), .022, "Gloss", "Gloss"))
        c.add(B.sheet(.0010, prism(tl(s, -.0015), "x", -4, -1), tc(.002), mat="RedLens"))
        for z, y0 in ((1.022, .490), (.988, .565), (.954, .440)):
            q = np.array([(s * y0, z - .0065), (s * 1.0, z + .0035), (s * 1.0, z + .0165), (s * y0, z + .0065)]); c.add(B.sheet(-.0006, prism(q, "x", -4, -1), inter(prism(np.array([(s * .408, .938), (s * .408, 1.032), (s * .952, 1.048), (s * .952, .958)]), "x", -4.1, -.9), tc(.014)), mat="Tail"))
    st2 = rect(-.400, .400, .944, 1.027, .004); body = cut(body, panel_x(B, st2, .010, "Gloss", "Gloss", False))
    if hero:
        c.add(script(B, "K A Z E H A Y A", .038, 0, .972, bold=.0012, res=5)); k = c.nodes["body"]["parts"][-1]; k.V[:, 0] += .0085
        c.add(script(B, "San", .054, -.560, .864, bold=.0009, res=5), script(B, "H Y B R I D", .027, .560, .872, bold=.0009, res=4))
    pk = rect(-.300, .300, .730, .885, .03); body = cut(body, panel_x(B, pk, .026, "Trim", "Trim", False)); c.add(plate(B.x_at(0, .800, False) + .014, .797, False, .44, .108, "Trim"))
    c.add(bevel(box(B.x_at(0, .897, False) - .004, 0, .899, .024, .62, .020, "Gloss"), .005, 1))
    for s in (1, -1):
        rf = rpoly([(s * .575, .562, .008), (s * .575, .593, .008), (s * .815, .601, .008), (s * .815, .570, .008)], 3); body = cut(body, panel_x(B, offset(rf, .012), .012, "Trim", "Trim", False)); c.add(on_x(B, rf, .002, "RedLens", False))
        # reversing lamp and indicator, side by side in the bumper
        for d, y0, y1, h, mt in ((-.0008, .575, .815, .018, "Gloss"), (-.0022, .583, .692, .0115, "Reverse"), (-.0022, .700, .807, .0115, "Amber")):
            c.add(B.sheet(d, prism(rect(y0, y1, .500 - h, .500 + h, .004, s), "x", -4, -1), mat=mt))
    c.add(on_x(B, rpoly([(-.420, .405, .02), (.420, .405, .02), (.470, .468, .012), (-.470, .468, .012)], 4), -.005, "Metal", False))
    c.add(body)
    # bumpers: dark below
    parts = c.nodes["body"]["parts"]; i = [k for k, p in enumerate(parts) if p is body][0]
    low = prism(np.array([(3, -.1), (3, .350), (1.78, .365), (1.78, .30), (-1.62, .30), (-1.62, .542), (-3, .535), (-3, -.1)]), "y", -2, 2)
    cow = inter(prism(rpoly([(1.128, 0), (1.118, .30), (1.070, .560), (1.000, .742, .02), (.60, .742), (.60, -.742), (1.000, -.742, .02), (1.070, -.560), (1.118, -.30)], 4), "z", 1.04, 1.30), B.solid(-.1))  # the sill under the screen, where the wipers live
    parts[i:i + 1] = split_multi(body, [(low, "Trim"), (cow, "Trim")])
    # cladding: a lip over each wheel and a sill between them, standing off the doors
    ow = .452; reg = union(prism(arch_outline(FX, R, ow, hero), "y", -2, 2), prism(arch_outline(RX, R, ow, hero), "y", -2, 2), prism(np.array([(1.30, -.1), (1.30, .330), (1.00, .358), (-.80, .358), (-1.10, .330), (-1.10, -.1)]), "y", -2, 2))
    cz = prism(np.array([(FX + ow, .20), (FX + ow, 1.2), (RX - ow, 1.2), (RX - ow, .20)]), "y", -2, 2)
    cd = inter(inter(B.solid(-.009, "Trim"), reg.mat("Trim")), cz.mat("Trim")); cd = cut(cd, B.solid(.022, "Trim"), box(0, 0, .5, 6, 1.20, 2, "Trim"))
    for x in (FX, RX):
        q = prism(arch_outline(x, R, AR - .004, hero), "y", .4, 1.6, "Trim"); cd = cut(cd, q, q.flipy())
    if hero:
        cd = cut(cd, *groove(d1, .0058, "y", .70, 1.4), *groove(d2, .0058, "y", .70, 1.4)); cd = bevel(cd, .0030, 2, 50)
    c.add(cd)
    # ---- handles, mirrors, wipers, rails, fin, spoiler
    if hero:
        for x, z in ((-.200, .990), (-1.040, 1.010)):
            y = B.y_at(x, z); c.add2(bevel(box(x, y + .013, z, .190, .020, .030, "Paint"), .009, 3), box(x + .01, y + .001, z - .004, .125, .008, .046, "Trim", 0))
        xw = lambda y, z: G.x_at(y, z) + .011
        for a_, b_ in ((.62, .00), (.02, -.58)):
            c.add(tube([(xw(y, 1.148 + .014 * k / 8), y, 1.148 + .014 * k / 8) for k, y in enumerate(np.linspace(a_, b_, 9))], .0058, 6, "Trim"))
        xg = lambda y, z: G.x_at(y, z, False) - .012
        c.add(tube([(xg(y, 1.206 + .014 * k / 6), y, 1.206 + .014 * k / 6) for k, y in enumerate(np.linspace(.02, -.36, 7))], .0062, 6, "Trim"), cyl((xg(.03, 1.190) + .004, .03, 1.188), .020, .022, "x", 20, "Trim"))
    m = pt.mirror_stalk(.680, .950, 1.190, .120, .200, .140, None, "Paint2", hero, .044); ind = bevel(box(.7415, .980, 1.180, .010, .110, .010, "Amber"), .003, 1)
    c.add2(m, ind, bevel(prism(rpoly([(.735, 1.105, .01), (.645, 1.105, .01), (.655, 1.134, .01), (.720, 1.134, .01)], 3), "y", .800, .930, "Trim"), .010, 2), bevel(box(.684, .905, 1.126, .072, .070, .046, "Trim"), .018, 2))
    for s in (1, -1):  # roof rails on three feet
        yr = lambda x: .588 - .012 * (x + .7) ** 2
        xs = np.linspace(.060, -1.500, 22 if hero else 6); e = lambda x: .034 * min(1, max(0, min(.060 - x, x + 1.500)) / .11) ** .6
        c.add(skin([[(x, s * (yr(x) + a_), G.z_at(x, yr(x)) + e(x) + b_) for a_, b_ in ((-.013, -.011), (-.013, .008), (-.006, .014), (.006, .014), (.013, .008), (.013, -.011))] for x in xs], "Trim"))
        for x in (.0, -.720, -1.430):
            c.add(bevel(box(x, s * yr(x), G.z_at(x, yr(x)) + .008, .11, .024, .044, "Trim"), .008, 2))
    fin = [(-1.420, -.02), (-1.420, .003), (-1.500, .034), (-1.565, .064), (-1.590, .066), (-1.604, .050), (-1.612, -.02)]
    c.add(bevel(prism(rpoly([(*p, .004) for p in fin], 2), "y", -.014, .014, "Paint2").move(0, 0, G.z_at(-1.52, 0)), .008, 3))
    # the spoiler carries the roof on past the back window
    ys = np.linspace(-.585, .585, 25 if hero else 7); sp = []
    for y in ys:
        k = 1 - (abs(y) / .600) ** 8; xe = -1.985 + .050 * (y / .585) ** 2; x0 = -1.680; z0 = G.z_at(x0, y); z1 = z0 - .052 - .012 * (1 - k)
        xm = (x0 + xe) / 2; sp.append([(x0, y, z0 - .020), (x0, y, z0 + .0010), (xm, y, (z0 + z1) / 2 + .010), (xe + .010, y, z1 + .002), (xe, y, z1 - .006), (xe + .012, y, z1 - .018), (xm, y, z1 - .020), (x0 - .010, y, z0 - .060)])
    c.add(skin(sp, "Paint2"))
    zb_ = G.z_at(-1.680, 0) - .052; c.add(bevel(box(-1.9835, 0, zb_ - .0105, .006, .300, .0085, "RedLens"), .002, 1))
    c.add(box(-.02, 0, .245, 3.16, 1.34, .05, "Liner"))
    # ---- cabin
    interior(c, -.02, .770, .70, rhd=True, seat_mat="Seat", w=.37, dash_x=.720, dash_z=1.110, dash_len=.29)
    hw = prism(arch_outline(RX, R, AR + .024, hero), "y", .472, 1.0, "Seat")
    c.add(rear_seat(-.865, .780, .64, back=.50, heads=(.38, 0, -.38), hero=hero, off=(hw, hw.flipy())), box(-1.64, 0, 1.112, .88, 1.26, .020, "Interior"))
    c.add(bevel(box(.650, 0, 1.190, .018, .270, .150, "Gloss"), .006, 2))
    if hero:  # a box of tissues on the shelf at the back, as in most of them
        c.add(bevel(box(-1.56, .16, 1.149, .115, .235, .052, "Cream"), .003, 1), skin([[(-1.56 + r * math.cos(a) * .6, .16 + r * math.sin(a), z) for a in np.linspace(0, 2 * np.pi, 9, endpoint=False)] for z, r in ((1.172, .020), (1.190, .026), (1.210, .034), (1.222, .018))], "White"))
    rk = dict(style="twin", n=5, dish=.020, center=-.004, lip=.008, bolts=5, mat="Rim", barrel="Rim2", spoke_w=1, cap="Gloss")
    c.wheels(dict(R=R, W=.232, rim_r=.252, rim_kw=rk, tyre_kw=dict(letters=None)))
    return sober(c)
