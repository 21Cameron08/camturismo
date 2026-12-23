"""Holloway Homestead 440 '66: a clapboard house with a front porch, a brick chimney and the Baptist V8. The road was coming through the parlour either way."""
from kit.car import *
from kit import parts as pt

FX, RX = 1.95, -1.35
WB = FX - RX
FL, WL, EV, RG = .68, .80, 2.05, 2.66     # floor, wall half-width, eaves, ridge
XF, XB, XP = .72, -2.15, 1.50             # front wall, back wall, porch front
SL = .64                                  # roof slope
DY = .47
VANE, ROCK = (-1.72, 0, 2.70), (1.10, -.50, FL + .412)
META = dict(id="homestead", len=5.10, w=2.36, h=2.96, mid=.02, wb=WB,
            axles=[dict(x=FX, y=.860, r=.365, w=.235, kit="F", steer=True), dict(x=RX, y=1.000, r=.440, w=.360, kit="R")],
            exhaust=[[-.80, .930, .290], [-.80, -.930, .290]], chimney=[-.54, -.930, 3.02], glow=[1, .62, .24],
            head=[[2.46, .43, .93]], tail=[[-2.27, .56, 1.10]], eye=[.43, DY, 1.515], rhd=False, popup=False, hood=[1.62, 1.66],
            spins=[dict(node="spin_vane", pivot=VANE, axis="z", kind="vane"), dict(node="spin_rocker", pivot=ROCK, axis="y", kind="rock")])


def saw(y0, z0, z1, n, lap):
    """Lapped boards, bottom to top."""
    h = (z1 - z0) / n; o = []
    for k in range(n):
        o += [(y0 + lap, z0 + k * h), (y0, z0 + (k + 1) * h - .0004)]
    return o


def window(hero, w=.42, h=.62, shutters=True, box_=True, rng=None, curtain="lace", sash=True):
    """Sash window in a wall that faces +y at y=0. Origin: middle of the sill."""
    P = []; t = .042
    fr = lambda x, z, sx, sz, m="White", y=.012, d=.040: box(x, y, z, sx, d, sz, m, 0)
    P += [fr(-(w + t) / 2, h / 2, t, h + .02), fr((w + t) / 2, h / 2, t, h + .02), fr(0, h + .028, w + 2 * t + .03, .056), fr(0, -.018, w + 2 * t + .05, .036, "White", .022, .072)]
    P += [fr(0, h * .5, w, .026, "White", -.010, .024), fr(0, h * .5, .016, h, "White", -.012, .018)] if sash else []
    P += [fr(-w / 2 + .010, h / 2, .020, h, "White", -.012, .020), fr(w / 2 - .010, h / 2, .020, h, "White", -.012, .020), fr(0, .010, w, .020, "White", -.012, .020), fr(0, h - .010, w, .020, "White", -.012, .020)]
    if hero:
        P = [bevel(p, .003, 1) for p in P]
    P.append(box(0, -.016, h / 2, w, .005, h, "Glass", 0))
    n = 25 if hero else 5
    if curtain:  # two drawn halves and a short valance, all with a slight wave
        for s in (1, -1):
            x0, x1 = s * w * .5, s * w * .16; o = [(x0 + (x1 - x0) * u + s * .0, -.050 + .010 * math.sin(u * 17)) for u in np.linspace(0, 1, n)]
            R = [[(x + (s * w * .13 * math.sin((z / h) * math.pi) ** 2 * u), y, z) for (x, y), u in zip(o, np.linspace(0, 1, n))] + [(x + (s * w * .13 * math.sin((z / h) * math.pi) ** 2 * u), y - .004, z) for (x, y), u in zip(o[::-1], np.linspace(1, 0, n))] for z in np.linspace(.01, h, 7 if hero else 3)]
            P.append(skin(R, "Cream"))
        va = [[(x, -.040 + .006 * math.sin(x * 70), h * .78 - .022 * abs(math.sin(x * 34))), (x, -.040 + .006 * math.sin(x * 70), h), (x, -.044 + .006 * math.sin(x * 70), h), (x, -.044 + .006 * math.sin(x * 70), h * .78 - .022 * abs(math.sin(x * 34)))] for x in np.linspace(-w / 2, w / 2, n * 2 - 1 if hero else 5)]
        P.append(skin(va, "Cream"))
    if shutters:
        sw = .150
        for s in (1, -1):
            cx = s * (w / 2 + t + sw / 2 + .012); f = [box(cx, .016, h / 2, sw, .022, h + .03, "Paint2", 0)]
            if hero:
                f = [bevel(box(cx + e * (sw / 2 - .012), .022, h / 2, .024, .026, h + .03, "Paint2", 0), .003, 1) for e in (1, -1)] + [bevel(box(cx, .022, z, sw - .04, .026, .034, "Paint2", 0), .003, 1) for z in (.004, h * .5, h - .004)] + [box(cx, .010, h / 2, sw - .02, .006, h, "Paint2", 0)]
                for z in [*np.linspace(.040, h * .5 - .034, 9), *np.linspace(h * .5 + .034, h - .040, 9)]:
                    f.append(box(cx, .020, z, sw - .046, .020, .006, "Paint2", 0).rot("x", 34, (cx, .020, z)))
            P += f
    if box_:
        P.append(bevel(box(0, .092, -.092, w + .08, .130, .105, "Paint2"), .006, 1)); r = rng or np.random.default_rng(3)
        for i in range(26 if hero else 6):
            x = r.uniform(-w / 2, w / 2); y = .092 + r.uniform(-.05, .055); q = .024 + .014 * r.random() if hero else .05
            P.append(sphere((x, y, -.030 + r.uniform(0, .035)), q, 7 if hero else 5, "Carbon", 1.2, 1.1, .75))
        for i in range(17 if hero else 5):
            x = (i / (16 if hero else 4) - .5) * w + r.uniform(-.012, .012); y = .092 + r.uniform(-.045, .06); P.append(sphere((x, y, .022 + r.uniform(0, .045)), .021 if hero else .034, 7 if hero else 5, "Accent", 1, 1, .8))
    return join(*P)


