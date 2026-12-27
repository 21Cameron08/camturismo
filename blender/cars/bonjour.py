"""Tremblay-Ross Bonjour '73: a two-door off-roader. It goes up the pass at five, before the trucks, and wakes whoever is asleep on it."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.34
FX, RX = 1.13, -1.21
R, W = .385, .215
XF, XR = 1.87, -1.90
SPARE = (-2.045, -.170, 1.045)
META = dict(id="bonjour", len=4.20, w=1.80, h=2.18, mid=-.055, wb=WB,
            axles=[dict(x=FX, y=.735, r=R, w=W, kit="F", steer=True), dict(x=RX, y=.735, r=R, w=W, kit="R")],
            exhaust=[[-1.93, -.62, .470]], head=[[1.86, .600, .925]], tail=[[-1.92, .745, .960]], eye=[-.27, .37, 1.580, .105], rhd=False, popup=False, hood=[.92, 1.44], fine=True)


def arch(x, d=0.0):
    """Cut square, with the corners taken off: room for a chain."""
    return rpoly([(x + .520 + d, .10), (x + .505 + d, .600, .06), (x + .345 + d * .5, .875 + d, .10), (x - .345 - d * .5, .875 + d, .10), (x - .505 - d, .600, .06), (x - .520 - d, .10)], 7)


def mug(hero, m="Cream"):
    """Enamel, chipped, with a dark rim. Hangs from its handle; the origin is where the hook is."""
    n = 26 if hero else 8
    b = join(lathe([(0, -.040), (.036, -.040), (.040, -.036), (.041, .040), (.0375, .040), (.0365, -.034), (0, -.034)], n, "z", m), lathe([(.0365, .038), (.0428, .038), (.0428, .0435), (.0365, .0435)], n, "z", "Accent"))
    h = tube([(.040, 0, .024), (.062, 0, .026), (.070, 0, .006), (.064, 0, -.016), (.040, 0, -.022)], .0045, 6 if hero else 4, m)
    return join(b, h).rot("y", -74).move(-.019, 0, -.0665)


def pot(hero, m="Cream"):
    """The coffee pot: a cone with a lid, a spout and a handle that has been held by nine people."""
    n = 36 if hero else 10
    return join(lathe([(0, 0), (.082, 0), (.086, .006), (.060, .170), (.057, .172), (0, .172)], n, "z", m), lathe([(0, .200), (.012, .198), (.050, .176), (.062, .170), (.062, .166), (0, .166)], n, "z", "Accent"), sphere((0, 0, .207), .012, 10 if hero else 5, "Accent"),
                skin([[(.066 + .105 * t, r * math.cos(a), .050 + .115 * t ** 1.5 + r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 10 if hero else 5, endpoint=False)] for t, r in ((0, .026), (.35, .019), (.7, .013), (1, .010))], m),
                tube(bsp([(-.062, 0, .160), (-.115, 0, .165), (-.128, 0, .110), (-.112, 0, .055), (-.074, 0, .045)], 14 if hero else 6), .0075, 8 if hero else 4, "Accent"), lathe([(.0848, .012), (.0872, .012), (.0860, .024), (.0836, .024)], n, "z", "Accent"))


def speaker(hero):
    """A trumpet loudspeaker, mouth forward, origin at the middle of the mouth."""
    n = 44 if hero else 14
    prof = [(.030, -.235), (.034, -.190), (.044, -.130), (.066, -.070), (.100, -.020), (.128, 0), (.131, .004), (.126, .008), (.094, -.012), (.058, -.066), (.034, -.130), (.018, -.190), (0, -.195)]
    out = [lathe(prof, n, "x", "Cream"), lathe([(0, -.325), (.050, -.325), (.058, -.315), (.058, -.240), (.050, -.228), (0, -.228)], n, "x", "Trim"), lathe([(.010, -.10), (.030, -.085), (.030, -.078), (0, -.060)], n, "x", "Metal")]
    return join(*out)


def shovel(hero):
    """For snow. Handle along x, blade at the back."""
    n = 14 if hero else 4; P = []
    for x in np.linspace(0, 1, n):
        P.append([(-.62 - .36 * x, y, .012 + .040 * (abs(y) / .17) ** 2.4 + .055 * (1 - x) ** 6 + dz) for dz, ys in ((0, np.linspace(-.17, .17, 11 if hero else 5)), (.004, np.linspace(.17, -.17, 11 if hero else 5))) for y in ys])
    return join(skin(P, "Metal"), tube([(.56, 0, .030), (-.70, 0, .030)], .0145, 10 if hero else 5, "Wood"), tube([(.565, -.062, .030), (.565, .062, .030)], .0135, 8 if hero else 4, "Wood"),
                tube([(.44, 0, .030), (.50, .045, .030), (.560, .055, .030)], .0055, 6 if hero else 4, "Metal"), tube([(.44, 0, .030), (.50, -.045, .030), (.560, -.055, .030)], .0055, 6 if hero else 4, "Metal"), cyl((-.62, 0, .030), .020, .13, "x", 12 if hero else 5, "Metal"))


def dial(x, y, z, r, hero, face="Cream", a=35):
    """A clock on the board, facing the driver."""
    n = 32 if hero else 8
    p = [lathe([(r * .90, 0), (r * 1.06, 0), (r * 1.06, .012), (r * .98, .016), (r * .90, .010)], n, "x", "Chrome"), cyl((.003, 0, 0), r * .95, .006, "x", n, face)]
    if hero:
        for k in range(9):
            t = math.radians(-130 + k * 32.5); p.append(box(.0072, 0, r * .76, .0014, .003, r * .20, "Gap", 0).rot("x", math.degrees(t)))
        p += [box(.0085, 0, r * .30, .0014, .004, r * .86, "Accent", 0).rot("x", a), cyl((.008, 0, 0), r * .10, .004, "x", 10, "Gap")]
    return join(*p).rot("z", 180).move(x, y, z)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.030, .125, .175), 0, .34, 1, {}), "Paint2": ((.80, .78, .71), 0, .36, 1, {}), "Rim": ((.80, .78, .71), 0, .36, .6, {}), "Rim2": ((.55, .54, .50), 0, .4, 0, {}), "Seat": (.19, .085, .040), "Accent": (.45, .035, .025), "Wood": ((.42, .235, .095), 0, .42, .5, {}), "Cream": ((.84, .80, .68), 0, .28, .8, {}), "Curtain": ((.30, .030, .030), 0, .95, 0, {}), "Interior": (.060, .064, .066)}
    nu = (12, 76, 10) if hero else (4, 16, 3); ns, nc = (4, 6) if hero else (1, 2); n = 40 if hero else 12
    # ---- the box: a flat bonnet with a raised middle, wings level with it, a step pressed along the whole flank
    zt = [(XF, 1.162), (1.50, 1.180), (1.0, 1.196), (.64, 1.206), (.54, 1.222), (XR, 1.222)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    mid = [(a, b + (.022 if a > .6 else 0)) for a, b in zt]
    B = Loft(XF, XR, [
        dict(y=0, z=mid, r=.5),
        dict(y=[(XF, .430), (.6, .480), (XR, .480)], z=mid, r=.22),
        dict(y=[(XF, .475), (.6, .530), (XR, .530)], z=ln(.001), r=.22),
        dict(y=.795, z=ln(.006), r=.18),
        dict(y=.862, z=ln(.062), r=.40),
        dict(y=.886, z=1.012, r=.28),
        dict(y=.864, z=.986, r=.28),
        dict(y=.868, z=.680, r=.35),
        dict(y=.838, z=.545, r=.14),
        dict(y=0, z=.545, r=.1)],
        front=dict(d=.080, p=6.4, prof=[(.54, .060), (.66, .012), (.78, .0), (1.04, .0), (1.12, .008), (1.195, .036)], blend=.32),
        rear=dict(d=.055, p=6.8, prof=[(.54, .026), (.66, .002), (.80, .0), (1.23, .0)], blend=.12), nu=nu, ns=ns, nc=nc)
    # ---- the hard top, bolted on
    zr = [(.70, 1.892), (.40, 1.915), (-.50, 1.930), (-1.30, 1.926), (XR, 1.908)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.70, XR + .015, [
        dict(y=0, z=zr, r=.5),
        dict(y=.470, z=lr(.008), r=.45),
        dict(y=.678, z=lr(.030), r=.26),
        dict(y=.742, z=lr(.092), r=.34),
        dict(y=.838, z=1.228, r=.2),
        dict(y=.838, z=1.00, r=.1), dict(y=0, z=1.00, r=.1)],
        front=dict(d=.085, p=5.0, prof=[(1.0, -.030), (1.228, .010), (1.800, .175), (1.880, .205), (1.935, .275)]),
        rear=dict(d=.060, p=6.0, prof=[(1.0, .0), (1.228, .0), (1.840, .034), (1.935, .060)]), nu=(nu[0], 44 if hero else 8, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.718, 1.284, .055), (-.640, 1.798, .070), (.640, 1.798, .070), (.718, 1.284, .055)], 6)
    rw = rpoly([(-.655, 1.300, .055), (-.598, 1.795, .070), (.598, 1.795, .070), (.655, 1.300, .055)], 6)
    dw = rpoly([(.500, 1.270, .040), (.352, 1.795, .055), (-.292, 1.804, .050), (-.310, 1.270, .040)], 6)
    qw = rpoly([(-.505, 1.284, .055), (-.490, 1.802, .055), (-1.690, 1.792, .070), (-1.725, 1.284, .070)], 6)
    door = rpoly([(.588, .640, .050), (.588, 1.232), (.392, 1.842, .070), (-.352, 1.852, .055), (-.376, 1.232), (-.376, .640, .050)], 6)
    lo_, hi_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((0, 1.215), (1.205, 2.4)))
    extra = [inter(g, hi_) for g in groove(door, .0065, "y", .60, 1.4)] if hero else []
    glasshouse(c, G, [(ws, "x", .20, 1.9, False), (rw, "x", -3, -1.2, False), (dw, "y", .5, 1.4, True), (qw, "y", .5, 1.4, True)], mat="Paint2", extra=extra, frame=.017)
    if hero:
        for s in (1, -1):  # quarter light in the door, and the two halves of the sliding pane behind it
            c.add(tube([(.292, s * G.y_at(.292, z), z) for z in np.linspace(1.265, 1.792, 9)], .0080, 6, "Trim"))
            for x in (-1.075, -1.125):
                c.add(tube([(x, s * (G.y_at(x, z) - .001), z) for z in np.linspace(1.282, 1.798, 9)], .0070, 6, "Trim"))
    g_ = [(x, G.y_at(x, z), z) for x, z in [(a, b - .098) for a, b in zip(np.linspace(.40, -1.80, 40 if hero else 7), np.interp(np.linspace(.40, -1.80, 40 if hero else 7), [p[0] for p in zr[::-1]], [p[1] for p in zr[::-1]]))]]
    c.add2(skin([[(x, y - .004, z - .010), (x, y + .016, z - .008), (x, y + .019, z + .006), (x, y + .012, z + .004), (x, y + .008, z + .0), (x, y - .004, z + .008)] for x, y, z in g_], "Paint2"))  # rain gutter
    # ---- body, its wheel openings and the room inside
    body = B.solid(0, "Paint")
    for x in (FX, RX):
        a = prism(arch(x), "y", .500, 1.6, "Liner"); body = cut(body, a, a.flipy())
    room = bevel(box(-.640, 0, 1.10, 2.36, 1.580, .76, "Interior"), .03, 2 if hero else 1)
    for s in (1, -1):
        room = cut(room, bevel(box(RX, s * .75, .70, 1.16, .56, .44, "Interior"), .03, 2 if hero else 1))
    body = cut(body, room)
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(door, .0075, "y", .74, 1.4)])
        up = prism(np.array([(.5, 1.10), (3, 1.075), (3, 2), (.5, 2)]), "y", -2, 2, "Gap")
        body = cut(body, inter(ring_prism(rpoly([(3.0, -.640), (.700, -.690, .035), (.700, .690, .035), (3.0, .640)], 5), .0075, "z", .95, 1.5, "Gap"), up))
        for s in (1, -1):  # the tail gate, hinged at the bottom: down, it is a table
            body = cut(body, box(XR, s * .655, .97, .070, .009, .62, "Gap"))
        body = cut(body, box(XR, 0, .690, .070, 1.31, .009, "Gap"))
        for k in range(13):  # cowl
            y = -.480 + k * .080; body = cut(body, B.pocket(prism(rpoly([(.622, y - .028, .005), (.652, y - .028, .005), (.652, y + .028, .005), (.622, y + .028, .005)], 2), "z", 1.05, 1.4), .012, "Gap", "Gap"))
        fl = circle(-.560, 1.105, .058, 40); body = cut(body, B.pocket(side(fl, .5, 1.3), .010, "Trim", "Paint")); c.add(cyl((-.560, B.y_at(-.560, 1.105) - .004, 1.105), .040, .020, "y", 28, "Chrome"), box(-.560, B.y_at(-.560, 1.105) + .008, 1.105, .052, .008, .010, "Chrome", .003, 1))
    # ---- the face: one white panel, a lamp at each end and the name between
    xg = lambda y, z: B.x_at(y, z)
    mo = rpoly([(-.752, .782, .055), (-.752, 1.068, .055), (.752, 1.068, .055), (.752, .782, .055)], 7)
    body = cut(body, panel_x(B, mo, .018, "Paint", "Paint2"))
    gr = rpoly([(-.440, .812, .030), (-.440, 1.038, .030), (.440, 1.038, .030), (.440, .812, .030)], 6)
    body = cut(body, panel_x(B, gr, .058, "Trim", "Mesh"))
    P = lambda z, y0, y1, k, d: [(xg(y, z) - d, y, z) for y in np.linspace(y0, y1, k)]
    for z in (.838, .866, .984, 1.012) if hero else (.852, .998):
        c.add(tube(P(z, -.437, .437, 11 if hero else 3, .030), .0062, 6 if hero else 4, "Paint2"))
    c.add(bevel(prism(np.array([(xg(y, .925) - .006, y) for y in np.linspace(-.438, .438, 9 if hero else 3)] + [(xg(y, .925) - .040, y) for y in np.linspace(.438, -.438, 5 if hero else 3)]), "z", .888, .962, "Paint2"), .005, 2 if hero else 1))
    if hero:
        t = script(B, "TREMBLAY-ROSS", .056, 0, .925, True, "Accent", .0028, .004, 4); t.V[:, 0] -= .0045; c.add(t)
    LZ = .925
    for s in (1, -1):
        body = cut(body, cyl((XF - .010, s * .600, LZ), .100, .20, "x", n, "Trim"))
        c.add(round_lamp(.088, hero, "Chrome", bulge=.34, rim=.014, deep=.07).move(xg(.600, LZ) - .010, s * .600, LZ))
        am = (1.735, s * .722); az = B.z_at(*am)  # indicators in little pods on top of the wings
        c.add(bevel(box(am[0] - .010, am[1], az + .010, .070, .034, .026, "Trim"), .006, 1), lathe([(0, -.040), (.018, -.036), (.028, -.012), (.030, .012), (.026, .016), (0, .016)], 24 if hero else 8, "x", "Chrome").move(am[0], am[1], az + .042), sphere((am[0] + .014, am[1], az + .042), .026, 16 if hero else 6, "Amber", .55, 1, 1))
        # bonnet catches: a rubber strap and a hook
        y = s * .668; zz = B.z_at(1.42, y); c.add(bevel(box(1.42, y, zz + .010, .030, .095, .012, "Rubber"), .004, 1), bevel(box(1.42, y - s * .048, zz + .016, .044, .020, .022, "Metal"), .004, 1), bevel(box(1.42, y + s * .052, zz + .008, .040, .016, .018, "Metal"), .004, 1))
        # the screen folds: two hinges at its foot
        yy = s * .560; c.add(bevel(box(.700, yy, 1.232, .085, .085, .022, "Paint"), .005, 1), cyl((.690, yy, 1.250), .013, .100, "y", 14 if hero else 6, "Paint"), bevel(box(.665, yy, 1.272, .012, .080, .050, "Paint").rot("y", -15, (.665, yy, 1.25)), .003, 1))
    # ---- bumpers: an ash beam with felt on it, for cars that will not wake
    c.add(bevel(box(1.985, 0, .628, .090, 1.640, .140, "Wood"), .012, 3 if hero else 1))
    c.add(bevel(box(2.034, 0, .628, .014, 1.300, .098, "Curtain"), .006, 2 if hero else 1))
    for s in (1, -1):
        c.add(bevel(box(1.983, s * .800, .628, .100, .070, .150, "Metal"), .008, 2 if hero else 1), bevel(box(1.885, s * .420, .600, .160, .075, .110, "Trim"), .006, 1))
        c.add(tube([(2.02, s * .705, .545), (2.075, s * .705, .545), (2.090, s * .705, .515), (2.080, s * .705, .480), (2.035, s * .705, .480)], .0115, 8 if hero else 4, "Metal"))
        c.add(bevel(box(XR - .045, s * .640, .610, .085, .380, .125, "Wood"), .010, 2 if hero else 1), bevel(box(XR - .046, s * .815, .610, .094, .045, .134, "Metal"), .006, 1))
        if hero:
            for y in np.linspace(.03, .63, 11):
                c.add(sphere((2.041, s * y, .668), .0055, 8, "Brass", .5, 1, 1), sphere((2.041, s * y, .588), .0055, 8, "Brass", .5, 1, 1))
            for y in (.420, .755):
                c.add(cyl((2.032, s * y, .628) if y > .7 else (2.040, s * y, .628), .011, .010, "x", 6, "Metal"))
    c.add(plate(1.985, .470, True, .30, .130), box(1.978, .10, .545, .008, .020, .05, "Metal", 0), box(1.978, -.10, .545, .008, .020, .05, "Metal", 0))
    # ---- flanks
    lip = lambda x: [(px, max(B.y_at(px, max(pz, .575)), .84) + .001, pz) for px, pz in arch(x, .004)[1:-1] if pz > .540]
    for x in (FX, RX):
        c.add2(tube(lip(x), .0150, 8 if hero else 4, "Trim"))
    for z in (.800, 1.105):  # doors on outside hinges
        for s in (1, -1):
            y = B.y_at(.592, z); c.add(bevel(box(.592, s * (y + .006), z, .088, .014, .044, "Trim"), .004, 1), cyl((.590, s * (y + .016), z), .0105, .058, "z", 14 if hero else 6, "Trim"))
    if hero:
        c.add2(handle(B, -.275, 1.108, .125, .024, "Chrome")); c.add(cyl((-.275, B.y_at(-.275, 1.055) + .001, 1.055), .010, .006, "y", 14, "Chrome"), cyl((-.275, -B.y_at(-.275, 1.055) - .001, 1.055), .010, .006, "y", 14, "Chrome"))
        for s in (1, -1):
            t = text("BONJOUR", .074, .005, "Paint2", bold=.0014, res=5); t = t.rot("z", 180) if s > 0 else t; t = t.move(1.130, 0, .934); t.V[:, 1] += s * (np.array([B.y_at(p[0], p[2]) for p in t.V]) + .001); c.add(t)
            c.add(cyl((-1.80, s * (B.y_at(-1.80, .82) + .001), .82), .022, .008, "y", 18, "Tail"), cyl((1.72, s * (B.y_at(1.72, .82) + .001), .82), .022, .008, "y", 18, "Amber"))
    for s in (1, -1):  # a tube to stand on
        c.add(tube(bsp([(.62, s * .70, .520), (.56, s * .84, .455), (.40, s * .875, .440), (-.45, s * .875, .440), (-.62, s * .84, .455), (-.68, s * .70, .520)], 30 if hero else 9), .0215, 10 if hero else 5, "Trim"))
    c.add(body)
    # ---- the back: gate, lamps, and the fifth wheel on an arm
    for s in (1, -1):
        for z, m, r in ((.960, "Tail", .050), (.840, "Amber", .040), (.745, "Reverse", .032)):
            y = s * .752; x = B.x_at(abs(y), z, False)
            c.add(lathe([(0, -.012), (r + .010, -.012), (r + .010, .010), (r + .004, .018), (r - .002, .012), (0, .010)], n, "x", "Chrome").rot("z", 180).move(x, y, z), sphere((x - .012, y, z), r, 18 if hero else 7, m, .42, 1, 1))
        for z in (1.262, 1.862):
            pass
    c.add(cyl((XR - .020, -.690, 1.00), .016, .46, "z", 14 if hero else 6, "Trim"))
    for z in (.900, 1.120):
        c.add(tube([(XR - .022, -.690, z), (XR - .035, -.50, z), (XR - .042, SPARE[1], (z + SPARE[2]) / 2)], .017, 8 if hero else 5, "Trim"))
    c.add(bevel(box(XR - .012, .420, 1.05, .024, .070, .055, "Trim"), .005, 1), tube([(XR - .040, SPARE[1], SPARE[2]), (XR - .035, .20, 1.05), (XR - .030, .43, 1.05)], .014, 8 if hero else 5, "Trim"))
    sp = pt.wheel(R, W, .203, dict(style="slot", n=8, dish=.032, center=-.022, lip=.014, bolts=5, spoke_w=.72, mat="Rim", barrel="Rim", cap="Rim2"), dict(tread="mud"), hero)[0]
    c.add(sp.rot("z", 90).move(*SPARE), cyl((SPARE[0] - .085, SPARE[1], SPARE[2]), .034, .030, "x", 6, "Metal"))
    yp = .400; zp = .800; xp = B.x_at(yp, zp, False)
    c.add(plate(xp - .010, zp, False, .30, .150).move(0, yp, 0), bevel(box(xp - .022, yp, zp + .098, .036, .120, .020, "Chrome"), .005, 1))
    if hero:
        c.add(script(B, "TREMBLAY-ROSS", .042, .375, 1.150, bold=.0024, mat="Paint2", depth=.003, res=4), bevel(box(XR - .014, .02, 1.188, .024, .20, .022, "Chrome"), .005, 1))
        c.add(cyl((G.x_at(0, 1.268, False) - .012, .36, 1.268), .014, .024, "x", 16, "Chrome"), box(G.x_at(0, 1.268, False) - .026, .36, 1.268, .008, .080, .014, "Chrome", .003, 1))
        for y in (-.42, .42):
            c.add(bevel(box(G.x_at(y, 1.860, False) - .008, y, 1.860, .026, .070, .040, "Trim"), .005, 1))
    # ---- what is carried on top: a loudspeaker, five ash slats and a shovel
    zc = lambda x, y=0: G.z_at(x, y)
    SX, SY, SZ = .372, .345, 2.050
    c.add(speaker(hero).rot("y", 2).move(SX, SY, SZ), tube([(SX - .280, SY, SZ - .050), (SX - .280, SY, zc(SX - .280, SY) - .004)], .012, 8 if hero else 4, "Trim"), tube([(SX - .130, SY, SZ - .040), (SX - .130, SY, zc(SX - .130, SY) - .004)], .010, 8 if hero else 4, "Trim"), bevel(box(SX - .205, SY, zc(SX - .205, SY) + .003, .240, .075, .010, "Trim"), .003, 1))
    for x in (-.30, -.95, -1.60):
        zz = zc(x) + .038
        c.add(bevel(box(x, 0, zz, .034, 1.440, .020, "Trim"), .005, 1))
        for s in (1, -1):
            yg = G.y_at(x, np.interp(x, [p[0] for p in zr[::-1]], [p[1] for p in zr[::-1]]) - .098) + .010
            c.add(tube([(x, s * .712, zz), (x, s * (yg + .010), zz - .030), (x, s * yg, zc(x) - .092)], .0085, 8 if hero else 4, "Trim"))
    for y in np.linspace(-.560, .560, 5):
        c.add(bevel(box(-.950, y, zc(-.95) + .058, 1.560, .092, .020, "Wood"), .005, 2 if hero else 1))
    c.add(shovel(hero).rot("z", -3).move(-.84, -.290, zc(-.95) + .070))
    if hero:
        for x in (-.50, -1.25):
            c.add(tube([(x, -.345, zc(-.95) + .068), (x, -.330, zc(-.95) + .112), (x, -.270, zc(-.95) + .116), (x, -.225, zc(-.95) + .068)], .0065, 6, "Seat"))
        for x in (-.30, -.95, -1.60):
            c.add(*[cyl((x, y, zc(-.95) + .069), .007, .004, "z", 10, "Brass") for y in np.linspace(-.560, .560, 5)])
    # ---- fittings: mirrors, a lamp one can turn by hand to look into a parked car, wipers, aerial
    for s in (1, -1):
        m = join(lathe([(0, .030), (.034, .024), (.062, .006), (.066, -.010), (.060, -.014), (0, -.012)], 28 if hero else 9, "x", "Chrome").move(.432, .985, 1.402), tube([(.470, .842, 1.262), (.452, .935, 1.290), (.440, .985, 1.342)], .0080, 8 if hero else 4, "Chrome"))
        c.add(m if s > 0 else m.flipy())
    lx, ly, lz = .640, .868, 1.480
    c.add(lathe([(0, -.075), (.030, -.070), (.058, -.040), (.066, .0), (.066, .012), (.060, .016), (.058, .004), (0, .004)], 32 if hero else 10, "x", "Chrome").rot("z", 10).move(lx, ly, lz), cyl((.007, 0, 0), .058, .006, "x", 28 if hero else 9, "Head").rot("z", 10).move(lx, ly, lz), sphere((.008, 0, 0), .058, 16 if hero else 6, "Lens", .30, 1, 1).rot("z", 10).move(lx, ly, lz),
          tube([(lx - .035, ly, lz - .060), (lx - .070, ly - .045, lz - .075), (.500, .800, lz - .070)], .0095, 8 if hero else 4, "Chrome"))
    if hero:
        c.add(*wipers(G, 1.302, ((-.60, -.06), (.06, .60)), .012, .022))
        for y0 in (-.06, .60):
            c.add(tube([(.668, y0, 1.246), (G.x_at(y0, 1.312) + .015, y0 - .01, 1.312), (G.x_at(y0 - .20, 1.316) + .013, y0 - .20, 1.316)], .0056, 6, "Trim"))
        zz = B.z_at(.80, -.800); c.add(lathe([(0, 0), (.016, 0), (.010, .02), (0, .026)], 14, "z", "Trim").move(.80, -.790, zz - .002), tube([(.80, -.790, zz), (.77, -.792, zz + .50), (.70, -.794, zz + .98)], .0026, 5, "Chrome"))
    # ---- underneath: a ladder, two live axles, leaf springs, a shaft to each end
    for s in (1, -1):
        c.add(bevel(box(-.02, s * .385, .500, 3.66, .070, .100, "Trim"), .008, 1))
        for x in (FX, RX):
            c.add(tube([(x + .46, s * .470, .500), (x + .22, s * .470, .440), (x, s * .470, .425), (x - .22, s * .470, .440), (x - .48, s * .470, .505)], .019, 6 if hero else 4, "Trim"), tube([(x + .03, s * .52, .400), (x - .05, s * .50, .640)], .020, 8 if hero else 4, "Accent"))
        c.add(bevel(box(RX - .560, s * .735, .420, .012, .240, .230, "Rubber"), .004, 1))
    for x in (FX, RX):
        c.add(cyl((x, 0, R), .040, 1.24, "y", 18 if hero else 7, "Metal"), sphere((x, .10, R), .118, 20 if hero else 8, "Metal", .95, 1, .95))
    c.add(tube([(FX, .10, R + .01), (.08, .05, .480)], .030, 10 if hero else 5, "Metal"), tube([(RX, .10, R + .01), (-.25, .05, .480)], .030, 10 if hero else 5, "Metal"), bevel(box(-.08, .03, .480, .36, .30, .17, "Metal"), .02, 1), box(1.10, 0, .500, .60, .50, .18, "Trim", 0), box(-.10, 0, .535, 3.2, .70, .03, "Liner", 0))
    c.add(bevel(box(-1.52, .10, .500, .46, .60, .16, "Trim"), .03, 2))
    c.add(tube(bsp([(.75, -.30, .46), (-.30, -.30, .44), (-.62, -.46, .44), (-.78, -.44, .60), (-1.40, -.44, .62), (-1.66, -.56, .50), (-1.86, -.62, .470)], 34 if hero else 10), .026, 12 if hero else 5, "Metal"), cyl((-.12, -.30, .44), .072, .40, "x", 22 if hero else 8, "Metal"), pt.exhaust(-1.900, -.62, .470, .030, .11, "Metal", hero))
    # ---- inside: a painted board with one big clock, two seats, two benches, and breakfast
    c.add(pt.seat(-.245, .365, .800, "Seat", .96, hero=hero, head=False), pt.seat(-.245, -.365, .800, "Seat", .96, hero=hero, head=False))
    dash = bevel(prism(rpoly([(.330, .985, .03), (.330, 1.232, .025), (.395, 1.252, .02), (.64, 1.236), (.64, .985)], 4), "y", -.752, .752, "Paint"), .006, 1); c.add(dash)
    c.add(bevel(prism(rpoly([(.316, 1.030, .02), (.316, 1.214, .02), (.345, 1.214), (.345, 1.030)], 3), "y", .190, .545, "Trim"), .006, 1), dial(.314, .368, 1.126, .076, hero), dial(.314, .505, 1.150, .026, hero, a=-60), dial(.314, .505, 1.082, .026, hero, a=80), dial(.314, .230, 1.150, .026, hero, a=10), dial(.314, .230, 1.082, .026, hero, a=-20))
    c.add(pt.steering(.120, .365, 1.222, .200, 28, hero, "Trim"))
    c.add(tube([(.300, -.700, 1.150), (.270, -.700, 1.165), (.270, -.440, 1.165), (.300, -.440, 1.150)], .010, 8 if hero else 4, "Trim"))
    c.add(tube([(.20, .02, .76), (.14, .02, .98), (.08, .02, 1.06)], .0085, 6, "Metal"), sphere((.078, .02, 1.068), .024, 12 if hero else 5, "Trim"), tube([(.02, -.055, .76), (-.01, -.055, .94)], .0075, 6, "Metal"), sphere((-.012, -.055, .950), .018, 10 if hero else 5, "Accent"), bevel(box(-.05, 0, .775, 1.05, .30, .12, "Interior"), .04, 2))
    c.add(pot(hero).scale(.86, .86, .86).rot("z", -115).move(.462, -.265, 1.246), tube([(.462 + .080 * math.cos(a), -.265 + .080 * math.sin(a), 1.270) for a in np.linspace(0, 2 * np.pi, 24 if hero else 8, endpoint=False)], .0042, 6 if hero else 3, "Brass", True))
    for a in (30, 150, 270):
        q = math.radians(a); c.add(tube([(.462 + .080 * math.cos(q), -.265 + .080 * math.sin(q), 1.270), (.462 + .080 * math.cos(q), -.265 + .080 * math.sin(q), 1.238)], .0042, 5 if hero else 3, "Brass"))
    for s in (1, -1):  # benches along the sides, over the wheels
        c.add(bevel(box(RX - .03, s * .610, .965, 1.02, .30, .080, "Seat"), .025, 2 if hero else 1))
    # nine mugs on a brass rail, on the side away from the road; the slate says when
    ry, rz = -.640, 1.765
    c.add(tube([(-.560, ry, rz), (-1.660, ry, rz)], .0055, 8 if hero else 4, "Brass"), *[tube([(x, ry, rz), (x, ry - .060, rz + .025)], .0045, 5 if hero else 3, "Brass") for x in (-.58, -1.11, -1.64)])
    for k in range(9):
        c.add(mug(hero).rot("z", 90 + (k * 37 % 25 - 12)).move(-.650 - k * .115, ry, rz))
    if hero:
        c.add(bevel(box(-1.10, .672, 1.700, .30, .010, .15, "Wood").rot("x", 8, (-1.10, .672, 1.70)), .003, 1), box(-1.10, .665, 1.700, .270, .006, .122, "Gap", 0).rot("x", 8, (-1.10, .672, 1.70)))
    c.add(inter(box(.62, 0, 1.244, .16, 1.60, .010, "Interior", 0), G.solid(.012, "Interior")))
    c.add(pt.driver(-.160, .365, 1.000, hero), node="driver")
    k = dict(R=R, W=W, rim_r=.203, tyre_kw=dict(tread="mud"), rim_kw=dict(style="slot", n=8, dish=.032, center=-.022, lip=.014, bolts=5, spoke_w=.72, mat="Rim", barrel="Rim2", cap="Chrome"))
    c.wheels(k)
    for t in "FR":
        q = [(.058, W * .5 - .075), (.060, W * .5 - .025), (.052, W * .5 - .012), (.040, W * .5 - .010), (.040, W * .5 + .010), (.034, W * .5 + .016), (.0, W * .5 + .017)] if t == "F" else [(.060, W * .5 - .075), (.060, W * .5 - .030), (.050, W * .5 - .018), (.0, W * .5 - .012)]
        c.add(lathe(q, n, "y", "Chrome"), node="wheel_" + t)
    return sober(c)
