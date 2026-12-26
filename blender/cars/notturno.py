"""Valtorre Notturno '62: a V12 written as a lullaby. Long bonnet, thin pillars, a shelf behind the seats for a child to sleep on."""
from kit.car import *
from kit import parts as pt

WB = 2.56
FX, RX = 1.33, -1.23
R_ = .325
DY = .345
# the trim of the windscreen pillars as the driver sees it, a little inside the skin, a strip along each window. The game draws it in the driver's view only
PILLAR = [[[0.338, 0.632, 0.935], [0.256, 0.603, 0.991], [0.169, 0.578, 1.039], [0.079, 0.556, 1.08], [-0.015, 0.539, 1.112], [-0.113, 0.525, 1.137], [-0.216, 0.516, 1.153], [-0.322, 0.51, 1.162], [-0.433, 0.508, 1.163]], [[0.266, 0.662, 0.908], [0.197, 0.627, 0.971], [0.123, 0.597, 1.025], [0.046, 0.571, 1.07], [-0.037, 0.549, 1.106], [-0.123, 0.531, 1.134], [-0.214, 0.518, 1.153], [-0.31, 0.509, 1.164], [-0.409, 0.505, 1.165]]]
META = dict(id="notturno", len=4.42, w=1.76, h=1.27, mid=-.02, wb=WB,
            axles=[dict(x=FX, y=.715, r=R_, w=.185, kit="F", steer=True), dict(x=RX, y=.720, r=R_, w=.195, kit="R")],
            exhaust=[[-2.23, .47, .283], [-2.23, -.47, .283]], head=[[1.98, .585, .615]], tail=[[-2.19, .535, .640]], eye=[-.46, DY, 1.045], inside=[dict(m="Interior", r=0.015, p=[[x, s * y, z] for x, y, z in q]) for q in PILLAR for s in (1, -1)], rhd=False, popup=False)


def bear(hero):
    """Property of L. Valtorre, aged six. Lying on its back, head at +y, origin underneath."""
    n = 18 if hero else 7
    b = lambda x, y, z, r, sx=1, sy=1, sz=1, m="Cone": sphere((x, y, z), r, n, m, sx, sy, sz)
    P = [b(0, 0, .055, .062, 1, 1.18, .88), b(0, .098, .066, .050, 1.02, .95, .94), b(0, .098, .112, .021, 1, 1, .8, "Cream"), b(0, .099, .128, .007, 1.2, 1, .8, "Gloss")]
    for s in (1, -1):
        P += [b(s * .044, .132, .064, .018, 1, 1, .7), b(s * .018, .112, .110, .0055, 1, 1, 1, "Gloss"), b(s * .072, .030, .060, .024, 1.9, .9, .9).rot("z", s * -24, (s * .05, .03, .06)), b(s * .042, -.082, .052, .028, .95, 1.75, .95), b(s * .046, -.128, .062, .024, .9, .7, 1.1, "Cream")]
    return join(*P)


