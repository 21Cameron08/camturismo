"""Kazehaya Hachi GT '86: light twin-cam hatch, wedge nose, pop-up lamps, panda two-tone."""
from kit.car import *
from kit import parts as pt

WB = 2.40
FX, RX = WB / 2, -WB / 2
META = dict(id="hachi", len=4.18, w=1.64, h=1.32, mid=-.02, wb=WB,
            axles=[dict(x=FX, y=.68, r=.298, w=.185, kit="F", steer=True), dict(x=RX, y=.68, r=.298, w=.185, kit="R")],
            exhaust=[[-2.12, .46, .205]], head=[[1.86, .52, .70]], tail=[[-2.06, .55, .66]], eye=[-.22, -.36, 1.08], rhd=True, popup=True)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.86, .86, .84), "Paint2": (.012, .012, .014)}
    nu = (12, 60, 12) if hero else (5, 16, 5); ns, nc = (5, 6) if hero else (2, 2)
    # ---- lower body: straight waist, wedge bonnet, crisp shoulder crease
    zt = [(2.06, .60), (1.98, .665), (1.6, .72), (1.1, .775), (.72, .82), (.3, .86), (-.8, .88), (-1.6, .90), (-1.95, .885), (-2.08, .84)]
    B = Loft(2.06, -2.10, [
        dict(y=0, z=zt, r=.5),
        dict(y=[(2.06, .50), (0, .52), (-2.1, .50)], z=[(a, b - .004) for a, b in zt], r=.5),
        dict(y=[(2.06, .735), (1.2, .748), (0, .752), (-1.2, .752), (-2.1, .725)], z=[(2.06, .575), (1.98, .635), (1.6, .69), (1.1, .745), (.6, .79), (-.8, .835), (-1.7, .85), (-2.1, .80)], r=.22),
        dict(y=[(2.06, .775), (1.2, .795), (0, .800), (-1.2, .800), (-2.1, .765)], z=[(2.06, .53), (1.2, .645), (0, .70), (-1.2, .725), (-2.1, .70)], r=.18),
        dict(y=[(2.06, .795), (1.2, .815), (0, .818), (-1.2, .818), (-2.1, .785)], z=[(2.06, .44), (0, .50), (-2.1, .50)], r=.4),
        dict(y=[(2.06, .785), (1.2, .800), (0, .802), (-1.2, .800), (-2.1, .775)], z=[(2.06, .27), (0, .27), (-2.1, .30)], r=.3),
        dict(y=[(2.06, .73), (0, .755), (-2.1, .72)], z=[(2.06, .175), (0, .175), (-1.4, .18), (-2.1, .235)], r=.2),
        dict(y=0, z=[(2.06, .175), (0, .175), (-1.4, .18), (-2.1, .235)], r=.1)],
        front=dict(d=.34, p=4.0, prof=[(.1, .06), (.22, .0), (.4, .0), (.52, .01), (.62, .10), (.7, .22)], blend=.7),
        rear=dict(d=.24, p=5.0, prof=[(.2, .05), (.3, .0), (.5, .0), (.65, .03), (.85, .07), (.95, .1)], blend=.5),
        flares=[dict(x=FX, z=.30, r=.335, a=.016, w=.05, zmax=.72, box=.5), dict(x=RX, z=.30, r=.335, a=.016, w=.05, zmax=.72, box=.5)],
        nu=nu, ns=ns, nc=nc)
    # ---- greenhouse: upright glass, fast hatch
    zr = [(.86, 1.20), (.72, 1.27), (.3, 1.32), (-.5, 1.325), (-1.1, 1.29), (-1.86, 1.17)]
    G = Loft(.90, -1.90, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.9, .42), (-1.9, .40)], z=[(a, b - .006) for a, b in zr], r=.5),
        dict(y=[(.9, .575), (-.4, .585), (-1.9, .55)], z=[(a, b - .035) for a, b in zr], r=.38),
        dict(y=[(.9, .625), (-.4, .640), (-1.9, .60)], z=[(a, b - .115) for a, b in zr], r=.3),
        dict(y=[(.9, .735), (-.4, .748), (-1.9, .715)], z=.83, r=.2),
        dict(y=[(.9, .735), (-.4, .748), (-1.9, .715)], z=.62, r=.1),
        dict(y=0, z=.62, r=.1)],
        front=dict(d=.22, p=3.0, prof=[(.6, -.06), (.8, .02), (1.0, .33), (1.25, .72), (1.35, .85)]),
        rear=dict(d=.22, p=3.6, prof=[(.6, -.04), (.86, .0), (.95, .10), (1.15, .56), (1.32, .92)]),
        nu=(nu[0], nu[1] // 2, nu[2]), ns=ns, nc=nc)
    # outlines
    ar = lambda x: rpoly([*[(x + .335 * np.cos(a), .30 + .335 * np.sin(a)) for a in np.linspace(-.35, np.pi + .35, 34 if hero else 14)]], 1)
    side = lambda o, lo=.50, m="Cut": prism(o, "y", lo, 1.2, m)
    # side glass
    win_door = rpoly([(.46, .885, .03), (.03, 1.235, .05), (-.66, 1.252, .03), (-.70, .90, .03)], 5)
    win_q = rpoly([(-.76, .902, .02), (-.735, 1.232, .03), (-.98, 1.205, .08), (-1.34, 1.00, .06), (-1.38, .935, .04)], 5)
    ws = rpoly([(-.655, .845, .05), (-.555, 1.235, .06), (.555, 1.235, .06), (.655, .845, .05)], 5)     # y,z
    rw = rpoly([(-.60, .93, .05), (-.50, 1.235, .07), (.50, 1.235, .07), (.60, .93, .05)], 5)
    wsP = prism(ws, "x", .12, 1.6); rwP = prism(rw, "x", -2.4, -1.14)
    wins = [side(win_door), side(win_q)]
    # ---- body cuts
    body = B.solid(0, "Paint")
    for x in (FX, RX):
        a = prism(ar(x), "y", .40, 1.2, "Liner"); body = cut(body, a, a.flipy())
    cab = bevel(box(-.42, 0, .75, 2.05, 1.34, .92, "Interior"), .05, 2)
    body = cut(body, cab)
    if hero:
        door = rpoly([(.52, .30, .05), (.62, .60, .10), (.585, .84, .02), (.50, 1.0, 0), (-.80, 1.0, 0), (-.80, .62, .10), (-.70, .30, .06)], 5)
        dg = inter(ring_prism(door, .007, "y", .69, 1.2, "Gap"), prism(rpoly([(-3, 0), (3, 0), (3, .96), (-3, .96)]), "y", -2, 2, "Gap"))
        hood = ring_prism(rpoly([(1.90, -.655, .06), (.80, -.70, .03), (.80, .70, .03), (1.90, .655, .06)], 5), .007, "z", .57, 1.2, "Gap")
        hatch = ring_prism(rpoly([(-1.62, -.64, .02), (-2.3, -.64), (-2.3, .64), (-1.62, .64, .02)], 4), .007, "z", .70, 1.2, "Gap")
        bump = prism(stroke([(1.60, .455), (3, .455)], .007), "y", -2, 2, "Gap"); bumpr = prism(stroke([(-1.60, .47), (-3, .47)], .007), "y", -2, 2, "Gap")
        core = B.solid(.016, "Gap")
        body = cut(body, dg, dg.flipy(), hood, hatch, cut(bump, core), cut(bumpr, core))
        fuel = ring_prism(rpoly([(-1.62, .62, .02), (-1.62, .75, .02), (-1.49, .75, .02), (-1.49, .62, .02)], 4), .005, "y", .7, 1.2, "Gap")
        body = cut(body, fuel)
    # front: slot grille, lower intake, fog lamps, indicators
    fr = lambda o, m="Cut": prism(o, "x", 1.5, 3, m)
    slot = fr(rpoly([(-.44, .475, .008), (-.44, .515, .008), (.44, .515, .008), (.44, .475, .008)], 3))
    low = fr(rpoly([(-.50, .235, .02), (-.47, .345, .02), (.47, .345, .02), (.50, .235, .02)], 4))
    fog = fr(rpoly([(.56, .27, .015), (.56, .355, .015), (.71, .355, .015), (.71, .27, .015)], 4))
    ind = prism(rpoly([(.47, .475, .006), (.47, .528, .006), (1.0, .528, .006), (1.0, .475, .006)], 3), "x", 1.55, 3)
    body = cut(body, B.pocket(slot, .05, "Trim", "Mesh"), B.pocket(low, .09, "Trim", "Mesh"), *[B.pocket(f, .035, "Trim", "Gloss") for f in (fog, fog.flipy())],
               *[B.pocket(f, .022, "Trim", "Trim") for f in (ind, ind.flipy())])
    c.add2(B.sheet(.006, ind, mat="Amber"))
    for s in (1, -1):
        c.add(cyl((2.005, s * .635, .312), .035, .03, "x", 24 if hero else 10, "Lens"), cyl((1.995, s * .635, .312), .03, .02, "x", 20 if hero else 8, "Chrome"))
    # tail lamps
    tl = prism(rpoly([(.36, .575, .012), (.36, .715, .012), (1.0, .715, .012), (1.0, .575, .012)], 4), "x", -3, -1.86)
    pl = prism(rpoly([(-.34, .575, .012), (-.34, .715, .012), (.34, .715, .012), (.34, .575, .012)], 4), "x", -3, -1.9)
    body = cut(body, B.pocket(tl, .03, "Trim", "Trim"), B.pocket(tl.flipy(), .03, "Trim", "Trim"), B.pocket(pl, .03, "Trim", "Trim"))
    y3 = lambda a, b, z0=.585, z1=.705: prism(rpoly([(a, z0, .006), (a, z1, .006), (b, z1, .006), (b, z0, .006)], 3), "x", -3, -1.86)
    c.add2(B.sheet(.008, y3(.37, .52), mat="Tail"), B.sheet(.008, y3(.53, .665, .648), mat="Amber"), B.sheet(.008, y3(.53, .665, .585, .64), mat="Reverse"), B.sheet(.008, y3(.675, .99), mat="Tail"))
    c.add(box(-2.057, 0, .643, .012, .33, .115, "Plate", 0))
    # two tone: black below the waist crease + bumpers
    lowr = prism(np.array([(-3, -.1), (3, -.1), (3, .452), (-3, .452)]), "y", -2, 2, "Cut")
    b1 = cut(body, lowr); b2 = inter(body, lowr)
    b1 = b1.keep(b1.M != MI["Cut"]); b2 = b2.keep(b2.M != MI["Cut"]); b2.M[b2.M == MI["Paint"]] = MI["Paint2"]
    c.add(b1, b2)
    # rubbing strip
    c.add2(B.sheet(-.008, side(rpoly([(.862, .458), (.862, .492), (-.862, .492), (-.862, .458)], 3), .5), mat="Trim"),
           B.sheet(-.008, side(rpoly([(-1.535, .458), (-1.535, .492), (-1.90, .492, .008), (-1.90, .458, .008)], 3), .5), mat="Trim"))
    # ---- greenhouse shell with real openings
    sh = cut(G.solid(0, "Paint"), G.solid(.035, "Interior"))
    cutw = [w.mat("Trim") for w in (*wins, *[w.flipy() for w in wins], wsP, rwP)]
    sh = cut(sh, *cutw)
    if hero:
        dgt = ring_prism(rpoly([(.60, .86), (.09, 1.272, .06), (-.70, 1.283, .03), (-.728, .80), (.60, .80)], 5), .006, "y", .565, 1.2, "Gap")
        sh = cut(sh, dgt, dgt.flipy())
    c.add(sh)
    for o, pz in ((wsP, None), (rwP, None)):
        c.add(G.sheet(.007, o, mat="Glass"))
    for w in wins:
        c.add2(G.sheet(.007, w, mat="Glass"))
    # black window surrounds
    fr2 = lambda o, w, P: G.sheet(-.0015, P(offset(o, w)), minus=[P(offset(o, -.004))], mat="Trim")
    c.add(fr2(ws, .022, lambda o: prism(o, "x", .12, 1.6)), fr2(rw, .024, lambda o: prism(o, "x", -2.4, -1.14)))
    c.add2(fr2(win_door, .016, side), fr2(win_q, .016, side))
    if hero:  # quarter-window louvre bar, rear heater lines, wipers
        for k in range(5):
            z = 1.0 + k * .045
            c.add(G.sheet(.009, prism(np.array([(-.5, z), (.5, z), (.5, z + .003), (-.5, z + .003)]), "x", -2.4, -1.14), rwP, mat="Trim"))
        for s0, s1 in ((-.52, .0), (.06, .56)):
            ps = [(B_x(G, y, .858 + .02 * k) + .012, y, .858 + .02 * k) for k, y in enumerate(np.linspace(s0, s1, 7))]
            c.add(tube(ps, .006, 6, "Trim"))
    # ---- pop-up lamps (separate node, hinged)
    piv = (1.70, .56, .665)
    for s, tag in ((1, "L"), (-1, "R")):
        lid_o = rpoly([(1.90, .385, .02), (1.675, .385, .02), (1.675, .665, .02), (1.885, .665, .02)], 4)
        lid = B.sheet(-.002, prism(lid_o, "z", .5, 1, "Cut"), mat="Paint")
        shell = bevel(prism(rpoly([(1.87, .55, .02), (1.665, .60, .02), (1.67, .69, .01), (1.875, .642, .01)], 3), "y", .40, .65, "Trim"), .01, 2)
        lamp = join(box(1.868, .525, .578, .012, .20, .075, "Head"), box(1.862, .525, .578, .015, .225, .095, "Chrome"))
        g = join(lid, shell.move(0, 0, -.034), lamp); g.src = None
        g = g if s == 1 else g.flipy()
        c.add(g, node="popup_" + tag, pivot=(1.66, s * .525, .66))
    # ---- hardware
    mx = .47
    c.add2(pt.mirror_stalk(.40, .845, .925, .085, .16, .10, (.44, .70, .87), "Paint2", hero))
    if hero:
        c.add2(bevel(box(-.62, .823, .735, .16, .022, .032, "Paint2"), .007, 2))
        c.add(tube([(-.95, .52, 1.27), (-1.05, .53, 1.42), (-1.16, .54, 1.62)], .0035, 6, "Metal"))
        c.add(text("HACHI GT", .055, .002, "Trim").rot("z", -90).move(-2.068, -.43, .772))
        c.add(text("twin cam 16", .05, .0012, "Trim").rot("z", 180).move(-.25, .821, .56), text("twin cam 16", .05, .0012, "Trim").move(-.25, -.821, .56))
    # front lip, rear lip spoiler, exhaust, underbody
    lipo = rpoly([(2.062, -.60, .14), (1.86, -.775, .12), (1.56, -.80, .02), (1.56, .80, .02), (1.86, .775, .12), (2.062, .60, .14)], 8)
    c.add(bevel(prism(lipo, "z", .150, .182, "Trim"), .008, 2))
    st_ = lambda y: (y / .70) ** 2
    prof = [(.0, .0), (.10, -.018), (.20, -.02), (.20, .004), (.10, .022), (.012, .058), (-.012, .055)]
    c.add(bevel(skin([[(-2.095 + .05 * st_(y) + dx * (1 - .25 * st_(y)), y, .893 - .030 * st_(y) + dz * (1 - .35 * st_(y))) for dx, dz in prof] for y in np.linspace(-.675, .675, 15 if hero else 7)], "Paint2"), .004, 1, 60))
    c.add(pt.exhaust(-2.04, .46, .205, .030, .16, "Chrome", hero))
    c.add(box(0, 0, .20, 3.3, 1.2, .06, "Liner", 0))
    interior(c, -.26, .50, .52, rhd=True, seat_mat="Interior", w=.35, dash_x=.38, dash_z=.865, dash_len=.28)
    # tartan-ish seat accent
    c.wheels(dict(R=.298, W=.185, rim_r=.188, rim_kw=dict(style="slot", n=8, dish=.035, center=.0, lip=.012, bolts=4, mat="Rim", spoke_w=.8), tyre_kw=dict(letters=None)))
    return c


def B_x(L, y, z):
    return L.x_at(y, z, True)
