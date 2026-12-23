"""Mortimer & Daughters Final Approach: coachbuilt hearse. The casket bay carries a turbojet on the original bier."""
from kit.car import *
from kit import parts as pt

WB = 3.90
FX, RX = WB / 2, -WB / 2
META = dict(id="approach", len=6.55, w=2.0, h=1.98, mid=-.28, wb=WB,
            axles=[dict(x=FX, y=.80, r=.365, w=.215, kit="F", steer=True), dict(x=RX, y=.80, r=.365, w=.245, kit="R")],
            exhaust=[[-3.50, 0, 1.20]], head=[[2.93, .66, .80]], tail=[[-3.2, .82, .85]], eye=[.02, -.38, 1.34], rhd=True, jet=True)
EZ = 1.20  # engine axis


def engine(hero):
    n = 40 if hero else 14
    p = []
    ax = lambda prof, m: lathe(prof, n, "x", m)
    casing = [(.27, -1.02), (.295, -1.05), (.305, -1.10), (.29, -1.30), (.255, -1.42), (.255, -1.80), (.285, -1.92), (.285, -2.42), (.235, -2.60), (.215, -3.10), (.20, -3.10), (.20, -2.5), (.24, -1.3), (.255, -1.06)]
    p.append(ax(casing, "Metal"))
    p.append(ax([(.268, -1.00), (.31, -1.03), (.325, -1.10), (.312, -1.15), (.29, -1.12), (.262, -1.06)], "Brass"))
    for x in (-1.36, -1.46, -1.84, -1.96, -2.10, -2.38, -2.56):
        r = np.interp(-x, [1.3, 1.42, 1.8, 1.92, 2.42, 2.6], [.29, .255, .255, .285, .285, .235])
        p.append(ax([(r - .01, x - .009), (r + .016, x - .009), (r + .016, x + .009), (r - .01, x + .009)], "Brass" if x in (-1.84, -2.38) else "Rim2"))
    # nozzle with petals
    p.append(ax([(.235, -3.02), (.262, -3.06), (.262, -3.30), (.225, -3.52), (.212, -3.52), (.235, -3.30), (.235, -3.05)], "Chrome"))
    if hero:
        for i in range(12):
            a = 2 * np.pi * i / 12
            p.append(box(-3.41, 0, .245, .20, .012, .010, "Metal").rot("y", -10, (-3.41, 0, .245)).rot("x", math.degrees(a)))
    p.append(ax([(0, -2.95), (.11, -2.98), (.085, -3.20), (.0, -3.42)], "Rim2"))
    p.append(ax([(0, -2.70), (.21, -2.70), (.21, -2.72), (0, -2.72)], "Glow"))
    # fan
    blades = 18 if hero else 9
    for i in range(blades):
        a = 360 * i / blades
        b = skin([[(-1.10 + dx, dy, r) for dx, dy in ((.028 * c + .004, .03 * s_ - .0), (.028 * c - .004, .03 * s_), (-.028 * c - .004, -.03 * s_), (-.028 * c + .004, -.03 * s_))] for r, c, s_ in ((.07, .9, .4), (.16, .6, .9), (.262, .35, 1.25))], "Chrome")
        p.append(b.rot("x", a))
    p.append(ax([(0, -1.0), (.03, -1.02), (.06, -1.06), (.08, -1.14), (0, -1.14)], "Gloss"))
    # plumbing and accessory box
    for k, (a0, a1) in enumerate(((40, 60), (120, 100), (200, 230), (300, 280))):
        q = []
        for x, a, r in ((-1.34, a0, .30), (-1.42, a0, .315), (-1.8, (a0 + a1) / 2, .30), (-2.2, a1, .315), (-2.5, a1, .29), (-2.56, a1, .24)):
            q.append((x, r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
        p.append(tube(bsp(q, 22 if hero else 8), .012, 8 if hero else 5, "Brass" if k % 2 else "Metal"))
    p.append(bevel(box(-1.66, 0, -.25, .34, .24, .12, "Rim2"), .015, 2))
    return join(*p).move(0, 0, EZ)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.010, .009, .012), "Paint2": (.06, .012, .035), "Head": (1, .93, .78), "Rim": (.75, .75, .77), "Interior": (.05, .028, .02), "Seat": (.10, .02, .03)}
    nu = (12, 80, 12) if hero else (5, 18, 5); ns, nc = (5, 6) if hero else (2, 2)
    zt = [(2.93, 1.005), (2.82, 1.04), (2.0, 1.065), (1.2, 1.085), (.6, 1.095), (-1.5, 1.095), (-2.6, 1.085), (-3.05, 1.07), (-3.22, 1.03)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(2.93, -3.22, [
        dict(y=0, z=[(a, b + .012) for a, b in zt], r=.5),
        dict(y=[(2.93, .34), (1, .42), (-3.22, .5)], z=ln(.012), r=.4),
        dict(y=[(2.93, .46), (1, .56), (0, .62), (-3.22, .60)], z=ln(.05), r=.3),
        dict(y=[(2.93, .84), (1, .875), (-2, .885), (-3.22, .85)], z=[(2.93, .945), (2.6, 1.0), (1.8, 1.005), (.8, 1.02), (-2, 1.03), (-3.22, .99)], r=.20),
        dict(y=[(2.93, .90), (1, .935), (-2, .945), (-3.22, .90)], z=[(2.93, .88), (1, .93), (-2, .935), (-3.22, .90)], r=.22),
        dict(y=[(2.93, .93), (1, .965), (-2, .975), (-3.22, .925)], z=.60, r=.4),
        dict(y=[(2.93, .91), (1, .945), (-2, .95), (-3.22, .90)], z=[(2.93, .36), (0, .33), (-3.22, .38)], r=.3),
        dict(y=[(2.93, .84), (1, .88), (-2, .88), (-3.22, .82)], z=[(2.93, .27), (0, .225), (-2, .235), (-3.22, .32)], r=.2),
        dict(y=0, z=[(2.93, .27), (0, .225), (-2, .235), (-3.22, .32)], r=.1)],
        front=dict(d=.16, p=5, prof=[(.2, .03), (.4, .0), (.8, .0), (.95, .03), (1.05, .07)], blend=.5),
        rear=dict(d=.18, p=5, prof=[(.3, .08), (.5, .0), (.8, .0), (1.05, .05)], blend=.5),
        flares=[dict(x=FX, z=.365, r=.415, a=.018, w=.07, zmax=.93, box=.4), dict(x=RX, z=.365, r=.415, a=.018, w=.07, zmax=.93, box=.4)],
        nu=nu, ns=ns, nc=nc)
    zr = [(1.02, 1.58), (.85, 1.655), (.4, 1.70), (-1.5, 1.725), (-2.7, 1.70), (-3.0, 1.66), (-3.12, 1.60)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(1.02, -3.12, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.02, .46), (-3.12, .46)], z=lr(.008), r=.5),
        dict(y=[(1.02, .68), (-1, .70), (-3.12, .67)], z=lr(.04), r=.26),
        dict(y=[(1.02, .735), (-1, .755), (-3.12, .725)], z=lr(.13), r=.26),
        dict(y=[(1.02, .845), (-1, .865), (-3.12, .835)], z=1.03, r=.2),
        dict(y=[(1.02, .845), (-1, .865), (-3.12, .835)], z=.85, r=.1), dict(y=0, z=.85, r=.1)],
        front=dict(d=.20, p=3.4, prof=[(.85, -.06), (1.05, .02), (1.3, .26), (1.6, .52), (1.72, .62)]),
        rear=dict(d=.18, p=4, prof=[(.85, .0), (1.08, .0), (1.5, .07), (1.7, .16)]),
        nu=(nu[0], 60 if hero else 14, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.74, 1.10, .05), (-.655, 1.60, .06), (.655, 1.60, .06), (.74, 1.10, .05)], 5)
    fd = rpoly([(.72, 1.115, .04), (.38, 1.565, .06), (-.26, 1.595, .04), (-.28, 1.115, .04)], 5)
    bay = rpoly([(-.66, 1.115, .05), (-.64, 1.61, .07), (-2.76, 1.605, .07), (-2.80, 1.115, .05)], 5)
    port = circle(0, EZ, .335, 48 if hero else 18)
    extra = groove(rpoly([(.86, 1.05), (.40, 1.612, .05), (-.305, 1.632, .03), (-.325, .9), (.86, .9)], 5), .006, "y", .64, 1.3) if hero else []
    extra.append(prism(port, "x", -4, -2.6, "Trim"))
    glasshouse(c, G, [(ws, "x", .3, 1.7, False), (fd, "y", .6, 1.3, True), (bay, "y", .6, 1.3, True)], extra=extra, frame=.020, frame_mat="Chrome")
    body = arches(B.solid(0, "Paint"), hero, [(FX, .365, .415), (RX, .365, .415)], .52)
    body = cut(body, bevel(box(.10, 0, .90, 1.55, 1.56, 1.10, "Interior"), .05, 2), bevel(box(-1.85, 0, 1.12, 2.30, 1.56, .52, "Curtain"), .04, 2), prism(port, "x", -4, -2.6, "Trim"))
    if hero:
        door = rpoly([(.86, .34, .05), (.90, .70, .1), (.86, 1.2), (-.34, 1.2), (-.34, .34, .05)], 5)
        below = prism(np.array([(-4, 0), (4, 0), (4, 1.13), (-4, 1.13)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, below) for g in groove(door, .007, "y", .82, 1.4)])
        body = cut(body, seam([(2.90, .455), (1.05, .60), (1.02, 0), (1.05, -.60), (2.90, -.455)], .007, "z", .6, 1.4, B), seam([(4, 0), (1.03, 0)], .005, "z", .6, 1.4, B))
        gate = ring_prism(rpoly([(-.72, .46, .04), (-.72, 1.3), (.72, 1.3), (.72, .46, .04)], 4), .007, "x", -4, -3.12, "Gap")
        body = cut(body, gate)
    c.add(body)
    # brass coachline and chrome waist/sill trims
    c.add2(B.sheet(-.0015, side(np.array([(-3.0, .868), (2.75, .868), (2.75, .874), (-3.0, .874)]), .5), mat="Brass"))
    c.add2(B.sheet(-.006, side(np.array([(-3.12, .985), (2.72, .955), (2.72, .967), (-3.12, .997)]), .5), mat="Chrome"),
           B.sheet(-.004, side(np.array([(-1.50, .25), (1.50, .25), (1.50, .285), (-1.50, .285)]), .5), mat="Chrome"))
    # radiator temple
    gx = 2.945
    shell = prism(rpoly([(-.325, .46, .02), (-.325, 1.02, .02), (0, 1.115, .03), (.325, 1.02, .02), (.325, .46, .02)], 4), "x", gx - .09, gx + .055, "Chrome")
    hole = prism(rpoly([(-.275, .50, .01), (-.275, .985, .01), (0, 1.06, .02), (.275, .985, .01), (.275, .50, .01)], 4), "x", gx + .01, gx + .2, "Gap")
    c.add(bevel(cut(shell, hole), .010, 3, 40))
    for y in np.linspace(-.252, .252, 19 if hero else 8):
        c.add(bevel(box(gx + .03, y, .74 + .035 * (1 - abs(y) / .27), .035, .011, .50 + .07 * (1 - abs(y) / .27), "Chrome"), .003, 1))
    # mascot: a winged urn
    m = [lathe([(0, 0), (.028, 0), (.012, .02), (.014, .035), (.034, .065), (.036, .09), (.022, .108), (.026, .116), (0, .135)], 20 if hero else 8, "z", "Chrome")]
    for s in (1, -1):
        w = prism(rpoly([(0, .055), (-.02, .10, .01), (-.13, .15, .01), (-.09, .09, .01), (-.10, .075, .01), (-.05, .06)], 3), "y", -.004, .004, "Chrome")
        m.append(w.rot("z", s * -14).move(0, s * .032, 0))
    c.add(join(*m).move(gx - .01, 0, 1.108))
    # lamps, bumpers
    for y, z, r in ((.52, .80, .088), (.735, .80, .088)):
        x = B.x_at(y, z)
        for s in (1, -1):
            c.add(cyl((x - .012, s * y, z), r + .014, .07, "x", 36 if hero else 12, "Chrome", r + .006), cyl((x + .022, s * y, z), r, .012, "x", 32 if hero else 12, "Head"), sphere((x + .024, s * y, z), r, 20 if hero else 8, "Lens", .28, 1, 1))
    for s in (1, -1):
        x = B.x_at(.66, .60)
        c.add(cyl((x + .006, s * .66, .60), .04, .03, "x", 20 if hero else 8, "Amber"))
    o = rpoly([(-.03, -.055, .02), (.03, -.055, .02), (.035, .055, .025), (-.03, .055, .02)], 4 if hero else 1)

    def blade(xs, z, w, sg):
        P = np.array([(xs + sg * (.0 - .16 * max(0, (abs(y) - .62) / (w - .62)) ** 2.2), y, z) for y in np.linspace(-w, w, 25 if hero else 9)])
        R = []
        for i, p in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); n = np.array([d[1], -d[0], 0]) * sg
            R.append(p + o[:, :1] * n + np.c_[np.zeros((len(o), 2)), o[:, 1]])
        return skin(R, "Chrome")
    c.add(blade(3.05, .445, .97, 1), blade(-3.33, .47, .95, -1))
    for s in (1, -1):
        for x in (3.075, -3.355):
            c.add(bevel(box(x, s * .43, .45 if x > 0 else .475, .06, .055, .22, "Chrome"), .02, 3))
    # tail lamps: tall slim lanterns
    tl = prism(rpoly([(.80, .62, .02), (.80, .93, .02), (1.1, .93, .02), (1.1, .62, .02)], 4), "x", -4, -3.02)
    c.add2(B.sheet(-.004, tl, mat="Tail"), B.sheet(-.003, prism(offset(rpoly([(.80, .62, .02), (.80, .93, .02), (1.1, .93, .02), (1.1, .62, .02)], 4), .012), "x", -4, -3.00), minus=[tl], mat="Chrome"))
    c.add2(B.sheet(-.007, prism(rpoly([(.80, .74), (.80, .79), (1.1, .79), (1.1, .74)], 2), "x", -4, -3.02), mat="Amber"))
    c.add(box(-3.245, 0, .62, .012, .50, .11, "Plate"))
    c.add(text("MORTIMER & DAUGHTERS", .045, .002, "Brass").rot("z", -90).move(-3.234, 0, .73))
    # nozzle surround
    c.add(lathe([(.325, -3.10), (.375, -3.13), (.38, -3.19), (.345, -3.20), (.325, -3.16)], 48 if hero else 16, "x", "Chrome").move(-.035, 0, EZ))
    # landau irons on the pillar between cab and bay
    if hero:
        for s in (1, -1):
            pts = []
            for t in np.linspace(0, 1, 26):
                x = -.36 - .20 * t; z = 1.16 + .40 * t + .03 * math.sin(t * 2 * np.pi)
                pts.append((x + .035 * math.sin(t * 2 * np.pi), s * (G.y_at(x, z) + .014), z))
            c.add(tube(pts, .010, 8, "Chrome"), sphere(pts[13], .022, 12, "Chrome"), sphere(pts[0], .018, 10, "Chrome"), sphere(pts[-1], .018, 10, "Chrome"))
    # roof ram intake feeding the engine, and the rail
    ri = skin([[(-.42, y, z) for y, z in rpoly([(-.40, 1.68), (-.36, 1.93, .07), (.36, 1.93, .07), (.40, 1.68)], 6)], [(-.62, y, z) for y, z in rpoly([(-.42, 1.68), (-.38, 1.95, .08), (.38, 1.95, .08), (.42, 1.68)], 6)],
               [(-1.2, y, z) for y, z in rpoly([(-.40, 1.68), (-.33, 1.90, .08), (.33, 1.90, .08), (.40, 1.68)], 6)], [(-2.1, y, z) for y, z in rpoly([(-.22, 1.68), (-.14, 1.735, .03), (.14, 1.735, .03), (.22, 1.68)], 6)]], "Paint")
    mo = rpoly([(-.355, 1.735, .03), (-.33, 1.905, .06), (.33, 1.905, .06), (.355, 1.735, .03)], 6)
    c.add(bevel(cut(ri, prism(mo, "x", -.62, 0, "Gap")), .006, 2, 50))
    c.add(ring_prism(offset(mo, .010), .022, "x", -.45, -.405, "Chrome"))
    for y in np.linspace(-.24, .24, 5 if hero else 3):
        c.add(box(-.50, y, 1.82, .05, .010, .165, "Chrome"))
    for s in (1, -1):
        c.add(tube(bsp([(-.85, s * .60, 1.69), (-.92, s * .60, 1.775), (-1.6, s * .60, 1.785), (-2.7, s * .59, 1.765), (-2.78, s * .59, 1.67)], 26 if hero else 9), .011, 8 if hero else 5, "Chrome"))
    # ---- the bay: bier, rollers, engine, curtains, floral tribute
    c.add(engine(hero))
    c.add(bevel(box(-1.95, 0, .885, 2.05, .80, .05, "Wood"), .01, 2))
    for s in (1, -1):
        c.add(tube([(-.98, s * .37, .93), (-2.0, s * .37, .93), (-2.95, s * .37, .93)], .012, 6, "Brass"))
        for x in (-1.45, -2.3):
            c.add(bevel(prism(rpoly([(x - .05, .90), (x - .03, 1.02, .02), (x + .03, 1.02, .02), (x + .05, .90)], 3), "y", s * .20 - .02, s * .20 + .02, "Brass"), .004, 1))
    if hero:
        for s in (1, -1):  # gathered curtains along the top of the bay glass
            P = []
            xs = np.linspace(-.72, -2.72, 121)
            for i, x in enumerate(xs):
                drop = .10 + .05 * abs(math.sin((x + .72) * np.pi / .5)); y = s * (.705 + .012 * math.sin(i * 1.3))
                P.append([(x, y, 1.60), (x, y + .004, 1.60), (x, y + .004 + s * .02, 1.60 - drop), (x, y + s * .02, 1.60 - drop)])
            c.add(skin(P, "Curtain"))
            t = text("V-MAX", .27, .035, "White", bold=.012); t = t.rot("z", 180) if s > 0 else t
            c.add(t.move(-1.72, s * .60, 1.225))
            for k in range(7):
                c.add(sphere((-1.12 - k * .20, s * .60, 1.09), .05, 8, "Accent" if k % 2 else "Curtain"))
        for s0, s1 in ((-.62, .0), (.06, .66)):
            c.add(tube([(G.x_at(y, 1.115 + .018 * k) + .012, y, 1.115 + .018 * k) for k, y in enumerate(np.linspace(s0, s1, 7))], .006, 6, "Chrome"))
        c.add2(bevel(box(-.22, .955, .80, .16, .025, .03, "Chrome"), .008, 2))
    c.add2(pt.mirror_stalk(.70, .98, 1.17, .07, .17, .12, (.72, .86, 1.07), "Chrome", hero, .03))
    c.add(box(-.1, 0, .26, 5.0, 1.4, .06, "Liner"))
    interior(c, .02, .66, .60, rhd=True, seat_mat="Seat", w=.38, dash_x=.66, dash_z=1.06, dash_len=.30)
    ty = dict(letters=None)
    wk = dict(rim_r=.205, rim_kw=dict(style="round", n=12, dish=.02, center=.0, lip=.016, bolts=0, mat="Paint", spoke_w=.55), tyre_kw=ty)
    c.wheels(dict(R=.365, W=.215, **wk), dict(R=.365, W=.245, **wk))
    for tag, W in (("F", .215), ("R", .245)):  # whitewalls and chrome moon caps
        n = 64 if hero else 20
        c.add(lathe([(.232, W / 2 - .004), (.298, W / 2 + .0125), (.298, W / 2 + .003), (.232, W / 2 - .012)], n, "y", "White"),
              lathe([(0, W / 2 + .022), (.05, W / 2 + .018), (.10, W / 2 + .004), (.125, W / 2 - .02), (.115, W / 2 - .028), (0, W / 2 - .02)], n // 2 * 2, "y", "Chrome"), node="wheel_" + tag)
    return c
