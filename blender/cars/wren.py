"""Corrigan Wren 1600 '65: an umbrella maker's open two-seater. No roof was drawn. An umbrella is supplied."""
from kit.car import *
from kit import parts as pt

WB = 2.28
FX, RX = 1.17, -1.11
DY = -.30  # driver sits on the right
META = dict(id="wren", len=3.86, w=1.56, h=1.17, mid=.02, wb=WB,
            axles=[dict(x=FX, y=.650, r=.298, w=.165, kit="F", steer=True), dict(x=RX, y=.650, r=.298, w=.165, kit="R")],
            exhaust=[[-1.95, .37, .23]], head=[[1.78, .535, .612]], tail=[[-1.83, .53, .56]], eye=[-.27, -.30, .985], rhd=True, popup=False)


def umbrella(hero, L=1.02):
    """Furled, lying along y with the crook at +y. Origin at the middle."""
    n, k = (28, 24) if hero else (10, 8)
    R = []
    for i, t in enumerate(np.linspace(0, 1, n)):
        r = .010 + .026 * math.sin(min(t * 1.25, 1) * math.pi / 2) * (1 - .55 * smooth(.86, 1, t))
        a = np.linspace(0, 2 * np.pi, k, endpoint=False); q = r * (1 + .16 * np.cos(8 * a)) if hero else r * np.ones(k); b = a + t * 2.6
        R.append(np.c_[q * np.cos(b), np.full(k, -L * .5 + .07 + t * L * .72), q * np.sin(b)])
    y1 = -L * .5 + .07 + L * .72
    crook = [(0, y1 - .05, 0), (0, y1 + .10, 0), (0, y1 + .17, .004), (0, y1 + .215, .030), (0, y1 + .215, .072), (0, y1 + .175, .092), (0, y1 + .140, .078)]
    return join(skin(R, "Curtain"), tube([(0, -L * .5, 0), (0, -L * .5 + .10, 0)], .005, 8, "Brass"), tube(bsp(crook, 26 if hero else 8), .0115, 10 if hero else 5, "Wood"),
                lathe([(.020, y1 - .012), (.027, y1 - .008), (.024, y1 + .012), (.014, y1 + .016)], k, "y", "Brass"),
                lathe([(.030, -.02), (.0405, -.018), (.0405, .012), (.030, .014)], k, "y", "Seat").move(0, y1 - .30, 0))


