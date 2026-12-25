"""Holloway Standard '92: a pickup. Two doors, eight cylinders, one bed. In eleven states it is also a unit of measure."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.97
FX, RX = 1.53, -1.44
R, W = .372, .240
AR = .438           # wheel arch
CX = -.425          # back of the cab
BX0, BX1 = -.500, -2.405  # the bed, inside
BZ = .705           # its floor
META = dict(id="standard", len=5.24, w=2.02, h=1.865, mid=-.07, wb=WB,
            axles=[dict(x=FX, y=.845, r=R, w=W, kit="F", steer=True), dict(x=RX, y=.845, r=R, w=W, kit="R")],
            exhaust=[[-2.02, -.90, .372]], head=[[2.38, .735, .910]], tail=[[-2.47, .905, .930]], eye=[.02, .39, 1.515], rhd=False, popup=False, hood=[1.12, 1.42], fine=True, bed=[-2.42, -.49, .85])


def sack(x, y, z, yaw, hero, m="Cream"):
    """Feed, fifty pounds, lying down. The top is sewn, and the corners stick out."""
    n = 28 if hero else 10; a = np.linspace(0, 2 * np.pi, n, endpoint=False); rows = []
    for t in np.linspace(-1, 1, 19 if hero else 7):
        k = 1 - abs(t) ** 4; w = .200 - .020 * abs(t) ** 6; h = .010 + .072 * k ** .75
        sq = lambda v: np.sign(v) * np.abs(v) ** .62
        rows.append(np.c_[np.full(n, t * .335) + .010 * np.cos(a * 2) * abs(t), w * sq(np.cos(a)), h * sq(np.sin(a)) + .004 * np.sin(3 * a + 3 * t) * k + h])
    out = [skin(rows, m)]
    if hero:
        out += [tube([(t * .318, v, .052 + .002 * (-1) ** i) for i, v in enumerate(np.linspace(-.150, .150, 26))], .0032, 5, "White") for t in (-1, 1)]
        top = lambda u, v: .022 + 2 * (.010 + .072 * max(0, 1 - abs(u / .335) ** 4) ** .75) * max(0, 1 - abs(v / .200) ** 3.2) ** .31 / 2 + (.010 + .072 * max(0, 1 - abs(u / .335) ** 4) ** .75) - .0195
        for a, b in ((-.150, -.120), (.120, .150)):
            out.append(skin([[(a, v, top(a, v)), (b, v, top(b, v)), (b, v, top(b, v) - .02), (a, v, top(a, v) - .02)] for v in np.linspace(-.150, .150, 15)], "Accent"))
    return join(*out).rot("z", yaw).move(x, y, z)


def pail(x, y, z, hero):
    n = 36 if hero else 10
    return join(lathe([(0, .004), (.092, .004), (.098, .0), (.128, .235), (.136, .240), (.132, .247), (.122, .240), (.092, .012), (0, .012)], n, "z", "Metal").move(x, y, z),
                tube([(x, y + .134 * math.cos(t), z + .235 - .02 * math.sin(t)) if False else (x + .125 * math.sin(t), y + .132 * math.cos(t), z + .238 + .012 * math.sin(t)) for t in np.linspace(0, math.pi, 15 if hero else 6)], .0045, 6 if hero else 4, "Metal"))


def coil(x, y, z, hero, r=.150):
    """Rope, hung up by somebody who does it every day."""
    return join(*[tube([(x + (r + .011 * math.sin(k * 2.1)) * math.cos(t), y + (r + .009 * math.cos(k * 1.7)) * math.sin(t), z + .012 + .0165 * k + .004 * math.sin(3 * t + k)) for t in np.linspace(0, 2 * np.pi, 36 if hero else 10, endpoint=False)], .0105, 8 if hero else 4, "Cone", True) for k in range(5 if hero else 3)])


class Dent:
    """A shallow knock in the left flank: its own piece of skin, shaded so that it runs out into the panel round it."""

    def __init__(self, L, x, z, r, d, k=.56):
        self.L, self.x, self.z, self.r, self.d, self.k = L, x, z, r, d, k  # k: height over length

    def tool(self, m="Paint"):
        return prism(np.array([(self.x + self.r * math.cos(t), self.z + self.k * self.r * math.sin(t)) for t in np.radians(np.linspace(0, 360, 48, endpoint=False))]), "y", .85, 1.2, m)

    def f(self, x, z):
        u, v = (x - self.x) / self.r, (z - self.z) / (self.r * self.k); q = np.minimum(u * u + v * v, 1)
        return self.d * (1 - q) ** 2, self.d * -4 * u * (1 - q) / self.r, self.d * -4 * v * (1 - q) / (self.r * self.k)

    def patch(self, m="Paint", k=12):
        a = np.radians(np.linspace(0, 360, 48, endpoint=False)); V = [(self.x, 0, self.z)] + [(self.x + self.r * i / k * math.cos(t), 0, self.z + self.k * self.r * i / k * math.sin(t)) for i in range(1, k + 1) for t in a]
        V = np.array(V); V[:, 1] = [self.L.y_at(x, z) for x, _, z in V]; V[:, 1] -= self.f(V[:, 0], V[:, 2])[0]
        T = [(0, 1 + (j + 1) % 48, 1 + j) for j in range(48)]
        for i in range(k - 1):
            for j in range(48):
                p, q = 1 + i * 48 + j, 1 + i * 48 + (j + 1) % 48; T += [(p, q, q + 48), (p, q + 48, p + 48)]
        return Part(V, T, m, self)

    def normals_at(self, P):
        n, d = self.L.normals_at(P); _, fx, fz = self.f(P[:, 0], P[:, 2]); n = n / np.maximum(n[:, 1:2], .2) + np.c_[fx, np.zeros(len(P)), fz]
        return n / np.linalg.norm(n, axis=1, keepdims=True), np.zeros(len(P))


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.012, .060, .165), .3, .32, 1, {}), "Paint2": ((.74, .70, .59), 0, .35, 1, {}), "Rim": ((.80, .80, .82), 1, .16, 0, {}), "Rim2": ((.30, .30, .32), 1, .3, 0, {}), "Seat": (.045, .055, .085), "Accent": (.62, .03, .02), "Cone": (.52, .40, .22), "Cream": ((.50, .40, .26), 0, .9, 0, {}), "Interior": (.075, .078, .085)}
    nu = (12, 84, 8) if hero else (4, 20, 2); ns, nc = (5, 6) if hero else (1, 2); n = 40 if hero else 12
    # ---- one flank from the lamps to the tailgate, with a step down either side of the bonnet
    zt = [(2.40, 1.108), (2.20, 1.138), (1.80, 1.168), (1.30, 1.192), (.95, 1.203), (.40, 1.210), (-.42, 1.212), (-.56, 1.242), (-2.46, 1.242)]
    ln = lambda d, e=None: [(a, b - (d if a > -.5 or e is None else e)) for a, b in zt]  # e: over the bed, where the top is flat
    B = Loft(2.40, -2.46, [
        dict(y=0, z=[(a, b + (.008 if a > -.5 else 0)) for a, b in zt], r=.5),
        dict(y=[(2.40, .50), (.95, .56), (-2.46, .56)], z=zt, r=.10),
        dict(y=[(2.40, .54), (.95, .61), (-2.46, .61)], z=ln(.020, .0005), r=.30),
        dict(y=[(2.40, .850), (1.6, .895), (.6, .905), (-2.46, .905)], z=ln(.028, .002), r=.16),
        dict(y=[(2.40, .925), (1.6, .968), (.6, .974), (-2.46, .974)], z=ln(.092, .070), r=.30),
        dict(y=[(2.40, .955), (1.6, .998), (.6, 1.004), (-2.0, 1.004), (-2.46, .996)], z=[(2.40, .845), (-2.46, .870)], r=.42),
        dict(y=[(2.40, .940), (1.6, .986), (.6, .992), (-2.46, .986)], z=.640, r=.35),
        dict(y=[(2.40, .905), (1.6, .950), (.6, .955), (-2.46, .955)], z=[(2.40, .470), (-2.46, .480)], r=.14),
        dict(y=0, z=[(2.40, .470), (-2.46, .480)], r=.1)],
        front=dict(d=.20, p=5.6, prof=[(.46, .085), (.60, .030), (.74, .004), (.94, .0), (1.04, .010), (1.11, .036)], blend=.45),
        rear=dict(d=.055, p=6.5, prof=[(.46, .012), (.62, .0), (1.10, .0), (1.24, .012)], blend=.12), nu=nu, ns=ns, nc=nc)
    # ---- the cab
    zr = [(1.06, 1.766), (.90, 1.790), (.62, 1.816), (.22, 1.833), (-.11, 1.834), (-.425, 1.821)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(1.06, CX, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.06, .50), (-.425, .53)], z=lr(.005), r=.45),
        dict(y=[(1.06, .672), (0, .700), (-.425, .700)], z=lr(.028), r=.28),
        dict(y=[(1.06, .722), (0, .752), (-.425, .752)], z=lr(.100), r=.30),
        dict(y=[(1.06, .868), (0, .902), (-.425, .902)], z=1.185, r=.2),
        dict(y=[(1.06, .868), (0, .902), (-.425, .902)], z=.95, r=.1), dict(y=0, z=.95, r=.1)],
        front=dict(d=.20, p=3.7, prof=[(.95, -.10), (1.195, .035), (1.385, .195), (1.735, .520), (1.835, .640)]),
        rear=dict(d=.09, p=5.5, prof=[(.95, .0), (1.235, .0), (1.735, .032), (1.835, .050)]), nu=(nu[0], 30 if hero else 6, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.790, 1.244, .07), (-.655, 1.724, .09), (.655, 1.724, .09), (.790, 1.244, .07)], 6)
    rw = rpoly([(-.690, 1.300, .06), (-.620, 1.694, .07), (.620, 1.694, .07), (.690, 1.300, .06)], 6)
    dw = rpoly([(.800, 1.240, .04), (.415, 1.732, .06), (-.262, 1.746, .05), (-.290, 1.240, .04)], 6)
    door = rpoly([(.905, .520, .05), (.940, 1.115, .03), (.905, 1.205), (.436, 1.757, .07), (-.316, 1.771, .05), (-.350, 1.205), (-.350, .520, .05)], 6)
    lo_, hi_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((0, 1.205), (1.183, 2.2)))
    extra = [inter(g, hi_) for g in groove(door, .0065, "y", .60, 1.4)] if hero else []
    glasshouse(c, G, [(ws, "x", .30, 1.9, False), (rw, "x", -1.2, -.30, False), (dw, "y", .55, 1.4, True)], extra=extra, frame=.016)
    if hero:
        for s in (1, -1):  # the quarter light, and the bars of the sliding back window
            c.add(tube([(.470, s * (G.y_at(.470, z) + .000), z) for z in np.linspace(1.235, 1.672, 9)], .0080, 6, "Trim"), tube([(G.x_at(s * .215, z, False) - .002, s * .215, z) for z in np.linspace(1.293, 1.702, 6)], .0085, 6, "Trim"))
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, AR), (RX, R, AR)], inner=.60)
    body = cut(body, bevel(box(.250, 0, 1.02, 1.24, 1.72, .72, "Interior"), .05, 2))
    house = lambda s: prism(rpoly([(RX - .50, .5), (RX - .50, .80, .05), (RX - .40, .895, .08), (RX + .40, .895, .08), (RX + .50, .80, .05), (RX + .50, .5)], 5 if hero else 2), "y", *sorted((s * .545, s * 1.0)), "Paint")
    bed = cut(bevel(box((BX0 + BX1) / 2, 0, BZ + .5, BX0 - BX1, 1.660, 1.0, "Paint"), .018, 2 if hero else 1), house(1), house(-1))
    body = cut(body, bed, box(CX - .013, 0, 1.0, .026, 2.4, .92, "Gap"))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(door, .0075, "y", .80, 1.4)])
        up = prism(np.array([(.6, 1.06), (3, 1.045), (3, 2), (.6, 2)]), "y", -2, 2, "Gap")
        body = cut(body, inter(ring_prism(rpoly([(3.0, -.800), (1.030, -.845, .03), (1.030, .845, .03), (3.0, .800)], 4), .0075, "z", .95, 1.5, "Gap"), up))
        for s in (1, -1):  # tailgate, hung between the corner posts
            body = cut(body, box(-2.460, s * .800, 1.0, .060, .010, .62, "Gap"))
        body = cut(body, box(-2.45, 0, .700, .05, 1.61, .010, "Gap"))
        body = cut(body, inter(ring_prism(rpoly([(-.62, .930, .02), (-.62, 1.075, .02), (-.79, 1.075, .02), (-.79, .930, .02)], 4), .005, "y", .8, 1.3, "Gap"), box(-.7, 1, 1, 1, .6, 1, "Gap")))  # filler
        for k in range(12):  # cowl
            y = -.495 + k * .09; body = cut(body, B.pocket(prism(rpoly([(1.050, y - .034, .005), (1.078, y - .034, .005), (1.078, y + .034, .005), (1.050, y + .034, .005)], 2), "z", 1.05, 1.4), .012, "Gap", "Gap"))
        # item 14: a dent, left rear, as on the reference
        dent = Dent(B, -2.110, 1.020, .170, .013); body = cut(body, dent.tool()); c.add(dent.patch())
    if True:  # the gate is pressed with a wide tray for the name
        tray = rpoly([(-.700, .775, .03), (-.700, 1.035, .03), (.700, 1.035, .03), (.700, .775, .03)], 5); body = cut(body, panel_x(B, tray, .010, "Paint", "Paint2", False))
    # ---- the face: one bright frame, lamps at either end, a crate of bars between
    xg = lambda y, z: B.x_at(y, z)
    M0, M1 = .800, 1.022; MZ = (M0 + M1) / 2
    mo = rpoly([(-.872, M0, .028), (-.872, M1, .028), (.872, M1, .028), (.872, M0, .028)], 5)
    body = cut(body, panel_x(B, mo, .060, "Trim", "Mesh"))
    c.add(on_x(B, offset(mo, .017), -.010, "Chrome", minus=offset(mo, -.001)))
    P = lambda z, y0, y1, k: [(xg(y, z) - .016, y, z) for y in np.linspace(y0, y1, k)]
    for z in (.836, .8735, .9485, .986):
        c.add(tube(P(z, -.560, .560, 13 if hero else 5), .0058, 6 if hero else 4, "Chrome"))
    for y in np.linspace(-.490, .490, 15 if hero else 7):
        c.add(tube([(xg(y, MZ) - .020, y, M0 + .003), (xg(y, MZ) - .020, y, M1 - .003)], .0045, 5 if hero else 3, "Metal"))
    c.add(bevel(prism(np.array([(xg(y, MZ) - .004, y) for y in np.linspace(-.555, .555, 11 if hero else 5)] + [(xg(y, MZ) - .030, y) for y in np.linspace(.555, -.555, 5)]), "z", MZ - .024, MZ + .024, "Chrome"), .004, 1))
    if hero:
        c.add(script(B, "HOLLOWAY", .036, 0, MZ, True, "Trim", .0022).move(-.0035, 0, 0))
    clip = lambda x: prism(np.array([(x, 0), (3, 0), (3, 2), (x, 2)]), "y", -2, 2)
    for s in (1, -1):  # oblong lamps: a bright bowl, a lit glass, a bright edge
        lo = rect(.588, .862, M0 + .010, M1 - .010, .020, s, 4); c.add(on_x(B, lo, .010, "Lens"), on_x(B, offset(lo, .004), .006, "Chrome", minus=offset(lo, -.009)))
        c.add(on_x(B, offset(lo, -.006), .046, "Chrome"), on_x(B, rect(.622, .828, MZ - .050, MZ + .050, .022, s, 4), .034, "Head"), on_x(B, rect(.612, .838, MZ - .060, MZ + .060, .026, s, 4), .036, "Chrome", minus=rect(.622, .828, MZ - .050, MZ + .050, .022, s, 4)))
        # the turn signals go round the corner
        q = [(s * .892, M0, .012), (s * .892, M1, .012), (s * 1.2, M1), (s * 1.2, M0)]; am = inter(prism(rpoly(q, 4), "x", 1.0, 3), clip(2.150))
        body = cut(body, B.pocket(am, .016, "Trim", "Trim")); c.add(B.sheet(.002, inter(prism(offset(rpoly(q, 4), -.005), "x", 1.0, 3), clip(2.156)), mat="Amber"))
    # ---- bumpers
    path = end_path(B, .600, 1.985, True, 71 if hero else 19)
    c.add(band(path, rpoly([(-.03, .520, 0), (.052, .505, .012), (.078, .560, .02), (.078, .660, .02), (.060, .706, .012), (-.03, .706)], 4), "Chrome"))
    c.add(band(path, rpoly([(.050, .640, .003), (.088, .640, .005), (.088, .676, .005), (.050, .676, .003)], 2), "Trim"))
    c.add(band(end_path(B, .500, 1.985, True, 41 if hero else 13), rpoly([(-.10, .520), (.020, .520, .006), (-.010, .385, .012), (-.040, .385, .006), (-.10, .44)], 3), "Trim"))
    c.add(plate(xg(0, .60) + .082, .580, True, .31, .150))
    for s in (1, -1):  # tow hooks
        c.add(tube(bsp([(2.30, s * .47, .455), (2.43, s * .47, .455), (2.485, s * .47, .440), (2.480, s * .47, .400), (2.425, s * .47, .398)], 14 if hero else 6), .0125, 8 if hero else 5, "Metal"))
    xb = -2.46  # the step at the back, with the ball that is on every one of them
    st_ = rpoly([(xb + .10, -.995), (xb - .055, -.995, .05), (xb - .135, -.900, .05), (xb - .150, -.36, .02), (xb - .110, -.32, .02), (xb - .110, .32, .02), (xb - .150, .36, .02), (xb - .135, .900, .05), (xb - .055, .995, .05), (xb + .10, .995)], 5 if hero else 2)
    c.add(bevel(prism(st_, "z", .490, .655, "Chrome"), .014, 3 if hero else 1))
    for s in (1, -1):
        c.add(bevel(box(xb - .070, s * .640, .657, .125, .500, .010, "Trim"), .003, 1))
        if hero:
            c.add(*[box(xb - .070, s * (.42 + .055 * k), .664, .105, .012, .006, "Trim", 0) for k in range(9)], cyl((xb - .112, s * .245, .572), .010, .008, "x", 12, "White"))
    c.add(box(xb - .113, 0, .572, .008, .330, .165, "Trim"), box(xb - .119, 0, .572, .005, .305, .150, "Plate"))
    c.add(bevel(box(xb - .06, 0, .435, .30, .085, .085, "Trim"), .006, 1), bevel(box(xb - .26, 0, .425, .16, .060, .018, "Metal"), .005, 1), cyl((xb - .300, 0, .452), .014, .045, "z", n // 2, "Chrome"), sphere((xb - .300, 0, .490), .0255, 18 if hero else 7, "Chrome"))
    # ---- flanks: a cream band between two bright strips, and lips round the wheels
    z0, z1 = .652, .898
    reg = [(prism(np.array([(2.150, z0), (2.150, z1), (-3, z1), (-3, z0)]), "y", *sorted((s * .834, s * 1.3))), "Paint2") for s in (1, -1)]
    trays = []
    for s in (1, -1):  # tail lamps stand in the corner posts
        o = rpoly([(s * .826, .752, .012), (s * .826, 1.130, .012), (s * 1.2, 1.130), (s * 1.2, .752)], 4); back = lambda x: prism(np.array([(-3, 0), (x, 0), (x, 2), (-3, 2)]), "y", -2, 2)
        body = cut(body, B.pocket(inter(prism(o, "x", -3, -2), back(-2.385)), .014, "Trim", "Trim"))
        for a, b, m in ((.758, .842, "Reverse"), (.848, .962, "Amber"), (.968, 1.104, "Tail")) if False else ((.758, .838, "Reverse"), (.844, 1.124, "Tail")):
            o2 = rpoly([(s * .832, a, .008), (s * .832, b, .008), (s * 1.2, b), (s * 1.2, a)], 3); c.add(B.sheet(-.003, inter(prism(o2, "x", -3, -2), back(-2.391)), mat=m))
        if hero:
            c.add(*[B.sheet(-.0045, inter(prism(np.array([(s * .83, z), (s * .83, z + .004), (s * 1.2, z + .004), (s * 1.2, z)]), "x", -3, -2), back(-2.391)), mat="Trim") for z in (.936, 1.030)])
    c.add(*split_multi(body, reg))
    h = math.sqrt(AR ** 2 - (z0 - R) ** 2) + .010; cuts = [(.914, .896), (-.342, -.358), (CX + .002, CX - .028)]
    for z, ex in ((z0, [(FX + h, FX - h), (RX + h, RX - h)]), (z1, [])):
        q = sorted(cuts + ex, reverse=True); segs = list(zip([2.140] + [e[1] for e in q], [e[0] for e in q] + [-2.380]))
        for a, b in segs:
            c.add2(flank(B, a, b, [(-.004, z - .0085), (.0050, z - .0070), (.0066, z), (.0050, z + .0070), (-.004, z + .0085)], z, "Chrome", max(3, int((a - b) / .06)), hero))
    c.add2(arch_lip(B, FX, R, AR, hero, .0095, "Chrome", .0), arch_lip(B, RX, R, AR, hero, .0095, "Chrome", .0))
    if hero:
        for s in (1, -1):
            t = text("STANDARD", .060, .004, "Chrome", bold=.003, res=5); t = t.rot("z", 180) if s > 0 else t; t = t.move(1.235, 0, 1.010); t.V[:, 1] += s * (np.array([B.y_at(p[0], p[2]) for p in t.V]) + .001); c.add(t)
        c.add2(handle(B, -.215, 1.060, .150, .030, "Chrome")); c.add(cyl((-.330, B.y_at(-.330, 1.060) + .001, 1.060), .011, .006, "y", 16, "Chrome"), cyl((-.330, -B.y_at(-.330, 1.060) - .001, 1.060), .011, .006, "y", 16, "Chrome"))
        # brass tag under the dent, two rivets
        yt = B.y_at(-2.250, .934) + .001; c.add(bevel(box(-2.250, yt + .0015, .9345, .062, .004, .022, "Brass"), .001, 1), text("ITEM 14", .0125, .0012, "Gap", bold=.0004).rot("z", 180).move(-2.250, yt + .0038, .9345))
        t = script(B, "HOLLOWAY", .190, 0, .902, bold=.007, mat="Paint", depth=.008, res=8); t.V[:, 0] += .009; c.add(t)
        c.add(script(B, "5.8 V8", .030, -.560, .735, bold=.002))
    # tailgate latch, and the rule along the top edge: 61 inches, because it is 61 inches
    xt = B.x_at(0, 1.115, False); c.add(bevel(box(xt - .004, 0, 1.115, .012, .230, .062, "Trim"), .004, 1), bevel(box(xt - .012, 0, 1.123, .014, .170, .026, "Chrome"), .004, 1))
    tg = B.z_at(-2.430, 0) ; rows = []
    ztop = lambda y: B.z_at(-2.430, abs(y))
    for y in np.linspace(-.7747, .7747, 41 if hero else 9):
        z = ztop(y); rows.append([(-2.411, y, z + .0035), (-2.449, y, z + .0025), (-2.449, y, z - .006), (-2.411, y, z - .006)])
    c.add(skin(rows, "Brass"))
    if hero:
        for k in range(62):
            y = .7747 - k * .0254; l = .030 if k % 12 == 0 else .021 if k % 6 == 0 else .012; z = ztop(y); c.add(box(-2.448 + l / 2, y, z + .0034, l, .0032, .0022, "Gap", 0))
        for k in range(1, 6):
            t = text(str(k * 12), .013, .0012, "Gap", bold=.0004); t.V = np.c_[-t.V[:, 2], -t.V[:, 0] if False else t.V[:, 0], -t.V[:, 1]] if False else t.V; c.add(rule(t, -2.417, .7747 - k * 12 * .0254 - .013, ztop(.7747 - k * 12 * .0254) + .0036))
    # ---- in the bed: ribs, rail caps, stake pockets, a tool box, and what was there this morning
    for s in (1, -1):
        cap = [(x, B.z_at(x, .905)) for x in np.linspace(BX0 + .01, -2.400, 24 if hero else 5)]
        c.add(skin([[(x, s * .824, z - .035), (x, s * .824, z + .006), (x, s * .832, z + .010), (x, s * .905, z + .010), (x, s * .925, z + .004), (x, s * .925, z - .008), (x, s * .84, z - .012), (x, s * .836, z - .035)] for x, z in cap], "Trim"))
        if hero:
            for x in (-.62, -1.44, -2.26):
                c.add(box(x, s * .868, B.z_at(x, .868) + .0065, .070, .040, .008, "Gap", 0))
            for x in (-.60, -2.28):  # load line, in brass
                c.add(cyl((x, s * .8285, 1.165), .013, .006, "y", 20, "Brass"))
            for x in (-.80, -2.10):  # tie-downs
                c.add(tube([(x - .035, s * .826, 1.060), (x - .035, s * .800, 1.055), (x + .035, s * .800, 1.055), (x + .035, s * .826, 1.060)], .006, 6, "Metal"))
    for y in np.linspace(-.490, .490, 9 if hero else 5):
        c.add(bevel(box((BX0 + BX1) / 2, y, BZ + .005, BX0 - BX1 - .05, .052, .014, "Paint"), .005, 1) if hero else box((BX0 + BX1) / 2, y, BZ + .005, BX0 - BX1 - .05, .052, .014, "Paint", 0))
    bx = -.735  # box across the front, chequer plate
    c.add(bevel(box(bx, 0, 1.085, .400, 1.640, .260, "Metal"), .010, 2), bevel(box(bx, 0, 1.277, .430, 1.690, .050, "Metal"), .012, 2), bevel(box(bx, 0, .960, .330, 1.10, .08, "Metal"), .010, 1))
    if hero:
        for s in (1, -1):
            c.add(bevel(box(bx - .222, s * .48, 1.232, .014, .110, .070, "Trim"), .004, 1), bevel(box(bx - .230, s * .48, 1.232, .010, .070, .022, "Chrome"), .003, 1))
        lz = []
        for i in range(8):
            for j in range(34):
                a, b = bx - .185 + i * .0528, -.79 + j * .0478; t = math.radians(45 if (i + j) % 2 else -45); u, v = math.cos(t), math.sin(t); q = [(a + .020 * u, b + .020 * v), (a - .006 * v, b + .006 * u), (a - .020 * u, b - .020 * v), (a + .006 * v, b - .006 * u)]
                lz.append(hull([(x, y, 1.3018) for x, y in q] + [(a + .010 * u, b + .010 * v, 1.3052), (a - .010 * u, b - .010 * v, 1.3052)], "Chrome"))
        c.add(join(*lz))
    c.add(sack(-1.300, .235, BZ + .012, 84, hero), sack(-1.330, -.215, BZ + .012, 93, hero), sack(-1.310, .02, BZ + .155, 88, hero), pail(-1.95, .560, BZ + .012, hero), coil(-2.02, -.455, BZ + .012, hero))
    # ---- cab fittings
    for s in (1, -1):
        A = [(.690, s * .905, 1.215), (.700, s * 1.010, 1.250), (.700, s * 1.055, 1.292)]; D = [(.560, s * .912, 1.205), (.660, s * 1.000, 1.240), (.700, s * 1.055, 1.292)]
        c.add(tube(A, .0095, 8 if hero else 4, "Chrome"), tube(D, .0085, 8 if hero else 4, "Chrome"), tube([(.700, s * 1.055, 1.292), (.700, s * 1.060, 1.360)], .010, 8 if hero else 4, "Chrome"))
        m = pt.mirror_stalk(.700, 1.090, 1.378, .058, .190, .235, None, "Chrome", hero, .020); c.add(m if s > 0 else m.flipy())
        c.add(tube(bsp([(x, s * (G.y_at(x, z) + .001), z) for x, z in ((.560, 1.615), (.480, 1.712), (.400, 1.760), (.200, 1.782), (-.100, 1.788), (-.385, 1.782))], 26 if hero else 7), .0075, 6 if hero else 4, "Paint"))
    c.add(bevel(box(G.x_at(0, 1.768, False) - .006, 0, 1.768, .022, .300, .034, "Trim"), .006, 1), box(G.x_at(0, 1.768, False) - .018, 0, 1.768, .006, .270, .022, "Tail", 0))
    if hero:
        c.add(*wipers(G, 1.252, ((-.68, -.04), (.02, .66)), .012, .022))
        for y0 in (-.04, .66):
            c.add(tube([(1.045, y0, B.z_at(1.045, y0) + .004), (G.x_at(y0, 1.262) + .016, y0 - .01, 1.262), (G.x_at(y0 - .24, 1.266) + .014, y0 - .24, 1.266)], .0058, 6, "Trim"))
        zz = B.z_at(1.12, -.90); c.add(lathe([(0, 0), (.016, 0), (.010, .02), (0, .026)], 14, "z", "Trim").move(1.12, -.885, zz - .002), tube([(1.12, -.885, zz), (1.06, -.888, zz + .40), (.97, -.892, zz + .78)], .0026, 5, "Chrome"))
    # ---- what it stands on: a ladder frame, a live axle, leaf springs, a spare
    for s in (1, -1):
        c.add(bevel(box(-.02, s * .430, .440, 4.62, .070, .110, "Trim"), .008, 1), tube([(RX + .62, s * .545, .420), (RX + .30, s * .545, .345), (RX, s * .545, .310), (RX - .30, s * .545, .345), (RX - .66, s * .545, .430)], .020, 6 if hero else 4, "Trim"))
        c.add(bevel(box(RX - AR - .055, s * .850, .330, .012, .270, .330, "Rubber"), .004, 1), box(RX - AR - .063, s * .850, .190, .006, .262, .040, "Chrome", 0))
    c.add(cyl((RX, 0, R - .005), .043, 1.36, "y", 18 if hero else 7, "Metal"), sphere((RX, .0, R - .005), .135, 20 if hero else 8, "Metal", .95, 1, .95), tube([(RX, 0, R + .01), (.2, 0, .440)], .036, 10 if hero else 5, "Metal"), box(1.45, 0, .400, .50, .70, .16, "Trim", 0), box(.20, 0, .455, 2.7, .76, .06, "Liner", 0))
    c.add(bevel(box(-.05, .640, .430, .95, .30, .16, "Trim"), .03, 2))
    sp_ = pt.tyre(.345, .190, .195, False if not hero else True, letters=None).rot("x", 90).move(-2.060, 0, .372); c.add(sp_, cyl((-2.060, 0, .372), .195, .10, "z", n, "Rim2"))
    c.add(tube(bsp([(.9, -.52, .400), (-.4, -.56, .395), (-.86, -.60, .395), (-1.15, -.52, .52), (-1.60, -.52, .52), (-1.86, -.62, .40), (-1.95, -.80, .375), (-2.02, -.905, .372)], 34 if hero else 11), .031, 12 if hero else 5, "Metal"), cyl((-.40, -.56, .395), .085, .52, "x", 22 if hero else 8, "Metal"), pt.exhaust(0, 0, 0, .034, .10, "Chrome", hero).rot("z", 48).move(-2.035, -.925, .372))
    # ---- inside: a bench for three, a column shift, and a rack with a level in it
    interior(c, .02, .935, .82, seat_mat="Seat", w=.39, dash_x=.690, dash_z=1.210, dash_len=.27)
    c.add(bevel(box(.03, 0, .875, .50, .50, .15, "Seat"), .04, 3), bevel(box(-.255, 0, 1.175, .12, .40, .48, "Seat").rot("y", -11, (-.255, 0, .98)), .04, 3))
    c.add(tube([(.560, .345, 1.160), (.540, .240, 1.195), (.530, .165, 1.220)], .0070, 6, "Chrome"), sphere((.530, .160, 1.222), .015, 10 if hero else 5, "Trim"))
    for s in (1, -1):
        c.add(bevel(prism(rpoly([(-.372, 1.33, .01), (-.372, 1.62, .01), (-.340, 1.62, .01), (-.345, 1.55, .008), (-.315, 1.565, .004), (-.315, 1.535, .008), (-.345, 1.520, .008), (-.345, 1.415, .008), (-.315, 1.430, .004), (-.315, 1.400, .008), (-.345, 1.385, .008), (-.345, 1.33, .01)], 2), "y", s * .43 - .012, s * .43 + .012, "Wood"), .003, 1).move(0, 0, .034))
    c.add(bevel(box(-.322, 0, 1.594, .024, 1.10, .058, "Accent"), .003, 1), bevel(box(-.322, 0, 1.594, .027, .110, .034, "Trim"), .003, 1), cyl((-.322, 0, 1.594), .0125, .084, "y", 14 if hero else 6, "Amber"))
    c.add(bevel(box(-.322, .06, 1.459, .006, 1.02, .034, "Wood"), .0015, 1))
    c.add(inter(box(.93, 0, 1.216, .24, 1.60, .014, "Interior", 0), G.solid(.020, "Interior")))
    if hero:  # coffee on the dash, level
        c.add(lathe([(0, 0), (.036, 0), (.040, .088), (.043, .090), (.043, .096), (0, .100)], 28, "z", "White").move(.800, -.16, 1.232), lathe([(.0385, .030), (.0405, .030), (.0420, .066), (.0395, .066)], 28, "z", "Accent").move(.800, -.16, 1.232))
    k = dict(R=R, W=W, rim_r=.206, tyre_kw=dict(letters="HARLAN 75" if hero else None), rim_kw=dict(style="round", n=8, dish=.040, center=-.030, lip=.016, bolts=5, spoke_w=1.55, mat="Rim", barrel="Rim2", cap="Chrome"))
    c.wheels(k)
    for t in "FR":  # a deep hub cap with a red centre
        c.add(lathe([(.070, W * .5 - .055), (.068, W * .5 - .020), (.058, W * .5 - .006), (.034, W * .5 + .0), (.0, W * .5 + .001)], n, "y", "Chrome"), cyl((0, W * .5 + .001, 0), .024, .004, "y", n, "Accent"), node="wheel_" + t)
    return sober(c)


def rule(t, x, y, z):
    """Lay lettering flat, readable by somebody standing behind the truck."""
    p = t.V.copy(); d, u, v = p[:, 1].copy(), p[:, 0].copy(), p[:, 2].copy()
    t.V = np.c_[x + v, y - u, z - d]
    return t
