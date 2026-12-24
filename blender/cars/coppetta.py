"""Dolcevia Coppetta 600 '64: a very small car for one grandmother. Engine behind, canvas roof, a cushion."""
from kit.car import *
from kit.trim import *
from kit import parts as pt

WB = 1.92
FX, RX = .95, -.97
R = .262
META = dict(id="coppetta", len=3.10, w=1.38, h=1.35, mid=-.03, wb=WB,
            axles=[dict(x=FX, y=.565, r=R, w=.135, kit="F", steer=True), dict(x=RX, y=.565, r=R, w=.135, kit="R")],
            exhaust=[[-1.55, .20, .215]], head=[[1.36, .455, .640]], tail=[[-1.47, .475, .600]], eye=[-.02, .27, 1.09], rhd=False, popup=False, hood=[0.72, 0.985])


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.52, .74, .66), "Paint2": (.88, .83, .72), "Rim": (.88, .83, .72), "Seat": (.42, .06, .05), "Curtain": (.050, .045, .042), "Accent": (.60, .03, .05), "Cream": (.92, .90, .84), "Cone": (.55, .42, .30)}
    nu = (14, 60, 14) if hero else (5, 14, 5); ns, nc = (5, 6) if hero else (2, 2)
    zt = [(1.42, .600), (1.38, .700), (1.22, .795), (.95, .862), (.70, .892), (.40, .905), (-.70, .895), (-1.05, .865), (-1.32, .775), (-1.47, .660), (-1.50, .560)]
    ln = lambda d: [(a, b - d) for a, b in zt]
    B = Loft(1.42, -1.50, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(1.42, .30), (.9, .37), (0, .42), (-.9, .40), (-1.50, .30)], z=ln(.012), r=.5),
        dict(y=[(1.42, .50), (1.1, .560), (.5, .610), (-.6, .620), (-1.1, .580), (-1.50, .48)], z=ln(.062), r=.36),
        dict(y=[(1.42, .555), (1.1, .625), (.5, .652), (-.6, .660), (-1.1, .636), (-1.50, .54)], z=[(1.42, .52), (.9, .640), (-.9, .640), (-1.50, .50)], r=.42),
        dict(y=[(1.42, .545), (1.1, .615), (.5, .646), (-.6, .654), (-1.1, .628), (-1.50, .53)], z=[(1.42, .36), (.8, .340), (-.8, .340), (-1.50, .37)], r=.34),
        dict(y=[(1.42, .47), (1.0, .55), (-1.0, .56), (-1.50, .46)], z=[(1.42, .265), (.8, .205), (-.8, .205), (-1.50, .285)], r=.25),
        dict(y=0, z=[(1.42, .265), (.8, .205), (-.8, .205), (-1.50, .285)], r=.1)],
        front=dict(d=.34, p=2.5, prof=[(.2, .10), (.36, .015), (.50, .0), (.64, .030), (.78, .12)], blend=.42),
        rear=dict(d=.32, p=2.7, prof=[(.2, .10), (.36, .015), (.50, .0), (.66, .035), (.82, .13)], blend=.42), nu=nu, ns=ns, nc=nc)
    zr = [(.60, 1.255), (.40, 1.300), (.10, 1.330), (-.30, 1.338), (-.70, 1.312), (-1.05, 1.262), (-1.25, 1.215)]
    lr = lambda d: [(a, b - d) for a, b in zr]
    G = Loft(.70, -1.20, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.70, .34), (-.3, .38), (-1.20, .32)], z=lr(.012), r=.5),
        dict(y=[(.70, .47), (-.3, .505), (-1.20, .44)], z=lr(.052), r=.36),
        dict(y=[(.70, .505), (-.3, .545), (-1.20, .48)], z=lr(.140), r=.32),
        dict(y=[(.70, .575), (-.3, .615), (-1.20, .545)], z=.880, r=.2),
        dict(y=[(.70, .575), (-.3, .615), (-1.20, .545)], z=.72, r=.1), dict(y=0, z=.72, r=.1)],
        front=dict(d=.17, p=3.4, prof=[(.70, -.06), (.89, .0), (1.05, .110), (1.26, .270), (1.34, .345)]),
        rear=dict(d=.24, p=3.0, prof=[(.70, -.01), (.86, .0), (1.02, .100), (1.20, .270), (1.34, .44)]),
        nu=(nu[0], 40 if hero else 11, nu[2]), ns=ns, nc=nc)
    ws = rpoly([(-.500, .945, .07), (-.452, 1.205, .10), (.452, 1.205, .10), (.500, .945, .07)], 6)
    rw = rpoly([(-.390, .965, .08), (-.345, 1.165, .08), (.345, 1.165, .08), (.390, .965, .08)], 6)
    w1 = rpoly([(.455, .935, .05), (.232, 1.232, .08), (-.262, 1.262, .035), (-.275, .935, .035)], 5)
    w2 = rpoly([(-.340, .935, .035), (-.328, 1.258, .035), (-.640, 1.215, .10), (-.815, .935, .06)], 5)
    d1 = rpoly([(.515, .84), (.505, .92, .03), (.262, 1.272, .08), (-.288, 1.300, .03), (-.305, .84)], 5)
    extra = [inter(g, prism(np.array([(-4, 0), (4, 0), (4, 1.236), (-4, 1.236)]), "y", -2, 2, "Gap")) for g in groove(d1, .0055, "y", .40, 1.3)] if hero else []
    glasshouse(c, G, [(ws, "x", .22, 1.6, False), (rw, "x", -2.4, -.72, False), (w1, "y", .38, 1.3, True), (w2, "y", .38, 1.3, True)], extra=extra, frame=.011, frame_mat="Chrome")
    gz = lambda x: float(np.interp(-x, [-a for a, _ in zr], [b for _, b in zr])) - .060
    c.add2(tube([(x, G.y_at(x, gz(x)) + .003, gz(x)) for x in np.linspace(.300, -.960, 30 if hero else 9)], .0062, 6 if hero else 4, "Chrome"))  # rain gutter; the doors stop below it
    # folding canvas roof: five bows under black cloth, buttoned down at the back
    top = rpoly([(.235, -.315, .05), (.235, .315, .05), (-.640, .335, .06), (-.640, -.335, .06)], 5)
    c.add(G.sheet(-.007, prism(top, "z", 1.1, 1.6), mat="Curtain"))
    edge = offset(top, .004); c.add(tube([(x, y, G.z_at(x, y) + .004) for x, y in (edge if hero else edge[::2])], .0075, 6 if hero else 4, "Curtain", closed=True))
    for x in np.linspace(.10, -.52, 5):
        c.add(tube([(x, y, G.z_at(x, y) + .008) for y in np.linspace(-.318, .318, 13 if hero else 5)], .0062, 6 if hero else 4, "Curtain"))
    if hero:
        for y in (-.24, -.08, .08, .24):
            c.add(sphere((-.618, y, G.z_at(-.618, y) + .008), .0085, 10, "Chrome", 1, 1, .5))
        c.add(bevel(box(.222, 0, G.z_at(.222, 0) + .010, .024, .10, .012, "Chrome"), .004, 1))
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, R, .302), (RX, R, .302)], inner=.40)
    body = cut(body, bevel(box(-.24, 0, .83, 1.48, 1.12, .96, "Interior"), .05, 2))
    if hero:
        dl = rpoly([(.515, .27, .06), (.515, 1.2), (-.305, 1.2), (-.305, .27, .06)], 5); low = prism(np.array([(-4, 0), (4, 0), (4, .915), (-4, .915)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, low) for g in groove(dl, .006, "y", .40, 1.4)])
        lid = rpoly([(.66, -.36, .05), (.66, .36, .05), (1.27, .285, .10), (1.27, -.285, .10)], 6)
        body = cut(body, seam([*lid, lid[0]], .006, "z", .62, 1.4, B, .012))
        eng = rpoly([(-.375, .455, .06), (-.375, .800, .10), (.375, .800, .10), (.375, .455, .06)], 6); body = cut(body, ring_prism(eng, .006, "x", -3, -1.05, "Gap"))
        for z in (.678, .702, .726, .750):  # the engine breathes in through eight slots
            for s in (1, -1):
                body = cut(body, panel_x(B, rect(.068, .262, z - .0065, z + .0065, .006, s), .020, "Gap", "Gap", False, .9))
        for k in range(5):
            y = -.24 + k * .12; body = cut(body, B.pocket(prism(rpoly([(-.985, y - .042, .006), (-.970, y - .042, .006), (-.970, y + .042, .006), (-.985, y + .042, .006)], 3), "z", .7, 1.2), .012, "Gap", "Gap"))
    for s in (1, -1):  # seat each lamp in the wing, so that the bonnet does not rise in front of the glass
        body = cut(body, cyl((B.x_at(.445, .640) + .034 + .15, s * .447, .640), .0935, .30, "x", 40 if hero else 14, "Paint"))
    c.add(body)
    # side: a pressed line, a chrome strip, a sill
    c.add2(flank(B, 1.215, -1.235, rpoly([(-.006, .610), (.009, .612, .004), (.009, .626, .004), (-.006, .628)], 3), .618, "Chrome", 40, hero))
    c.add2(bevel(prism(rpoly([(.62, .205, .01), (.62, .262, .01), (-.64, .262, .01), (-.64, .205, .01)], 2), "y", .56, .622, "Trim"), .006, 1))
    c.add2(arch_lip(B, FX, R, .302, hero, .0085, "Paint", -.001, .22, .5), arch_lip(B, RX, R, .302, hero, .0085, "Paint", -.001, .22, .5))
    # ---- face: two round lamps, a small moustache, a cherry
    for s in (1, -1):
        x = B.x_at(.445, .640); c.add(lathe([(0, -.170), (.045, -.158), (.078, -.115), (.094, -.045), (.095, .0), (.080, .004), (.074, -.030), (0, -.040)], 40 if hero else 12, "x", "Paint").rot("z", s * 6).move(x + .040, s * .447, .640), round_lamp(.079, hero, "Chrome", "Head", .34, .011, .05).rot("z", s * 6).move(x + .044, s * .447, .640))
        x2 = B.x_at(.445, .468); c.add(sphere((x2 - .002, s * .445, .468), .024, 14 if hero else 7, "Amber", .7, 1, 1), lathe([(.022, -.010), (.030, -.010), (.030, .003), (.022, .005)], 20 if hero else 8, "x", "Chrome").move(x2 + .002, s * .445, .468))
        c.add(sphere((.845, s * (B.y_at(.845, .700) + .002), .700), .013, 10 if hero else 6, "Amber", 1.5, .8, .8))
    zc = .560
    for s in (1, -1):
        ys = np.linspace(.045, .265, 12 if hero else 5)
        c.add(tube([(B.x_at(y, zc - .030 * ((y - .045) / .22) ** 2) + .003, s * y, zc - .030 * ((y - .045) / .22) ** 2) for y in ys], np.interp(np.linspace(0, 1, len(ys)), [0, .5, 1], [.0095, .0075, .003]), 8 if hero else 4, "Chrome"))
    xb = B.x_at(0, zc)
    c.add(lathe([(0, -.012), (.037, -.012), (.040, .002), (.034, .010), (0, .010)], 32 if hero else 10, "x", "Chrome").move(xb, 0, zc), sphere((xb + .008, 0, zc), .027, 20 if hero else 8, "Accent", .45, 1, 1))
    if hero:
        c.add(tube([(xb + .012, .004, zc + .022), (xb + .014, .012, zc + .044), (xb + .008, .028, zc + .056)], .0022, 5, "Chrome"))
    # bumpers: one thin tube each, with overriders
    for fr, z, xa in ((True, .395, 1.262), (False, .405, -1.285)):
        P, N = end_path(B, z, xa, fr, 41 if hero else 13); sg = 1 if fr else -1
        c.add(band((P, N), rpoly([(.018, z - .026), (.034, z - .028, .008), (.042, z, .02), (.034, z + .028, .008), (.018, z + .026)], 3), "Chrome"))
        for s in (1, -1):
            i = int(np.argmin(np.hypot(P[:, 1] - s * .27, (P[:, 0] - sg * 3) * .2))); c.add(bevel(box(P[i, 0] + sg * .036, P[i, 1], z, .040, .036, .120, "Chrome"), .013, 3 if hero else 1))
            c.add(tube([(P[i, 0] - sg * .03, P[i, 1], z), (P[i, 0] + sg * .03, P[i, 1], z)], .012, 6, "Trim"))
    # ---- tail
    for s in (1, -1):
        for z, m, h in ((.622, "Tail", .040), (.548, "Amber", .028)):
            x = B.x_at(.468, z, False); c.add(sphere((x + .004, s * .468, z), h, 18 if hero else 7, m, .55, .82, 1), lathe([(h * .98, -.012), (h * 1.16, -.012), (h * 1.16, .004), (h * .98, .008)], 28 if hero else 8, "x", "Chrome").scale(-1, .82, 1).move(x - .001, s * .468, z))
    xp = B.x_at(0, .535, False)
    c.add(plate(xp - .012, .530, w=.36, h=.115, frame="Chrome")); c.add(bevel(box(xp - .010, 0, .602, .046, .17, .022, "Chrome"), .008, 2))
    if hero:
        c.add(tube([(B.x_at(0, .765, False) - .002, -.05, .765), (B.x_at(0, .765, False) - .022, -.025, .765), (B.x_at(0, .765, False) - .022, .025, .765), (B.x_at(0, .765, False) - .002, .05, .765)], .0055, 6, "Chrome"))
        c.add(script(B, "Coppetta", .042, .286, .641, bold=.0020), script(B, "600", .042, -.215, .641, bold=.0015))
        c.add2(handle(B, -.215, .765, .100, .020, "Chrome", False)); c.add2(*[cyl((x, B.y_at(x, z) + .004, z), .010, .060, "z", 10, "Chrome") for x, z in ((.505, .72), (.505, .44))])
        c.add(*wipers(G, .962, ((-.40, -.04), (.04, .42)), .010, .012, "Chrome", .0048))
        for y0 in (-.40, .04):
            c.add(tube([(G.x_at(y0, .92) + .014, y0, .905), (G.x_at(y0 + .16, .975) + .012, y0 + .16, .976)], .005, 6, "Chrome"))
        c.add(cyl((1.105, -.30, B.z_at(1.105, -.30) + .006), .028, .016, "z", 24, "Chrome"))  # petrol goes in at the front, where there is room for it
    c.add2(pt.mirror_stalk(.440, .675, 1.000, .034, .115, .080, (.45, .575, .930), "Chrome", hero, .014))
    c.add(tailpipe(-1.47, .20, .222, .021, .13, "Chrome", hero, .30), box(-.02, 0, .225, 2.2, .92, .05, "Liner"), bevel(box(-1.20, 0, .270, .36, .52, .12, "Metal"), .02, 1))
    # ---- cabin: her cushion, her handbag, a mat on the back shelf that she made herself
    interior(c, -.02, .50, .54, seat_mat="Seat", w=.265, dash_x=.44, dash_z=.905, dash_len=.18)
    c.add(rear_seat(-.62, .56, .47, back=.34, rake=20, hero=hero), box(-.945, 0, .868, .30, .90, .018, "Interior"))
    c.add(bevel(box(-.03, .265, .585, .36, .36, .055, "Cream"), .024, 3))
    k = 40 if hero else 12; a = np.linspace(0, 2 * np.pi, k, endpoint=False); rr = .115 + .012 * np.cos(a * 10)
    c.add(prism(np.c_[-.945 + rr * np.cos(a), rr * 1.5 * np.sin(a)], "z", .877, .881, "White"))
    bag = [bevel(prism(rpoly([(-.115, .0, .02), (-.090, .150, .03), (.090, .150, .03), (.115, .0, .02)], 3), "x", -.045, .045, "Trim"), .012, 2), tube([(0, -.055, .148), (0, -.045, .215), (0, .045, .215), (0, .055, .148)], .006, 6, "Trim"), sphere((0, 0, .156), .012, 10, "Brass")]
    c.add(join(*bag).rot("z", 12).move(.02, -.265, .630))
    c.wheels(dict(R=R, W=.135, rim_r=.170, rim_kw=dict(style="disc", n=8, dish=.022, center=-.004, lip=.012, bolts=0 if not hero else 4, mat="Rim", barrel="Rim"), tyre_kw=dict(letters=None)))
    for t in "FR":
        c.add(lathe([(0, .076), (.030, .074), (.068, .064), (.092, .044), (.090, .036), (0, .036)], 40 if hero else 12, "y", "Chrome"), lathe([(.150, .058), (.158, .060), (.160, .054), (.150, .052)], 40 if hero else 12, "y", "Chrome"), node="wheel_" + t)
        for p in c.nodes["caliper_" + t]["parts"]:
            p.M[p.M == MI["Caliper"]] = MI["Metal"]
    return c
