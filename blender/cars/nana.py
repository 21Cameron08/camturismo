"""Kazehaya Nana RT '93: a low, rounded coupe with nothing in its engine that goes up and down, and seven lamps across the tail."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.44
FX, RX = 1.23, -1.21
RF, RR = .316, .322
POP = dict(x=1.560, y=.520, z=.681, a=.80)  # the lamps hinge here and rise by a radians
# the trim of the windscreen pillars as the driver sees it, a little inside the skin, a strip along each window. The game draws it in the driver's view only
PILLAR = [[[0.582, 0.637, 0.822], [0.504, 0.617, 0.87], [0.425, 0.596, 0.916], [0.345, 0.573, 0.961], [0.264, 0.549, 1.004], [0.183, 0.524, 1.045], [0.101, 0.498, 1.085], [0.019, 0.47, 1.124], [-0.064, 0.442, 1.16]], [[0.517, 0.668, 0.834], [0.445, 0.649, 0.878], [0.372, 0.628, 0.921], [0.299, 0.605, 0.963], [0.226, 0.581, 1.003], [0.154, 0.555, 1.043], [0.081, 0.526, 1.082], [0.008, 0.496, 1.119], [-0.065, 0.464, 1.156]]]


def dial(y, z, x, r):
    """Marks and a needle for the white rev counter, as strokes. Only the driver ever sees them."""
    at = lambda a, k: [round(x, 4), round(y - r * k * math.cos(math.radians(a)), 4), round(z + r * k * math.sin(math.radians(a)), 4)]
    return [dict(m="Accent" if k > 6 else "Gloss", r=.0011 if k % 2 else .0016, p=[at(225 - k * 33.75, .64), at(225 - k * 33.75, .90)]) for k in range(9)] + [dict(m="Accent", r=.0014, p=[at(198, -.14), at(198, .74)]), dict(m="Gloss", r=.0045, p=[at(0, -.05), at(0, .05)])]


META = dict(id="nana", len=4.30, w=1.79, h=1.23, mid=-.02, wb=WB,
            axles=[dict(x=FX, y=.745, r=RF, w=.222, kit="F", steer=True), dict(x=RX, y=.752, r=RR, w=.255, kit="R")],
            exhaust=[[-2.20, -.46, .235]], head=[[1.79, .518, .731]], tail=[[-2.12, .45, .690]], eye=[-.45, -.36, 1.000], inside=dial(-.407, .812, .1115, .039) + [dict(m="Interior", r=0.016, p=[[x, s * y, z] for x, y, z in q]) for q in PILLAR for s in (1, -1)], rhd=True, popup=True, pop=[POP["x"], POP["y"], POP["z"], POP["a"]])


def rotor(s, n=60):
    """The badge: a triangle that has eaten well. (a, b), one corner up."""
    A = np.linspace(0, 2 * math.pi, n, endpoint=False); r = 1 + .115 * np.cos(3 * A)
    return np.c_[np.sin(A) * r, np.cos(A) * r] * s


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.80, .52, .02), 0, .30, 1, {}), "Paint2": ((.016, .016, .018), 0, .45, .3, {}), "Rim": ((.30, .20, .10), .8, .32, .4, {}), "Rim2": ((.10, .09, .08), .8, .4, 0, {}), "Seat": (.030, .028, .030), "Accent": (.62, .03, .02)}
    nu = (16, 80, 16) if hero else (5, 21, 5); ns, nc = (5, 7) if hero else (2, 2); n = 40 if hero else 12
    # ---- body: no straight line anywhere on it
    zt = [(2.13, .520), (2.02, .575), (1.70, .652), (1.23, .722), (.80, .778), (.30, .828), (-1.0, .868), (-1.60, .890), (-1.98, .900), (-2.17, .872)]
    B = Loft(2.13, -2.17, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.13, .36), (1.2, .40), (0, .46), (-2.17, .44)], z=[(a, b - .004) for a, b in zt], r=.5),
        dict(y=[(2.13, .56), (1.70, .640), (1.23, .672), (.60, .672), (0, .672), (-.50, .690), (-1.21, .735), (-1.75, .700), (-2.17, .600)], z=[(2.13, .500), (1.90, .604), (1.60, .698), (1.23, .762), (.80, .774), (.30, .796), (-.40, .832), (-1.21, .886), (-1.75, .892), (-2.17, .848)], r=.46),
        dict(y=[(2.13, .70), (1.75, .815), (1.23, .858), (.60, .828), (0, .805), (-.50, .824), (-1.21, .880), (-1.75, .848), (-2.17, .735)], z=[(2.13, .435), (1.23, .610), (.40, .650), (-.40, .672), (-1.21, .720), (-2.17, .690)], r=.44),
        dict(y=[(2.13, .73), (1.75, .835), (1.23, .862), (.40, .806), (-.40, .806), (-1.21, .884), (-1.75, .860), (-2.17, .765)], z=[(2.13, .330), (1.23, .415), (0, .400), (-1.21, .455), (-2.17, .470)], r=.45),
        dict(y=[(2.13, .70), (1.75, .820), (1.23, .848), (0, .836), (-1.21, .866), (-2.17, .740)], z=[(2.13, .205), (0, .205), (-1.21, .222), (-2.17, .330)], r=.30),
        dict(y=[(2.13, .62), (0, .780), (-2.17, .66)], z=[(2.13, .135), (0, .140), (-1.40, .160), (-2.17, .262)], r=.2),
        dict(y=0, z=[(2.13, .135), (0, .140), (-1.40, .160), (-2.17, .262)], r=.1)],
        front=dict(d=.50, p=2.75, prof=[(.12, .10), (.20, .015), (.30, .0), (.40, .015), (.48, .070), (.54, .150)], blend=.70),
        rear=dict(d=.40, p=3.1, prof=[(.24, .13), (.38, .035), (.55, .0), (.70, .015), (.82, .045), (.89, .010)], blend=.55),
        flares=[dict(x=FX, z=RF, r=.362, a=.016, w=.070, zmax=.70, box=.35), dict(x=RX, z=RR, r=.370, a=.018, w=.075, zmax=.80, box=.35)], nu=nu, ns=ns, nc=nc)
    # ---- the bubble: two shallow domes in the roof, one over each head
    xf, xr = .86, -1.90; ffp = [(.60, -.04), (.80, .0), (.95, .285), (1.08, .545), (1.17, .745), (1.24, .90)]; ff = Fn(ffp)
    line = [(.110, 1.174), (-.06, 1.205), (-.27, 1.226), (-.50, 1.230), (-.78, 1.203), (-1.07, 1.134), (-1.36, 1.038), (-1.64, .943), (-1.90, .862)]
    X_ = lambda x, z: float(xr + (x - xr) * (xf - xr) / (xf - float(ff(z)) - xr))
    zr = [(X_(x, z), z) for x, z in line]; zr[0] = (xf, line[0][1]); lr = lambda d, e=0: [(a, max(b - d, .84 + e)) for a, b in zr]
    G = Loft(xf, xr, [
        dict(y=0, z=[(a, b - e) for (a, b), e in zip(zr, (.0, .003, .013, .018, .018, .016, .010, .004, .0))], r=.5),  # the valley between the domes fades out at both ends
        dict(y=[(xf, .24), (-.3, .27), (-1.2, .20), (xr, .16)], z=zr, r=.5),
        dict(y=[(xf, .490), (-.10, .520), (-.9, .505), (xr, .430)], z=lr(.030), r=.42),
        dict(y=[(xf, .600), (-.10, .628), (-.9, .608), (xr, .520)], z=[(a, .80 + (b - .80) * .66) for a, b in zr], r=.40),
        dict(y=[(xf, .752), (-.10, .752), (-.9, .748), (xr, .640)], z=.80, r=.2),
        dict(y=[(xf, .752), (-.10, .752), (-.9, .748), (xr, .640)], z=.62, r=.1), dict(y=0, z=.62, r=.1)],
        front=dict(d=.40, p=2.45, prof=ffp), rear=dict(d=.40, p=2.6, prof=[(.60, .0), (1.3, .0)]),
        nu=(nu[0], 52 if hero else 12, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.655, .830, .07), (-.485, 1.134, .08), (.485, 1.134, .08), (.655, .830, .07)], 7)
    w1 = rpoly([(.530, .846, .03), (.040, 1.128, .10), (-.585, 1.160, .03), (-.620, .858, .02)], 7)
    w2 = rpoly([(-.705, .862, .02), (-.673, 1.158, .02), (-.890, 1.108, .10), (-1.245, .905, .05), (-1.225, .872, .02)], 7)
    hg = rpoly([(-.880, -.440, .07), (-.880, .440, .07), (-1.610, .400, .10), (-1.610, -.400, .10)], 7)
    wins = [(ws, "x", -.12, 1.9, False), (hg, "z", .85, 1.6, False), (w1, "y", .40, 1.3, True), (w2, "y", .40, 1.3, True)]
    door = rpoly([(.400, .235, .06), (.480, .560, .16), (.440, .800, .03), (.395, .860), (.020, 1.156, .10), (-.615, 1.190, .03), (-.655, .800), (-.705, .520, .16), (-.605, .235, .06)], 6)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.800, 2), (0, .826)))
    hatch = rpoly([(-.810, -.500, .08), (-.810, .500, .08), (-1.400, .560, .10), (-1.990, .560, .06), (-1.990, -.560, .06), (-1.400, -.560, .10)], 6)
    ex = [inter(g, above) for g in groove(door, .0055, "y", .42, 1.3)] + [cut(ring_prism(hatch, .0055, "z", .86, 1.6, "Gap"), G.solid(.03, "Gap"))] if hero else ()
    glasshouse(c, G, wins, frame=.013, frame_mat="Trim", extra=ex)
    # ---- body cuts
    body = arches(B.solid(0, "Paint"), hero, [(FX, RF, .362), (RX, RR, .370)], inner=.40)
    body = cut(body, prism(rpoly([(-1.51, -.69, .06), (-1.51, .69, .06), (.34, .69, .10), (.64, .40, .16), (.64, -.40, .16), (.34, -.69, .10)], 5), "z", .32, 1.32, "Interior"), inter(G.solid(.030, "Interior"), box(1.0, 0, .9, 2.0, 2.0, .8, "Interior")))  # and a dark shelf under the glass
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(door, .0055, "y", .66, 1.4)])
        hood = rpoly([(1.905, -.330, .12), (1.560, -.372, .05), (.780, -.655, .10), (.520, -.640, .06), (.520, .640, .06), (.780, .655, .10), (1.560, .372, .05), (1.905, .330, .12)], 6)
        body = cut(body, ring_prism(hood, .0055, "z", .50, 1.3, "Gap"), cut(ring_prism(hatch, .0055, "z", .80, 1.6, "Gap"), prism(np.array([(-1.55, -1), (0, -1), (0, 1), (-1.55, 1)]), "z", 0, 2)))
        bump = [cut(prism(stroke([(a, z0), (b, z1)], .0055), "y", -2, 2, "Gap"), B.solid(.014, "Gap")) for a, b, z0, z1 in ((1.560, 3, .455, .455), (-1.530, -3, .520, .520))]
        body = cut(body, *bump)
        for s in (1, -1):  # fuel flap on the left, nothing to match it on the right
            if s > 0:
                body = cut(body, cut(prism(rotor(.074) + np.array([-1.335, .755]), "y", .6, 1.2, "Gap"), prism(rotor(.069) + np.array([-1.335, .755]), "y", .5, 1.3), B.solid(.012, "Gap")))
    # ---- nose: one wide mouth, a duct at each corner, lamps let into the bumper
    mouth = rpoly([(-.400, .205, .05), (-.445, .300, .07), (-.330, .372, .08), (.330, .372, .08), (.445, .300, .07), (.400, .205, .05)], 7); body = cut(body, panel_x(B, mouth, .11, "Liner", "Mesh"))
    for s in (1, -1):
        d = rpoly([(s * .520, .200, .03), (s * .545, .312, .04), (s * .705, .300, .05), (s * .690, .205, .03)], 5); body = cut(body, panel_x(B, d, .07, "Liner", "Mesh", far=.9))
        l = rpoly([(s * .470, .392, .020), (s * .480, .448, .025), (s * .690, .438, .030), (s * .715, .372, .025), (s * .600, .368, .020)], 5); body = cut(body, panel_x(B, l, .022, "Trim", "Gloss", far=.9))
        c.add(on_x(B, rpoly([(s * .612, .373, .004), (s * .612, .438, .004), (s * .687, .434, .026), (s * .710, .375, .021)], 5), .012, "Amber", far=.9), B.sheet(.003, prism(l, "x", .9, 4), mat="Lens"))
        if hero:
            c.add(cyl((B.x_at(s * .545, .412) - .016, s * .545, .412), .021, .010, "x", 20, "Drl"))
    lip = end_path(B, .165, 1.62, True, 61 if hero else 15); c.add(band(lip, rpoly([(-.05, .182), (.004, .182, .004), (.030, .134, .005), (.026, .124, .004), (-.05, .124)], 3), "Paint2", .010))
    # ---- lamps in the bonnet: closed they are part of the wing, open they look slightly surprised
    lid_o = rpoly([(1.812, .412, .030), (1.566, .404, .016), (1.566, .634, .016), (1.782, .624, .040)], 6); hole = prism(lid_o, "z", .45, 1.2)
    for s, tag in ((1, "L"), (-1, "R")):
        body = cut(body, B.pocket(hole if s > 0 else hole.flipy(), .135, "Trim", "Trim"))
        lid = B.sheet(.0005, prism(offset(lid_o, -.004), "z", .45, 1.2), mat="Paint")
        tray = B.sheet(.008, prism(offset(lid_o, -.006), "z", .45, 1.2), mat="Trim"); tray.T = tray.T[:, ::-1]  # the inside of the lid
        # the lamp itself, drawn as it stands when open, then folded down with the lid
        px, pz, an = POP["x"], POP["z"], math.degrees(POP["a"]); fx, zt_ = px + .226, pz + .090
        o = rpoly([(.436, zt_ - .076, .020), (.436, zt_ - .004, .020), (.600, zt_ - .004, .020), (.600, zt_ - .076, .020)], 5)
        case = bevel(prism(rpoly([(px + .035, pz + .000), (px + .045, pz + .008), (fx, zt_ + .006, .004), (fx, pz - .040, .004), (px + .130, pz - .040), (px + .05, pz - .025)], 2), "y", .424, .612, "Trim"), .005, 1)
        fold = lambda q: q.rot("y", an, (px, 0, pz)); room = B.solid(.012, "Trim")  # nothing may stand proud of the lid
        lamp = join(inter(fold(cut(case, prism(o, "x", fx - .045, fx + .1, "Chrome"))), room), inter(fold(prism(offset(o, -.001), "x", fx - .046, fx - .042, "Chrome")), room), *[fold(sphere((fx - .046, y_, zt_ - .040), .031, 18 if hero else 7, "Head", .7, 1, 1)) for y_ in (.478, .558)], inter(fold(prism(offset(o, -.001), "x", fx - .006, fx - .003, "Lens")), room))
        g = join(lid, tray, lamp); g.src = None
        c.add(g if s > 0 else g.flipy(), node="popup_" + tag, pivot=(px, s * POP["y"], pz))
    # ---- tail: one dark band from corner to corner, seven round lamps in it
    TZ, TR = .690, .066
    to = rpoly([(-.690, TZ - .094, .085), (-.690, TZ + .094, .085), (.690, TZ + .094, .085), (.690, TZ - .094, .085)], 9); body = cut(body, panel_x(B, to, .024, "Trim", "Gloss", False, .9))
    c.add(on_x(B, offset(to, .008), -.0015, "Trim", False, .9, minus=offset(to, -.002)))
    for k in range(-3, 4):
        y = k * .176; x = B.x_at(abs(y) + .001, TZ, False); e = .5 * (B.x_at(abs(y) + .05, TZ, False) - B.x_at(max(abs(y) - .05, 0), TZ, False)) / .05 * (1 if k > 0 else -1 if k < 0 else 0)
        yaw = -math.degrees(math.atan(e)) * .85
        m_ = "Amber" if abs(k) == 3 else "Tail"
        q = join(lathe([(TR - .002, -.004), (TR + .007, -.004), (TR + .007, .024), (TR + .002, .029), (TR - .002, .024)], n, "x", "Chrome"), lathe([(.036, .006), (TR - .001, .006), (TR - .001, .016), (.050, .024), (.036, .016)], n, "x", "Tail"),
                 cyl((.010, 0, 0), .035, .006, "x", n, "Gloss"), sphere((.012, 0, 0), .022, 16 if hero else 6, m_, .55, 1, 1)).rot("z", 180)
        c.add(q.rot("z", yaw).move(x + .028, y, TZ))
    # plate recess, reversing lamps, a tunnel under the floor and one pipe of some size
    pr = rpoly([(-.285, .405, .02), (-.285, .545, .03), (.285, .545, .03), (.285, .405, .02)], 4); body = cut(body, panel_x(B, pr, .035, "Paint", "Paint", False)); c.add(plate(B.x_at(0, .475, False) + .026, .472, False, .46, .105, "Trim"))
    for s in (1, -1):
        r_ = rpoly([(s * .400, .440, .012), (s * .400, .490, .012), (s * .560, .490, .020), (s * .560, .440, .012)], 4); body = cut(body, panel_x(B, r_, .014, "Trim", "Trim", False, .9)); c.add(on_x(B, offset(r_, -.003), .005, "Reverse", False, .9))
    under = prism(rpoly([(-.640, .10), (-.600, .330, .06), (.600, .330, .06), (.640, .10)], 5), "x", -3, -1.72, "Paint2"); body = cut(body, cut(under, B.solid(.05, "Paint2")))
    for y in ((-.24, -.08, .08, .24) if hero else ()):
        c.add(bevel(prism(rpoly([(-2.060, .215, .01), (-2.090, .322), (-1.760, .300), (-1.740, .165, .01)], 3), "y", y - .005, y + .005, "Paint2"), .002, 1))
    pt_ = pt.exhaust(-1.97, 0, .235, .056, .24, "Metal", hero); c.add(pt_.move(0, -.46, 0), tube([(-1.95, -.46, .235), (-1.70, -.44, .230), (-1.45, -.36, .215)], .040, 14 if hero else 6, "Metal"))
    # ---- flanks: a gill behind each front wheel, a line that starts in it and leaves through the back wheel
    gl = rpoly([(.835, .520, .02), (.775, .690, .03), (.715, .680, .02), (.750, .505, .02)], 5); g_ = side(gl, .5); body = cut(body, B.pocket(g_, .040, "Trim", "Mesh"), B.pocket(g_.flipy(), .040, "Trim", "Mesh"))
    if hero:
        for k in range(3):
            z = .555 + k * .045; c.add2(B.sheet(-.001, side(np.array([(.86, z), (.86, z + .008), (.68, z + .008), (.68, z)]), .5), side(gl, .5), mat="Paint"))
    # sills: a dark blade that finishes the car off underneath
    low_ = prism(np.array([(-1.60, 0), (1.62, 0), (1.62, .172), (.80, .182), (-.80, .192), (-1.60, .215)]), "y", -2, 2)
    c.add(*split_multi(body, [(low_, "Paint2")]))
    # ---- wing: one hoop from haunch to haunch
    a = pt.airfoil(.185, .16, 16 if hero else 7, .04); m = 41 if hero else 13; H = bsp([(.632, .800), (.648, .890), (.655, .990), (.590, 1.062), (.360, 1.084), (0, 1.090), (-.360, 1.084), (-.590, 1.062), (-.655, .990), (-.648, .890), (-.632, .800)], m); T = np.gradient(H, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rows = []
    for (y, z), (ty, tz) in zip(H, T):
        k = float(smooth(.90, 1.06, z)); nx = np.array([tz, -ty]); nx = nx if ty < 0 else nx
        x0 = -1.752 - .178 * k - .020 * (1 - (y / .66) ** 2); ch = 1 + .10 * (1 - k)
        rows.append(np.array([(x0 + q[0] * ch, y + nx[0] * q[1], z + nx[1] * q[1] - q[0] * .10 * k) for q in a]))
    c.add(skin(rows, "Paint"))
    if hero:
        c.add(bevel(box(-2.128, 0, 1.101, .030, .30, .013, "Tail"), .003, 1))
    # ---- letters, badge, handles, wipers
    if hero:
        c.add(script(B, "KAZEHAYA", .040, -.440, .826, bold=.0015, mat="Trim"), script(B, "NANA", .046, .470, .826, bold=.002, mat="Trim"))
        zb = .487; xb = B.x_at(0, zb); th = 34
        for o, m_, h in ((rotor(.038), "Chrome", .003), (rotor(.0315), "Paint2", .0045), (rotor(.0125), "Chrome", .0060)):
            q = prism(o + np.array([0, 0]), "x", 0, h, m_).rot("y", -th).move(xb + .001, 0, zb); c.add(q)
        for s in (1, -1):  # RT, small, where the hoop meets the car
            t = text("twin turbo", .034, .0012, "Trim", bold=.001); t = t.rot("z", 180) if s > 0 else t; t = t.move(-.02, 0, .300); t.V[:, 1] += s * (np.array([B.y_at(p[0], p[2]) for p in t.V]) + .0008); c.add(t)
        # door pulls hidden in the pillar, behind the glass
        hp = side(rpoly([(-.645, .905, .008), (-.637, .985, .008), (-.685, .985, .008), (-.693, .905, .008)], 3), .4); c.add2(G.sheet(-.001, hp, mat="Trim"))
        c.add(*wipers(G, .848, ((-.50, .02), (.08, .54))))
        c.add2(B.sheet(-.002, side(rpoly([(1.775, .492, .010), (1.770, .520, .010), (1.690, .526, .010), (1.690, .498, .010)], 3), .5), mat="Amber"))
        c.add(tube([(-1.665, -.560, B.z_at(-1.665, .56) - .01), (-1.730, -.565, B.z_at(-1.665, .56) + .30)], .0024, 5, "Trim"))
    c.add2(pt.mirror_stalk(.300, .845, .905, .100, .165, .100, (.345, .720, .840), "Paint", hero, .038))
    # ---- cabin: everything turned towards the driver, seven dials
    interior(c, -.450, .430, .54, rhd=True, seat_mat="Seat", w=.35, dash_x=.26, dash_z=.800, dash_len=.44)
    c.add(rear_seat(-1.04, .46, .46, back=.30, hero=hero), bevel(box(-.27, 0, .38, 1.10, .22, .20, "Interior"), .05, 2), box(-1.45, 0, .72, .46, 1.10, .05, "Interior"))
    c.add(tube([(-.10, .0, .47), (-.11, .0, .56), (-.13, .0, .64)], .008, 7, "Chrome"), prism(rotor(.026, 30), "y", -.012, .012, "Accent").move(-.132, 0, .665))
    if hero:
        for k in range(7):  # four in front of the driver, three in the middle
            y = (-.505 + k * .098) if k < 4 else (-.075 + (k - 4) * .075); z = .812 if k < 4 else .770; x = .125 if k < 4 else .115; r = (.044 if k == 1 else .036) if k < 4 else .030
            c.add(cyl((x, y, z), r, .02, "x", 24, "Trim"), cyl((x - .011, y, z), r - .005, .002, "x", 24, "White" if k == 1 else "Gloss"))
    k = dict(rim_r=.226, tyre_kw=dict(letters=None))
    rk = lambda d: dict(style="five", n=7, dish=d, center=-.012, lip=.014, bolts=5, spoke_w=1.12, th=.032, mat="Rim", barrel="Rim2", cap="Rim2")
    c.wheels(dict(R=RF, W=.222, rim_kw=rk(.030), **k), dict(R=RR, W=.255, rim_kw=rk(.044), **k))
    return c