def shingles(hero, x0, x1, L_, rows, rng, th=.013):
    """Courses on a flat plane: x along the eaves, y from the ridge down, z out of the roof."""
    if not hero:
        return join(*[box((x0 + x1) / 2, L_ * (i + .5) / 4, th * .5, x1 - x0, L_ / 4 * 1.05, th, "Curtain", 0).rot("x", 1.6, (0, L_ * i / 4, 0)) for i in range(4)])
    P = []; e = L_ / rows
    for i in range(rows):
        x = x0 - (.09 if i % 2 else 0); y = L_ - (i + .5) * e
        while x < x1:
            w = .165 + rng.uniform(-.025, .025); a, b = max(x + .003, x0), min(x + w - .003, x1)
            if b - a > .02:
                d = rng.uniform(-.004, .004); P.append(box((a + b) / 2, y + e * .10 + d, th * .5 + rng.uniform(0, .003), b - a, e * 1.22, th, "Curtain", 0).rot("x", 4.0, (0, y - e * .5, 0)))
            x += w
    return join(*P)


def hellbender(k):
    """The company's consultant, in side view, heading +x. Outline in (x, z)."""
    o = spline_poly([(.300, .020), (.285, .052), (.235, .066), (.180, .060), (.130, .062), (.02, .070), (-.10, .062), (-.17, .060), (-.25, .078), (-.33, .062), (-.375, .020), (-.33, -.006), (-.25, .004), (-.17, .010), (-.12, .002), (-.115, -.040), (-.150, -.052), (-.105, -.062), (-.075, -.030), (-.06, .0), (.06, -.002), (.115, -.004), (.120, -.044), (.095, -.058), (.150, -.060), (.160, -.020), (.170, .002), (.235, -.004), (.285, -.002)], 110 if k else 40)
    return o


