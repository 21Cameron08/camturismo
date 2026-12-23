"""Kometa Perihel 99: rear-engined longtail built to stay inside the shadow of an eclipse. Dorsal fin, three lamps, observer's blister."""
from kit.car import *
from kit import parts as pt

WB = 2.74
FX, RX = 1.42, -1.32
META = dict(id="perihel", len=4.96, w=2.02, h=1.31, mid=-.08, wb=WB,
            axles=[dict(x=FX, y=.825, r=.325, w=.27, kit="F", steer=True), dict(x=RX, y=.772, r=.345, w=.31, kit="R")],
            exhaust=[[-2.52, .13, .40], [-2.52, -.13, .40]], head=[[2.10, .70, .47], [2.30, 0, .36]], tail=[[-2.50, .62, .60]], eye=[.11, .25, .905], rhd=False, popup=False)


def build(hero=True):
    c = Car(META, hero)
    c.look = {"Paint": (.012, .022, .085), "Paint2": (.72, .70, .62), "Rim": (.62, .42, .13), "Accent": (.75, .50, .16)}
    nu = (14, 84, 14) if hero else (6, 20, 6); ns, nc = (5, 6) if hero else (2, 2)
    B = Loft(2.38, -2.56, [
        dict(y=0, z=[(2.38, .455), (2.1, .520), (1.6, .595), (1.0, .70), (.4, .79), (-.8, .85), (-1.6, .86), (-2.1, .815), (-2.56, .735)], r=.5),
        dict(y=.30, z=[(2.38, .450), (2.1, .515), (1.6, .590), (1.0, .69), (.4, .775), (-.8, .84), (-1.6, .85), (-2.1, .81), (-2.56, .735)], r=.5),
        dict(y=[(2.38, .44), (1.4, .455), (.2, .60), (-1.4, .52), (-2.56, .50)], z=[(2.38, .440), (2.0, .510), (1.5, .565), (.9, .655), (.2, .72), (-.8, .79), (-1.6, .815), (-2.56, .725)], r=.45),
        dict(y=[(2.38, .66), (1.5, .78), (.8, .80), (-1.3, .80), (-2.56, .68)], z=[(2.38, .435), (2.05, .585), (1.65, .790), (1.25, .800), (.75, .675), (.1, .655), (-.6, .775), (-1.2, .905), (-1.75, .880), (-2.56, .735)], r=.5),
        dict(y=[(2.38, .82), (1.7, .965), (1.2, .985), (.5, .915), (-.3, .935), (-1.3, 1.015), (-2.0, .96), (-2.56, .80)], z=[(2.38, .36), (1.5, .62), (.5, .52), (-1.3, .765), (-2.56, .62)], r=.34),
        dict(y=[(2.38, .84), (1.7, .985), (1.2, .995), (.5, .90), (-.3, .925), (-1.3, 1.015), (-2.0, .96), (-2.56, .80)], z=[(2.38, .24), (1.2, .33), (-1.3, .35), (-2.56, .46)], r=.4),
        dict(y=[(2.38, .82), (1.4, .965), (.5, .915), (-.3, .93), (-1.3, .97), (-2.56, .77)], z=[(2.38, .115), (0, .115), (-1.6, .14), (-2.56, .30)], r=.25),
        dict(y=[(2.38, .74), (0, .84), (-2.56, .68)], z=[(2.38, .08), (0, .08), (-1.6, .10), (-2.56, .27)], r=.2),
        dict(y=0, z=[(2.38, .08), (0, .08), (-1.6, .10), (-2.56, .27)], r=.1)],
        front=dict(d=.62, p=2.25, prof=[(.05, .10), (.14, .015), (.24, .0), (.36, .05), (.5, .16), (.7, .30)], blend=.9),
        rear=dict(d=.42, p=2.9, prof=[(.2, .22), (.38, .06), (.55, .0), (.7, .0), (.85, .02)], blend=.6),
        flares=[dict(x=FX, z=.325, r=.365, a=.010, w=.05, zmax=.72, box=.4)], nu=nu, ns=ns, nc=nc)
    zr = [(1.10, .82), (.85, .93), (.45, 1.045), (0, 1.095), (-.45, 1.095), (-1.1, 1.03), (-1.7, .945), (-2.35, .845)]
    lr = lambda d, z0=.60: [(a, max(b - d, z0)) for a, b in zr]
    G = Loft(1.10, -2.35, [
        dict(y=0, z=zr, r=.5),
        dict(y=[(1.10, .34), (0, .36), (-.6, .32), (-1.5, .14), (-2.35, .05)], z=lr(.012), r=.5),
        dict(y=[(1.10, .50), (0, .485), (-.6, .43), (-1.5, .22), (-2.35, .08)], z=lr(.075), r=.5),
        dict(y=[(1.10, .59), (.2, .605), (-.6, .555), (-1.5, .32), (-2.35, .12)], z=[(1.10, .74), (.3, .83), (-.7, .84), (-1.6, .82), (-2.35, .76)], r=.4),
        dict(y=[(1.10, .60), (.2, .625), (-.6, .575), (-1.5, .34), (-2.35, .13)], z=.60, r=.1), dict(y=0, z=.60, r=.1)],
        front=dict(d=.42, p=2.3, prof=[(.6, -.10), (.76, .0), (.9, .20), (1.0, .42), (1.095, .80)], blend=1.5),
        rear=dict(d=.25, p=2.2, prof=[(.6, .0), (.9, .0)], blend=.3), nu=(nu[0], 70 if hero else 16, nu[2]), ns=ns, nc=nc)
    # ---- visor, side glass
    ws = rpoly([(1.60, -.62), (1.60, .62), (.53, .72, .05), (.27, .425, .10), (.235, 0, .3), (.27, -.425, .10), (.53, -.72, .05)], 6)
    wsz = prism(np.array([(-1, .765), (1, .765), (1, 1.2), (-1, 1.2)]), "x", -3, 3)
    visor = inter(prism(ws, "z", .5, 1.4, "Trim"), wsz.mat("Trim"))
    sw = rpoly([(.40, .800, .03), (.185, 1.000, .05), (-.40, 1.010, .05), (-.66, .855, .06), (-.68, .800, .03)], 5)
    swP = prism(sw, "y", .25, 1.3, "Trim")
    sh = cut(G.solid(0, "Paint"), G.solid(.030, "Interior")); sh = cut(sh, visor, swP, swP.flipy())
    c.add(G.sheet(.005, visor, mat="Glass")); c.add2(G.sheet(.005, swP, mat="Glass"))
    ws2 = offset(ws, .014)
    c.add(G.sheet(-.0015, prism(ws2, "z", .5, 1.4), prism(np.array([(-1, .748), (1, .748), (1, 1.2), (-1, 1.2)]), "x", -3, 3), minus=[visor], mat="Trim"))
    c.add2(G.sheet(-.0015, prism(offset(sw, .014), "y", .25, 1.3), minus=[swP], mat="Trim"))
    # observer's blister over the reclining seat
    bx, by, br = -.02, -.245, .185
    bz = G.z_at(bx, by)
    ringo = circle(bx, by, br, 48 if hero else 16)
    sh = cut(sh, prism(circle(bx, by, br - .012, 40 if hero else 14), "z", .95, 1.4, "Trim"))
    if hero:  # engine cover louvres either side of the spine, door cut
        for k in range(9):
            x = -.98 - k * .105; w = .30 - .021 * k
            g = prism(rpoly([(x, .045, .012), (x - .045, .045, .012), (x - .062, w, .012), (x - .017, w, .012)], 3), "z", .7, 1.3); sh = cut(sh, G.pocket(g, .025, "Gap", "Gap"), G.pocket(g.flipy(), .025, "Gap", "Gap"))
        sh = cut(sh, *groove(rpoly([(.62, .5), (.55, .80, .02), (.245, 1.034, .06), (-.42, 1.044, .06), (-.72, .85, .06), (-.72, .5)], 5), .006, "y", .25, 1.3))
    c.add(sh)
    pts = [(x, y, G.z_at(x, y) + .002) for x, y in ringo]
    c.add(tube(pts, .011, 8 if hero else 5, "Brass", closed=True))
    dome = sphere((0, 0, 0), br, 28 if hero else 12, "Lens", 1, 1, .62); dome = dome.keep(dome.V[dome.T].mean(1)[:, 2] > -.02)
    c.add(dome.move(bx, by, bz - .012))
    c.add(join(cyl((.02, 0, 0), .020, .20, "x", 20 if hero else 8, "Brass"), cyl((.13, 0, 0), .027, .05, "x", 20 if hero else 8, "Gloss"), cyl((-.09, 0, 0), .014, .04, "x", 12, "Gloss")).rot("y", -58).scale(.85, .85, .85).move(bx + .02, by, bz - .045))
    # ---- body openings
    body = arches(B.solid(0, "Paint"), hero, [(FX, .325, .362)], .79); ai = prism(arch_outline(FX, .325, .345, hero), "y", .655, .82, "Liner"); body = cut(body, ai, ai.flipy())
    ar = prism(arch_outline(RX, .345, .360, hero), "y", .54, .930, "Liner"); aro = prism(arch_outline(RX, .13, .348, hero, -.1, .74), "y", .6, 1.6, "Liner")
    body = cut(body, ar, ar.flipy(), aro, aro.flipy())
    body = cut(body, bevel(box(.02, 0, .58, 1.70, 1.10, .92, "Interior"), .05, 2))
    # radiator outlet in the bonnet
    ro = prism(rpoly([(1.98, -.27, .05), (1.98, .27, .05), (1.52, .36, .05), (1.52, -.36, .05)], 5), "z", .3, 1.2); body = cut(body, B.pocket(ro, .055, "Trim", "Mesh"))
    # mouth, brake ducts, side vents, flank intakes
    fr = lambda o: prism(o, "x", 1.5, 3)
    mouth = fr(rpoly([(-.50, .135, .025), (-.46, .235, .04), (.46, .235, .04), (.50, .135, .025)], 5)); duct = fr(rpoly([(.60, .155, .02), (.585, .255, .03), (.80, .255, .03), (.80, .155, .02)], 5))
    body = cut(body, B.pocket(mouth, .10, "Trim", "Mesh"), *[B.pocket(q, .08, "Trim", "Gap") for q in (duct, duct.flipy())])
    vent = side(rpoly([(.965, .20, .03), (.90, .56, .05), (.78, .585, .03), (.80, .20, .03)], 5), .5, 1.6)
    scoop = side(rpoly([(-.36, .40, .03), (-.50, .60, .05), (-.80, .665, .03), (-.78, .40, .04)], 5), .5, 1.6)
    body = cut(body, *[B.pocket(q, d, "Trim", "Gap") for q, d in ((vent, .07), (vent.flipy(), .07), (scoop, .085), (scoop.flipy(), .085))])
    # lamps: two under covers in the wings, one on the centreline that turns with the wheels
    hl = fr(rpoly([(.545, .395, .03), (.575, .505, .05), (.765, .575, .05), (.855, .515, .05), (.84, .40, .05)], 6))
    ctr = fr(circle(0, .352, .088, 40 if hero else 14))
    body = cut(body, *[B.pocket(q, .075, "Gloss", "Gloss") for q in (hl, hl.flipy())])
    # tail: black panel with three round lamps a side, big outlet beneath
    rr = lambda o: prism(o, "x", -3.4, -2.0)
    tp = rr(rpoly([(-.80, .555, .05), (-.78, .675, .05), (.78, .675, .05), (.80, .555, .05)], 5)); outl = rr(rpoly([(-.40, .325, .03), (-.44, .50, .04), (.44, .50, .04), (.40, .325, .03)], 5))
    body = cut(body, B.pocket(tp, .035, "Trim", "Gloss"), B.pocket(outl, .10, "Trim", "Mesh"))
    if hero:
        low = prism(np.array([(-4, -.1), (4, -.1), (4, .80), (-4, .80)]), "y", -2, 2, "Gap")
        door = rpoly([(.70, .17, .06), (.735, .50, .1), (.62, .95), (-.72, .95), (-.72, .60, .1), (-.60, .17, .08)], 5)
        body = cut(body, *[inter(g, low) for g in groove(door, .007, "y", .55, 1.6)])
        body = cut(body, seam([(1.02, -1.2), (1.02, 1.2)], .006, "z", .5, 1.2, B), seam([(-.86, -1.2), (-.86, 1.2)], .006, "z", .5, 1.2, B))
        spat = ring_prism(rpoly([(RX + .44, .26), (RX + .40, .52, .12), (RX + .20, .665, .15), (RX - .20, .665, .15), (RX - .40, .52, .12), (RX - .44, .26)], 6), .006, "y", .8, 1.4, "Gap")
        body = cut(body, spat, spat.flipy())
    c.add(body)
    for x, z in ((RX + .33, .535), (RX, .635), (RX - .33, .535)):  # spat fasteners
        y = B.y_at(x, z); c.add2(cyl((x, y + .001, z), .014, .006, "y", 16 if hero else 6, "Metal"))
    # lamp internals
    for y, z, r in ((.665, .470, .050), (.775, .490, .042)):
        x = B.x_at(y, z)
        for s in (1, -1):
            c.add(join(cyl((0, 0, 0), r, .05, "x", 28 if hero else 10, "Chrome"), cyl((.028, 0, 0), r * .86, .006, "x", 28 if hero else 10, "Head"), sphere((.026, 0, 0), r * .9, 16 if hero else 8, "Lens", .4, 1, 1)).move(x - .055, s * y, z))
    c.add2(B.sheet(.001, hl, mat="Lens"), B.sheet(.030, fr(rpoly([(.60, .402, .01), (.61, .416, .01), (.83, .420, .01), (.83, .404, .01)], 3)), mat="Drl"))
    x0 = B.x_at(0, .255) + .006; k = 44 if hero else 16
    c.add(lathe([(0, -.52), (.045, -.48), (.085, -.32), (.102, -.08), (.104, .0), (.09, .0), (.085, -.05), (0, -.05)], k, "x", "Paint").move(x0, 0, .352))
    c.add(join(lathe([(.082, -.012), (.106, -.012), (.110, .006), (.104, .018), (.088, .020), (.080, .0)], k, "x", "Brass"), cyl((-.012, 0, 0), .084, .008, "x", k, "Head"), sphere((-.006, 0, 0), .083, 20 if hero else 8, "Lens", .42, 1, 1)).move(x0, 0, .352))
    if hero:
        for a in range(3):  # finned bezel, as on the observatory lamp
            c.add(lathe([(.100, -.052 - a * .022), (.109, -.052 - a * .022), (.109, -.060 - a * .022), (.100, -.060 - a * .022)], k, "x", "Brass").move(x0, 0, .352))
    for y, r in ((.44, .036), (.55, .044), (.665, .052)):
        x = B.x_at(y, .615, False)
        for s in (1, -1):
            c.add(cyl((x + .022, s * y, .615), r + .006, .02, "x", 28 if hero else 10, "Chrome"), sphere((x + .014, s * y, .615), r, 18 if hero else 8, "Tail", .35, 1, 1))
    c.add2(B.sheet(.018, rr(rpoly([(.20, .595, .01), (.20, .635, .01), (.32, .635, .01), (.32, .595, .01)], 3)), mat="Reverse"))
    # ---- the fin
    fo = np.vstack([bsp([(-.22, 1.075), (-.75, 1.105), (-1.35, 1.175), (-1.95, 1.275), (-2.45, 1.300), (-2.68, 1.305)], 30 if hero else 8), rpoly([(-2.70, 1.285, .01), (-2.62, 1.12, .2), (-2.50, .95, .2), (-2.46, .70)], 6), [(-1.6, .80), (-.22, .98)]])
    fin = prism(fo, "y", -.013, .013, "Paint2")
    k = np.clip((fin.V[:, 2] - 1.0) / .27, 0, 1); fin.V[:, 1] *= 1.25 - .55 * k
    c.add(bevel(fin, .004, 1, 60))
    c.add(sphere((-2.655, 0, 1.225), .015, 10, "Tail"))
    if hero:
        c.add(prism(stroke([(-2.40, 1.33), (-2.30, 1.05), (-2.22, .74)], .006), "y", -.0175, .0175, "Gap"))
    # cooling ears behind the side glass
    for s in (1, -1):
        y0 = lambda x, z: G.y_at(x, z)
        o = [(0, 0), (.004, .085), (-.03, .150), (-.09, .165), (-.10, .0)]
        rings = [[(x, s * (max(y0(x, .80) - .10, .04) + a * w), .735 + b * h) for a, b in ((0, 0), (1.0, .05), (1.12, .35), (1.02, .75), (.72, 1.0), (0, 1.12))] for x, w, h in ((-.70, .175, .205), (-.86, .180, .205), (-1.25, .160, .175), (-1.75, .10, .10), (-2.05, .03, .03))]
        ear = skin(rings if s > 0 else [r[::-1] for r in rings], "Paint")
        mo = [(s * (max(y0(-.70, .80) - .10, .04) + a * .175), .735 + b * .205) for a, b in ((.25, .16), (.90, .18), (1.0, .38), (.91, .70), (.66, .90), (.25, .95))]
        ear = cut(ear, prism(np.array(mo if s > 0 else mo[::-1]), "x", -.86, -.5, "Gap")); ear.ang = 48; c.add(ear)
    # ---- splitter, skirts, diffuser, pipes, ducktail
    y_ = lambda x: B.y_at(x, .13)
    sp = [(x, y_(x) + .012) for x in np.linspace(1.84, 2.30, 9 if hero else 4)]; tip = B.x_at(0, .13) + .035
    out = rpoly([(1.80, -sp[0][1]), *[(x + .035, -y) for x, y in sp], (tip, -.22, .1), (tip, .22, .1), *[(x + .035, y) for x, y in sp[::-1]], (1.80, sp[0][1])], 4)
    c.add(bevel(prism(out, "z", .070, .088, "Carbon"), .004, 1))
    sk = [(x, B.y_at(x, .14) + .022) for x in np.linspace(1.00, -.90, 9 if hero else 4)]
    c.add2(bevel(prism(np.array([(1.00, .6), *sk, (-.90, .6)])[::-1], "z", .070, .098, "Carbon"), .004, 1))
    for y in ((-.52, -.31, -.105, .105, .31, .52) if hero else (-.5, 0, .5)):
        c.add(prism(rpoly([(-2.00, .095), (-2.52, .10, .03), (-2.58, .27, .03), (-2.35, .30), (-2.00, .20)], 3), "y", y - .005, y + .005, "Carbon"))
    c.add(prism(np.array([(-1.80, .085), (-2.50, .285), (-2.50, .300), (-1.80, .100)]), "y", -.70, .70, "Carbon"))
    c.add2(pt.exhaust(-2.47, .13, .415, .052, .16, "Chrome", hero))
    lip = lambda y: B.x_at(y, .73, False)
    c.add(bevel(skin([[(-2.42 + dx + .16 * (abs(y) / .74) ** 3, y, .752 + dz) for dx, dz in ((0, -.02), (-.10, -.012), (-.155, .030), (-.150, .040), (-.09, .012), (0, .012))] for y in np.linspace(-.74, .74, 17 if hero else 7)], "Paint"), .003, 1, 60))
    c.add(box(-2.535, 0, .555, .012, .30, .075, "Plate").move(0, 0, .058))
    # mirrors on tall stalks, towing eye, filler, stars
    c.add2(pt.mirror_stalk(.92, .82, .885, .09, .15, .085, (.90, .78, .70), "Paint2", hero, .03))
    c.add(tube([(tip - .05 + .035 * math.cos(a), .30 + .0 * a, .175 + .035 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .007, 6, "Tail" if False else "Accent", closed=True))
    fz = B.z_at(1.10, .38)
    c.add(cyl((1.16, .33, B.z_at(1.16, .33) + .002), .048, .012, "z", 32 if hero else 12, "Metal"), cyl((1.16, .33, B.z_at(1.16, .33) + .009), .030, .006, "z", 24 if hero else 8, "Trim"))
    if hero:
        for s in (1, -1):
            t = text("PERIHEL 99", .088, .002, "Trim", bold=.004); t = t.rot("z", 180) if s > 0 else t
            c.add(t.move(-1.90, s * .021, .985))
        c.add(tube(bsp([(.98, .10, .742), (.70, .02, .915), (.56, -.02, .972)], 12), .008, 6, "Trim"), tube([(.90, .04, .80), (.72, .02, .912)], .006, 6, "Trim"))
        c.add(text("KOMETA", .05, .002, "Chrome", bold=.004).rot("z", -90).move(B.x_at(0, .53, False) - .004, 0, .528))
    c.add(box(0, 0, .11, 3.6, 1.2, .05, "Liner"))
    interior(c, .02, .27, .52, seat_mat="Interior", two=False, w=.25, dash_x=.70, dash_z=.70, dash_len=.22)
    c.add(pt.seat(.10, -.25, .02, "Accent", hero=hero).rot("y", -24, (.10, -.25, .20)))
    # ---- wheels: gold mesh in front, turbofans under the spats
    ty = dict(letters=None)
    c.wheels(dict(R=.325, W=.27, rim_r=.236, rim_kw=dict(style="mesh", n=14, dish=.060, center=-.03, lip=.022, bolts=0, mat="Rim", spoke_w=.8), tyre_kw=ty),
             dict(R=.345, W=.31, rim_r=.240, rim_kw=dict(style="turbo", n=20, dish=.030, center=-.01, lip=.022, bolts=0, mat="Rim", spoke_w=.8), tyre_kw=ty))
    return c
