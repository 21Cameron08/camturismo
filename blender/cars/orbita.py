"""Kometa Orbita 1.8 T '03: a family saloon and the taxi of half a republic. The engine is at the back, in case anybody wishes to look up."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.63
FX, RX = 1.36, -1.27
R = .322
META = dict(id="orbita", len=4.46, w=1.78, h=1.52, mid=0, wb=WB,
            axles=[dict(x=FX, y=.738, r=R, w=.215, kit="F", steer=True), dict(x=RX, y=.748, r=R, w=.215, kit="R")],
            exhaust=[[-2.24, .50, .270], [-2.24, -.50, .270]], head=[[2.02, .620, .660], [2.18, 0, .575]], tail=[[-2.12, .660, .835]], eye=[.06, .36, 1.14], rhd=False, popup=False, hood=[1.06, 1.17])


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.030, .085, .30), "Paint2": (.030, .085, .30), "Seat": (.10, .10, .11), "Accent": (.80, .62, .28), "Rim": (.60, .61, .63), "Trim": (.018, .018, .02)}
    nu = (18, 82, 16) if hero else (6, 18, 5); ns, nc = (6, 8) if hero else (2, 3)
    zt = [(2.22, .640), (2.12, .715), (1.90, .795), (1.55, .872), (1.18, .940), (.90, .985), (.40, .985), (-.70, .990), (-1.30, 1.015), (-1.75, 1.030), (-2.08, 1.005), (-2.22, .930)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(2.22, -2.22, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.22, .36), (1.2, .44), (-2.22, .42)], z=ln(.010), r=.45),
        dict(y=[(2.22, .580), (1.6, .690), (.9, .752), (-1.2, .770), (-2.22, .610)], z=ln(.050), r=.38),
        dict(y=[(2.22, .690), (1.6, .798), (.9, .838), (-.5, .842), (-1.3, .856), (-2.22, .715)], z=ln(.160), r=.38),
        dict(y=[(2.22, .738), (1.6, .842), (.9, .864), (-.5, .866), (-1.3, .878), (-2.22, .770)], z=[(2.22, .52), (1, .600), (-1.2, .620), (-2.22, .620)], r=.42),
        dict(y=[(2.22, .735), (1.6, .832), (.6, .846), (-1.2, .858), (-2.22, .775)], z=[(2.22, .34), (0, .33), (-2.22, .37)], r=.34),
        dict(y=[(2.22, .65), (1.5, .775), (0, .79), (-1.3, .79), (-2.22, .68)], z=[(2.22, .195), (0, .195), (-1.4, .205), (-2.22, .255)], r=.22),
        dict(y=0, z=[(2.22, .195), (0, .195), (-1.4, .205), (-2.22, .255)], r=.1)],
        front=dict(d=.40, p=2.9, prof=[(.15, .06), (.28, .0), (.46, .0), (.60, .040), (.80, .17)], blend=.55),
        rear=dict(d=.30, p=3.3, prof=[(.2, .11), (.36, .012), (.52, .0), (.70, .030), (.90, .058), (1.04, .10)], blend=.45), nu=nu, ns=ns, nc=nc)
    zr = [(.60, 1.372), (.34, 1.422), (-.02, 1.448), (-.45, 1.446), (-.85, 1.408), (-1.15, 1.350), (-1.40, 1.285)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(1.24, -1.78, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.24, .40), (-.3, .43), (-1.78, .38)], z=lr(.012), r=.45),
        dict(y=[(1.24, .548), (-.3, .580), (-1.78, .520)], z=lr(.048), r=.34),
        dict(y=[(1.24, .592), (-.3, .626), (-1.78, .566)], z=lr(.125), r=.32),
        dict(y=[(1.24, .762), (-.3, .796), (-1.78, .735)], z=.970, r=.2),
        dict(y=[(1.24, .762), (-.3, .796), (-1.78, .735)], z=.77, r=.1), dict(y=0, z=.77, r=.1)],
        front=dict(d=.24, p=3.6, prof=[(.74, -.14), (.97, .02), (1.10, .240), (1.36, .690), (1.46, .88)]),
        rear=dict(d=.26, p=3.4, prof=[(.74, .0), (.99, .0), (1.10, .200), (1.33, .610), (1.46, .87)]),
        nu=(nu[0], 46 if hero else 11, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.660, 1.015, .08), (-.530, 1.335, .11), (.530, 1.335, .11), (.660, 1.015, .08)], 6)
    rw = rpoly([(-.590, 1.055, .09), (-.480, 1.300, .10), (.480, 1.300, .10), (.590, 1.055, .09)], 6)
    w1 = rpoly([(.735, 1.030, .03), (.262, 1.322, .14), (-.216, 1.350, .025), (-.238, 1.030, .025)], 6)
    w2 = rpoly([(-.310, 1.030, .025), (-.290, 1.350, .025), (-.735, 1.302, .15), (-1.075, 1.060, .075)], 6)
    d1 = rpoly([(.790, .29, .07), (.870, .80, .06), (.800, 1.000, .05), (.292, 1.346, .16), (-.251, 1.374, .02), (-.274, .29, .05)], 6)
    d2 = rpoly([(-.274, .29, .05), (-.251, 1.374, .02), (-.750, 1.326, .16), (-1.140, 1.050, .08), (-1.135, .86, .06), (-.965, .66, .15), (-.880, .29, .07)], 6)
    hi_, lo_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.965, 2), (0, .985)))
    extra = [inter(g, hi_) for g in groove(d1, .0055, "y", .46, 1.3) + groove(d2, .0055, "y", .46, 1.3)] if hero else []
    glasshouse(c, G, [(ws, "x", .36, 2.0, False), (rw, "x", -3, -1.02, False), (w1, "y", .44, 1.3, True), (w2, "y", .44, 1.3, True)], extra=extra, frame=.013)
    q = prism(np.array([(-.236, 1.033), (-.215, 1.347), (-.291, 1.347), (-.312, 1.033)]), "y", .44, 1.3); c.add2(G.sheet(-.0012, q, mat="Trim"))
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, .372), (RX, R, .372)], inner=.50)
    body = cut(body, bevel(box(-.28, 0, .94, 2.36, 1.38, 1.10, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(d1, .006, "y", .72, 1.4) + groove(d2, .006, "y", .72, 1.4)])
        up = lambda z, x0, x1: prism(np.array([(x0, z), (x1, z), (x1, 2), (x0, 2)]), "y", -2, 2, "Gap")
        body = cut(body, seam(bsp([(1.300, .700), (1.55, .672), (1.85, .560), (2.02, .420), (2.075, .20), (2.08, 0), (2.075, -.20), (2.02, -.420), (1.85, -.560), (1.55, -.672), (1.300, -.700)], 60), .006, "z", .55, 1.4, B, .014))
        body = cut(body, inter(ring_prism(rpoly([(-3.2, -.500), (-1.770, -.640, .08), (-1.770, .640, .08), (-3.2, .500)], 5), .006, "z", .45, 1.3, "Gap"), up(.690, -3.4, -1)))
        body = cut(body, inter(ring_prism(rpoly([(-.525, .690), (-.525, 1.6), (.525, 1.6), (.525, .690)], 2), .006, "x", -3, -1.9, "Gap"), prism(np.array([(-3, .6), (-1, .6), (-1, .72), (-3, .72)]), "y", -.52, .52, "Gap")))
    # ---- lamps: one piece of glass from the nose back over the wing, two round units and an indicator inside
    lo = lambda s, e=0: offset(rpoly([(s * .395, .566, .03), (s * .430, .650, .03), (s * .700, .742, .07), (s * .860, .770, .02), (s * .860, .640, .02), (s * .700, .574, .05)], 6), e)
    cl = lambda x: prism(np.array([(x, 0), (4, 0), (4, 2), (x, 2)]), "y", -2, 2)
    for s in (1, -1):
        body = cut(body, B.pocket(inter(prism(lo(s), "x", 1, 4), cl(1.66)), .055, "Chrome", "Trim"))
        c.add(B.sheet(.0015, prism(lo(s), "x", 1, 4), cl(1.66), mat="Glass"))
        for y, z, r, m in ((.505, .620, .045, "Head"), (.620, .652, .053, "Head"), (.728, .690, .034, "Amber")):
            x = B.x_at(y, z) - .036 - (.03 if y > .6 else 0) - (.03 if y > .7 else 0); c.add(lathe([(0, -.05), (r * .6, -.045), (r, -.005), (r + .007, .002), (r + .004, .008), (r - .004, .0), (0, -.012)], 28 if hero else 10, "x", "Chrome").move(x, s * y, z), sphere((x - .006, s * y, z), r * .86, 16 if hero else 7, m, .32, 1, 1))
    # ---- the third lamp, small, where a badge would be; a slot to each side of it; the big mouth below
    xn = B.x_at(0, .580)
    for s in (1, -1):
        o = rpoly([(s * .085, .545, .018), (s * .085, .618, .02), (s * .335, .606, .02), (s * .330, .553, .018)], 4); body = cut(body, panel_x(B, o, .04, "Trim", "Mesh")); c.add(on_x(B, offset(o, .007), -.0025, "Chrome", minus=offset(o, .0005)))
        fg = circle(s * .630, .330, .050, 32 if hero else 12); body = cut(body, panel_x(B, fg, .030, "Trim", "Trim")); xf = B.x_at(.630, .330); c.add(cyl((xf - .034, s * .630, .330), .040, .010, "x", 24 if hero else 10, "Head"), on_x(B, offset(fg, -.004), .006, "Glass"))
    body = cut(body, panel_x(B, circle(0, .582, .050, 36 if hero else 12), .045, "Trim", "Trim")); c.add(round_lamp(.043, hero, "Chrome", "Head", .34, .010, .05).move(xn + .006, 0, .582))
    mo = rpoly([(-.470, .275, .03), (-.500, .385, .04), (.500, .385, .04), (.470, .275, .03)], 5); body = cut(body, panel_x(B, mo, .06, "Trim", "Mesh"))
    for z in (.310, .345):
        c.add(tube([(B.x_at(y, z) - .020, y, z) for y in np.linspace(-.47, .47, 15 if hero else 5)], .007, 6 if hero else 3, "Trim"))
    c.add(plate(B.x_at(0, .455) + .010, .455, True, .50, .108))
    # rub strips, front, rear and along the doors; a black lip under the nose
    for fr, z, xa in ((True, .492, 1.74), (False, .520, -1.66)):
        P, N = end_path(B, z, xa, fr, 81 if hero else 25)
        for s in (1, -1):
            k = P[:, 1] * s > .300; c.add(band((P[k], N[k]), rpoly([(-.004, z - .019), (.007, z - .017, .004), (.007, z + .017, .004), (-.004, z + .019)], 3), "Trim"))
    c.add2(flank(B, .930, -.830, rpoly([(-.006, .474), (.010, .478, .004), (.010, .518, .004), (-.006, .522)], 3), .498, "Trim", 24, hero))
    P = end_path(B, .235, 1.80, True, 45 if hero else 13); c.add(band(P, rpoly([(-.03, .245), (.004, .242, .004), (.012, .180, .006), (-.03, .176)], 3), "Trim"))
    c.add2(bevel(prism(rpoly([(.955, .190, .01), (.955, .250, .01), (-.865, .250, .01), (-.865, .190, .01)], 2), "y", .78, .842, "Trim"), .010, 2))
    # ---- tail
    clip = lambda e=0: prism(np.array([(-4, 0), (-1.925 - e, 0), (-1.965 - e, 2), (-4, 2)]), "y", -2, 2)
    to = lambda s, e=0: offset(rpoly([(s * .545, .735, .02), (s * .530, .925, .04), (s * .95, .960, .02), (s * .95, .735, .02)], 5), e)
    for s in (1, -1):
        body = cut(body, B.pocket(inter(prism(to(s), "x", -4, -1.5), clip()), .010, "Trim", "Trim"))
        c.add(B.sheet(.0005, prism(to(s, -.004), "x", -4, -1.5), clip(.004), minus=[prism(np.array([(s * .3, .812), (s * 1.2, .812), (s * 1.2, .856), (s * .3, .856)]), "x", -4.1, -1.4)], mat="Tail"))
        for y0, y1, m in ((.4, .650, "Reverse"), (.656, 1.0, "Amber")):
            c.add(B.sheet(.0005, prism(rect(y0, y1, .816, .852, .001, s), "x", -4, -1.5), inter(prism(to(s, -.004), "x", -4.1, -1.4), clip(.004)), mat=m))
    pk = rect(-.310, .310, .740, .880, .03); body = cut(body, panel_x(B, pk, .020, "Paint", "Paint", False))
    # the engine cover: a dark grille let into the deck behind the back window
    dk = rpoly([(-1.800, -.460, .04), (-1.800, .460, .04), (-1.985, .430, .04), (-1.985, -.430, .04)], 5); body = cut(body, B.pocket(prism(dk, "z", .8, 1.4), .014, "Trim", "Mesh"))
    for x in np.linspace(-1.825, -1.960, 6 if hero else 4):
        c.add(tube([(x, y, B.z_at(x, y) - .003) for y in np.linspace(-.436, .436, 11 if hero else 4)], .0075, 6 if hero else 4, "Trim"))
    c.add(body)
    ys = np.linspace(-.660, .660, 25 if hero else 7); lip = []
    for y in ys:
        k = 1 - (abs(y) / .665) ** 6; x = B.x_at(y * .97, .960, False); z = B.z_at(min(x + .10, -1.9), y * .97)
        lip.append([(x + .100, y, z - .008), (x + .060, y, z + .001 + .005 * k), (x + .005, y, z + .002 + .020 * k), (x - .020, y, z - .004 + .020 * k), (x - .012, y, z - .014 + .008 * k), (x + .030, y, z - .030)])
    c.add(skin(lip, "Paint"))
    c.add(plate(B.x_at(0, .812, False) + .010, .808, False, .52, .112), bevel(box(B.x_at(0, .890, False) - .006, 0, .892, .030, .56, .018, "Chrome"), .005, 1))
    c.add(script(B, "KOMETA", .038, .420, .712, bold=.0025), script(B, "Orbita", .046, -.390, .714, bold=.0012))
    if hero:
        for x in (-.105, -.930):
            y = B.y_at(x, .905); c.add2(bevel(box(x, y + .012, .905, .175, .020, .034, "Paint"), .009, 3), box(x, y + .001, .902, .120, .008, .050, "Trim", 0))
        xw = lambda y, z: G.x_at(y, z) + .013
        for a, b in ((.56, -.02), (-.02, -.56)):
            q_ = np.linspace(a, b, 9); c.add(tube([(xw(y, 1.026 + .020 * k / 8), y, 1.026 + .020 * k / 8) for k, y in enumerate(q_)], .0060, 6, "Trim"), tube([(1.200, a, .975), (xw(a - .20, 1.035) + .006, a - .20, 1.034)], .0070, 6, "Trim"))
        fl = ring_prism(circle(1.02, .86, .075, 40), .005, "y", -1.4, -.6, "Gap"); L = c.nodes["body"]["parts"]; i = [k for k, p in enumerate(L) if p is body][0]; L[i] = cut(body, fl)
    # the fin. Every Kometa has one. This one holds the aerial
    fin = [(-.90, .0), (-.945, .022), (-1.010, .058), (-1.040, .066), (-1.052, .058), (-1.058, .010), (-1.060, -.010), (-.90, -.010)]
    c.add(bevel(prism(rpoly([(*p, .004) for p in fin], 2), "y", -.013, .013, "Paint").move(0, 0, G.z_at(-1.03, 0) + .003), .008, 3))
    m = [bevel(box(0, 0, 0, .125, .215, .130, "Paint"), .038, 4, 30)]; k = m[0].V[:, 0] > 0; m[0].V[k, 1] *= .86; m[0].V[k, 2] *= .80
    c.add2(m[0].move(.640, .945, 1.065), box(.576, .945, 1.065, .004, .170, .092, "Chrome", 0), tube([(.655, .865, 1.030), (.690, .800, 1.020), (.705, .770, 1.020)], .020, 8 if hero else 5, "Trim"))
    for s in (1, -1):
        c.add(tailpipe(-2.17, s * .50, .272, .033, .15, "Chrome", hero, .4))
    c.add(box(-.02, 0, .225, 3.5, 1.28, .05, "Liner"))
    # ---- cabin
    interior(c, .06, .60, .69, seat_mat="Seat", w=.36, dash_x=.74, dash_z=.990, dash_len=.40)
    c.add(rear_seat(-.76, .66, .62, back=.46, heads=(.34, 0, -.34), hero=hero), box(-1.36, 0, .955, .56, 1.18, .022, "Interior"))
    c.wheels(dict(R=R, W=.215, rim_r=.222, rim_kw=dict(style="five", n=5, dish=.030, center=-.004, lip=.012, bolts=5, mat="Rim", barrel="Rim2", spoke_w=.80), tyre_kw=dict(letters=None)))
    return sober(c)