def wren_bird(s, hero):
    """The badge: a wren with its tail up. Outline in (a, b)."""
    o = rpoly([(-.030, .034, .003), (-.024, .038, .003), (-.014, .012, .006), (.004, .014, .010), (.012, .026, .008), (.022, .024, .006), (.036, .019, .001), (.024, .014, .004), (.020, -.004, .012), (.004, -.016, .012), (-.014, -.008, .010)], 4)
    return o * s


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.010, .075, .040), "Paint2": (.80, .74, .60), "Rim": (.80, .80, .82), "Rim2": (.55, .56, .58), "Seat": (.30, .11, .035), "Curtain": (.014, .016, .020), "Cone": (.42, .20, .075)}
    nu = (14, 84, 14) if hero else (5, 26, 5); ns, nc = (5, 6) if hero else (2, 2)
    # ---- body: wing crests either side of a low bonnet, a dip at the elbow, a small hip
    zt = [(1.92, .575), (1.76, .655), (1.45, .725), (1.0, .785), (.55, .825), (.1, .80), (-.6, .80), (-1.05, .80), (-1.5, .765), (-1.90, .69)]
    zc = [(1.92, .575), (1.74, .690), (1.42, .800), (1.12, .815), (.70, .775), (.25, .735), (-.30, .735), (-.72, .800), (-1.12, .838), (-1.50, .775), (-1.90, .675)]
    ln = lambda z, d: [(a, b - d) for a, b in z]
    B = Loft(1.92, -1.90, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.92, .30), (1.4, .36), (.6, .44), (-.6, .46), (-1.90, .36)], z=ln(zt, .008), r=.5),
        dict(y=[(1.92, .50), (1.4, .575), (.6, .610), (-.3, .605), (-1.1, .625), (-1.90, .49)], z=zc, r=.5),
        dict(y=[(1.92, .62), (1.4, .715), (.6, .700), (-.2, .690), (-1.1, .735), (-1.90, .60)], z=ln(zc, .085), r=.42),
        dict(y=[(1.92, .645), (1.35, .762), (.6, .748), (-.2, .738), (-1.1, .782), (-1.90, .630)], z=[(1.92, .47), (0, .50), (-1.90, .50)], r=.40),
        dict(y=[(1.92, .61), (1.3, .735), (.6, .725), (-.2, .718), (-1.1, .748), (-1.90, .590)], z=[(1.92, .32), (.9, .255), (-1.0, .255), (-1.90, .36)], r=.32),
        dict(y=[(1.92, .50), (1.3, .64), (-1.1, .65), (-1.90, .47)], z=[(1.92, .245), (.9, .168), (-1.0, .175), (-1.90, .290)], r=.2),
        dict(y=0, z=[(1.92, .245), (.9, .168), (-1.0, .175), (-1.90, .290)], r=.1)],
        front=dict(d=.34, p=2.55, prof=[(.15, .10), (.28, .045), (.42, .005), (.52, .0), (.62, .035), (.72, .11)], blend=.5),
        rear=dict(d=.30, p=2.7, prof=[(.2, .10), (.34, .035), (.50, .0), (.64, .012), (.74, .05)], blend=.45),
        flares=[dict(x=FX, z=.30, r=.330, a=.014, w=.17, box=.4, zmax=.70), dict(x=RX, z=.30, r=.330, a=.012, w=.17, box=.4, zmax=.72)], nu=nu, ns=ns, nc=nc)
    body = arches(B.solid(0, "Paint"), hero, [(FX, .298, .338), (RX, .298, .338)], inner=.46)
    # ---- cockpit: one opening for two people and whatever is falling on them
    ck = spline_poly([(.46, 0), (.46, .36), (.455, .62), (.16, .618), (-.12, .616), (-.40, .616), (-.70, .632), (-.715, .34), (-.715, 0), (-.715, -.34), (-.70, -.632), (-.40, -.616), (-.12, -.616), (.16, -.618), (.455, -.62), (.46, -.36)], 96 if hero else 32)
    body = cut(body, prism(ck, "z", .225, 1.6, "Interior"))
    if hero:
        door = rpoly([(.40, .285, .04), (.43, 1.2), (-.485, 1.2), (-.485, .46, .10), (-.36, .285, .06)], 6)
        body = cut(body, *groove(door, .0065, "y", .615, 1.3))
        bon = rpoly([(1.60, -.30, .10), (1.52, -.40, .06), (.64, -.500, .04), (.64, .500, .04), (1.52, .40, .06), (1.60, .30, .10)], 6)
        body = cut(body, inter(ring_prism(bon, .0065, "z", .55, 1.3, "Gap"), prism(np.array([(.5, .5), (2, .5), (2, 1.3), (.5, 1.3)]), "y", -1, 1, "Gap")))
        lid = rpoly([(-.95, -.43, .07), (-.95, .43, .07), (-1.70, .36, .09), (-1.70, -.36, .09)], 6)
        body = cut(body, ring_prism(lid, .0065, "z", .55, 1.3, "Gap"))
    # side vents, three gills behind each front wheel
    for k in range(3):
        x = .705 - k * .062; o = rpoly([(x, .42, .010), (x + .034, .585, .010), (x + .066, .585, .010), (x + .032, .42, .010)], 3)
        body = cut(body, B.pocket(side(o), .022, "Trim", "Gap"), B.pocket(side(o).flipy(), .022, "Trim", "Gap"))
    # ---- mouth: a soft oval with five bars and the bird on them
    ov = spline_poly([(-.30, .425), (-.27, .500), (0, .535), (.27, .500), (.30, .425), (.24, .355), (0, .340), (-.24, .355)], 56 if hero else 20)
    body = cut(body, B.pocket(prism(ov, "x", 1.4, 3), .075, "Trim", "Mesh"))
    xf = lambda y, z: B.x_at(y, z)
    body_rim = [(xf(y, z) + .002, y, z) for y, z in ov]
    LX, LY, LZ = B.x_at(.455, .612) + .026, .535, .612
    for s in (1, -1):
        body = cut(body, cyl((LX + .12, s * LY, LZ), .098, .34, "x", 40 if hero else 14, "Paint"))
    c.add(body, tube(body_rim, .0095, 8 if hero else 5, "Chrome", True))
    for z in np.linspace(.375, .492, 5 if hero else 3):
        w = np.interp(z, [.34, .375, .425, .47, .535], [.12, .245, .262, .245, .05]); ys = np.linspace(-w, w, 13 if hero else 4)
        c.add(tube([(xf(y, z) - .020, y, z) for y in ys], .0048, 6 if hero else 4, "Chrome"))
    if hero:
        x0 = xf(0, .432) - .008
        c.add(cyl((x0, 0, .433), .043, .010, "x", 32, "Chrome"), cyl((x0 + .003, 0, .433), .037, .010, "x", 32, "Paint"),
              prism(wren_bird(.86, hero) + np.array([-.002, .424]), "x", x0 + .006, x0 + .0115, "Brass"))
    # ---- lamps in the wing noses
    n = 40 if hero else 14
    lamp = [lathe([(0, -.16), (.070, -.15), (.100, -.05), (.1035, .012), (.094, .014), (.086, -.020), (0, -.035)], n, "x", "Paint"),
            lathe([(.088, .004), (.1045, .000), (.1075, .014), (.100, .026), (.090, .022)], n, "x", "Chrome"),
            lathe([(0, -.045), (.045, -.030), (.086, .004), (.084, .000), (.040, -.036), (0, -.050)], n, "x", "Chrome"),
            sphere((-.012, 0, 0), .022, 12 if hero else 6, "Head"), cyl((-.020, 0, 0), .070, .004, "x", n, "Head"), sphere((.006, 0, 0), .090, 22 if hero else 8, "Lens", .30, 1, 1)]
    for s in (1, -1):
        c.add(join(*lamp).rot("y", -4).move(LX, s * LY, LZ))
        am = (B.x_at(.50, .435), s * .50, .435)
        c.add(cyl((am[0] - .004, am[1], am[2]), .036, .03, "x", 24 if hero else 10, "Chrome"), sphere((am[0] + .010, am[1], am[2]), .029, 16 if hero else 8, "Amber", .55, 1, 1))
    # quarter bumpers with overriders, front and rear
    def quarter(xe, z, y0, y1, fr):
        pts = [(B.x_at(y, z, fr) + (.030 if fr else -.030), y, z) for y in np.linspace(y0, y1, 14 if hero else 5)]
        x1, _, _ = pts[-1]; pts += [(x1 - (.16 if fr else -.16), y1 + .075, z)]
        pr = rpoly([(-.012, -.026, .008), (.010, -.020, .010), (.016, 0, .012), (.010, .020, .010), (-.012, .026, .008)], 3)
        P = bsp(pts, 26 if hero else 8); R = []
        for i, p in enumerate(P):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); nn = np.cross(t, (0, 0, 1)) * (1 if (np.cross(t, (0, 0, 1))[0] > 0) == fr else -1)
            R.append([p + nn * a + np.array([0, 0, b]) for a, b in pr])
        return skin(R, "Chrome")
    for z, fr, y0, y1 in ((.335, True, .27, .60), (.405, False, .22, .58)):
        q = quarter(0, z, y0, y1, fr); q.ang = 45; c.add2(q)
        x = B.x_at(y0 + .03, z, fr); sg = 1 if fr else -1
        c.add2(bevel(prism(rpoly([(-.030, -.060, .014), (.030 , -.052, .02), (.040, 0, .02), (.028, .060, .02), (-.030, .070, .014)], 4) * np.array([sg, 1]) + np.array([x + sg * .030, z]), "y", y0 - .012, y0 + .022, "Chrome"), .007, 2))
    # ---- bonnet: one bright seam down the middle
    c.add(tube([(x, 0, B.z_at(x, 0) - .001) for x in np.linspace(.66, 1.70, 26 if hero else 7)], .0055, 6 if hero else 4, "Chrome"))
    # ---- windscreen
    U = np.linspace(-1, 1, 25 if hero else 7)
    base = np.array([(.575 - .165 * u * u, .600 * u, B.z_at(.575 - .165 * u * u, .600 * u) + .004) for u in U])
    top = np.array([(.395 - .150 * u * u, .545 * u, 1.085 - .012 * u * u) for u in U])
    g = np.array([0.0035, 0, .0015])
    c.add(skin([[b + g, t + g, t - g, b - g] for b, t in zip(base, top)], "Glass"))
    c.add(tube(top, .0095, 8 if hero else 5, "Chrome"), tube(base, .0085, 8 if hero else 5, "Chrome"))
    for i in (0, -1):
        c.add(tube([base[i] - np.array([.0, 0, .03]), base[i], (base[i] + top[i]) / 2, top[i]], [.013, .012, .0095, .0095], 8 if hero else 5, "Chrome"))
    if hero:
        for y0, y1 in ((-.33, .02), (.13, .46)):
            f = lambda y, k: (1 - k) * np.array([np.interp(y / .6, U, base[:, i]) for i in range(3)]) + k * np.array([np.interp(y / .6, U, top[:, i]) for i in range(3)])
            c.add(tube([f(y, .10 + .06 * t) + np.array([.012, 0, 0]) for t, y in zip(np.linspace(0, 1, 7), np.linspace(y0, y1, 7))], .0035, 6, "Trim"), cyl(tuple(f(y0, .02) + np.array([.02, 0, -.004])), .012, .03, "z", 12, "Chrome"))
        c.add(tube([(.560, 0, base[12][2]), top[12]], .003, 6, "Chrome"), bevel(box(.415, 0, 1.030, .022, .165, .044, "Chrome"), .010, 2))
    # ---- tub trim: rolled leather edge, dash, tunnel
    edge = offset(ck, .006); e = []
    for x, y in edge:
        e.append((x, y, B.z_at(x, y) + .001))
    e = np.array(e); zz = e[:, 2].copy()
    for _ in range(3):
        zz = (np.roll(zz, 1) + zz + np.roll(zz, -1)) / 3
    e[:, 2] = np.maximum(zz, e[:, 2]); c.add(tube(e, .0165, 10 if hero else 5, "Seat", True))
    dash = bevel(prism(rpoly([(.300, .555, .02), (.262, .700, .02), (.300, .772, .04), (.47, .785, .02), (.50, .60)], 4), "y", -.585, .585, "Seat"), .006, 1)
    c.add(dash)
    fx = lambda z: .300 - (z - .555) / .145 * .038
    c.add(bevel(prism(np.array([(fx(.572) - .006, .572), (fx(.694) - .006, .694), (fx(.694) + .012, .694), (fx(.572) + .012, .572)]), "y", -.560, .560, "Wood"), .003, 1))
    c.add(pt.steering(.150, DY, .700, .182, 20, hero, "Wood"))
    for y, r, z in ((-.385, .046, .634), (-.215, .046, .634), (-.075, .028, .650), (.005, .028, .650), (.085, .028, .650)) if hero else ((-.385, .046, .634), (-.215, .046, .634)):
        x = fx(z) - .009; k = 28 if hero else 8; a = 14.7
        d = join(lathe([(r * .86, .0), (r, .0), (r, .010), (r * .92, .013), (r * .86, .008)], k, "x", "Chrome"), cyl((.004, 0, 0), r * .90, .006, "x", k, "Gloss"), box(.009, r * .25, r * .18, .002, r * .85, .003, "White", 0).rot("x", 30))
        c.add(d.rot("z", 180).rot("y", a).move(x, y, z))
    if hero:
        for y in (.16, .20, .24):
            c.add(cyl((fx(.60) - .015, y, .600), .006, .02, "x", 8, "Chrome"))
        c.add(box(fx(.64) - .010, .40, .640, .006, .24, .075, "Seat", .002, 1), text("CORRIGAN", .022, .001, "Brass").rot("z", -90).move(fx(.64) - .0145, .40, .640))
    tun = bevel(prism(rpoly([(.42, .20), (.42, .46, .06), (.10, .40, .08), (-.62, .37, .02), (-.62, .20)], 5), "y", -.085, .085, "Seat"), .025, 2); c.add(tun)
    c.add(tube([(.13, 0, .40), (.115, 0, .47), (.10, 0, .515)], .006, 6, "Chrome"), sphere((.098, 0, .528), .021, 14 if hero else 6, "Wood"))
    c.add(tube([(-.02, -.055, .40), (-.13, -.055, .435), (-.20, -.055, .47)], .008, 6, "Chrome"))
    for s in (1, -1):
        seat = pt.seat(-.275, s * .30, .205, "Seat", .86, hero=hero, head=False); c.add(seat)
        if hero:  # pleats
            for q in np.linspace(-.115, .115, 6):
                c.add(tube([(-.275 - .175, s * .30 + q, .205 + .30), (-.275 - .235, s * .30 + q, .205 + .44), (-.275 - .285, s * .30 + q, .205 + .572)], .0085, 6, "Seat"), tube([(-.275 - .09, s * .30 + q, .205 + .182), (-.275 + .06, s * .30 + q, .205 + .194), (-.275 + .215, s * .30 + q, .205 + .204)], .0085, 6, "Seat"))
            c.add(bevel(prism(rpoly([(.26, .47, .03), (.26, .67, .03), (-.38, .67, .03), (-.38, .47, .03)], 3), "y", s * .604 - .008, s * .604 + .008, "Seat"), .006, 1),
                  bevel(box(-.03, s * .586, .60, .20, .022, .026, "Seat"), .009, 2), tube([(.13, s * .592, .545), (.13, s * .570, .545), (.09, s * .566, .545)], .006, 6, "Chrome"))
    # ---- hoop behind the driver, rolled apron behind the seats
    hy = DY
    hoop = [(-.62, hy - .195, .55), (-.625, hy - .190, .85), (-.635, hy - .165, 1.05), (-.640, hy - .06, 1.150), (-.640, hy + .06, 1.150), (-.635, hy + .165, 1.05), (-.625, hy + .190, .85), (-.62, hy + .195, .55)]
    c.add(tube(bsp(hoop, 34 if hero else 11), .0165, 12 if hero else 6, "Chrome"), tube([(-.638, hy, 1.128), (-.78, hy, .97), (-.90, hy, .80)], .012, 8 if hero else 5, "Chrome"))
    c.add(bevel(prism(rpoly([(-.56, .50, .03), (-.62, .80, .05), (-.70, .815, .02), (-.70, .50)], 4), "y", -.50, .50, "Seat"), .02, 2))
    # ---- boot rack, suitcase and the umbrella that comes with the car
    zr = lambda x, y: B.z_at(x, y)
    zk = zr(-1.02, 0) + .052
    rail = rpoly([(-1.02, -.37, .05), (-1.02, .37, .05), (-1.60, .33, .06), (-1.60, -.33, .06)], 6)
    c.add(tube([(x, y, zk + (x + 1.02) * .06) for x, y in rail], .008, 8 if hero else 5, "Chrome", True))
    for y in np.linspace(-.24, .24, 5 if hero else 3):
        c.add(tube([(-1.02, y, zk), (-1.60, y * .95, zk - .035)], .0055, 6 if hero else 4, "Chrome"))
    for x, y in ((-1.08, .34), (-1.08, -.34), (-1.54, .31), (-1.54, -.31)):
        c.add(tube([(x, y, zr(x, y) - .005), (x, y, zk - .012)], .007, 6, "Chrome"), cyl((x, y, zr(x, y) + .003), .016, .008, "z", 14 if hero else 6, "Chrome"))
    zs = zk + .085
    cs = join(bevel(box(-1.365, -.02, zs, .34, .52, .145, "Cone"), .022, 3), *([ring_prism(rpoly([(-1.536, zs - .074, .02), (-1.536, zs + .074, .02), (-1.194, zs + .074, .02), (-1.194, zs - .074, .02)], 4), .006, "y", y - .017, y + .017, "Seat") for y in (-.18, .14)] if hero else []))
    if hero:
        for y in (-.18, .14):
            c.add(bevel(box(-1.540, y, zs + .02, .010, .042, .030, "Brass"), .003, 1))
        c.add(tube(bsp([(-1.538, -.075, zs + .012), (-1.565, -.07, zs + .012), (-1.572, -.02, zs + .010), (-1.565, .03, zs + .012), (-1.538, .035, zs + .012)], 14), .008, 8, "Seat"), tube([(-1.5375, y, zs + .001) for y in np.linspace(-.27, .23, 5)], .0028, 5, "Brass"))
        for x, y in ((-1.52, .222), (-1.52, -.262), (-1.21, .222), (-1.21, -.262)):
            c.add(sphere((x, y, zs + .058), .019, 10, "Brass"), sphere((x, y, zs - .058), .019, 10, "Brass"))
    c.add(cs.rot("y", -3, (-1.36, 0, zs)))
    c.add(umbrella(hero).move(-1.105, -.02, zk + .046))
    if hero:
        for y in (-.26, .18):
            c.add(tube([(-1.105 + .046 * math.cos(a), y, zk + .036 + .052 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)], .005, 5, "Seat", True))
    # ---- tail
    for s in (1, -1):
        for z, m, r in ((.590, "Tail", .043), (.492, "Amber", .034)):
            y = .475; x = B.x_at(y, z, False)
            c.add(cyl((x - .004, s * y, z), r + .009, .036, "x", n, "Chrome").rot("z", s * 14, (x, s * y, z)), sphere((x - .020, s * y, z), r, 18 if hero else 8, m, .5, 1, 1))
    xp = B.x_at(0, .50, False)
    c.add(bevel(box(xp - .006, 0, .500, .014, .50, .122, "Trim"), .003, 1), box(xp - .015, 0, .500, .006, .485, .108, "Plate"), bevel(box(xp - .02, 0, .578, .035, .15, .018, "Chrome"), .005, 1))
    if hero:
        for t, q, y in (("Wren", .066, .24), ("1600", .046, -.25)):  # laid on the slope of the tail
            z = .672; x = B.x_at(y, z, False); tilt = math.degrees(math.atan2(B.x_at(y, z + .02, False) - B.x_at(y, z - .02, False), .04))
            yaw = math.degrees(math.atan2(B.x_at(y + .06, z, False) - B.x_at(y - .06, z, False), .12))
            c.add(text(t, q, .0025, "Chrome", bold=.0022).rot("z", -90 - yaw).rot("y", tilt).move(x - .008, y, z))
        for s in (1, -1):  # handles, flank badge
            c.add(bevel(box(-.385, s * (B.y_at(-.385, .655) + .014), .655, .105, .016, .018, "Chrome"), .006, 2), cyl((-.335, s * (B.y_at(-.335, .655) + .006), .655), .010, .02, "y", 12, "Chrome"))
        bz = (.53, .655); by = B.y_at(*bz)
        c.add(prism(wren_bird(1.25, hero) + np.array(bz), "y", by - .002, by + .004, "Brass"), prism(wren_bird(1.25, hero) + np.array(bz), "y", -by - .004, -by + .002, "Brass"))
    fz = B.z_at(-1.28, -.60)
    c.add(cyl((-1.28, -.600, fz + .006), .043, .026, "z", 28 if hero else 10, "Chrome").rot("x", 16, (-1.28, -.60, fz)), bevel(box(-1.28, -.606, fz + .024, .075, .014, .012, "Chrome"), .004, 1).rot("x", 16, (-1.28, -.60, fz)))
    # mirrors on the wings, sill mouldings, pipe
    for s in (1, -1):
        mx, my = .70, s * .600; mz = B.z_at(mx, abs(my))
        c.add(tube([(mx, my, mz - .01), (mx + .006, my, mz + .075)], .006, 8 if hero else 5, "Chrome"),
              lathe([(0, .030), (.026, .024), (.046, .004), (.050, -.012), (.046, -.016), (0, -.014)], 28 if hero else 10, "x", "Chrome").move(mx + .006, my, mz + .105))
    c.add2(tube([(x, B.y_at(x, .290) + .004, .290) for x in np.linspace(.78, -.72, 24 if hero else 5)], .0075, 6 if hero else 4, "Chrome"))
    c.add(pt.exhaust(-1.850, .40, .232, .024, .20, "Chrome", hero), pt.exhaust(-1.850, .335, .232, .024, .20, "Chrome", hero), tube([(-1.0, .37, .19), (-1.82, .37, .228)], .03, 8 if hero else 5, "Metal"))
    c.add(box(0, 0, .185, 2.9, .98, .05, "Liner"))
    c.add(pt.driver(-.250, DY / .96, .385, hero).scale(.96, .96, .96).move(0, 0, .015), node="driver")
    wk = dict(rim_r=.200, rim_kw=dict(style="wire", n=60, lip=.012, mat="Rim", barrel="Rim2"), tyre_kw=dict(letters=None))
    c.wheels(dict(R=.298, W=.165, **wk))
    for t in "FR":
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
