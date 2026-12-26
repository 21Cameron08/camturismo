"""Vossberg Keiler S '85: short wheelbase Group B box with blistered arches, turbofans and a barn-door wing."""
from kit.car import *
from kit import parts as pt

WB = 2.22
FX, RX = WB / 2, -WB / 2
# the trim of the windscreen pillars as the driver sees it, a little inside the skin, a strip along each window. The game draws it in the driver's view only
PILLAR = [[[0.453, 0.671, 0.951], [0.395, 0.654, 1.004], [0.335, 0.638, 1.054], [0.274, 0.622, 1.103], [0.212, 0.606, 1.149], [0.147, 0.59, 1.192], [0.082, 0.576, 1.233], [0.014, 0.561, 1.272], [-0.055, 0.547, 1.309]], [[0.398, 0.71, 0.938], [0.348, 0.692, 0.992], [0.297, 0.672, 1.043], [0.245, 0.652, 1.093], [0.192, 0.63, 1.14], [0.139, 0.607, 1.186], [0.084, 0.582, 1.229], [0.029, 0.556, 1.271], [-0.027, 0.529, 1.311]]]
META = dict(id="keiler", len=4.24, w=1.90, h=1.36, mid=-.06, wb=WB,
            axles=[dict(x=FX, y=.785, r=.318, w=.245, kit="F", steer=True), dict(x=RX, y=.785, r=.318, w=.245, kit="R")],
            exhaust=[[-2.18, .50, .27]], head=[[1.98, .64, .66]], tail=[[-2.12, .62, .74]], eye=[-.28, .36, 1.12], inside=[dict(m="Interior", r=0.017, p=[[x, s * y, z] for x, y, z in q]) for q in PILLAR for s in (1, -1)])


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.80, .80, .77), "Paint2": (.02, .09, .055), "Accent": (.86, .42, .02), "Caliper": (.86, .42, .02)}
    nu = (12, 80, 12) if hero else (5, 26, 5); ns, nc = (5, 6) if hero else (2, 2)
    zt = [(2.02, .765), (1.93, .81), (1.5, .845), (1.0, .88), (.6, .915), (-.8, .93), (-1.5, .955), (-1.95, .96), (-2.16, .935)]
    ln = lambda dy: [(a, b - dy) for a, b in zt]
    B = Loft(2.02, -2.16, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.02, .5), (-2.16, .5)], z=ln(.004), r=.5),
        dict(y=[(2.02, .775), (1, .80), (-1, .805), (-2.16, .775)], z=ln(.022), r=.16),
        dict(y=[(2.02, .82), (1, .842), (-1, .848), (-2.16, .815)], z=ln(.115), r=.16),
        dict(y=[(2.02, .83), (1, .852), (-1, .858), (-2.16, .825)], z=.52, r=.35),
        dict(y=[(2.02, .82), (1, .845), (-1, .848), (-2.16, .815)], z=[(2.02, .28), (-1, .28), (-2.16, .33)], r=.3),
        dict(y=[(2.02, .77), (1, .80), (-1, .80), (-2.16, .74)], z=[(2.02, .165), (0, .175), (-1.4, .185), (-2.16, .27)], r=.2),
        dict(y=0, z=[(2.02, .165), (0, .175), (-1.4, .185), (-2.16, .27)], r=.1)],
        front=dict(d=.17, p=5.5, prof=[(.1, .0), (.3, .0), (.5, .02), (.6, .05), (.78, .075), (.9, .13)], blend=.6),
        rear=dict(d=.17, p=6, prof=[(.2, .10), (.35, .0), (.55, .0), (.75, .03), (1.0, .06)], blend=.5),
        nu=nu, ns=ns, nc=nc)
    zr = [(.62, 1.25), (.45, 1.32), (.1, 1.355), (-.6, 1.36), (-1.1, 1.335), (-1.72, 1.20)]
    G = Loft(.68, -1.74, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.68, .42), (-1.74, .42)], z=[(a, b - .006) for a, b in zr], r=.5),
        dict(y=[(.68, .60), (-.4, .605), (-1.74, .585)], z=[(a, b - .03) for a, b in zr], r=.3),
        dict(y=[(.68, .645), (-.4, .65), (-1.74, .63)], z=[(a, b - .105) for a, b in zr], r=.3),
        dict(y=[(.68, .765), (-.4, .77), (-1.74, .745)], z=.875, r=.2),
        dict(y=[(.68, .765), (-.4, .77), (-1.74, .745)], z=.66, r=.1), dict(y=0, z=.66, r=.1)],
        front=dict(d=.18, p=3.4, prof=[(.6, -.10), (.88, .02), (1.05, .24), (1.30, .56), (1.38, .66)]),
        rear=dict(d=.18, p=4, prof=[(.6, -.02), (.93, .0), (1.0, .06), (1.25, .42), (1.36, .60)]),
        nu=(nu[0], 30 if hero else 10, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.68, .905, .04), (-.575, 1.275, .05), (.575, 1.275, .05), (.68, .905, .04)], 5)
    rw = rpoly([(-.61, .99, .05), (-.53, 1.262, .05), (.53, 1.262, .05), (.61, .99, .05)], 5)
    dw = rpoly([(.40, .925, .03), (.09, 1.255, .05), (-.60, 1.268, .03), (-.63, .935, .03)], 5)
    qw = rpoly([(-.70, .937, .03), (-.67, 1.266, .03), (-1.02, 1.252, .05), (-1.22, .965, .05)], 5)
    extra = groove(rpoly([(.50, .88), (.12, 1.297, .05), (-.63, 1.307, .03), (-.665, .80), (.5, .80)], 5), .006, "y", .58, 1.2) if hero else []
    if hero:
        for k in range(5):
            l = prism(rpoly([(-1.30, .955 + k * .045, .006), (-1.285, .975 + k * .045, .006), (-1.17 , .975 + k * .045, .006), (-1.16, .955 + k * .045, .006)], 2), "y", .55, 1.2, "Gap").move(-.09 + .0 * k, 0, 0)
            l = cut(l, G.solid(.014, "Gap")); extra += [l, l.flipy()]
    glasshouse(c, G, [(ws, "x", -.1, 1.5, False), (rw, "x", -2.4, -1.0, False), (dw, "y", .52, 1.2, True), (qw, "y", .52, 1.2, True)], extra=extra, frame=.018)
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, .318, .375), (RX, .318, .375)])
    body = cut(body, bevel(box(-.40, 0, .80, 1.75, 1.42, .98, "Interior"), .05, 2))
    c.add2(flare(B, FX, .318, .375, .088, .175, .20, hero), flare(B, RX, .318, .375, .096, .20, .205, hero))
    if hero:
        door = rpoly([(.50, .27, .05), (.56, .55, .08), (.55, .85, .02), (.5, 1.1), (-.69, 1.1), (-.69, .55, .06), (-.62, .27, .05)], 5)
        below = prism(np.array([(-3, 0), (3, 0), (3, 1.0), (-3, 1.0)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, below) for g in groove(door, .007, "y", .74, 1.4)])
        body = cut(body, *groove(rpoly([(1.90, -.755, .03), (.70, -.76, .03), (.70, .76, .03), (1.90, .755, .03)], 4), .007, "z", .70, 1.3, False))
        body = cut(body, inter(ring_prism(rpoly([(-1.80, -.70, .03), (-3, -.70), (-3, .70), (-1.80, .70, .03)], 4), .007, "z", .80, 1.3, "Gap"), prism(np.array([(-3, .8), (3, .8), (3, 2), (-3, 2)]), "y", -2, 2, "Gap")))
        body = cut(body, seam([(1.485, .455), (3, .455)], .007, "y", -2, 2, B), seam([(-1.49, .50), (-3, .50)], .007, "y", -2, 2, B))
    # bonnet: twin extractor vents with slats
    for s in (1, -1):
        v = prism(rpoly([(1.52, s * .22, .03), (1.52, s * .60, .03), (1.22, s * .56, .03), (1.22, s * .22, .03)], 4), "z", .7, 1.3)
        body = cut(body, B.pocket(v, .06, "Trim", "Gap"))
        for k in range(5 if hero else 3):
            x = 1.25 + k * (.058 if hero else .1)
            c.add(bevel(box(0, 0, 0, .05, .345, .006, "Trim"), .002, 1).rot("y", 28).move(x + .02, s * .40, B.z_at(x + .02, .40) - .012))
    # face: black band, square lamps, four amber driving lamps
    cave = prism(rpoly([(-.775, .565, .02), (-.775, .745, .02), (.775, .745, .02), (.775, .565, .02)], 4), "x", 1.6, 3)
    body = cut(body, B.pocket(cave, .07, "Gloss", "Mesh"))
    for s in (1, -1):
        sq = prism(rpoly([(s * .56, .583, .012), (s * .56, .728, .012), (s * .755, .728, .012), (s * .755, .583, .012)], 3), "x", 1.6, 3)
        c.add(B.sheet(.030, sq, mat="Head"), B.sheet(.012, sq, mat="Lens"))
        c.add(B.sheet(.012, prism(rpoly([(s * .548, .571, .016), (s * .548, .740, .016), (s * .767, .740, .016), (s * .767, .571, .016)], 3), "x", 1.6, 3), minus=[sq], mat="Trim"))
    for y in (.13, .37):
        x = B.x_at(y, .655)
        for s in (1, -1):
            c.add(cyl((x - .005, s * y, .655), .094, .07, "x", 32 if hero else 12, "Trim"), cyl((x + .028, s * y, .655), .083, .012, "x", 28 if hero else 12, "Chrome"),
                  sphere((x + .030, s * y, .655), .080, 20 if hero else 10, "Amber", .22, 1, 1))
    if hero:  # Vossberg mark: a tusked V
        c.add(prism(rpoly([(-.045, .69), (-.028, .69), (0, .635), (.028, .69), (.045, .69), (.008, .612), (-.008, .612)], 1), "x", 0, .008, "Accent").move(B.x_at(0, .65) + .002, 0, .0))
    # bumper openings
    mid = prism(rpoly([(-.36, .225, .02), (-.36, .40, .02), (.36, .40, .02), (.36, .225, .02)], 4), "x", 1.5, 3)
    d1 = prism(rpoly([(.42, .225, .02), (.42, .40, .02), (.60, .40, .02), (.60, .225, .02)], 4), "x", 1.5, 3)
    d2 = prism(rpoly([(.64, .225, .02), (.64, .40, .02), (.765, .40, .02), (.765, .225, .02)], 4), "x", 1.5, 3)
    ia = prism(rpoly([(.60, .472, .01), (.60, .528, .01), (.95, .528, .01), (.95, .472, .01)], 3), "x", 1.72, 3)
    body = cut(body, B.pocket(mid, .10, "Trim", "Mesh"), *[B.pocket(q, .10, "Trim", "Gap") for d in (d1, d2) for q in (d, d.flipy())],
               B.pocket(ia, .02, "Trim", "Trim"), B.pocket(ia.flipy(), .02, "Trim", "Trim"))
    c.add2(B.sheet(.005, ia, mat="Amber"))
    # tail: wide black panel, square lamps, radiator grille below
    tp = prism(rpoly([(-.775, .655, .02), (-.775, .83, .02), (.775, .83, .02), (.775, .655, .02)], 4), "x", -3.2, -1.9)
    rg = prism(rpoly([(-.62, .36, .02), (-.62, .475, .02), (.62, .475, .02), (.62, .36, .02)], 4), "x", -3.2, -1.9)
    body = cut(body, B.pocket(tp, .03, "Gloss", "Trim"), B.pocket(rg, .07, "Trim", "Mesh"))
    sq = lambda a, b, z0=.668, z1=.817: prism(rpoly([(a, z0, .01), (a, z1, .01), (b, z1, .01), (b, z0, .01)], 3), "x", -3.2, -1.9)
    c.add2(B.sheet(.008, sq(.60, .765), mat="Tail"), B.sheet(.008, sq(.50, .59, .748), mat="Amber"), B.sheet(.008, sq(.50, .59, .668, .738), mat="Reverse"), B.sheet(.008, sq(.36, .49), mat="Tail"))
    rx = B.x_at(0, .74, False)
    c.add(box(rx + .018, 0, .742, .012, .34, .115, "Plate"))
    c.add(text("VOSSBERG", .06, .002, "Trim").rot("z", -90).move(B.x_at(.45, .885, False) - .003, .47, .885), text("Keiler S", .06, .002, "Trim").rot("z", -90).move(B.x_at(-.45, .885, False) - .003, -.50, .885))
    # rear haunch intakes
    hi_ = side(rpoly([(-.655, .40, .02), (-.655, .66, .02), (-.715, .69, .02), (-.735, .40, .02)], 4), .6)
    # two-tone sills and bumpers
    lowr = prism(np.array([(-3, -.1), (3, -.1), (3, .20), (-3, .20)]), "y", -2, 2)
    a, b = split(body, lowr, to="Trim"); c.add(a, b)
    # sill board, splitter, winglets
    c.add2(bevel(prism(rpoly([(.74, .80), (.70, .925, .03), (-.70, .930, .03), (-.74, .80)], 4), "z", .15, .195, "Trim"), .008, 2))
    c.add(bevel(prism(rpoly([(2.10, -.62, .10), (2.0, -.87, .05), (1.52, -.92, .02), (1.52, .92, .02), (2.0, .87, .05), (2.10, .62, .10)], 6), "z", .118, .155, "Trim"), .008, 2))
    for s in (1, -1):
        c.add(bevel(prism(rpoly([(1.98, .15), (1.98, .30, .03), (1.55, .33, .03), (1.55, .15)], 4), "y", s * .895 - .008, s * .895 + .008, "Trim"), .003, 1))
    # wing: tall, two element, braced to the boot
    w1 = pt.wing(-1.72, 1.185, .84, .34, .10, 10, "Paint2", [(.06, -.215), (.06, .085), (-.46, .13), (-.46, -.215)], hero=hero, camber=.06, plate_mat="Paint2")
    w2 = pt.wing(-2.02, 1.252, .84, .13, .10, 26, "Accent", None, hero=hero)
    c.add(w1, w2)
    for s in (1, -1):
        c.add(bevel(prism(rpoly([(-1.78, .93), (-1.74, 1.17), (-1.93, 1.18), (-2.02, .93)], 2), "y", s * .40 - .009, s * .40 + .009, "Trim"), .003, 1))
    # roof scoop, mirrors, flaps, pipe
    rs = skin([[(.07, y, z) for y, z in rpoly([(-.17, 1.33), (-.15, 1.415, .02), (.15, 1.415, .02), (.17, 1.33)], 4)], [(-.18, y, z) for y, z in rpoly([(-.18, 1.33), (-.16, 1.42, .03), (.16, 1.42, .03), (.18, 1.33)], 4)],
               [(-.72, y, z) for y, z in rpoly([(-.12, 1.33), (-.10, 1.365, .02), (.10, 1.365, .02), (.12, 1.33)], 4)]], "Paint2")
    c.add(bevel(cut(rs, prism(rpoly([(-.14, 1.362, .01), (-.13, 1.402, .01), (.13, 1.402, .01), (.14, 1.362, .01)], 3), "x", -.03, .4, "Gap")), .004, 1, 50))
    c.add2(pt.mirror_stalk(.36, .90, .985, .085, .17, .105, (.40, .76, .90), "Paint2", hero))
    for x in (FX - .47, RX - .455):
        c.add2(box(x, .84, .235, .008, .24, .30, "Accent"))
    c.add(pt.exhaust(-2.13, .50, .235, .046, .20, "Metal", hero))
    if hero:
        c.add2(bevel(box(-.53, .865, .775, .15, .02, .03, "Trim"), .006, 2))
        for s0, s1 in ((-.54, .0), (.06, .58)):
            c.add(tube([(G.x_at(y, .925 + .018 * k) + .012, y, .925 + .018 * k) for k, y in enumerate(np.linspace(s0, s1, 7))], .006, 6, "Trim"))
        c.add(tube([(1.965, -.25, .175), (2.06, -.25, .185), (2.10, -.25, .22), (2.06, -.25, .255), (1.965, -.25, .25)], .012, 8, "Accent"))
        # roll cage
        for s in (1, -1):
            c.add(tube(bsp([(-.72, s * .60, .5), (-.72, s * .62, .95), (-.72, s * .54, 1.33), (-.72, 0, 1.31)], 16), .02, 8, "White"), tube([(-.72, s * .54, 1.24), (-1.5, s * .52, .80)], .02, 8, "White"))
    c.add(box(0, 0, .21, 3.0, 1.2, .06, "Liner"))
    interior(c, -.36, .50, .52, seat_mat="Interior", w=.35, dash_x=.26, dash_z=.89, dash_len=.30)
    c.wheels(dict(R=.318, W=.245, rim_r=.222, rim_kw=dict(style="turbo", n=14, dish=-.004, center=-.006, lip=.012, bolts=5, mat="White", cap="Accent"), tyre_kw=dict(letters=None)))
    return c