def strip(path, w, h, mat, hero, out=(0, 0, 1)):
    """Flat bright moulding laid along a path."""
    P = np.asarray(path, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); o = np.array(out, float)
    R = []
    for p, t in zip(P, T):
        s = np.cross(t, o); s /= np.linalg.norm(s); u = np.cross(s, t)
        R.append([p - s * w - u * .004, p - s * w * .8 + u * h * .7, p + u * h, p + s * w * .8 + u * h * .7, p + s * w - u * .004])
    return skin(R, mat)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.25, .36, .42), "Paint2": (.012, .016, .040), "Rim": (.80, .80, .82), "Rim2": (.62, .63, .65), "Seat": (.23, .052, .020), "Cone": (.30, .16, .065), "Cream": (.72, .62, .44), "Curtain": (.30, .035, .035), "Accent": (.80, .62, .10)}
    nu = (18, 90, 14) if hero else (6, 26, 4); ns, nc = (5, 6) if hero else (2, 2)
    # ---- body: two long wing crests, a bonnet lying between them, hips that arrive late
    zt = [(2.20, .500), (2.06, .590), (1.75, .705), (1.35, .782), (.9, .835), (.5, .868), (-.4, .875), (-1.2, .868), (-1.7, .838), (-2.02, .808), (-2.22, .800)]
    zc = [(2.20, .500), (2.02, .625), (1.72, .748), (1.36, .806), (1.0, .812), (.55, .800), (.05, .795), (-.45, .815), (-.85, .862), (-1.22, .884), (-1.62, .858), (-2.0, .806), (-2.22, .785)]
    ln = lambda z, d: [(a, b - d) for a, b in z]
    B = Loft(2.20, -2.22, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.20, .34), (1.6, .40), (.6, .48), (-.6, .52), (-2.22, .42)], z=ln(zt, .007), r=.5),
        dict(y=[(2.20, .57), (1.6, .645), (.6, .700), (-.3, .692), (-1.2, .715), (-2.22, .590)], z=zc, r=.48),
        dict(y=[(2.20, .70), (1.5, .795), (.6, .800), (-.3, .790), (-1.2, .838), (-2.22, .700)], z=ln(zc, .095), r=.42),
        dict(y=[(2.20, .725), (1.4, .842), (.6, .838), (-.25, .826), (-1.2, .880), (-2.22, .735)], z=[(2.20, .455), (.4, .520), (-1.2, .560), (-2.22, .570)], r=.40),
        dict(y=[(2.20, .69), (1.3, .812), (.6, .808), (-.25, .800), (-1.2, .845), (-2.22, .700)], z=[(2.20, .300), (.9, .262), (-1.0, .268), (-2.22, .390)], r=.32),
        dict(y=[(2.20, .56), (1.3, .70), (-1.2, .73), (-2.22, .575)], z=[(2.20, .225), (.9, .178), (-1.0, .185), (-2.22, .315)], r=.2),
        dict(y=0, z=[(2.20, .225), (.9, .178), (-1.0, .185), (-2.22, .315)], r=.1)],
        front=dict(d=.44, p=2.35, prof=[(.16, .14), (.26, .055), (.36, .010), (.45, .0), (.53, .025), (.62, .10), (.70, .20)], blend=.62),
        rear=dict(d=.24, p=3.6, prof=[(.25, .13), (.40, .055), (.55, .018), (.70, .004), (.785, .0)], blend=.45),
        flares=[dict(x=FX, z=.325, r=.362, a=.012, w=.16, box=.4, zmax=.72), dict(x=RX, z=.325, r=.362, a=.010, w=.16, box=.4, zmax=.76)], nu=nu, ns=ns, nc=nc)
    zr = [(.66, 1.105), (.40, 1.185), (.05, 1.243), (-.35, 1.262), (-.75, 1.235), (-1.15, 1.150), (-1.55, 1.020), (-1.90, .888), (-2.02, .840)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.70, -2.00, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.70, .34), (-.4, .36), (-2.0, .36)], z=lr(.006), r=.5),
        dict(y=[(.70, .52), (-.4, .515), (-1.3, .50), (-2.0, .50)], z=lr(.036), r=.45),
        dict(y=[(.70, .60), (-.4, .595), (-1.3, .585), (-2.0, .58)], z=[(.70, 1.0), (.2, 1.110), (-.35, 1.152), (-.85, 1.115), (-1.4, .985), (-2.0, .800)], r=.36),
        dict(y=[(.70, .71), (-.4, .712), (-1.2, .700), (-2.0, .62)], z=[(.70, .850), (-.4, .860), (-1.3, .872), (-2.0, .740)], r=.2),
        dict(y=[(.70, .71), (-.4, .712), (-1.2, .700), (-2.0, .62)], z=.66, r=.1), dict(y=0, z=.66, r=.1)],
        front=dict(d=.34, p=2.5, prof=[(.66, -.12), (.86, .02), (1.0, .20), (1.15, .43), (1.24, .62), (1.27, .72)]),
        rear=dict(d=.18, p=3.0, prof=[(.66, .0), (.80, .0), (.88, .05), (1.27, .20)]),
        nu=(nu[0], nu[1] // 2, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.655, .905, .06), (-.515, 1.195, .08), (.515, 1.195, .08), (.655, .905, .06)], 7)
    rw = rpoly([(-.505, .935, .08), (-.470, 1.185, .09), (.470, 1.185, .09), (.505, .935, .08)], 7)
    dw = rpoly([(.265, .908, .03), (-.045, 1.140, .10), (-.400, 1.192, .20), (-.690, 1.180, .02), (-.735, .908, .02)], 7)
    qw = rpoly([(-.778, .910, .02), (-.735, 1.172, .02), (-1.000, 1.112, .12), (-1.265, .985, .05), (-1.200, .918, .05)], 7)
    door = rpoly([(.395, .285, .05), (.420, .60, .10), (.385, .905, .02), (-.030, 1.176, .11), (-.400, 1.226, .20), (-.712, 1.212, .02), (-.760, .880, .06), (-.735, .60, .10), (-.640, .285, .08)], 7)
    lo_, hi_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((0, .888), (.850, 1.10)))
    extra = [inter(g, hi_) for g in groove(door, .0055, "y", .40, 1.3)] if hero else []
    glasshouse(c, G, [(ws, "x", -.35, 1.6, False), (rw, "x", -2.6, -.95, False), (dw, "y", .35, 1.3, True), (qw, "y", .35, 1.3, True)], extra=extra, frame=.0115, frame_mat="Chrome", th=.028)
    body = arches(B.solid(0, "Paint"), hero, [(FX, R_, .368), (RX, R_, .368)], inner=.46)
    tub = rpoly([(-1.50, -.665, .06), (.20, -.665, .16), (.44, -.52, .16), (.50, -.30, .20), (.50, .30, .20), (.44, .52, .16), (.20, .665, .16), (-1.50, .665, .06)], 5)
    body = cut(body, bevel(prism(tub, "z", .31, 1.37, "Interior"), .04, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(door, .006, "y", .70, 1.4)])
        top_ = lambda x0: prism(np.array([(x0, .60), (3, .60), (3, 1.3), (x0, 1.3)]), "y", -1, 1, "Gap")
        bon = rpoly([(1.80, -.34, .16), (1.70, -.47, .10), (.745, -.560, .05), (.745, .560, .05), (1.70, .47, .10), (1.80, .34, .16)], 7)
        body = cut(body, inter(ring_prism(bon, .006, "z", .55, 1.3, "Gap"), top_(.60)))
        body = cut(body, ring_prism(circle(-1.40, .735, .062, 32), .0055, "y", -1.4, -.6, "Gap"))
    # ---- mouth: a wide low oval, egg-crate set well back
    ov = spline_poly([(-.415, .405), (-.37, .485), (-.20, .520), (0, .526), (.20, .520), (.37, .485), (.415, .405), (.33, .338), (.15, .315), (0, .312), (-.15, .315), (-.33, .338)], 72 if hero else 22)
    body = cut(body, prism(ov, "x", 1.70, 3, "Gap"))
    # ---- lamps under clear covers, so that the light arrives gently
    tear = lambda s, e=0: offset(spline_poly([(s * .470, .590), (s * .490, .655), (s * .560, .694), (s * .640, .682), (s * .690, .625), (s * .676, .556), (s * .600, .522), (s * .510, .535)][::s], 48 if hero else 16), e)
    n = 40 if hero else 14
    lamp = join(lathe([(0, -.060), (.060, -.045), (.080, -.004), (.084, .010), (.077, .014), (.070, -.004), (.040, -.034), (0, -.044)], n, "x", "Chrome"), sphere((-.012, 0, 0), .018, 12 if hero else 6, "Head"), cyl((-.022, 0, 0), .058, .004, "x", n, "Head"), sphere((.000, 0, 0), .073, 20 if hero else 8, "Lens", .22, 1, 1))
    for s in (1, -1):
        q = prism(tear(s), "x", 1.45, 2.4)
        body = cut(body, B.pocket(q, .105, "Chrome", "Paint2"))
        lx = B.x_at(.585, .612) - .058
        c.add(lamp.move(lx, s * .583, .608), B.sheet(.003, q, mat="Lens"), B.sheet(-.0035, prism(tear(s, .011), "x", 1.45, 2.4), minus=[prism(tear(s, -.001), "x", 1.4, 2.5)], mat="Chrome"))
        am = (B.x_at(.60, .440), s * .60, .440)
        c.add(cyl((am[0] - .010, am[1], am[2]), .031, .040, "x", 24 if hero else 8, "Chrome"), sphere((am[0] + .010, am[1], am[2]), .025, 14 if hero else 7, "Amber", .55, 1, 1))
    # ---- side vent: five lines and the first bar of the tune
    vx0, vx1, vz = .640, .905, .565
    vent = rpoly([(vx1 + .018, vz - .068, .02), (vx1 + .006, vz + .068, .02), (vx0 - .010, vz + .068, .03), (vx0, vz - .068, .03)], 5)
    body = cut(body, B.pocket(side(vent, .5), .030, "Trim", "Gap"), B.pocket(side(vent, .5).flipy(), .030, "Trim", "Gap"))
    # ---- tail: cut off square, slightly hollow
    tp = prism(rpoly([(-.665, .545, .08), (-.640, .735, .06), (.640, .735, .06), (.665, .545, .08)], 6), "x", -3, -1.95)
    body = cut(body, B.pocket(tp, .016, "Paint", "Paint"))
    c.add(body)
    yv = lambda x, z: B.y_at(x, z)
    for s in (1, -1):
        for k in range(5):
            z = vz - .046 + k * .023; c.add(tube([(x, s * (yv(x, z) - .006), z) for x in np.linspace(vx0 + .004, vx1 + .004, 7 if hero else 3)], .0030, 6 if hero else 3, "Chrome"))
        if hero:
            for i, (u, p) in enumerate(((.10, 1), (.32, 3), (.52, 2), (.74, 0), (.92, 1))):  # reads left to right on both sides
                x = vx1 - .012 - u * (vx1 - vx0 - .02) if s > 0 else vx0 + .012 + u * (vx1 - vx0 - .02)
                z = vz - .046 + p * .023; y = s * (yv(x, z) + .001); d = -1 if s > 0 else 1
                c.add(sphere((x, y, z), .0125, 14, "Brass", 1.25, .55, .88).rot("y", 18 * d, (x, y, z)), tube([(x + d * .0135, y, z + .002), (x + d * .0135, y, z + .058)], .0021, 5, "Brass"))
        c.add(B.sheet(-.0025, side(offset(vent, .007), .5) if s > 0 else side(offset(vent, .007), .5).flipy(), minus=[side(vent, .4) if s > 0 else side(vent, .4).flipy()], mat="Chrome"))
    # grille: egg-crate
    oz = lambda y: [z for z in (np.interp(y, ov[ov[:, 1] > .42][np.argsort(ov[ov[:, 1] > .42][:, 0])][:, 0], ov[ov[:, 1] > .42][np.argsort(ov[ov[:, 1] > .42][:, 0])][:, 1]), np.interp(y, ov[ov[:, 1] < .42][np.argsort(ov[ov[:, 1] < .42][:, 0])][:, 0], ov[ov[:, 1] < .42][np.argsort(ov[ov[:, 1] < .42][:, 0])][:, 1]))]
    face = lambda y, z: 2.165 - .62 * y * y - .55 * (z - .40) ** 2 - .040  # one smooth plane of its own, a hand's width inside the mouth
    for y in np.linspace(-.375, .375, 21) if hero else np.linspace(-.3, .3, 7):
        z1, z0 = oz(y); c.add(skin([[(face(y, z) - .020, y - .0022, z), (face(y, z), y - .0022, z), (face(y, z), y + .0022, z), (face(y, z) - .020, y + .0022, z)] for z in np.linspace(z0, z1, 6 if hero else 2)], "Chrome"))
    for z in (.345, .380, .415, .450, .485) if hero else (.38, .45):
        ys = [y for y in np.linspace(-.42, .42, 85) if oz(np.clip(y, -.40, .40))[1] < z < oz(np.clip(y, -.40, .40))[0]]
        c.add(skin([[(face(y, z) - .016, y, z - .0022), (face(y, z) + .003, y, z - .0022), (face(y, z) + .003, y, z + .0022), (face(y, z) - .016, y, z + .0022)] for y in np.linspace(ys[0], ys[-1], 17 if hero else 4)], "Chrome"))
    xf = lambda y, z: B.x_at(y, z)
    c.add(tube([(xf(y, z) + .001, y, z) for y, z in ov], .0085, 8 if hero else 5, "Chrome", True))
    x0 = B.x_at(0, .585); tilt = math.degrees(math.atan2(B.x_at(0, .600) - B.x_at(0, .570), .03))
    if hero:  # shield: a tuning fork on yellow
        sh = rpoly([(-.026, .624, .004), (.026, .624, .004), (.026, .585, .01), (0, .552, .006), (-.026, .585, .01)], 5)
        fork = [tube([(x0 + .010, -.010, .612), (x0 + .010, -.010, .590), (x0 + .010, -.006, .581), (x0 + .010, 0, .578), (x0 + .010, .006, .581), (x0 + .010, .010, .590), (x0 + .010, .010, .612)], .0022, 6, "Gloss"), tube([(x0 + .010, 0, .578), (x0 + .010, 0, .563)], .0022, 6, "Gloss")]
        c.add(join(prism(sh, "x", x0 - .008, x0 + .008, "Accent"), prism(offset(sh, .003), "x", x0 - .010, x0 + .006, "Chrome"), *fork).rot("y", tilt * .9, (x0, 0, .588)))
    # ---- quarter bumpers: slim, with a rubber heart
    def quarter(z, y0, y1, fr, wrap):
        sg = 1 if fr else -1; pts = [(B.x_at(y, z, fr) + sg * .034, y, z) for y in np.linspace(y0, y1, 14 if hero else 5)]
        x1 = pts[-1][0]; pts += [(x1 - sg * wrap, B.y_at(x1 - sg * wrap, z) + .021, z), (x1 - sg * wrap * 2.1, B.y_at(x1 - sg * wrap * 2.1, z) + .006, z)]
        pr = rpoly([(-.012, -.030, .008), (.008, -.025, .010), (.017, 0, .014), (.008, .025, .010), (-.012, .030, .008)], 3); P = bsp(pts, 30 if hero else 8); R = []
        for i, p in enumerate(P):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); nn = np.cross(t, (0, 0, 1)); nn = nn * (1 if (nn[0] > 0) == fr or abs(nn[0]) < .2 and nn[1] > 0 else -1)
            nn = nn if nn[1] > -.05 else -nn; k = 1 - .45 * smooth(.80, 1, i / (len(P) - 1)); R.append([p + nn * a + np.array([0, 0, b * k]) for a, b in pr])
        return skin(R, "Chrome")
    for z, fr, y0, y1, wr in ((.352, True, .36, .565, .13), (.475, False, .24, .600, .10)):
        q = quarter(z, y0, y1, fr, wr); q.ang = 45; c.add2(q); sg = 1 if fr else -1; x = B.x_at(y0 + .03, z, fr)
        c.add2(bevel(prism(rpoly([(-.030, -.066, .014), (.026, -.056, .02), (.038, 0, .02), (.024, .066, .02), (-.030, .076, .014)], 4) * np.array([sg, 1]) + np.array([x + sg * .032, z]), "y", y0 - .012, y0 + .020, "Chrome"), .007, 2))
    # ---- bonnet: a long low scoop with a bright lip, tapering away to nothing
    sc = []
    for x, w, h in ((1.460, .118, .026), (1.40, .124, .031), (1.25, .122, .030), (1.05, .108, .022), (.90, .085, .010), (.82, .06, .002)):
        z = B.z_at(x, 0) - .012; sc.append([(x, y, z + dz) for y, dz in rpoly([(-w * 1.28, 0), (-w, h + .012, .03), (w, h + .012, .03), (w * 1.28, 0)], 5)])
    zb = B.z_at(1.46, 0); m_ = rpoly([(-.112, zb + .002, .006), (-.100, zb + .020, .010), (.100, zb + .020, .010), (.112, zb + .002, .006)], 4)
    s_ = skin(sc, "Paint"); s_ = cut(s_, prism(m_, "x", 1.34, 1.6, "Gap")); s_.ang = 40; c.add(s_, tube([(1.4615, y, z) for y, z in offset(m_, .003)], .0038, 6 if hero else 4, "Chrome", True))
    c.add(tube([(x, 0, B.z_at(x, 0) + .0005) for x in np.linspace(1.50, 1.96, 14 if hero else 4)], .0045, 6 if hero else 4, "Chrome"))
    # ---- tail furniture
    for s in (1, -1):
        y = .515; x = B.x_at(y, .640, False) + .010
        c.add(cyl((x - .012, s * y, .640), .068, .040, "x", n, "Chrome"), lathe([(.034, 0), (.060, .0), (.056, .014), (.040, .017), (.034, .012)], n, "x", "Tail").rot("z", 180).move(x - .030, s * y, .640), sphere((x - .032, s * y, .640), .031, 16 if hero else 8, "Amber", .40, 1, 1))
        c.add(cyl((x - .004, s * .375, .640), .030, .030, "x", 24 if hero else 8, "Chrome"), sphere((x - .018, s * .375, .640), .024, 14 if hero else 7, "Reverse", .4, 1, 1))
    xp = B.x_at(0, .60, False) + .012
    c.add(bevel(box(xp - .008, 0, .590, .014, .46, .122, "Trim"), .003, 1), box(xp - .0165, 0, .590, .006, .44, .108, "Plate"), bevel(box(xp - .016, 0, .668, .034, .16, .018, "Chrome"), .005, 1))
    if hero:
        c.add(text("Notturno", .070, .0025, "Chrome", bold=.0014).rot("z", -90).rot("y", 4).move(xp - .006, 0, .705))
        for s in (1, -1):  # handles, sill line, crescent on the pillar
            y = yv(-.60, .760); c.add(bevel(box(-.600, s * (y + .016), .762, .120, .014, .016, "Chrome"), .006, 2), cyl((-.552, s * (y + .006), .762), .010, .024, "y", 12, "Chrome"), cyl((-.650, s * (y + .006), .762), .009, .024, "y", 12, "Chrome"))
            m0 = circle(-1.335, .925, .021, 28); m1 = circle(-1.324, .929, .0175, 28); yy = G.y_at(-1.335, .925)
            moon = cut(prism(m0, "y", -.0035, .0035, "Brass"), prism(m1, "y", -.02, .02, "Brass")).rot("x", 14, (0, 0, .925))
            c.add(moon.move(0, yy + .001, 0) if s > 0 else moon.move(0, yy + .001, 0).flipy())
        fy = -yv(-1.40, .735); c.add(cyl((-1.352, fy - .002, .735), .006, .008, "y", 10, "Chrome"))
    c.add2(strip([(x, yv(x, .283) + .001, .283) for x in np.linspace(.86, -.78, 24 if hero else 5)], .010, .006, "Chrome", hero, (0, 1, 0)))
    c.add2(strip([(x, G.y_at(x, .884) + .006, .884 + .012 * smooth(-.9, -1.3, x)) for x in np.linspace(.33, -1.26, 24 if hero else 6)], .0055, .005, "Chrome", hero, (0, 1, .3)))
    for s in (1, -1):
        mx, my = .235, s * .770; mz = B.z_at(mx, .745) + .004
        c.add(tube([(mx, s * .742, mz - .012), (mx + .004, s * .765, mz + .030), (mx + .002, s * .790, mz + .052)], .006, 8 if hero else 5, "Chrome"),
              lathe([(0, .062), (.018, .054), (.036, .028), (.045, -.004), (.045, -.016), (.040, -.018), (0, -.014)], 28 if hero else 10, "x", "Chrome").move(mx + .002, s * .800, mz + .088))
    for y0 in (.44, .52):
        for s in (1, -1):
            c.add(pt.exhaust(-2.120, s * (y0 - .01), .283, .026, .20, "Chrome", hero))
    c.add(*[tube([(-1.62, s * .47, .262), (-1.98, s * .47, .285)], .050, 12 if hero else 5, "Metal") for s in (1, -1)])
    c.add(box(-.02, 0, .195, 3.3, 1.12, .05, "Liner"))
    if hero:
        for y0, y1 in ((-.40, .06), (.10, .54)):
            zz = lambda t: .918 + .040 * t
            c.add(tube([(G.x_at(y, zz(t)) + .010, y, zz(t)) for t, y in zip(np.linspace(0, 1, 8), np.linspace(y0, y1, 8))], .0045, 6, "Metal"), cyl((G.x_at(y0, .90) + .012, y0, .896), .011, .03, "z", 12, "Chrome"))
    # ---- cabin
    dash = bevel(prism(rpoly([(.245, .640, .02), (.205, .770, .02), (.245, .862, .05), (.44, .872, .02), (.60, .860, .01), (.60, .66)], 5), "y", -.655, .655, "Interior"), .008, 2); c.add(inter(dash, prism(offset(tub, -.004), "z", .3, 1.4, "Interior")))
    fx = lambda z: .245 - (z - .640) / .13 * .040
    c.add(bevel(prism(np.array([(fx(.662) - .007, .662), (fx(.768) - .007, .768), (fx(.768) + .012, .768), (fx(.662) + .012, .662)]), "y", -.630, .630, "Paint"), .003, 1))
    c.add(bevel(prism(rpoly([(.205, .845, .01), (.195, .900, .03), (.30, .905, .03), (.36, .865, .01)], 4), "y", DY - .165, DY + .165, "Interior"), .008, 1))  # cowl
    c.add(pt.steering(.030, DY, .765, .190, 20, hero, "Wood"))
    for y, r, z in ((DY - .078, .054, .845), (DY + .078, .054, .845), (.10, .026, .722), (.02, .026, .722), (-.06, .026, .722), (-.14, .034, .722)) if hero else ((DY - .078, .054, .845), (DY + .078, .054, .845)):
        x = fx(z) - .010 if z < .8 else .188; k = 28 if hero else 8
        d = join(lathe([(r * .86, .0), (r, .0), (r, .012), (r * .92, .015), (r * .86, .010)], k, "x", "Chrome"), cyl((.005, 0, 0), r * .90, .006, "x", k, "Gloss" if r != .034 else "Cream"), box(.0095, r * .25, r * .18, .002, r * .85, .003, "White" if r != .034 else "Gloss", 0).rot("x", 30))
        c.add(d.rot("z", 180).rot("y", 14).move(x, y, z))
    tun = bevel(prism(rpoly([(.40, .22), (.40, .60, .06), (.08, .50, .08), (-.90, .43, .02), (-.90, .22)], 5), "y", -.095, .095, "Seat"), .028, 2); c.add(tun)
    c.add(tube([(.02, 0, .50), (.00, 0, .57), (-.015, 0, .615)], .006, 6, "Chrome"), sphere((-.017, 0, .630), .021, 14 if hero else 6, "Wood"))
    for s in (1, -1):
        c.add(pt.seat(-.455, s * .345, .245, "Seat", .90, hero=hero, head=False))
        if hero:
            for q in np.linspace(-.12, .12, 7):
                c.add(tube([(-.455 - .185, s * .345 + q, .245 + .32), (-.455 - .250, s * .345 + q, .245 + .47), (-.455 - .300, s * .345 + q, .245 + .600)], .0085, 6, "Seat"), tube([(-.455 - .10, s * .345 + q, .245 + .190), (-.455 + .06, s * .345 + q, .245 + .203), (-.455 + .225, s * .345 + q, .245 + .213)], .0085, 6, "Seat"))
    # the shelf: exactly as long as Livia Valtorre was in 1958. Quilted; blanket, pillow, bear
    c.add(bevel(box(-1.235, 0, .700, .52, 1.26, .060, "Seat"), .022, 3), bevel(box(-.985, 0, .560, .040, 1.28, .32, "Seat"), .015, 2))
    if hero:
        for y in np.linspace(-.56, .56, 9):
            c.add(tube([(-.99, y, .728), (-1.48, y, .728)], .0075, 6, "Seat"))
    c.add(bevel(box(-1.235, .47, .762, .30, .24, .075, "Cream"), .034, 4))
    bl = []
    for i, y in enumerate(np.linspace(-.56, .24, 26 if hero else 6)):
        w = .185 + .010 * math.sin(i * 1.1); hump = .030 + .010 * math.sin(i * .7) + .006 * math.sin(i * 2.3)
        prof = [(-w - .02, .732), (-w * .8, .742 + hump * .5), (-w * .3, .748 + hump), (w * .25, .746 + hump * .9), (w * .8, .742 + hump * .5), (w + .02, .732), (w + .02, .724), (-w - .02, .724)]
        bl.append([(-1.235 + a, y, b) for a, b in rpoly([(*q, .02) if 0 < j < 5 else q for j, q in enumerate(prof)], 3)])
    b_ = skin(bl, "Curtain"); b_.ang = 60; c.add(b_)
    if hero:
        for y in (-.44, -.24, -.04, .16):
            i = (y + .56) / .80 * 25; k0 = int(i); c.add(tube([np.array(p) * [1, 1, 1] + [0, y - bl[k0][0][1], .0015] for p in bl[k0][2:-2]], .0042, 5, "Cream"))
    c.add(bear(hero).scale(1.12, 1.12, 1.12).rot("z", 14).move(-1.225, .20, .772))
    c.add(pt.driver(-.430, DY / .95, .425, hero).scale(.95, .95, .95).move(0, 0, .018), node="driver")
    wk = dict(rim_r=.212, rim_kw=dict(style="wire", n=72, lip=.012, mat="Rim", barrel="Rim2"), tyre_kw=dict(letters=None))
    c.wheels(dict(R=R_, W=.185, **wk), dict(R=R_, W=.195, **wk))
    for t in "FR":
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
