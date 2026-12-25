"""McKelvie Fly MK25 '25: a Grand Prix car from a sheep farm. Raddle orange over black, open wheels, one seat, no doors."""
from kit.car import *
from kit import parts as pt

FX, RX = 1.78, -1.78
RT, RI = .360, .238  # tyre, rim
WF, WR = .305, .400
META = dict(id="fly", len=5.58, w=2.00, h=1.03, mid=.10, wb=FX - RX,
            axles=[dict(x=FX, y=.845, r=RT, w=WF, kit="F", steer=True), dict(x=RX, y=.795, r=RT, w=WR, kit="R")],
            exhaust=[[-2.42, 0, .50]], head=[[.72, .50, .47]], tail=[[-2.72, .03, .33]], eye=[-.03, 0, .785], hood=[-.42, 1.13], rhd=False, popup=False, fine=True, sitter=True)


def arc(r0, r1, a0, a1, y0, y1, mat, n=24):
    """Flat piece of a ring about the axle."""
    return prism(np.vstack([circle(0, 0, r1, n, a0, a1), circle(0, 0, r0, n, a0, a1)[::-1]]), "y", y0, y1, mat)


def arm(a, b, chord, thick, hero, mat="Trim"):
    """Suspension member with a flattened section, chord along the car."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 2 * np.pi, 14 if hero else 6, endpoint=False)
    sec = np.c_[np.cos(t) * chord / 2, np.zeros(len(t)), np.sin(t) * thick / 2]
    return skin([a + sec, (a + b) / 2 + sec, b + sec], mat)


def foil(rows, hero, mat, thick=.11, camber=.07):
    """Wing element through rows of (y, leading edge x, z, chord, angle)."""
    R = []
    for y, x, z, c, a in rows:
        o = airfoil_(c, thick, 13 if hero else 5, camber); k = math.radians(a); o = o @ np.array([[math.cos(k), -math.sin(k)], [math.sin(k), math.cos(k)]])
        R.append(np.c_[x + o[:, 0], np.full(len(o), y), z + o[:, 1]])
    return skin(R, mat)


airfoil_ = pt.airfoil


def tops(q, frm="Paint2", to="Paint", region=None, up=.12, by=None):
    """Colour the upper skin of a wing element, all of it or inside a plan shape; underneath it stays as it was."""
    if region is not None:
        a, b = cut(q, region.mat("Cut")), inter(q, region.mat("Cut"))
        a, b = a.keep(a.M != MI["Cut"]), b.keep(b.M != MI["Cut"])
    else:
        a, b = None, q
    b.M[(b.fnormals()[:, 2] > up) & (b.M == MI[frm])] = MI[to]
    return [b] if a is None else [a, b]


def both_(q):
    return join(q, q.flipy())


def crook(s=1.0):
    """The badge: a shepherd's crook laid flat, as if thrown. Outline in (a, b)."""
    path = bsp([(-.050, -.012), (-.02, -.002), (.018, .010), (.044, .013), (.052, .002), (.042, -.009), (.028, -.006)], 26)
    return stroke(path, .0085) * s


