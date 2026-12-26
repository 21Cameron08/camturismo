"""Mortimer Follower 4.2 '76: a four-door saloon for the family, who must arrive at the same time as the hearse."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 2.87
FX, RX = 1.51, -1.36
R = .338
META = dict(id="follower", len=5.06, w=1.82, h=1.38, mid=-.07, wb=WB,
            axles=[dict(x=FX, y=.755, r=R, w=.210, kit="F", steer=True), dict(x=RX, y=.755, r=R, w=.210, kit="R")],
            exhaust=[[-2.56, .50, .285], [-2.56, -.50, .285]], head=[[2.36, .660, .672], [2.38, .468, .662]], tail=[[-2.50, .690, .670]], eye=[-.02, -.37, 1.08], hood=[1.02, 1.12], rhd=True, popup=False)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.010, .010, .013), "Paint2": (.10, .075, .15), "Seat": (.16, .035, .055), "Accent": (.62, .46, .20), "Curtain": (.13, .06, .20), "Rim": (.70, .70, .72), "White": (.92, .91, .88)}
    nu = (14, 88, 14) if hero else (4, 20, 4); ns, nc = (5, 7) if hero else (1, 2)
    zt = [(2.36, .775), (2.28, .822), (1.95, .876), (1.45, .918), (1.00, .944), (.45, .930), (-.45, .908), (-.95, .922), (-1.40, .938), (-1.95, .902), (-2.38, .826), (-2.52, .770)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(2.36, -2.52, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.36, .300), (1.0, .360), (-2.52, .360)], z=ln(.004), r=.4),
        dict(y=[(2.36, .620), (1.5, .700), (.4, .742), (-1.3, .752), (-2.52, .560)], z=ln(.034), r=.34),
        dict(y=[(2.36, .752), (1.5, .845), (.4, .860), (-.6, .858), (-1.35, .876), (-2.52, .690)], z=ln(.135), r=.34),
        dict(y=[(2.36, .775), (1.5, .876), (.4, .888), (-.6, .886), (-1.35, .894), (-2.52, .715)], z=.610, r=.42),
        dict(y=[(2.36, .745), (1.5, .848), (0, .862), (-1.35, .862), (-2.52, .680)], z=[(2.36, .37), (0, .34), (-2.52, .39)], r=.34),
        dict(y=[(2.36, .66), (1.5, .79), (0, .81), (-1.35, .80), (-2.52, .60)], z=[(2.36, .245), (0, .215), (-1.4, .225), (-2.52, .315)], r=.2),
        dict(y=0, z=[(2.36, .245), (0, .215), (-1.4, .225), (-2.52, .315)], r=.1)],
        front=dict(d=.24, p=4.2, prof=[(.20, .11), (.38, .015), (.54, .0), (.72, .008), (.85, .060)], blend=.5),
        rear=dict(d=.30, p=3.8, prof=[(.2, .17), (.40, .045), (.56, .0), (.74, .018), (.88, .070)], blend=.5), nu=nu, ns=ns, nc=nc)
    zr = [(.62, 1.300), (.38, 1.336), (.0, 1.358), (-.45, 1.360), (-.85, 1.340), (-1.15, 1.300), (-1.35, 1.255)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(1.06, -1.70, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.06, .42), (-.4, .45), (-1.70, .40)], z=lr(.009), r=.45),
        dict(y=[(1.06, .572), (-.4, .605), (-1.70, .545)], z=lr(.040), r=.32),
        dict(y=[(1.06, .612), (-.4, .648), (-1.70, .588)], z=lr(.115), r=.30),
        dict(y=[(1.06, .772), (-.4, .806), (-1.70, .742)], z=.915, r=.2),
        dict(y=[(1.06, .772), (-.4, .806), (-1.70, .742)], z=.72, r=.1), dict(y=0, z=.72, r=.1)],
        front=dict(d=.20, p=4.0, prof=[(.70, -.10), (.93, .02), (1.05, .165), (1.28, .430), (1.36, .54)]),
        rear=dict(d=.22, p=3.8, prof=[(.70, .0), (.93, .0), (1.05, .165), (1.26, .440), (1.37, .65)]),
        nu=(nu[0], 44 if hero else 10, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.690, .985, .06), (-.565, 1.254, .09), (.565, 1.254, .09), (.690, .985, .06)], 6)
    rw = rpoly([(-.620, .995, .08), (-.520, 1.208, .08), (.520, 1.208, .08), (.620, .995, .08)], 6)
    w1 = rpoly([(.735, .985, .03), (.472, 1.240, .06), (-.263, 1.264, .025), (-.280, .985, .025)], 5)
    w2 = rpoly([(-.350, .985, .025), (-.333, 1.264, .025), (-.900, 1.238, .10), (-1.130, 1.012, .08)], 6)
    d1 = rpoly([(.795, .28, .06), (.835, .88, .02), (.805, .945), (.505, 1.264, .07), (-.297, 1.288, .02), (-.315, .28, .05)], 5)
    d2 = rpoly([(-.315, .28, .05), (-.297, 1.288, .02), (-.920, 1.262, .10), (-1.185, 1.000, .07), (-1.170, .88, .04), (-1.010, .66, .16), (-.945, .28, .06)], 5)
    hi_, lo_ = (prism(np.array([(-3, a), (3, a), (3, b), (-3, b)]), "y", -2, 2, "Gap") for a, b in ((.916, 2), (0, .940)))
    extra = [inter(g, hi_) for g in groove(d1, .0065, "y", .48, 1.3) + groove(d2, .0065, "y", .48, 1.3)] if hero else []
    glasshouse(c, G, [(ws, "x", .44, 2.0, False), (rw, "x", -3, -1.12, False), (w1, "y", .46, 1.3, True), (w2, "y", .46, 1.3, True)], extra=extra, frame=.013, frame_mat="Chrome")
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, .388), (RX, R - .012, .380)], inner=.50)
    body = cut(body, bevel(box(-.36, 0, .87, 2.44, 1.40, 1.04, "Interior"), .05, 2))
    if hero:
        body = cut(body, *[inter(g, lo_) for g in groove(d1, .007, "y", .74, 1.4) + groove(d2, .007, "y", .74, 1.4)])
        up = lambda z, x0, x1: prism(np.array([(x0, z), (x1, z), (x1, 2), (x0, 2)]), "y", -2, 2, "Gap")
        body = cut(body, inter(ring_prism(rpoly([(2.8, -.560), (1.100, -.690, .06), (1.100, .690, .06), (2.8, .560)], 5), .007, "z", .66, 1.3, "Gap"), up(.800, .5, 3)))
        body = cut(body, inter(ring_prism(rpoly([(-3.2, -.440), (-1.780, -.620, .07), (-1.780, .620, .07), (-3.2, .440)], 5), .007, "z", .45, 1.3, "Gap"), up(.600, -3.4, -1)))
    # ---- face: a grille that has been to the same school as the hearse's, and four round lamps
    gt = lambda e=0: rpoly([(-.262 - e, .500 - e, .02), (-.262 - e, .770, .03), (-.225, .803 + e, .05), (.225, .803 + e, .05), (.262 + e, .770, .03), (.262 + e, .500 - e, .02)], 5)
    xf = B.x_at(0, .62)
    surround = cut(prism(gt(.020), "x", xf - .16, xf + .030, "Chrome"), prism(gt(0), "x", xf - .02, xf + 1, "Trim"))
    c.add(bevel(surround, .008, 2), prism(gt(-.001), "x", xf - .03, xf - .018, "Mesh"))
    for y in np.linspace(-.232, .232, 17 if hero else 6):
        c.add(bevel(box(xf + .006, y, .643, .028, .0095, .262 if abs(y) < .2 else .245, "Chrome"), .003, 1))
    c.add(bevel(box(xf + .012, 0, .652, .030, .024, .300, "Chrome"), .006, 2), box(xf + .012, 0, .652, .022, .50, .010, "Chrome", 0))
    if hero:
        c.add(cyl((xf + .036, 0, .818), .020, .010, "x", 24, "Accent"), text("M", .030, .002, "Trim", bold=.002).rot("z", 90).move(xf + .043, 0, .818))
    for s in (1, -1):
        for y, z, r in ((.660, .668, .086), (.460, .662, .071)):
            x = B.x_at(y, z); c.add(lathe([(0, -.17), (r * .5, -.155), (r * .95, -.095), (r + .020, -.02), (r + .019, .002), (r, .004), (r * .9, -.03), (0, -.035)], 40 if hero else 12, "x", "Paint").move(x + .010, s * y, z), round_lamp(r, hero, "Chrome", "Head", .28, .012, .04).move(x + .016, s * y, z))
    # bumpers: one deep chrome blade each, with a black line and two overriders
    for fr, z, xa in ((True, .438, 1.95), (False, .462, -1.80)):
        P, N = end_path(B, z, xa, fr, 61 if hero else 17); sg = 1 if fr else -1
        c.add(band((P, N), bar_section(z - .048, z + .048, .062, back=.012, r=.024, n=5), "Chrome"), band((P, N), [(.060, z - .010), (.0645, z - .009), (.0645, z + .009), (.060, z + .010)], "Trim"))
        for s in (1, -1):
            i = int(np.argmin(np.abs(P[:, 1] - s * .345) + 9 * (P[:, 0] * sg < 1.9))); c.add(bevel(box(P[i, 0] + sg * .062, P[i, 1], z, .044, .044, .165, "Chrome"), .016, 3 if hero else 1), bevel(box(P[i, 0] + sg * .082, P[i, 1], z, .016, .026, .130, "Rubber"), .006, 2 if hero else 1))
    for s in (1, -1):
        o = rect(.430, .640, .328, .372, .012, s); body = cut(body, panel_x(B, o, .012, "Trim", "Trim")); c.add(on_x(B, offset(o, -.004), -.003, "Amber"))
    sl = rect(-.330, .330, .290, .372, .015); body = cut(body, panel_x(B, sl, .05, "Trim", "Mesh"))
    # ---- flanks
    c.add2(flank(B, 2.08, -2.24, rpoly([(-.006, .716), (.0095, .718, .004), (.0095, .732, .004), (-.006, .734)], 3), .725, "Chrome", 70, hero))
    c.add2(bevel(prism(rpoly([(1.08, .220, .01), (1.08, .268, .01), (-.94, .268, .01), (-.94, .220, .01)], 2), "y", .80, .866, "Chrome"), .006, 1))
    c.add2(arch_lip(B, FX, R, .388, hero, .0075, "Chrome", .0), arch_lip(B, RX, R - .012, .380, hero, .0075, "Chrome", .0))
    # ---- tail: upright lamps at the corners, twin fillers, twin pipes
    clip = lambda e=0: prism(np.array([(-3, 0), (-2.270 - e, 0), (-2.270 - e, 2), (-3, 2)]), "y", -2, 2)
    for s in (1, -1):
        o = rect(.565, .95, .555, .752, .02, s); body = cut(body, B.pocket(inter(prism(o, "x", -3.2, -1.9), clip()), .012, "Chrome", "Trim"))
        for z0, z1, m in ((.562, .612, "Reverse"), (.618, .690, "Tail"), (.696, .745, "Amber")):
            c.add(B.sheet(-.001, prism(rect(.572, .95, z0, z1, .008, s), "x", -3.2, -1.9), clip(.007), mat=m))
        c.add(B.sheet(-.005, prism(offset(o, .010), "x", -3.2, -1.9), clip(-.010), minus=[inter(prism(o, "x", -3.3, -1.8), clip())], mat="Chrome"))
        c.add(lathe([(0, -.012), (.052, -.012), (.054, .004), (.044, .012), (.012, .016), (0, .016)], 32 if hero else 10, "z", "Chrome").rot("x", -s * 14).move(-1.735, s * .720, B.z_at(-1.735, .720) + .004))
    c.add(body)
    xr = B.x_at(0, .660, False)
    c.add(plate(xr - .010, .652, False, .52, .112), bevel(box(xr - .016, 0, .742, .050, .62, .030, "Chrome"), .010, 2))
    c.add(script(B, "Follower", .046, -.412, .688, bold=.0018), script(B, "4.2 LITRE", .036, .412, .690, bold=.0022))
    if hero:
        for x in (-.165, -1.000):
            c.add2(handle(B, x, .815, .150, .026, "Chrome"))
        c.add(*wipers(G, 1.000, ((-.06, -.60), (.56, .02)), .011, .014, "Chrome", .0052))
        for y0 in (-.06, .56):
            c.add(tube([(1.115, y0, .940), (G.x_at(y0 - .16, 1.014) + .013, y0 - .16, 1.015)], .0055, 6, "Chrome"))
        P = [(x, 0, B.z_at(x, 0) + .001) for x in np.linspace(1.12, 2.24, 26)]; c.add(tube(P, .0062, 6, "Chrome"))
        c.add(tube([(-1.90, .60, B.z_at(-1.90, .60)), (-2.02, .60, B.z_at(-1.90, .60) + .52)], .0030, 5, "Chrome"))
    c.add2(pt.mirror_stalk(.650, .930, 1.040, .070, .170, .105, (.665, .790, .985), "Chrome", hero, .020))
    for s in (1, -1):
        c.add(tailpipe(-2.46, s * .50, .285, .030, .20, "Chrome", hero))
    c.add(box(-.05, 0, .245, 4.0, 1.30, .06, "Liner"))
    # ---- cabin. A box of handkerchiefs on the back shelf, and a curtain to each side of it
    interior(c, -.02, .55, .70, rhd=True, seat_mat="Seat", w=.37, dash_x=.62, dash_z=.945, dash_len=.34)
    c.add(rear_seat(-.86, .61, .64, back=.44, heads=(.36, -.36), hero=hero), box(-1.34, 0, .905, .40, 1.10, .022, "Wood"))
    c.add(bevel(box(-.23, 0, .60, .90, .16, .16, "Interior"), .03, 2), box(.505, 0, .905, .012, 1.30, .045, "Wood", 0))
    n = 14 if hero else 6; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c.add(bevel(box(-1.36, 0, .948, .125, .235, .066, "Paint2"), .008, 2), skin([np.c_[-1.36 + r_ * (1 + .35 * np.cos(3 * a + k)) * np.cos(a) * .55, r_ * (1 + .35 * np.cos(3 * a + k)) * np.sin(a), np.full(n, z)] for k, (r_, z) in enumerate(((.036, .978), (.026, .996), (.044, 1.018), (.030, 1.036), (.008, 1.046)))], "White"))
    for s in (1, -1):
        m = 28 if hero else 9; rings = []
        for z in np.linspace(.918, 1.205, 8 if hero else 3):
            pin = 1 - .45 * math.exp(-((z - 1.02) / .055) ** 2); ys = s * np.linspace(.40, .40 + .155 * pin, m); xs = G.x_at(.45, z, False) + .055 + .011 * np.cos(np.linspace(0, 7 * 2 * np.pi, m)); f = np.c_[xs, ys, np.full(m, z)]
            rings.append(np.vstack([f, (f + np.array([.004, 0, 0]))[::-1]]))
        c.add(skin(rings, "Curtain"))
    kw = dict(rim_r=.200, rim_kw=dict(style="round", n=12, dish=.030, center=-.006, lip=.016, bolts=0 if not hero else 5, mat="Paint", barrel="Rim2", spoke_w=.60), tyre_kw=dict(letters=None))
    c.wheels(dict(R=R, W=.210, **kw))
    for t in "FR":
        k = 44 if hero else 12
        c.add(lathe([(0, .118), (.030, .116), (.074, .102), (.104, .076), (.102, .066), (0, .066)], k, "y", "Chrome"), lathe([(.176, .094), (.190, .100), (.196, .094), (.186, .086)], k, "y", "Chrome"), node="wheel_" + t)
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
