"""Kiuas Loyly 100: Finnish rally truck of 1985. Wood-fired, steam-driven, four-wheel drive, with the sauna it was built around."""
from kit.car import *
from kit import parts as pt

WB = 2.66
FX, RX = 1.34, -1.32
META = dict(id="loyly", len=4.62, w=1.98, h=2.36, mid=-.08, wb=WB,
            axles=[dict(x=FX, y=.845, r=.355, w=.245, kit="F", steer=True), dict(x=RX, y=.845, r=.355, w=.245, kit="R")],
            exhaust=[[-.86, 1.0, .33], [-.86, -1.0, .33]], chimney=[-.66, 0, 2.38], glow=[1, .40, .09],
            head=[[2.02, .60, .74]], tail=[[-2.14, .80, .68]], eye=[.10, .36, 1.33], rhd=False, popup=False)
BZ, BR, BF, BB = 1.19, .735, -.50, -2.26   # barrel axis height, radius, front and back faces


def barrel(c, hero):
    """Horizontal barrel sauna: staves, hoops, planked ends, arched door with a lit window."""
    n = 38 if hero else 22; rng = np.random.default_rng(100); w = 2 * np.pi / n; th = .046
    out = []
    for i in range(n):
        a = i * w; g = .010 if hero else 0; q = []
        for r, e in ((BR - th, 1), (BR, 1), (BR, -1), (BR - th, -1)):
            t = a + e * (w / 2 - g / r / 2); q.append((r * math.cos(t), BZ + r * math.sin(t)))
        j = .004 * rng.standard_normal() if hero else 0
        s = prism(np.array(q), "x", BB + j, BF - j, "Wood" if rng.random() < .34 else "Cone")
        out.append(bevel(s, .005, 1, 40))
    c.add(*out)
    k = 72 if hero else 22
    c.add(cyl(((BF + BB) / 2, 0, BZ), BR - th + .003, BF - BB - .20, "x", k, "Gap"))
    for x in (-.72, -1.38, -2.06):  # hoops with a tensioner
        c.add(lathe([(BR - .004, x - .024), (BR + .007, x - .024), (BR + .007, x + .024), (BR - .004, x + .024)], k, "x", "Metal").move(0, 0, BZ))
        if hero:
            c.add2(join(bevel(box(x, .10, BZ + BR + .012, .05, .05, .022, "Metal"), .005, 1), cyl((x, .06, BZ + BR + .016), .007, .16, "y", 10, "Chrome")).rot("x", -52, (x, 0, BZ)))
    # planked ends, recessed
    for x, d in ((BB + .085, -1), (BF - .085, 1)):
        disc = circle(0, BZ, BR - th - .002, k)
        c.add(prism(disc, "x", x - .012, x + .012, "Gap"))
        pw = .118
        for i in range(-6, 7):
            y = i * pw; pl = inter(prism(rpoly([(y - pw / 2 + .003, 0), (y + pw / 2 - .003, 0), (y + pw / 2 - .003, 3), (y - pw / 2 + .003, 3)], 1), "x", x + d * .010 - .014, x + d * .010 + .014, "Cone" if i % 3 else "Wood"), prism(disc, "x", x - .1, x + .1, "Cone"))
            if len(pl.T):
                c.add(pl)
        for z in (BZ - .47, BZ + .47):
            h = math.sqrt((BR - th) ** 2 - (z - BZ) ** 2) - .03; c.add(bevel(box(x + d * .036, 0, z, .026, 2 * h, .085, "Wood"), .006, 1))
    # door
    xb = BB + .055; arch = lambda e: rpoly([(-.27 - e, BZ - .56 - e, .01), (-.27 - e, BZ + .30, .02), *[((.27 + e) * math.cos(t), BZ + .30 + (.22 + e) * math.sin(t)) for t in np.linspace(np.pi * .97, np.pi * .03, 14 if hero else 6)], (.27 + e, BZ + .30, .02), (.27 + e, BZ - .56 - e, .01)], 2)
    dr = prism(arch(0), "x", xb - .045, xb, "Cone"); wi = prism(circle(0, BZ + .20, .125, 40 if hero else 14), "x", xb - .2, xb + .1, "Wood")
    if hero:
        dr = cut(dr, *[box(xb - .045, y, BZ - .1, .012, .005, 1.4, "Gap") for y in (-.18, -.09, 0, .09, .18)])
    c.add(cut(dr, wi)); c.add(cut(prism(arch(.045), "x", xb - .050, xb, "Wood"), prism(arch(.004), "x", xb - .1, xb + .1, "Wood")))
    c.add(prism(circle(0, BZ + .20, .124, 32 if hero else 14), "x", xb - .026, xb - .018, "Glow"))
    c.add(lathe([(.118, xb - .052), (.146, xb - .052), (.146, xb - .036), (.118, xb - .036)], 40 if hero else 14, "x", "Brass").move(0, 0, BZ + .20))
    for q in (0, 90):
        c.add(box(xb - .044, 0, BZ + .20, .012, .012, .24, "Brass").rot("x", q, (0, 0, BZ + .20)))
    for z in (BZ - .40, BZ + .02):
        c.add(bevel(box(xb - .050, .17, z, .010, .22, .036, "Metal"), .004, 1))
    c.add(tube(bsp([(xb - .045, -.215, BZ - .16), (xb - .10, -.215, BZ - .14), (xb - .10, -.215, BZ + .0), (xb - .045, -.215, BZ + .02)], 10 if hero else 4), .013, 8 if hero else 4, "Wood"))
    # portholes down the flanks
    for x in (-1.05, -1.72):
        for s in (1, -1):
            a = math.radians(24); y, z = s * (BR + .002) * math.cos(a), BZ + (BR + .002) * math.sin(a)
            p = join(lathe([(.085, -.02), (.120, -.02), (.120, .012), (.108, .020), (.085, .014)], 36 if hero else 12, "y", "Brass"), cyl((0, .002, 0), .088, .006, "y", 32 if hero else 12, "Glow"))
            c.add((p if s > 0 else p.flipy()).rot("x", s * 24).move(x, y, z))
    return xb


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.84, .84, .80), "Paint2": (.02, .10, .34), "Cone": (.56, .33, .15), "Wood": (.36, .17, .065), "Accent": (.10, .20, .05), "Rim": (.84, .84, .80), "Glow": (1, .42, .1)}
    nu = (10, 60, 10) if hero else (4, 16, 4); ns, nc = (5, 5) if hero else (2, 2)
    zt = [(2.06, .84), (1.90, .90), (1.35, .975), (.85, 1.02), (.2, 1.03), (-.30, 1.02), (-.70, .90), (-1.2, .865), (-2.16, .86)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(2.06, -2.16, [
        dict(y=0, z=zt, r=.5), dict(y=[(2.06, .50), (-2.16, .56)], z=ln(.004), r=.4),
        dict(y=[(2.06, .745), (1, .785), (-2.16, .775)], z=ln(.030), r=.18),
        dict(y=[(2.06, .795), (1, .840), (-2.16, .830)], z=ln(.115), r=.18),
        dict(y=[(2.06, .805), (1, .860), (-2.16, .850)], z=.62, r=.4), dict(y=[(2.06, .80), (1, .852), (-2.16, .842)], z=.38, r=.25),
        dict(y=[(2.06, .74), (1, .80), (-2.16, .79)], z=[(2.06, .33), (1, .295), (-1, .295), (-2.16, .37)], r=.15), dict(y=0, z=[(2.06, .33), (1, .295), (-1, .295), (-2.16, .37)], r=.1)],
        front=dict(d=.15, p=5.2, prof=[(.3, .07), (.46, .015), (.6, .0), (.78, .025), (.9, .075)], blend=.4), rear=dict(d=.14, p=6, prof=[(.3, .05), (.5, .0), (.86, .0)], blend=.4), nu=nu, ns=ns, nc=nc)
    zr = [(1.00, 1.53), (.82, 1.60), (.4, 1.655), (-.2, 1.665), (-.46, 1.655)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(1.00, -.46, [
        dict(y=0, z=zr, r=.5), dict(y=.44, z=lr(.006), r=.5), dict(y=[(1.0, .615), (-.46, .625)], z=lr(.032), r=.3), dict(y=[(1.0, .665), (-.46, .680)], z=lr(.115), r=.3),
        dict(y=[(1.0, .775), (-.46, .795)], z=1.00, r=.2), dict(y=[(1.0, .775), (-.46, .795)], z=.80, r=.1), dict(y=0, z=.80, r=.1)],
        front=dict(d=.12, p=4.6, prof=[(.8, -.05), (1.0, .0), (1.3, .20), (1.55, .37), (1.66, .43)]), rear=dict(d=.10, p=6, prof=[(.8, .0), (1.66, .02)]), nu=(nu[0], 30 if hero else 8, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.68, 1.065, .05), (-.595, 1.545, .06), (.595, 1.545, .06), (.68, 1.065, .05)], 5)
    dw = rpoly([(.70, 1.065, .04), (.435, 1.520, .06), (-.27, 1.555, .05), (-.29, 1.065, .04)], 5)
    extra = groove(rpoly([(.86, .8), (.80, 1.02, .02), (.475, 1.565, .05), (-.315, 1.600, .03), (-.335, .8)], 5), .006, "y", .55, 1.3) if hero else []
    glasshouse(c, G, [(ws, "x", .2, 1.7, False), (dw, "y", .5, 1.3, True)], extra=extra, frame=.018)
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, .355, .405), (RX, .355, .405)], .56)
    body = cut(body, bevel(box(.22, 0, .95, 1.26, 1.44, .98, "Interior"), .05, 2))
    fr = lambda o: prism(o, "x", 1.4, 3)
    grl = fr(rpoly([(-.735, .635, .02), (-.735, .835, .03), (.735, .835, .03), (.735, .635, .02)], 4)); lowi = fr(rpoly([(-.44, .39, .02), (-.44, .50, .02), (.44, .50, .02), (.44, .39, .02)], 4))
    rrr = lambda o: prism(o, "x", -3, -1.7); tl = rrr(rpoly([(.70, .555, .02), (.70, .80, .02), (.80, .80, .02), (.80, .555, .02)], 4))
    body = cut(body, B.pocket(grl, .05, "Trim", "Mesh"), B.pocket(lowi, .07, "Trim", "Gap"), B.pocket(tl, .02, "Trim", "Trim"), B.pocket(tl.flipy(), .02, "Trim", "Trim"))
    if hero:
        low = prism(np.array([(-4, 0), (4, 0), (4, 1.015), (-4, 1.015)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, low) for g in groove(rpoly([(.86, .36, .05), (.90, .70, .1), (.86, 1.3), (-.335, 1.3), (-.335, .36, .05)], 5), .007, "y", .66, 1.4)])
        body = cut(body, ring_prism(rpoly([(1.98, -.68, .05), (1.06, -.72, .03), (1.06, .72, .03), (1.98, .68, .05)], 4), .007, "z", .8, 1.3, "Gap"))
        for x0 in (1.62, 1.50, 1.38):  # bonnet slats
            for s in (1, -1):
                body = cut(body, B.pocket(prism(rpoly([(x0, s * .16, .01), (x0, s * .46, .01), (x0 - .05, s * .46, .01), (x0 - .05, s * .16, .01)][::s], 3), "z", .7, 1.3), .03, "Gap", "Gap"))
    # two-tone: lake below, birch above, one thin line between
    c.add(*split_multi(body, [(prism(np.array([(-3, 0), (3, 0), (3, .565), (-3, .565)]), "y", -2, 2), "Paint2")]))
    c.add2(B.sheet(-.002, side(np.array([(-2.1, .585), (2.0, .585), (2.0, .600), (-2.1, .600)]), .6, 1.4), mat="Paint2"))
    c.add2(flare(B, FX, .355, .405, .115, .16, .30, hero, box=.8), flare(B, RX, .355, .405, .125, .16, .30, hero, box=.8))
    # ---- face: four lamps in a black grille, elk bar with four more
    n = 36 if hero else 12

    def lamp(r, d=.05, shell="Chrome", m="Head"):
        return join(lathe([(0, -d * 1.8), (r * .6, -d * 1.5), (r * 1.02, -d * .3), (r * 1.06, .018), (r * .94, .024), (r * .9, -.004), (0, -.006)], n, "x", shell), cyl((.004, 0, 0), r * .93, .008, "x", n, m), sphere((.007, 0, 0), r * .93, 18 if hero else 8, "Lens", .28, 1, 1))
    for y, r in ((.635, .080), (.455, .080)):
        x = B.x_at(y, .735)
        for s in (1, -1):
            c.add(lamp(r).move(x - .022, s * y, .735))
    for z in (.665, .70, .735, .77, .805):
        c.add(tube([(B.x_at(y, z) - .012, y, z) for y in np.linspace(-.355, .355, 7 if hero else 3)], .0055, 6 if hero else 4, "Chrome"))
    c.add2(B.sheet(-.002, fr(rpoly([(.60, .545, .01), (.60, .595, .01), (1, .595, .01), (1, .545, .01)], 3)), mat="Amber"))
    bmp = B.sheet(-.024, fr(rpoly([(-1, .395), (-1, .525), (1, .525), (1, .395)], 1)), minus=[lowi], mat="Trim"); c.add(bmp)
    if hero:
        c.add(text("KIUAS", .062, .006, "Chrome", bold=.006).rot("z", 90).move(B.x_at(0, .87) + .004, 0, .872).rot("y", 0))
    ex = 2.185
    for s in (1, -1):  # elk bar
        c.add(tube(bsp([(1.98, s * .42, .38), (ex - .02, s * .42, .40), (ex, s * .42, .60), (ex - .02, s * .42, .98), (ex - .10, s * .40, 1.08)], 16 if hero else 6), .024, 10 if hero else 5, "Metal"))
        c.add(tube(bsp([(ex - .03, s * .42, .50), (ex - .01, s * .60, .50), (ex - .08, s * .80, .56), (ex - .22, s * .86, .62)], 12 if hero else 5), .019, 8 if hero else 5, "Metal"))
    c.add(tube(bsp([(ex - .10, -.40, 1.08), (ex - .11, -.36, 1.12), (ex - .11, .36, 1.12), (ex - .10, .40, 1.08)], 14 if hero else 5), .024, 10 if hero else 5, "Metal"), tube([(ex, -.42, .56), (ex, 0, .56), (ex, .42, .56)], .020, 8 if hero else 5, "Metal"))
    for y in (-.36, -.12, .12, .36):
        c.add(lamp(.104, .06, "Paint2").move(ex - .035 - .10 * 0, y, 1.0), tube([(ex - .09, y, 1.02), (ex - .10, y, 1.12), (ex - .11, y, 1.12)], .010, 6, "Metal"))
    # ---- the sauna
    xb = barrel(c, hero)
    # cradle and deck
    for x in (-.72, -2.06):
        c.add(bevel(cut(prism(rpoly([(-.70, .80, .03), (-.66, 1.00, .05), (.66, 1.00, .05), (.70, .80, .03)], 4), "x", x - .035, x + .035, "Wood"), cyl((x, 0, BZ), BR, .2, "x", 60 if hero else 20, "Wood")), .006, 1))
    # chimney with rain cap, braced; steam dome, valve and whistle along the top
    k = 40 if hero else 14; cx = META["chimney"][0]
    c.add(lathe([(.115, 1.84), (.135, 1.86), (.120, 1.94), (.082, 1.965), (.078, 2.26), (.084, 2.27), (.084, 2.30), (.070, 2.30), (.066, 1.95), (.10, 1.86)], k, "z", "Trim").move(cx, 0, 0))
    c.add(lathe([(0, 2.415), (.045, 2.395), (.142, 2.345), (.142, 2.335), (.05, 2.352), (0, 2.355)], k, "z", "Trim").move(cx, 0, 0), *[tube([(cx + .07 * math.cos(a), .07 * math.sin(a), 2.28), (cx + .09 * math.cos(a), .09 * math.sin(a), 2.355)], .006, 5, "Metal") for a in (.5, 2.6, 4.7)])
    c.add(lathe([(.079, 2.10), (.088, 2.10), (.088, 2.125), (.079, 2.125)], k, "z", "Brass").move(cx, 0, 0))
    if hero:
        for s in (1, -1):
            c.add(tube([(cx, s * .085, 2.11), (cx - .28, s * .30, 1.99), (cx - .50, s * .44, 1.785)], .0045, 5, "Metal"))
    c.add(lathe([(.175, 1.885), (.18, 1.90), (.150, 1.915), (.145, 2.02), (.115, 2.075), (.045, 2.10), (.032, 2.125), (0, 2.13)], k, "z", "Brass").move(-1.32, 0, 0))
    c.add(lathe([(.16, 1.90), (.196, 1.885), (.196, 1.90), (.16, 1.915)], k, "z", "Trim").move(-1.32, 0, 0))
    for y, h, r in ((.0, .15, .024), (.075, .11, .019)):  # whistles
        c.add(cyl((-1.80, y, 1.925 + h / 2), r, h, "z", 18 if hero else 8, "Brass"), sphere((-1.80, y, 1.93 + h), r, 12 if hero else 6, "Brass"), cyl((-1.80, y, 1.945), r * 1.25, .012, "z", 18 if hero else 8, "Chrome"))
    c.add(tube(bsp([(-1.45, 0, 1.955), (-1.62, 0, 1.955), (-1.78, 0, 1.945)], 8 if hero else 3), .013, 8 if hero else 5, "Brass"))
    # steam lines: dome -> over the barrel -> down to the cylinders on the sills
    for s in (1, -1):
        P = [(-1.32 + .05 * t, s * (BR + .035) * math.sin(math.radians(a)), BZ + (BR + .035) * math.cos(math.radians(a))) for t, a in zip(np.linspace(0, 1, 9), np.linspace(10, 112, 9))]
        c.add(tube(bsp([(-1.32, s * .12, 1.955), *P[1:], (-1.10, s * .78, .84)], 30 if hero else 9), .021, 10 if hero else 5, "Brass"))
        # cylinder chest on the sill
        c.add(lathe([(0, -.60), (.050, -.60), (.092, -.575), (.092, -.52), (.082, -.515), (.082, .52), (.092, .525), (.092, .58), (.050, .605), (0, .605)], n, "x", "Metal").move(0, s * .905, .40))
        for x in (-.545, -.18, .18, .55):
            c.add(lathe([(.080, x - .020), (.096, x - .020), (.096, x + .020), (.080, x + .020)], n, "x", "Brass").move(0, s * .905, .40))
        c.add(tube(bsp([(-.52, s * .905, .46), (-.60, s * .90, .56), (-.68, s * .86, .72), (-.95, s * .80, .84)], 12 if hero else 5), .021, 8 if hero else 5, "Brass"))
        # exhaust: a short stub ahead of the rear wheel, turned out
        c.add(tube(bsp([(-.60, s * .90, .37), (-.68, s * .905, .35), (-.76, s * .925, .335), (-.80, s * .945, .33)], 10 if hero else 4), .034, 10 if hero else 6, "Metal"), pt.exhaust(0, 0, 0, .044, .12, "Brass", hero).rot("z", -s * 24).move(-.83, s * .958, .33))
    # firewood: birch, split and stacked along both decks
    rng = np.random.default_rng(7)
    for s in (1, -1):
        for row in range(3 if hero else 2):
            for i, x in enumerate((-.99, -1.45, -1.90)):
                r = .050 + .006 * rng.random(); y = .785 - row * .016 + (.05 if row == 1 else 0) - (.03 if row == 2 else 0); z = .905 + row * .088
                l = join(cyl((0, 0, 0), r, .41, "x", 12 if hero else 6, "Cream"), cyl((0, 0, 0), r * .90, .416, "x", 12 if hero else 6, "Cone"))
                if row == 0 and hero:
                    l = join(l, cyl((0, .085, .0), r * .8, .40, "x", 10, "Cream"), cyl((0, .085, 0), r * .72, .406, "x", 10, "Cone"))
                c.add(l.rot("z", rng.uniform(-2, 2)).move(x + rng.uniform(-.012, .012), s * y, z))
        for x in (-.84, -1.60, -2.08):
            c.add(tube([(x, s * .93, .84), (x, s * .925, 1.02), (x, s * .90, 1.17)], .011, 6 if hero else 4, "Metal"))
        c.add(tube([(-.84, s * .90, 1.17), (-1.5, s * .90, 1.17), (-2.08, s * .90, 1.17)], .011, 6 if hero else 4, "Metal"))
    # bucket, ladle, birch whisk, towel, thermometer
    if hero:
        c.add(lathe([(.075, 0), (.095, .16), (.102, .16), (.082, -.012), (0, -.012), (0, 0)], 24, "z", "Wood").move(xb - .19, .46, .875), *[lathe([(.080 + .007 * q, .03 + .09 * q), (.0885 + .0095 * q, .03 + .09 * q), (.0900 + .0095 * q, .045 + .09 * q), (.081 + .007 * q, .045 + .09 * q)], 24, "z", "Brass").move(xb - .19, .46, .875) for q in (0, 1)])
        c.add(tube(bsp([(xb - .19, .37, 1.03), (xb - .19, .40, 1.14), (xb - .19, .52, 1.14), (xb - .19, .55, 1.03)], 10), .005, 6, "Brass"))
        c.add(tube([(xb - .19, .47, .95), (xb - .16, .40, 1.12), (xb - .13, .34, 1.27)], .009, 6, "Wood"))
        for i in range(46):  # vihta
            a = rng.uniform(0, 2 * np.pi); l = rng.uniform(.18, .34); sp_ = rng.uniform(.02, .10)
            q = (xb - .075 + .3 * sp_ * math.cos(a), -.47 + sp_ * math.sin(a), 1.30 - l); lf = sphere((0, 0, 0), .030, 6, "Accent", .35, 1, 1.35).rot("x", rng.uniform(-60, 60)).rot("z", rng.uniform(-40, 40)); c.add(lf.move(*q))
        c.add(tube([(xb - .06, -.47, 1.14), (xb - .06, -.47, 1.30), (xb - .055, -.47, 1.42)], .016, 8, "Wood"), cyl((xb - .06, -.47, 1.43), .008, .06, "x", 8, "Brass"))
        c.add(cyl((xb - .045, .43, 1.52), .055, .022, "x", 28, "Brass"), cyl((xb - .052, .43, 1.52), .047, .014, "x", 28, "White"), box(xb - .061, .443, 1.532, .003, .045, .005, "Caliper").rot("x", 42, (0, .43, 1.52)))
    # ---- tail
    c.add2(B.sheet(.006, rrr(rpoly([(.708, .690, .01), (.708, .792, .01), (.792, .792, .01), (.792, .690, .01)], 3)), mat="Tail"), B.sheet(.006, rrr(rpoly([(.708, .625, .01), (.708, .684, .01), (.792, .684, .01), (.792, .625, .01)], 3)), mat="Amber"), B.sheet(.006, rrr(rpoly([(.708, .562, .01), (.708, .619, .01), (.792, .619, .01), (.792, .562, .01)], 3)), mat="Reverse"))
    c.add(box(-2.250, .47, .430, .012, .50, .112, "Plate"), bevel(box(-2.20, 0, .425, .09, 1.50, .10, "Trim"), .02, 2))
    c.add(bevel(box(-2.30, 0, .455, .16, .56, .030, "Wood"), .006, 1), *[tube([(-2.18, s * .24, .41), (-2.26, s * .24, .43), (-2.37, s * .24, .44)], .010, 6, "Metal") for s in (1, -1)])
    if hero:  # burnt into the lintel
        c.add(text("LÖYLY 100", .078, .004, "Gap", bold=.006).rot("z", -90).move(BB + .060, 0, BZ + .612))
    for x in (FX - .47, RX - .47):  # mudflaps
        c.add2(prism(rpoly([(.735, .13, .02), (.735, .50), (.965, .50), (.965, .13, .02)], 3), "x", x - .005, x + .005, "Paint2"))
    # ---- cab hardware: scoop, mirrors, handles, wipers, aerial
    sc = skin([[(x, y, z) for y, z in rpoly([(-w, zb), (-w * .94, zb + h, .02), (w * .94, zb + h, .02), (w, zb)], 4)] for x, w, zb, h in ((.42, .21, 1.62, .125), (.30, .22, 1.62, .135), (-.15, .18, 1.63, .06))], "Paint2")
    c.add(bevel(cut(sc, prism(rpoly([(-.18, 1.672, .015), (-.17, 1.735, .015), (.17, 1.735, .015), (.18, 1.672, .015)], 3), "x", .32, .6, "Gap")), .004, 1, 50))
    c.add2(pt.mirror_stalk(.72, .955, 1.13, .08, .15, .16, (.74, .82, 1.02), "Paint2", hero, .025))
    if hero:
        c.add2(bevel(box(-.20, .868, .89, .13, .022, .030, "Trim"), .008, 2))
        for s0, s1 in ((-.56, -.02), (.04, .58)):
            c.add(tube([(G.x_at(y, 1.06 + .018 * k_) + .012, y, 1.06 + .018 * k_) for k_, y in enumerate(np.linspace(s0, s1, 7))], .006, 6, "Trim"))
        c.add(tube([(-.35, -.55, 1.64), (-.42, -.56, 1.90), (-.55, -.57, 2.20)], .0035, 5, "Trim"))
    c.add(box(0, 0, .30, 3.7, 1.3, .06, "Liner"))
    interior(c, .10, .72, .66, seat_mat="Seat", w=.36, dash_x=.70, dash_z=1.045, dash_len=.20)
    if hero:  # pressure gauge on the dash, facing the driver
        c.add(cyl((.62, .02, 1.12), .060, .05, "x", 28, "Brass"), cyl((.594, .02, 1.12), .050, .006, "x", 28, "White"))
    c.wheels(dict(R=.355, W=.245, rim_r=.205, rim_kw=dict(style="slot", n=8, dish=.040, center=-.004, lip=.018, bolts=5, mat="Rim", spoke_w=1.0), tyre_kw=dict(letters=None)))
    return c
