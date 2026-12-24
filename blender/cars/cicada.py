"""Holloway Cicada 302 '70: a short, square-shouldered coupe with its eyes at the corners. Built for six weeks, every seventeen years."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.70
FX, RX = 1.37, -1.33
RF, RR = .332, .345
META = dict(id="cicada", len=4.62, w=1.88, h=1.30, mid=-.06, wb=WB,
            axles=[dict(x=FX, y=.770, r=RF, w=.215, kit="F", steer=True), dict(x=RX, y=.765, r=RR, w=.255, kit="R")],
            exhaust=[[-.80, .97, .235], [-.80, -.97, .235]], head=[[2.12, .670, .600]], tail=[[-2.34, .60, .755]], eye=[-.40, .36, 1.060], rhd=False, popup=False)


def cicada(s, hero=True):
    """The badge, seen from above with the wings folded back: [(outline, material)], head towards +a."""
    body = spline_poly([(1.02, 0), (.98, .26), (.72, .30), (.40, .27), (-.10, .23), (-.62, .10), (-.80, 0), (-.62, -.10), (-.10, -.23), (.40, -.27), (.72, -.30), (.98, -.26)], 40 if hero else 12)
    wing = spline_poly([(.52, .16), (.40, .40), (-.20, .62), (-.92, .54), (-1.34, .30), (-1.10, .13), (-.30, .16)], 36 if hero else 10)
    return body * s, wing * s


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.78, .235, .012), 0, .35, 1, {}), "Paint2": ((.014, .014, .016), 0, .45, .3, {}), "Rim": ((.20, .205, .215), .5, .35, .4, {}), "Rim2": ((.05, .05, .055), .8, .4, 0, {}), "Seat": (.030, .028, .028), "Accent": (.62, .010, .008), "Cone": ((.80, .30, .03), 0, .10, 1, {})}
    nu = (12, 78, 12) if hero else (4, 21, 4); ns, nc = (5, 6) if hero else (2, 2); n = 40 if hero else 12; nt = 8 if hero else 5
    zt = [(2.25, .754), (2.08, .806), (1.55, .842), (.95, .868), (.50, .885), (-1.1, .905), (-1.55, .930), (-2.05, .944), (-2.37, .918)]
    zf = [(2.25, .748), (2.08, .802), (1.75, .868), (1.35, .896), (.85, .882), (.25, .856), (-.35, .852), (-.78, .895), (-1.10, .978), (-1.45, 1.000), (-1.80, .965), (-2.10, .938), (-2.37, .910)]
    B = Loft(2.25, -2.37, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.25, .46), (.5, .50), (-2.37, .50)], z=[(a, b - .001) for a, b in zt], r=.4),
        dict(y=[(2.25, .775), (1.4, .808), (.3, .782), (-.4, .768), (-1.3, .835), (-2.37, .785)], z=zf, r=.20),
        dict(y=[(2.25, .860), (1.45, .930), (.5, .900), (-.35, .880), (-1.20, .968), (-1.75, .958), (-2.37, .882)], z=[(2.25, .672), (1.4, .745), (.3, .720), (-.40, .712), (-1.20, .826), (-1.9, .822), (-2.37, .795)], r=.13),
        dict(y=[(2.25, .855), (1.45, .915), (.4, .872), (-.35, .855), (-1.20, .938), (-2.37, .872)], z=[(2.25, .56), (.2, .555), (-2.37, .62)], r=.35),
        dict(y=[(2.25, .880), (1.4, .905), (0, .880), (-1.3, .918), (-2.37, .868)], z=[(2.25, .36), (0, .325), (-1.3, .34), (-2.37, .41)], r=.30),
        dict(y=[(2.25, .79), (0, .815), (-2.37, .77)], z=[(2.25, .245), (0, .205), (-1.4, .215), (-2.37, .325)], r=.2),
        dict(y=0, z=[(2.25, .245), (0, .205), (-1.4, .215), (-2.37, .325)], r=.1)],
        front=dict(d=.24, p=4.6, prof=[(.20, .24), (.33, .150), (.46, .105), (.60, .045), (.72, .0), (.84, .02)], blend=.60),
        rear=dict(d=.18, p=5.2, prof=[(.28, .15), (.44, .03), (.56, .010), (.74, .035), (.86, .012), (.97, .0)], blend=.50),
        flares=[dict(x=FX, z=RF, r=.384, a=.018, w=.055, zmax=.72, box=.4), dict(x=RX, z=RR, r=.397, a=.020, w=.060, zmax=.80, box=.4)], nu=nu, ns=ns, nc=nc)
    zr = [(.58, 1.185), (.36, 1.232), (-.02, 1.286), (-.62, 1.292), (-.92, 1.262), (-1.12, 1.165), (-1.50, .925)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.66, -1.50, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.70, .40), (-1.50, .42)], z=lr(.008), r=.45),
        dict(y=[(.70, .575), (-.6, .580), (-1.50, .600)], z=lr(.040), r=.32),
        dict(y=[(.70, .645), (-.5, .655), (-1.50, .660)], z=[(.70, 1.08), (-.2, 1.168), (-.7, 1.160), (-1.05, 1.06), (-1.50, .900)], r=.28),
        dict(y=[(.70, .775), (-.4, .765), (-1.1, .790), (-1.50, .770)], z=.875, r=.2),
        dict(y=[(.70, .775), (-.4, .765), (-1.1, .790), (-1.50, .770)], z=.68, r=.1), dict(y=0, z=.68, r=.1)],
        front=dict(d=.20, p=3.2, prof=[(.68, -.08), (.88, .02), (1.05, .185), (1.22, .405), (1.32, .55)]),
        rear=dict(d=.22, p=4.0, prof=[(.68, .0), (.90, .0), (1.0, .16), (1.18, .70), (1.30, 1.10)]),
        nu=(nu[0], 44 if hero else 11, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.680, .920, .05), (-.555, 1.216, .08), (.555, 1.216, .08), (.680, .920, .05)], 6)
    rw = rpoly([(-.560, .985, .05), (-.495, 1.215, .06), (.495, 1.215, .06), (.560, .985, .05)], 6)
    w1 = rpoly([(.345, .925, .03), (.062, 1.206, .06), (-.570, 1.222, .03), (-.600, .925, .02)], 6)
    w2 = rpoly([(-.640, .925, .02), (-.612, 1.219, .03), (-.800, 1.190, .06), (-.945, 1.010, .05), (-.930, .935, .03)], 6)
    wins = [(ws, "x", -.2, 1.6, False), (rw, "x", -2.6, -.75, False), (w1, "y", .50, 1.3, True), (w2, "y", .50, 1.3, True)]
    door = rpoly([(.470, .290, .05), (.505, .84, .03), (.440, .900), (.085, 1.249, .06), (-.600, 1.252, .03), (-.642, .84), (-.642, .290, .05)], 5)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.868, 2), (0, .892)))
    glasshouse(c, G, wins, frame=.014, frame_mat="Chrome", extra=[inter(g, above) for g in groove(door, .006, "y", .55, 1.3)] if hero else ())
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, RF, .384), (RX, RR, .397)], inner=.42)
    body = cut(body, bevel(box(-.42, 0, .83, 2.05, 1.46, 1.00, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(door, .0065, "y", .74, 1.4)])
        hood = rpoly([(2.6, -.735), (.640, -.745, .04), (.640, .745, .04), (2.6, .735)], 5); deck = rpoly([(-1.480, -.700, .04), (-3, -.700), (-3, .700), (-1.480, .700, .04)], 5)
        hi_ = prism(np.array([(-3, .84), (.62, .84), (1.4, .80), (3, .715), (3, 2), (-3, 2)]), "y", -2, 2, "Gap")
        body = cut(body, inter(ring_prism(hood, .0065, "z", .60, 1.3, "Gap"), hi_), inter(ring_prism(deck, .0065, "z", .70, 1.3, "Gap"), hi_))
        for k in range(9):  # cowl vent
            y = -.36 + k * .09; body = cut(body, B.pocket(prism(rpoly([(.665, y - .034, .005), (.683, y - .034, .005), (.683, y + .034, .005), (.665, y + .034, .005)], 2), "z", .7, 1.3), .012, "Gap", "Gap"))
    # vents behind each door: air for the back brakes, and a second pair low on the wings
    for o, d in ((rpoly([(-.735, .600, .015), (-.700, .755, .015), (-.800, .790, .015), (-.850, .600, .015)], 4), .045), (rpoly([(.955, .455, .008), (.935, .585, .008), (.905, .585, .008), (.925, .455, .008)], 3), .022), (rpoly([(.895, .455, .008), (.875, .585, .008), (.845, .585, .008), (.865, .455, .008)], 3), .022)):
        p = side(o); body = cut(body, B.pocket(p, d, "Paint2", "Mesh"), B.pocket(p.flipy(), d, "Paint2", "Mesh"))
    # ---- the face: eyes at the corners, a ribbed mouth between them
    xg = lambda y, z: B.x_at(y, z)
    go = rpoly([(-.450, .690, .035), (.450, .690, .035), (.355, .478, .050), (-.355, .478, .050)], 6); body = cut(body, panel_x(B, go, .045, "Trim", "Gloss"))
    c.add(on_x(B, offset(go, .012), -.004, "Chrome", minus=offset(go, .001)))
    for k in range(8 if hero else 4):  # ribs
        z = .502 + k * (.0242 if hero else .055); w = .350 + (z - .478) * .40
        c.add(tube([(xg(y, z) - .026 + .018 * (1 - (y / w) ** 2), y, z) for y in np.linspace(-w, w, 15 if hero else 5)], .0068, 6 if hero else 4, "Paint2"))
    HY, HZ, HR = .668, .590, .088
    for s in (1, -1):
        eo = rpoly([(s * (HY - .150), .486, .06), (s * (HY - .150), .696, .06), (s * (HY + .145), .696, .06), (s * (HY + .145), .486, .06)], 6); body = cut(body, panel_x(B, eo, .045, "Paint2", "Paint2"))
        x = xg(HY, HZ) - .012
        c.add(lathe([(HR - .004, -.060), (HR + .034, -.050), (HR + .034, .002), (HR + .020, .014), (HR - .002, .004)], n, "x", "Accent").move(x, s * HY, HZ), lathe([(HR - .004, -.03), (HR + .009, -.03), (HR + .009, .012), (HR + .002, .018), (HR - .004, .012)], n, "x", "Chrome").move(x, s * HY, HZ),
              cyl((x - .018, s * HY, HZ), HR - .003, .008, "x", n, "Head"), sphere((x - .008, s * HY, HZ), HR - .004, 20 if hero else 8, "Lens", .34, 1, 1))
        # split bumper, one half to each side
        pth = end_path(B, .452, 1.93, True, 61 if hero else 17); P, N = pth; k = (P[:, 1] * s > .385); c.add(band((P[k], N[k]), bar_section(.424, .478, .046, r=.020, n=4), "Chrome"))
        io = rpoly([(s * .50, .372, .010), (s * .50, .408, .010), (s * .74, .408, .010), (s * .74, .372, .010)], 3); c.add(on_x(B, io, -.004, "Amber"), on_x(B, offset(io, .007), -.002, "Trim", minus=offset(io, -.001)))
    lo = rpoly([(-.42, .285, .02), (-.42, .372, .02), (.42, .372, .02), (.42, .285, .02)], 4); body = cut(body, panel_x(B, lo, .06, "Trim", "Mesh"))
    pc = end_path(B, .275, 1.80, True, 51 if hero else 13); c.add(band(pc, rpoly([(-.05, .285), (.004, .285, .006), (.040, .170, .006), (.028, .162, .005), (-.05, .220)], 3), "Paint2", .012))
    # ---- bonnet: a long tapering back, open towards the windscreen
    hp = [(.735, .205, .058), (.90, .200, .060), (1.20, .178, .050), (1.50, .145, .032), (1.80, .100, .008)]; rows = []
    X = np.linspace(.735, 1.88, 22 if hero else 6); fw, fh = Fn([(a, w) for a, w, _ in hp]), Fn([(a, h) for a, _, h in hp])
    for x in X:
        w, h = float(fw(x)), float(fh(x)); t = np.linspace(-1, 1, 17 if hero else 7); row = [(x, w * q, B.z_at(x, w * q) - .012 + (h + .012) * float(smooth(1.0, .72, abs(q))) - .003 * q * q) for q in t]
        rows.append(row + [(x, w, B.z_at(x, w) - .040), (x, -w, B.z_at(x, w) - .040)])
    sp = skin(rows, "Paint2"); sp.ang = 40; mouth = prism(rpoly([(-.165, .896, .006), (-.150, .932, .012), (.150, .932, .012), (.165, .896, .006)], 4), "x", .5, .80, "Gap")
    sp = cut(sp, mouth); c.add(sp)
    if hero:
        for s in (1, -1):
            t = text("302", .046, .002, "Paint", bold=.002); q0, V = .845, t.V.copy()  # laid on the flank of the scoop, following its facets
            for i, (u, d, v) in enumerate(V):
                x = .98 - s * u; w, h = float(fw(x)), float(fh(x)); Q = np.linspace(0, 1, 9); Z = [B.z_at(x, w * q) - .012 + (h + .012) * float(smooth(1.0, .72, q)) - .003 * q * q for q in Q]
                k = 6 if q0 < .875 else 7; ty, tz = w * (Q[k] - Q[k + 1]), Z[k] - Z[k + 1]; ln = math.hypot(ty, tz); ty, tz = ty / ln, tz / ln; y0, z0 = w * q0, float(np.interp(q0, Q, Z)); o = .0012 - d
                yy = y0 + ty * v; zz = float(np.interp(yy / w, Q, Z)); t.V[i] = (x, s * (yy + tz * o), zz - ty * o)
            c.add(t)
            for x, y in ((2.02, .56),):  # bonnet pins
                z = B.z_at(x, y); c.add(cyl((x, s * y, z + .003), .022, .006, "z", 20, "Chrome"), cyl((x, s * y, z + .012), .005, .022, "z", 8, "Chrome"), tube([(x - .012, s * y, z + .014), (x + .030, s * (y + .010), z + .012), (x + .030, s * (y - .010), z + .012), (x - .012, s * y, z + .014)], .0022, 5, "Chrome"))
    # ---- tail: ribbed lamps either side of the filler, all in a shallow black tray
    to = rpoly([(-.800, .672, .03), (-.818, .850, .03), (.818, .850, .03), (.800, .672, .03)], 5); body = cut(body, panel_x(B, to, .030, "Paint2", "Paint2", False))
    for s in (1, -1):
        for k in range(7 if hero else 4):  # seven ribs, thinner towards the middle
            y0 = .300 + k * (.069 if hero else .118); w = (.036 + .002 * k) if hero else .085; q = rpoly([(s * y0, .694, .008), (s * y0, .828, .008), (s * (y0 + w), .828, .008), (s * (y0 + w), .694, .008)], 3); c.add(on_x(B, q, .012, "Tail", False))
        q = rpoly([(s * .285, .684, .012), (s * .285, .838, .012), (s * .790, .838, .012), (s * .790, .684, .012)], 4); c.add(on_x(B, offset(q, .003), .018, "Chrome", False, minus=offset(q, -.005)))
    xr = B.x_at(0, .76, False)
    c.add(lathe([(0, -.030), (.074, -.030), (.074, .010), (.062, .018), (0, .018)], n, "x", "Chrome").rot("z", 180).move(xr - .004, 0, .762), cyl((xr - .024, 0, .762), .055, .004, "x", n, "Paint2"))
    if hero:
        bo, wo = cicada(.036); R90 = lambda o: np.c_[o[:, 1], o[:, 0]] + np.array([0, .765])
        c.add(prism(R90(bo), "x", xr - .030, xr - .024, "Chrome"), *[prism(R90(wo) * np.array([s, 1]), "x", xr - .028, xr - .024, "Brass") for s in (1, -1)], *[sphere((xr - .029, s * .0082, .765 + .031), .0042, 10, "Accent") for s in (1, -1)])
        c.add(script(B, "HOLLOWAY", .044, 0, .632, bold=.002))
    pr = end_path(B, .520, -2.02, False, 61 if hero else 17); P, N = pr
    for s in (1, -1):
        k = P[:, 1] * s > .300; c.add(band((P[k], N[k]), bar_section(.490, .552, .044, r=.022, n=4), "Chrome"))
    c.add(plate(B.x_at(0, .53, False) - .014, .530, False, .50, .115, "Trim"))
    for y in (-.40, .40):
        c.add(bevel(box(B.x_at(abs(y), .605, False) - .002, y, .605, .02, .11, .030, "Reverse"), .004, 1))
    # ---- slats across the back window, like the back of the insect
    m = 8 if hero else 6
    for k in range(m):
        t = (k + .35) / (m - .1); z = 1.228 - .252 * t; w = .520 + .060 * t; Y = np.linspace(-w, w, 15 if hero else 5); rows = []
        for y in Y:
            x = G.x_at(y, z, False); rows.append([(x + .012, y, z + .024), (x - .072, y, z + .012), (x - .073, y, z + .006), (x + .012, y, z + .018)])
        c.add(skin(rows, "Paint2"))
    for s in (1, -1):
        e = [(G.x_at(s * w, z, False), s * w, z) for z, w in zip(np.linspace(1.240, .965, 10 if hero else 4), np.linspace(.518, .584, 10 if hero else 4))]; c.add(skin([[(x - .004, y - s * .008, z - .004), (x - .012, y - s * .008, z + .030), (x - .012, y + s * .008, z + .030), (x - .004, y + s * .008, z - .004)] for x, y, z in e], "Paint2"))
    # ---- wing on two feet, tips turned down to the shoulders
    a = pt.airfoil(.215, .085, 16 if hero else 7, .035); rows = []
    for t in np.linspace(-1, 1, 25 if hero else 9):
        k = float(smooth(.80, 1.0, abs(t))); rows.append(np.c_[-2.115 + a[:, 0] - .030 * t * t, np.full(len(a), t * .845), 1.058 - a[:, 0] * .16 + a[:, 1] * (1 - .35 * k) - .088 * k])
    c.add(skin(rows, "Paint2"))
    for y in (.44, -.44):
        zz = B.z_at(-2.20, abs(y)); c.add(bevel(prism(rpoly([(-2.135, zz - .01), (-2.160, 1.056, .01), (-2.275, 1.070, .01), (-2.290, zz - .01)], 3), "y", y - .011, y + .011, "Paint2"), .004, 1))
    # ---- colours: a band under the shoulder that turns up over the tail
    st_ = [(prism(np.array(np.r_[np.c_[SX := np.linspace(1.74, -1.72, 40), (SZ := Fn([(1.74, .690), (1.0, .690), (.3, .672), (-.4, .668), (-.9, .720), (-1.30, .770), (-1.72, .778)])(SX)) + .021], [(-1.90, 1.02), (-2.10, 1.02), (-1.80, .735)], np.c_[SX, SZ - .021][::-1]]), "y", lo_, hi__), "Paint2") for lo_, hi__ in ((.30, 1.2), (-1.2, -.30))]
    over = prism(np.array([(-1.88, -1), (-2.08, -1), (-2.08, 1), (-1.88, 1)]), "z", .885, 1.2)
    # script(302) sits in a gap in the band
    gap_ = prism(np.array([(1.055, .5), (1.055, .8), (.700, .8), (.700, .5)]), "y", -2, 2)
    body_parts = split_multi(body, [(cut(p, gap_), m_) for p, m_ in st_] + [(over, "Paint2")]); c.add(*body_parts)
    if hero:
        for s in (1, -1):
            t = text("CICADA", .058, .0022, "Paint2", bold=.003); t = t.rot("z", 180) if s > 0 else t; t = t.move(.878, 0, .668); t.V[:, 1] += s * (np.array([B.y_at(p[0], p[2]) for p in t.V]) + .001); c.add(t)
            # the badge on the pillar behind the glass
            bo, wo = cicada(.048); f = lambda o: np.c_[-o[:, 0] * -.86 - o[:, 1] * .5, o[:, 0] * .5 + o[:, 1] * .86] + np.array([-1.075, .985])
            for o, m_, h in ((wo, "Brass", .003), (wo * np.array([1, -1]), "Brass", .003), (bo, "Chrome", .005)):
                q = prism(f(o), "y", 0, h, m_); q.V[:, 1] = s * (q.V[:, 1] + np.array([G.y_at(p[0], p[2]) for p in q.V])); q.T = q.T if s > 0 else q.T[:, ::-1]; q.src = None; c.add(q)
            for e in (.21, -.21):
                p = f(np.array([[.90, e]]) * .048)[0]; c.add(sphere((p[0], s * (G.y_at(p[0], p[1]) + .005), p[1]), .0052, 10, "Accent"))
        c.add2(handle(B, -.470, .790, .135, .022, "Chrome"))
        c.add(*wipers(G, .940, ((-.56, -.04), (.02, .56))))
        c.add2(B.sheet(-.003, side(rpoly([(2.02, .555, .008), (2.02, .592, .008), (1.90, .592, .008), (1.90, .555, .008)], 3), .6), mat="Amber"), B.sheet(-.003, side(rpoly([(-2.10, .640, .008), (-2.10, .676, .008), (-1.98, .676, .008), (-1.98, .640, .008)], 3), .6), mat="Tail"))
        c.add(tube([(1.02, -.700, B.z_at(1.02, .70)), (.985, -.700, B.z_at(1.02, .70) + .62)], .0022, 5, "Chrome"), cyl((1.02, -.700, B.z_at(1.02, .70) + .004), .012, .012, "z", 12, "Chrome"))
    # ---- mirrors, side pipes, floor
    c.add2(pt.mirror_stalk(.205, .905, .985, .125, .150, .090, (.215, .775, .900), "Paint", hero, .028))
    py = .890
    for s in (1, -1):
        c.add(tube(bsp([(.905, s * .62, .245), (.880, s * .80, .240), (.80, s * py, .236), (.60, s * py, .236), (-.55, s * py, .236), (-.74, s * py, .236), (-.80, s * (py + .035), .236), (-.835, s * (py + .080), .236)], 40 if hero else 12), .043, 16 if hero else 7, "Chrome"),
              cyl((-.838, s * (py + .084), .236), .037, .004, "x", 16 if hero else 7, "Gap").rot("z", -s * 48, (-.838, s * (py + .084), .236)))
        if hero:
            for x in np.linspace(.62, -.55, 14):  # heat shield, slotted
                c.add(bevel(box(x, s * (py + .046), .240, .062, .006, .050, "Trim"), .003, 1))
    c.add(box(-.02, 0, .232, 3.6, 1.36, .07, "Liner"))
    # ---- cabin: a lever with something in the knob
    interior(c, -.40, .485, .56, seat_mat="Seat", w=.36, dash_x=.20, dash_z=.870, dash_len=.30)
    c.add(rear_seat(-1.02, .50, .50, back=.36, hero=hero), bevel(box(-.20, 0, .40, 1.05, .20, .16, "Interior"), .03, 2))
    c.add(tube([(.0, .0, .46), (-.02, .0, .58), (-.055, .0, .70)], .008, 7, "Chrome"), sphere((-.058, 0, .722), .027, 18 if hero else 6, "Cone"))
    k = dict(rim_r=.190, tyre_kw=dict(letters="HARLAN 60" if hero else None))
    rk = lambda d: dict(style="slot", n=8, dish=d, center=.004, lip=.012, bolts=5, spoke_w=.72, mat="Rim", barrel="Rim2", cap="Chrome")
    c.wheels(dict(R=RF, W=.215, rim_kw=rk(.036), **k), dict(R=RR, W=.255, rim_kw=rk(.052), **k))
    for t, W in (("F", .215), ("R", .255)):  # bright trim rings
        c.add(lathe([(.158, W * .5 - .020), (.170, W * .5 - .004), (.186, W * .5 + .002), (.1985, W * .5 - .002), (.196, W * .5 - .012), (.170, W * .5 - .020)], 56 if hero else 18, "y", "Chrome"), node="wheel_" + t)
    return sober(c)
