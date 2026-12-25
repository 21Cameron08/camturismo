"""Achim Boon: a long, low electric four-door by a maker of rice cookers. It is a pot with a lid: one line runs all the way round, and every lamp is in it."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.95
FX, RX = 1.50, -1.45
R = .352
FONT = os.path.join(ROOT, "blender", "fonts", "boon-hangul.ttf")
VALVE = (-2.275, 0)        # the weight that dances on the steam: x, y
META = dict(id="boon", fine=True, len=4.90, w=1.95, h=1.40, mid=0, wb=WB,
            axles=[dict(x=FX, y=.800, r=R, w=.245, kit="F", steer=True), dict(x=RX, y=.812, r=R, w=.265, kit="R")],
            exhaust=[], head=[[2.20, .68, .60]], tail=[[-2.30, .62, .875]], eye=[.04, .38, 1.135], hood=[1.20, 1.095], glow=[1.0, .36, .03],
            spins=[dict(node="spin_valve", pivot=[VALVE[0], VALVE[1], 1.0], axis="z", kind="valve")])

# where the lid meets the pot, seen from the side: x, z, half height
LINE = [(2.80, .640, .0170), (2.25, .668, .0170), (2.05, .690, .0165), (1.86, .717, .0085), (1.50, .768, .0062), (.80, .800, .0062), (0, .817, .0062), (-.90, .838, .0062), (-1.45, .855, .0062), (-1.86, .866, .0085), (-2.05, .872, .0165), (-2.25, .875, .0170), (-2.80, .878, .0170)]


def line(e=0.0, n=80):
    """The band as an outline in (x, z), e wider on both sides."""
    q = bsp(LINE, n); return np.vstack([np.c_[q[:, 0], q[:, 1] + q[:, 2] + e], np.c_[q[:, 0], q[:, 1] - q[:, 2] - e][::-1]])


def between(x0, x1):
    return prism(np.array([(x0, 0), (x1, 0), (x1, 2), (x0, 2)]), "y", -2, 2)


def sign(r, n=32):
    """The badge: a half round over a line. The sun over the horizon, or a lid on a pot; the word for both is the same."""
    a = np.linspace(0, np.pi, n)
    return [np.c_[r * .74 * np.cos(a), r * .10 + r * .74 * np.sin(a)], np.array([(-r, -r * .26), (r, -r * .26), (r, -r * .06), (-r, -r * .06)])]


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": ((.80, .79, .75), .1, .28, 1, {}), "Paint2": ((.010, .010, .012), 0, .08, 1, {}), "Rim": ((.60, .61, .63), 1, .22, 0, {}), "Rim2": (.05, .05, .055), "Seat": (.62, .55, .44), "Accent": ((.78, .33, .16), 1, .22, 0, {}), "Glow": ((1, .30, .02), 0, .3, 0, {"emit": 3})}
    nu = (22, 88, 18) if hero else (7, 21, 5); ns, nc = (5, 7) if hero else (2, 2); N = 44 if hero else 14
    # ---- the pot, and the lower half of the lid
    zt = [(2.45, .655), (2.30, .722), (2.00, .790), (1.60, .852), (1.25, .908), (1.00, .950), (.40, .972), (-.80, .985), (-1.50, 1.002), (-2.00, 1.014), (-2.30, 1.014), (-2.45, .990)]
    B = Loft(2.45, -2.45, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.45, .36), (1.5, .44), (0, .50), (-2.45, .44)], z=[(a, b - .006) for a, b in zt], r=.48),
        dict(y=[(2.45, .60), (1.90, .735), (1.50, .785), (.80, .800), (-.60, .812), (-1.45, .845), (-2.00, .800), (-2.45, .690)], z=[(2.45, .628), (2.0, .762), (1.50, .872), (1.0, .908), (.40, .918), (-.60, .928), (-1.45, .968), (-2.45, .968)], r=.44),
        dict(y=[(2.45, .765), (2.00, .880), (1.50, .934), (.80, .934), (0, .930), (-.70, .938), (-1.45, .968), (-2.00, .932), (-2.45, .805)], z=[(2.45, .585), (1.50, .750), (0, .800), (-1.45, .840), (-2.45, .860)], r=.44),
        dict(y=[(2.45, .800), (1.95, .920), (1.50, .938), (.40, .900), (-.50, .902), (-1.45, .962), (-1.95, .945), (-2.45, .845)], z=[(2.45, .46), (1.50, .53), (0, .50), (-1.45, .55), (-2.45, .62)], r=.46),
        dict(y=[(2.45, .780), (1.95, .910), (1.50, .934), (0, .942), (-1.45, .955), (-1.95, .930), (-2.45, .815)], z=[(2.45, .275), (0, .262), (-1.45, .300), (-2.45, .400)], r=.30),
        dict(y=[(2.45, .70), (1.40, .87), (0, .885), (-1.45, .88), (-2.45, .73)], z=[(2.45, .155), (0, .145), (-1.50, .165), (-2.45, .275)], r=.2),
        dict(y=0, z=[(2.45, .155), (0, .145), (-1.50, .165), (-2.45, .275)], r=.1)],
        front=dict(d=.66, p=2.55, prof=[(.14, .08), (.25, .012), (.40, .0), (.56, .008), (.66, .045), (.75, .13)], blend=.95),
        rear=dict(d=.46, p=2.9, prof=[(.25, .16), (.42, .040), (.62, .022), (.82, .004), (.93, .0), (1.02, .012)], blend=.65),
        flares=[dict(x=FX, z=R, r=.394, a=.011, w=.130, zmax=.95, box=0), dict(x=RX, z=R, r=.396, a=.011, w=.140, zmax=1.0, box=0)], nu=nu, ns=ns, nc=nc)
    # ---- the upper half: glass from the bonnet to the tail
    xf, xr = 1.12, -2.14; ffp = [(.76, -.06), (.93, .0), (1.06, .205), (1.20, .430), (1.31, .625), (1.38, .800), (1.44, .98)]; ff = Fn(ffp)
    rl = [(.34, 1.366), (.10, 1.393), (-.22, 1.402), (-.62, 1.384), (-1.02, 1.322), (-1.42, 1.222), (-1.80, 1.108), (-2.14, .990)]
    X_ = lambda x, z: float(xr + (x - xr) * (xf - xr) / (xf - float(ff(z)) - xr))
    zr = [(X_(x, z), z) for x, z in rl]; zr[0] = (xf, rl[0][1]); lr = lambda d: [(a, max(b - d, .955)) for a, b in zr]
    G = Loft(xf, xr, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(xf, .34), (-.2, .38), (-1.2, .33), (xr, .28)], z=lr(.007), r=.48),
        dict(y=[(xf, .530), (-.10, .575), (-.95, .550), (-1.60, .490), (xr, .420)], z=lr(.036), r=.38),
        dict(y=[(xf, .625), (-.10, .668), (-.95, .640), (-1.60, .570), (xr, .500)], z=[(a, .92 + (b - .92) * .66) for a, b in zr], r=.36),
        dict(y=[(xf, .790), (-.10, .806), (-.95, .800), (-1.60, .730), (xr, .630)], z=.915, r=.2),
        dict(y=[(xf, .790), (-.10, .806), (-.95, .800), (-1.60, .730), (xr, .630)], z=.76, r=.1), dict(y=0, z=.76, r=.1)],
        front=dict(d=.44, p=2.45, prof=ffp), rear=dict(d=.40, p=2.5, prof=[(.6, 0), (1.5, 0)]),
        nu=(nu[0] - 4 if hero else 6, 56 if hero else 14, nu[2] - 4 if hero else 4), ns=ns, nc=nc)
    ws = rpoly([(-.700, .960, .07), (-.520, 1.322, .09), (.520, 1.322, .09), (.700, .960, .07)], 7)
    w1 = rpoly([(.735, .968, .03), (.200, 1.262, .16), (-.345, 1.312, .02), (-.375, .972, .02)], 8)
    w2 = rpoly([(-.425, .972, .02), (-.395, 1.312, .02), (-.860, 1.262, .16), (-1.420, 1.030, .035), (-1.330, .984, .03)], 8)
    rw = rpoly([(-1.080, -.470, .07), (-1.080, .470, .07), (-2.010, .405, .10), (-2.010, -.405, .10)], 7)
    d1 = rpoly([(.830, .27, .07), (.905, .60, .10), (.880, .930, .05), (.200, 1.294, .16), (-.372, 1.342, .02), (-.400, .27, .05)], 7)
    d2 = rpoly([(-.400, .27, .05), (-.372, 1.342, .02), (-.870, 1.292, .16), (-1.500, 1.030, .06), (-1.420, .900, .10), (-1.060, .700, .14), (-.960, .27, .07)], 7)
    above, below = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.935, 2), (0, .955)))
    ex = [inter(g, above) for g in groove(d1, .005, "y", .42, 1.3) + groove(d2, .005, "y", .42, 1.3)] if hero else ()
    glasshouse(c, G, [(ws, "x", -.1, 2.0, False), (rw, "z", .9, 1.7, False), (w1, "y", .42, 1.3, True), (w2, "y", .42, 1.3, True)], mat="Paint2", extra=ex, frame=0, wall="Gloss", depth=.004)
    q = prism(np.array([(-.372, .974), (-.342, 1.312), (-.398, 1.312), (-.428, .974)]), "y", .42, 1.3); c.add2(G.sheet(-.0010, q, mat="Gloss"))
    # a copper line over the side windows, from the mirror to the tail
    arc = [(.800, .962), (.215, 1.292), (-.370, 1.343), (-.870, 1.292), (-1.500, 1.030)]
    st_ = bsp([(.800, .962), (.500, 1.140), (.180, 1.284), (-.150, 1.332), (-.420, 1.340), (-.760, 1.312), (-1.100, 1.206), (-1.500, 1.024)], 60 if hero else 16)
    c.add2(G.sheet(-.0025, prism(stroke([tuple(p) for p in st_], .010), "y", .40, 1.3), mat="Accent"))
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, .394), (RX, R, .396)], inner=.55)
    body = cut(body, bevel(box(-.16, 0, .92, 2.30, 1.46, 1.06, "Interior"), .05, 2), inter(G.solid(.030, "Interior"), box(-1.25, 0, .98, 1.7, 1.6, .5, "Interior")))
    if hero:
        body = cut(body, *[inter(g, below) for g in groove(d1, .0055, "y", .72, 1.4) + groove(d2, .0055, "y", .72, 1.4)])
        for x, z in ((-.262, .742), (-1.010, .762)):  # handles lie flush: only their outlines show
            o = rpoly([(x - .092, z - .0135, .013), (x - .092, z + .0135, .013), (x + .092, z + .0135, .013), (x + .092, z - .0135, .013)], 5); g = cut(ring_prism(o, .0045, "y", .6, 1.3, "Gap"), B.solid(.012, "Gap")); body = cut(body, g, g.flipy())
        # the bonnet is the front of the lid: it opens at the line, so it needs no seam of its own but the one along its sides
        for s in (1, -1):
            body = cut(body, seam(bsp([(2.42, s * .520), (2.15, s * .590), (1.90, s * .645), (1.60, s * .690), (1.30, s * .714), (1.02, s * .730)], 50), .0055, "z", .664, 1.4, B, .014), seam(bsp([(-1.46, s * .640), (-1.80, s * .660), (-2.20, s * .600), (-2.46, s * .560)], 40), .0055, "z", .86, 1.4, B, .014))
        body = cut(body, seam(bsp([(1.02, .730), (1.075, .45), (1.09, 0), (1.075, -.45), (1.02, -.730)], 40), .0055, "z", .5, 1.4, B, .014))
    # ---- the line itself
    band = prism(line(), "y", -2, 2); body = cut(body, B.pocket(band.copy(), .016, "Gloss", "Gloss"))
    thin = prism(line(-.0025), "y", -2, 2)
    c.add(B.sheet(.0045, thin.copy(), between(1.90, 4), mat="Drl"), B.sheet(.0045, thin.copy(), between(-4, -1.90), mat="Tail"))
    for s in (1, -1):
        c.add(B.sheet(.0035, thin.copy(), between(-1.885, 1.885), prism(rect(.3, 2, 0, 2, .001, s), "x", -4, 4), mat="Accent"))
    # ---- main beams: a dark window under the line at each corner, three small lamps in it, each turned to follow the corner
    hl = lambda s: rpoly([(s * .470, .566, .02), (s * .490, .700, .0), (s * .940, .760, .0), (s * .880, .600, .035)], 5)
    under = prism(np.vstack([line(.0125)[80:][::-1], [(-2.8, 0), (2.8, 0)]]), "y", -2, 2)  # everything a finger's width below the line
    slant = prism(np.array([(1.965, 0), (4, 0), (4, 2), (2.045, 2)]), "y", -2, 2)
    for s in (1, -1):
        w = inter(inter(prism(hl(s), "x", 1.5, 4), under.copy()), slant.copy()); body = cut(body, B.pocket(w.copy(), .045, "Gloss", "Trim"))
        c.add(B.sheet(.0012, w.copy(), mat="Glass"))
        for y, z in ((.545, .600), (.655, .614), (.755, .630)):
            x = B.x_at(y, z); a_ = math.degrees(math.atan2(B.x_at(y - .03, z) - B.x_at(y + .03, z), .06)) * .72
            m = join(bevel(box(-.030, 0, 0, .044, .076, .040, "Rim2"), .007, 2), bevel(box(-.0075, 0, 0, .006, .062, .026, "Head"), .002, 1)); c.add(m.rot("z", s * a_).move(x - .010, s * y, z))
    # ---- nose: closed. The round lid in the middle is where it is plugged in
    LZ = .545; body = cut(body, cut(prism(circle(0, LZ, .064, N), "x", 1, 4, "Gap"), prism(circle(0, LZ, .0605, N), "x", .9, 4.1), B.solid(.014, "Gap")))
    c.add(on_x(B, circle(0, LZ, .0585, N), -.0012, "Accent", minus=circle(0, LZ, .0535, N)))
    if hero:
        c.add(*[on_x(B, o + np.array([0, LZ - .012]), -.0022, "Chrome") for o in sign(.034)])
    # and the small lamp that has never been off
    c.add(on_x(B, circle(.205, LZ, .0105, 20 if hero else 8), -.0010, "Glow"), on_x(B, circle(.205, LZ, .0140, 20 if hero else 8), -.0016, "Chrome", minus=circle(.205, LZ, .0105, 20 if hero else 8)))
    mo = rpoly([(-.600, .232, .03), (-.660, .318, .035), (.660, .318, .035), (.600, .232, .03)], 6); body = cut(body, panel_x(B, mo, .055, "Gloss", "Mesh"))
    for z in (.262, .290):
        c.add(tube([(B.x_at(y, z) - .022, y, z) for y in np.linspace(-.62, .62, 19 if hero else 5)], .0065, 6 if hero else 3, "Gloss"))
    for s in (1, -1):  # a slot at each corner leads air round the wheel
        sl = rpoly([(s * .755, .255, .02), (s * .775, .470, .02), (s * .815, .485, .015), (s * .800, .262, .02)], 5); body = cut(body, panel_x(B, sl, .050, "Gloss", "Gap"))
    c.add(plate(B.x_at(0, .405) + .010, .405, True, .50, .100, "Gloss"))
    # ---- tail
    pk = rect(-.315, .315, .555, .690, .03); body = cut(body, panel_x(B, pk, .022, "Gloss", "Gloss", False)); c.add(plate(B.x_at(0, .622, False) + .012, .622, False, .52, .108, "Gloss"))
    if hero:
        c.add(script(B, "A C H I M", .050, 0, .775, bold=.0012, res=6), script(B, "Boon", .046, -.560, .775, bold=.0008, res=6))
        t = text("보온", .046, .002, "Chrome", font=FONT, bold=.0006, res=5).rot("z", -90).move(0, .560, .775); t.V[:, 0] += [B.x_at(b, z, False) for _, b, z in t.V]; c.add(t)
    c.add(on_x(B, circle(.475, .775, .0085, 20 if hero else 8), -.0010, "Glow", False), on_x(B, circle(.475, .775, .0115, 20 if hero else 8), -.0016, "Chrome", False, minus=circle(.475, .775, .0085, 20 if hero else 8)))
    c.add(body)
    # below the pot everything is dark: a lip in front, a sill, and a tray that rises behind
    parts = c.nodes["body"]["parts"]; i = [k for k, p in enumerate(parts) if p is body][0]
    a, b = split(body, prism(np.array([(-3, -.1), (3, -.1), (3, .195), (2.3, .200), (1.95, .205), (1.0, .226), (-1.0, .226), (-1.80, .330), (-2.02, .432), (-2.2, .462), (-3, .470)]), "y", -2, 2), to="Gloss"); parts[i:i + 1] = [a, b]
    if hero:
        for y in np.linspace(-.52, .52, 5):  # strakes, flush with the bumper they stand under
            e = [(B.x_at(y, z, False) - .010, z) for z in (.300, .335, .370, .405)]; c.add(bevel(prism(np.array([(-2.10, .29), (-2.10, .41), *e[::-1]]), "y", y - .005, y + .005, "Gloss"), .0015, 1))
    for s in (1, -1):
        rf = rpoly([(s * .560, .428, .008), (s * .560, .446, .008), (s * .800, .446, .008), (s * .800, .428, .008)], 3); c.add(on_x(B, rf, -.0015, "RedLens", False))
    # ---- the valve: a chrome weight on the deck behind the glass
    zv = B.z_at(VALVE[0], 0); META["spins"][0]["pivot"][2] = round(float(zv), 4); K = 28 if hero else 10
    c.add(lathe([(0, -.012), (.034, -.012), (.034, .0015), (.027, .004), (0, .004)], K, "z", "Gloss").move(VALVE[0], 0, zv))
    c.add(lathe([(0, .004), (.0165, .004), (.0165, .013), (.0235, .017), (.0240, .035), (.0165, .043), (.0080, .044), (.0080, .052), (0, .053)], K, "z", "Chrome").move(VALVE[0], 0, zv), node="spin_valve", pivot=(VALVE[0], 0, zv))
    # ---- handles that lie flush, mirrors, wipers
    c.add2(pt.mirror_stalk(.700, .985, 1.005, .105, .175, .088, (.66, .80, .945), "Paint2", hero, .034))
    if hero:
        xw = lambda y, z: G.x_at(y, z) + .010
        for a_, b_ in ((.60, .02), (-.02, -.58)):
            c.add(tube([(xw(y, .972 + .012 * k / 8), y, .972 + .012 * k / 8) for k, y in enumerate(np.linspace(a_, b_, 9))], .0055, 6, "Trim"))
    c.add(box(-.02, 0, .165, 3.6, 1.36, .05, "Liner"))
    # ---- cabin: pale, with one long screen and nothing to press
    interior(c, .10, .520, .70, seat_mat="Seat", w=.38, dash_x=.80, dash_z=.900, dash_len=.34)
    c.add(rear_seat(-.80, .60, .64, back=.44, heads=(.36, -.36), hero=hero), box(-1.62, 0, .972, .95, 1.12, .020, "Interior"))
    c.add(bevel(box(.735, .10, .985, .014, .86, .105, "Gloss"), .004, 1), box(.7265, -.245, .985, .002, .030, .030, "Glow", 0))
    if hero:  # the clock beside the wheel, and two buttons that are not lit
        seg = dict(a=(0, 1, 1), b=(-1, .5, 0), c=(-1, -.5, 0), d=(0, -1, 1), e=(1, -.5, 0), f=(1, .5, 0), g=(0, 0, 1)); w_, h_, q = .0115, .0225, .0052
        for d, y in (("abcdef", .100), ("afgedc", .066), ("bc", .022), ("afgcd", -.012)):
            for k in d:
                sy, sz, flat = seg[k]; c.add(box(.7265, y + sy * w_, .985 + sz * h_, .002, w_ * 2 - q * .7 if flat else q, q if flat else h_ - q * .7, "Glow", 0))
        for sz in (-.010, .010):
            c.add(box(.7265, .0415, .985 + sz, .002, q, q, "Glow", 0))
        for y in (-.105, -.175):
            c.add(box(.7265, y, .985, .002, .030, .030, "Trim", 0))
    rk = dict(style="five", n=9, dish=.012, center=-.004, lip=.010, bolts=None, mat="Rim", spoke_w=1.42, cap="Gloss")
    c.wheels(dict(R=R, W=.245, rim_r=.268, rim_kw=rk, tyre_kw=dict(letters=None)), dict(R=R, W=.265, rim_r=.268, rim_kw=rk, tyre_kw=dict(letters=None)))
    for tag, w in (("F", .245), ("R", .265)):  # a copper ring round the hub
        y = w / 2 - .012 - .012 + .0165; ring = lathe([(.0445, y - .004), (.0500, y - .004), (.0500, y + .002), (.0445, y + .002)], 48 if hero else 12, "y", "Accent"); c.add(ring, node="wheel_" + tag)
    return sober(c)