def build(hero=True):
    c = Car(META, hero); rng = np.random.default_rng(440)
    c.look = {"Paint": (.82, .82, .78), "Paint2": (.020, .085, .042), "Curtain": (.060, .063, .070), "Cone": (.36, .095, .055), "Cream": (.62, .57, .46), "Carbon": ((.045, .14, .030), 0, .7, 0, {}), "Accent": (.72, .035, .045), "Wood": (.30, .16, .075), "Helmet": ((.42, .62, .64), 0, .5, 0, {}), "Seat": (.38, .10, .10), "Glow": ((1, .62, .24), 0, .3, 0, {"emit": 3}), "Rim": (.72, .73, .75)}
    zr = lambda y: RG - SL * abs(y)
    # ================================================================ the house
    nb = 12 if hero else 6; lap = .022
    L_ = saw(WL, FL - .02, EV, nb, lap); out = [*L_, (WL, zr(WL) - .055), (0, RG - .055), (-WL, zr(WL) - .055), *[(-y, z) for y, z in L_[::-1]]]
    shell = prism(np.array(out), "x", XB, XF, "Paint")
    inn = [(WL - .055, FL), (WL - .055, EV - .02), (0, RG - .16), (-WL + .055, EV - .02), (-WL + .055, FL)]
    shell = cut(shell, prism(np.array(inn), "x", XB + .055, XF - .055, "Cream"))
    clip = prism(np.array([(WL - .002, FL - .02), (WL - .002, zr(WL) - .060), (0, RG - .060), (-WL + .002, zr(WL) - .060), (-WL + .002, FL - .02)]), "x", XB - .1, XF + .1, "Paint")
    ng = 17 if hero else 9; top = FL - .02 + (EV - FL + .02) / nb * ng
    ends = []
    for sg, x in ((1, XF), (-1, XB)):
        o = [(x + sg * dy, z) for dy, z in saw(0, FL - .02, top, ng, lap)]; o = [(x - sg * .012, FL - .02), *o, (x - sg * .012, top)]
        ends.append(inter(prism(np.array(o), "y", -WL - .1, WL + .1, "Paint"), clip))
    W, H, Z0 = .42, .62, 1.17
    left, right, fwin, rwin = (.16, -.68, -1.56), (.16, -1.36), (.47, -.47), (.50, -.50)
    holes = [box(x, WL, Z0 + H / 2, W, .4, H, "White", 0) for x in left] + [box(x, -WL, Z0 + H / 2, W, .4, H, "White", 0) for x in right]
    fh = [box(XF, y, Z0 - .01 + .33, .4, .46, .66, "White", 0) for y in fwin] + [box(XF, 0, FL + .62, .4, .40, 1.24, "White", 0)]
    rh = [box(XB, y, 1.30 + .20, .4, .34, .40, "White", 0) for y in rwin] + [box(XB, 0, FL + .62, .4, .42, 1.24, "White", 0)]
    c.add(cut(shell, *holes, *fh, *rh), cut(ends[0], *fh), cut(ends[1], *rh))
    for x in left:
        c.add(window(hero, W, H, rng=rng).move(x, WL + lap * .5, Z0))
    for x in right:
        c.add(window(hero, W, H, rng=rng).rot("z", 180).move(x, -WL - lap * .5, Z0))
    for y in fwin:  # the driver's window has no curtain and the sash is up. There was a meeting about it
        c.add(window(hero, .46, .66, False, False, curtain=None if y > 0 else "lace", sash=y < 0).rot("z", -90).move(XF + lap * .5, y, Z0 - .01))
    for y in rwin:
        c.add(window(hero, .34, .40, False, False).rot("z", 90).move(XB - lap * .5, y, 1.30))
    # corner boards, frieze, floor edge
    for s in (1, -1):
        for x, sg in ((XF, 1), (XB, -1)):
            c.add(bevel(prism(np.array([(x + sg * .024, s * (WL + .024)), (x - sg * .062, s * (WL + .024)), (x - sg * .062, s * (WL - .01)), (x - sg * .002, s * (WL - .01)), (x - sg * .002, s * (WL - .062)), (x + sg * .024, s * (WL - .062))]), "z", FL - .03, zr(WL) - .06, "White"), .003, 1))
        c.add(box((XF + XB) / 2, s * (WL + .012), EV + .030, XF - XB, .030, .075, "White", 0), bevel(box((XP + XB) / 2, s * (WL + .010), FL - .045, XP - XB, .050, .090, "White"), .005, 1))
    c.add(box((XF + XB) / 2, 0, FL - .02, XF - XB - .02, 2 * WL - .02, .045, "Wood", 0), bevel(box(XB - .010, 0, FL - .045, .040, 2 * WL + .06, .090, "White"), .005, 1))
    # ---- roof, all in one piece from the porch to the kitchen
    x0, x1 = XB - .16, XP + .14; ye = 1.045; ang = math.degrees(math.atan(SL)); LR = ye * math.hypot(1, SL)
    ro = np.array([(ye, zr(ye)), (0, RG), (-ye, zr(ye)), (-ye, zr(ye) - .062), (0, RG - .070), (ye, zr(ye) - .062)])
    c.add(prism(ro, "x", x0, x1, "White"))
    sh = shingles(hero, x0 - .012, x1 + .012, LR + .018, 10, rng); s1 = sh.rot("x", -ang).move(0, 0, RG + .002)
    c.add(s1, shingles(hero, x0 - .012, x1 + .012, LR + .018, 10, rng).rot("x", -ang).move(0, 0, RG + .002).flipy())
    cap = [(-.085, RG - .036), (0, RG + .024), (.085, RG - .036), (.085, RG - .050), (0, RG + .008), (-.085, RG - .050)]
    for x in np.arange(x0 - .012, x1, .19) if hero else [x0]:
        c.add(prism(np.array(cap) + np.array([0, .004 * ((round(x * 100)) % 2)]), "x", x, min(x + (.196 if hero else 9), x1 + .012), "Curtain"))
    # ---- gable over the porch, with a vent, scalloped boards and the family name along the beam
    gz = 1.965; gb = [(-.98, gz + .075), (.98, gz + .075), (0, RG - .068)]
    pg = prism(np.array([(XP - .05, gz + .07), *[(XP - .02 + dy, z) for dy, z in saw(0, gz + .07, RG, 7 if hero else 4, lap)], (XP - .05, RG)]), "y", -1.1, 1.1, "Paint")
    pg = inter(pg, prism(np.array(gb), "x", XP - .2, XP + .2, "Paint")); vent = circle(0, 2.255, .098, 40 if hero else 12)
    c.add(cut(pg, prism(vent, "x", XP - .3, XP + .3, "White")), prism(vent, "x", XP - .055, XP - .045, "Gap"), lathe([(.094, -.010), (.120, -.010), (.120, .012), (.112, .020), (.094, .016)], 40 if hero else 12, "x", "White").move(XP, 0, 2.255))
    for z in np.linspace(2.180, 2.330, 6) if hero else ():
        w = math.sqrt(max(.096 ** 2 - (z - 2.255) ** 2, 0)); c.add(box(XP - .018, 0, z, .030, 2 * w, .005, "White", 0).rot("y", 34, (XP - .018, 0, z)))
    c.add(bevel(box(XP - .030, 0, gz + .020, .085, 1.90, .125, "White"), .005, 1), *[bevel(box((XP + XF) / 2, s * .905, gz + .020, XP - XF - .04, .070, .125, "White"), .005, 1) for s in (1, -1)])
    if hero:
        c.add(text("HOLLOWAY", .098, .004, "Paint2", bold=.003).rot("z", 90).move(XP + .016, 0, gz + .022))
        for s in (1, -1):  # gingerbread along the rakes
            for t in np.linspace(.055, .95, 15):
                y = s * t * .98; c.add(cyl((x1 - .006, y, zr(y) - .082), .030, .014, "x", 14, "White"))
    c.add(box((XP + XF) / 2, 0, gz + .070, XP - XF, 1.86, .012, "Helmet", 0))  # porch ceiling: haint blue, against spirits
    # ================================================================ the porch
    nx = XP - XF; pf = [bevel(box(XF + nx / 2, y, FL - .012, nx + .04, .094, .026, "Wood"), .003, 1) for y in np.linspace(-.80, .80, 17)] if hero else [box(XF + nx / 2, 0, FL - .012, nx + .04, 1.70, .026, "Wood", 0)]
    c.add(*pf, bevel(box(XP + .010, 0, FL - .062, .034, 1.72, .080, "White"), .004, 1))
    k = 24 if hero else 8
    for s in (1, -1):
        for x in (XP - .060, XF + .055):
            c.add(lathe([(0, FL), (.036, FL), (.036, FL + .10), (.026, FL + .115), (.032, FL + .16), (.024, FL + .32), (.028, FL + .75), (.022, FL + 1.02), (.032, FL + 1.06), (.024, FL + 1.09), (.036, FL + 1.12), (.036, gz - .03), (0, gz - .03)], k, "z", "White").move(x, s * .800, 0))
        if hero:  # brackets under the beam
            for dx, dy, a in ((0, -s, 0), (-1, 0, 1)):
                br = rpoly([(0, 0), (.15, 0), (.145, -.022, .01), (.045, -.050, .04), (.022, -.150, .01), (0, -.155)], 4)
                q = prism(br, "y", -.009, .009, "White"); q = q.rot("z", 180) if a else q.rot("z", -90 * s)
                c.add(q.move(XP - .060 + (-.03 if a else 0), s * .800 + (0 if a else -s * .03), gz - .040))
        # rails: side, and either side of the way in
        for p, q in (((XP - .06, s * .80), (XF + .06, s * .80)), ((XP - .06, s * .80), (XP - .06, s * .27))):
            p, q = np.array(p), np.array(q); d = q - p; l = np.linalg.norm(d); m = (p + q) / 2; al = math.degrees(math.atan2(d[1], d[0]))
            for z, h_ in ((FL + .36, .030), (FL + .075, .024)):
                c.add(bevel(box(0, 0, 0, l, .042, h_, "White"), .004, 1).rot("z", al).move(m[0], m[1], z))
            for t in np.linspace(0, 1, 9 if hero else 4)[1:-1]:
                r_ = p + d * t; c.add(box(r_[0], r_[1], FL + .215, .016, .016, .26, "White", 0))
        c.add(bevel(box(XP - .06, s * .27, FL + .20, .042, .042, .42, "White"), .004, 1), sphere((XP - .06, s * .27, FL + .435), .028, 14 if hero else 6, "White"))
        # lanterns either side of the door
        c.add(lathe([(0, -.075), (.024, -.075), (.030, -.060), (.030, -.056), (0, -.056)], 16 if hero else 6, "z", "Brass").move(XF + .075, s * .222, 1.60), cyl((XF + .075, s * .222, 1.595), .024, .095, "z", 14 if hero else 6, "Glow"), lathe([(.036, .048), (.014, .082), (.006, .100), (0, .100), (0, .048)], 16 if hero else 6, "z", "Brass").move(XF + .075, s * .222, 1.60), tube([(XF + .01, s * .222, 1.66), (XF + .05, s * .222, 1.72), (XF + .075, s * .222, 1.695)], .006, 6, "Brass"))
    # screen door, mat, number
    c.add(*[bevel(box(XF + .020, y, z, .030, sy, sz, "White"), .004, 1) for y, z, sy, sz in ((-.215, FL + .62, .036, 1.28), (.215, FL + .62, .036, 1.28), (0, FL + 1.262, .50, .050))])
    c.add(*[bevel(box(XF + .012, y, z, .026, sy, sz, "Paint2"), .004, 1) for y, z, sy, sz in ((-.175, FL + .62, .046, 1.23), (.175, FL + .62, .046, 1.23), (0, FL + 1.21, .38, .050), (0, FL + .035, .38, .070), (0, FL + .52, .38, .040))])
    c.add(box(XF + .006, 0, FL + .84, .003, .34, .66, "Mesh", 0), box(XF + .006, 0, FL + .28, .012, .34, .46, "Paint2", 0), sphere((XF + .036, -.165, FL + .56), .014, 10, "Brass"))
    if hero:
        c.add(text("440", .150, .005, "Brass", bold=.004).rot("z", -90).move(XB - .026, 0, 2.235))
        c.add(bevel(box(XF + .235, 0, FL + .008, .25, .46, .014, "Seat"), .005, 1), text("WELCOME", .072, .0012, "Cream", bold=.002).rot("x", -90).rot("z", 90).move(XF + .235, 0, FL + .0160))
    # rocking chair, on its own node: it rocks
    R = []; w2 = .150
    for s in (1, -1):
        R.append(tube([(.40 * math.sin(a), s * w2, .40 - .40 * math.cos(a) + .012 + .30 * a * a * 0) for a in np.linspace(-.78, .62, 15 if hero else 6)], .011, 8 if hero else 4, "Wood"))
        R += [tube([(.120, s * w2, .035), (.118, s * w2, .20), (.110, s * w2, .335)], .0105, 8 if hero else 4, "Wood"), tube([(-.120, s * w2, .035), (-.128, s * w2, .20), (-.190, s * w2 * .95, .62), (-.205, s * w2 * .95, .70)], .0105, 8 if hero else 4, "Wood"), sphere((-.207, s * w2 * .95, .708), .015, 8 if hero else 5, "Wood"), tube([(.135, s * w2 * 1.06, .338), (.0, s * w2 * 1.08, .345), (-.150, s * w2, .345)], .0125, 8 if hero else 4, "Wood")]
    R += [bevel(box(-.005, 0, .195, .29, .30, .020, "Wood"), .006, 1), bevel(box(-.005, 0, .218, .25, .26, .034, "Seat"), .014, 3 if hero else 1), bevel(box(-.202, 0, .655, .020, .29, .075, "Wood"), .006, 2)]
    for y in np.linspace(-.105, .105, 6 if hero else 3):
        R.append(tube([(-.130, y, .205), (-.150, y, .42), (-.198, y, .63)], .006, 6 if hero else 3, "Wood"))
    if hero:  # it has a seat belt
        R += [tube(bsp([(-.13, -.12, .235), (-.02, -.07, .246), (.02, .0, .247), (-.02, .07, .246), (-.13, .12, .235)], 12), .0065, 5, "Trim"), bevel(box(.012, 0, .252, .030, .040, .012, "Chrome"), .003, 1)]
    c.add(join(*R).move(ROCK[0], ROCK[1], FL), node="spin_rocker")
    # ================================================================ chimney
    cx, cy, cw, cd = -.54, -.930, .36, .225; zt = 2.90
    c.add(box(cx, cy, (FL - .06 + zt) / 2, cw - .012, cd - .012, zt - FL + .06, "Cream", 0))
    hb = .074; nz = int((zt - FL + .06) / hb)
    for i in range(nz) if hero else ():
        z = FL - .06 + (i + .5) * hb; e = .018 if nz - 4 <= i < nz - 1 else 0
        xs = [cx - cw / 2 - e + (cw + 2 * e) * t for t in ((0, .333, .667, 1) if i % 2 else (0, .167, .5, .833, 1))]
        for a, b in zip(xs[:-1], xs[1:]):
            for sy in (1, -1):
                c.add(box((a + b) / 2, cy + sy * (cd / 2 + e - .028), z, b - a - .010, .056, hb - .011, "Cone", 0))
        for sx in (1, -1):
            yy = [cy - cd / 2 + .062, cy, cy + cd / 2 - .062] if i % 2 else [cy - cd / 2 + .062, cy + cd / 2 - .062]
            for a, b in zip(yy[:-1], yy[1:]):
                c.add(box(cx + sx * (cw / 2 + e - .028), (a + b) / 2, z, .056, b - a - .010, hb - .011, "Cone", 0))
    if not hero:
        c.add(box(cx, cy, (FL - .06 + zt) / 2, cw, cd, zt - FL + .04, "Cone", 0))
    c.add(bevel(box(cx, cy, zt + .012, cw + .085, cd + .085, .040, "Cream"), .008, 1), lathe([(.052, 0), (.074, 0), (.066, .085), (.074, .095), (.074, .110), (.050, .110)], 24 if hero else 8, "z", "Cone").move(cx, cy, zt + .030), cyl((cx, cy, zt + .08), .052, .10, "z", 20 if hero else 8, "Gap"))
    # ================================================================ weathervane and aerial
    vx, vy, vz = VANE; c.add(tube([(vx, 0, RG), (vx, 0, vz + .06)], .010, 8, "Brass"), sphere((vx, 0, vz + .035), .026, 14 if hero else 6, "Brass"))
    v = [prism(hellbender(hero) * .92, "y", -.005, .005, "Brass").move(0, 0, .185), tube([(0, 0, .04), (0, 0, .175)], .0075, 8 if hero else 5, "Brass"), tube([(-.27, 0, .098), (.27, 0, .098)], .0065, 8 if hero else 5, "Brass"), prism(np.array([(.27, .068), (.345, .098), (.27, .128)]), "y", -.005, .005, "Brass"), prism(np.array([(-.325, .066), (-.25, .084), (-.25, .112), (-.325, .130), (-.295, .098)]), "y", -.005, .005, "Brass"), sphere((0, 0, .098), .017, 10 if hero else 6, "Brass")]
    c.add(join(*v).move(vx, vy, vz), node="spin_vane")
    ax = -1.10  # television aerial
    c.add(tube([(ax, 0, RG), (ax, 0, RG + .46)], .008, 7 if hero else 4, "Metal"), tube([(ax - .20, 0, RG + .43), (ax + .24, 0, RG + .43)], .006, 6 if hero else 4, "Metal"), *[tube([(ax + x, -w, RG + .435), (ax + x, w, RG + .435)], .004, 5 if hero else 3, "Metal") for x, w in ((-.18, .24), (-.09, .21), (0, .19), (.09, .165), (.18, .14))])
    # ================================================================ back of the house
    c.add(*[bevel(box(XB - .020, y, z, .030, sy, sz, "White"), .004, 1) for y, z, sy, sz in ((-.226, FL + .62, .036, 1.28), (.226, FL + .62, .036, 1.28), (0, FL + 1.262, .52, .050))])
    dr = box(XB - .004, 0, FL + .62, .030, .415, 1.235, "Paint2", 0); wd = [(-.095, .85), (.095, .85), (-.095, 1.06), (.095, 1.06)]
    dr = cut(dr, *[box(XB - .004, y, FL + z, .2, .150, .180, "White", 0) for y, z in wd], *([bevel(box(XB - .030, y, FL + .30, .03, .150, .40, "Paint2"), .006, 1) for y in (-.095, .095)] if hero else []))
    c.add(dr, box(XB + .004, 0, FL + .955, .004, .36, .42, "Glass", 0), box(XB + .040, 0, FL + .955, .004, .36, .42, "Cream", 0), sphere((XB - .040, .165, FL + .60), .018, 12 if hero else 6, "Brass"))
    for i, (z, d) in enumerate(((.520, .15), (.375, .29))):  # back steps, which are also the diffuser
        c.add(bevel(box(XB - .02 - d / 2 - .02, 0, z, d + .02, .56, .034, "Wood"), .005, 1))
    c.add(*[bevel(prism(rpoly([(XB, .62), (XB - .05, .62), (XB - .345, .33, .01), (XB - .345, .30, .01), (XB, .30)], 2), "y", y - .014, y + .014, "White"), .004, 1) for y in (-.275, .275)])
    for s in (1, -1):  # tail lamps: two railroad lanterns on hooks
        lx, ly, lz = XB - .115, s * .56, 1.10; n = 24 if hero else 8
        c.add(lathe([(0, -.090), (.060, -.090), (.064, -.076), (.050, -.062), (0, -.062)], n, "z", "Metal").move(lx, ly, lz), lathe([(0, -.062), (.040, -.060), (.052, -.020), (.050, .020), (.038, .052), (0, .055)], n, "z", "Tail").move(lx, ly, lz), lathe([(.046, .050), (.050, .062), (.028, .080), (.026, .100), (.034, .104), (.018, .122), (0, .124), (0, .050)], n, "z", "Metal").move(lx, ly, lz))
        if hero:
            c.add(*[tube(bsp([(lx + .052 * math.cos(a), ly + .052 * math.sin(a), lz - .072), (lx + .064 * math.cos(a), ly + .064 * math.sin(a), lz), (lx + .046 * math.cos(a), ly + .046 * math.sin(a), lz + .058)], 7), .0028, 5, "Metal") for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)], tube(bsp([(lx, ly - .050, lz + .066), (lx, ly - .055, lz + .150), (lx, ly, lz + .185), (lx, ly + .055, lz + .150), (lx, ly + .050, lz + .066)], 14), .0035, 5, "Metal"))
        c.add(tube(bsp([(XB, ly, lz + .240), (XB - .07, ly, lz + .245), (lx - .012, ly, lz + .225), (lx - .004, ly, lz + .180)], 9 if hero else 4), .008, 7 if hero else 4, "Gap"))
        c.add(cyl((XB - .036, s * .70, .930), .030, .022, "x", 20 if hero else 8, "Chrome"), sphere((XB - .046, s * .70, .930), .025, 12 if hero else 6, "Amber", .5, 1, 1), cyl((XB - .036, s * .70, .850), .026, .022, "x", 20 if hero else 8, "Chrome"), sphere((XB - .046, s * .70, .850), .021, 12 if hero else 6, "Reverse", .5, 1, 1))
        # picket fence, doing duty as a bumper
        for i, y in enumerate(np.linspace(.355, .965, 7 if hero else 4)):
            c.add(bevel(prism(rpoly([(-.030, .285), (-.030, .560), (0, .600), (.030, .560), (.030, .285)], 1) + np.array([s * y, 0]), "x", XB - .235, XB - .220, "White"), .003, 1))
        c.add(*[bevel(box(XB - .212, s * .66, z, .016, .68, .030, "White"), .003, 1) for z in (.345, .500)], *[box(XB - .10, s * y, .43, .22, .028, .028, "Metal", 0) for y in (.40, .90)])
    c.add(bevel(box(XB - .176, 0, .446, .012, .40, .118, "Trim"), .003, 1), box(XB - .185, 0, .446, .006, .37, .108, "Plate"))
    # lattice between the floor and the road: airflow management
    for s in (1, -1):
        a, b, z0, z1 = -.80, 1.46, .355, FL - .095; h_ = z1 - z0
        c.add(*[box((a + b) / 2, s * (WL + .008), z, b - a, .022, .024, "White", 0) for z in (z0, z1)], *[box(x, s * (WL + .008), (z0 + z1) / 2, .030, .024, h_, "White", 0) for x in (a, .33, b)], box((a + b) / 2, s * (WL - .030), (z0 + z1) / 2, b - a, .006, h_, "Gap", 0))
        st_ = .070 if hero else .30
        for x in np.arange(a, b, st_):
            for d in (1, -1):
                xa, xb_ = (x, x + h_) if d > 0 else (x + h_, x); xa, xb_ = min(xa, b), min(xb_, b)
                if abs(xa - xb_) < h_ * .5:
                    continue
                t = np.array([(xa, z0), (xb_, z1)]); u = t[1] - t[0]; u /= np.linalg.norm(u); nn = np.array([-u[1], u[0]]) * (.0075 if hero else .014)
                c.add(prism(np.array([t[0] - nn, t[1] - nn, t[1] + nn, t[0] + nn]), "y", s * (WL + .006) - .003 + .003 * d, s * (WL + .006) + .003 + .003 * d, "White"))
        # rear mudguards: two small lean-to roofs
        y0, y1 = WL + .005, 1.235; A = math.degrees(math.atan2(.135, y1 - y0)); lm = math.hypot(.135, y1 - y0)
        m = join(box(RX, lm / 2, -.014, 1.12, lm, .026, "White", 0), shingles(hero, RX - .575, RX + .575, lm + .012, 4, rng)).rot("x", -A).move(0, y0, 1.085)
        br = [bevel(prism(np.array([(y0 - .01, 1.045), (y1 - .06, .945), (y1 - .06, .930), (y0 - .01, .860)]), "x", x - .012, x + .012, "White"), .003, 1) for x in (RX - .52, RX + .52)]
        c.add(*[p if s > 0 else p.flipy() for p in (m, *br)])
    # ================================================================ the chassis
    c.add2(bevel(box(.06, .42, .500, 4.62, .070, .130, "Metal"), .008, 1))
    c.add(*[box(x, 0, .50, .07, .84, .09, "Metal", 0) for x in (2.28, 1.42, .30, -.80, -2.05)])
    c.add(tube([(FX, -.76, .365), (FX, -.52, .335), (FX, 0, .325), (FX, .52, .335), (FX, .76, .365)], .034, 12 if hero else 6, "Chrome"), cyl((RX, 0, .44), .055, 1.60, "y", 16 if hero else 8, "Metal"), sphere((RX, 0, .44), .155, 18 if hero else 8, "Metal"))
    for s in (1, -1):
        c.add(tube([(FX, s * .62, .355), (FX - .62, s * .46, .43)], .014, 8 if hero else 4, "Chrome"), tube([(FX, s * .62, .310), (FX - .62, s * .46, .38)], .014, 8 if hero else 4, "Chrome"), tube([(FX + .02, s * .36, .345), (FX + .04, s * .34, .60)], .022, 10 if hero else 5, "Accent"))
        for i in range(9 if hero else 0):
            c.add(lathe([(.022, -.007), (.040, -.004), (.040, .004), (.022, .007)], 16, "z", "Chrome").move(FX + .022 + .002 * i, s * (.358 - .002 * i), .375 + .024 * i))
    # ---- the Baptist
    ex = 1.93
    c.add(bevel(box(ex, 0, .66, .64, .32, .30, "Accent"), .03, 3), bevel(box(ex - .02, 0, .47, .58, .24, .14, "Metal"), .03, 2), bevel(cyl((ex - .42, 0, .62), .20, .22, "x", 20 if hero else 8, "Metal"), .02, 1))
    for s in (1, -1):
        c.add(bevel(box(ex, s * .205, .830, .60, .175, .150, "Accent").rot("x", s * -42, (ex, s * .205, .830)), .012, 2))
        vc = box(ex, 0, 0, .600, .115, .080, "Chrome", 0); vc = bevel(vc, .022, 3)
        c.add(join(vc, *([box(ex, y, .042, .50, .006, .008, "Chrome", 0) for y in (-.030, -.015, 0, .015, .030)] if hero else [])).rot("x", s * -42).move(0, s * .272, .908))
        for i, x in enumerate((.225, .075, -.075, -.225)):  # headers into one big pipe down the side of the house
            c.add(tube(bsp([(ex + x, s * .290, .775), (ex + x + .005, s * .400, .770), (ex + x - .040, s * .500, .660), (1.60 + .05 * i * -1 + .10, s * .555, .470 + .02 * (i % 2)), (1.36, s * .640, .370), (1.20, s * .760, .300)], 22 if hero else 7), .0235, 10 if hero else 5, "Chrome"))
        c.add(tube(bsp([(1.26, s * .700, .325), (1.10, s * .860, .285), (.96, s * .915, .280), (.80, s * .930, .285), (-.60, s * .930, .290)], 24 if hero else 7), .052, 14 if hero else 6, "Chrome"), pt.exhaust(-.70, s * .930, .290, .058, .22, "Chrome", hero))
        for x in (.62, -.05) if hero else ():
            c.add(lathe([(.052, -.014), (.059, -.014), (.059, .014), (.052, .014)], 20, "x", "Metal").move(x, s * .930, .288), box(x, s * .885, .345, .03, .06, .10, "Metal", 0))
    c.add(bevel(box(ex, 0, .925, .54, .20, .10, "Metal"), .012, 2))
    bl = bevel(prism(rpoly([(-.135, .985, .03), (-.150, 1.10, .06), (-.105, 1.170, .04), (.105, 1.170, .04), (.150, 1.10, .06), (.135, .985, .03)], 5), "x", ex - .235, ex + .215, "Metal"), .006, 1); c.add(bl)
    if hero:
        c.add(*[prism(rpoly([(-.143, .995, .03), (-.158, 1.10, .06), (-.108, 1.178, .04), (.108, 1.178, .04), (.158, 1.10, .06), (.143, .995, .03)], 4), "x", x - .004, x + .004, "Metal") for x in np.linspace(ex - .20, ex + .18, 11)])
    c.add(bevel(box(ex + .235, 0, 1.075, .045, .24, .185, "Chrome"), .012, 2))
    n = 32 if hero else 10; bx_ = ex + .325; pul = [(0, 1.085, .070), (0, .655, .095), (.125, .800, .040)]
    for y, z, r in pul:
        c.add(lathe([(0, -.032), (r, -.032), (r, .032), (0, .032)], n, "x", "Chrome").move(bx_, y, z), lathe([(0, .030), (r * .55, .034), (r * .35, .046), (0, .046)], n, "x", "Gloss").move(bx_, y, z))
    bo = [(-.074, 1.085), (-.050, 1.140, .03), (0, 1.160, .06), (.050, 1.140, .03), (.074, 1.085, .03), (.088, .82, .02), (.098, .655, .04), (.06, .575, .04), (0, .555, .06), (-.06, .575, .04), (-.099, .655, .03)]
    c.add(ring_prism(rpoly(bo, 5), .010, "x", bx_ - .026, bx_ + .026, "Rubber"))
    # ---- the intake: a mailbox, open, so that the engine gets its post
    mb = lambda e, z0=1.180, h=.150: np.array([(-.108 - e, z0 - e), *[((.108 + e) * -math.cos(t), z0 + h + (.108 + e) * math.sin(t)) for t in np.linspace(0, math.pi, 20 if hero else 8)], (.108 + e, z0 - e)])
    mx0, mx1 = ex - .235, ex + .165
    box_m = cut(prism(mb(0), "x", mx0, mx1, "Paint2"), prism(mb(-.008), "x", mx0 + .02, mx1 + .1, "Gap")); c.add(bevel(box_m, .003, 1, 60) if hero else box_m)
    c.add(ring_prism(mb(.003), .010, "x", mx1 - .020, mx1 + .002, "Chrome"))
    for i, (y, z) in enumerate(((-.050, 1.250), (.050, 1.250), (0, 1.350))):  # three brass butterflies, wide open
        c.add(lathe([(.036, -.02), (.043, -.02), (.043, .02), (.036, .02)], 22 if hero else 8, "x", "Brass").move(mx1 - .075, y, z), box(mx1 - .075, y, z, .050, .070, .004, "Brass", 0))
    door_ = prism(mb(-.002, 0, .150), "x", 0, .008, "Paint2").rot("y", 97).move(mx1 + .002, 0, 1.178); c.add(door_)
    c.add(box((mx0 + mx1) / 2, 0, 1.172, .38, .20, .022, "Metal", 0))
    for s in (1,):
        c.add(tube([(ex - .02, s * .113, 1.255), (ex - .02, s * .116, 1.44)], .0055, 6, "Accent"), box(ex + .022, s * .116, 1.415, .085, .006, .055, "Accent", 0), cyl((ex - .02, s * .114, 1.255), .013, .010, "y", 12, "Chrome"))
    if hero:
        c.add(text("A. HOLLOWAY", .040, .0015, "White", bold=.0015).move(ex - .035, -.1095, 1.265), text("A. HOLLOWAY", .040, .0015, "White", bold=.0015).rot("z", 180).move(ex - .060, .1095, 1.215))
    # ---- radiator: off the tractor, as is the attitude
    gx = 2.415; go = lambda e: rpoly([(-.245 - e, .430 - e, .03), (-.255 - e, .98 + e, .10), (-.12 - e * .5, 1.105 + e, .10), (.12 + e * .5, 1.105 + e, .10), (.255 + e, .98 + e, .10), (.245 + e, .430 - e, .03)], 7)
    c.add(bevel(cut(prism(go(0), "x", gx - .085, gx + .055, "Paint2"), prism(go(-.036), "x", gx - .01, gx + .1, "Paint2")), .010, 3), prism(go(-.034), "x", gx - .02, gx - .008, "Mesh"))
    for y in np.linspace(-.185, .185, 15 if hero else 5):
        c.add(tube([(gx + .030, y, .470), (gx + .034, y, .75), (gx + .024, y, 1.055 - .55 * max(0, abs(y) - .06) ** 1.5 * 2)], .0062, 7 if hero else 4, "Chrome"))
    c.add(tube([(gx + .040, 0, .455), (gx + .044, 0, .78), (gx + .034, 0, 1.075)], .012, 8 if hero else 4, "Chrome"), lathe([(0, 1.095), (.044, 1.095), (.046, 1.115), (.030, 1.128), (.030, 1.140), (0, 1.142)], 24 if hero else 8, "z", "Brass").move(gx - .015, 0, 0))
    if hero:
        c.add(cyl((gx + .056, 0, .955), .052, .014, "x", 36, "Brass"), cyl((gx + .061, 0, .955), .045, .010, "x", 36, "Paint2"), text("H", .070, .003, "Brass", bold=.004).rot("z", 90).move(gx + .067, 0, .955))
        c.add(tube(bsp([(gx - .08, .10, 1.02), (gx - .16, .10, 1.03), (ex + .28, .11, 1.00), (ex + .20, .06, .95)], 14), .022, 10, "Rubber"))
    n = 40 if hero else 12
    lamp = join(lathe([(0, -.120), (.045, -.108), (.088, -.050), (.100, .000), (.104, .016), (.096, .026), (.088, .018), (.084, -.010), (0, -.026)], n, "x", "Paint2"), lathe([(.092, .002), (.107, .004), (.108, .020), (.098, .029), (.090, .022)], n, "x", "Chrome"), cyl((-.006, 0, 0), .084, .006, "x", n, "Head"), sphere((.004, 0, 0), .091, 20 if hero else 8, "Lens", .30, 1, 1))
    c.add(tube([(gx - .03, -.43, .80), (gx - .03, 0, .80), (gx - .03, .43, .80)], .014, 8 if hero else 5, "Chrome"))
    for s in (1, -1):
        c.add(lamp.move(gx + .035, s * .43, .930), tube([(gx - .03, s * .43, .80), (gx - .02, s * .43, .85)], .014, 8 if hero else 5, "Chrome"), cyl((gx + .010, s * .43, .775), .030, .050, "x", 20 if hero else 8, "Chrome"), sphere((gx + .034, s * .43, .775), .026, 12 if hero else 6, "Amber", .5, 1, 1))
    c.add(tube(bsp([(gx - .02, -.42, .44), (gx + .10, -.42, .44), (gx + .13, -.36, .44), (gx + .13, 0, .44), (gx + .13, .36, .44), (gx + .10, .42, .44), (gx - .02, .42, .44)], 26 if hero else 8), .020, 10 if hero else 5, "Chrome"))
    # ================================================================ the front room
    ch = []  # the armchair
    ch += [bevel(box(.165, DY, FL + .125, .46, .42, .19, "Seat"), .035, 3), bevel(box(-.085, DY, FL + .42, .15, .44, .62, "Seat").rot("y", -9, (-.085, DY, FL + .1)), .055, 4)] + [bevel(box(.140, DY + s * .245, FL + .205, .47, .085, .34, "Seat"), .040, 4) for s in (1, -1)] + [bevel(box(-.030, DY + s * .215, FL + .60, .17, .060, .26, "Seat"), .028, 3) for s in (1, -1)]
    c.add(*ch, *[cyl((x, DY + s * .20, FL + .015), .018, .05, "z", 8, "Wood") for x in (.35, -.05) for s in (1, -1)])
    c.add(bevel(box(.585, .43, 1.055, .150, .600, .026, "Wood"), .005, 1), *[box(.585, y, FL + .18, .030, .030, .36, "Wood", 0) for y in (.15, .71)])
    c.add(pt.steering(.470, DY, 1.130, .150, 26, hero, "Wood"))
    ck_ = lambda y, r, m: join(lathe([(r * .82, 0), (r, 0), (r, .040), (r * .92, .046), (r * .82, .030)], 24 if hero else 8, "x", "Brass"), cyl((.030, 0, 0), r * .86, .006, "x", 24 if hero else 8, m), box(.0345, r * .16, r * .22, .002, r * .10, r * .60, "Gap", 0).rot("x", 30))
    for y, r in ((.660, .052), (.285, .040)):  # mantel clocks; one of them does miles per hour
        c.add(ck_(y, r, "White").rot("z", 180).move(.600, y, 1.068 + r))
    c.add(cyl((.30, -.47, FL + .010), .10, .016, "z", 20 if hero else 8, "Brass"), tube([(.30, -.47, FL), (.30, -.47, 1.50)], .010, 6, "Brass"), lathe([(.070, 1.47), (.075, 1.47), (.050, 1.62), (.045, 1.62)], 24 if hero else 8, "z", "Glow").move(.30, -.47, 0))
    if hero:
        c.add(bevel(box(-1.15, .28, FL + .20, .80, .60, .30, "Seat"), .05, 3), bevel(box(-1.15, -.50, FL + .27, .60, .36, .036, "Wood"), .008, 1), *[tube([(-1.15 + dx, -.50 + dy, FL), (-1.15 + dx, -.50 + dy, FL + .26)], .014, 6, "Wood") for dx in (-.26, .26) for dy in (-.14, .14)])
    dv = pt.driver(.215, DY, .925, hero); q = dv.V[:, 0] > .44; dv.V[q, 0] = .44 + (dv.V[q, 0] - .44) * .28  # knees under the desk
    c.add(dv, node="driver")
    c.wheels(dict(R=.365, W=.235, rim_r=.200, rim_kw=dict(style="five", n=5, dish=.045, center=.0, lip=.014, bolts=5, spoke_w=1.35, mat="Rim"), tyre_kw=dict(letters=None)),
             dict(R=.440, W=.360, rim_r=.205, rim_kw=dict(style="five", n=5, dish=.090, center=.0, lip=.014, bolts=5, spoke_w=1.35, mat="Rim"), tyre_kw=dict(letters="PLENTY" if hero else None)))
    for t in "FR":
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
