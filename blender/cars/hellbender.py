"""Holloway Hellbender 440 '69: long-hood fastback, coke-bottle hips, full-width grille."""
from kit.car import *
from kit import parts as pt

WB = 2.95
FX, RX = WB / 2, -WB / 2
META = dict(id="hellbender", len=5.12, w=1.97, h=1.33, mid=-.12, wb=WB,
            axles=[dict(x=FX, y=.79, r=.345, w=.235, kit="F", steer=True), dict(x=RX, y=.79, r=.355, w=.275, kit="R")],
            exhaust=[[-2.62, .56, .26], [-2.62, -.56, .26]], head=[[2.36, .68, .62]], tail=[[-2.66, .5, .74]], eye=[-.62, .38, 1.10])


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.055, .085, .035), "Paint2": (.012, .012, .013)}
    nu = (12, 74, 12) if hero else (5, 20, 5); ns, nc = (5, 6) if hero else (2, 2)
    zt = [(2.44, .775), (2.30, .835), (1.7, .885), (1.0, .925), (.4, .955), (-1.0, .96), (-1.9, .985), (-2.45, 1.005), (-2.68, .985)]
    B = Loft(2.44, -2.68, [
        dict(y=0, z=[(a, b + .008) for a, b in zt], r=.5),
        dict(y=[(2.44, .40), (.4, .46), (-2.68, .5)], z=zt, r=.35),
        dict(y=[(2.44, .845), (1.5, .86), (.5, .83), (-.3, .80), (-1.3, .87), (-2.2, .87), (-2.68, .83)],
             z=[(2.44, .76), (2.3, .82), (1.5, .865), (.6, .875), (-.2, .86), (-1.0, .925), (-1.6, .985), (-2.3, .99), (-2.68, .965)], r=.2),
        dict(y=[(2.44, .915), (1.5, .935), (.5, .905), (-.3, .885), (-1.3, .965), (-2.2, .955), (-2.68, .90)],
             z=[(2.44, .69), (1.5, .755), (.5, .75), (-.3, .73), (-1.3, .83), (-2.68, .86)], r=.3),
        dict(y=[(2.44, .925), (1.5, .955), (.4, .935), (-.4, .925), (-1.4, .985), (-2.68, .905)],
             z=[(2.44, .56), (1.0, .55), (-.3, .52), (-1.4, .58), (-2.68, .63)], r=.22),
        dict(y=[(2.44, .90), (1.5, .925), (0, .91), (-1.4, .945), (-2.68, .87)], z=[(2.44, .34), (0, .30), (-1.4, .32), (-2.68, .38)], r=.35),
        dict(y=[(2.44, .80), (0, .83), (-2.68, .76)], z=[(2.44, .245), (0, .20), (-1.5, .21), (-2.68, .31)], r=.2),
        dict(y=0, z=[(2.44, .245), (0, .20), (-1.5, .21), (-2.68, .31)], r=.1)],
        front=dict(d=.20, p=5.5, prof=[(.2, .16), (.35, .07), (.5, .05), (.62, .02), (.76, .0), (.86, .05)], blend=.7),
        rear=dict(d=.20, p=5.5, prof=[(.25, .14), (.42, .02), (.55, .01), (.85, .06), (1.0, .0)], blend=.6),
        flares=[dict(x=FX, z=.345, r=.395, a=.012, w=.06, zmax=.80, box=.4), dict(x=RX, z=.35, r=.405, a=.012, w=.07, zmax=.88, box=.4)],
        nu=nu, ns=ns, nc=nc)
    zr = [(.52, 1.23), (.3, 1.29), (-.2, 1.335), (-.8, 1.335), (-1.5, 1.24), (-2.5, 1.02)]
    G = Loft(.56, -2.50, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(.56, .40), (-1, .42), (-2.5, .42)], z=[(a, b - .008) for a, b in zr], r=.5),
        dict(y=[(.56, .60), (-.8, .60), (-2.5, .60)], z=[(a, b - .045) for a, b in zr], r=.42),
        dict(y=[(.56, .68), (-.8, .69), (-2.5, .68)], z=[(.56, 1.09), (-.3, 1.18), (-.8, 1.175), (-1.6, 1.09), (-2.5, .95)], r=.35),
        dict(y=[(.56, .80), (-.5, .80), (-1.4, .82), (-2.5, .77)], z=.90, r=.2),
        dict(y=[(.56, .80), (-.5, .80), (-1.4, .82), (-2.5, .77)], z=.70, r=.1), dict(y=0, z=.70, r=.1)],
        front=dict(d=.26, p=2.8, prof=[(.7, -.08), (.93, .02), (1.1, .26), (1.28, .62), (1.36, .80)]),
        rear=dict(d=.22, p=3.4, prof=[(.7, 0), (.95, .0), (1.02, .12), (1.2, .74), (1.34, 1.36)]),
        nu=(nu[0], nu[1] // 2, nu[2]), ns=ns, nc=nc)
    # ---- glass
    ws = rpoly([(-.70, .945, .05), (-.575, 1.262, .08), (.575, 1.262, .08), (.70, .945, .05)], 6)
    rw = rpoly([(-.54, 1.075, .05), (-.47, 1.268, .06), (.47, 1.268, .06), (.54, 1.075, .05)], 6)
    door_w = rpoly([(.10, .955, .03), (-.26, 1.235, .06), (-.86, 1.255, .03), (-.90, .965, .03)], 6)
    q_w = rpoly([(-.945, .967, .02), (-.915, 1.252, .03), (-1.24, 1.195, .10), (-1.50, 1.02, .05), (-1.44, .975, .03)], 6)
    wins = [(ws, "x", -.35, 1.6, False), (rw, "x", -2.6, -1.0, False), (door_w, "y", .55, 1.3, True), (q_w, "y", .55, 1.3, True)]
    extra = []
    if hero:
        extra = groove(rpoly([(.26, .90), (-.24, 1.285, .06), (-.90, 1.297, .03), (-.925, .82), (.26, .82)], 5), .006, "y", .615, 1.2)
        for k in range(4):  # sail panel louvres
            x = -1.70 - k * .085
            l = prism(rpoly([(x, 1.005, .008), (x + .10, 1.115 - k * .012, .008), (x + .055, 1.12 - k * .012, .008), (x - .045, 1.005, .008)], 3), "y", .60, 1.2, "Gap")
            extra += [cut(l, G.solid(.014, "Gap"))]
        extra += [e.flipy() for e in extra[-4:]]
    glasshouse(c, G, wins, extra=extra, frame=.016, frame_mat="Chrome")
    # ---- body
    body = arches(B.solid(0, "Paint"), hero, [(FX, .345, .395), (RX, .35, .405)])
    body = cut(body, bevel(box(-.62, 0, .82, 2.05, 1.52, .98, "Interior"), .05, 2))
    if hero:
        door = rpoly([(.20, .285, .05), (.255, .55, .1), (.24, .84, .03), (.20, 1.1), (-.955, 1.1), (-.955, .55, .1), (-.90, .285, .05)], 5)
        below = prism(np.array([(-3, 0), (3, 0), (3, 1.04), (-3, 1.04)]), "y", -2, 2, "Gap")
        body = cut(body, *[inter(g, below) for g in groove(door, .007, "y", .78, 1.4)])
        hood = rpoly([(2.33, -.80, .05), (.62, -.775, .03), (.62, .775, .03), (2.33, .80, .05)], 5)
        trunk = rpoly([(-2.30, -.74, .02), (-3, -.74), (-3, .74), (-2.30, .74, .02)], 4)
        body = cut(body, *groove(hood, .007, "z", .74, 1.3, False), inter(ring_prism(trunk, .007, "z", .80, 1.3, "Gap"), prism(np.array([(-3, .9), (3, .9), (3, 2), (-3, 2)]), "y", -2, 2, "Gap")))
        fuel = ring_prism(circle(-1.78, .795, .062, 28), .006, "y", .8, 1.4, "Gap")
        body = cut(body, fuel)
        for k in range(3):  # fender gills
            x = .92 - k * .07
            gl = prism(rpoly([(x, .60, .01), (x + .03, .70, .01), (x + .062, .70, .01), (x + .032, .60, .01)], 3), "y", .8, 1.4, "Gap")
            body = cut(body, B.pocket(gl, .03, "Gap", "Gap"), B.pocket(gl.flipy(), .03, "Gap", "Gap"))
    # nose: one full width black cave holding four lamps
    cave = prism(rpoly([(-.80, .545, .04), (-.83, .715, .04), (.83, .715, .04), (.80, .545, .04)], 6), "x", 1.6, 3)
    body = cut(body, B.pocket(cave, .10, "Gloss", "Gap"))
    low = prism(rpoly([(-.60, .30, .03), (-.56, .40, .03), (.56, .40, .03), (.60, .30, .03)], 5), "x", 1.6, 3)
    body = cut(body, B.pocket(low, .10, "Trim", "Mesh"))
    for k in range(5 if hero else 3):  # grille bars
        z = .572 + k * (.0285 if hero else .05)
        b = np.array([(-.47, z), (.47, z), (.47, z + .007), (-.47, z + .007)])
        c.add(B.sheet(.055, prism(b, "x", 1.6, 3), mat="Metal"))
    for y in (.56, .73):
        x = B.x_at(y, .63) - .035
        for s in (1, -1):
            c.add(cyl((x - .02, s * y, .63), .070, .05, "x", 32 if hero else 12, "Chrome"), cyl((x + .004, s * y, .63), .062, .014, "x", 28 if hero else 12, "Head"),
                  sphere((x + .004, s * y, .63), .062, 20 if hero else 8, "Lens", .35, 1, 1))
    c.add(text("H", .10, .008, "Brass").rot("z", 90).move(B.x_at(0, .63) - .05, 0, .63))
    # blade bumpers
    fb = [(B.x_at(y, .50) + .035 - .02 * (abs(y) > .8), y, .50) for y in np.linspace(-.86, .86, 21 if hero else 9)]
    rb = [(B.x_at(y, .555, False) - .035 + .02 * (abs(y) > .8), y, .555) for y in np.linspace(-.85, .85, 21 if hero else 9)]

    def blade(pts, h=.036, t=.022):
        o = rpoly([(-t, -h, .014), (t, -h, .014), (t, h, .014), (-t, h, .014)], 3 if hero else 1)
        P = np.array(pts); wrap = []
        for i, p in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); n = np.array([d[1], -d[0], 0])
            wrap.append(p + o[:, :1] * n + np.c_[np.zeros((len(o), 2)), o[:, 1]])
        return skin(wrap, "Chrome")
    c.add(blade(fb), blade(rb))
    # indicators under the bumper, side markers
    ind = prism(rpoly([(.66, .405, .012), (.66, .445, .012), (.82, .445, .012), (.82, .405, .012)], 3), "x", 1.6, 3)
    c.add2(B.sheet(-.004, ind, mat="Amber"))
    mk = side(rpoly([(2.20, .60, .008), (2.20, .635, .008), (2.08, .635, .008), (2.08, .60, .008)], 3), .6)
    mr = side(rpoly([(-2.36, .70, .008), (-2.36, .735, .008), (-2.24, .735, .008), (-2.24, .70, .008)], 3), .6)
    c.add2(B.sheet(-.003, mk, mat="Amber"), B.sheet(-.003, mr, mat="Tail"))
    # tail panel: black recess with six slabs of light
    tp = prism(rpoly([(-.80, .655, .03), (-.82, .885, .03), (.82, .885, .03), (.80, .655, .03)], 5), "x", -3.2, -2)
    body = cut(body, B.pocket(tp, .035, "Gloss", "Trim"))
    for y in (.70, .515, .33):
        q = prism(rpoly([(y - .078, .685, .015), (y - .078, .855, .015), (y + .078, .855, .015), (y + .078, .685, .015)], 4), "x", -3.2, -2)
        c.add2(B.sheet(.012, q, mat="Tail"))
        c.add2(B.sheet(.010, prism(rpoly([(y - .086, .677, .02), (y - .086, .863, .02), (y + .086, .863, .02), (y + .086, .677, .02)], 4), "x", -3.2, -2), minus=[q], mat="Chrome"))
    rx = B.x_at(0, .77, False)
    c.add(text("HOLLOWAY", .062, .004, "Chrome").rot("z", -90).move(rx + .024, 0, .815))
    c.add(box(rx + .02, 0, .725, .012, .33, .115, "Plate"))
    # colours: twin bonnet stripe
    a, b = split(body, prism(np.array([(.62, -.40), (3, -.40), (3, -.07), (.62, -.07)]), "z", .80, 1.5)); body = join(a, b); body = weld(body, 2e-6)
    a, b = split(body, prism(np.array([(.62, .07), (3, .07), (3, .40), (.62, .40)]), "z", .80, 1.5))
    c.add(a, b)
    # shaker scoop
    sc = [[(1.30 - .0, y, z) for y, z in rpoly([(-.17, .90), (-.155, 1.035, .03), (.155, 1.035, .03), (.17, .90)], 5)],
          [(1.05, y, z) for y, z in rpoly([(-.19, .90), (-.17, 1.045, .04), (.17, 1.045, .04), (.19, .90)], 5)],
          [(.70, y, z) for y, z in rpoly([(-.17, .90), (-.14, .985, .04), (.14, .985, .04), (.17, .90)], 5)]]
    scp = skin(sc, "Paint2"); mouth = prism(rpoly([(-.14, .945, .01), (-.13, 1.02, .02), (.13, 1.02, .02), (.14, .945, .01)], 4), "x", 1.20, 1.6, "Gap")
    c.add(bevel(cut(scp, mouth), .005, 1, 50))
    if hero:
        c.add(text("440", .05, .002, "Chrome").rot("z", 180).move(1.02, .185, .965), text("440", .05, .002, "Chrome").move(1.02, -.185, .965))
        for s in (1, -1):
            t = text("Hellbender", .078, .003, "Chrome"); t = t.rot("z", 180) if s > 0 else t
            c.add(t.move(.80, s * (B.y_at(.80, .49) + .003), .49))
            c.add(bevel(box(-.80, s * .915, .765, .15, .02, .028, "Chrome"), .006, 2))
        for s0, s1 in ((-.55, .02), (.08, .62)):
            c.add(tube([(G.x_at(y, .96 + .018 * k) + .012, y, .96 + .018 * k) for k, y in enumerate(np.linspace(s0, s1, 7))], .006, 6, "Trim"))
        c.add(cyl((-1.78, .955, .795), .045, .02, "y", 24, "Chrome"))
    # ducktail, chin, pipes
    prof = [(.10, -.01), (.0, .03), (-.10, .075), (-.115, .065), (-.06, .0), (.0, -.03)]
    c.add(bevel(skin([[(-2.575 + dx + .06 * (y / .8) ** 4, y, .985 + dz * (1 - .3 * (y / .8) ** 4) - .02 * (y / .8) ** 4) for dx, dz in prof] for y in np.linspace(-.80, .80, 15 if hero else 7)], "Paint"), .004, 1, 60))
    c.add(bevel(prism(rpoly([(2.38, -.55, .15), (2.10, -.84, .08), (2.0, -.84), (2.0, .84), (2.10, .84, .08), (2.38, .55, .15)], 7), "z", .185, .225, "Trim"), .008, 2))
    for s in (1, -1):
        for d in (0, .085):
            c.add(pt.exhaust(-2.58, s * (.52 + d), .245, .034, .22, "Chrome", hero))
    c.add2(pt.mirror_stalk(.12, .92, 1.0, .09, .16, .10, (.10, .84, .93), "Chrome", hero, .035))
    c.add(box(0, 0, .24, 3.9, 1.35, .08, "Liner"))
    interior(c, -.62, .53, .53, seat_mat="Seat", w=.37, dash_x=.03, dash_z=.92, dash_len=.36)
    k = dict(rim_r=.198, rim_kw=dict(style="five", n=5, dish=.05, center=.0, lip=.014, bolts=5, spoke_w=1.35, mat="Rim"), tyre_kw=dict(letters="CERCHIO GT" if hero else None))
    c.wheels(dict(R=.345, W=.235, **k), dict(R=.355, W=.275, **k))
    return c
