"""Corrigan Rook 1600 '73: a two-door saloon. The first Corrigan with a roof, and it has gutters."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.42
FX, RX = 1.26, -1.16
R = .297
META = dict(id="rook", len=4.10, w=1.62, h=1.40, mid=0, wb=WB,
            axles=[dict(x=FX, y=.680, r=R, w=.175, kit="F", steer=True), dict(x=RX, y=.680, r=R, w=.175, kit="R")],
            exhaust=[[-2.05, -.40, .262]], head=[[1.99, .565, .645]], tail=[[-2.02, .62, .725]], eye=[-.06, -.33, 1.11], rhd=True, popup=False)


def umbrella(hero, l=.86):
    """Furled, along y, handle at +y. Hand stitched."""
    n = 16 if hero else 7
    a = np.linspace(0, 2 * np.pi, n * 2, endpoint=False); rib = 1 + .13 * np.cos(a * 8)
    rings = [np.c_[r * rib * np.cos(a + t * 1.2), np.full(len(a), y), r * rib * np.sin(a + t * 1.2)] for t, (y, r) in enumerate(((-l * .50, .006), (-l * .46, .015), (-l * .1, .034), (l * .20, .038), (l * .245, .024), (l * .25, .010)))]
    hook = bsp([(0, l * .24, 0), (0, l * .40, 0), (0, l * .52, 0), (.030, l * .565, 0), (.070, l * .530, 0), (.072, l * .46, 0)], 24 if hero else 8)
    return join(skin(rings, "Curtain"), tube(hook, .010, 8 if hero else 5, "Wood"), tube([(0, -l * .50, 0), (0, -l * .56, 0)], .004, 6, "Chrome"), lathe([(.036, -.006), (.041, -.006), (.041, .006), (.036, .006)], n * 2, "y", "Accent").move(0, l * .06, 0))


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.012, .085, .060), "Paint2": (.88, .84, .74), "Seat": (.30, .17, .08), "Accent": (.75, .06, .05), "Curtain": (.010, .010, .013), "Rim": (.60, .61, .63)}
    nu = (12, 76, 12) if hero else (4, 18, 4); ns, nc = (5, 6) if hero else (1, 2)
    zt = [(1.98, .775), (1.88, .808), (1.45, .852), (.95, .890), (.60, .906), (-.25, .894), (-.60, .900), (-.95, .938), (-1.40, .944), (-1.80, .912), (-2.00, .870)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(1.98, -2.00, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.98, .48), (-2.00, .48)], z=ln(.004), r=.4),
        dict(y=[(1.98, .690), (1.3, .725), (.3, .738), (-.5, .738), (-1.0, .752), (-1.5, .742), (-2.00, .665)], z=ln(.022), r=.20),
        dict(y=[(1.98, .742), (1.3, .780), (.3, .784), (-.4, .780), (-1.0, .806), (-1.5, .796), (-2.00, .722)], z=ln(.090), r=.24),
        dict(y=[(1.98, .748), (1.3, .786), (.3, .790), (-.4, .788), (-1.0, .806), (-1.5, .798), (-2.00, .728)], z=.60, r=.4),
        dict(y=[(1.98, .725), (1.2, .766), (-1.2, .776), (-2.00, .705)], z=[(1.98, .35), (0, .33), (-2.00, .37)], r=.3),
        dict(y=[(1.98, .66), (1.2, .725), (-1.2, .735), (-2.00, .64)], z=[(1.98, .235), (0, .210), (-1.2, .225), (-2.00, .290)], r=.2),
        dict(y=0, z=[(1.98, .235), (0, .210), (-1.2, .225), (-2.00, .290)], r=.1)],
        front=dict(d=.17, p=4.6, prof=[(.20, .09), (.36, .015), (.52, .0), (.72, .002), (.82, .045)], blend=.4),
        rear=dict(d=.19, p=4.4, prof=[(.2, .11), (.40, .022), (.60, .008), (.80, .0), (.94, .040)], blend=.4), nu=nu, ns=ns, nc=nc)
    zr = [(.48, 1.340), (.25, 1.368), (-.10, 1.382), (-.50, 1.372), (-.85, 1.340), (-1.10, 1.300)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.82, -1.44, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.82, .40), (-1.44, .39)], z=lr(.008), r=.45),
        dict(y=[(.82, .535), (-.3, .555), (-1.44, .515)], z=lr(.034), r=.30),
        dict(y=[(.82, .572), (-.3, .596), (-1.44, .556)], z=lr(.105), r=.28),
        dict(y=[(.82, .705), (-.3, .728), (-1.44, .690)], z=.885, r=.2),
        dict(y=[(.82, .705), (-.3, .728), (-1.44, .690)], z=.70, r=.1), dict(y=0, z=.70, r=.1)],
        front=dict(d=.17, p=4.2, prof=[(.68, -.10), (.90, .02), (1.05, .150), (1.31, .395), (1.40, .49)]),
        rear=dict(d=.19, p=4.0, prof=[(.68, .0), (.93, .0), (1.05, .120), (1.28, .390), (1.40, .56)]),
        nu=(nu[0], 40 if hero else 9, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.625, .945, .06), (-.520, 1.284, .09), (.520, 1.284, .09), (.625, .945, .06)], 6)
    rw = rpoly([(-.580, .985, .07), (-.490, 1.232, .08), (.490, 1.232, .08), (.580, .985, .07)], 6)
    w1 = rpoly([(.545, .950, .03), (.255, 1.278, .06), (-.331, 1.293, .025), (-.345, .950, .025)], 5)
    w2 = rpoly([(-.415, .952, .025), (-.399, 1.291, .025), (-.675, 1.258, .08), (-.925, .995, .075)], 6)
    d1 = rpoly([(.600, .28, .05), (.630, .86, .02), (.608, .915), (.288, 1.300, .07), (-.366, 1.312, .02), (-.380, .28, .05)], 5)
    hi_, lo_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.886, 2), (0, .905)))
    extra = [inter(g, hi_) for g in groove(d1, .0065, "y", .45, 1.3)] if hero else []
    glasshouse(c, G, [(ws, "x", .26, 1.8, False), (rw, "x", -3, -.92, False), (w1, "y", .42, 1.3, True), (w2, "y", .42, 1.3, True)], extra=extra, frame=.012, frame_mat="Chrome")
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, .345), (RX, R, .342)], inner=.45)
    body = cut(body, bevel(box(-.34, 0, .85, 1.94, 1.30, 1.02, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(d1, .007, "y", .66, 1.4)])
        up = lambda z, x0, x1: prism(np.array([(x0, z), (x1, z), (x1, 2), (x0, 2)]), "y", -2, 2, "Gap")
        body = cut(body, inter(ring_prism(rpoly([(2.6, -.690), (.880, -.700, .04), (.880, .700, .04), (2.6, .690)], 4), .007, "z", .66, 1.3, "Gap"), up(.780, .5, 3)))
        body = cut(body, inter(ring_prism(rpoly([(-2.6, -.470), (-1.500, -.600, .05), (-1.500, .600, .05), (-2.6, .470)], 4), .007, "z", .45, 1.3, "Gap"), up(.590, -3, -1)))
        body = cut(body, inter(ring_prism(rpoly([(-.540, .590), (-.540, 1.4), (.540, 1.4), (.540, .590)], 2), .007, "x", -3, -1.8, "Gap"), prism(np.array([(-3, .5), (-1, .5), (-1, .62), (-3, .62)]), "y", -.52, .52, "Gap")))
        for k in range(6):
            y = -.275 + k * .11; body = cut(body, B.pocket(prism(rpoly([(.900, y - .040, .006), (.922, y - .040, .006), (.922, y + .040, .006), (.900, y + .040, .006)], 3), "z", .7, 1.2), .012, "Gap", "Gap"))
    # ---- face: lamps and grille in one long opening, like a bone somebody has been given
    zc, rc, hb, yc = .645, .126, .064, .565
    a0 = math.asin(hb / rc); th = np.linspace(-(math.pi - a0), math.pi - a0, 30 if hero else 9)
    bone = np.vstack([np.c_[yc + rc * np.cos(th), zc + rc * np.sin(th)], np.c_[-yc - rc * np.cos(th), zc - rc * np.sin(th)]])
    body = cut(body, panel_x(B, bone, .050, "Trim", "Mesh"))
    c.add(on_x(B, offset(bone, .012), -.006, "Chrome", minus=offset(bone, .0005)))
    xg = lambda y, z: B.x_at(y, z)
    for z in (.603, .624, .645, .666, .687):
        c.add(tube([(xg(y, z) - .014, y, z) for y in np.linspace(-.455, .455, 11 if hero else 5)], .0052, 6 if hero else 3, "Chrome" if z in (.603, .645, .687) else "Trim"))
    for s in (1, -1):
        c.add(round_lamp(.088, hero, "Chrome", "Head", .30, .012, .055).rot("z", s * 3).move(xg(yc, zc) + .002, s * yc, zc))
    x0 = xg(0, .645) + .002
    if hero:  # badge: an umbrella, open
        can = [(-.052 * math.cos(t), .650 + .040 * math.sin(t)) for t in np.linspace(0, math.pi, 22)]; sc_ = [(.052 - .104 * k / 24, .650 + .009 * abs(math.sin(math.pi * k / 24 * 4))) for k in range(25)]
        c.add(cyl((x0 - .006, 0, .655), .062, .008, "x", 40, "Trim"), prism(np.array(can + sc_[1:-1]), "x", x0 - .002, x0 + .006, "Chrome"), tube([(x0 + .002, 0, .652), (x0 + .002, 0, .618), (x0 + .002, .008, .610), (x0 + .002, .015, .617)], .0030, 6, "Chrome"))
    # quarter bumpers, one at each corner, with the plate between
    for fr, z, xa in ((True, .455, 1.64), (False, .470, -1.60)):
        P, N = end_path(B, z, xa, fr, 81 if hero else 25)
        for s in (1, -1):
            k = P[:, 1] * s > (.300 if fr else .330); c.add(band((P[k], N[k]), bar_section(z - .042, z + .042, .042, back=.008, r=.018, n=4), "Chrome"))
            j = np.where(k)[0]; j = j[np.argmin(np.abs(P[j, 1] * s - .36))]; c.add(bevel(box(P[j, 0] + N[j, 0] * .044, P[j, 1], z - .004, .030, .036, .125, "Trim"), .011, 3 if hero else 1))
    c.add(plate(xg(0, .455) + .012, .455, True, .50, .108))
    for s in (1, -1):
        o = rect(.470, .625, .345, .388, .010, s); body = cut(body, panel_x(B, o, .012, "Trim", "Trim")); c.add(on_x(B, offset(o, -.004), -.003, "Amber"))
    c.add(bevel(prism(rpoly([(1.62, -.70, .02), (1.93, -.665, .12), (1.965, 0), (1.93, .665, .12), (1.62, .70, .02)], 6), "z", .190, .232, "Trim"), .008, 2))
    # ---- flanks: coach line, bright sill, arch lips, gutters with their downpipes
    c.add2(flank(B, 1.90, -1.90, [(-.004, .7785), (.0016, .7790), (.0016, .7865), (-.004, .7870)], .783, "Paint2", 60, hero))
    c.add2(bevel(prism(rpoly([(.90, .215, .01), (.90, .262, .01), (-.80, .262, .01), (-.80, .215, .01)], 2), "y", .72, .778, "Chrome"), .006, 1))
    c.add2(arch_lip(B, FX, R, .345, hero, .0080, "Paint", .0), arch_lip(B, RX, R, .342, hero, .0080, "Paint", .0))
    gp = bsp([(.345, 1.262), (.295, 1.306), (.18, 1.324), (-.20, 1.335), (-.55, 1.324), (-.77, 1.286), (-.93, 1.165), (-1.12, 1.005), (-1.19, .945)], 46 if hero else 12)
    c.add2(tube([(x, G.y_at(x, z) + .006, z) for x, z in gp], .0078, 6 if hero else 4, "Chrome"))
    c.add2(tube([(-1.19, G.y_at(-1.185, .955) + .006, .950), (-1.215, B.y_at(-1.21, .925) - .004, .925), (-1.232, B.y_at(-1.23, .89) + .012, .895)], .0085, 6 if hero else 4, "Chrome"))
    # ---- tail
    clip = lambda e=0: prism(np.array([(-3, 0), (-1.905 - e, 0), (-1.905 - e, 2), (-3, 2)]), "y", -2, 2)
    for s in (1, -1):
        o = rect(.545, .95, .655, .790, .012, s); body = cut(body, B.pocket(inter(prism(o, "x", -3, -1.5), clip()), .012, "Chrome", "Trim"))
        for y0, y1, z0, z1, m in ((.552, .640, .662, .783, "Tail"), (.646, .95, .726, .783, "Amber"), (.646, .95, .662, .720, "Tail")):
            c.add(B.sheet(.001, prism(rect(y0, y1, z0, z1, .006, s), "x", -3, -1.5), clip(.007), mat=m))
        c.add(B.sheet(-.004, prism(offset(o, .008), "x", -3, -1.5), clip(-.008), minus=[inter(prism(o, "x", -3.1, -1.4), clip())], mat="Chrome"))
        c.add(bevel(box(B.x_at(.40, .52, False) - .004, s * .235, .575, .020, .085, .034, "Reverse"), .004, 1))
    c.add(body)
    xr = B.x_at(0, .690, False)
    c.add(plate(xr - .008, .690, False, .52, .112), bevel(box(xr - .014, 0, .772, .040, .30, .020, "Chrome"), .007, 2))
    c.add(script(B, "CORRIGAN", .036, .408, .722, bold=.0025), script(B, "Rook 1600", .043, -.405, .722, bold=.0018))
    if hero:
        c.add2(handle(B, -.265, .812, .130, .024, "Chrome")); c.add(cyl((0, 0, 0), .040, .020, "y", 30, "Chrome").move(-1.50, -B.y_at(-1.50, .80) - .004, .800), box(-1.50, -B.y_at(-1.50, .80) - .016, .800, .050, .010, .012, "Chrome", 0))
        c.add(*wipers(G, .962, ((-.04, -.55), (.52, .02)), .011, .016, "Chrome", .0052))
        for y0 in (-.04, .52):
            c.add(tube([(.880, y0, .900), (G.x_at(y0 - .15, .980) + .013, y0 - .15, .981)], .0055, 6, "Chrome"))
        c.add(lathe([(0, 0), (.010, 0), (.007, .02), (0, .024)], 12, "z", "Chrome").move(1.18, .705, B.z_at(1.18, .705) - .002), tube([(1.18, .705, B.z_at(1.18, .705)), (1.06, .715, B.z_at(1.18, .705) + .62)], .0028, 5, "Chrome"))
    c.add2(pt.mirror_stalk(.455, .845, 1.005, .060, .160, .095, (.47, .715, .945), "Chrome", hero, .018))
    c.add(tailpipe(-1.97, -.40, .262, .024, .16, "Metal", hero), box(-.05, 0, .240, 3.3, 1.18, .06, "Liner"))
    # ---- cabin. The umbrella that every Corrigan is supplied with is on the back shelf, dry
    interior(c, -.06, .53, .62, rhd=True, seat_mat="Seat", w=.33, dash_x=.46, dash_z=.905, dash_len=.30)
    c.add(rear_seat(-.74, .59, .56, back=.42, hero=hero), box(-1.20, 0, .872, .40, 1.12, .020, "Interior"))
    c.add(umbrella(hero).rot("z", 7).move(-1.170, .02, .922))
    c.wheels(dict(R=R, W=.175, rim_r=.184, rim_kw=dict(style="star", n=8, dish=.024, center=-.006, lip=.018, bolts=4, mat="Rim", barrel="Rim2", spoke_w=.82), tyre_kw=dict(letters=None)))
    return sober(c)