def pilot(hero):
    n = 24 if hero else 10; P = []
    P.append(skin([pt.ring3((.10 - .17 * t - .05 * t * t, 0, .20 + .36 * t), .10 + .03 * math.sin(t * 3), .150 + .045 * math.sin(t * 2.5), n) for t in np.linspace(0, 1, 7)], "Suit"))
    hc = np.array([-.115, 0, .745]); h = sphere((0, 0, 0), .134, n, "Helmet", 1.10, .93, 1.0)
    vis = inter(h.copy(), prism(rpoly([(.02, -.030, .02), (.02, .045, .02), (.24, .062, .01), (.24, -.040, .01)], 3), "y", -1, 1, "Gloss"))
    h.V = h.V + hc; vis.V = vis.V * 1.022 + hc; P += [h, vis.mat("Gloss")]
    if hero:  # chin bar, two raised breathers, the collar that ties the helmet down
        P.append(tube([hc + np.array([.150 * math.cos(a), .128 * math.sin(a), -.075]) for a in np.linspace(-1.1, 1.1, 13)], .012, 8, "Gloss"))
        P.append(tube([(-.13 + .15 * math.cos(a), .150 * math.sin(a), .600) for a in np.linspace(0, 2 * np.pi, 22, endpoint=False)], .024, 8, "Trim", True))
    for s in (-1, 1):
        P.append(tube(bsp([(-.05, s * .165, .52), (.06, s * .215, .43), (.20, s * .205, .44), (.375, s * .125, .555)], 9), bsp([(0, .058), (1, .048), (2, .040), (3, .032)], 9)[:, 1], n // 2, "Suit"))
        P.append(sphere((.382, s * .125, .560), .040, 10 if hero else 6, "Trim"))
        P.append(tube(bsp([(.10, s * .085, .21), (.45, s * .10, .30), (.80, s * .09, .28), (1.2, s * .07, .30)], 9), bsp([(0, .085), (1, .072), (2, .055), (3, .045)], 9)[:, 1], n // 2, "Suit"))
    return join(*P)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (1.0, .235, .003), "Paint2": (.008, .008, .009), "Rim": (.012, .012, .013), "Rim2": (.012, .012, .013), "Accent": (1.0, .235, .003), "Suit": (.95, .17, .006), "Helmet": (1.0, .235, .003), "Curtain": (.012, .22, .28), "Seat": (.02, .02, .022), "Caliper": (.03, .03, .03)}
    nu = (12, 70, 6) if hero else (4, 20, 2); ns, nc = (4, 6) if hero else (2, 2)
    ln = lambda z, d: [(a, b + d) for a, b in z]; sc = lambda y, k: [(a, b * k) for a, b in y]
    flat = [(0, 0), (1.2, 0)]
    # ---- chassis: nose, tub, cockpit sides
    zt = [(2.88, .245), (2.72, .285), (2.30, .385), (1.78, .505), (1.25, .605), (.85, .655), (.50, .668), (0, .668), (-.62, .668)]
    zb = [(2.88, .165), (2.60, .180), (2.20, .225), (1.78, .270), (1.30, .245), (.80, .150), (.40, .095), (-.62, .095)]
    yt = [(2.88, .092), (2.50, .102), (2.10, .120), (1.70, .155), (1.20, .215), (.80, .270), (.40, .302), (-.62, .305)]
    zm = [(a, .5 * (np.interp(-a, [-p[0] for p in zt], [p[1] for p in zt]) + np.interp(-a, [-p[0] for p in zb], [p[1] for p in zb]))) for a in (2.88, 2.5, 2.1, 1.7, 1.2, .8, .4, -.62)]
    N = Loft(2.88, -.62, [dict(y=0, z=zt, r=.5), dict(y=yt, z=ln(zt, -.012), r=.30), dict(y=sc(yt, 1.05), z=zm, r=.5), dict(y=sc(yt, .86), z=ln(zb, .012), r=.32), dict(y=0, z=zb, r=.5)],
             front=dict(d=.075, p=4.5, prof=[(.15, .03), (.20, 0), (.26, .02)], blend=.3), rear=dict(d=.03, p=8, prof=flat), nu=nu, ns=ns, nc=nc)
    tub = N.solid(0, "Paint2")
    ck = rpoly([(.52, -.13, .07), (.52, .13, .07), (.30, .232, .10), (-.40, .238, .06), (-.56, .20, .06), (-.56, -.20, .06), (-.40, -.238, .06), (.30, -.232, .10)], 8)
    tub = cut(tub, prism(ck, "z", .15, 1.2, "Interior"))
    if hero:  # joints: nose to tub, service hatch ahead of the driver
        for x in (1.36,):
            tub = cut(tub, inter(cut(N.solid(-.01, "Gap"), N.solid(.006, "Gap")), box(x, 0, .5, .006, 1, 1, "Gap")))
        hatch = rpoly([(.80, -.12, .03), (.80, .12, .03), (.62, .14, .03), (.62, -.14, .03)], 4); tub = cut(tub, ring_prism(hatch, .005, "z", .60, 1, "Gap"))
    above = prism(np.array([(3.0, .20), (2.3, .33), (1.7, .44), (.8, .58), (.8, 1.2), (3.0, 1.2)]), "y", -1, 1)
    strip = rpoly([(2.700, 0), (2.585, .064), (1.16, .084), (1.16, -.084), (2.585, -.064)], 1)
    dart = np.array([(1.12, .084), (1.12, -.084), (.94, 0)])
    rails = [np.array([(2.74, s * .073), (2.74, s * .067), (2.60, s * .0765), (2.60, s * .0825)][::s]) for s in (1, -1)]  # the stripe goes on round the tip as two thin lines
    tub, q = split(tub, inter(join(*[prism(o, "z", 0, 1.2) for o in ([strip, dart] + (rails if hero else []))]), above), "Paint2", "Paint"); c.add(tub, q)
    # ---- sidepods: one wide body through the tub, undercut in front, washed down behind
    pz = [(.64, .560), (.30, .588), (-.20, .570), (-.70, .505), (-1.20, .395), (-1.80, .270)]
    py = [(.64, .640), (.35, .715), (-.10, .745), (-.60, .725), (-1.00, .620), (-1.35, .445), (-1.80, .250)]
    P = Loft(.64, -1.80, [dict(y=0, z=pz, r=.5), dict(y=sc(py, .90), z=ln(pz, -.004), r=.5), dict(y=py, z=[(a, b - .055 - .02 * (a < 0)) for a, b in pz], r=.42),
                          dict(y=sc(py, .985), z=[(.64, .400), (-.20, .375), (-.70, .300), (-1.20, .225), (-1.80, .150)], r=.5),
                          dict(y=[(.64, .470), (.35, .480), (-.10, .520), (-.60, .600), (-1.00, .570), (-1.35, .420), (-1.80, .235)], z=[(.64, .235), (-.20, .215), (-1.20, .150), (-1.80, .110)], r=.5),
                          dict(y=[(.64, .460), (.35, .470), (-.10, .510), (-.60, .600), (-1.00, .575), (-1.35, .425), (-1.80, .235)], z=.080, r=.15), dict(y=0, z=.080, r=.1)],
             front=dict(d=.13, p=6.5, prof=[(.08, .26), (.24, .20), (.36, .07), (.48, .012), (.60, .0)], blend=.55), rear=dict(d=.10, p=4, prof=flat), nu=nu, ns=ns, nc=nc)
    pods = P.solid(0, "Paint2")
    inlet = rpoly([(.345, .425, .03), (.350, .520, .035), (.665, .512, .04), (.655, .432, .04)], 6)
    pk = P.pocket(prism(inlet, "x", .2, 1), .20, "Trim", "Liner"); pods = cut(pods, pk, pk.flipy())
    if hero:
        for x in (-.42,):
            pods = cut(pods, inter(cut(P.solid(-.01, "Gap"), P.solid(.006, "Gap")), join(box(x, .7, .5, .006, .9, 1, "Gap"), box(x, -.7, .5, .006, .9, 1, "Gap"))))
        for k in range(6):  # louvres let the heat out of the shoulders
            o = rpoly([(-.52 - k * .062, .47, .010), (-.545 - k * .062, .63 - k * .010, .010), (-.572 - k * .062, .63 - k * .010, .010), (-.547 - k * .062, .47, .010)], 3)
            l = P.pocket(prism(o, "z", .3, 1), .016, "Trim", "Liner"); pods = cut(pods, l, l.flipy())
    blade = [(.64, .528), (-.045, .512), (.135, .350), (.54, .350)]
    wedge = [(-.62, .315), (-.90, .420), (-1.06, .366), (-1.50, .232), (-1.10, .262)]
    w = P.solid(.03, "Cut"); r_ = cut(join(*[prism(np.array(o)[::k], "y", .20, 1.0) for o, k in ((blade, 1), (wedge, 1))]), w)
    pods, e = split(pods, both_(r_), "Paint2", "Paint"); c.add(e)
    c.add(pods)
    # ---- roll hoop, airbox and engine cover
    ez = [(-.34, .960), (-.52, .972), (-.80, .940), (-1.15, .835), (-1.55, .690), (-1.95, .570), (-2.24, .500)]
    E_ = Loft(-.34, -2.24, [dict(y=0, z=ez, r=.5), dict(y=[(-.34, .078), (-.60, .088), (-1.0, .066), (-1.6, .050), (-2.24, .060)], z=ln(ez, -.022), r=.5),
                            dict(y=[(-.34, .120), (-.60, .128), (-1.1, .112), (-1.7, .092), (-2.24, .085)], z=[(-.34, .760), (-.70, .735), (-1.2, .640), (-1.7, .530), (-2.24, .440)], r=.5),
                            dict(y=[(-.34, .260), (-.80, .250), (-1.4, .200), (-1.9, .140), (-2.24, .105)], z=[(-.34, .640), (-.80, .610), (-1.4, .500), (-1.9, .420), (-2.24, .380)], r=.5),
                            dict(y=[(-.34, .270), (-.80, .270), (-1.4, .220), (-1.9, .150), (-2.24, .100)], z=[(-.34, .30), (-1.4, .26), (-2.24, .300)], r=.3), dict(y=0, z=[(-.34, .28), (-1.4, .24), (-2.24, .290)], r=.2)],
             front=dict(d=.05, p=4, prof=[(.3, 0), (.62, 0), (.78, .015), (.97, .055)], blend=.4), rear=dict(d=.04, p=5, prof=flat), nu=nu, ns=ns, nc=nc)
    cov = E_.solid(0, "Paint2")
    mouth = spline_poly([(-.088, .850), (-.074, .925), (0, .952), (.074, .925), (.088, .850), (.060, .795), (0, .785), (-.060, .795)], 48 if hero else 16)
    cov = cut(cov, prism(mouth, "x", -.62, 0, "Liner"))
    slash = [(-.30, .905), (-.30, .850), (-.565, .835), (-.690, .905)]
    cap = prism(np.array([(-.60, -.2), (-.60, .2), (-.80, .2), (-.80, -.2)]), "z", .915, 1.2)
    deck = prism(np.array([(-1.62, .4), (-1.62, .165), (-2.03, 0), (-1.62, -.165), (-1.62, -.4), (-2.4, -.4), (-2.4, .4)]), "z", .43, 1.2)
    r_ = cut(prism(np.array(slash), "y", .05, .4), E_.solid(.02, "Cut"))
    cov, e = split(cov, join(both_(r_), cap, deck), "Paint2", "Paint"); c.add(e, cov)
    c.add(join(tube([(-.335 - .012, y, z) for y, z in mouth], .006, 6 if hero else 4, "Trim", True)))
    # the thin fin down the spine
    sp = [(x, float(E_.z_at(x, 0))) for x in np.linspace(-.78, -2.16, 15 if hero else 5)]
    fin = prism(np.array([(x, z - .02) for x, z in sp] + [(x, z + .010 + .034 * min(1, (-.78 - x) / .5)) for x, z in sp[::-1]]), "y", -.006, .006, "Paint"); c.add(fin)
    # shoulders: two long barrels that carry the hot air back past the gearbox
    st_ = np.linspace(0, 1, 26 if hero else 7); k = 30 if hero else 10; R = []
    path = lambda t: (np.interp(t, [0, 1], [-.36, -2.16]), Fn([(0, .275), (.35, .290), (.7, .235), (1, .175)])(t), Fn([(0, .610), (.35, .605), (.7, .535), (1, .505)])(t), Fn([(0, .060), (.12, .098), (.5, .108), (1, .088)])(t))
    for t in st_:
        x, y, z, r = path(t); a = np.linspace(0, 2 * np.pi, k, endpoint=False); R.append(np.c_[np.full(k, x), y + r * np.cos(a), z + r * np.sin(a)])
    x, y, z, r = path(1); a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    bar = skin(R, "Paint2"); bar = cut(bar, cyl((x, y, z), r - .010, .24, "x", k, "Liner"))
    hot = prism(np.array([(-1.16, .75), (-.80, .42), (-2.4, .42), (-2.4, .75)]), "y", 0, .6)
    bar, e = split(bar, hot, "Paint2", "Paint"); c.add2(bar, e)
    c.add2(cyl((x + .035, y, z), r - .006, .012, "x", k, "Mesh"), *([tube([(x + .026, y + r * .93 * a_, z - r * math.sqrt(1 - a_ * a_) * .93), (x + .026, y + r * .93 * a_, z + r * math.sqrt(1 - a_ * a_) * .93)], .0035, 4, "Trim") for a_ in np.linspace(-.8, .8, 7)] if hero else []))
    # ---- cockpit
    rim_ = [(x, y, float(N.z_at(x, y)) + .003) for x, y in offset(ck, .010)]
    c.add(tube(rim_, .011, 8 if hero else 4, "Trim", True))
    pad_o = rpoly([(.02, .236, .02), (-.40, .236, .06), (-.555, .198, .06), (-.555, -.198, .06), (-.40, -.236, .06), (.02, -.236, .02), (.02, -.172, .02), (-.30, -.165, .08), (-.36, -.10, .06), (-.36, .10, .06), (-.30, .165, .08), (.02, .172, .02)], 5)
    c.add(bevel(prism(pad_o, "z", .575, .690, "Seat"), .018, 3))
    seat = prism(rpoly([(-.40, .66, .03), (-.46, .60), (-.24, .16), (.40, .16), (.42, .24, .02), (.12, .205, .10), (-.14, .26, .10)], 5), "y", -.19, .19, "Seat"); c.add(bevel(seat, .02, 2))
    for s in (1, -1):
        c.add(prism(rpoly([(-.34, .60, .04), (-.20, .27, .10), (.34, .25, .05), (.34, .33, .04), (-.12, .40, .12), (-.28, .63, .04)], 4), "y", s * .19 - .02, s * .19 + .02, "Seat"))
        if hero:
            c.add(tube(bsp([(-.375, s * .075, .640), (-.265, s * .072, .43), (-.13, s * .060, .292), (.02, s * .015, .245)], 14), .013, 6, "Accent").scale(1, 1, 1))
    if hero:
        c.add(cyl((.03, 0, .252), .028, .02, "z", 16, "Metal"))
    dash = prism(rpoly([(.50, .60, .02), (.44, .640, .02), (.54, .655), (.62, .60), (.62, .50), (.50, .50)], 3), "y", -.20, .20, "Interior"); c.add(dash)
    # steering wheel: a handful of switches with grips
    sw = [bevel(box(0, 0, .010, .030, .150, .108, "Carbon"), .010, 2), *[bevel(prism(rpoly([(s * .070, .055, .02), (s * .128, .052, .03), (s * .140, .0, .03), (s * .122, -.066, .03), (s * .070, -.052, .01)], 4), "x", -.016, .016, "Trim"), .010, 2) for s in (1, -1)]]
    if hero:
        sw += [box(-.016, 0, .032, .004, .092, .044, "Gloss"), *[box(-.0186, y, z, .001, w, h, m) for y, z, w, h, m in ((0, .046, .078, .004, "Accent"), (.028, .034, .022, .006, "White"), (.028, .023, .022, .003, "White"), (-.028, .034, .022, .006, "White"), (-.028, .023, .022, .003, "White"), (0, .029, .016, .020, "Curtain"), (0, .015, .078, .002, "White"))]] + [cyl((-.018, y, z), .0085, .010, "x", 10, m) for y, z, m in ((-.056, .040, "Accent"), (.056, .040, "Curtain"), (-.056, .012, "White"), (.056, .012, "White"), (-.036, -.020, "Accent"), (0, -.024, "Brass"), (.036, -.020, "Curtain"))]
        sw += [box(-.016, y, .061, .004, .008, .005, m, 0) for y, m in ((-.036, "Glow"), (-.022, "Glow"), (-.008, "Tail"), (.008, "Tail"), (.022, "Amber"), (.036, "Amber"))]
    c.add(join(*sw).rot("y", 18).move(.405, 0, .565), tube([(.415, 0, .56), (.62, 0, .50)], .016, 8, "Trim"))
    # ---- halo: orange hoop on a single leg
    hp = bsp([(-.300, .330, .705), (-.16, .338, .775), (.16, .335, .868), (.44, .285, .900), (.62, .130, .905), (.655, 0, .905), (.62, -.130, .905), (.44, -.285, .900), (.16, -.335, .868), (-.16, -.338, .775), (-.300, -.330, .705)], 60 if hero else 19)
    tn = 14 if hero else 6; c.add(tube(hp, .0265, tn, "Accent"))
    leg = [np.c_[x + lx * np.cos(a_), ly * np.sin(a_), np.full(tn, z)] for x, z, lx, ly in ((.640, .900, .034, .024), (.700, .830, .030, .015), (.775, .740, .034, .014), (.850, .640, .060, .018)) for a_ in [np.linspace(0, 2 * np.pi, tn, endpoint=False)]]
    c.add(skin(leg, "Accent"))
    foot = bevel(prism(rpoly([(-.18, .655), (-.17, .735, .03), (-.29, .755, .03), (-.46, .690, .04), (-.50, .655)], 5), "y", .283, .366, "Trim"), .014, 3); c.add2(foot)
    # ---- camera on the airbox, aerials, pitot
    cam = bevel(prism(rpoly([(-.395, .990, .015), (-.42, 1.018, .02), (-.56, 1.020, .02), (-.60, 1.000, .01), (-.56, .985, .01), (-.42, .982, .01)], 4), "y", -.135, .135, "Trim"), .008, 2); c.add(cam, box(-.49, 0, .975, .10, .040, .04, "Trim"))
    if hero:
        c.add(*[cyl((-.392, s * .100, 1.002), .011, .012, "x", 14, "Gloss") for s in (1, -1)], tube([(1.02, .0, .635), (1.00, 0, .715), (1.06, 0, .724)], .0045, 6, "Metal"), *[tube([(1.28, s * .10, .600), (1.265, s * .10, .675)], .0035, 5, "Trim") for s in (1, -1)])
    # ---- floor, fences, edge wing, diffuser
    h_ = [(1.22, .20), (1.18, .44, .04), (.96, .64, .08), (.56, .775, .08), (-.86, .800, .04), (-1.22, .790, .05), (-1.345, .560, .04), (-1.80, .545), (-1.80, 0), (1.22, 0)]
    fl = prism(rpoly(h_[:-2] + [(a[0], -a[1], *a[2:]) for a in h_[:-2][::-1]], 5), "z", .052, .078, "Carbon"); c.add(fl)
    c.add(box(.0, 0, .046, 2.6, .30, .016, "Wood"))  # the plank
    fence = prism(rpoly([(1.18, .078), (1.21, .165, .03), (1.04, .275, .05), (.60, .285, .04), (.50, .180, .04), (.56, .078)], 5), "y", -.007, .007, "Paint2").rot("z", -13, (.86, 0, 0)).move(0, .690, 0); c.add2(fence)
    if hero:
        c.add2(*[prism(rpoly([(1.18, .078), (1.21, .155, .03), (1.10, .245, .04), (.80, .245, .05), (.74, .078)], 4), "y", -.005, .005, "Trim").rot("z", -16 + i * 3, (.98, 0, 0)).move(0, .565 - i * .095, 0) for i in range(3)])
    c.add2(prism(rpoly([(.22, .800, .02), (.16, .842, .03), (-.80, .858, .04), (-.92, .800, .02)], 4), "z", .108, .116, "Trim"), *[box(x, .818, .092, .06, .006, .05, "Trim") for x in ((.05, -.35, -.72) if hero else (-.35,))])
    dz = [(-1.74, .055), (-1.95, .100), (-2.20, .205), (-2.38, .315)]; top_ = [(x + .004, z + .012) for x, z in dz[::-1]]
    c.add(prism(np.array(dz + top_), "y", -.52, .52, "Carbon"))
    c.add2(prism(rpoly([(-1.60, .055), (-1.62, .120, .03), (-2.36, .345, .02), (-2.42, .330, .02), (-2.42, .090, .04), (-2.30, .055, .03)], 4), "y", .520, .532, "Paint2"))
    for y in ((.13, .27, .40) if hero else (.27,)):
        c.add2(prism(np.array([(-1.85, .070), (-2.20, .195), (-2.37, .300), (-2.37, .130), (-2.20, .085)]), "y", y - .004, y + .004, "Carbon"))
    # ---- gearbox, crash structure, rain light, one exhaust
    gb = [np.c_[np.full(4, x), np.array([-w, w, w, -w]), np.array([z - h, z - h, z + h, z + h])] for x, w, z, h in ((-1.75, .150, .300, .120), (-2.10, .105, .330, .085), (-2.45, .070, .335, .055), (-2.66, .055, .330, .048))]
    q = skin(gb, "Carbon"); q.ang = 25; c.add(bevel(q, .012, 2))
    c.add(bevel(box(-2.668, 0, .330, .022, .078, .086, "Trim"), .006, 2), box(-2.681, 0, .330, .008, .056, .064, "Tail"))
    if hero:
        c.add(*[box(-2.686, 0, .330 + k * .0165, .004, .058, .003, "Trim", 0) for k in (-1, 0, 1)])
    c.add(pt.exhaust(-2.33, 0, .500, .058, .24, "Metal", hero), tube([(-2.05, 0, .46), (-2.22, 0, .50)], .054, 14 if hero else 7, "Metal"))
    # ---- rear wing: main plane, flap, plates, beam, swan neck
    HW = .478
    span = np.linspace(-1, 1, 15 if hero else 5); lift = lambda t: .030 * (1 - abs(t) ** 2.4) * -1
    c.add(*tops(foil([(t * HW, -2.335, .815 + lift(t), .250, 13) for t in span], hero, "Paint2", .10, .085)))
    c.add(*tops(foil([(t * HW, -2.562, .880 + lift(t) * .55, .158, 59) for t in span], hero, "Paint2", .075, .012)))
    plate = rpoly([(-2.285, .800, .03), (-2.320, .965, .05), (-2.655, 1.018, .02), (-2.690, .980, .03), (-2.690, .640, .10), (-2.600, .470, .10), (-2.555, .330, .03), (-2.420, .330, .03), (-2.385, .520, .10), (-2.310, .660, .10)], 6)
    pl = prism(plate, "y", HW - .002, HW + .010, "Paint2")
    pl, e = split(pl, prism(rpoly([(-2.330, .775, .01), (-2.355, .942, .02), (-2.658, .990, .015), (-2.672, .775, .01)], 3), "y", HW + .004, 1), "Paint2", "Paint"); c.add2(pl, e)
    c.add(foil([(t * HW, -2.405, .430 + .03 * t * t, .150, 20) for t in span], hero, "Carbon", .10, .07))
    neck = stroke(bsp([(-2.10, .520), (-2.17, .640), (-2.235, .800), (-2.270, .925), (-2.345, .965), (-2.415, .930), (-2.440, .850)], 26 if hero else 8), .046)
    c.add(bevel(prism(neck, "y", -.011, .011, "Trim"), .004, 1))
    c.add(skin([pt.ring3((0, 0, 0), r, r, 16 if hero else 7)[:, [2, 1, 0]] + np.array([x, 0, z]) for x, z, r in ((-2.330, .957, .008), (-2.37, .966, .026), (-2.48, .978, .028), (-2.60, .984, .010))], "Trim"))
    # ---- front wing: four elements swept back from the nose, with plates
    yy = np.linspace(.060, .930, 17 if hero else 5); sw_ = lambda y: .245 * (y / .93) ** 1.30; el = [(.190, 3), (.170, 13), (.158, 25), (.140, 38)]
    rows = [[] for _ in el]
    for y in yy:  # every element starts a finger above the tail of the one in front
        x, z = 2.865 - sw_(y), .088 + .010 * math.sin(np.clip((y - .1) / .5, 0, 1) * math.pi); k = 1 - .20 * (y / .93) ** 2
        for i, (ch, an) in enumerate(el):
            an_ = an * (1 - .22 * (y / .93) ** 2); rows[i].append((y, x, z, ch * k, an_)); x -= ch * k * math.cos(math.radians(an_)) - .026; z += ch * k * math.sin(math.radians(an_)) + .013
    X = lambda i, y, f: float(np.interp(y, yy, [q[1] - f * q[3] for q in rows[i]]))  # plan position a fraction f along element i
    c.add2(foil(rows[0], hero, "Paint2", .09, .05))
    in_, mid_, out_ = .15, .42, .915
    z2 = prism(np.array([(X(1, in_, .10), in_), (X(1, mid_ - .02, .62), mid_ - .02), (X(1, mid_ - .02, 1.3), mid_ - .02), (X(1, in_, 1.3), in_)]), "z", 0, .6)
    z3 = prism(np.array([(X(1, mid_ + .02, .25), mid_ + .02), (X(1, out_, 1.02), out_), (X(1, out_, 1.4), out_), (X(1, mid_ + .02, 1.4), mid_ + .02)]), "z", 0, .6)
    c.add2(*tops(foil(rows[1], hero, "Paint2", .09, .05), region=join(z2, z3)))
    for i, y0 in ((2, .10), (3, .19)):
        g = prism(np.array([(3, y0 + .012), (3, mid_ - .018), (1.5, mid_ - .018), (1.5, y0 + .012)]), "z", 0, .8), prism(np.array([(3, mid_ + .018), (3, out_), (1.5, out_), (1.5, mid_ + .018)]), "z", 0, .8)
        c.add2(*tops(foil([q for q in rows[i] if q[0] >= y0 - .02], hero, "Paint2", .09, .05), region=join(*g)))
    if hero:  # the little brackets between the elements
        c.add2(*[box(X(i, y, .92), y, float(np.interp(y, yy, [q[2] + .92 * q[3] * math.sin(math.radians(q[4])) for q in rows[i]])) + .010, .045, .004, .024, "Trim") for y in (.285, .66) for i in (0, 1, 2)])
    fp = prism(rpoly([(2.700, .060, .02), (2.680, .140, .04), (2.470, .305, .05), (2.185, .325, .03), (2.170, .060, .02)], 6), "y", .928, .942, "Paint2")
    fp, e = split(fp, prism(rpoly([(2.610, .165), (2.455, .280), (2.225, .297), (2.225, .165)], 1), "y", .936, 1), "Paint2", "Paint"); c.add2(fp, e)
    c.add2(prism(rpoly([(2.62, .930), (2.52, .985, .03), (2.21, .995, .02), (2.20, .930)], 4), "z", .060, .070, "Trim"))
    c.add2(prism(np.array([(2.80, .230), (2.70, .235), (2.62, .150), (2.66, .100), (2.80, .100)]), "y", .052, .066, "Paint2"))  # pylons
    # ---- suspension
    for a, b, ch, th in (((1.98, .13, .455), (1.80, .72, .505), .062, .018), ((1.46, .17, .545), (1.76, .72, .505), .062, .018), ((2.02, .11, .290), (1.80, .72, .205), .066, .020), ((1.40, .18, .290), (1.76, .72, .205), .066, .020), ((1.60, .16, .545), (1.76, .70, .250), .034, .024), ((1.93, .12, .360), (1.90, .72, .330), .040, .018),
                         ((-1.48, .16, .505), (-1.76, .66, .510), .062, .018), ((-2.02, .09, .440), (-1.80, .66, .510), .062, .018), ((-1.46, .20, .235), (-1.76, .66, .200), .070, .020), ((-2.06, .10, .270), (-1.80, .66, .200), .066, .020), ((-1.62, .14, .270), (-1.76, .64, .470), .034, .024)):
        c.add2(arm(a, b, ch, th, hero, "Paint2"))
    c.add2(cyl((RX, .36, RT), .026, .56, "y", 14 if hero else 6, "Metal"))
    # ---- winged shelf over the mirrors, mirrors
    sh = prism(rpoly([(.735, .285, .02), (.690, .690, .05), (.560, .815, .03), (.455, .800, .03), (.430, .285, .02)], 5), "z", .592, .606, "Paint2"); c.add2(sh)
    m = bevel(prism(rpoly([(-.045, -.040, .03), (-.052, .034, .02), (.020, .038, .03), (.064, .006, .03), (.030, -.036, .03)], 4), "y", -.105, .105, "Paint2"), .016, 3).move(.610, .655, .728)
    c.add2(m, box(.5555, .655, .725, .004, .180, .056, "Chrome", 0), arm((.600, .600, .606), (.604, .610, .700), .050, .012, hero, "Trim"), arm((.600, .715, .606), (.604, .705, .700), .050, .012, hero, "Trim"))
    # two small lamps in the mouths of the sidepods, for circuits that forget to go to bed
    c.add2(bevel(box(.565, .505, .478, .030, .200, .020, "Trim"), .004, 1), box(.582, .505, .478, .006, .180, .010, "Head"))
    # ---- badge on the nose
    if hero:
        zc = N.z_at(2.80, 0); tilt = math.degrees(math.atan2(N.z_at(2.76, 0) - N.z_at(2.84, 0), .08))
    c.add(pilot(hero), node="driver")
    # ---- wheels: slicks, covers with a broken ring, brake drums, a vane over each front tyre
    for tag, W in (("F", WF), ("R", WR)):
        t = pt.tyre(RT, W, RI, hero, tread="slick"); face = W * .465 - .012
        w = pt.rim(RI, W, style="disc", dish=.012, center=.0, hero=hero, mat="Rim", bolts=0, lip=.012, cap="Gloss"); w.M[w.M == MI["Accent"]] = MI["Gloss"]; out = [t, w]
        yr = face - .0045; hh = RT - RI; ys_ = W / 2 + .0085
        cols = ("Accent", "White", "Curtain")
        for i in range(3):  # a ring in three pieces, so that you can see it turn
            out.append(arc(RI * .46, RI * .72, i * 120 + 8, i * 120 + 112, yr - .004, yr + .0025, cols[i], 20 if hero else 6))
        for a0 in (-52, 128):
            out.append(arc(RI + hh * .44, RI + hh * .54, a0, a0 + 104, ys_ - .006, ys_ + .0012, "White", 30 if hero else 8))
        if hero:  # moulded on: the maker above, the gum below
            for word, mid_a, size in (("KAURI", 90, .056), ("NORTHERN GUM", 270, .026)):
                adv = [size * {"I": .36, "M": .92, "N": .80, " ": .40, "G": .80, "O": .82}.get(ch, .72) for ch in word]; rr = RI + hh * (.36 if size > .04 else .44); at = -sum(adv) / 2
                for ch, w_ in zip(word, adv):
                    if ch != " ":
                        g = text(ch, size, .0008, "White").scale(-1, -1, 1).move(0, ys_ - .0015, rr).rot("y", 90 - (mid_a + math.degrees((at + w_ / 2) / rr))); g.ang = 0; out.append(g)
                    at += w_
        c.add(*out, node="wheel_" + tag)
        n = 40 if hero else 12
        drum = [lathe([(0, -W * .52), (.120, -W * .56), (.200, -W * .44), (.212, -W * .30), (.212, W * .10), (0, W * .10)], n, "y", "Carbon")]
        if tag == "F":
            arcs = lambda r0, r1, y0, y1, m: arc(r0, r1, 48, 132, y0, y1, m, 26 if hero else 8)
            drum += [arcs(RT + .030, RT + .038, -.186, .040, "Trim"), *[arc(RT + .0375, RT + .0395, a0, a0 + 3.2, -.180, .034, "Accent", 3) for a0 in (52, 124.8)]]
            drum.append(prism(rpoly([(-.05, .10), (-.12, .34), (-.255, RT * .80, .02), (-.17, RT * .985, .03), (.17, RT * .985, .03), (.255, RT * .80, .02), (.12, .34), (.05, .10)], 3), "y", -.186, -.179, "Trim"))
        c.add(*drum, node="caliper_" + tag)
    return c
