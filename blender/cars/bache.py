"""Vossberg Bache '56: a four-wheel-drive boat. The road had been flooded, which is not the same as closed."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.04
FX, RX = 1.02, -1.02
R, W = .345, .165
PROP = (-1.80, 0, 1.140)
HX = -.62  # hinge of the roof frame
META = dict(id="bache", len=3.80, w=1.56, h=1.58, mid=.03, wb=WB,
            axles=[dict(x=FX, y=.640, r=R, w=W, kit="F", steer=True), dict(x=RX, y=.640, r=R, w=W, kit="R")],
            exhaust=[[-1.46, -.43, 1.10]], head=[[1.36, .50, 1.00]], tail=[[-1.80, .42, .80]], eye=[-.16, .28, 1.250], rhd=False, popup=False, hood=[.60, 1.42],
            spins=[dict(node="spin_prop", pivot=list(PROP), axis="x", kind="prop", k=1.0)])

# the line of the gunwale: level at the bow, up over a wheel, down to the step, up over the other wheel
GZ = [(1.90, .715), (1.62, .745), (1.42, .790), (1.24, .850), (1.02, .880), (.82, .860), (.66, .770), (.52, .630), (.38, .540), (.12, .515), (-.30, .515), (-.48, .555), (-.62, .660), (-.78, .800), (-.96, .880), (-1.16, .875), (-1.36, .815), (-1.60, .755), (-1.84, .705)]
WATER = .470  # where the water comes to


def oar(hero, L=1.34):
    """Along -x from the grip, blade at the far end."""
    n = 10 if hero else 5; X = np.linspace(0, 1, 15 if hero else 6); rings = []
    for t in X:
        k = float(smooth(.60, .74, t)) * (1 - .55 * float(smooth(.94, 1.0, t))); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        ry, rz = .0165 * (1 - k) + .0075 * k, .0165 * (1 - k) + .066 * k
        rings.append(np.c_[np.full(n, -L * t), ry * np.cos(a), rz * np.sin(a)])
    return join(skin(rings, "Wood"), tube([(.010, -.034, 0), (.010, .034, 0)], .015, n, "Wood"), cyl((-.30, 0, 0), .0195, .035, "x", n, "Brass"))


def shovel(hero, L=.90):
    n = 10 if hero else 5
    b = rpoly([(-L + .30, -.018, .01), (-L + .255, -.094, .035), (-L + .06, -.088, .06), (-L, 0, .03), (-L + .06, .088, .06), (-L + .255, .094, .035), (-L + .30, .018, .01)], 5)
    bl = prism(b, "y", -.004, .004, "Rim2"); bl.V[:, 1] += .9 * bl.V[:, 2] ** 2
    return join(tube([(0, 0, 0), (-L * .4, 0, 0), (-L + .26, 0, 0)], .0155, n, "Wood"), tube([(.004, 0, -.050), (.004, 0, .050)], .013, n, "Wood"),
                tube([(-L + .40, 0, 0), (-L + .24, 0, 0)], [.019, .013], n, "Rim2"), bl)


def propeller(hero):
    """Three blades, axis x, at the origin."""
    out = [lathe([(0, -.060), (.016, -.052), (.031, -.020), (.034, .035), (0, .035)], 20 if hero else 8, "x", "Brass")]
    for k in range(3):
        rows = []
        for t in np.linspace(0, 1, 9 if hero else 4):
            r = .026 + t * .144; ch = .030 + .066 * math.sin(math.pi * min(1, t * .88 + .10)) ** .8; tw = math.radians(62 - 34 * t); m = 8 if hero else 4
            a = np.linspace(0, 2 * np.pi, m, endpoint=False); u, v = ch * np.cos(a), .0045 * (1 - .5 * t) * np.sin(a)
            rows.append(np.c_[u * math.cos(tw) + v * math.sin(tw), u * math.sin(tw) - v * math.cos(tw), np.full(m, r)])
        out.append(skin(rows, "Brass").rot("x", 120 * k))
    return join(*out)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.60, .47, .29), "Paint2": (.60, .47, .29), "Rim": ((.60, .47, .29), 0, .4, .6, {}), "Rim2": ((.10, .095, .085), .4, .5, 0, {}), "Seat": (.115, .060, .030), "Curtain": (.36, .265, .150), "Wood": (.40, .17, .055), "Accent": (.50, .018, .014), "Cone": ((.0, .22, .08), 0, .12, 1, {"emit": .3}), "Cream": (.62, .53, .38)}
    n = 40 if hero else 12; nt = 8 if hero else 5
    nu = (16, 92, 14) if hero else (4, 34, 4); ns, nc = (4, 5) if hero else (1, 2)
    zt = [(1.90, .790), (1.70, .845), (1.40, .895), (1.05, .940), (.60, .965), (.0, .960), (-1.0, .960), (-1.30, .968), (-1.60, .945), (-1.84, .875)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    ug = [(1.90, .22), (1.62, .29), (1.36, .335), (1.02, .345), (.78, .355), (.62, .46), (.50, .60), (.34, .680), (.10, .690), (-.30, .690), (-.42, .665), (-.54, .56), (-.68, .455), (-.86, .425), (-1.02, .420), (-1.30, .42), (-1.60, .40), (-1.84, .30)]
    B = Loft(1.90, -1.84, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.90, .24), (1.4, .40), (.5, .46), (-1.0, .47), (-1.84, .36)], z=ln(.006), r=.45),
        dict(y=[(1.90, .37), (1.4, .560), (.8, .605), (-.2, .625), (-1.1, .625), (-1.84, .500)], z=ln(.040), r=.28),
        dict(y=[(1.90, .44), (1.55, .625), (1.22, .735), (.95, .760), (.55, .738), (.1, .730), (-.4, .732), (-.85, .762), (-1.15, .765), (-1.5, .690), (-1.84, .555)], z=GZ, r=.10),
        dict(y=ug, z=[(a, b - (.058 if abs(abs(a) - 1.02) < .42 else .048)) for a, b in GZ], r=.22),
        dict(y=[(a, b * .97) for a, b in ug], z=[(1.90, .625), (1.55, .500), (1.20, .405), (.70, .375), (-.70, .375), (-1.20, .400), (-1.55, .480), (-1.84, .580)], r=.30),
        dict(y=[(1.90, .14), (1.45, .22), (1.0, .285), (.4, .47), (-.3, .48), (-.9, .36), (-1.4, .31), (-1.84, .22)], z=[(1.90, .570), (1.55, .430), (1.20, .335), (.70, .295), (-.70, .295), (-1.20, .325), (-1.55, .405), (-1.84, .515)], r=.3),
        dict(y=0, z=[(1.90, .560), (1.55, .415), (1.20, .320), (.70, .282), (-.70, .282), (-1.20, .312), (-1.55, .392), (-1.84, .500)], r=.1)],
        front=dict(d=.66, p=2.10, prof=[(.40, .26), (.56, .12), (.66, .035), (.745, .0), (.82, .012), (.95, .05)], blend=.62),
        rear=dict(d=.30, p=3.0, prof=[(.40, .22), (.56, .085), (.68, .010), (.76, .0), (.95, .035)], blend=.40), nu=nu, ns=ns, nc=nc)
    zd = lambda x, y=0: B.z_at(x, y)
    # ---- one tub for people, with the wheel boxes left in at the back
    tub = [prism(rpoly([(.425, -.530, .07), (.425, .530, .07), (-.515, .555, .03), (-.515, -.555, .03)], 5), "z", .395, 2, "Paint"),
           prism(rpoly([(-.40, -.360, .02), (-.40, .360, .02), (-1.150, .360, .05), (-1.150, -.360, .05)], 4), "z", .455, 2, "Paint"),
           prism(rpoly([(-.40, -.555, .02), (-.40, .555, .02), (-1.150, .548, .08), (-1.150, -.548, .08)], 5), "z", .905, 2, "Paint"),
           prism(np.array([(.30, .42), (.80, .46), (.78, .80), (.30, .88)]), "y", -.27, .27, "Interior")]
    body = cut(B.solid(0, "Paint"), *tub)
    ck = rpoly([(.425, -.530, .07), (.425, .530, .07), (-.515, .555, .3), (-1.150, .548, .08), (-1.150, -.548, .08), (-.515, -.555, .3)], 6)
    if hero:
        # spare wheel well, engine lid with its louvres, seams of the bow and the skirts
        lid = rpoly([(-1.235, -.40, .04), (-1.235, .40, .04), (-1.730, .335, .06), (-1.730, -.335, .06)], 5); body = cut(body, ring_prism(lid, .007, "z", .80, 1.3, "Gap"))
        for x0 in (-1.60, -1.665):
            for k in range(9):
                y = -.24 + k * .06; body = cut(body, B.pocket(prism(rpoly([(x0, y - .022, .005), (x0 + .034, y - .022, .005), (x0 + .034, y + .022, .005), (x0, y + .022, .005)], 2), "z", .8, 1.2), .014, "Gap", "Gap"))
        for x in (.60, -1.19):  # the hull is pressed in three pieces
            s_ = seam([(x, .30), (x, 1.1)], .0045, "y", .30, 1.3, B, .008); body = cut(body, s_, s_.flipy())
    c.add(*split_multi(body, [(box(0, 0, WATER - .5, 6, 3, 1.0, "Cut"), "Paint2")]))
    c.add(tube(np.array([(x, y, zd(x + (.012 if x < -1.1 else -.012 if x > .4 else 0), y * 1.03) + .003) for x, y in offset(ck, .002)]), .0115, nt, "Trim", True))
    # ---- the gunwale: one rolled edge from the bow round to the stern
    P = B.P; q = []
    for i in range(len(P)):
        j = int(np.argmax(P[i, :, 1])) if P[i, :, 1].max() > .02 else None
        if j is not None:
            q.append(P[i, j])
    q = np.array(q); gz = Fn(GZ)
    for _ in range(3):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    q = np.vstack([[q[0][0] + .012, 0, q[0][2]], q, [q[-1][0] - .004, 0, q[-1][2]]]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, u[-1], 110 if hero else 34)
    rim_ = np.c_[np.interp(t, u, q[:, 0]), np.interp(t, u, q[:, 1]), np.interp(t, u, q[:, 2])]
    c.add2(tube(rim_ + np.array([0, .004, 0]), .0125, nt, "Paint"))
    # ---- spare wheel, flat on the bow, where the water can look at it
    w, _ = pt.wheel(R, W, .205, dict(style="slot", n=5, dish=.040, center=.010, lip=.014, bolts=5, spoke_w=1.0, mat="Rim", barrel="Rim", hub="Rim"), dict(tread="mud"), hero)
    SX = 1.300; tilt = math.degrees(math.atan2(zd(1.10) - zd(1.50), .40)); SZ = zd(SX) + W * .5 + .002
    c.add(w.rot("x", 90).rot("y", tilt).move(SX, 0, SZ))
    nx, nz = math.sin(math.radians(tilt)), math.cos(math.radians(tilt)); up = lambda h, a=0: (SX + nx * h + nz * a, 0, SZ + nz * h - nx * a)
    c.add(tube([up(-.02), up(.078)], .013, nt, "Metal"), bevel(box(0, 0, 0, .10, .022, .016, "Metal"), .005, 1).rot("z", 32).rot("y", tilt).move(*up(.080)), cyl((0, 0, 0), .034, .012, "z", 18 if hero else 8, "Metal").rot("y", tilt).move(*up(.064)))
    if hero:
        for s in (1, -1):  # leather straps over the tyre
            pr = [(s * .206, .058), (s * .230, .084), (s * .300, .0855), (s * .345, .060), (s * .356, .0), (s * .350, -.060), (s * .372, -.092)]
            c.add(skin([[np.array([SX + nx * h + nz * e + 0, y, SZ + nz * h - nx * e]) for e, h in ((-.014, h0), (.014, h0), (.014, h0 + .004), (-.014, h0 + .004))] for y, h0 in pr], "Seat"))
    # ---- lamps on their stalks, bow plate, hook and ring, the boar
    for s in (1, -1):
        hx, hy = 1.285, s * .500; z = zd(hx, abs(hy)); hz = z + .100
        c.add(lathe([(0, -.120), (.030, -.112), (.066, -.070), (.080, -.018), (.081, .008), (.074, .010), (.060, -.020), (0, -.045)], n, "x", "Paint").move(hx, hy, hz),
              lathe([(.070, .000), (.0835, .000), (.0855, .012), (.078, .020), (.070, .016)], n, "x", "Chrome").move(hx, hy, hz), cyl((hx - .006, hy, hz), .071, .006, "x", n, "Head"), sphere((hx + .002, hy, hz), .072, 20 if hero else 8, "Lens", .32, 1, 1),
              tube([(hx - .045, hy, z - .01), (hx - .045, hy, hz - .06)], .017, nt, "Paint"), cyl((hx - .045, hy, z + .003), .034, .010, "z", 18 if hero else 8, "Paint"))
        ay = s * .400; ax_ = B.x_at(.40, .765); c.add(cyl((ax_ - .010, ay, .770), .026, .040, "x", 18 if hero else 8, "Chrome"), sphere((ax_ + .008, ay, .770), .022, 14 if hero else 6, "Amber", .6, 1, 1))
    px = 1.735; pz = zd(px) + .078
    c.add(plate(0, 0, True, .46, .100, "Trim").rot("y", -10).move(px, 0, pz)); c.add2(tube([(px - .012, .16, zd(px - .012, .16) - .01), (px - .008, .16, pz)], .007, nt, "Metal"))
    bx = B.x_at(0, .610)
    c.add(tube(bsp([(bx - .03, .0, .612), (bx + .055, .0, .620), (bx + .078, .0, .585), (bx + .062, .0, .545), (bx + .022, .0, .552)], 14 if hero else 6), .0125, nt, "Metal"), cyl((bx + .004, 0, .612), .034, .014, "x", 16 if hero else 8, "Metal"))
    c.add2(tube([(1.63, .300, zd(1.63, .300) - .005), (1.63, .300, zd(1.63, .300) + .030)], .008, nt, "Metal"), tube([(1.585, .312, zd(1.63, .300) + .034), (1.675, .288, zd(1.63, .300) + .030)], .010, nt, "Metal"))
    # ---- windscreen: flat, framed, and folding
    a, b_ = np.array([.470, .945]), np.array([.365, 1.405]); wy = .520
    fr = lambda y, t: np.array([a[0] + (b_[0] - a[0]) * t, y, a[1] + (b_[1] - a[1]) * t]); zb = lambda y: max(0.0, (zd(.470, y) + .010 - a[1]) / (b_[1] - a[1]))
    ol = rpoly([(-wy, .055, .02), (-wy, 1, .06), (wy, 1, .06), (wy, .055, .02)], 5); c.add(tube([fr(y, t) for y, t in ol], .0135, nt, "Paint", True), tube([fr(0, .055), fr(0, 1)], .0100, nt, "Paint"))
    gl = lambda y0, y1: skin([[fr(y, .06) + e, fr(y, .985) + e, fr(y, .985) - e, fr(y, .06) - e] for y in (y0, y1) for e in (np.array([.002, 0, .0005]),)], "Glass"); c.add(gl(-wy + .008, -.008), gl(.008, wy - .008))
    c.add(skin([[fr(y, .055) + d for d in (np.array([.006, 0, 0]), np.array([-.006, 0, 0]))] + [np.array([.464, y, zd(.47, abs(y)) - .004]), np.array([.476, y, zd(.47, abs(y)) - .004])] for y in np.linspace(-wy, wy, 13 if hero else 5)], "Trim"))
    for s in (1, -1):
        c.add(tube([(.480, s * (wy + .012), zd(.48, wy) - .006), (.468, s * (wy + .012), .990)], .015, nt, "Metal"), cyl((.466, s * (wy + .022), .985), .017, .030, "y", 14 if hero else 6, "Metal"))
        m = fr(s * (wy + .006), .60); e = np.array([.395, s * .685, 1.300])  # round mirrors with red backs, to be seen by other boats
        c.add(tube([m, m + np.array([.02, s * .07, .02]), e + np.array([.012, 0, -.030]), e + np.array([.010, 0, 0])], .0065, nt, "Metal"), lathe([(0, .026), (.040, .021), (.060, .006), (.064, -.004), (.060, -.008), (0, -.007)], n, "x", "Accent").move(*e), cyl((e[0] - .0085, e[1], e[2]), .056, .003, "x", n, "Chrome"))
        ny = s * .610; nz_ = zd(.300, .610)  # side lights, red to port and green to starboard
        c.add(bevel(box(.300, ny, nz_ + .010, .070, .046, .014, "Paint"), .005, 1), sphere((.300, ny, nz_ + .016), .022, 14 if hero else 6, "RedLens" if s > 0 else "Cone", 1.1, 1, 1.35), cyl((.300, ny, nz_ + .049), .015, .010, "z", 12 if hero else 6, "Chrome"))
    if hero:
        for y0 in (-.27, .25):  # wipers hang from the top
            c.add(tube([fr(y0, .975) + np.array([.012, 0, 0]), fr(y0 + .02, .60) + np.array([.013, 0, 0])], .004, 6, "Trim"), tube([fr(y0 + .02 + d, .60 + .42 * k) + np.array([.012, 0, 0]) for d, k in ((-.0, -.42), (0, 0), (0, .42))], .0045, 6, "Trim"), cyl(tuple(fr(y0, .985) + np.array([.004, 0, .012])), .014, .036, "x", 12, "Metal"))
    # ---- tools: a spade on the port side, a boat hook to starboard, an oar on both
    def lash(x, z, y, m="Seat", h=.050):
        return bevel(box(x, y, z, .026, .052, h, m), .006, 1)
    ya = lambda x, z: B.y_at(x, z)
    OA, OB = np.array([-.390, .690, .853]), np.array([-1.630, .640, .990]); d_ = OA - OB  # it climbs over the rear wing and lies on it
    o1 = oar(hero, float(np.linalg.norm(d_))).rot("x", -14).rot("y", math.degrees(math.asin(-d_[2] / np.linalg.norm(d_)))).rot("z", math.degrees(math.atan2(d_[1], d_[0]))).move(*OA); c.add2(o1)
    for x in (-.55, -1.03):
        p = OA + (OB - OA) * (OA[0] - x) / (OA[0] - OB[0]); c.add2(lash(x, p[2] - .006, p[1] - .012, h=.054))
    sz, sy = .800, ya(.10, .800) + .022
    c.add(shovel(hero).rot("y", -1.0).move(.565, sy, sz - .010), lash(.42, sz - .007, sy - .010), lash(.00, sz + .000, sy - .010), bevel(box(-.225, sy - .008, sz + .006, .150, .040, .215, "Seat"), .010, 2))
    hk = join(tube([(.74, 0, 0), (.1, 0, 0), (-.20, 0, 0)], .0145, nt, "Wood"), tube(bsp([(.72, 0, 0), (.80, 0, .0), (.865, 0, .0)], 5), [.017, .015, .013, .010, .005], nt, "Brass"), tube(bsp([(.77, 0, 0), (.815, 0, -.030), (.785, 0, -.062), (.745, 0, -.050)], 9 if hero else 5), .0075, nt, "Brass"))
    c.add(hk.move(-.30, -sy, sz + .005), lash(.32, sz + .005, -sy + .010), lash(-.16, sz + .005, -sy + .010))
    if hero:  # a coil of rope by the boat hook
        for k in range(4):
            c.add(tube([(-.02 + (.088 - .002 * k) * math.cos(t), -sy + .012 - .013 * k + .003 * math.sin(3 * t + k), .700 + (.088 + .003 * (k % 2)) * math.sin(t) * .92) for t in np.linspace(0, 2 * np.pi, 30, endpoint=False)], .0085, 7, "Cream", True))
        c.add(tube([(-.02, -sy + .025, .790), (-.02, -sy - .045, .792), (-.02, -sy - .045, .772)], .008, 7, "Cream"))
    # ---- the stern: silencer up in the dry, propeller folded up behind it, tail lamps, plate, hook
    ex = [(-1.40, .30), (-1.40, -.30)]; ez = zd(-1.42) + .092
    c.add(lathe([(0, -.31), (.050, -.31), (.064, -.296), (.064, .296), (.050, .31), (0, .31)], n, "y", "Metal").scale(1, 1, .82).move(-1.40, 0, ez))
    c.add(tube(bsp([(-1.40, .28, ez), (-1.40, .37, ez), (-1.44, .40, ez - .05), (-1.46, .40, ez - .12)], 12 if hero else 5), .021, nt, "Metal"))
    pipe = bsp([(-1.40, -.29, ez), (-1.40, -.40, ez), (-1.40, -.43, ez + .02), (-1.44, -.43, ez + .055), (-1.52, -.43, ez + .060)], 14 if hero else 6); c.add(tube(pipe, .021, nt, "Metal"), cyl((-1.522, -.43, ez + .060), .0165, .006, "x", 12 if hero else 6, "Gap"))
    if hero:
        for y in (-.18, .18):
            c.add(ring_prism(circle(-1.40, ez, .066, 30) * np.array([1, 1]), .006, "y", y - .011, y + .011, "Metal").scale(1, 1, 1))
        for k in range(8):  # heat shield
            y = -.21 + k * .06; c.add(bevel(box(-1.40, y, ez + .0555, .100, .044, .004, "Paint"), .002, 1))
        c.add2(tube([(-1.40, .21, ez + .050), (-1.40, .21, zd(-1.40, .21) - .005)], .009, 6, "Metal"))
    hx = B.x_at(0, .69, False)
    pc = PROP
    c.add(bevel(prism(rpoly([(hx - .045, .640, .02), (hx + .02, .640), (hx + .02, .770), (hx - .010, .800, .02), (pc[0] + .070, pc[2] - .055, .03), (pc[0] + .070, pc[2] + .050, .04), (pc[0] + .008, pc[2] + .050, .02), (pc[0] + .008, pc[2] - .040, .02), (hx - .055, .770, .03)], 4), "y", -.032, .032, "Paint"), .010, 2),
          lathe([(0, -.06), (.040, -.055), (.046, -.02), (.046, .07), (.030, .10), (0, .10)], 20 if hero else 8, "x", "Paint").move(pc[0] + .048, 0, pc[2]), cyl((hx - .012, 0, .700), .026, .16, "y", 16 if hero else 8, "Metal"))
    ring = [(pc[0], .196 * math.cos(t), pc[2] + .196 * math.sin(t)) for t in np.linspace(math.radians(-62), math.radians(242), 40 if hero else 14)]
    c.add(tube(ring, .0085, nt, "Paint"))
    for t in (-62, 90, 242):
        k = math.radians(t); c.add(tube([(pc[0], .196 * math.cos(k), pc[2] + .196 * math.sin(k)), (pc[0] + .07, .10 * math.cos(k), pc[2] + .10 * math.sin(k)), (pc[0] + .085, .030 * math.cos(k), pc[2] + .030 * math.sin(k))], .0070, nt, "Paint"))
    c.add(propeller(hero).move(*pc), node="spin_prop", pivot=pc)
    for s in (1, -1):
        for z, m, r in ((.815, "Tail", .034), (.752, "Amber", .024)):
            xx = B.x_at(.465, z, False); c.add(cyl((xx - .006, s * .465, z), r + .007, .046, "x", 24 if hero else 10, "Trim"), sphere((xx - .028, s * .465, z), r, 16 if hero else 8, m, .45, 1, 1))
        xx = B.x_at(.235, .575, False); c.add(tube(bsp([(xx + .03, s * .235, .575), (xx - .05, s * .235, .580), (xx - .070, s * .235, .545), (xx - .055, s * .235, .512), (xx - .020, s * .235, .518)], 12 if hero else 5), .011, nt, "Metal"))
    xp = B.x_at(.26, .69, False); c.add(plate(0, 0, False, .270, .140, "Trim").rot("z", -5).move(xp - .034, .255, .655)); c.add(*[tube([(xp + .03, y, .672), (xp - .030, y, .672)], .007, 6, "Metal") for y in (.165, .345)]); c.add(sphere((B.x_at(-.22, .70, False) - .006, -.22, .70), .020, 14 if hero else 6, "Reverse", .5, 1, 1), cyl((B.x_at(-.22, .70, False) - .002, -.22, .70), .026, .016, "x", 16 if hero else 8, "Trim"))
    if hero:
        c.add(script(B, "VOSSBERG", .040, -.21, .775, mat="Trim", bold=.002))
        bz, bb = .690, B.x_at(0, .690)
        c.add(lathe([(.030, -.012), (.038, -.012), (.038, .008), (.030, .008)], 32, "x", "Chrome").move(bb, 0, bz), prism(rpoly([(-.020, bz - .012, .003), (-.006, bz - .015, .004), (.011, bz - .004, .006), (.019, bz + .021, .002), (.005, bz + .009, .006), (-.020, bz + .003, .004)], 4), "x", bb - .006, bb + .006, "Chrome"))
        for s in (1, -1):
            t = text("Bache", .070, .0022, "Trim", bold=.0022); t = t.rot("z", 180) if s > 0 else t; t = t.move(.26, 0, .655); t.V[:, 1] += s * (np.array([B.y_at(p[0], p[2]) for p in t.V]) + .001); c.add(t)
    # ---- running gear, which the boat keeps outside
    for x, front in ((FX, True), (RX, False)):
        yi = .33 if front else .40
        for s in (1, -1):
            c.add(tube([(x, s * yi, R + (.02 if front else .05)), (x, s * .575, R)], .030, nt, "Trim"), cyl((x, s * .548, R), .078, .050, "y", 20 if hero else 8, "Trim"))
            d = -1 if front else 1
            c.add(tube([(x, s * .545, R), (x + d * .20, s * (.50 if front else .47), R + .045), (x + d * .36, s * (.44 if front else .46), R + .075)], [.026, .024, .024], nt, "Trim"))
            c.add(tube([(x + d * .05, s * .520, R + .02), (x + d * .02, s * (.47 if front else .50), .80)], .020, nt, "Metal"))
    # ---- inside
    dash = bevel(prism(rpoly([(.330, .765, .02), (.322, .885, .02), (.350, .930, .03), (.450, .935), (.450, .765)], 4), "y", -.522, .522, "Paint"), .004, 1); c.add(dash)
    fxd = lambda z: .326 + (z - .885) * -.05
    for y, r in ((.28, .062), (.145, .034), (.045, .034)):
        k = 28 if hero else 8; c.add(join(lathe([(r * .86, 0), (r, 0), (r, .010), (r * .92, .013), (r * .86, .008)], k, "x", "Chrome"), cyl((.004, 0, 0), r * .90, .006, "x", k, "Gloss"), box(.009, r * .22, r * .16, .002, r * .85, .004, "White", 0).rot("x", 34)).rot("z", 180).move(fxd(.835) - .002, y, .835))
    if hero:
        for k in range(12):
            t = math.radians(-120 + k * 240 / 11); c.add(box(fxd(.835) - .012, .28 + .048 * math.sin(t), .835 + .048 * math.cos(t), .002, .003, .009, "White", 0))
        for y in (-.02, -.06, -.10):
            c.add(cyl((fxd(.81) - .012, y, .815), .007, .024, "x", 10, "Trim"))
        c.add(tube([(.300, -.42, .860), (.270, -.42, .860), (.270, -.20, .860), (.300, -.20, .860)], .009, 8, "Metal"), box(fxd(.80) - .004, -.31, .800, .004, .20, .040, "Brass", .001, 1), text("SCHWIMMT", .024, .001, "Trim", bold=.001).rot("z", -90).move(fxd(.80) - .0075, -.31, .800))
    c.add(pt.steering(.135, .28, .930, .195, 30, hero, "Trim"))
    for x, y, h, m in ((-.02, .02, .66, "Trim"), (.05, -.05, .60, "Accent"), (.02, .085, .58, "Brass")):  # gears, front axle, propeller
        c.add(tube([(x + .03, y, .40), (x + .01, y, .50), (x - .03, y, h)], .0075, nt, "Metal"), sphere((x - .032, y, h + .016), .021, 14 if hero else 6, m))
    c.add(box(-.02, 0, .402, .80, 1.02, .012, "Trim"))
    if hero:
        for y in np.linspace(-.44, .44, 12):
            c.add(box(-.04, y, .411, .76, .040, .012, "Wood", .004, 1))
    for s in (1, -1):
        c.add(pt.seat(-.235, s * .280, .400, "Seat", .84, hero=hero, head=False), tube([(-.42, s * .280 - .15, .43), (-.02, s * .280 - .15, .43)], .010, nt, "Metal"))
    c.add(bevel(box(-.80, 0, .640, .34, .690, .11, "Seat"), .030, 3), bevel(box(-1.050, 0, .800, .080, .690, .230, "Seat").rot("y", -9, (-1.05, 0, .75)), .026, 3), bevel(box(-1.055, 0, .965, .085, 1.02, .100, "Seat").rot("y", -9, (-1.05, 0, .75)), .028, 3))
    if hero:
        for y in np.linspace(-.30, .30, 7):
            c.add(tube([(-1.030, y, .735), (-1.052, y, .860), (-1.066, y, .985)], .007, 6, "Seat"))
        for y in np.linspace(-.28, .28, 7):
            c.add(tube([(-.655, y, .695), (-.80, y, .698), (-.95, y, .695)], .007, 6, "Seat"))
        c.add(tube([(-.445, -.46, .800), (-.455, -.46, .905), (-.455, .46, .905), (-.445, .46, .800)], .011, 8, "Metal"))  # grab rail for the back row
    # ---- the roof, folded: a roll of canvas on its sticks
    nr = 14 if hero else 7; A = np.linspace(0, 2 * np.pi, nr, endpoint=False)
    pth = bsp([(-.86, .630, 1.000), (-1.02, .630, 1.025), (-1.180, .600, 1.052), (-1.225, .40, 1.062), (-1.230, .15, 1.064), (-1.230, -.15, 1.064), (-1.225, -.40, 1.062), (-1.180, -.600, 1.052), (-1.02, -.630, 1.025), (-.86, -.630, 1.000)], 44 if hero else 14)
    tn = np.gradient(pth, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True); rows = []
    for i, (p, d) in enumerate(zip(pth, tn)):
        s_ = i / (len(pth) - 1); e = min(1.0, math.sin(math.pi * min(max(s_, .0), 1)) * 2.4 + .42); sd = np.cross(d, (0, 0, 1)); sd /= np.linalg.norm(sd)
        wob = 1 + (.050 * np.sin(3 * A + 5 * s_) + .030 * np.sin(5 * A - 17 * s_) if hero else 0 * A)
        rows.append(p + (np.cos(A) * .078 * e * wob)[:, None] * sd + np.c_[np.zeros((nr, 2)), np.sin(A) * .056 * e * wob])
    c.add(skin(rows, "Curtain"), node="roof_down")
    for y in (-.42, 0, .42) if hero else ():
        c.add(skin([[(-1.226 + (.083 + g) * math.cos(t), y + e, 1.063 + (.061 + g) * math.sin(t)) for e, g in ((-.013, 0), (.013, 0), (.013, .004), (-.013, .004))] for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)], "Seat", closed=True), node="roof_down")
    for s in (1, -1):
        c.add(tube([(HX, s * .605, .955), (-.88, s * .618, 1.008), (-1.02, s * .605, 1.040)], .008, nt, "Metal"), node="roof_down")
        c.add(cyl((HX, s * .600, .957), .022, .024, "y", 16 if hero else 6, "Metal"))
    # ---- and raised, for rain. The water underneath is considered normal.
    zr = [(.430, 1.408), (.30, 1.428), (.02, 1.490), (-.35, 1.522), (-.75, 1.524), (-1.06, 1.482), (-1.22, 1.38), (-1.305, 1.22)]; lr = lambda d: [(a, b - d) for a, b in zr]
    ST = [.430, .300, -.10, -.607, -1.02, -1.42]

    def cloth(P):  # canvas hangs a little between one stick and the next
        x = P[..., 0]; i = np.clip(np.searchsorted(-np.array(ST), -x) - 1, 0, len(ST) - 2); a = np.array(ST)[i]; b = np.array(ST)[i + 1]
        t = np.clip((a - x) / (a - b), 0, 1); g = 4 * t * (1 - t) * np.clip((a - b) / .45, 0, 1); hi = smooth(1.12, 1.36, P[..., 2])
        P[..., 2] -= .017 * g * hi; P[..., 1] *= 1 - .020 * g * hi
        return P
    G = Loft(.430, -1.305, [
        dict(y=0, z=zr, r=.5), dict(y=[(.43, .40), (-1.305, .42)], z=lr(.010), r=.45), dict(y=[(.43, .530), (-.4, .555), (-1.305, .540)], z=lr(.045), r=.30),
        dict(y=[(.43, .550), (-.4, .592), (-1.305, .575)], z=lr(.120), r=.25), dict(y=[(.43, .560), (-.4, .620), (-1.305, .600)], z=.985, r=.2),
        dict(y=[(.43, .560), (-.4, .620), (-1.305, .600)], z=.88, r=.1), dict(y=0, z=.88, r=.1)],
        front=dict(d=.05, p=6, prof=[(.8, 0), (1.5, .0)]), rear=dict(d=.16, p=4.2, prof=[(.88, .0), (1.0, .0), (1.25, .045), (1.45, .16), (1.53, .24)]), nu=(nu[0] // 2, 60 if hero else 13, nu[2] // 2), ns=ns, nc=nc, warp=cloth)
    sh = cut(G.solid(0, "Curtain"), G.solid(.0085, "Curtain"))
    sh = cut(sh, box(1.352, 0, .90, 2.0, 2, .965, "Curtain"), box(0, 0, .872, 4, 2, .22, "Curtain"))
    o1 = rpoly([(.60, .90), (.60, 1.330), (.36, 1.330, .02), (.02, 1.388, .10), (-.560, 1.408, .05), (-.575, .90)], 5); o2 = rpoly([(-.655, 1.010, .05), (-.640, 1.405, .06), (-.98, 1.376, .12), (-1.115, 1.180, .10), (-1.120, 1.010, .05)], 5)
    for o in (o1, o2):
        k = prism(o, "y", .40, 1.3, "Curtain"); sh = cut(sh, k, k.flipy())
    rw = rpoly([(-.24, 1.115, .06), (-.24, 1.305, .06), (.24, 1.305, .06), (.24, 1.115, .06)], 5); sh = cut(sh, prism(rw, "x", -2, -1.0, "Curtain")); c.add(sh, node="roof_up")
    c.add(G.sheet(.004, prism(offset(rw, .004), "x", -2, -1.0), mat="Glass"), G.sheet(-.0015, prism(offset(rw, .018), "x", -2, -1.0), minus=[prism(offset(rw, -.002), "x", -2.1, -.9)], mat="Seat"), node="roof_up")
    for o in (o1, o2):  # bound edges
        e = [(x, B2 + .002, z) for x, z in (o if o is o2 else o[(o[:, 0] < .45) & (o[:, 1] > .98)]) for B2 in (G.y_at(min(x, .40), z) - .004,)]; c.add2(tube(e, .0065, nt, "Seat", o is o2), node="roof_up")
    for x0, w0 in ((.32, .520), (-.10, .545), (-.607, .560), (-1.02, .548)):  # sticks
        c.add(tube([(x0, y, G.z_at(x0, y) - .020) for y in np.linspace(-w0 * .93, w0 * .93, 17 if hero else 6)], .0085, nt, "Metal"), node="roof_up")
    c.add2(tube([(HX, .596, .958), (-.612, .585, 1.20), (-.607, .530, 1.440)], .010, nt, "Metal"), tube([(HX, .598, .965), (-.84, .575, 1.17), (-1.02, .520, 1.400)], .0085, nt, "Metal"), node="roof_up")
    if hero:
        c.add(tube([(x, 0, G.z_at(x, 0) + .001) for x in np.linspace(.36, -1.16, 26)], .0035, 5, "Curtain"), node="roof_up")
        for x in (-.10, -.607):
            c.add(tube([(x, y, G.z_at(x, y) + .0005) for y in np.linspace(-.54, .54, 26)], .0035, 5, "Curtain"), node="roof_up")
    c.add(pt.driver(-.235, .280 / .94, .600, hero).scale(.94, .94, .94), node="driver")
    c.wheels(dict(R=R, W=W, rim_r=.205, rim_kw=dict(style="slot", n=5, dish=.040, center=.010, lip=.014, bolts=5, spoke_w=1.0, mat="Rim", barrel="Rim", hub="Rim"), tyre_kw=dict(tread="mud")))
    return sober(c)
